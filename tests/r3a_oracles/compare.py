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


def _load_refined_env(run_dir: Path, model_class: str) -> tuple[dict[str, list[float]], dict[str, float]]:
    """Read refined CSV + _init.xml and expand OMC aliases identically to physlab.receipt._native_run."""
    csv_path = run_dir / "refined" / f"{model_class}_res.csv"
    xml_path = run_dir / "refined" / f"{model_class}_init.xml"
    if not csv_path.is_file():
        raise FileNotFoundError(f"Missing refined CSV: {csv_path}")
    cols = read_csv_columns(csv_path)
    values: dict[str, float] = {}
    if xml_path.is_file():
        items = init_variables(xml_path)
        for key, node in items.items():
            scalar = node.find("Real")
            if key in cols or node.attrib.get("aliasVariable") or scalar is None:
                continue
            if node.attrib.get("causality") == "parameter" and "start" in scalar.attrib:
                val = float(scalar.attrib["start"])
                if math.isfinite(val):
                    values[key] = val
        for key, node in items.items():
            field = key
            sign = 1
            while field in items and items[field].attrib.get("aliasVariable"):
                alias = items[field].attrib
                sign *= -1 if alias.get("alias") == "negatedAlias" else 1
                field = alias["aliasVariable"]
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
        cols, init_vals = _load_refined_env(resolved_dir, model_class)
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
