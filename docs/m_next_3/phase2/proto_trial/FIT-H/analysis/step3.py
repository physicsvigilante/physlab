"""Step 3 claims at v = 16 m/s (road frequency v/lambda = 2 Hz, period 0.5 s)."""
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\z\V-FIT-H")
sys.path.insert(0, str(ROOT))
from v2proto.runner import Model  # noqa: E402
from v2proto.evidence import Evidence, verify_binding  # noqa: E402
from v2proto import helpers as h  # noqa: E402

WORK = ROOT / ".physlab_tmp" / "v2work"
F = 16.0 / 8.0          # road excitation frequency [Hz]
PER = 1.0 / F           # 0.5 s
STOP = 30.0             # slowest free mode decays as exp(-1.327 t): exp(-1.327*26) ~ 1e-15 at window start
T0, T1 = 26.0, 30.0     # analysis window: last 8 whole periods
INTERVALS = 6000        # output spacing 5 ms = 100 samples per period

t_start = time.time()
m = Model(WORK / "models" / "QuarterCarSeat.mo")
print("diagnostics:", m.diagnostics)
ev = Evidence(WORK / "evidence.json", "I-8 step 3 (helpers arm)", prompt_path=WORK / "prompt.md")
ev.model(m)
runs = m.variants(stop=STOP, intervals=INTERVALS, tol=1e-8)
for k, r in runs.items():
    print(k, r.ok, r.meta["status"], r.meta["solver_log"][:2], r.meta.get("log_tail", "")[-300:])


def half_p2p(run, col):
    """Half of (max - min) over the last two periods [29, 30]; extrema refined by the parabola in h.peak.
    Each extremum is searched in three one-period windows starting at 29.0, 29.25 and 29.5 s (offset by half a
    period); windows where it falls on an edge raise and are skipped; the largest max / smallest min wins."""
    best_max, best_min = -float("inf"), float("inf")
    for a in (T1 - 2 * PER, T1 - 1.5 * PER, T1 - PER):
        for kind in ("max", "min"):
            try:
                val = h.peak(run, col, a, a + PER, kind)
            except ValueError:
                continue
            if kind == "max":
                best_max = max(best_max, val)
            else:
                best_min = min(best_min, val)
    return 0.5 * (best_max - best_min)


def a_occ(run):
    return half_p2p(run, "ao")


def x_body(run):
    return half_p2p(run, "zb")


def p_susp(run):
    return h.mean(run, "P_susp", T0, T1)


def a_rms(run):
    return h.rms(run, "ao", T0, T1)


vals = {}
vals["s3.a_occupant"] = ev.claim("s3.a_occupant", "m/s2", a_occ, runs,
    definition="half peak-to-peak of occupant acceleration ao = der(vo) over the last two road periods [29, 30] s "
               "(v = 16 m/s, f = 2 Hz), extrema refined by parabola (helpers.peak)", budget_abs=1e-6, budget_rel=2e-4)
vals["s3.x_body"] = ev.claim("s3.x_body", "m", x_body, runs,
    definition="half peak-to-peak of body displacement zb (from static equilibrium) over [29, 30] s",
    budget_abs=1e-9, budget_rel=2e-4)
vals["s3.p_susp"] = ev.claim("s3.p_susp", "W", p_susp, runs,
    definition="time mean of cs*(vw-vb)^2 over 8 whole road periods [26, 30] s", budget_abs=1e-6, budget_rel=2e-4)
vals["s3.a_rms"] = ev.claim("s3.a_rms", "m/s2", a_rms, runs,
    definition="RMS of occupant acceleration ao over 8 whole road periods [26, 30] s", budget_abs=1e-6, budget_rel=2e-4)

r = runs["tol"]
import numpy as np  # noqa: E402
ev.balance("mechanical_energy", r, storage=lambda r: r["E_mech"] + r["E_susp"] + r["E_seat"] - r["W_road"],
           net_inflow=lambda r: 0 * r.t,
           boundary="wheel + body + occupant masses with tyre, suspension and seat springs; road work in, damper heat out",
           provenance="E_mech (declared kinetic + elastic energy); W_road, E_susp, E_seat are solver-integrated "
                      "accumulators of P_road = kt*(y-zw)*dy/dt, P_susp = Fd*(vw-vb), P_seat = Fcd*(vb-vo)",
           budget_abs=1e-5)  # ~2e-8 of W_road(30 s) ~ 450 J; first attempt at 1e-6 J gave 2.9e-6 J (see notes.md)
ev.write()
ev.answer(["s3.a_occupant", "s3.x_body", "s3.p_susp", "s3.a_rms"], WORK / "answer.json")
print("verify:", verify_binding(WORK / "answer.json", WORK / "evidence.json"))
for s, c in ev.doc["claims"].items():
    rp = c["reproduced"]
    print(s, repr(c["value"]), rp["status"], rp["dominant_factor"], rp["spread"], rp["budget"], rp["problems"])
print("balance:", ev.doc["balances"])
# cross-checks (not claims): harmonic amplitudes over 8 whole periods
for col in ("ao", "zb"):
    print(col, "harmonic1", h.harmonic(r, col, F, T0, T1), "harm2", h.harmonic(r, col, F, T0, T1, k=2))
cyc = h.cycles(r, "P_susp", PER, 20.0, 20)
print("per-cycle P_susp drift (last 5):", cyc["drift"][-5:])
print("period-mean damper heat from accumulator over [26,30]:",
      (np.interp(T1, r.t, r["E_susp"]) - np.interp(T0, r.t, r["E_susp"])) / (T1 - T0))
print("E_mech max:", float(np.max(np.abs(r["E_mech"]))))
print("wall", time.time() - t_start)
