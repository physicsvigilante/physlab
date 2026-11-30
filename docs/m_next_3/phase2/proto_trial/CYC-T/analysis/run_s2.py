"""I-3 slots s2.p_load_base and s2.eta_base: native runs of models/BridgeRect.mo, bound through v2proto.evidence."""
import sys, time, json
sys.path.insert(0, "C:/z/V-CYC-T")
import numpy as np
from v2proto.runner import Model
from v2proto.evidence import Evidence, verify_binding

WORK = "C:/z/V-CYC-T/.physlab_tmp/v2work"
T0, T1 = 1.40, 1.60          # 8th complete AC cycle (f = 5 Hz)

t_start = time.time()
m = Model(f"{WORK}/models/BridgeRect.mo")
ev = Evidence(f"{WORK}/evidence.json", "I-3", prompt_path=f"{WORK}/prompt.md")
ev.model(m)

# stop exactly at T1; window accumulators Wload/Wsrc integrate only over [T0, T1) (time events at T0, T1)
STOP, INTERVALS, TOL = 1.6, 3200, 1e-8
runs = m.variants(stop=STOP, intervals=INTERVALS, tol=TOL)
for k, r in runs.items():
    print(k, r.ok, r.meta["solver_log"], len(r.meta["event_times"]), r.meta.get("log_tail"))


def p_load_cycle(run):
    """mean load power over the 8th cycle: (integral_{1.40}^{1.60} v_load*i_load dt) / 0.20 s, via solver accumulator Wload"""
    assert abs(run.t[-1] - 1.60) < 1e-12
    return run["Wload"][-1] / (1.60 - 1.40)


def eta_cycle(run):
    """steady-cycle efficiency: integral of P_load / integral of P_src over [1.40, 1.60] (solver accumulators)"""
    assert abs(run.t[-1] - 1.60) < 1e-12
    return run["Wload"][-1] / run["Wsrc"][-1]


def storage(run):
    # magnetic energy + energy dissipated so far - energy supplied so far (all solver states / model variables)
    return run["E_mag"] + run["Eload"] + run["Epri"] + run["Ediode"] - run["Esrc"]


def no_inflow(run):
    return np.zeros_like(run.t)


bal = ev.balance("energy_whole_circuit", runs["tol"], storage=storage, net_inflow=no_inflow,
                 boundary="source + R_pri + transformer (both windings) + 4 diodes + R_load; source energy counted as "
                          "negative storage, dissipation as positive storage, so the net inflow is zero",
                 provenance="E_mag = L1 i1^2/2 + M i1 i2 + L2 i2^2/2 from the Transformer law (xfmr.i1, xfmr.i2); "
                            "Esrc, Eload, Epri, Ediode are model accumulators der(E) = v*i of each component",
                 budget_abs=1e-5)
print("energy balance residual", bal)

p = ev.claim("s2.p_load_base", "W", p_load_cycle, runs,
             definition="(1/0.2 s) * integral over t in [1.40, 1.60] s of rLoad.v*rLoad.i, R_load = 12 Ohm",
             budget_abs=1e-5, budget_rel=2e-4)
e = ev.claim("s2.eta_base", "1", eta_cycle, runs,
             definition="integral of P_load / integral of P_src over [1.40, 1.60] s, P_src = -src.v*src.i "
                        "(power delivered by the AC source), R_load = 12 Ohm",
             budget_abs=1e-6, budget_rel=2e-4)
for s in ("s2.p_load_base", "s2.eta_base"):
    c = ev.doc["claims"][s]["reproduced"]
    print(s, ev.doc["claims"][s]["value"], c["status"], c["spread"], c["budget"])

# cycle-to-cycle convergence (7th vs 8th cycle) on the reported run
r = runs["tol"]
p7, e7 = r["WloadP"][-1] / 0.2, r["WloadP"][-1] / r["WsrcP"][-1]
print("cycle7 P_load", p7, "eta", e7, "| diff vs cycle8", p - p7, e - e7)

ev.write()
ev.answer(["s2.p_load_base", "s2.eta_base"], f"{WORK}/answer.json")
print("verify_binding", verify_binding(f"{WORK}/answer.json", f"{WORK}/evidence.json"))
json.dump({"cycle7_p_load": p7, "cycle7_eta": e7, "energy_residual": bal,
           "p_src_cycle8": r["Wsrc"][-1] / 0.2, "wall_s": time.time() - t_start},
          open(f"{WORK}/analysis/run_s2_extra.json", "w"), indent=1)
print("wall", time.time() - t_start)
