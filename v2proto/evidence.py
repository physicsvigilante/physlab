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

COMPARE = {"tol": "base", "grid": "base", "method": "tol"}  # which run each variant is compared against


def _src(fn):
    try:
        return inspect.getsource(fn)
    except (OSError, TypeError):
        return repr(fn)


def _run_entry(run):
    m = run.meta
    return {"label": run.label, "status": m.get("status"), "settings": run.settings,
            "solver_log": m.get("solver_log"), "result_sha256": m.get("result_sha256"),
            "folder": m.get("folder"), "event_times": m.get("event_times", [])[:50],
            "warnings": m.get("warnings", [])[:20], "failure": m.get("failure")}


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
              budget_rel: float = 0.0, report: str = "tol", balances=()):
        """Apply `analysis(run) -> float` to every run in `runs` (normally Model.variants(...)); record the value of
        the `report` run, the per-factor spread and the analysis source. Returns the reported value."""
        values, problems = {}, []
        for label, run in runs.items():
            if not run.ok:
                problems.append(f"run {label} did not complete")
                continue
            try:
                values[label] = float(analysis(run))
            except Exception as exc:  # noqa: BLE001 - recorded, never hidden
                problems.append(f"analysis failed on {label}: {exc!r}")
        value = values.get(report, values.get("base"))
        spread = {f: abs(values[f] - values[ref]) for f, ref in COMPARE.items() if f in values and ref in values}
        limit = budget_abs + budget_rel * abs(value if value is not None else 0.0)
        if problems or value is None or not np.isfinite(value) or not spread:
            status, dominant = "inconclusive", None
        else:
            dominant = max(spread, key=spread.get)
            status = "reproduced" if spread[dominant] <= limit else "not_reproduced"
        hint = {"tol": "tighten the tolerance", "grid": "refine or change the output grid / resolve the feature",
                "method": "solvers disagree: check stiffness, events or a singularity near the claim"}
        self.doc["claims"][slot] = {
            "slot": slot, "unit": unit, "value": value, "definition": definition,
            "analysis": {"name": getattr(analysis, "__name__", "analysis"),
                         "source_sha256": hashlib.sha256(_src(analysis).encode()).hexdigest(), "source": _src(analysis)},
            "run_completed": {"all": not any("did not complete" in p for p in problems),
                              "runs": {k: _run_entry(r) for k, r in runs.items()}},
            "reproduced": {"status": status, "values": values, "spread": spread, "budget": limit,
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
        """Write answer.json binding each slot to its claim (value + digest of the claim record)."""
        bound = {}
        for slot in slots:
            c = self.doc["claims"][slot]
            digest = hashlib.sha256(json.dumps(c, sort_keys=True, default=float).encode()).hexdigest()
            bound[slot] = {"value": c["value"], "unit": c["unit"], "claim": slot, "claim_sha256": digest,
                           "reproduced": c["reproduced"]["status"]}
        Path(out_path).write_text(json.dumps({"schema": "v2proto-answer/1", "evidence": self.path.name,
                                              "slots": bound}, indent=1, default=float), encoding="utf-8")
        return bound


def verify_binding(answer_path, evidence_path):
    """Deterministic binding check: every answered value equals its claim, the claim digest matches, and every
    referenced result file still exists with the recorded digest. Returns a list of problems (empty = bound)."""
    ans = json.loads(Path(answer_path).read_text(encoding="utf-8"))
    ev = json.loads(Path(evidence_path).read_text(encoding="utf-8"))
    problems = []
    for slot, a in ans["slots"].items():
        c = ev["claims"].get(a["claim"])
        if c is None:
            problems.append(f"{slot}: no claim {a['claim']}")
            continue
        if hashlib.sha256(json.dumps(c, sort_keys=True, default=float).encode()).hexdigest() != a["claim_sha256"]:
            problems.append(f"{slot}: claim record changed after binding")
        if a["value"] != c["value"]:
            problems.append(f"{slot}: answered value {a['value']} != claim value {c['value']}")
        for label, r in c["run_completed"]["runs"].items():
            files = sorted(Path(r["folder"]).glob("*_res.csv")) if r.get("folder") else []
            if not files or hashlib.sha256(files[0].read_bytes()).hexdigest() != r["result_sha256"]:
                problems.append(f"{slot}: result file of run {label} missing or changed")
    return problems
