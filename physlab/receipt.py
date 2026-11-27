"""Run both native resolutions and publish a deterministic verification receipt."""
from __future__ import annotations

import hashlib
import json
import math
import platform
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import asdict
from pathlib import Path

from .ledger import evaluate_ledger, evaluate_observables, evaluate_refinement, event_split_indices
from .omc import PINNED_OMC_SHA256, SANDBOX_ROOT, msl_preamble, prepare_omc_env, read_csv_columns, run_mos, sha256_file

MSL_ARCHIVE_SHA256 = "e1c9f6da69f089328917e6ec2b147f4dbf4730eec8683addfe727be40f6ba5e6"
_PARAMETER = re.compile(r"(?m)^(\s*)(final\s+)?parameter\s+([\w.]+)\s+(\w+)\s*=\s*([^;]+);")
_NAME = re.compile(r"[A-Za-z_]\w*(?:\.\w+|\[\d+\])*\Z")


def canonical_json(receipt):
    body = {k: v for k, v in receipt.items() if k not in {"receipt_sha256", "created_at", "timestamp", "wall_s"}}
    return json.dumps(body, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


def write_receipt(receipt, path):
    receipt["receipt_sha256"] = hashlib.sha256(canonical_json(receipt).encode("utf-8")).hexdigest()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        json.dump(receipt, f, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2)
        f.write("\n")
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return receipt["receipt_sha256"]


class _Refused(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _override_source(source, overrides, parsed, registry):
    declarations = {m[4]: m for m in _PARAMETER.finditer(source)}
    components = parsed.components.values() if isinstance(parsed.components, dict) else parsed.components
    runtime, records, edits = {}, [], []
    for key, value in sorted(overrides.items()):
        match = declarations.get(key)
        if not match or match[2] or match[3] in {"Boolean", "Integer"} or type(value) not in (int, float) or not math.isfinite(value):
            raise _Refused("RF-TOOLCHAIN", f"Override requires a finite, non-final scalar Real parameter: {key}")
        token = re.compile(rf"\b{re.escape(key)}\b")
        refs = [(c, mod) for c in components for mod, expr in c.modifiers.items() if token.search(str(expr))]
        direct = bool(refs) and all(mod in registry.get_class(c.type_path).get("overridable", [])
                                    for c, mod in refs)
        dependent = any(other != key and token.search(decl[5]) for other, decl in declarations.items())
        rebuild = not direct or dependent or abs(value) <= 1e-16
        if not rebuild:
            runtime[key] = value
        records.append({"param": key, "requested": value, "read_back": None, "rebuild": rebuild})
        edits.append((*match.span(5), repr(value), rebuild))

    def rewritten(effective):
        text = source
        for a, b, value, rebuild in sorted(edits, reverse=True):
            if effective or rebuild:
                text = text[:a] + value + text[b:]
        return text

    return rewritten(True), rewritten(False), runtime, records


def _effective_trace(source, overrides):
    """Keep authored trace in the receipt and mark intentional values in the lint copy."""
    descriptor = re.compile(r'\b\w+\s*\(((?:"(?:[^"\\]|\\.)*"|[^()"\\])*)\)')
    name_field = re.compile(r'\bname\s*=\s*"([A-Za-z_]\w*)"')
    value_field = re.compile(r'(\bvalue\s*=\s*)[-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?(?=\s*(?:,|\)))')

    def annotate(match):
        name = name_field.search(match[1])
        return (value_field.sub(r'\1"overridden for this run"', match[0])
                if name and name[1] in overrides else match[0])

    return descriptor.sub(annotate, source)


def _warnings(registry, diagnostics, messages):
    for line in diagnostics.splitlines():
        if "Warning:" not in line and not re.search(r"\|\s*warning\s*\|", line, re.I):
            continue
        classification = registry.classify_warning(line)
        messages.append(classification)
        if classification["disposition"] != "record":
            raise _Refused(classification.get("refusal") or "RF-WARNING", line.strip())


def _native_run(env, registry, files, model, folder, start, stop, count, rtol, max_step, overrides, messages):
    script = msl_preamble(env.msl_dir)
    for file in files:
        script += f"if not loadFile({json.dumps(file.as_posix())}, uses=false) then print(getErrorString()); exit(1); end if;\n"
    script += (f'buildModel({model}, startTime={start!r}, stopTime={stop!r}, numberOfIntervals={count}, '
               f'tolerance={rtol!r}, method="dassl", outputFormat="csv");\nprint(getErrorString());\n')
    proc, _ = run_mos(env, script, folder)
    diagnostics = proc.stdout + "\n" + proc.stderr
    _warnings(registry, diagnostics, messages)
    exe = folder / f"{model}.exe"
    xml = folder / f"{model}_init.xml"
    if proc.returncode or "Error:" in diagnostics or not exe.is_file() or not xml.is_file():
        raise _Refused("RF-FLAT", diagnostics.strip())
    items = {v.attrib["name"]: v for v in ET.parse(xml).findall(".//ScalarVariable")}
    parameters = [k for k, v in items.items() if v.attrib.get("variability") in {"parameter", "constant"}
                  and v.find("Real") is not None and _NAME.fullmatch(k)]
    csv_path = folder / f"{model}_res.csv"
    args = [str(exe), "-emit_protected", f"-r={csv_path.name}"]
    if max_step:
        args.append(f"-maxStepSize={max_step!r}")
    if overrides:
        args.append("-override=" + ",".join(f"{k}={v!r}" for k, v in sorted(overrides.items())))
    if parameters:
        args.append("-output=" + ",".join(parameters))
    proc = subprocess.run(args, env=env.env, cwd=folder, capture_output=True, text=True, timeout=180)
    log = proc.stdout + "\n" + proc.stderr
    override_warning = re.search(r"(?im)^.*(?:override.*(?:not found|ignored|not changeable)|not found.*override).*$", log)
    if override_warning:
        raise _Refused("RF-TOOLCHAIN", override_warning[0])
    if (proc.returncode or not csv_path.is_file() or "The simulation finished successfully." not in log
            or re.search(r"^\s*LOG_ASSERT\w*\s*\||\|\s*(?:error|assert)\s*\|", log, re.I | re.M)):
        raise _Refused("RF-RUNTIME", log.strip())
    _warnings(registry, log, messages)
    cols = read_csv_columns(csv_path)
    t = cols["time"]
    event_split_indices(t)
    if any(len(values) != len(t) or not all(map(math.isfinite, values)) for values in cols.values()):
        raise _Refused("RF-RUNTIME", "Native CSV contains a malformed or nonfinite row")
    early = re.search(r"(?i)terminate\(\)|simulation terminated", log) is not None
    # OpenModelica serializes DefaultExperiment and CSV times to decimal.
    time_roundoff = 64 * max(math.ulp(start), math.ulp(stop))
    if (abs(t[0] - start) > time_roundoff or t[-1] > stop + time_roundoff
            or (not early and abs(t[-1] - stop) > time_roundoff)):
        raise _Refused("RF-RUNTIME", "Native time range differs from the requested run")
    if t[-1] > stop:
        t[:] = [min(x, stop) for x in t]

    echoes = next((line for line in log.splitlines() if line.startswith("time=")), "")
    echoed = {name: float(value) for name, value in (part.split("=", 1) for part in echoes.split(",")[1:])}
    values = {k: v for k, v in echoed.items() if math.isfinite(v)}
    for key, node in items.items():
        scalar = node.find("Real")
        if key in values or key in cols or node.attrib.get("aliasVariable") or scalar is None:
            continue
        if node.attrib.get("causality") == "parameter" and "start" in scalar.attrib:
            values[key] = float(scalar.attrib["start"])
    for key, node in items.items():
        field = key
        sign = 1
        while field in items and items[field].attrib.get("aliasVariable"):
            alias = items[field].attrib
            sign *= -1 if alias["alias"] == "negatedAlias" else 1
            field = alias["aliasVariable"]
        if key not in cols and key not in values:
            if field in cols:
                cols[key] = [sign * x for x in cols[field]]
            elif field in values:
                values[key] = sign * values[field]
    units = {key: (node.find("Real").attrib.get("unit", "1"))
             for key, node in items.items() if node.find("Real") is not None
             and node.attrib.get("classType") == "rSta" and key in cols}
    if start == stop and any(
        abs(cols.get(f"der({key})", [values.get(f"der({key})", math.inf)])[0]) > 1e-7
        for key in units
    ):
        raise _Refused("RF-RUNTIME", "Init-only solve did not find a stationary state")
    meta = {"rtol": rtol, "intervals": count, "interval": (stop - start) / count,
            "max_step": max_step, "samples": len(t), "events": [t[i] for i in event_split_indices(t)],
            "termination": {"reason": "TerminateSimulation" if early else "stopTime", "t": t[-1]}}
    return cols, values, echoed, units, meta


def run_verified_simulation(mo_path, *, profile="teach", stop_time=None, intervals=None, rtol=1e-6,
                            min_period=None, overrides=None, mode="simulate", work_dir=None, omc_env=None,
                            registry=None, extra_mo_files=None, strict_trace=True, allow_pack=False,
                            lesson_fidelity=None):
    from .lint import lint_file
    from .registry import eval_expr, load_registry

    path = Path(mo_path).resolve()
    registry = registry if registry is not None else load_registry()
    lesson = lesson_fidelity if lesson_fidelity in {"verified", "failed"} else "pending_review"
    receipt = dict(schema="mp-receipt/1", tier="V",
                   tier_definition="Verified point trajectory: passed G-lint, 10x refinement and G-ledger closure; not certified.",
                   verdict_physical="refused", verdict_lesson=lesson,
                   verdict="refused", refusal=None, toolchain={}, model={"file": path.name, "profile": profile},
                   constants_echo={}, overrides=[], lint={}, messages=[], run={}, refinement={},
                   ledger={}, observables={}, answers=[])
    root = Path(work_dir or SANDBOX_ROOT).resolve()
    invalid_root = not root.is_relative_to(SANDBOX_ROOT.resolve())
    if invalid_root:
        root = SANDBOX_ROOT
    root.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="verified-", dir=root))
    code = "RF-TOOLCHAIN"
    try:
        if invalid_root:
            raise _Refused("RF-TOOLCHAIN", "Work directory must be inside the OpenModelica sandbox")
        env = omc_env or prepare_omc_env()
        if (env.omc_sha256 != PINNED_OMC_SHA256 or env.msl_archive_sha256 != MSL_ARCHIVE_SHA256
                or (omc_env is not None and sha256_file(env.omc) != PINNED_OMC_SHA256)):
            raise _Refused(code, "OpenModelica/MSL pins disagree")
        env.msl_dir.resolve().relative_to(SANDBOX_ROOT.resolve())
        for name in ("TEMP", "TMP", "APPDATA", "LOCALAPPDATA", "OPENMODELICALIBRARY"):
            Path(env.env[name]).resolve().relative_to(SANDBOX_ROOT.resolve())
        receipt["toolchain"] = {"omc_version": "1.27.1", "omc_sha256": env.omc_sha256, "msl_version": "4.1.0",
                                "msl_archive_sha256": env.msl_archive_sha256,
                                "registry_sha256": registry.sha256, "python": platform.python_version(),
                                "code_sha256": {name: sha256_file(Path(__file__).with_name(name))
                                    for name in ("omc.py", "registry.py", "lint.py", "ledger.py", "receipt.py", "cli.py")}}
        effective = folder / path.name
        effective.write_bytes(path.read_bytes())
        receipt["model"]["sha256"] = hashlib.sha256(effective.read_bytes()).hexdigest()
        extras = [Path(f).resolve() for f in extra_mo_files or ()]
        if extras and not allow_pack:
            raise _Refused("RF-CUSTODY", "Additional Modelica sources require the admitted pack")
        if extras:
            receipt["toolchain"]["pack_sha256"] = {f.name: sha256_file(f) for f in extras}
        options = dict(profile=profile, registry=registry, omc_env=env, extra_mo_files=extras, allow_pack=allow_pack)
        code = "RF-STRUCTURE"
        lint = lint_file(effective, run_layer_b=not overrides, strict_trace=strict_trace, **options)
        receipt["lint"] = {"layers": lint.layer_status, "findings": [asdict(f) for f in lint.findings],
                           "warnings": lint.warnings_classified}
        if not lint.ok:
            raise _Refused(lint.refusal, "Authored model failed G-lint")
        parsed = lint.parsed
        simulation_file = effective
        runtime_overrides = {}
        if overrides:
            revised, simulation, runtime_overrides, records = _override_source(
                effective.read_text(encoding="utf-8"), overrides, parsed, registry)
            receipt["overrides"] = records
            effective.write_text(_effective_trace(revised, overrides), encoding="utf-8")
            variant = lint_file(effective, run_layer_b=True, strict_trace=False, **options)
            receipt["lint"]["effective_layers"] = variant.layer_status
            if not variant.ok:
                receipt["lint"]["effective_findings"] = [asdict(x) for x in variant.findings]
                raise _Refused(variant.refusal, "Effective override model failed G-lint")
            simulation_file = folder / "simulation" / path.name
            simulation_file.parent.mkdir()
            simulation_file.write_text(simulation, encoding="utf-8")
            receipt["model"]["effective_sha256"] = hashlib.sha256(effective.read_bytes()).hexdigest()
        receipt["model"].update({"class": parsed.name, "rows_used": lint.rows_used, "trace": parsed.trace})
        start = float(parsed.experiment.get("StartTime", 0))
        stop = float(stop_time if stop_time is not None else parsed.experiment.get("StopTime", 10))
        if mode == "equilibrium":
            start = stop = 0.0
        elif mode != "simulate":
            raise _Refused("RF-SCOPE", f"Unsupported run mode: {mode}")
        if (not all(map(math.isfinite, (start, stop, rtol))) or stop < start or rtol <= 0
                or (intervals is not None and (type(intervals) is not int or intervals <= 0))
                or (min_period is not None and (not math.isfinite(min_period) or min_period <= 0))):
            raise _Refused("RF-SCOPE", "Invalid integration horizon, grid, period, or tolerance")
        duration = stop - start
        requested_spacing = float(parsed.experiment.get("Interval", 0))
        granularity = [duration / 500]
        if min_period:
            granularity.append(min_period / 100)
        if requested_spacing > 0:
            granularity.append(requested_spacing)
        count = max(intervals or 1, math.ceil(duration / min(granularity))) if duration else 1
        step = duration / count
        receipt["run"] = {"solver": "dassl", "mode": mode, "start": start, "stop": stop}
        if mode == "equilibrium":
            receipt["run"]["uniqueness_claimed"] = False
        frames, ledgers = [], {}
        for label, ratio in (("base", 1), ("refined", 10)):
            code = "RF-RUNTIME"
            cols, init, echoed, units, run = _native_run(
                env, registry, [*extras, simulation_file], parsed.name, folder / label,
                start, stop, count * ratio, rtol / ratio, step / ratio, runtime_overrides, receipt["messages"])
            receipt["run"][label] = run
            receipt["run"]["termination"] = run["termination"]
            for record in receipt["overrides"]:
                key, requested = record["param"], record["requested"]
                back = cols[key][-1] if key in cols else echoed.get(key)
                if back is None or not math.isclose(back, requested, rel_tol=1e-12, abs_tol=1e-14):
                    raise _Refused("RF-TOOLCHAIN", f"Override read-back disagrees for {key}: {back!r} vs {requested!r}")
                record["read_back"] = back
                record[label] = back
            code = "RF-LEDGER-ENERGY"
            try:
                ledgers[label] = evaluate_ledger(parsed, registry, cols, init, profile=profile, evaluator=eval_expr)
            except (ValueError, ArithmeticError, KeyError) as exc:
                ledgers[label] = {"ok": False, "refusal": code, "error": str(exc)}
            code = "RF-TRACE"
            observables = evaluate_observables(parsed, registry, cols, init, evaluator=eval_expr)
            frames.append((cols, units, observables))
        receipt["ledger"] = {**ledgers["refined"], "base": ledgers["base"], "gate": "refined"}
        for observable, spec in observables.items():
            receipt["observables"][observable] = {"unit": spec["unit"], "initial": spec["values"][0],
                                                  "final": spec["values"][-1], "min": min(spec["values"]),
                                                  "max": max(spec["values"])}
            receipt["answers"].append({"observable": observable, "t": cols["time"][-1],
                                       "value": spec["values"][-1], "unit": spec["unit"]})
        for frame, frame_units, specs in frames:
            for name, series in specs.items():
                frame["observable:" + name] = series["values"]
                frame_units["observable:" + name] = series["unit"]
        aliases = {"m.s-1": "m/s", "m3.s-1": "m3/s", "kg.s-1": "kg/s", "Hz": "1/s"}
        checks = {k: aliases.get(v, v) for k, v in frames[1][1].items()}
        if not checks and mode == "simulate":
            raise _Refused("RF-REFINEMENT", "No native state or traced observable to compare")
        code = "RF-REFINEMENT"
        receipt["refinement"] = evaluate_refinement(frames[0][0], frames[1][0], checks, rtol=rtol)
        if receipt["run"]["base"]["termination"]["reason"] != receipt["run"]["refined"]["termination"]["reason"]:
            receipt["refinement"].update(ok=False, verdict="fail", refusal="RF-REFINEMENT")
        # S6 (§4.3): ledger residual must not grow beyond absolute + rounding floor under 10x refinement.
        if ledgers["base"].get("ok") and ledgers["refined"].get("ok"):
            def _grew(b, r, floor):
                return r["max_abs_residual"] > max(b["max_abs_residual"] * 1.1, floor + 1e-10 * r["scale"])
            grew = (any(_grew(ledgers["base"]["first_law"][f], ledgers["refined"]["first_law"][f], 1e-4)
                        for f in ("thermal", "mechanical", "hydraulic", "combined"))
                    or _grew(ledgers["base"]["second_law"]["closure"], ledgers["refined"]["second_law"]["closure"], 1e-7)
                    or _grew(ledgers["base"]["mass"]["global"], ledgers["refined"]["mass"]["global"], 1e-7))
            receipt["refinement"]["ledger_non_growing"] = not grew
            if grew:
                receipt["refinement"].update(ok=False, verdict="fail", refusal="RF-REFINEMENT")
        receipt["constants_echo"] = {k: v for k, v in init.items()
            if k in {"g", "g_acc", "p_amb", "p_atm_fhf", "system.p_ambient", "system.g"}
            or k.endswith((".medium.rho", ".medium.cp", ".medium.cv", ".medium.nu", ".medium.lambda", ".medium.R_s"))}
        refusal = ledgers["refined"]["refusal"] or receipt["refinement"]["refusal"]
        if refusal:
            raise _Refused(refusal, "Native verification gate failed")
        receipt["verdict_physical"] = "verified"
        if lesson == "failed":
            raise _Refused("RF-TRACE", "Source-intent review failed")
        receipt["verdict"] = "accepted"
    except Exception as exc:  # noqa: BLE001 - always emit a deterministic refusal receipt
        receipt["refusal"] = exc.code if isinstance(exc, _Refused) else code
        receipt["messages"].append({"text": str(exc), "disposition": "fatal"})
    for item in [*receipt["messages"], *receipt["lint"].get("findings", []),
                 *receipt["lint"].get("warnings", []), *receipt["lint"].get("effective_findings", [])]:
        for key in ("text", "message"):
            if key in item and isinstance(item[key], str):
                item[key] = item[key].replace(folder.as_posix(), "<run>").replace(str(folder), "<run>")
    write_receipt(receipt, folder / "receipt.json")
    return receipt
