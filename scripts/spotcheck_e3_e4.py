"""Optional helper for the human spot-check of R3a E3 and E4 (docs/m_next_2/SPOTCHECK_E3_E4.md).

Standard library only. It reads ONLY Neon's oracle values files and the parameter values written in SPEC.md
(restated below), and never imports physlab, generate.py or OMC. It checks first-principles identities and the
hand estimates derived in the spot-check aid. Written by Opus (the implementation owner), so it is a convenience
for the human, not independent evidence: every check is also stated so that it can be done by hand.

    python scripts/spotcheck_e3_e4.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

VALUES = Path(__file__).resolve().parents[1] / "benchmarks" / "r3a" / "oracles" / "values"


def load(case):
    d = json.loads((VALUES / f"{case}.json").read_text(encoding="utf-8"))
    return d["t"], d["series"]


def trapz(t, y):
    return math.fsum(0.5 * (y[i] + y[i - 1]) * (t[i] - t[i - 1]) for i in range(1, len(t)))


def first_time(t, cond):
    return next((ti for ti, c in zip(t, cond) if c), None)


def e3():
    m, F, k, R_ref, T_ref, alpha = 2.0, 2.0 * 9.8 * 0.5, 1.5, 0.5, 300.0, 0.004
    m_p, L, c_s, c_l, T_m, H0 = 0.002, 80000.0, 2000.0, 2500.0, 303.0, -40.0
    t, s = load("E3_SlidingRodPCM")
    S, v, H, T, R, i, f, fl = (s[n] for n in ("s_rod", "v_rod", "H_pcm", "T_pcm", "R_actual", "i_res", "f_elec", "f_liq"))
    T_of_H = [T_m + h / (m_p * c_s) if h < 0 else T_m if h <= m_p * L else T_m + (h - m_p * L) / (m_p * c_l) for h in H]
    print("E3 identities (max abs residual over the oracle grid):")
    print(f"  energy  H - H0 - (F s - m v^2/2)  = {max(abs(h - H0 - (F * x - 0.5 * m * w * w)) for h, x, w in zip(H, S, v)):.3e} J")
    print(f"  force   f_elec + k i               = {max(abs(a + k * b) for a, b in zip(f, i)):.3e} N")
    print(f"  Ohm     i - k v / R                = {max(abs(a - k * w / r) for a, w, r in zip(i, v, R)):.3e} A")
    print(f"  R(T)    R - R_ref(1+alpha(T-T_ref)) = {max(abs(r - R_ref * (1 + alpha * (x - T_ref))) for r, x in zip(R, T)):.3e} Ohm")
    print(f"  T(H)    T - T(H)                   = {max(abs(a - b) for a, b in zip(T, T_of_H)):.3e} K")
    print(f"  signs   f_elec <= 0 and i >= 0 for all t: {all(a <= 1e-12 for a in f) and all(b >= -1e-12 for b in i)}")
    t1 = first_time(t, [x > 0 for x in fl])
    t2 = first_time(t, [x >= 1 for x in fl])
    plateau = [w for w, x in zip(v, fl) if 0 < x < 1]
    print("E3 checkpoints (oracle | hand estimate in the aid):")
    print(f"  melt starts   t1 ~ {t1:.3f} s        | ~2.6 s")
    print(f"  melt ends     t2 ~ {t2:.3f} s        | ~10.0 s")
    print(f"  plateau speed {min(plateau):.4f}..{max(plateau):.4f} m/s | v* = F R(303)/k^2 = {F * R_ref * (1 + alpha * 3) / k**2:.4f} m/s")
    print(f"  final T, v    {T[-1]:.2f} K, {v[-1]:.4f} m/s | ~320-326 K, ~2.35-2.40 m/s")


def e4():
    V, w, R_pri, R_load, L1, L2, M = 24.0, 2 * math.pi * 5.0, 2.0, 10.0, 0.4, 0.1, 0.16
    t, s = load("E4_TransformerRectifier")
    i1, i2, il, vl, pl, pd = (s[n] for n in ("i_pri", "i_sec", "i_load", "v_load", "P_load", "P_diode"))
    print("E4 identities (max abs residual over the oracle grid):")
    print(f"  KCL     i_sec + i_load       = {max(abs(a + b) for a, b in zip(i2, il)):.3e} A")
    print(f"  Ohm     v_load - R_load i    = {max(abs(a - R_load * b) for a, b in zip(vl, il)):.3e} V")
    print(f"  Joule   P_load - R_load i^2  = {max(abs(a - R_load * b * b) for a, b in zip(pl, il)):.3e} W")
    print(f"  diode   min P_diode          = {min(pd):.3e} W (must be >= 0)")
    print(f"  reverse min i_load           = {min(il):.3e} A (leakage only: |i| <~ Goff*|v| ~ 1e-4 A)")
    p_src = [V * math.sin(w * x) * a for x, a in zip(t, i1)]
    loss = [R_pri * a * a + b + c for a, b, c in zip(i1, pd, pl)]
    e_mag = 0.5 * L1 * i1[-1] ** 2 + M * i1[-1] * i2[-1] + 0.5 * L2 * i2[-1] ** 2
    w_src, w_loss = trapz(t, p_src), trapz(t, loss)
    print(f"  energy  W_src = {w_src:.4f} J; losses + E_mag(end) = {w_loss + e_mag:.4f} J; "
          f"rel. gap {abs(w_src - w_loss - e_mag) / w_src:.2e} (trapezoid on the oracle grid)")
    windows, on = 0, False
    for a in il:
        if a > 1e-3 and not on:
            windows += 1
        on = a > 1e-3
    print("E4 checkpoints (oracle | hand estimate in the aid):")
    print(f"  conduction windows   {windows}            | 3 full + a 4th opening just before 0.6 s")
    print(f"  peak i_load          {max(il):.4f} A     | 0.6..0.87 A (bound (9.48-0.7)/10.1)")
    print(f"  peak |i_pri|         {max(map(abs, i1)):.4f} A     | ~1.9..3.4 A (steady 1.886 A plus decaying offset)")


if __name__ == "__main__":
    e3()
    print()
    e4()
