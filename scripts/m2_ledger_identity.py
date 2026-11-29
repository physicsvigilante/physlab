"""M-next-2 C-02.3 witness: the role/connector-dispatch ledger reproduces the R1 rid-branch ledger.

    dump  (run from the pre-Slice-A worktree): records every evaluate_ledger(...) input and result while the
           old pipeline verifies the Gate-A corpus (scripts/m2_replay.py corpus);
    check (run from the Gate-A checkout): re-evaluates every recorded input with the new ledger and compares
           every numeric leaf (<= 1e-12 relative).
"""
from __future__ import annotations

import json, math, os, pickle, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
CORPUS = Path(os.environ.get("PHYSLAB_CORPUS_ROOT", REPO))
DUMP = CORPUS / ".physlab_tmp" / "m_next_2" / "ledger_dump"


def _dump_case(case):
    import m2_replay
    import physlab.receipt as receipt
    original = receipt.evaluate_ledger
    calls = []

    def recording(parsed, registry, cols, init, **kw):
        result = original(parsed, registry, cols, init, **kw)
        calls.append({"parsed": parsed, "cols": cols, "init": init, "kw": kw, "result": result})
        return result

    receipt.evaluate_ledger = recording
    cid, res = m2_replay.run_case(case, "ledgerdump")
    out = DUMP / (cid.replace("/", "__") + ".pkl")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(pickle.dumps({"case": case, "calls": calls, "verdict": res["verdict_physical"]}))
    return cid, len(calls)


def dump(workers=4):
    import m2_replay
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for cid, n in pool.map(_dump_case, m2_replay.corpus()):
            print(cid, n, flush=True)


def _leaves(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(_leaves(v, f"{prefix}/{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            out.update(_leaves(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = obj
    return out


def check(tol=1e-12):
    from physlab.ledger import evaluate_ledger
    from physlab.registry import eval_expr, load_registry
    regs = {p: load_registry(profile=p) for p in ("teach", "comparator")}
    report, worst_all = {}, 0.0
    for pkl in sorted(DUMP.glob("*.pkl")):
        data = pickle.loads(pkl.read_bytes())
        reg = regs[data["case"]["profile"]]
        case_worst, problems = 0.0, []
        for i, call in enumerate(data["calls"]):
            try:
                new = evaluate_ledger(call["parsed"], reg, call["cols"], call["init"], evaluator=eval_expr,
                                      **{k: v for k, v in call["kw"].items() if k != "evaluator"})
            except Exception as exc:  # noqa: BLE001
                problems.append(f"call {i}: raised {type(exc).__name__}: {exc}")
                continue
            old_l, new_l = _leaves(call["result"]), _leaves(new)
            for key, ov in old_l.items():
                if key not in new_l:
                    problems.append(f"call {i}: missing {key}")
                    continue
                nv = new_l[key]
                if isinstance(ov, (int, float)) and not isinstance(ov, bool) and isinstance(nv, (int, float)):
                    d = 0.0 if ov == nv else abs(ov - nv) / max(abs(ov), abs(nv), 1e-300)
                    if math.isnan(d) or d > tol:
                        problems.append(f"call {i}: {key} {ov!r} -> {nv!r}")
                    case_worst = max(case_worst, d)
                elif ov != nv:
                    problems.append(f"call {i}: {key} {ov!r} -> {nv!r}")
            extra = sorted(set(new_l) - set(old_l))
            if extra:
                problems.append(f"call {i}: extra keys {extra[:5]}")
        worst_all = max(worst_all, case_worst)
        report[pkl.stem] = {"calls": len(data["calls"]), "max_rel": case_worst, "problems": problems[:20]}
    bad = {k: v for k, v in report.items() if v["problems"]}
    out = CORPUS / ".physlab_tmp" / "m_next_2" / "gate_a" / "ledger_identity.json"
    out.write_text(json.dumps({"tolerance_rel": tol, "cases": len(report), "calls": sum(v["calls"] for v in report.values()),
                               "max_rel": worst_all, "nonidentical": sorted(bad), "report": report}, indent=1), encoding="utf-8")
    print(f"cases={len(report)} calls={sum(v['calls'] for v in report.values())} max_rel={worst_all:.3e} nonidentical={len(bad)}")
    for k, v in list(bad.items())[:10]:
        print(k, v["problems"][:4])


if __name__ == "__main__":
    dump() if sys.argv[1] == "dump" else check()
