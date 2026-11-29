"""M-next-2 Gate-A replay witness (Track 1, non-qualifying).

Runs every R1 benchmark and every archived R2 R-mo submission through the *current* physlab
checkout and records verdicts, refusals, every numeric ledger/observable leaf and lint warnings.
Run once on the pre-Slice-A code (baseline) and once on the Gate-A head, then compare:

    python scripts/m2_replay.py run  <tag> [workers] [--drop-work]   # writes .physlab_tmp/m_next_2/gate_a/replay_<tag>.json;
                                                      # --drop-work removes verified cases' run dirs afterwards
    python scripts/m2_replay.py diff <base> <head>    # identical-ledger / identical-observable report
"""
from __future__ import annotations

import json, math, os, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
# The corpus and the result files live in the main checkout; a baseline may run from a frozen worktree.
CORPUS = Path(os.environ.get("PHYSLAB_CORPUS_ROOT", REPO))
OUT = CORPUS / ".physlab_tmp" / "m_next_2" / "gate_a"
WORK = REPO / ".physlab_tmp" / "m_next_2" / "gate_a"
PACK = REPO / "physlab" / "pack" / "PhysLab" / "package.mo"
R2 = CORPUS / ".physlab_tmp" / "r2_runs" / "submissions" / "R-mo"


def corpus():
    cases = []
    for mo in sorted((REPO / "benchmarks" / "r1a" / "w1_compose").glob("*.mo")) + sorted((REPO / "benchmarks" / "r1b").rglob("*.mo")):
        comparator = mo.name.startswith("B2_") or "Comparator" in mo.name
        cases.append({"id": "R1/" + mo.relative_to(REPO / "benchmarks").as_posix(), "path": str(mo),
                      "profile": "comparator" if comparator else "teach", "pack": "r1b" in mo.parts})
    for mo in sorted(R2.glob("*/*/rep*/att*/model.mo")):
        cases.append({"id": "R2/" + mo.parent.relative_to(R2).as_posix(), "path": str(mo), "profile": "teach", "pack": True})
    return cases


def _leaves(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(_leaves(v, f"{prefix}/{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(_leaves(v, f"{prefix}[{i}]"))
    elif isinstance(obj, bool) or obj is None or isinstance(obj, str):
        out[prefix] = obj
    elif isinstance(obj, (int, float)):
        out[prefix] = float(obj)
    return out


def run_case(case, tag):
    from physlab.receipt import run_verified_simulation
    from physlab.registry import load_registry
    try:
        reg = load_registry(profile=case["profile"])
    except TypeError:  # pre-Slice-A signature
        reg = load_registry()
    work = WORK / f"work_{tag}" / case["id"].replace("/", "__")
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    kw = dict(extra_mo_files=[PACK], allow_pack=True) if case["pack"] else {}
    rec = run_verified_simulation(Path(case["path"]), profile=case["profile"], work_dir=work, registry=reg, **kw)
    wall = time.perf_counter() - t0
    lint = rec.get("lint", {})
    warnings = lint.get("advisories", [f for f in lint.get("findings", []) if f.get("severity") == "warning"])
    return case["id"], {"verdict": rec["verdict"], "verdict_physical": rec["verdict_physical"],
                        "refusal": rec["refusal"], "wall_s": wall,
                        "ledger": _leaves(rec.get("ledger", {})), "observables": _leaves(rec.get("observables", {})),
                        "answers": _leaves(rec.get("answers", [])),
                        "warnings": [f"{f['rule']}: {f['message']}" for f in warnings],
                        "last_message": (rec["messages"][-1]["text"][:400] if rec["messages"] else "")}


def cmd_run(tag, workers=4, drop_work=False):
    OUT.mkdir(parents=True, exist_ok=True)
    cases = corpus()
    results, t0 = {}, time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for cid, res in pool.map(run_case, cases, [tag] * len(cases)):
            results[cid] = res
            print(f"{cid}: {res['verdict_physical']} {res['refusal']} {res['wall_s']:.1f}s", flush=True)
    path = OUT / f"replay_{tag}.json"
    path.write_text(json.dumps({"tag": tag, "wall_s": time.perf_counter() - t0, "results": results},
                               indent=1, sort_keys=True), encoding="utf-8")
    print("wrote", path)
    if drop_work:  # N-10: replay_<tag>.json holds every compared leaf; keep run dirs only for non-verified cases
        kept = 0
        for cid, res in results.items():
            work = WORK / f"work_{tag}" / cid.replace("/", "__")
            if res["verdict_physical"] == "verified":
                shutil.rmtree(work, ignore_errors=True)
            else:
                kept += 1
        print(f"dropped verified run dirs; kept {kept} non-verified under {WORK / f'work_{tag}'}")


def _rel(a, b):
    if isinstance(a, float) and isinstance(b, float):
        if a == b or (math.isnan(a) and math.isnan(b)):
            return 0.0
        return abs(a - b) / max(abs(a), abs(b), 1e-300)
    return 0.0 if a == b else math.inf


def cmd_diff(base_tag, head_tag, tol=1e-12):
    base = json.loads((OUT / f"replay_{base_tag}.json").read_text(encoding="utf-8"))["results"]
    head = json.loads((OUT / f"replay_{head_tag}.json").read_text(encoding="utf-8"))["results"]
    report = {"tolerance_rel": tol, "cases": {}, "new_refusals": [], "new_accepts": [], "nonidentical": [],
              "warnings": {}, "wall_base_s": sum(r["wall_s"] for r in base.values()),
              "wall_head_s": sum(r["wall_s"] for r in head.values())}
    for cid in sorted(base):
        b, h = base[cid], head.get(cid)
        if h is None:
            report["cases"][cid] = "missing in head"
            continue
        entry = {"base": [b["verdict_physical"], b["refusal"]], "head": [h["verdict_physical"], h["refusal"]]}
        if b["verdict_physical"] == "verified" and h["verdict_physical"] != "verified":
            report["new_refusals"].append(cid)
        if b["verdict_physical"] != "verified" and h["verdict_physical"] == "verified":
            report["new_accepts"].append(cid)
        if b["verdict_physical"] == "verified" and h["verdict_physical"] == "verified":
            worst, worst_key, missing = 0.0, None, []
            for part in ("ledger", "observables", "answers"):
                for key, bv in b[part].items():
                    if key not in h[part]:
                        missing.append(part + key)
                        continue
                    d = _rel(bv, h[part][key])
                    if d > worst:
                        worst, worst_key = d, part + key
            entry.update(max_rel=worst, worst=worst_key, missing=missing[:10],
                         extra=[k for part in ("ledger", "observables") for k in h[part] if k not in b[part]][:10])
            if worst > tol or missing:
                report["nonidentical"].append(cid)
        if h["warnings"]:
            report["warnings"][cid] = h["warnings"]
        report["cases"][cid] = entry
    path = OUT / f"replay_diff_{base_tag}_vs_{head_tag}.json"
    path.write_text(json.dumps(report, indent=1, sort_keys=True), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("new_refusals", "new_accepts", "nonidentical", "wall_base_s", "wall_head_s")},
                     indent=1))
    print("warnings in", len(report["warnings"]), "cases; wrote", path)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        args = [a for a in sys.argv[3:] if a != "--drop-work"]
        cmd_run(sys.argv[2], int(args[0]) if args else 4, drop_work="--drop-work" in sys.argv[3:])
    else:
        cmd_diff(sys.argv[2], sys.argv[3])
