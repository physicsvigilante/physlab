"""Run both native resolutions and publish a deterministic verification receipt."""
from __future__ import annotations

import hashlib
import json
import math
import platform
import re
import tempfile
from dataclasses import asdict
from pathlib import Path

from .ledger import evaluate_ledger, evaluate_observables, evaluate_refinement, event_split_indices
from .omc import (PACK_PACKAGE_MO, PINNED_OMC_SHA256, SANDBOX_ROOT, CacheError, compile_model, init_variables,
                  pack_roots, prepare_omc_env, read_csv_columns, read_source, run_bundle, sha256_file, tree_hashes)

MSL_ARCHIVE_SHA256 = "e1c9f6da69f089328917e6ec2b147f4dbf4730eec8683addfe727be40f6ba5e6"
SCHEMA = "physlab-receipt/2"
KERNEL = ("omc.py", "registry.py", "lint.py", "ledger.py", "equations.py", "receipt.py", "cli.py")
_PARAMETER = re.compile(r'(?m)^(\s*)(final\s+)?parameter\s+([\w.]+)\s+(\w+)\s*(?:\((?:"[^"]*"|[^()"])*\))?\s*=\s*([^;]+);')
_NAME = re.compile(r"[A-Za-z_]\w*(?:\.\w+|\[\d+\])*\Z")
_OVERRIDE_REFUSED = re.compile(r"(?im)^.*(?:override.*(?:not found|ignored|not changeable)|not found.*override"
                               r"|not possible to override).*$")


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


def _changeable(bundle):
    """isValueChangeable per parameter from the compiled _init.xml (compiler truth for runtime -override)."""
    return {k: sv.attrib.get("isValueChangeable") == "true" for k, sv in init_variables(bundle.file("_init.xml")).items()}


def _override_source(source, overrides, parsed, changeable):
    """Effective source (every override bound) and simulation source (only non-changeable keys rebuilt)."""
    declarations = {m[4]: m for m in _PARAMETER.finditer(source)}
    runtime, records, edits = {}, [], []
    for key, value in sorted(overrides.items()):
        match = declarations.get(key)
        if not match or match[2] or match[3] in {"Boolean", "Integer"} or type(value) not in (int, float) or not math.isfinite(value):
            raise _Refused("RF-TOOLCHAIN", f"Override requires a finite, non-final scalar Real parameter: {key}")
        rebuild = not changeable.get(key, False)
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


def _warnings(registry, diagnostics, messages):
    for line in diagnostics.splitlines():
        if "Warning:" not in line and not re.search(r"\|\s*warning\s*\|", line, re.I):
            continue
        classification = registry.classify_warning(line)
        messages.append(classification)
        if classification["disposition"] != "record":
            raise _Refused(classification.get("refusal") or "RF-WARNING", line.strip())


def _native_run(env, registry, files, model, folder, start, stop, count, rtol, max_step, overrides, messages,
                stationary=True):
    """Compile once (content-addressed bundle) and run the cached executable on one grid."""
    *extras, source_file = files
    try:
        bundle = compile_model(env, model, read_source(source_file), extras)
        diagnostics = bundle.build_output
        _warnings(registry, diagnostics, messages)
        if not bundle.built or "Error:" in diagnostics:
            raise _Refused("RF-FLAT", diagnostics.strip())
        items = init_variables(bundle.file("_init.xml"))
    except CacheError as exc:
        raise _Refused("RF-TOOLCHAIN", str(exc)) from exc
    parameters = [k for k, v in items.items() if v.attrib.get("variability") in {"parameter", "constant"}
                  and v.find("Real") is not None and _NAME.fullmatch(k)]
    proc, _, csv_path = run_bundle(env, bundle, folder, start, stop, count, rtol, max_step, overrides, parameters)
    log = proc.stdout + "\n" + proc.stderr
    override_warning = _OVERRIDE_REFUSED.search(log)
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
    if stationary and start == stop and any(
        abs(cols.get(f"der({key})", [values.get(f"der({key})", math.inf)])[0]) > 1e-7
        for key in units
    ):
        raise _Refused("RF-RUNTIME", "Init-only solve did not find a stationary state")
    meta = {"rtol": rtol, "intervals": count, "interval": (stop - start) / count,
            "max_step": max_step, "samples": len(t), "events": [t[i] for i in event_split_indices(t)],
            "termination": {"reason": "TerminateSimulation" if early else "stopTime", "t": t[-1]}}
    return cols, values, echoed, units, meta


