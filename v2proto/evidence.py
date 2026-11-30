"""v2 prototype: an evidence record that binds each reported answer to its runs and its analysis.

A claim states four separate things (never a single "verified" label):
  run_completed  every run the claim uses completed (status, solver actually used, settings, result digest)
  reproduced     the reported quantity, recomputed by the SAME analysis on one-factor numerical variants,
                 stays within the stated budget (observed spread; dominant factor; or inconclusive)
  balances       named physical balances attached to the claim, each with its boundary and residual
  review         independent intent review (left "pending" here; filled in by the reviewer)
Observed spread is evidence, not an error bound. Shared weaknesses (e.g. a feature every run misses) are not excluded.
"""
from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

COMPARE = {"tol": "base", "grid": "base", "method": "tol", "step": "base"}  # which run each variant is compared against


def _src(fn):
    try:
        return inspect.getsource(fn)
    except (OSError, TypeError):
        return repr(fn)


def _provenance(fn):
    """Analysis identity: the function source plus the whole file it lives in (globals and helper bodies included)
    and library versions (Pro round 2, B). Identity, not correctness."""
    out = {"name": getattr(fn, "__name__", "analysis"), "source": _src(fn),
           "source_sha256": hashlib.sha256(_src(fn).encode()).hexdigest(), "numpy": np.__version__}
    try:
        f = Path(inspect.getsourcefile(fn))
        out.update(file=f.as_posix(), file_sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    except (OSError, TypeError):
        out.update(file=None, file_sha256=None)
    return out


def _run_entry(run):
    m = run.meta
    return {"label": run.label, "status": m.get("status"), "settings": run.settings,
            "solver_log": m.get("solver_log"), "result_sha256": m.get("result_sha256"),
            "folder": m.get("folder"), "event_times": m.get("event_times", [])[:50],
            "warnings": m.get("warnings", [])[:20], "assertions": m.get("assertions", [])[:10],
            "requested_params": m.get("requested_params"), "readback_params": m.get("readback_params"),
            "failure": m.get("failure")}


class Evidence:
    def __init__(self, path, investigation: str, prompt_path=None):
        self.path = Path(path)
        self.doc = {"schema": "v2proto-evidence/1", "investigation": investigation,
                    "prompt_sha256": hashlib.sha256(Path(prompt_path).read_bytes()).hexdigest() if prompt_path else None,
                    "models": {}, "claims": {}, "balances": {}}

    def model(self, model):
        self.doc["models"][model.name] = model.meta
        return model

    def claim(self, slot: str, unit: str, analysis, runs: dict, definition: str, budget_abs: float,
              budget_rel: float = 0.0, report: str = "tol", balances=(), required=("tol", "grid", "method", "step")):
        """Apply `analysis(run) -> float` to every run in `runs` (normally Model.variants(...)); record the value of
        the `report` run, the per-factor spread and the analysis source. Returns the reported value."""
        values, problems = {}, []
        for label, run in runs.items():
            if not run.ok:
                problems.append(f"run {label} status {run.meta.get('status')}: dependent claim cannot be reproduced")
                continue
            try:
                v = float(analysis(run))
            except Exception as exc:  # noqa: BLE001 - recorded, never hidden
                problems.append(f"analysis failed on {label}: {exc!r}")
                continue
            if not np.isfinite(v):  # every variant is checked, not only the reported one (Pro round 2, A)
                problems.append(f"analysis returned non-finite {v!r} on run {label}")
                continue
            values[label] = v
        reported_from = report if report in values else None
        value = values.get(report)
        if reported_from is None:
            problems.append(f"requested reporting run {report!r} has no valid value; nothing is reported")
        spread = {f: abs(values[f] - values[ref]) for f, ref in COMPARE.items() if f in values and ref in values}
        missing = [f for f in required if f not in spread]  # every required comparison must have executed
        if missing:
            problems.append(f"required comparison(s) not executed: {missing}")
        limit = budget_abs + budget_rel * abs(value if value is not None else 0.0)
        if problems or value is None or not spread or not np.isfinite(limit):
            status, dominant = "inconclusive", None
        else:
            dominant = max(spread, key=spread.get)
            status = "reproduced" if spread[dominant] <= limit else "not_reproduced"
        hint = {"step": "an internal-step cap changed the result: a narrow feature is under-resolved; resolve it (max_step, events)",
                "tol": "tighten the tolerance", "grid": "refine or change the output grid / resolve the feature",
                "method": "solvers disagree: check stiffness, events or a singularity near the claim"}
        self.doc["claims"][slot] = {
            "slot": slot, "unit": unit, "value": value, "definition": definition,
            "analysis": _provenance(analysis),
            "reported_from": reported_from,
            "run_completed": {"all": not any("did not complete" in p for p in problems),
                              "runs": {k: _run_entry(r) for k, r in runs.items()}},
            "reproduced": {"status": status, "values": values, "spread": spread, "budget": limit,
                           "required": list(required), "executed": sorted(spread),
                           "dominant_factor": dominant, "problems": problems,
                           "next_step": hint.get(dominant) if status == "not_reproduced" else None,
                           "note": "observed spread across one-factor variants; not an error bound"},
            "balances": list(balances), "review": "pending"}
        return value

    def balance(self, name: str, run, storage, net_inflow, boundary: str, provenance: str, budget_abs: float):
        """Integrated balance check on one run: storage(run) - storage(0) - integral(net_inflow(run) dt).
        `provenance` must say where each storage and transfer term comes from (component law, port, declaration)."""
        s, q = np.asarray(storage(run), float), np.asarray(net_inflow(run), float)
        integral = np.concatenate([[0.0], np.cumsum(np.diff(run.t) * (q[1:] + q[:-1]) / 2)])
        residual = s - s[0] - integral
        worst = float(np.max(np.abs(residual)))
        self.doc["balances"][name] = {"run": run.label, "boundary": boundary, "provenance": provenance,
                                      "max_abs_residual": worst, "budget": budget_abs,
                                      "status": "closed" if worst <= budget_abs else "open",
                                      "storage_source": _src(storage), "inflow_source": _src(net_inflow)}
        return worst

    def write(self):
        self.path.write_text(json.dumps(self.doc, indent=1, default=float), encoding="utf-8")
        return self.path

    def answer(self, slots, out_path):
        """Write the evidence file, then answer.json binding each slot to its claim: every duplicated field
        (value, unit, reproduced status, slot identity) plus digests of the claim and of the whole evidence file
        (prompt, models and balances included). Detects stale or mixed evidence; does not authenticate an author."""
        self.write()
        doc_digest = hashlib.sha256(self.path.read_bytes()).hexdigest()
        bound = {}
        for slot in slots:
            c = self.doc["claims"][slot]
            bound[slot] = {"value": c["value"], "unit": c["unit"], "claim": slot, "claim_sha256": _digest(c),
                           "reproduced": c["reproduced"]["status"]}
        Path(out_path).write_text(json.dumps({"schema": "v2proto-answer/2", "evidence": self.path.name,
                                              "evidence_sha256": doc_digest, "slots": bound},
                                             indent=1, default=float), encoding="utf-8")
        return bound


def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=float).encode()).hexdigest()


