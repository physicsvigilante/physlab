"""Step 3 (seated occupant, v = 16 m/s): run the native model on one-factor variants and bind each slot."""
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\z\V-FIT-T")
sys.path.insert(0, str(ROOT))
from v2proto.runner import Model  # noqa: E402
from v2proto.evidence import Evidence, verify_binding  # noqa: E402

WORK = ROOT / ".physlab_tmp" / "v2work"
OMEGA = 2 * np.pi * 16.0 / 8.0          # rad/s, road excitation at 16 m/s (period 0.5 s)
PERIOD = 2 * np.pi / OMEGA
STOP = 40.0                              # s; slowest mode decays with tau = 0.754 s -> ~40 tau before the window
N_PER = 20                               # analysis window: last 20 whole periods, [30 s, 40 s]
T0 = STOP - N_PER * PERIOD


def _window(run, name):
    t, y = run.t, run[name]
    t, idx = np.unique(t, return_index=True)            # drop duplicated event rows (none expected)
    y = y[idx]
    sel = t >= T0 - 1e-12
    return t[sel], y[sel]


def _harmonic_fit(t, y, w):
    """Least-squares fit y ~ c0 + a cos(w t) + b sin(w t); returns (c0, amplitude, residual_rms)."""
    A = np.column_stack([np.ones_like(t), np.cos(w * t), np.sin(w * t)])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ coef
    return coef[0], float(np.hypot(coef[1], coef[2])), float(np.sqrt(np.mean(res**2)))


def a_occupant_amp(run):
    t, a = _window(run, "ao")
    c0, amp, res = _harmonic_fit(t, a, OMEGA)
    assert res < 1e-5 * amp, f"not a pure periodic steady state (fit residual {res})"
    return amp


def x_body_amp(run):
    t, x = _window(run, "xb")
    c0, amp, res = _harmonic_fit(t, x, OMEGA)
    assert res < 1e-5 * amp, f"not a pure periodic steady state (fit residual {res})"
    return amp


def p_susp_mean(run):
    # steady-state damper power = mean + 2*omega harmonic; mean over whole periods = fitted constant
    t, p = _window(run, "P_susp")
    c0, amp, res = _harmonic_fit(t, p, 2 * OMEGA)
    assert res < 1e-5 * max(abs(c0), amp), f"not a pure periodic steady state (fit residual {res})"
    return c0


def a_occupant_rms(run):
    t, a = _window(run, "ao")
    c0, amp, res = _harmonic_fit(t, a, OMEGA)
    assert res < 1e-5 * amp, f"not a pure periodic steady state (fit residual {res})"
    return float(np.sqrt(c0**2 + amp**2 / 2))


DEFS = {
    "s3.a_occupant": ("m/s2", a_occupant_amp, (1e-6, 2e-4),
                      "half peak-to-peak of occupant acceleration ao = der(vo) in periodic steady state: amplitude of "
                      "least-squares fit c0 + a cos(wt) + b sin(wt), w = 2*pi*v/lambda, over [30 s, 40 s] (20 periods)"),
    "s3.x_body": ("m", x_body_amp, (1e-9, 2e-4),
                  "half peak-to-peak of body displacement xb (from static equilibrium) in periodic steady state; "
                  "fundamental-harmonic least-squares amplitude over [30 s, 40 s] (20 periods)"),
    "s3.p_susp": ("W", p_susp_mean, (1e-6, 2e-4),
                  "time mean over whole periods of P_susp = cs*(vw-vb)^2 in steady state: constant term of the "
                  "least-squares fit c0 + a cos(2wt) + b sin(2wt) over [30 s, 40 s] (20 whole periods)"),
    "s3.a_rms": ("m/s2", a_occupant_rms, (1e-6, 2e-4),
                 "RMS over whole periods of occupant acceleration ao in steady state, sqrt(c0^2 + amp^2/2) from the "
                 "fundamental fit over [30 s, 40 s]"),
}


def road_power(r):
    return 180e3 * (0.010 * np.sin(OMEGA * r.t) - r["xw"]) * 0.010 * OMEGA * np.cos(OMEGA * r.t)


def stored_plus_heat(r):
    return r["E_store"] + r["E_susp"] + r["E_seat"]


if __name__ == "__main__":
    t_start = time.time()
    m = Model(WORK / "models" / "QuarterCarSeat.mo")
    print("diagnostics:", m.diagnostics)
    ev = Evidence(WORK / "evidence.json", "I-8 step 3 (thin arm)", prompt_path=WORK / "prompt.md")
    ev.model(m)
    INTERVALS = 8000                     # 0.005 s output step = 100 samples per period; grid variant 80007
    runs = m.variants(stop=STOP, intervals=INTERVALS, tol=1e-8)
    for k, r in runs.items():
        print(k, r.ok, r.meta["status"], r.meta["solver_log"][:2], r.meta.get("log_tail", "")[-500:])

    for slot, (unit, fn, (ba, br), d) in DEFS.items():
        val = ev.claim(slot, unit, fn, runs, definition=d, budget_abs=ba, budget_rel=br)
        c = ev.doc["claims"][slot]["reproduced"]
        print(slot, repr(val), c["status"], c["spread"], c["budget"], c["problems"])

    # energy balance on the fine-grid run (dt = 0.0005 s keeps trapezoidal quadrature of road power << budget): road work in = storage change + heat in both dampers
    ev.balance("energy", runs["grid"], storage=stored_plus_heat, net_inflow=road_power,
               boundary="wheel + body + occupant + tyre/suspension/seat springs + both dampers (damper heat counted "
                        "as stored in E_susp, E_seat); the road contact point is outside",
               provenance="E_store: kinetic 1/2 m v^2 of each mass + elastic 1/2 k dx^2 of tyre, suspension, cushion "
                          "(model variable E_store); E_susp/E_seat: model integrators of damper power; inflow: tyre "
                          "force kt*(y-xw) times contact-point velocity Y0*omega*cos(omega t), recomputed here",
               budget_abs=1e-3)
    print("balance", ev.doc["balances"]["energy"]["max_abs_residual"])
    ev.write()
    ev.answer(list(DEFS), WORK / "answer.json")
    probs = verify_binding(WORK / "answer.json", WORK / "evidence.json")
    print("verify_binding:", probs)
    print("runs:", len(runs), "builds: 1", "wall s:", time.time() - t_start)