def _auto(parsed, registry):
    """OD-8: the authored graph and SI parameter table, derived deterministically (no authoring burden)."""
    si = registry.meta.get("si_types", {})
    value = lambda v: v if isinstance(v, (bool, str)) or (isinstance(v, (int, float)) and math.isfinite(v)) else None
    unit = lambda p: p["mods"].get("unit", "").strip('"') or si.get(p["type"].removeprefix("Modelica.Units.SI."))
    return ({"components": {n: c.type_path for n, c in parsed.components.items()},
             "connections": [list(pair) for pair in parsed.connections]},
            {n: {"type": p["type"], "binding": p["binding"], "final": p["final"], "unit": unit(p),
                 "value": value(parsed.param_values.get(n))} for n, p in parsed.parameters.items()})


def attach_review(receipt, record):
    """Bind a physlab-review/1 record (G-review, Verdict 2) to a receipt: deterministic and stale-proof."""
    want = {"model_sha256": receipt["model"].get("sha256"), "effective_sha256": receipt["model"].get("effective_sha256"),
            "math_sha256": (receipt.get("math") or {}).get("sha256")}
    got = record.get("inputs_sha256") if isinstance(record, dict) else None
    if (not isinstance(got, dict) or record.get("schema") != "physlab-review/1" or record.get("origin") != "llm_review"
            or record.get("verdict") not in ("verified", "failed") or not got.get("prompt_sha256")
            or any(v is None or got.get(k) != v for k, v in want.items())):
        receipt.update(verdict="refused", refusal="RF-TOOLCHAIN")
        receipt["messages"].append({"text": "G-review record does not match this receipt (stale or tampered)",
                                    "disposition": "fatal"})
    else:
        receipt.update(review=record, verdict_lesson=record["verdict"])
        if receipt["verdict_physical"] == "verified":
            receipt.update(verdict="accepted" if record["verdict"] == "verified" else "refused",
                           refusal=None if record["verdict"] == "verified" else "RF-TRACE")
    receipt["receipt_sha256"] = hashlib.sha256(canonical_json(receipt).encode("utf-8")).hexdigest()
    return receipt


def _read_back(records, cols, echoed, label):
    """Per-parameter override read-back assertion (fail closed: RF-TOOLCHAIN)."""
    for record in records:
        key, requested = record["param"], record["requested"]
        back = cols[key][-1] if key in cols else echoed.get(key)
        if back is None or not math.isclose(back, requested, rel_tol=1e-12, abs_tol=1e-14):
            raise _Refused("RF-TOOLCHAIN", f"Override read-back disagrees for {key}: {back!r} vs {requested!r}")
        record["read_back"] = record[label] = back


def _extras(extra_mo_files, allow_pack):
    """Extra Modelica sources (default: the admitted pack under --allow-pack); custody-checked."""
    extras = [Path(f).resolve() for f in (extra_mo_files if extra_mo_files is not None else [PACK_PACKAGE_MO] * allow_pack)]
    if extras and not allow_pack:
        raise _Refused("RF-CUSTODY", "Additional Modelica sources require the admitted pack")
    return extras


