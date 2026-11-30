"""I-3 Step 2.1: baseline (Rload = 12 Ohm) steady-cycle load power and efficiency, bound through v2proto.evidence.
Run from C:/z/V-CYC-H with the simheat-use python."""
import sys; sys.path.insert(0, "C:/z/V-CYC-H")
import json
import numpy as np
from v2proto.runner import Model
from v2proto.evidence import Evidence, verify_binding
from v2proto import helpers as h

W = "C:/z/V-CYC-H/.physlab_tmp/v2work"
T0, T1 = 1.40, 1.60            # 8th complete AC cycle, as the question defines it

m = Model(f"{W}/models/BridgeRig.mo")
ev = Evidence(f"{W}/evidence.json", "I-3", prompt_path=f"{W}/prompt.md")
ev.model(m)

# stop = 2.0 s (10 cycles) so cycles 9-10 are available for the convergence screen; base tol 1e-8, 4000 intervals
runs = m.variants(stop=2.0, intervals=4000, tol=1e-8, params={"Rload": 12.0, "t0": T0, "t1": T1})


def p_load_base(run):
    """Mean load power over [t0, t1] from event-exact energy snapshots: (E_load(t1) - E_load(t0)) / (t1 - t0)."""
    return (run["E_load_t1"][-1] - run["E_load_t0"][-1]) / (T1 - T0)


def eta_base(run):
    """Cycle efficiency: load energy over source energy across [t0, t1], from event-exact energy snapshots."""
    return (run["E_load_t1"][-1] - run["E_load_t0"][-1]) / (run["E_src_t1"][-1] - run["E_src_t0"][-1])


def mag_storage(run):
    return run["W_mag"]


def mag_net_inflow(run):
    return run["P_src"] - run["P_pri"] - run["P_diodes"] - run["P_load"]


bal = ev.balance("energy_base_12ohm", runs["grid"], storage=mag_storage, net_inflow=mag_net_inflow,
                 boundary="whole isolated circuit (source excluded) over [0, 2] s: storage = magnetic energy of the "
                         "coupled inductors; inflow = source power minus Joule power of Rpri, the 4 diodes and Rload",
                 provenance="W_mag = L1 i1^2/2 + M i1 i2 + L2 i2^2/2 (declared, xfmr.i1/i2); P_src = -src.v*src.i; "
                            "P_pri = rPri.v*rPri.i; P_diodes = sum dk.v*dk.i; P_load = rLoad.v*rLoad.i (declared in "
                            "BridgeRig.mo); integral by trapezoid on the 40007-interval output grid",
                 budget_abs=1e-4)

p = ev.claim("s2.p_load_base", "W", p_load_base, runs,
             definition="(1/0.2 s) * integral of rLoad.v*rLoad.i over the 8th cycle t in [1.40, 1.60] s, Rload = 12 Ohm "
                        "(event-exact energy snapshots of der(E_load) = P_load)",
             budget_abs=1e-5, budget_rel=2e-4, balances=["energy_base_12ohm"])
e = ev.claim("s2.eta_base", "1", eta_base, runs,
             definition="integral of P_load / integral of P_src over t in [1.40, 1.60] s at Rload = 12 Ohm, "
                        "P_src = -src.v*src.i (power delivered by the AC source)",
             budget_abs=1e-6, budget_rel=2e-4, balances=["energy_base_12ohm"])
ev.write()
ev.answer(["s2.p_load_base", "s2.eta_base"], f"{W}/answer.json")
problems = verify_binding(f"{W}/answer.json", f"{W}/evidence.json")

# ---- supporting checks (reported in notes.md, not part of the bound claims) ----
r = runs["tol"]
diag = {}
# 1. diode law in the output matches the question's PWL characteristic
Goff, Vk, Ron = 1e-5, 0.70, 0.20
law = lambda v: np.where(v < Vk, Goff * v, Goff * Vk + (v - Vk) / Ron)
diag["diode_law_max_abs_err_A"] = max(float(np.max(np.abs(r[f"d{k}.i"] - law(r[f"d{k}.v"])))) for k in range(1, 5))
# 2. galvanic isolation: no current through the secondary reference ground; primary/secondary port currents separate
diag["sec_ground_current_max_A"] = float(np.max(np.abs(r["gndSec.p.i"]))) if "gndSec.p.i" in r.cols else "not output"
# 3. cycle-to-cycle convergence of the per-cycle means (cycles 1..10)
for name in ("P_load", "P_src"):
    diag[f"cycles_{name}"] = h.cycles(r, name, 0.2, 0.0, 10)
# 4. sample-based (helper) mean as an independent route to the same window statistic
pl_h, ps_h = h.mean(r, "P_load", T0, T1), h.mean(r, "P_src", T0, T1)
diag["helper_mean_P_load"], diag["helper_eta"] = pl_h, pl_h / ps_h
diag["cycle8_minus_cycle10_P_load"] = diag["cycles_P_load"]["means"][7] - diag["cycles_P_load"]["means"][9]
diag["energy_balance_max_residual_J"] = bal
diag["values"] = {s: ev.doc["claims"][s]["reproduced"] for s in ("s2.p_load_base", "s2.eta_base")}
diag["verify_binding"] = problems
(open(f"{W}/analysis/step2_base_diagnostics.json", "w")).write(json.dumps(diag, indent=1, default=float))
print(json.dumps(diag, indent=1, default=float))
assert problems == [], problems
