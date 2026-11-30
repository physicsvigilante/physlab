"""v2 prototype: a thin native OpenModelica runner.

Build a native Modelica model once (pinned OMC 1.27 + MSL 4.1.0, reusing the frozen engine's isolated build path,
read-only), then run it with explicit settings, any solver OMC offers at runtime, and parameter values written into the
run's own copy of the init file. Every run records what actually happened: the solver the runtime reports, settings,
effective parameters, raw diagnostics, termination and a digest of the result file. No grammar, allowlist or verdict.
"""
from __future__ import annotations

import csv as _csv
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from physlab.omc import SANDBOX_ROOT, compile_model, prepare_omc_env, read_source, sha256_file

_ENV = None
_SOLVER_LINE = re.compile(r"recognized solver|linear multistep method|Chosen gbode method|overwrite solver method")


def omc_env():
    global _ENV
    _ENV = _ENV or prepare_omc_env()
    return _ENV


class BuildError(RuntimeError):
    pass


@dataclass
class Run:
    label: str
    settings: dict
    t: np.ndarray
    cols: dict
    meta: dict = field(default_factory=dict)

    def __getitem__(self, name):
        try:
            return self.cols[name]
        except KeyError:
            raise KeyError(f"{name!r} is not an output column of this run (see run.names())") from None

    def names(self):
        return sorted(self.cols)

    @property
    def ok(self):
        return self.meta.get("status") == "completed"


