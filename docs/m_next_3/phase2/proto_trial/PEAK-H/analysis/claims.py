"""I-5, Case A (Vh = 30 V): s2.dt2_peak_a and s2.t90_a, bound through v2proto.evidence."""
import sys, json, time
sys.path.insert(0, r"C:\z\V-PEAK-H")
import numpy as np
from v2proto.runner import Model
from v2proto.evidence import Evidence, verify_binding
from v2proto import helpers as h

W = r"C:\z\V-PEAK-H\.physlab_tmp\v2work"
t_start = time.time()
m = Model(W + r"\models\TwoChamber.mo")
print("build diagnostics:", m.diagnostics)
ev = Evidence(W + r"\evidence.json", "I-5", prompt_path=W + r"\prompt.md")
ev.model(m)

STOP, INTERVALS, TOL = 80.0, 8000, 1e-8   # output spacing 0.01 s; grid variant 80007 intervals
runs = m.variants(stop=STOP, intervals=INTERVALS, tol=TOL)
for k, r in runs.items():
    print(k, r.ok, r.meta["solver_log"], len(r.t), r.meta.get("failure"))


def x_eq_steady(run=None):
    """Steady state of the model equations: der(T1)=der(T2)=0 and der(x)=0 => W=0, Q2=0 => T2=Tamb,
    Ph(T1)=Q1(T1): G1*Rref*alphaR*d^2 + G1*Rref*d - Vh^2 = 0, d=T1-Tamb (Tref=Tamb).
    Equal moles and equal pressure => V1/V2 = T1/T2, so V1 = (V10+V20)*T1/(T1+Tamb), x = (V1-V10)/A."""
    G1, Rref, aR, Vh, Tamb, V10, V20, A = 0.40, 10.0, 0.004, 30.0, 300.0, 5.0e-3, 5.0e-3, 200.0e-4
    a, b, c = G1 * Rref * aR, G1 * Rref, -Vh ** 2
    d = (-b + np.sqrt(b * b - 4 * a * c)) / (2 * a)
    T1 = Tamb + d
    return ((V10 + V20) * T1 / (T1 + Tamb) - V10) / A


def dt2_peak(run):
    """max over t of T2 - Tamb: interior maximum of dT2, parabola-refined (helpers.peak) on [0, stop]."""
    return h.peak(run, "dT2", 0.0, run.t[-1], kind="max")


def t90(run):
    """first time x(t) reaches 0.90 * x_eq (linear interpolation between samples; helpers.crossing)."""
    return h.crossing(run, "x", 0.90 * x_eq_steady(), direction="up")


v_peak = ev.claim("s2.dt2_peak_a", "K", dt2_peak, runs,
                  definition="max_{t>=0} [T2(t) - T_amb], Case A (cv1=5/2, cv2=3/2), Vh=30 V, from uniform 300 K, x(0)=0",
                  budget_abs=1e-4, budget_rel=2e-4)
v_t90 = ev.claim("s2.t90_a", "s", t90, runs,
                 definition="first t with x(t) = 0.90*x_eq, x_eq = steady-state divider displacement at Vh=30 V (Case A)",
                 budget_abs=1e-3, budget_rel=2e-4)

# Energy balance on the tight run: total internal energy vs integrated Ph - Q1 - Q2 (divider work cancels internally)
res = ev.balance("energy_caseA", runs["tol"], storage=lambda r: r["U"],
                 net_inflow=lambda r: r["Ph"] - r["Q1"] - r["Q2"],
                 boundary="both gas chambers together (divider work is internal: +W leaves Ch.1, enters Ch.2)",
                 provenance="U = n1*cv1*R*(T1-T0) + n2*cv2*R*(T2-T0) (model declaration); Ph = Vh^2/Rh (heater law); "
                            "Q1 = G1*(T1-Tamb), Q2 = G2*(T2-Tamb) (conductance laws); all model variables",
                 budget_abs=1e-3)

# Independent checks recorded in notes: long run reaches the analytic x_eq; peak is not at the window edge
long = m.run(stop=400.0, intervals=4000, tol=TOL, label="long")
xe = x_eq_steady()
checks = {"x_eq_analytic": xe, "x_end_long_run": float(long["x"][-1]), "T1_end_long_run": float(long["T1"][-1]),
          "dT2_end_long_run": float(long["dT2"][-1]),
          "peak_time_tol_run": float(runs["tol"].t[np.argmax(runs["tol"]["dT2"])]),
          "energy_balance_max_abs_residual_J": res,
          "dx_dt_at_t90_tol_run": float(np.interp(v_t90, runs["tol"].t, runs["tol"]["W"] / (runs["tol"]["p"] * 200.0e-4))),
          "claim_values": {s: ev.doc["claims"][s]["reproduced"] for s in ("s2.dt2_peak_a", "s2.t90_a")}}
ev.write()
ev.answer(["s2.dt2_peak_a", "s2.t90_a"], W + r"\answer.json")
print(json.dumps(checks, indent=1, default=float))
print("verify_binding:", verify_binding(W + r"\answer.json", W + r"\evidence.json"))
print("elapsed s:", time.time() - t_start)
