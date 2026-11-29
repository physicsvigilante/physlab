import cProfile, pstats, sys, time, io
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(REPO))
from physlab.receipt import run_verified_simulation
from physlab.omc import prepare_omc_env
from physlab.registry import load_registry
env = prepare_omc_env(); reg = load_registry()
sub = REPO/".physlab_tmp/r2_runs/submissions/R-mo"
pack = [REPO/"physlab/pack/PhysLab/package.mo"]
for label, mo, kw in [("T1", sub/"T1/base/rep1/att1/model.mo", {}), ("X1", sub/"X1/rev/rep1/att1/model.mo", {}),
                      ("T1_pert", sub/"T1/base/rep1/att1/model.mo", {"overrides": {"Q_in": 675.0}})]:
    pr = cProfile.Profile(); t0 = time.perf_counter(); pr.enable()
    r = run_verified_simulation(mo, omc_env=env, registry=reg, extra_mo_files=pack, allow_pack=True,
                                work_dir=REPO/".physlab_tmp/m_next_1/probe_b/profile", **kw)
    pr.disable(); wall = time.perf_counter() - t0
    s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(18)
    print(f"=== {label} verdict={r['verdict']} refusal={r['refusal']} wall={wall:.1f}s")
    print("\n".join(l for l in s.getvalue().splitlines() if l.strip())[:3500])
