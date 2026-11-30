"""One build, several runtime solvers: does the OMC 1.27 simulation executable accept -s=<method> at run time?"""
import sys, subprocess, os, time, json, csv
from pathlib import Path
sys.path.insert(0, r"C:\Users\samee\Documents\physlab")
from physlab.omc import prepare_omc_env, msl_preamble, run_mos
W = Path(r"C:\Users\samee\Documents\physlab\.physlab_tmp\p2_prat\w3"); W.mkdir(parents=True, exist_ok=True)
env = prepare_omc_env()
src = '''model Stiff "Van der Pol, mu=50, plus a narrow pulse-driven RC"
  parameter Real mu = 50;
  Real x(start=2, fixed=true); Real y(start=0, fixed=true);
  Real E(start=0, fixed=true);
equation
  der(x) = y; der(y) = mu*(1-x^2)*y - x;
  der(E) = x^2;
end Stiff;'''
(W/"Stiff.mo").write_text(src)
mos = msl_preamble(env.msl_dir) + f'''
loadFile("{(W/'Stiff.mo').as_posix()}"); getErrorString();
cd("{W.as_posix()}");
buildModel(Stiff, stopTime=100, numberOfIntervals=2000, tolerance=1e-8, outputFormat="csv"); getErrorString();
'''
t0 = time.time(); p, _ = run_mos(env, mos, W); build_s = time.time() - t0
exe = W / "Stiff.exe"
print("built:", exe.exists(), f"build {build_s:.1f}s")
results = {}
for m in ("dassl", "ida", "cvode", "gbode", "rungekutta"):
    t0 = time.time()
    r = subprocess.run([str(exe), f"-s={m}", f"-r={W/('Stiff_'+m+'_res.csv')}", "-lv=LOG_STATS"], cwd=W, env=env.env if hasattr(env,'env') else None, capture_output=True, text=True, timeout=300)
    dt = time.time() - t0
    out = W / f"Stiff_{m}_res.csv"
    row = None
    if out.exists():
        rows = list(csv.reader(open(out)))
        hdr, last = rows[0], rows[-1]
        row = {h.strip('"'): float(v) for h, v in zip(hdr, last) if h.strip('"') in ("time", "x", "E")}
    solver_line = [l for l in (r.stdout + r.stderr).splitlines() if "solver" in l.lower() or "method" in l.lower()][:2]
    results[m] = {"rc": r.returncode, "run_s": round(dt, 2), "final": row, "log": solver_line}
    print(m, results[m])
json.dump({"build_s": build_s, "runs": results}, open(W / "probe3.json", "w"), indent=1)