def _author(effective, source, overrides, record, *, strict_trace, mode, options):
    """G-lint of the authored model (Layer B builds its bundle), then override routing: changeable keys reuse that
    bundle via -override, structural ones are cold-rebuilt through Layer B. Fills record["lint"], ["overrides"] and
    ["model"]["effective_sha256"]; returns the route, or raises _Refused."""
    from .lint import lint_file, lint_source

    lint = lint_file(effective, run_layer_b=True, strict_trace=strict_trace, mode=mode, **options)
    record["lint"] = {"layers": lint.layer_status, "findings": [asdict(f) for f in lint.findings],
                      "warnings": lint.warnings_classified, "advisories": [asdict(f) for f in lint.advisories]}
    if not lint.ok:
        raise _Refused(lint.refusal, "Authored model failed G-lint")
    route = {"lint": lint, "parsed": lint.parsed, "bundle": lint.bundle, "simulation": source, "runtime": {}}
    if overrides:
        revised, route["simulation"], route["runtime"], record["overrides"] = _override_source(
            source, overrides, lint.parsed, _changeable(lint.bundle))
        effective.write_bytes(revised.encode("utf-8"))
        record["model"]["effective_sha256"] = hashlib.sha256(revised.encode("utf-8")).hexdigest()
        variant = lint_file(effective, run_layer_b=False, strict_trace=False, overridden=set(overrides), mode=mode, **options)
        # Changeable keys reuse the authored model's compiled bundle (its Layer B); B-04 is re-checked on the echo.
        record["lint"]["effective_layers"] = {**variant.layer_status, "B": lint.layer_status["B"]}
        if variant.ok and any(r["rebuild"] for r in record["overrides"]):  # structural keys: cold rebuild (Layer B)
            variant = lint_source(route["simulation"], file_path=str(effective), run_layer_b=True, strict_trace=False,
                                  overridden=set(overrides), mode=mode, **options)
            record["lint"]["effective_layers"] = variant.layer_status
            route["bundle"] = variant.bundle
        if not variant.ok:
            record["lint"]["effective_findings"] = [asdict(x) for x in variant.findings]
            raise _Refused(variant.refusal, "Effective override model failed G-lint")
    return route


def _echo_bounds(route, registry, values):
    """B-04 on a run's echoed resolved values (only needed when changeable keys skipped a Layer-B rebuild)."""
    from .lint import resolved_bounds

    violations = resolved_bounds(route["parsed"], registry, values, set(route["parsed"].trace["tags"])) if route["runtime"] else []
    if violations:
        raise _Refused("RF-BOUND", "B-04: " + "; ".join(violations))


def extract_equations(mo_path, *, profile="teach", overrides=None, extra_mo_files=None, allow_pack=False,
                      strict_trace=True, solver=False, mathml=False, registry=None, omc_env=None, work_dir=None):
    """`physlab equations`: physlab-math/1 without a full simulation, through the same G-lint, custody and override
    checks as a verified run. Evaluated values come from an init-only run (start = stop) of the cached executable."""
    from .equations import build_math
    from .registry import load_registry

    registry = registry or load_registry(profile=profile)
    path = Path(mo_path).resolve()
    record = {"lint": {}, "overrides": [], "model": {}}
    root = Path(work_dir or SANDBOX_ROOT).resolve()
    if not root.is_relative_to(SANDBOX_ROOT.resolve()):  # N-3: same containment as run_verified_simulation
        return {"ok": False, "refusal": "RF-TOOLCHAIN", "overrides": [],
                "findings": [{"message": "Work directory must be inside the OpenModelica sandbox"}]}
    folder = Path(tempfile.mkdtemp(prefix="equations-", dir=root))
    try:
        env = omc_env or prepare_omc_env()
        extras = _extras(extra_mo_files, allow_pack)
        source = read_source(path)
        effective = folder / path.name
        effective.write_bytes(source.encode("utf-8"))
        sha = record["model"]["effective_sha256"] = hashlib.sha256(source.encode("utf-8")).hexdigest()
        options = dict(profile=profile, registry=registry, omc_env=env, extra_mo_files=extras, allow_pack=allow_pack)
        route = _author(effective, source, overrides, record, strict_trace=strict_trace, mode=None, options=options)
        simulation = folder / "simulation" / path.name
        simulation.parent.mkdir()
        simulation.write_bytes(route["simulation"].encode("utf-8"))
        cols, values, echoed, _, _ = _native_run(env, registry, [*extras, simulation], route["parsed"].name,
                                                 folder / "init", 0.0, 0.0, 1, 1e-6, None, route["runtime"], [],
                                                 stationary=False)
        _read_back(record["overrides"], cols, echoed, "init")
        _echo_bounds(route, registry, values)
        bundle = compile_model(env, route["parsed"].name, route["simulation"], extras, mathml=True) if mathml else route["bundle"]
        provenance = {"omc_version": "1.27.1", "omc_sha256": env.omc_sha256, "msl_version": "4.1.0", "model_sha256": sha,
                      "effective_sha256": record["model"]["effective_sha256"]}
        doc = build_math(bundle, route["parsed"], registry, values=values, overrides=record["overrides"],
                         provenance=provenance, solver=solver)
    except (_Refused, CacheError) as exc:
        lint = record["lint"]
        return {"ok": False, "refusal": getattr(exc, "code", "RF-TOOLCHAIN"), "overrides": record["overrides"],
                "findings": lint.get("effective_findings") or lint.get("findings") or [{"message": str(exc)}]}
    return {"ok": True, "refusal": None, "math": doc, "overrides": record["overrides"],
            "dae_flat_xml": str(bundle.file("_dae_flat.xml")),
            "dae_flat_mathml_xml": str(bundle.file("_dae_flat_mathml.xml")) if mathml else None}


