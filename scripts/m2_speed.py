"""M-next-2 C-07 item 5 speed witness: OMC wall time for one verified run plus P = 1 changeable perturbation,
uncontended (sequential), pre-Slice-A pipeline vs compile-once pipeline (new pipeline starts from an empty cache).

    python scripts/m2_speed.py run <tag>          # run from the checkout to be measured
    python scripts/m2_speed.py compare <old> <new>
"""
from __future__ import annotations

import json, os, sys, tempfile, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
CORPUS = Path(os.environ.get("PHYSLAB_CORPUS_ROOT", REPO))
OUT = CORPUS / ".physlab_tmp" / "m_next_2" / "gate_a"
CASES = [  # (model file relative to the corpus root, uses pack, changeable perturbation)
    ("benchmarks/r1a/w1_compose/B1_DampedThermal.mo", False, {"G_cond": 0.4}),
    ("benchmarks/r1a/w1_compose/B3_DrainingTankFHF.mo", False, {"a_orf": 0.0025}),
    ("benchmarks/r1a/w1_compose/B3_HeatedPipeFHF.mo", False, {"dp_drive": 80000.0}),
    ("benchmarks/r1b/phase_change/P1_PrescribedCycle.mo", True, {"H_i": -1000.0}),
    (".physlab_tmp/r2_runs/submissions/R-mo/F1/base/rep1/att1/model.mo", False, {"a1": 0.0027}),
    (".physlab_tmp/r2_runs/submissions/R-mo/T1/base/rep1/att1/model.mo", True, {"Q_in": 675.0}),
]


def run(tag):
    import physlab.omc as omc
    from physlab.receipt import run_verified_simulation
    if hasattr(omc, "CACHE_ROOT"):
        omc.CACHE_ROOT = Path(tempfile.mkdtemp(prefix="speed-cache-", dir=omc.SANDBOX_ROOT))  # cold cache
    walls = []
    real = omc.run_mos

    def timed(*args, **kwargs):
        proc, wall = real(*args, **kwargs)
        walls.append(wall)
        return proc, wall
    omc.run_mos = timed
    import physlab.lint as lint_module
    import physlab.receipt as receipt_module
    for module in (lint_module, receipt_module):
        if hasattr(module, "run_mos"):
            module.run_mos = timed
    pack = REPO / "physlab" / "pack" / "PhysLab" / "package.mo"
    work = Path(tempfile.mkdtemp(prefix="speed-", dir=omc.SANDBOX_ROOT))
    results = {}
    for rel, uses_pack, perturbation in CASES:
        kw = dict(extra_mo_files=[pack], allow_pack=True) if uses_pack else {}
        row = {}
        for label, overrides in (("nominal", None), ("perturbed", perturbation)):
            start, n = time.perf_counter(), len(walls)
            rec = run_verified_simulation(CORPUS / rel, overrides=overrides, work_dir=work, **kw)
            row[label] = {"verdict": rec["verdict"], "refusal": rec["refusal"], "omc_launches": len(walls) - n,
                          "omc_wall_s": sum(walls[n:]), "total_wall_s": time.perf_counter() - start}
        results[rel] = row
        print(rel, json.dumps(row), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"speed_{tag}.json").write_text(json.dumps(results, indent=1), encoding="utf-8")


def compare(old_tag, new_tag):
    old = json.loads((OUT / f"speed_{old_tag}.json").read_text(encoding="utf-8"))
    new = json.loads((OUT / f"speed_{new_tag}.json").read_text(encoding="utf-8"))
    total = lambda d, k: sum(r[p][k] for r in d.values() for p in ("nominal", "perturbed"))
    report = {"cases": len(old), "omc_wall_old_s": total(old, "omc_wall_s"), "omc_wall_new_s": total(new, "omc_wall_s"),
              "omc_launches_old": total(old, "omc_launches"), "omc_launches_new": total(new, "omc_launches"),
              "total_wall_old_s": total(old, "total_wall_s"), "total_wall_new_s": total(new, "total_wall_s"),
              "verdicts_equal": all(old[k][p]["verdict"] == new[k][p]["verdict"] for k in old for p in ("nominal", "perturbed"))}
    report["omc_wall_cut"] = 1 - report["omc_wall_new_s"] / report["omc_wall_old_s"]
    report["total_wall_cut"] = 1 - report["total_wall_new_s"] / report["total_wall_old_s"]
    (OUT / f"speed_compare_{old_tag}_vs_{new_tag}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else compare(sys.argv[2], sys.argv[3])
