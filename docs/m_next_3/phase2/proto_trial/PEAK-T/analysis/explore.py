import sys, time; sys.path.insert(0, r"C:\z\V-PEAK-T")
import numpy as np
from v2proto.runner import Model
W = r"C:\z\V-PEAK-T\.physlab_tmp\v2work"
t0 = time.time()
m = Model(W + r"\models\TwoChamber.mo")
print("build", time.time()-t0, m.diagnostics)
r = m.run(stop=300, intervals=3000, tol=1e-8)
print(r.ok, r.meta["status"], r.meta["solver_log"], r.meta["warnings"][:5], r.meta.get("log_tail"))
for k in ["T1","T2","x","dT2_peak","t_peak","t90","x_eq","T1_eq"]:
    v = r[k]; print(k, v[0], v[-1])
i = np.argmax(r["T2"]); print("sample max", r.t[i], r["T2"][i]-300)
print("events", r.meta["event_times"])