class Model:
    """A native Modelica model, built once. `Model("models/Rig.mo")` or `Model(path, "Pkg.Rig", extra=[...])`."""

    def __init__(self, mo_path, name: str | None = None, extra=()):
        mo_path = Path(mo_path)
        source = read_source(mo_path)
        if name is None:
            m = re.search(r"^\s*model\s+(\w+)", source, re.M)
            if not m:
                raise BuildError(f"no `model` declaration found in {mo_path}")
            name = m.group(1)
        self.name, self.source_path = name, mo_path
        self.bundle = compile_model(omc_env(), name, source, [Path(e) for e in extra])
        out = self.bundle.output
        self.diagnostics = [l.strip() for l in out.splitlines() if re.search(r"\b(Error|Warning)\b", l)]
        if not self.bundle.built:
            raise BuildError(f"build of {name} failed:\n" + "\n".join(self.diagnostics[:30] or [out[-3000:]]))
        self.meta = {"model": name, "source": mo_path.as_posix(),
                     "source_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
                     "extra_sha256": {Path(e).name: sha256_file(Path(e)) for e in extra},
                     "omc_sha256": omc_env().omc_sha256, "bundle": self.bundle.key,
                     "build_diagnostics": self.diagnostics}
        tree = ET.parse(self.bundle.file("_init.xml"))
        self.parameters = {}
        for sv in tree.getroot().iter("ScalarVariable"):
            if sv.get("causality") == "parameter" or sv.get("variability") == "parameter":
                real = sv.find("Real")
                if real is not None and real.get("start") is not None:
                    self.parameters[sv.get("name")] = float(real.get("start"))
        self.experiment = dict(tree.getroot().find("DefaultExperiment").attrib)
        self._n = 0

    @property
    def math_xml(self) -> Path:
        """OMC's flattened DAE (equations, variables, aliases) for this build."""
        return self.bundle.file("_dae_flat.xml")

    def run(self, stop: float, intervals: int = 500, tol: float = 1e-6, method: str = "dassl", params=None,
            start: float = 0.0, max_step: float | None = None, label: str | None = None, workdir=None,
            timeout: int = 600) -> Run:
        """One native run. Never raises on a failed simulation: inspect run.ok and run.meta['log_tail']."""
        params = dict(params or {})
        self._n += 1
        label = label or f"run{self._n}"
        folder = Path(workdir or SANDBOX_ROOT / "v2proto" / "runs") / f"{self.name}-{self.bundle.key[:8]}" / f"{label}-{self._n}"
        folder.mkdir(parents=True, exist_ok=True)
        tree = ET.parse(self.bundle.file("_init.xml"))
        root = tree.getroot()
        exp = root.find("DefaultExperiment")
        for k, v in (("startTime", start), ("stopTime", stop), ("stepSize", (stop - start) / intervals),
                     ("tolerance", tol)):
            exp.set(k, f"{v:.17g}")
        unknown = set(params)
        for sv in root.iter("ScalarVariable"):
            if sv.get("name") in params:
                real = sv.find("Real")
                if real is None:
                    raise ValueError(f"parameter {sv.get('name')} is not Real")
                if sv.get("causality") != "parameter" or sv.get("isValueChangeable") != "true":
                    raise ValueError(f"{sv.get('name')} is not a changeable parameter in this build "
                                     f"(causality={sv.get('causality')}, isValueChangeable={sv.get('isValueChangeable')});"
                                     " change it in the source and rebuild")
                real.set("start", f"{float(params[sv.get('name')]):.17g}")
                unknown.discard(sv.get("name"))
        if unknown:
            raise ValueError(f"not settable in this build (unknown or structural): {sorted(unknown)}")
        xml = folder / f"{self.name}_init.xml"
        tree.write(xml, encoding="UTF-8", xml_declaration=True)
        csv = folder / f"{self.name}_res.csv"
        args = [str(self.bundle.file(".exe")), f"-f={xml}", f"-s={method}", "-emit_protected", f"-r={csv}",
                "-lv=LOG_SOLVER"]
        if params:  # native readback: the executable prints the values it actually used (Pro round 2, E)
            args.append("-output=" + ",".join(sorted(params)))
        if max_step:
            args.append(f"-maxStepSize={max_step!r}")
        proc = subprocess.run(args, env=omc_env().env, cwd=self.bundle.dir, capture_output=True, text=True,
                              timeout=timeout)
        log = proc.stdout + proc.stderr
        settings = {"start": start, "stop": stop, "intervals": intervals, "tol": tol, "method": method,
                    "max_step": max_step, "params": params}
        meta = {"returncode": proc.returncode,
                "solver_log": [l.split("|")[-1].strip() for l in log.splitlines() if _SOLVER_LINE.search(l)],
                "warnings": [l.strip() for l in log.splitlines() if "| warning" in l or "assert" in l.lower()],
                "finished": "simulation finished successfully" in log.lower()}
        cols, t = {}, np.array([])
        if csv.is_file():
            with open(csv, newline="", encoding="utf-8") as fh:  # standard CSV reader: quoted names like "a[1,1]"
                rows = [r for r in _csv.reader(fh) if r]
            names = [h.strip() for h in rows[0]]
            data = np.array([[float(x) for x in r] for r in rows[1:]], dtype=float)
            if data.size:
                cols = {n: data[:, i] for i, n in enumerate(names)}
                t = cols["time"]
            meta["result_sha256"] = sha256_file(csv)
        finite = bool(cols) and all(np.isfinite(v).all() for v in cols.values())
        reached = bool(t.size) and abs(t[-1] - stop) <= 1e-9 * max(1.0, abs(stop))
        # OMC logs violated assertions (incl. min/max bounds) at info level and still exits 0: surface them as a
        # distinct status, with the raw text, instead of a silent "completed" (prototype trial finding, Zu's I-2 track).
        lines = log.splitlines()
        meta["assertions"] = [" ".join(l.split("|")[-1].strip() for l in lines[i:i + 3])
                              for i, l in enumerate(lines) if "LOG_ASSERT" in l or "assertion has been violated" in l]
        meta["requested_params"] = params
        readback = {}
        for line in proc.stdout.splitlines():
            if line.startswith("time="):
                for item in line.split(","):
                    k, _, v = item.partition("=")
                    if k in params:
                        readback[k] = float(v)
        meta["readback_params"] = readback
        mismatch = {k: (params[k], readback.get(k)) for k in params
                    if readback.get(k) is None or abs(readback[k] - params[k]) > 1e-12 * max(1.0, abs(params[k]))}
        ok = proc.returncode == 0 and meta["finished"] and finite and reached and not mismatch
        meta["status"] = ("assertion" if meta["assertions"] else "completed") if ok else "failed"
        if meta["status"] != "completed":
            meta["failure"] = {"returncode": proc.returncode, "finite": finite, "reached_stop": reached,
                               "last_time": float(t[-1]) if t.size else None, "param_readback_mismatch": mismatch}
            meta["log_tail"] = log[-4000:]
        meta["event_times"] = sorted({float(a) for a, b in zip(t, t[1:]) if a == b})
        meta["folder"] = folder.as_posix()
        record = {"label": label, "model": self.meta, "settings": settings, **meta}
        (folder / "run.json").write_text(json.dumps(record, indent=1, default=float), encoding="utf-8")
        return Run(label, settings, t, cols, meta)

    def variants(self, stop, intervals=500, tol=1e-6, params=None, alt_method="gbode", step_divisor=20, **kw) -> dict:
        """The standard one-factor-at-a-time set, sharing this build:
        base (as given); tol (tolerance /100); grid (incommensurate output grid, 10x+7 intervals; the solver's
        internal steps are coupled to output points, so this varies observation *and* steps); method (a different
        solver family, default gbode = ESDIRK4, at the tight tolerance; compare it with `tol`, not `base`);
        step (internal step capped at output spacing / step_divisor; compare with `base`). The step factor was added
        after the mechanism tests: all other variants missed a 1 ms forcing pulse together. No finite set of variants
        guarantees resolution: a feature much narrower than the cap can still be missed."""
        base = dict(stop=stop, intervals=intervals, params=params, **kw)
        start = kw.get("start", 0.0)
        cap = (stop - start) / intervals / step_divisor
        if kw.get("max_step"):
            cap = min(cap, kw["max_step"] / step_divisor)
        return {"base": self.run(tol=tol, label="base", **base),
                "tol": self.run(tol=tol / 100, label="tol", **base),
                "grid": self.run(tol=tol, label="grid", **{**base, "intervals": 10 * intervals + 7}),
                "method": self.run(tol=tol / 100, method=alt_method, label="method", **base),
                "step": self.run(tol=tol, label="step", **{**base, "max_step": cap})}
