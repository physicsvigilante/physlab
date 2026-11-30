import sys, time
sys.path.insert(0, r"C:\z\V-PEAK-H")
import numpy as np
from v2proto.runner import Model
W = r"C:\z\V-PEAK-H\.physlab_tmp\v2work"
t0 = time.time()
m = Model(W + r"\models\TwoChamber.mo")
print("diag", m.diagnostics, time.time() - t0)
r = m.run(stop=300, intervals=3000, tol=1e-8)
print(r.ok, r.meta["solver_log"], r.meta.get("log_tail"))
x, T1, dT2 = r["x"], r["T1"], r["dT2"]
i = np.argmax(dT2)
print("peak dT2", dT2[i], "at", r.t[i], "x_end", x[-1], "T1_end", T1[-1], "dT2_end", dT2[-1])
for tt in (5, 10, 20, 50, 100, 150, 200, 250, 300):
    j = np.searchsorted(r.t, tt); print(tt, x[j], T1[j], dT2[j])
print("Umax resid", np.max(np.abs(r["U"] - r["Ein"])))