def verify_binding(answer_path, evidence_path, expected_slots=None):
    """Deterministic binding check (empty list = bound): the evidence file is the one bound (whole-document
    digest); each answered slot names its own claim; value, unit and status equal the claim's; the claim digest
    matches; every referenced result file still exists with its recorded digest."""
    ans = json.loads(Path(answer_path).read_text(encoding="utf-8"))
    raw = Path(evidence_path).read_bytes()
    ev = json.loads(raw.decode("utf-8"))
    problems = []
    if not ans.get("slots"):
        problems.append("answer binds no slots")
    if expected_slots is not None and set(ans.get("slots", {})) != set(expected_slots):
        problems.append(f"slot coverage differs from the brief: missing {sorted(set(expected_slots) - set(ans.get('slots', {})))}, "
                        f"extra {sorted(set(ans.get('slots', {})) - set(expected_slots))}")
    if ans.get("evidence_sha256") != hashlib.sha256(raw).hexdigest():
        problems.append("evidence document differs from the one bound (prompt, models, balances or claims changed)")
    for slot, a in ans["slots"].items():
        c = ev["claims"].get(a.get("claim"))
        if c is None:
            problems.append(f"{slot}: no claim {a.get('claim')}")
            continue
        if a.get("claim") != slot or c.get("slot") != slot:
            problems.append(f"{slot}: answer slot, claim reference and claim slot disagree")
        if _digest(c) != a.get("claim_sha256"):
            problems.append(f"{slot}: claim record changed after binding")
        for key, claim_val in (("value", c["value"]), ("unit", c["unit"]), ("reproduced", c["reproduced"]["status"])):
            if a.get(key) != claim_val:
                problems.append(f"{slot}: answered {key} {a.get(key)!r} != claim {key} {claim_val!r}")
        for label, r in c["run_completed"]["runs"].items():
            files = sorted(Path(r["folder"]).glob("*_res.csv")) if r.get("folder") else []
            if not files or hashlib.sha256(files[0].read_bytes()).hexdigest() != r["result_sha256"]:
                problems.append(f"{slot}: result file of run {label} missing or changed")
    return problems
