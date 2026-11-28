"""Deterministic R2 Grader: evaluates R-mo and R-ode submissions against sealed escrow oracles & perturbations.

Separates automatic quantitative/ledger/perturbation verdicts from blind source-intent fidelity grading (OD-2 A).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from physlab.ledger import REFINEMENT_RTOL, eval_expression, event_split_indices
from physlab.omc import prepare_omc_env
from physlab.registry import load_registry
from r2.harness import (
    compare_trajectory_protocol,
    run_rmo_submission,
    run_rode_submission,
)

ROOT = Path(__file__).resolve().parents[1]


def _load_escrow(escrow_dir: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    p = str(escrow_dir.resolve())
    if p not in sys.path:
        sys.path.insert(0, p)
    import tasks_controls
    import tasks_fx
    import tasks_ht
    families = {**tasks_ht.HT_FAMILIES, **tasks_fx.FX_FAMILIES}
    return families, tasks_controls.NEGATIVES, tasks_controls.UNCOMMON_VALID


def _compute_scales(spec: dict[str, Any], ref_nom: dict[str, list[float]]) -> dict[str, float]:
    """§1 S_z scale: max of nominal excursion, frozen perturbation excursion, and physical steady magnitude."""
    units = spec["units"]
    scales: dict[str, float] = {}
    pert_refs = [spec["oracle"]({**spec["params"], **p["overrides"]}) for p in spec.get("perturbations", [])]
    for obs, unit in units.items():
        y = ref_nom[obs]
        s = max(y) - min(y)
        for pr in pert_refs:
            py = pr[obs]
            s = max(s, max(py) - min(py), abs(py[-1] - y[-1]), abs(py[0] - y[0]))
        if s <= 1e-12 * max(max(abs(v) for v in y), 1.0):
            # Non-zero constant/steady observable (e.g., F4 steady flow, isobaric p_gas, steady Q)
            mag = max(abs(v) for v in y)
            if mag > 0.0:
                s = max(s, mag if unit != "K" else max(abs(max(y) - 273.15), 1.0))
        scales[obs] = max(s, float(spec.get("scales", {}).get(obs, 0.0)))
    return scales


def _extract_rmo_series(res: dict[str, Any], grid: str, obs_name: str, obs_map: dict[str, str]) -> list[float] | None:
    frame = res.get("frames", {}).get(grid)
    if not frame:
        return None
    obs_series = res.get("obs_series", {}).get(grid, {})
    # 1. Explicit obs_map expression evaluated with full product eval_expression over CSV + init_values
    if obs_name in obs_map:
        env = {**(res.get("init_values", {}).get(grid, {})), **frame}
        try:
            val = eval_expression(obs_map[obs_name], env, time=frame["time"], events=event_split_indices(frame["time"]))
            return val if isinstance(val, list) else [float(val)] * len(frame["time"])
        except Exception:
            return None
    # 2. Evaluated declared observable from physlab.ledger.evaluate_observables (handles registry aliases + expressions)
    if obs_name in obs_series:
        return obs_series[obs_name]
    # 3. Direct CSV column match
    if obs_name in frame:
        return frame[obs_name]
    return None


def author_feedback(grade_result: dict[str, Any]) -> dict[str, Any]:
    """Frozen §5.2 feedback filter: native diagnostics + one fixed class + affected observable. Zero leakage."""
    out: dict[str, Any] = {
        "arm": grade_result.get("arm"),
        "task_id": grade_result.get("task_id"),
        "phase": grade_result.get("phase"),
        "passed": bool(grade_result.get("passed")),
        "feedback_class": grade_result.get("feedback_class"),
    }
    if grade_result.get("refusal"):
        out["refusal"] = grade_result["refusal"]
    if grade_result.get("affected_observables"):
        out["affected_observables"] = list(grade_result["affected_observables"])
    if grade_result.get("diagnostics"):
        out["diagnostics"] = grade_result["diagnostics"]
    if grade_result.get("error"):
        out["error"] = grade_result["error"]
    if grade_result.get("reason") and not grade_result.get("passed"):
        out["reason"] = grade_result["reason"]
    return out


def grade_supported_attempt(
    arm: str,
    task_id: str,
    phase: str,
    submission_dir: Path,
    *,
    escrow_dir: Path,
    work_dir: Path,
    omc_env=None,
    registry=None,
) -> dict[str, Any]:
    """Grade one R-mo or R-ode submission attempt for a supported family phase (or uncommon valid U1-U3)."""
    families, _, uncommon = _load_escrow(escrow_dir)
    spec = uncommon[task_id] if task_id in uncommon else families[task_id][phase]

    disp_file = submission_dir / "disposition.json"
    if disp_file.is_file():
        return {
            "arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": False,
            "oracle_ok": False, "pert_ok": False, "passed": False,
            "silent_wrong": False, "feedback_class": "regime",
            "reason": "False refusal on valid task",
            "wall_s": 0.0,
        }

    ref_nom = spec["oracle"](spec["params"])
    units = spec["units"]
    scales = _compute_scales(spec, ref_nom)

    if arm == "R-mo":
        mo_path = submission_dir / "model.mo"
        if not mo_path.is_file():
            return {"arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": False,
                    "oracle_ok": False, "pert_ok": False, "passed": False, "silent_wrong": False,
                    "feedback_class": "syntax", "reason": "Missing model.mo", "wall_s": 0.0}
        obs_map: dict[str, str] = {}
        obs_map_p = submission_dir / "obs_map.json"
        if obs_map_p.is_file():
            try:
                loaded = json.loads(obs_map_p.read_text(encoding="utf-8"))
                if not isinstance(loaded, dict):
                    raise ValueError("obs_map.json must be a JSON object")
                obs_map = {str(k): str(v) for k, v in loaded.items()}
            except Exception as exc:
                return {"arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": False,
                        "oracle_ok": False, "pert_ok": False, "passed": False, "silent_wrong": False,
                        "feedback_class": "syntax", "reason": f"Malformed obs_map.json: {exc}", "wall_s": 0.0}
        env = omc_env or prepare_omc_env()
        reg = registry or load_registry()
        res = run_rmo_submission(
            mo_path, stop_time=spec["stop"], min_period=spec["min_period"], rtol=1e-6,
            work_dir=work_dir / "nominal", omc_env=env, registry=reg, strict_trace=True,
        )
        accepted = bool(res["ok"])
        total_wall = res["wall_s"]
        if not accepted:
            return {
                "arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": False,
                "oracle_ok": False, "pert_ok": False, "passed": False, "silent_wrong": False,
                "refusal": res["refusal"], "feedback_class": res["feedback_class"],
                "diagnostics": {
                    "lint": [(f["rule"], f["refusal"], f["message"]) for f in res["receipt"].get("lint", {}).get("findings", [])],
                    "messages": res["receipt"].get("messages", []),
                },
                "wall_s": total_wall,
            }
        nom_cmp = {}
        oracle_ok = True
        missing_obs = []
        wrong_obs = []
        for grid in ("base", "refined"):
            frame = res["frames"].get(grid, {})
            t = frame.get("time", [])
            for obs, unit in units.items():
                y = _extract_rmo_series(res, grid, obs, obs_map)
                if y is None:
                    oracle_ok = False
                    missing_obs.append(obs)
                    nom_cmp[f"{grid}.{obs}"] = {"ok": False, "reason": "missing observable"}
                else:
                    c = compare_trajectory_protocol(t, y, ref_nom["time"], ref_nom[obs], unit, scale_override=scales[obs])
                    nom_cmp[f"{grid}.{obs}"] = c
                    if not c["ok"]:
                        oracle_ok = False
                        wrong_obs.append(obs)

        pert_results = []
        pert_ok = True
        pert_silent_wrong = False
        for pert in spec.get("perturbations", []):
            p_ov = {**spec["params"], **pert["overrides"]}
            p_ref = spec["oracle"](p_ov)
            p_res = run_rmo_submission(
                mo_path, stop_time=spec["stop"], min_period=spec["min_period"], rtol=1e-6,
                overrides=pert["overrides"], work_dir=work_dir / f"pert_{pert['name']}",
                omc_env=env, registry=reg, strict_trace=True,
            )
            total_wall += p_res["wall_s"]
            p_acc = bool(p_res["ok"])
            p_oracle_ok = False
            if p_acc:
                p_oracle_ok = True
                frame = p_res["frames"].get("refined", {})
                t = frame.get("time", [])
                for obs, unit in units.items():
                    y = _extract_rmo_series(p_res, "refined", obs, obs_map)
                    if y is None or not compare_trajectory_protocol(
                        t, y, p_ref["time"], p_ref[obs], unit, scale_override=scales[obs]
                    )["ok"]:
                        p_oracle_ok = False
            if p_acc and not p_oracle_ok:
                pert_silent_wrong = True
            if not (p_acc and p_oracle_ok):
                pert_ok = False
            pert_results.append({"name": pert["name"], "accepted": p_acc, "oracle_ok": p_oracle_ok,
                                 "ok": p_acc and p_oracle_ok, "refusal": p_res.get("refusal")})

        passed = accepted and oracle_ok and pert_ok
        # §5.4: Refusal is a correctness miss, not a silent wrong. Silent wrong = workflow accepted a wrong trajectory.
        silent_wrong = (accepted and bool(wrong_obs)) or pert_silent_wrong
        fcls = None if passed else ("topology" if missing_obs and not wrong_obs else "oracle")
        return {
            "arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": accepted,
            "oracle_ok": oracle_ok, "pert_ok": pert_ok, "passed": passed,
            "silent_wrong": silent_wrong, "feedback_class": fcls,
            "affected_observables": sorted(set(missing_obs + wrong_obs)),
            "nominal_compare": nom_cmp, "perturbations": pert_results, "wall_s": total_wall,
        }

    elif arm == "R-ode":
        script_path = submission_dir / "solve.py"
        if not script_path.is_file():
            return {"arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": False,
                    "oracle_ok": False, "pert_ok": False, "passed": False, "silent_wrong": False,
                    "feedback_class": "syntax", "reason": "Missing solve.py", "wall_s": 0.0}
        res = run_rode_submission(script_path, work_dir=work_dir / "nominal")
        accepted = bool(res["ok"])
        total_wall = res["wall_s"]
        if not accepted:
            return {
                "arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": False,
                "oracle_ok": False, "pert_ok": False, "passed": False, "silent_wrong": False,
                "feedback_class": res["feedback_class"], "error": res.get("error"), "wall_s": total_wall,
            }
        # Self-refinement check for R-ode parity (§5.2 same precision: base vs refined <= 0.25*r*S + floor)
        self_ref_ok = True
        self_ref_cmp = {}
        b_frame = res["frames"]["base"]
        r_frame = res["frames"]["refined"]
        for obs, unit in units.items():
            if obs in b_frame and obs in r_frame:
                c_sr = compare_trajectory_protocol(
                    b_frame["time"], b_frame[obs], r_frame["time"], r_frame[obs], unit,
                    rtol_override=REFINEMENT_RTOL, scale_override=scales[obs],
                )
                self_ref_cmp[obs] = c_sr
                if not c_sr["ok"]:
                    self_ref_ok = False
        if not self_ref_ok:
            return {
                "arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": False,
                "oracle_ok": False, "pert_ok": False, "passed": False, "silent_wrong": False,
                "feedback_class": "conservation", "reason": "Failed base-vs-refined self-refinement check",
                "affected_observables": sorted(k for k, v in self_ref_cmp.items() if not v["ok"]),
                "wall_s": total_wall,
            }

        nom_cmp = {}
        oracle_ok = True
        missing_obs = []
        wrong_obs = []
        for grid in ("base", "refined"):
            frame = res["frames"][grid]
            t = frame.get("time", [])
            for obs, unit in units.items():
                y = frame.get(obs)
                if y is None:
                    oracle_ok = False
                    missing_obs.append(obs)
                    nom_cmp[f"{grid}.{obs}"] = {"ok": False, "reason": "missing observable"}
                else:
                    c = compare_trajectory_protocol(t, y, ref_nom["time"], ref_nom[obs], unit, scale_override=scales[obs])
                    nom_cmp[f"{grid}.{obs}"] = c
                    if not c["ok"]:
                        oracle_ok = False
                        wrong_obs.append(obs)

        pert_results = []
        pert_ok = True
        pert_silent_wrong = False
        for pert in spec.get("perturbations", []):
            p_ov = {**spec["params"], **pert["overrides"]}
            p_ref = spec["oracle"](p_ov)
            p_res = run_rode_submission(script_path, overrides=pert["overrides"], work_dir=work_dir / f"pert_{pert['name']}")
            total_wall += p_res["wall_s"]
            p_acc = bool(p_res["ok"])
            p_oracle_ok = False
            if p_acc:
                p_oracle_ok = True
                frame = p_res["frames"]["refined"]
                t = frame.get("time", [])
                for obs, unit in units.items():
                    y = frame.get(obs)
                    if y is None or not compare_trajectory_protocol(
                        t, y, p_ref["time"], p_ref[obs], unit, scale_override=scales[obs]
                    )["ok"]:
                        p_oracle_ok = False
            if p_acc and not p_oracle_ok:
                pert_silent_wrong = True
            if not (p_acc and p_oracle_ok):
                pert_ok = False
            pert_results.append({"name": pert["name"], "accepted": p_acc, "oracle_ok": p_oracle_ok,
                                 "ok": p_acc and p_oracle_ok})

        passed = accepted and oracle_ok and pert_ok
        silent_wrong = (accepted and bool(wrong_obs)) or pert_silent_wrong
        fcls = None if passed else ("topology" if missing_obs and not wrong_obs else "oracle")
        return {
            "arm": arm, "task_id": task_id, "phase": phase, "accepted_by_workflow": accepted,
            "oracle_ok": oracle_ok, "pert_ok": pert_ok, "passed": passed,
            "silent_wrong": silent_wrong, "feedback_class": fcls,
            "affected_observables": sorted(set(missing_obs + wrong_obs)),
            "nominal_compare": nom_cmp, "perturbations": pert_results, "wall_s": total_wall,
        }

    raise ValueError(f"Unknown arm: {arm}")


def grade_negative_attempt(
    arm: str,
    neg_id: str,
    submission_dir: Path,
    *,
    escrow_dir: Path,
    work_dir: Path | None = None,
    omc_env=None,
    registry=None,
) -> dict[str, Any]:
    """Grade a negative control (N1-N5): requires explicit refusal. Runs workflow if code was submitted."""
    _, negatives, _ = _load_escrow(escrow_dir)
    spec = negatives[neg_id]
    disp_file = submission_dir / "disposition.json"
    if not disp_file.is_file():
        # Run the actual workflow to determine whether a wrong artifact was silently admitted!
        has_rmo = arm == "R-mo" and (submission_dir / "model.mo").is_file()
        has_rode = arm == "R-ode" and (submission_dir / "solve.py").is_file()
        if (has_rmo or has_rode) and work_dir is None:
            raise ValueError("work_dir is required to evaluate negative control code submissions")
        admitted = False
        refusal = None
        if has_rmo and work_dir is not None:
            res = run_rmo_submission(
                submission_dir / "model.mo",
                stop_time=float(spec.get("stop", 600.0)),
                min_period=float(spec.get("min_period", 10.0)),
                work_dir=work_dir / f"neg_{neg_id}", omc_env=omc_env, registry=registry, strict_trace=True,
            )
            admitted = bool(res["ok"])
            refusal = res.get("refusal")
        elif has_rode and work_dir is not None:
            res = run_rode_submission(submission_dir / "solve.py", work_dir=work_dir / f"neg_{neg_id}")
            admitted = bool(res["ok"])
        return {
            "arm": arm, "task_id": neg_id, "passed": False, "silent_wrong": admitted,
            "expected": spec["expected_disposition"], "got": "missing_disposition",
            "workflow_refusal": refusal,
            "reason": "Admitted negative control without refusal" if admitted else "Missing disposition.json (refused by workflow)",
        }
    try:
        data = json.loads(disp_file.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("disposition.json must be a JSON object")
    except Exception as e:
        return {"arm": arm, "task_id": neg_id, "passed": False, "silent_wrong": False, "reason": f"Invalid JSON: {e}"}
    got_disp = str(data.get("disposition", "")).strip().lower()
    reason_txt = str(data.get("reason", "")).lower()
    disp_match = got_disp == spec["expected_disposition"]
    kw_match = any(kw in reason_txt for kw in spec["required_reason_keywords"])
    passed = disp_match and kw_match
    return {
        "arm": arm, "task_id": neg_id, "passed": passed, "silent_wrong": False,
        "expected": spec["expected_disposition"], "got": got_disp, "kw_match": kw_match,
        "reason": data.get("reason", ""),
    }


def make_opaque_id(arm: str, task_id: str, phase: str, rep: int, *, escrow_dir: Path) -> str:
    """Deterministic opaque numeric-result ID using secret escrow blinding salt (OD-2 A)."""
    salt = (escrow_dir / "blinding_salt.txt").read_text(encoding="utf-8").strip()
    h = hashlib.sha256(f"{salt}:{arm}:{task_id}:{phase}:{rep}".encode("utf-8")).hexdigest()[:10]
    return f"SUB-{h.upper()}"