def run_verified_simulation(mo_path, *, profile="teach", stop_time=None, intervals=None, rtol=1e-6,
                            min_period=None, overrides=None, mode="simulate", work_dir=None, omc_env=None,
                            registry=None, extra_mo_files=None, strict_trace=True, allow_pack=False,
                            lesson_fidelity=None, require_review=False, solver=False, run_dir=None):
    """Verify one authored model. `run_dir` (inside the sandbox) pins the run directory; by default a fresh
    `verified-*` directory is created under `work_dir`."""
    from .equations import build_math, write_math
    from .registry import eval_expr, load_registry

    path = Path(mo_path).resolve()
    registry = registry if registry is not None else load_registry(profile=profile)
    lesson = lesson_fidelity if lesson_fidelity in {"verified", "failed"} else "pending_review"
    receipt = dict(schema=SCHEMA, tier="V",
                   tier_definition="Verified point trajectory: passed G-lint, 10x refinement and G-ledger closure; not certified.",
                   verdict_physical="refused", verdict_lesson=lesson,
                   verdict="refused", refusal=None, toolchain={}, model={"file": path.name, "profile": profile},
                   constants_echo={}, overrides=[], lint={}, messages=[], run={}, refinement={},
                   ledger={}, observables={}, answers=[], math=None, review=None)
    root = Path(run_dir or work_dir or SANDBOX_ROOT).resolve()
    invalid_root = not root.is_relative_to(SANDBOX_ROOT.resolve())
    if invalid_root:
        root, run_dir = SANDBOX_ROOT, None
    root.mkdir(parents=True, exist_ok=True)
    folder = root if run_dir else Path(tempfile.mkdtemp(prefix="verified-", dir=root))
    code, state = "RF-TOOLCHAIN", {}

    def emit_math(values=None):
        provenance = {"omc_version": "1.27.1", "omc_sha256": receipt["toolchain"].get("omc_sha256"), "msl_version": "4.1.0",
                      "model_sha256": receipt["model"].get("sha256"), "effective_sha256": receipt["model"].get("effective_sha256")}
        doc = build_math(state["bundle"], state["parsed"], registry, values=values, overrides=receipt["overrides"],
                         observed=receipt["observables"], provenance=provenance, solver=solver)
        receipt["math"] = write_math(folder, state["bundle"], doc)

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
                                "code_sha256": {name: sha256_file(Path(__file__).with_name(name)) for name in KERNEL}}
        source = read_source(path)
        effective = folder / path.name
        effective.write_bytes(source.encode("utf-8"))
        receipt["model"]["sha256"] = receipt["model"]["effective_sha256"] = hashlib.sha256(source.encode("utf-8")).hexdigest()
        extras = _extras(extra_mo_files, allow_pack)
        if extras:
            receipt["toolchain"]["pack_sha256"] = tree_hashes(pack_roots(extras))
        options = dict(profile=profile, registry=registry, omc_env=env, extra_mo_files=extras, allow_pack=allow_pack)
        code = "RF-STRUCTURE"
        route = _author(effective, source, overrides, receipt, strict_trace=strict_trace, mode=mode, options=options)
        lint, parsed = route["lint"], route["parsed"]
        state.update(bundle=route["bundle"], parsed=parsed)
        auto_graph, auto_params = _auto(parsed, registry)
        receipt["model"].update({"class": parsed.name, "rows_used": lint.rows_used, "trace": parsed.trace,
                                 "auto_graph": auto_graph, "auto_params": auto_params})
        simulation_file = effective
        if overrides:
            simulation_file = folder / "simulation" / path.name
            simulation_file.parent.mkdir()
            simulation_file.write_bytes(route["simulation"].encode("utf-8"))
        code = "RF-TOOLCHAIN"
        emit_math()
        start = float(parsed.experiment.get("StartTime", 0))
        annotated = parsed.experiment.get("StopTime")
        stop = float(stop_time if stop_time is not None else annotated if annotated is not None else 10)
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
        receipt["run"] = {"solver": "dassl", "mode": mode, "start": start, "stop": stop}
        if mode == "simulate" and stop_time is not None and stop_time != annotated:
            receipt["run"]["horizon_override"] = {"annotation": annotated, "requested": stop_time}
        if mode == "equilibrium":
            receipt["run"]["uniqueness_claimed"] = False
        frames, ledgers, echo = [], {}, None
        for label, ratio, n in (("base", 1, count + bool(duration)), ("refined", 10, 10 * count)):  # N-16: incommensurate grids
            code = "RF-RUNTIME"
            cols, init, echoed, units, run = _native_run(
                env, registry, [*extras, simulation_file], parsed.name, folder / label,
                start, stop, n, rtol / ratio, (stop - start) / n, route["runtime"], receipt["messages"])
            receipt["run"][label] = run
            receipt["run"]["termination"] = run["termination"]
            echo = echo or init
            _read_back(receipt["overrides"], cols, echoed, label)
            _echo_bounds(route, registry, init)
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
        receipt["refinement"] = evaluate_refinement(frames[0][0], frames[1][0], checks, rtol=rtol,
                                                    floors=registry.meta.get("floors") or None)
        if receipt["run"]["base"]["termination"]["reason"] != receipt["run"]["refined"]["termination"]["reason"]:
            receipt["refinement"].update(ok=False, verdict="fail", refusal="RF-REFINEMENT")
        # S6 (§4.3): ledger residual must not grow beyond absolute + rounding floor under 10x refinement.
        if "first_law" in ledgers["base"] and "first_law" in ledgers["refined"]:
            def _grew(b, r, floor):
                return r["max_abs_residual"] > max(b["max_abs_residual"], floor + 1e-10 * r["scale"])
            grew = (any(_grew(ledgers["base"]["first_law"][f], ledgers["refined"]["first_law"][f], 1e-4)
                        for f in ledgers["refined"]["first_law"])
                    or _grew(ledgers["base"]["second_law"]["closure"], ledgers["refined"]["second_law"]["closure"], 1e-7)
                    or _grew(ledgers["base"]["mass"]["global"], ledgers["refined"]["mass"]["global"], 1e-7))
            receipt["refinement"]["ledger_non_growing"] = not grew
            if grew:
                receipt["refinement"].update(ok=False, verdict="fail", refusal="RF-REFINEMENT")
        receipt["constants_echo"] = {k: v for k, v in init.items()
            if k in {"g", "g_acc", "p_amb", "p_atm_fhf", "system.p_ambient", "system.g"}
            or k.endswith((".medium.rho", ".medium.cp", ".medium.cv", ".medium.nu", ".medium.lambda", ".medium.R_s"))}
        code = "RF-TOOLCHAIN"
        emit_math(echo)
        refusal = ledgers["refined"]["refusal"] or receipt["refinement"]["refusal"]
        if refusal:
            raise _Refused(refusal, "Native verification gate failed")
        receipt["verdict_physical"] = "verified"
        if lesson == "failed":
            raise _Refused("RF-TRACE", "Source-intent review failed")
        receipt["verdict"] = "pending_review" if require_review and lesson != "verified" else "accepted"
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
