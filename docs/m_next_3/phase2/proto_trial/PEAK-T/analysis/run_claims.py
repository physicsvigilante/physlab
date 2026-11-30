r"""I-5 slots s2.dt2_peak_a and s2.t90_a (Case A, Vh = 30 V). Run from C:\z\V-PEAK-T."""
import sys, time, json
sys.path.insert(0, r"C:\z\V-PEAK-T")
import numpy as np
from scipy.optimize import brentq
from v2proto.runner import Model
from v2proto.evidence import Evidence, verify_binding

W = r"C:\z\V-PEAK-T\.physlab_tmp\v2work"
T_AMB = 300.0
# independent (Python) steady state for Case A, Vh = 30 V: T2 = Tamb, Vh^2/Rh(T1) = G1 (T1 - Tamb)
T1_EQ = brentq(lambda T1: 30.0**2 / (10.0 * (1 + 0.004 * (T1 - 300.0))) - 0.40 * (T1 - 300.0), 300.0, 1000.0,
               xtol=1e-13)
X_EQ = (0.010 * T1_EQ / (T1_EQ + T_AMB) - 0.005) / 200.0e-4


def dt2_peak_a(run):
    """Peak T2 - Tamb: value recorded by the model at the (root-found) zero crossing of der(T2);
    cross-checked against the global sampled maximum refined by a parabola through the 3 top samples."""
    ev = float(run["dT2_peak"][-1])
    t, y = run.t, run["T2"] - T_AMB
    keep = np.r_[np.diff(t) > 0, True]          # event instants appear twice: keep the post-event sample
    t, y = t[keep], y[keep]
    i = int(np.argmax(y))
    if not (0 < i < len(y) - 1):
        raise ValueError("sampled maximum at the boundary")
    j = [i - 1, i, i + 1]
    h = t[i + 1] - t[i]
    c = np.polyfit((t[j] - t[i]) / h, y[j], 2)
    smp = float(np.polyval(c, -c[1] / (2 * c[0])))
    if abs(smp - ev) > 1e-5:
        raise ValueError(f"event peak {ev} disagrees with sampled peak {smp}")
    if np.sum(np.diff(np.sign(run["dT2"][run.t > 0])) != 0) > 1:
        raise ValueError("der(T2) changes sign more than once: peak is not unique")
    return ev


def t90_a(run):
    """First time x >= 0.9 x_eq: model when-event time (x_eq from the model's closed-form parameter);
    cross-checked against linear interpolation of the samples using x_eq from an independent brentq solve."""
    ev = float(run["t90"][-1])
    t, x = run.t, run["x"]
    k = int(np.argmax(x >= 0.9 * X_EQ))
    if k == 0 or x[k] < 0.9 * X_EQ:
        raise ValueError("x never reached 0.9 x_eq")
    smp = t[k - 1] + (0.9 * X_EQ - x[k - 1]) * (t[k] - t[k - 1]) / (x[k] - x[k - 1])
    if abs(smp - ev) > 1e-4:
        raise ValueError(f"event t90 {ev} disagrees with sampled t90 {smp}")
    if abs(x[-1] - X_EQ) > 1e-4 * X_EQ:
        raise ValueError(f"x(stop) {x[-1]} not at x_eq {X_EQ}: steady state not reached")
    return ev


if __name__ == "__main__":
    t0 = time.time()
    ev = Evidence(W + r"\evidence.json", "I-5", prompt_path=W + r"\prompt.md")
    m = ev.model(Model(W + r"\models\TwoChamber.mo"))
    print("diagnostics:", m.diagnostics)
    runs = m.variants(stop=200.0, intervals=20000, tol=1e-8)
    for k, r in runs.items():
        print(k, r.meta["status"], r.meta["solver_log"][-1:], r.meta["warnings"][:3])
    a = ev.claim("s2.dt2_peak_a", "K", dt2_peak_a, runs,
                 definition="max over t>=0 of T2(t)-300 K, Case A (cv1=5/2, cv2=3/2), Vh=30 V, from uniform 300 K, x(0)=0",
                 budget_abs=1e-4, budget_rel=2e-4)
    b = ev.claim("s2.t90_a", "s", t90_a, runs,
                 definition="first t with x(t) >= 0.9 x_eq, x_eq = steady displacement at Vh=30 V, Case A",
                 budget_abs=1e-3, budget_rel=2e-4)
    r = runs["tol"]
    bal = ev.balance("energy", r, storage=lambda r: r["U"], net_inflow=lambda r: r["P_h"] - r["Q1"] - r["Q2"],
                     boundary="both gas chambers (divider internal, total volume fixed: no net boundary work)",
                     provenance="U = n1 cv1 R T1 + n2 cv2 R T2 (model energy equations); inflow = Joule P_h minus leaks Q1, Q2",
                     budget_abs=1e-3)
    ev.write()
    ev.answer(["s2.dt2_peak_a", "s2.t90_a"], W + r"\answer.json")
    probs = verify_binding(W + r"\answer.json", W + r"\evidence.json")
    for s in ("s2.dt2_peak_a", "s2.t90_a"):
        c = ev.doc["claims"][s]["reproduced"]
        print(s, ev.doc["claims"][s]["value"], c["status"], c["values"], c["spread"], c["budget"], c["problems"])
    print("energy residual", bal, "x_eq", X_EQ, "T1_eq", T1_EQ, "x(200)", r["x"][-1],
          "E_in-dU", r["E_in"][-1] - (r["U"][-1] - r["U"][0]), "t_peak", r["t_peak"][-1])
    print("verify_binding:", probs, "wall", time.time() - t0)
