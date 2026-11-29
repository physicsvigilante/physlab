"""Independent R3a oracle comparator for PhysLab M-next-2 Slice B.

Called unchanged by both `tests/r3a_oracles/test_r3a_oracles.py` and Opus's
`tests/test_r3a_electrical.py`.

Implements:
  - |sim - oracle| <= a_z + 2e-4 * S_z per observable on the refined trajectory
  - event-aware span interpolation (never interpolates across discontinuous jumps)
  - equilibrium single-point checks
  - receipt physical verdict, refinement, and `ledger_expectations` verification
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from physlab.ledger import event_split_indices
from physlab.omc import init_variables, read_csv_columns
from physlab.registry import eval_expr

ROOT = Path(__file__).resolve().parents[2]
ORACLES_DIR = ROOT / "benchmarks" / "r3a" / "oracles"
DEFAULT_RTOL = 2e-4
DEFAULT_A_Z: dict[str, float] = {
    "V": 1e-6,
    "A": 1e-6,
    "W": 1e-5,
    "J": 1e-4,
    "K": 1e-6,
    "m": 1e-7,
    "m/s": 1e-7,
    "N": 1e-5,
    "Ohm": 1e-6,
    "1": 1e-7,
    "s": 1e-6,
}


def _resolve_run_dir(run_dir: Path, model_class: str) -> Path:
    run_dir = Path(run_dir)
    if (run_dir / "refined" / f"{model_class}_res.csv").is_file():
        return run_dir
    vdirs = sorted(run_dir.glob("verified-*"), key=lambda p: p.stat().st_mtime)
    for cand in reversed(vdirs):
        if (cand / "refined" / f"{model_class}_res.csv").is_file():
            return cand
    return run_dir


def _load_math_env(
    run_dir: Path,
    model_class: str,
    receipt: dict[str, Any],
) -> tuple[dict[str, float], dict[str, tuple[int, str]]]:
    """Load and verify OMC-evaluated Real parameters and signed aliases from run_dir/math.json.

    Fails closed if receipt.math metadata is missing, math.json is missing/unreadable/corrupt,
    its SHA-256 disagrees with receipt['math']['sha256'], schema/provenance invariants fail,
    or parameter/alias entries are malformed or non-finite.
    """
    math_meta = receipt.get("math")
    if not isinstance(math_meta, dict):
        raise ValueError("Receipt missing 'math' metadata (physlab-math/1 required)")
    if math_meta.get("schema") != "physlab-math/1":
        raise ValueError(f"Unsupported receipt.math schema: {math_meta.get('schema')!r}")
    rel_path = math_meta.get("path")
    expected_sha = math_meta.get("sha256")
    if not isinstance(rel_path, str) or not rel_path or not isinstance(expected_sha, str) or not expected_sha:
        raise ValueError("Receipt 'math' metadata missing 'path' or 'sha256'")

    root_resolved = run_dir.resolve()
    math_path = (run_dir / rel_path).resolve()
    if not math_path.is_relative_to(root_resolved):
        raise ValueError(f"math.json path escapes run_dir: {rel_path!r}")
    if not math_path.is_file():
        raise FileNotFoundError(f"Missing math.json artifact: {math_path}")

    raw = math_path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if actual_sha != expected_sha:
        raise ValueError(f"math.json SHA-256 mismatch: file={actual_sha}, receipt={expected_sha}")

    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Malformed math.json: {exc}") from exc
    if not isinstance(doc, dict) or doc.get("schema") != "physlab-math/1":
        got = doc.get("schema") if isinstance(doc, dict) else type(doc).__name__
        raise ValueError(f"Invalid physlab-math/1 document schema: {got!r}")

    prov = doc.get("provenance")
    if not isinstance(prov, dict):
        raise ValueError("math.json missing 'provenance' object")
    if prov.get("model_class") != model_class:
        raise ValueError(f"math.json model_class mismatch: {prov.get('model_class')!r} != {model_class!r}")
    if prov.get("evaluated_values") != "run -output echo":
        raise ValueError(
            f"math.json parameters were not populated from runtime -output echo: {prov.get('evaluated_values')!r}"
        )
    if prov.get("authoritative_extracted_only") is not True or prov.get("contains_llm_derivations") is not False:
        raise ValueError("math.json provenance invariants violated")

    raw_params = doc.get("parameters")
    raw_aliases = doc.get("aliases")
    if not isinstance(raw_params, list) or not isinstance(raw_aliases, list):
        raise ValueError("math.json missing 'parameters' or 'aliases' list")

    values: dict[str, float] = {}
    for entry in raw_params:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"]:
            raise ValueError(f"Malformed parameter entry in math.json: {entry!r}")
        name = entry["name"]
        val = entry.get("value")
        ptype = entry.get("type")
        if val is None or isinstance(val, (bool, str)):
            # Non-numeric or un-evaluated parameter: leave absent so numeric references fail closed.
            continue
        if isinstance(val, (int, float)):
            fval = float(val)
            if not math.isfinite(fval):
                raise ValueError(f"Non-finite parameter value in math.json for {name!r}: {val!r}")
            if ptype in (None, "Real", "Integer"):
                values[name] = fval
        else:
            raise ValueError(f"Unsupported parameter value type in math.json for {name!r}: {val!r}")

    aliases: dict[str, tuple[int, str]] = {}
    for entry in raw_aliases:
        if not isinstance(entry, dict):
            raise ValueError(f"Malformed alias entry in math.json: {entry!r}")
        name = entry.get("name")
        target = entry.get("target")
        sign = entry.get("sign")
        if (
            not isinstance(name, str)
            or not name
            or not isinstance(target, str)
            or not target
            or type(sign) is not int
            or sign not in (1, -1)
        ):
            raise ValueError(f"Malformed alias entry in math.json: {entry!r}")
        # Boolean negation aliases (e.g., "not sw.control") are not numeric variable targets.
        if target.startswith("not "):
            continue
        aliases[name] = (sign, target)

    return values, aliases


def _load_refined_env(
    run_dir: Path,
    model_class: str,
    receipt: dict[str, Any],
) -> tuple[dict[str, list[float]], dict[str, float]]:
    """Read refined CSV + _init.xml + verified math.json and expand signed Real aliases (fail-closed)."""
    csv_path = run_dir / "refined" / f"{model_class}_res.csv"
    xml_path = run_dir / "refined" / f"{model_class}_init.xml"
    if not csv_path.is_file():
        raise FileNotFoundError(f"Missing refined CSV: {csv_path}")
    if not xml_path.is_file():
        raise FileNotFoundError(f"Missing refined _init.xml: {xml_path}")
    cols = read_csv_columns(csv_path)
    if "time" not in cols or not cols["time"]:
        raise ValueError(f"Refined CSV missing 'time' series: {csv_path}")

    values, math_aliases = _load_math_env(run_dir, model_class, receipt)
    items = init_variables(xml_path)
    has_overrides = bool(receipt.get("overrides"))

    for key, node in items.items():
        scalar = node.find("Real")
        if key in cols or node.attrib.get("aliasVariable") or scalar is None:
            continue
        if node.attrib.get("causality") == "parameter" and "start" in scalar.attrib:
            start_val = float(scalar.attrib["start"])
            if not math.isfinite(start_val):
                raise ValueError(f"Non-finite _init.xml start value for parameter {key!r}")
            if key in values:
                if not has_overrides and not math.isclose(values[key], start_val, rel_tol=1e-12, abs_tol=1e-14):
                    raise ValueError(
                        f"Parameter {key!r} disagrees between math.json ({values[key]!r}) "
                        f"and _init.xml ({start_val!r})"
                    )
            else:
                values[key] = start_val

    alias_map: dict[str, tuple[int, str]] = dict(math_aliases)
    for key, node in items.items():
        if node.find("Real") is None:
            continue
        target = node.attrib.get("aliasVariable")
        if not target:
            continue
        sign = -1 if node.attrib.get("alias") == "negatedAlias" else 1
        if key in alias_map and alias_map[key] != (sign, target):
            raise ValueError(
                f"Real alias {key!r} disagrees between math.json ({alias_map[key]!r}) "
                f"and _init.xml ({(sign, target)!r})"
            )
        alias_map[key] = (sign, target)

    for key in alias_map:
        field = key
        sign = 1
        seen: set[str] = set()
        while field in alias_map:
            if field in seen:
                raise ValueError(f"Cyclic alias chain involving {key!r}")
            seen.add(field)
            step_sign, field = alias_map[field]
            sign *= step_sign
        if key not in cols and key not in values:
            if field in cols:
                cols[key] = [sign * x for x in cols[field]]
            elif field in values:
                values[key] = sign * values[field]

    return cols, values


def _eval_observable(expr: str, cols: dict[str, list[float]], init_values: dict[str, float]) -> list[float]:
    t = cols["time"]
    env: dict[str, Any] = {**init_values, **cols}
    val = eval_expr(expr, env, time=t, events=event_split_indices(t))
    series = val if isinstance(val, list) else [float(val)] * len(t)
    if len(series) != len(t) or any(not math.isfinite(x) for x in series):
        raise ValueError(f"Non-finite or malformed evaluated series for {expr!r}")
    return series


def _interpolate_span(t: list[float], y: list[float], lo: int, hi: int, tk: float) -> float:
    if tk <= t[lo]:
        return y[lo]
    if tk >= t[hi - 1]:
        return y[hi - 1]
    a, b = lo, hi - 1
    while b - a > 1:
        mid = (a + b) // 2
        if t[mid] <= tk:
            a = mid
        else:
            b = mid
    dt = t[b] - t[a]
    return y[a] if dt <= 0.0 else y[a] + (y[b] - y[a]) * (tk - t[a]) / dt


def _eval_continuous_at(t: list[float], y: list[float], spans: list[tuple[int, int]], tk: float) -> list[float]:
    """Evaluate y(tk) within matching smooth span(s), returning both sides if tk lands on a split."""
    hits: list[float] = []
    for lo, hi in spans:
        if t[lo] <= tk <= t[hi - 1]:
            hits.append(_interpolate_span(t, y, lo, hi, tk))
    if not hits:
        # Clamp to nearest span endpoint (should only occur at tiny floating-point roundoff on t0/t1)
        if tk < t[0]:
            hits.append(y[0])
        elif tk > t[-1]:
            hits.append(y[-1])
        else:
            # tk fell strictly inside a gap between spans (impossible for non-decreasing t, guard anyway)
            hits.append(_interpolate_span(t, y, 0, len(t), tk))
    return hits


def _check_ledger_expectations(expectations: list[str], ledger: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    checks: dict[str, Any] = {}
    all_ok = bool(ledger.get("ok"))
    checks["ledger.ok"] = {"ok": bool(ledger.get("ok")), "detail": f"verdict={ledger.get('verdict')!r}, refusal={ledger.get('refusal')!r}"}
    first_law = ledger.get("first_law") or {}
    second_law = ledger.get("second_law") or {}
    momentum = ledger.get("momentum") or {}

    for exp in expectations:
        if exp.startswith("first_law."):
            fam = exp.split(".", 1)[1]
            entry = first_law.get(fam)
            ok = isinstance(entry, dict) and bool(entry.get("ok"))
            detail = (
                f"max_abs_residual={entry.get('max_abs_residual')}, limit={entry.get('limit')}"
                if isinstance(entry, dict)
                else f"missing first_law.{fam}"
            )
            checks[exp] = {"ok": ok, "detail": detail}
            all_ok &= ok
        elif exp == "momentum":
            ok = bool(momentum) and all(isinstance(v, dict) and bool(v.get("ok")) for v in momentum.values())
            checks[exp] = {"ok": ok, "detail": f"entries={sorted(momentum.keys())}"}
            all_ok &= ok
        elif exp == "second_law.nontrivial":
            closure = second_law.get("closure") or {}
            elems = second_law.get("elements") or {}
            ok = (
                bool(closure.get("ok"))
                and second_law.get("trivial") is False
                and all(isinstance(v, dict) and bool(v.get("ok")) for v in elems.values())
            )
            checks[exp] = {
                "ok": ok,
                "detail": f"trivial={second_law.get('trivial')}, closure_ok={closure.get('ok')}, sigma_min={second_law.get('sigma_min')}",
            }
            all_ok &= ok
        elif exp == "second_law.trivial":
            closure = second_law.get("closure") or {}
            ok = bool(closure.get("ok")) and second_law.get("trivial") is True
            checks[exp] = {"ok": ok, "detail": f"trivial={second_law.get('trivial')}, closure_ok={closure.get('ok')}"}
            all_ok &= ok
        elif exp == "second_law":
            closure = second_law.get("closure") or {}
            elems = second_law.get("elements") or {}
            ok = bool(closure.get("ok")) and all(isinstance(v, dict) and bool(v.get("ok")) for v in elems.values())
            checks[exp] = {"ok": ok, "detail": f"closure_ok={closure.get('ok')}, sigma_min={second_law.get('sigma_min')}"}
            all_ok &= ok
        else:
            checks[exp] = {"ok": False, "detail": f"unknown ledger expectation {exp!r}"}
            all_ok = False
    return all_ok, checks


def compare(case: dict[str, Any], receipt: dict[str, Any], run_dir: Path) -> dict[str, Any]:
    """Compare one verified physlab run against its independent R3a oracle and ledger expectations."""
    case_id = str(case["id"])
    model_class = str(case["class"])
    mode = str(case.get("mode", "simulate"))
    errors: list[str] = []

    verdict_ok = (
        receipt.get("verdict_physical") == "verified"
        and receipt.get("refusal") is None
        and bool((receipt.get("refinement") or {}).get("ok"))
    )
    if not verdict_ok:
        errors.append(
            f"receipt not physically verified: verdict_physical={receipt.get('verdict_physical')!r}, "
            f"refusal={receipt.get('refusal')!r}, refinement_ok={(receipt.get('refinement') or {}).get('ok')!r}"
        )

    ledger_ok, ledger_checks = _check_ledger_expectations(
        list(case.get("ledger_expectations") or []),
        receipt.get("ledger") or {},
    )
    if not ledger_ok:
        bad_ledgers = [k for k, v in ledger_checks.items() if not v["ok"]]
        errors.append(f"ledger expectations failed: {bad_ledgers}")

    oracle_rel = Path(case["oracle"])
    oracle_path = oracle_rel if oracle_rel.is_absolute() else (ORACLES_DIR / oracle_rel)
    oracle = json.loads(oracle_path.read_text(encoding="utf-8"))
    ref_t: list[float] = [float(x) for x in oracle["t"]]
    ref_series: dict[str, list[float]] = oracle["series"]
    ref_scales: dict[str, float] = oracle["S_z"]

    tol_cfg = case.get("tolerance") or {}
    rtol = float(tol_cfg.get("rtol", DEFAULT_RTOL))
    a_z_map = {**DEFAULT_A_Z, **(tol_cfg.get("a_z") or {})}
    a_s = float(a_z_map["s"])

    resolved_dir = _resolve_run_dir(Path(run_dir), model_class)
    obs_results: dict[str, Any] = {}
    event_checks: list[dict[str, Any]] = []
    events_ok = True
    observables_ok = True

    try:
        cols, init_vals = _load_refined_env(resolved_dir, model_class, receipt)
    except Exception as exc:
        errors.append(str(exc))
        return {
            "ok": False,
            "case_id": case_id,
            "verdict_ok": verdict_ok,
            "ledger_ok": ledger_ok,
            "ledger_checks": ledger_checks,
            "observables_ok": False,
            "observables": obs_results,
            "events_ok": False,
            "event_checks": event_checks,
            "errors": errors,
        }

    sim_t = cols["time"]
    r_splits = event_split_indices(ref_t)
    s_splits = event_split_indices(sim_t)
    r_spans = list(zip([0, *r_splits], [*r_splits, len(ref_t)]))
    s_spans = list(zip([0, *s_splits], [*s_splits, len(sim_t)]))

    # Check time horizon
    t_start_err = abs(sim_t[0] - ref_t[0])
    t_end_err = abs(sim_t[-1] - ref_t[-1])
    t_end_lim = a_s + rtol * max(ref_t[-1] - ref_t[0], 1e-6)
    if t_start_err > a_s or t_end_err > t_end_lim:
        events_ok = False
        errors.append(
            f"time horizon mismatch: sim=[{sim_t[0]}, {sim_t[-1]}], oracle=[{ref_t[0]}, {ref_t[-1]}]"
        )

    # Match explicit discontinuous oracle event splits (e.g., E2 and E5 switch closing at t_sw)
    matched_sim_splits: list[int] = []
    if r_splits:
        interior_s = [i for i in s_splits if 0 < i < len(sim_t) and sim_t[i - 1] == sim_t[i]]
        prev_t = ref_t[0]
        for r_idx in r_splits:
            t_ev = ref_t[r_idx]
            span_dur = max(t_ev - prev_t, 1e-6)
            ev_lim = a_s + rtol * span_dur
            if not interior_s:
                events_ok = False
                event_checks.append({"oracle_t": t_ev, "sim_t": None, "err_s": math.inf, "limit_s": ev_lim, "ok": False})
                errors.append(f"missing simulation event near t={t_ev}")
                continue
            best_i = min(interior_s, key=lambda idx: abs(sim_t[idx] - t_ev))
            ev_err = abs(sim_t[best_i] - t_ev)
            ev_ok = ev_err <= ev_lim
            event_checks.append({"oracle_t": t_ev, "sim_t": sim_t[best_i], "err_s": ev_err, "limit_s": ev_lim, "ok": ev_ok})
            if not ev_ok:
                events_ok = False
                errors.append(f"event time mismatch at t={t_ev}: sim={sim_t[best_i]}, err={ev_err} > {ev_lim}")
            matched_sim_splits.append(best_i)
            prev_t = t_ev

    matched_s_spans = (
        list(zip([0, *matched_sim_splits], [*matched_sim_splits, len(sim_t)]))
        if r_splits and len(matched_sim_splits) == len(r_splits)
        else s_spans
    )

    rec_obs = receipt.get("observables") or {}
    for obs in case["observables"]:
        name = obs["name"]
        unit = obs["unit"]
        expr = obs.get("expr")
        if name not in ref_series:
            observables_ok = False
            errors.append(f"oracle missing observable {name!r}")
            continue
        if name not in rec_obs:
            observables_ok = False
            errors.append(f"receipt missing declared observable {name!r}")
        elif rec_obs[name].get("unit") != unit:
            observables_ok = False
            errors.append(f"observable {name!r} unit mismatch: receipt={rec_obs[name].get('unit')!r}, spec={unit!r}")

        try:
            sim_y = _eval_observable(expr, cols, init_vals) if expr else cols[name]
        except Exception as exc:
            observables_ok = False
            obs_results[name] = {"ok": False, "unit": unit, "error": str(exc)}
            errors.append(f"failed to evaluate observable {name!r} ({expr!r}): {exc}")
            continue

        ref_y = ref_series[name]
        a_z = float(a_z_map[unit])
        s_z = float(ref_scales[name])
        limit = a_z + rtol * s_z

        max_err = 0.0
        worst_t = ref_t[0]

        if mode == "equilibrium" or len(ref_t) == 1:
            for sv in (sim_y[0], sim_y[-1]):
                err = abs(sv - ref_y[0])
                if err > max_err:
                    max_err = err
                    worst_t = ref_t[0]
        elif r_splits and len(matched_s_spans) == len(r_spans):
            # Strict span-by-span comparison across discontinuous events (left/right limits + interior)
            for (slo, shi), (rlo, rhi) in zip(matched_s_spans, r_spans):
                # Left and right endpoints of each smooth span
                for s_idx, r_idx in ((slo, rlo), (shi - 1, rhi - 1)):
                    err = abs(sim_y[s_idx] - ref_y[r_idx])
                    if err > max_err:
                        max_err = err
                        worst_t = ref_t[r_idx]
                for r_idx in range(rlo + 1, rhi - 1):
                    tk = ref_t[r_idx]
                    sv = _interpolate_span(sim_t, sim_y, slo, shi, tk)
                    err = abs(sv - ref_y[r_idx])
                    if err > max_err:
                        max_err = err
                        worst_t = tk
        else:
            # Continuous trajectory (may have smooth/kink state events in sim_t)
            for r_idx, tk in enumerate(ref_t):
                for sv in _eval_continuous_at(sim_t, sim_y, s_spans, tk):
                    err = abs(sv - ref_y[r_idx])
                    if err > max_err:
                        max_err = err
                        worst_t = tk

        ok = max_err <= limit
        obs_results[name] = {
            "ok": ok,
            "unit": unit,
            "max_abs_err": max_err,
            "limit": limit,
            "a_z": a_z,
            "S_z": s_z,
            "rel_err": max_err / s_z if s_z > 0.0 else max_err,
            "worst_t": worst_t,
        }
        if not ok:
            observables_ok = False
            errors.append(
                f"observable {name} ({unit}) exceeded tolerance at t={worst_t:g}: "
                f"err={max_err:.6g} > limit={limit:.6g} (a_z={a_z:g}, S_z={s_z:.6g})"
            )

    overall_ok = verdict_ok and ledger_ok and events_ok and observables_ok and not errors
    return {
        "ok": overall_ok,
        "case_id": case_id,
        "verdict_ok": verdict_ok,
        "ledger_ok": ledger_ok,
        "ledger_checks": ledger_checks,
        "observables_ok": observables_ok,
        "observables": obs_results,
        "events_ok": events_ok,
        "event_checks": event_checks,
        "errors": errors,
    }
