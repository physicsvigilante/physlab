"""Independent deterministic oracle generator for PhysLab M-next-2 Slice B (R3a).

Derives all nine R3a reference trajectories (E0a, E0b, E0c, E1, E2, E3, E4, E5, E5b)
strictly from first-principles physics, MSL 4.1.0 component equations, and independent
NumPy / SciPy / mpmath numerics. Never imports physlab or invokes OMC.

Run with:
    C:\\Users\\samee\\miniconda3\\envs\\simheat-use\\python.exe benchmarks/r3a/oracles/generate.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp

VALUES_DIR = Path(__file__).resolve().parent / "values"

# Absolute floors a_z per SI unit (consistent with r2/harness.py & allowlist.toml [floors]).
A_Z: dict[str, float] = {
    "V": 1e-6,
    "A": 1e-6,
    "W": 1e-5,
    "J": 1e-4,
    "K": 1e-6,
    "m": 1e-7,
    "m/s": 1e-7,
    "N": 1e-5,
    "Ohm": 1e-6,
    "1": 1e-7,
    "s": 1e-6,
}


def _clean(val: float) -> float:
    """Normalize -0.0 to 0.0 and assert finiteness for deterministic JSON output."""
    x = float(val)
    if not math.isfinite(x):
        raise ValueError(f"Non-finite oracle value: {val!r}")
    return 0.0 if x == 0.0 else x


def _series(arr: Any) -> list[float]:
    return [_clean(v) for v in arr]


def _scale_s_z(values: list[float], unit: str) -> float:
    """Compute S_z scale consistent with r2/grader.py §1."""
    s = max(values) - min(values)
    mag = max(abs(v) for v in values)
    if s <= 1e-12 * max(mag, 1.0):
        if mag > 0.0:
            s = max(s, mag if unit != "K" else max(abs(max(values) - 273.15), 1.0))
    return _clean(s)


def _build_payload(
    case_id: str,
    method: str,
    t: list[float],
    series: dict[str, list[float]],
    units: dict[str, str],
    *,
    events: list[dict[str, Any]] | None = None,
    checks: dict[str, float] | None = None,
) -> dict[str, Any]:
    n = len(t)
    for k, v in series.items():
        if len(v) != n:
            raise ValueError(f"{case_id}.{k}: length {len(v)} != {n}")
    s_z = {k: _scale_s_z(v, units[k]) for k, v in series.items()}
    return {
        "case_id": case_id,
        "method": method,
        "t": _series(t),
        "series": {k: _series(v) for k, v in series.items()},
        "units": dict(units),
        "S_z": s_z,
        "events": events or [],
        "independent_checks": {k: _clean(v) for k, v in (checks or {}).items()},
    }


# ------------------------------------------------------------------ E0a: RC Charging
def generate_e0a() -> dict[str, Any]:
    """E0a: Series DC RC charging with Joule heating into an adiabatic HeatCapacitor."""
    V_src = 10.0
    R_val = 2.0
    C_val = 0.5
    v_0 = 0.0
    C_th = 100.0
    T_0 = 300.0
    stop = 10.0
    tau = R_val * C_val  # 1.0 s

    t = np.linspace(0.0, stop, 201)
    mp.mp.dps = 50
    v_c, i_r, p_r, T_hc = [], [], [], []
    for ti in t:
        tm = mp.mpf(str(float(ti)))
        e1 = mp.exp(-tm / mp.mpf(str(tau)))
        e2 = mp.exp(-2 * tm / mp.mpf(str(tau)))
        vc = mp.mpf(str(V_src)) - (mp.mpf(str(V_src)) - mp.mpf(str(v_0))) * e1
        ir = (mp.mpf(str(V_src)) - mp.mpf(str(v_0))) / mp.mpf(str(R_val)) * e1
        pr = mp.mpf(str(R_val)) * ir * ir
        dE_th = mp.mpf("0.5") * mp.mpf(str(C_val)) * (mp.mpf(str(V_src)) - mp.mpf(str(v_0))) ** 2 * (1 - e2)
        Th = mp.mpf(str(T_0)) + dE_th / mp.mpf(str(C_th))
        v_c.append(float(vc))
        i_r.append(float(ir))
        p_r.append(float(pr))
        T_hc.append(float(Th))

    # Independent SciPy ODE cross-check
    def rhs(_t, y):
        vc_, Th_ = y
        ir_ = (V_src - vc_) / R_val
        return [ir_ / C_val, (R_val * ir_ * ir_) / C_th]

    sol = solve_ivp(rhs, (0.0, stop), [v_0, T_0], t_eval=t, method="DOP853", rtol=1e-12, atol=1e-14)
    assert sol.success
    max_ode_err = max(float(np.max(np.abs(sol.y[0] - v_c))), float(np.max(np.abs(sol.y[1] - T_hc))))
    assert max_ode_err < 1e-10, f"E0a analytic vs ODE mismatch: {max_ode_err}"

    # Verify 50/50 energy balance: W_src(t) = E_C(t) + dE_th(t)
    w_src = [C_val * V_src * vc for vc in v_c]
    e_bal = max(abs(w - (0.5 * C_val * vc * vc + C_th * (Th - T_0))) for w, vc, Th in zip(w_src, v_c, T_hc))
    assert e_bal < 1e-10, f"E0a First Law mismatch: {e_bal}"

    return _build_payload(
        "E0a_RCCharging",
        "analytic (mpmath 50-digit closed form; cross-checked against SciPy DOP853 rtol=1e-12, atol=1e-14)",
        t.tolist(),
        {"v_cap": v_c, "i_res": i_r, "P_loss": p_r, "T_cal": T_hc},
        {"v_cap": "V", "i_res": "A", "P_loss": "W", "T_cal": "K"},
        checks={"analytic_vs_ode_max_err": max_ode_err, "first_law_max_err_J": e_bal},
    )


# ------------------------------------------------------------------ E0b: RL Decay
def generate_e0b() -> dict[str, Any]:
    """E0b: Free RL current decay into a Resistor heating an adiabatic HeatCapacitor."""
    L_val = 0.5
    R_val = 2.0
    i_0 = 4.0
    C_th = 40.0
    T_0 = 300.0
    stop = 2.5
    tau = L_val / R_val  # 0.25 s

    t = np.linspace(0.0, stop, 201)
    mp.mp.dps = 50
    i_l, v_r, p_r, T_hc = [], [], [], []
    for ti in t:
        tm = mp.mpf(str(float(ti)))
        e1 = mp.exp(-tm / mp.mpf(str(tau)))
        e2 = mp.exp(-2 * tm / mp.mpf(str(tau)))
        il = mp.mpf(str(i_0)) * e1
        vr = mp.mpf(str(R_val)) * il
        pr = mp.mpf(str(R_val)) * il * il
        dE_th = mp.mpf("0.5") * mp.mpf(str(L_val)) * mp.mpf(str(i_0)) ** 2 * (1 - e2)
        Th = mp.mpf(str(T_0)) + dE_th / mp.mpf(str(C_th))
        i_l.append(float(il))
        v_r.append(float(vr))
        p_r.append(float(pr))
        T_hc.append(float(Th))

    def rhs(_t, y):
        il_, Th_ = y
        return [-R_val * il_ / L_val, (R_val * il_ * il_) / C_th]

    sol = solve_ivp(rhs, (0.0, stop), [i_0, T_0], t_eval=t, method="DOP853", rtol=1e-12, atol=1e-14)
    assert sol.success
    max_ode_err = max(float(np.max(np.abs(sol.y[0] - i_l))), float(np.max(np.abs(sol.y[1] - T_hc))))
    assert max_ode_err < 1e-10, f"E0b analytic vs ODE mismatch: {max_ode_err}"

    e0 = 0.5 * L_val * i_0 * i_0
    e_bal = max(abs(0.5 * L_val * il * il + C_th * (Th - T_0) - e0) for il, Th in zip(i_l, T_hc))
    assert e_bal < 1e-10, f"E0b First Law mismatch: {e_bal}"

    return _build_payload(
        "E0b_RLDecay",
        "analytic (mpmath 50-digit closed form; cross-checked against SciPy DOP853 rtol=1e-12, atol=1e-14)",
        t.tolist(),
        {"i_ind": i_l, "v_res": v_r, "P_loss": p_r, "T_cal": T_hc},
        {"i_ind": "A", "v_res": "V", "P_loss": "W", "T_cal": "K"},
        checks={"analytic_vs_ode_max_err": max_ode_err, "first_law_max_err_J": e_bal},
    )


# ------------------------------------------------------------------ E0c: LC Lossless Exchange
def generate_e0c() -> dict[str, Any]:
    """E0c: Undamped parallel LC harmonic energy exchange."""
    C_val = 0.01
    L_val = 0.04
    v_0 = 10.0
    i_0 = 0.0
    stop = 0.5
    omega = 1.0 / math.sqrt(L_val * C_val)  # 50.0 rad/s
    z0 = math.sqrt(L_val / C_val)  # 2.0 Ohm

    t = np.linspace(0.0, stop, 401)
    mp.mp.dps = 50
    w_mp = 1 / mp.sqrt(mp.mpf(str(L_val)) * mp.mpf(str(C_val)))
    z_mp = mp.sqrt(mp.mpf(str(L_val)) / mp.mpf(str(C_val)))
    v_c, i_l, e_tot = [], [], []
    for ti in t:
        tm = mp.mpf(str(float(ti)))
        vc = mp.mpf(str(v_0)) * mp.cos(w_mp * tm) - mp.mpf(str(i_0)) * z_mp * mp.sin(w_mp * tm)
        il = mp.mpf(str(i_0)) * mp.cos(w_mp * tm) + (mp.mpf(str(v_0)) / z_mp) * mp.sin(w_mp * tm)
        et = mp.mpf("0.5") * mp.mpf(str(C_val)) * vc * vc + mp.mpf("0.5") * mp.mpf(str(L_val)) * il * il
        v_c.append(float(vc))
        i_l.append(float(il))
        e_tot.append(float(et))

    def rhs(_t, y):
        vc_, il_ = y
        return [-il_ / C_val, vc_ / L_val]

    sol = solve_ivp(rhs, (0.0, stop), [v_0, i_0], t_eval=t, method="DOP853", rtol=1e-12, atol=1e-14)
    assert sol.success
    max_ode_err = max(float(np.max(np.abs(sol.y[0] - v_c))), float(np.max(np.abs(sol.y[1] - i_l))))
    assert max_ode_err < 1e-9, f"E0c analytic vs ODE mismatch: {max_ode_err}"

    e0 = 0.5 * C_val * v_0 * v_0 + 0.5 * L_val * i_0 * i_0
    e_bal = max(abs(e - e0) for e in e_tot)
    assert e_bal < 1e-14

    return _build_payload(
        "E0c_LCExchange",
        "analytic (mpmath 50-digit closed form; cross-checked against SciPy DOP853 rtol=1e-12, atol=1e-14)",
        t.tolist(),
        {"v_cap": v_c, "i_ind": i_l, "E_elec": e_tot},
        {"v_cap": "V", "i_ind": "A", "E_elec": "J"},
        checks={
            "omega_rad_per_s": omega,
            "Z0_ohm": z0,
            "analytic_vs_ode_max_err": max_ode_err,
            "first_law_max_err_J": e_bal,
        },
    )


# ------------------------------------------------------------------ E1: Unbalanced DC Wheatstone Bridge
def generate_e1() -> dict[str, Any]:
    """E1: Unbalanced DC Wheatstone bridge (equilibrium mode, exact Kirchhoff nodal solution)."""
    V_src = 12.0
    R1, R2, R3, R4, R5 = 10.0, 20.0, 30.0, 15.0, 25.0

    # Exact nodal KCL at nodes A (r1.n/r2.p/r5.p) and B (r3.n/r4.p/r5.n) with mpmath
    mp.mp.dps = 50
    G1, G2, G3, G4, G5 = (1 / mp.mpf(str(r)) for r in (R1, R2, R3, R4, R5))
    Vs = mp.mpf(str(V_src))
    a11, a12 = G1 + G2 + G5, -G5
    a21, a22 = -G5, G3 + G4 + G5
    b1, b2 = G1 * Vs, G3 * Vs
    det = a11 * a22 - a12 * a21
    vA = (b1 * a22 - a12 * b2) / det
    vB = (a11 * b2 - b1 * a21) / det
    v_bridge = vA - vB
    i_bridge = v_bridge * G5
    i1 = (Vs - vA) * G1
    i2 = vA * G2
    i3 = (Vs - vB) * G3
    i4 = vB * G4
    i_src = -(i1 + i3)  # MSL OnePort: p.i positive INTO source
    P_src = -Vs * i_src
    P_diss = i1 * i1 * R1 + i2 * i2 * R2 + i3 * i3 * R3 + i4 * i4 * R4 + i_bridge * i_bridge * R5

    # Cross-check with numpy.linalg.solve
    A_np = np.array([[1 / R1 + 1 / R2 + 1 / R5, -1 / R5], [-1 / R5, 1 / R3 + 1 / R4 + 1 / R5]])
    b_np = np.array([V_src / R1, V_src / R3])
    v_np = np.linalg.solve(A_np, b_np)
    lin_err = max(abs(float(vA) - v_np[0]), abs(float(vB) - v_np[1]))
    p_bal = abs(float(P_src - P_diss))
    assert lin_err < 1e-14 and p_bal < 1e-14

    return _build_payload(
        "E1_WheatstoneBridge",
        "analytic (mpmath 50-digit exact Kirchhoff nodal solution; cross-checked against NumPy linalg.solve)",
        [0.0],
        {
            "v_node_A": [float(vA)],
            "v_node_B": [float(vB)],
            "v_bridge": [float(v_bridge)],
            "i_bridge": [float(i_bridge)],
            "i_source": [float(i_src)],
            "Q_sink": [float(P_diss)],
            "P_source": [float(P_src)],
        },
        {
            "v_node_A": "V",
            "v_node_B": "V",
            "v_bridge": "V",
            "i_bridge": "A",
            "i_source": "A",
            "Q_sink": "W",
            "P_source": "W",
        },
        checks={"linalg_cross_check_err_V": lin_err, "power_balance_err_W": p_bal},
    )


# ------------------------------------------------------------------ E2: Switched Capacitor Bank Charge Sharing
def generate_e2() -> dict[str, Any]:
    """E2: Switched equal-capacitor charge sharing with Ron > 0, Goff = 0, useHeatPort = true."""
    C1 = 1.0
    C2 = 1.0
    v1_0 = 10.0
    v2_0 = 0.0
    R_on = 0.1
    t_sw = 0.1
    C_th = 100.0
    T_0 = 300.0
    stop = 1.0

    # Two smooth spans: [0.0, t_sw-] and [t_sw+, stop]
    t_pre = np.linspace(0.0, t_sw, 21)
    t_post = np.linspace(t_sw, stop, 181)
    t_all = np.concatenate([t_pre, t_post])

    mp.mp.dps = 50
    C1m, C2m = mp.mpf(str(C1)), mp.mpf(str(C2))
    Ceq = C1m * C2m / (C1m + C2m)  # 0.5 F
    tau = mp.mpf(str(R_on)) * Ceq  # 0.05 s
    v_f = (C1m * mp.mpf(str(v1_0)) + C2m * mp.mpf(str(v2_0))) / (C1m + C2m)  # 5.0 V
    dV0 = mp.mpf(str(v1_0)) - mp.mpf(str(v2_0))  # 10.0 V
    dE_tot = mp.mpf("0.5") * Ceq * dV0 * dV0  # 25.0 J

    v1_s, v2_s, isw_s, T_s = [], [], [], []
    # Pre-switch span (off = true, Goff = 0 => i_sw = 0)
    for _ in t_pre:
        v1_s.append(v1_0)
        v2_s.append(v2_0)
        isw_s.append(0.0)
        T_s.append(T_0)
    # Post-switch span (off = false, Ron = 0.1)
    for ti in t_post:
        dt = mp.mpf(str(float(ti))) - mp.mpf(str(t_sw))
        e1 = mp.exp(-dt / tau)
        e2 = mp.exp(-2 * dt / tau)
        v1 = v_f + (mp.mpf(str(v1_0)) - v_f) * e1
        v2 = v_f + (mp.mpf(str(v2_0)) - v_f) * e1
        isw = dV0 / mp.mpf(str(R_on)) * e1
        Th = mp.mpf(str(T_0)) + dE_tot * (1 - e2) / mp.mpf(str(C_th))
        v1_s.append(float(v1))
        v2_s.append(float(v2))
        isw_s.append(float(isw))
        T_s.append(float(Th))

    # Independent SciPy cross-check on post-switch span
    def rhs_post(_t, y):
        v1_, v2_, Th_ = y
        i_ = (v1_ - v2_) / R_on
        return [-i_ / C1, i_ / C2, (R_on * i_ * i_) / C_th]

    sol = solve_ivp(rhs_post, (t_sw, stop), [v1_0, v2_0, T_0], t_eval=t_post, method="Radau", rtol=1e-12, atol=1e-14)
    assert sol.success
    n_pre = len(t_pre)
    max_ode_err = max(
        float(np.max(np.abs(sol.y[0] - v1_s[n_pre:]))),
        float(np.max(np.abs(sol.y[1] - v2_s[n_pre:]))),
        float(np.max(np.abs(sol.y[2] - T_s[n_pre:]))),
    )
    assert max_ode_err < 1e-10, f"E2 analytic vs ODE mismatch: {max_ode_err}"

    e0 = 0.5 * C1 * v1_0**2 + 0.5 * C2 * v2_0**2
    e_bal = max(
        abs(0.5 * C1 * a**2 + 0.5 * C2 * b**2 + C_th * (Th - T_0) - e0)
        for a, b, Th in zip(v1_s, v2_s, T_s)
    )
    assert e_bal < 1e-10, f"E2 First Law mismatch: {e_bal}"

    return _build_payload(
        "E2_SwitchedCapShare",
        "analytic (mpmath 50-digit piecewise closed form with exact event split at t_sw=0.1 s; cross-checked against SciPy Radau rtol=1e-12, atol=1e-14)",
        t_all.tolist(),
        {"v_c1": v1_s, "v_c2": v2_s, "i_sw": isw_s, "T_cal": T_s},
        {"v_c1": "V", "v_c2": "V", "i_sw": "A", "T_cal": "K"},
        events=[{"name": "switch_close", "t": t_sw, "index_right": n_pre}],
        checks={"analytic_vs_ode_max_err": max_ode_err, "first_law_max_err_J": e_bal},
    )


# ------------------------------------------------------------------ E3: Motional-EMF Sliding Rod + R(T) + PhaseChangeBody
def generate_e3() -> dict[str, Any]:
    """E3: Sliding rod on inclined rails + TranslationalEMF + Resistor R(T) + PhaseChangeBody."""
    m_rod = 2.0
    g_acc = 9.8
    sin_theta = 0.5
    F_grav = m_rod * g_acc * sin_theta  # 9.8 N
    k_emf = 1.5  # N/A (= B * L_rail)
    R_ref = 0.5  # Ohm
    T_ref = 300.0  # K
    alpha_R = 0.004  # 1/K
    m_pcm = 0.002  # kg
    L_fus = 80000.0  # J/kg => J_lat = 160.0 J
    c_sol = 2000.0  # J/(kg.K) => C_s = 4.0 J/K
    c_liq = 2500.0  # J/(kg.K) => C_l = 5.0 J/K
    T_melt = 303.0  # K
    H_0 = -40.0  # J => T_0 = 293.0 K (solid)
    s_0 = 0.0
    v_0 = 0.0
    stop = 15.0

    C_s = m_pcm * c_sol
    C_l = m_pcm * c_liq
    J_lat = m_pcm * L_fus

    def pcm_T(H: float) -> float:
        if H < 0.0:
            return T_melt + H / C_s
        if H <= J_lat:
            return T_melt
        return T_melt + (H - J_lat) / C_l

    def pcm_fliq(H: float) -> float:
        if H < 0.0:
            return 0.0
        if H <= J_lat:
            return H / J_lat
        return 1.0

    def R_actual(T: float) -> float:
        return R_ref * (1.0 + alpha_R * (T - T_ref))

    def make_rhs(regime: str):
        def rhs(_t, y):
            s_, v_, H_ = y
            if regime == "solid":
                T_ = T_melt + H_ / C_s
            elif regime == "plateau":
                T_ = T_melt
            else:
                T_ = T_melt + (H_ - J_lat) / C_l
            Ra = R_actual(T_)
            i_res = (k_emf * v_) / Ra
            f_brake = -(k_emf * i_res)  # = emf.fElectrical = +k_emf * emf.i
            a_ = (F_grav + f_brake) / m_rod
            P_loss = Ra * i_res * i_res
            return [v_, a_, P_loss]

        return rhs

    def ev_melt_start(_t, y):
        return y[2]

    ev_melt_start.terminal = True
    ev_melt_start.direction = 1.0

    def ev_melt_end(_t, y):
        return y[2] - J_lat

    ev_melt_end.terminal = True
    ev_melt_end.direction = 1.0

    def solve_piecewise(method: str):
        sol1 = solve_ivp(
            make_rhs("solid"), (0.0, stop), [s_0, v_0, H_0],
            method=method, rtol=1e-12, atol=1e-14, events=ev_melt_start, dense_output=True,
        )
        assert sol1.success and len(sol1.t_events[0]) == 1
        t1 = float(sol1.t_events[0][0])
        y1 = sol1.y_events[0][0].copy()
        y1[2] = 0.0

        sol2 = solve_ivp(
            make_rhs("plateau"), (t1, stop), y1,
            method=method, rtol=1e-12, atol=1e-14, events=ev_melt_end, dense_output=True,
        )
        assert sol2.success and len(sol2.t_events[0]) == 1
        t2 = float(sol2.t_events[0][0])
        y2 = sol2.y_events[0][0].copy()
        y2[2] = J_lat

        sol3 = solve_ivp(
            make_rhs("liquid"), (t2, stop), y2,
            method=method, rtol=1e-12, atol=1e-14, dense_output=True,
        )
        assert sol3.success
        return (t1, t2, sol1, sol2, sol3)

    t1, t2, s1_r, s2_r, s3_r = solve_piecewise("Radau")
    t1_d, t2_d, s1_d, s2_d, s3_d = solve_piecewise("DOP853")

    # Cross-check exact closed-form plateau solution against Radau on [t1, t2]
    R_m = R_actual(T_melt)
    tau_m = m_rod * R_m / (k_emf * k_emf)
    v_inf_m = F_grav * R_m / (k_emf * k_emf)
    v_at_t1 = float(s1_r.y_events[0][0][1])
    dt_plat = t2 - t1
    v_at_t2_exact = v_inf_m + (v_at_t1 - v_inf_m) * math.exp(-dt_plat / tau_m)
    # Exact integral of (k^2 / R_m) * v(t)^2 over [t1, t2] must equal J_lat:
    A = v_inf_m
    B = v_at_t1 - v_inf_m
    int_v2 = (
        A * A * dt_plat
        + 2.0 * A * B * tau_m * (1.0 - math.exp(-dt_plat / tau_m))
        + 0.5 * B * B * tau_m * (1.0 - math.exp(-2.0 * dt_plat / tau_m))
    )
    J_exact = (k_emf * k_emf / R_m) * int_v2
    plateau_v_err = abs(float(s2_r.y_events[0][0][1]) - v_at_t2_exact)
    plateau_J_err = abs(J_exact - J_lat)
    assert plateau_v_err < 1e-11 and plateau_J_err < 1e-10

    # Build dense evaluation grid including exact event times t1 and t2
    t_grid = np.unique(np.concatenate([np.linspace(0.0, stop, 301), [t1, t2]]))

    def eval_sol(sols, t_arr):
        t1_, t2_, a, b, c = sols
        out = np.empty((3, len(t_arr)))
        for idx, ti in enumerate(t_arr):
            if ti <= t1_:
                out[:, idx] = a.sol(ti)
            elif ti <= t2_:
                out[:, idx] = b.sol(ti)
            else:
                out[:, idx] = c.sol(ti)
        return out

    Y_radau = eval_sol((t1, t2, s1_r, s2_r, s3_r), t_grid)
    Y_dop = eval_sol((t1_d, t2_d, s1_d, s2_d, s3_d), t_grid)
    method_diff = float(np.max(np.abs(Y_radau - Y_dop)))
    ev_diff = max(abs(t1 - t1_d), abs(t2 - t2_d))
    assert method_diff < 1e-9 and ev_diff < 1e-11, f"E3 Radau vs DOP853 mismatch: {method_diff}, {ev_diff}"

    s_arr, v_arr, H_arr = Y_radau[0], Y_radau[1], Y_radau[2]
    T_arr = [pcm_T(float(h)) for h in H_arr]
    fliq_arr = [pcm_fliq(float(h)) for h in H_arr]
    Ra_arr = [R_actual(T_) for T_ in T_arr]
    i_res_arr = [(k_emf * float(v_)) / Ra for v_, Ra in zip(v_arr, Ra_arr)]
    f_elec_arr = [-(k_emf * ir) for ir in i_res_arr]

    # Global First Law check: W_grav = F_grav * s = 0.5*m*v^2 + (H - H_0)
    e_bal = max(
        abs(0.5 * m_rod * float(v_) ** 2 + (float(h_) - H_0) - F_grav * float(s_))
        for s_, v_, h_ in zip(s_arr, v_arr, H_arr)
    )
    assert e_bal < 1e-10, f"E3 First Law mismatch: {e_bal}"

    return _build_payload(
        "E3_SlidingRodPCM",
        "SciPy Radau (rtol=1e-12, atol=1e-14) piecewise across exact phase-change state events t1 (H=0) and t2 (H=m*L); cross-checked against DOP853 and closed-form plateau solution",
        t_grid.tolist(),
        {
            "s_rod": s_arr.tolist(),
            "v_rod": v_arr.tolist(),
            "i_res": i_res_arr,
            "f_elec": f_elec_arr,
            "R_actual": Ra_arr,
            "H_pcm": H_arr.tolist(),
            "T_pcm": T_arr,
            "f_liq": fliq_arr,
        },
        {
            "s_rod": "m",
            "v_rod": "m/s",
            "i_res": "A",
            "f_elec": "N",
            "R_actual": "Ohm",
            "H_pcm": "J",
            "T_pcm": "K",
            "f_liq": "1",
        },
        events=[
            {"name": "melt_start", "t": _clean(t1)},
            {"name": "melt_end", "t": _clean(t2)},
        ],
        checks={
            "radau_vs_dop853_max_err": method_diff,
            "event_time_radau_vs_dop853_s": ev_diff,
            "plateau_analytic_v_err_m_per_s": plateau_v_err,
            "plateau_analytic_J_err_J": plateau_J_err,
            "first_law_max_err_J": e_bal,
        },
    )


# ------------------------------------------------------------------ E4: AC Transformer + IdealDiode Half-Wave Rectifier
def generate_e4() -> dict[str, Any]:
    """E4: AC SineVoltage + primary Resistor + Transformer + IdealDiode + load Resistor."""
    V_amp = 24.0
    f_ac = 5.0
    omega = 2.0 * math.pi * f_ac
    R_pri = 2.0
    L1 = 0.4
    L2 = 0.1
    M = 0.16
    R_on = 0.1
    G_off = 1e-5
    V_knee = 0.7
    R_load = 10.0
    stop = 0.6  # 3 full AC cycles

    det = L1 * L2 - M * M  # 0.0144 H^2
    i_thresh = G_off * V_knee  # diode conducts iff i_d >= G_off * V_knee (i2 <= -i_thresh)
    R_off = 1.0 / G_off

    def diode_vi(i_d: float, conducting: bool) -> tuple[float, float]:
        """Exact MSL IdealDiode relation (IdealSemiconductor.mo:21-22) given i_d = -i2."""
        if conducting:
            s_aux = i_d - G_off * V_knee
            v_d = R_on * s_aux + V_knee
        else:
            v_d = i_d * R_off
        return v_d, i_d

    def make_rhs(conducting: bool):
        def rhs(t_, y):
            i1_, i2_ = y
            v_src = V_amp * math.sin(omega * t_)
            v1 = v_src - R_pri * i1_
            i_d = -i2_
            v_d, _ = diode_vi(i_d, conducting)
            v2 = v_d + R_load * i_d
            di1 = (L2 * v1 - M * v2) / det
            di2 = (-M * v1 + L1 * v2) / det
            return [di1, di2]

        return rhs

    def make_jac(conducting: bool):
        R_sec = (R_on + R_load) if conducting else (R_off + R_load)
        # v1 = v_src - R_pri*i1, v2 = -R_sec*i2 + const
        J = np.array([
            [(-L2 * R_pri) / det, (M * R_sec) / det],
            [(M * R_pri) / det, (-L1 * R_sec) / det],
        ])

        def jac(_t, _y):
            return J

        return jac

    def solve_piecewise(method: str):
        # At t=0: i1=0, i2=0 => i_d=0 < G_off*V_knee=7e-6 => initially blocking (off=true)
        conducting = False
        t_cur = 0.0
        y_cur = np.array([0.0, 0.0], dtype=float)
        segments = []
        sw_events = []

        while t_cur < stop - 1e-15:
            def ev_switch(_t, y, _cond=conducting):
                # Trigger when i_d - i_thresh = -y[1] - i_thresh crosses 0
                return (-y[1]) - i_thresh

            ev_switch.terminal = True
            ev_switch.direction = 1.0 if not conducting else -1.0

            sol = solve_ivp(
                make_rhs(conducting),
                (t_cur, stop),
                y_cur,
                method=method,
                jac=make_jac(conducting),
                rtol=1e-12,
                atol=1e-14,
                events=ev_switch,
                dense_output=True,
                max_step=0.002,
            )
            assert sol.success, f"E4 {method} failed at t={t_cur}: {sol.message}"
            if len(sol.t_events[0]) > 0:
                t_ev = float(sol.t_events[0][0])
                y_ev = sol.y_events[0][0].copy()
                y_ev[1] = -i_thresh
                segments.append((t_cur, t_ev, conducting, sol))
                sw_events.append({"name": "diode_on" if not conducting else "diode_off", "t": _clean(t_ev)})
                t_cur = t_ev
                y_cur = y_ev
                conducting = not conducting
            else:
                segments.append((t_cur, stop, conducting, sol))
                t_cur = stop
        return segments, sw_events

    segs_radau, evs_radau = solve_piecewise("Radau")
    segs_bdf, evs_bdf = solve_piecewise("BDF")
    assert len(evs_radau) == len(evs_bdf) and len(evs_radau) >= 6, (len(evs_radau), len(evs_bdf))
    ev_diff = max(abs(a["t"] - b["t"]) for a, b in zip(evs_radau, evs_bdf))
    assert ev_diff < 1e-10, f"E4 event time Radau vs BDF mismatch: {ev_diff}"

    t_grid = np.unique(np.concatenate([np.linspace(0.0, stop, 601), [e["t"] for e in evs_radau]]))

    def eval_segments(segs, t_arr):
        i1_out = np.empty(len(t_arr))
        i2_out = np.empty(len(t_arr))
        cond_out = []
        s_idx = 0
        for k, ti in enumerate(t_arr):
            while s_idx + 1 < len(segs) and ti > segs[s_idx][1] + 1e-15:
                s_idx += 1
            t0_, t1_, cond_, sol_ = segs[s_idx]
            tc = min(max(float(ti), t0_), t1_)
            yk = sol_.sol(tc)
            i1_out[k], i2_out[k] = yk[0], yk[1]
            cond_out.append(cond_)
        return i1_out, i2_out, cond_out

    i1_r, i2_r, cond_r = eval_segments(segs_radau, t_grid)
    i1_b, i2_b, _ = eval_segments(segs_bdf, t_grid)
    method_diff = max(float(np.max(np.abs(i1_r - i1_b))), float(np.max(np.abs(i2_r - i2_b))))
    assert method_diff < 1e-9, f"E4 Radau vs BDF mismatch: {method_diff}"

    i_load = [-float(x) for x in i2_r]
    v_load = [R_load * id_ for id_ in i_load]
    P_load = [R_load * id_ * id_ for id_ in i_load]
    P_diode = []
    P_pri = [R_pri * float(i1_) ** 2 for i1_ in i1_r]
    P_src = [V_amp * math.sin(omega * float(ti)) * float(i1_) for ti, i1_ in zip(t_grid, i1_r)]
    for id_, cond_ in zip(i_load, cond_r):
        vd, _ = diode_vi(id_, cond_)
        P_diode.append(vd * id_)

    # Independent First Law energy integral check on ultra-dense quadrature per segment
    e_src_tot = 0.0
    e_diss_tot = 0.0
    for t0_, t1_, cond_, sol_ in segs_radau:
        ts = np.linspace(t0_, t1_, 4001)
        ys = sol_.sol(ts)
        i1s, i2s = ys[0], ys[1]
        ids = -i2s
        vds = (R_on * (ids - G_off * V_knee) + V_knee) if cond_ else (ids * R_off)
        p_in = V_amp * np.sin(omega * ts) * i1s
        p_out = R_pri * i1s**2 + R_load * ids**2 + vds * ids
        e_src_tot += float(np.trapezoid(p_in, ts))
        e_diss_tot += float(np.trapezoid(p_out, ts))
    e_mag_end = 0.5 * L1 * float(i1_r[-1]) ** 2 + M * float(i1_r[-1]) * float(i2_r[-1]) + 0.5 * L2 * float(i2_r[-1]) ** 2
    e_bal = abs(e_src_tot - (e_mag_end + e_diss_tot))
    assert e_bal < 1e-7, f"E4 First Law mismatch: {e_bal}"

    return _build_payload(
        "E4_TransformerRectifier",
        "SciPy Radau (rtol=1e-12, atol=1e-14) with analytic Jacobian piecewise across exact diode switching events (-i2 = Goff*Vknee); cross-checked against BDF and global energy closure",
        t_grid.tolist(),
        {
            "i_pri": i1_r.tolist(),
            "i_sec": i2_r.tolist(),
            "i_load": i_load,
            "v_load": v_load,
            "P_load": P_load,
            "P_diode": P_diode,
        },
        {
            "i_pri": "A",
            "i_sec": "A",
            "i_load": "A",
            "v_load": "V",
            "P_load": "W",
            "P_diode": "W",
        },
        events=evs_radau,
        checks={
            "radau_vs_bdf_max_err_A": method_diff,
            "event_time_radau_vs_bdf_s": ev_diff,
            "first_law_final_err_J": e_bal,
            "E_source_total_J": e_src_tot,
            "E_mag_final_J": e_mag_end,
            "E_diss_total_J": e_diss_tot,
        },
    )


# ------------------------------------------------------------------ E5: Switched Capacitor Rail-Gun Launcher
def generate_e5() -> dict[str, Any]:
    """E5: Pre-charged Capacitor switched through IdealClosingSwitch + Resistor + TranslationalEMF + Mass."""
    C_bank = 0.25
    v_0 = 20.0
    R_on = 0.05
    R_rail = 0.45
    R_tot = R_on + R_rail  # 0.50 Ohm
    k_emf = 2.0
    m_rod = 1.0
    t_sw = 0.1
    C_th = 100.0
    T_0 = 300.0
    stop = 1.0

    t_pre = np.linspace(0.0, t_sw, 21)
    t_post = np.linspace(t_sw, stop, 181)
    t_all = np.concatenate([t_pre, t_post])

    mp.mp.dps = 50
    Cm, Rm, km, mm = (mp.mpf(str(x)) for x in (C_bank, R_tot, k_emf, m_rod))
    v0m = mp.mpf(str(v_0))
    denom = mm + Cm * km * km  # 2.0
    tau = Rm * Cm * mm / denom  # 0.0625 s
    v_rod_inf = km * Cm * v0m / denom  # 5.0 m/s
    v_cap_inf = v0m * (Cm * km * km) / denom  # 10.0 V
    dE_th_inf = mp.mpf("0.5") * Cm * v0m * v0m * mm / denom  # 25.0 J

    vc_s, i_s, vrod_s, srod_s, felec_s, T_s = [], [], [], [], [], []
    for _ in t_pre:
        vc_s.append(v_0)
        i_s.append(0.0)
        vrod_s.append(0.0)
        srod_s.append(0.0)
        felec_s.append(0.0)
        T_s.append(T_0)

    for ti in t_post:
        dt = mp.mpf(str(float(ti))) - mp.mpf(str(t_sw))
        e1 = mp.exp(-dt / tau)
        e2 = mp.exp(-2 * dt / tau)
        vc = v_cap_inf + (v0m - v_cap_inf) * e1
        cur = (v0m / Rm) * e1
        vrod = v_rod_inf * (1 - e1)
        srod = v_rod_inf * (dt - tau * (1 - e1))
        felec = km * cur
        Th = mp.mpf(str(T_0)) + dE_th_inf * (1 - e2) / mp.mpf(str(C_th))
        vc_s.append(float(vc))
        i_s.append(float(cur))
        vrod_s.append(float(vrod))
        srod_s.append(float(srod))
        felec_s.append(float(felec))
        T_s.append(float(Th))

    # Independent SciPy ODE cross-check on post-switch span
    def rhs_post(_t, y):
        vc_, s_, v_, Th_ = y
        cur_ = (vc_ - k_emf * v_) / R_tot
        return [-cur_ / C_bank, v_, (k_emf * cur_) / m_rod, (R_tot * cur_ * cur_) / C_th]

    sol = solve_ivp(rhs_post, (t_sw, stop), [v_0, 0.0, 0.0, T_0], t_eval=t_post, method="DOP853", rtol=1e-12, atol=1e-14)
    assert sol.success
    n_pre = len(t_pre)
    max_ode_err = max(
        float(np.max(np.abs(sol.y[0] - vc_s[n_pre:]))),
        float(np.max(np.abs(sol.y[1] - srod_s[n_pre:]))),
        float(np.max(np.abs(sol.y[2] - vrod_s[n_pre:]))),
        float(np.max(np.abs(sol.y[3] - T_s[n_pre:]))),
    )
    assert max_ode_err < 1e-10, f"E5 analytic vs ODE mismatch: {max_ode_err}"

    e0 = 0.5 * C_bank * v_0**2
    e_bal = max(
        abs(0.5 * C_bank * vc**2 + 0.5 * m_rod * vr**2 + C_th * (Th - T_0) - e0)
        for vc, vr, Th in zip(vc_s, vrod_s, T_s)
    )
    assert e_bal < 1e-10, f"E5 First Law mismatch: {e_bal}"

    return _build_payload(
        "E5_RailGunLauncher",
        "analytic (mpmath 50-digit piecewise closed form with exact event split at t_sw=0.1 s; cross-checked against SciPy DOP853 rtol=1e-12, atol=1e-14)",
        t_all.tolist(),
        {
            "v_cap": vc_s,
            "i_loop": i_s,
            "v_rod": vrod_s,
            "s_rod": srod_s,
            "f_elec": felec_s,
            "T_cal": T_s,
        },
        {
            "v_cap": "V",
            "i_loop": "A",
            "v_rod": "m/s",
            "s_rod": "m",
            "f_elec": "N",
            "T_cal": "K",
        },
        events=[{"name": "switch_close", "t": t_sw, "index_right": n_pre}],
        checks={"analytic_vs_ode_max_err": max_ode_err, "first_law_max_err_J": e_bal},
    )


# ------------------------------------------------------------------ E5b: Index-2 Parallel Capacitor + EMF Coupled Variant
def generate_e5b() -> dict[str, Any]:
    """E5b: Index-2 coupled parallel Capacitor + TranslationalEMF + Mass + Resistor (EmfFixed)."""
    m_rod = 1.0
    C_val = 0.25
    k_emf = 2.0
    R_val = 2.0
    s_0 = 0.0
    v_0 = 4.0
    C_th = 80.0
    T_0 = 300.0
    stop = 6.0

    m_eff = m_rod + C_val * k_emf * k_emf  # 2.0 kg
    tau = R_val * m_eff / (k_emf * k_emf)  # 1.0 s

    t = np.linspace(0.0, stop, 201)
    mp.mp.dps = 50
    tau_m = mp.mpf(str(tau))
    v0m = mp.mpf(str(v_0))
    km = mp.mpf(str(k_emf))
    Rm = mp.mpf(str(R_val))
    e0m = mp.mpf("0.5") * mp.mpf(str(m_eff)) * v0m * v0m  # 16.0 J

    vrod_s, srod_s, vcap_s, ires_s, T_s = [], [], [], [], []
    for ti in t:
        tm = mp.mpf(str(float(ti)))
        e1 = mp.exp(-tm / tau_m)
        e2 = mp.exp(-2 * tm / tau_m)
        vr = v0m * e1
        sr = mp.mpf(str(s_0)) + v0m * tau_m * (1 - e1)
        vc = km * vr
        ir = vc / Rm
        Th = mp.mpf(str(T_0)) + e0m * (1 - e2) / mp.mpf(str(C_th))
        vrod_s.append(float(vr))
        srod_s.append(float(sr))
        vcap_s.append(float(vc))
        ires_s.append(float(ir))
        T_s.append(float(Th))

    def rhs(_t, y):
        s_, v_, Th_ = y
        a_ = -(k_emf * k_emf / (R_val * m_eff)) * v_
        P_ = (k_emf * v_) ** 2 / R_val
        return [v_, a_, P_ / C_th]

    sol = solve_ivp(rhs, (0.0, stop), [s_0, v_0, T_0], t_eval=t, method="DOP853", rtol=1e-12, atol=1e-14)
    assert sol.success
    max_ode_err = max(
        float(np.max(np.abs(sol.y[0] - srod_s))),
        float(np.max(np.abs(sol.y[1] - vrod_s))),
        float(np.max(np.abs(sol.y[2] - T_s))),
    )
    assert max_ode_err < 1e-10, f"E5b analytic vs ODE mismatch: {max_ode_err}"

    e0 = 0.5 * m_eff * v_0**2
    e_bal = max(
        abs(0.5 * m_rod * vr**2 + 0.5 * C_val * vc**2 + C_th * (Th - T_0) - e0)
        for vr, vc, Th in zip(vrod_s, vcap_s, T_s)
    )
    assert e_bal < 1e-10, f"E5b First Law mismatch: {e_bal}"

    return _build_payload(
        "E5b_EmfCapCoupled",
        "analytic (mpmath 50-digit closed form for index-2 reduced effective mass m_eff = m + C*k^2; cross-checked against SciPy DOP853 rtol=1e-12, atol=1e-14)",
        t.tolist(),
        {
            "v_rod": vrod_s,
            "s_rod": srod_s,
            "v_cap": vcap_s,
            "i_res": ires_s,
            "T_cal": T_s,
        },
        {
            "v_rod": "m/s",
            "s_rod": "m",
            "v_cap": "V",
            "i_res": "A",
            "T_cal": "K",
        },
        checks={
            "m_eff_kg": m_eff,
            "tau_s": tau,
            "analytic_vs_ode_max_err": max_ode_err,
            "first_law_max_err_J": e_bal,
        },
    )


GENERATORS = [
    generate_e0a,
    generate_e0b,
    generate_e0c,
    generate_e1,
    generate_e2,
    generate_e3,
    generate_e4,
    generate_e5,
    generate_e5b,
]


def main() -> None:
    VALUES_DIR.mkdir(parents=True, exist_ok=True)
    for fn in GENERATORS:
        payload = fn()
        out_path = VALUES_DIR / f"{payload['case_id']}.json"
        text = json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n"
        out_path.write_bytes(text.encode("utf-8"))
        print(f"wrote {out_path.name} ({len(payload['t'])} pts, checks={payload['independent_checks']})")


if __name__ == "__main__":
    main()
