"""Independent cross-check (not part of the evidence binding): integrate the same circuit equations, written by hand,
with SciPy Radau. States i1 (primary, into dotted terminal) and i2 (into secondary dotted terminal p2 from bridge node a).
Bridge nodes (vb = 0 reference): va, vp, vn solved each RHS by exact Newton on the PWL diode network."""
import numpy as np
from scipy.integrate import solve_ivp

Vamp, f, Rpri, L1, L2, M = 36.0, 5.0, 4.0, 0.4, 0.25, 0.28
R, Ron, Goff, Vk = 12.0, 0.2, 1e-5, 0.7
Linv = np.linalg.inv(np.array([[L1, M], [M, L2]]))


def idio(v):
    return (Goff * v, Goff) if v < Vk else (Goff * Vk + (v - Vk) / Ron, 1 / Ron)


x = np.zeros(3)


def bridge(i2):
    """KCL: node a: -i2 = id1 - id3 ; node p: id1 + id2 = (vp-vn)/R ; node n: (vp-vn)/R = id3 + id4"""
    global x
    for _ in range(60):
        va, vp, vn = x
        i_1, g1 = idio(va - vp); i_2, g2 = idio(0 - vp); i_3, g3 = idio(vn - va); i_4, g4 = idio(vn - 0)
        F = np.array([i_1 - i_3 + i2, i_1 + i_2 - (vp - vn) / R, (vp - vn) / R - i_3 - i_4])
        J = np.array([[g1 + g3, -g1, -g3], [g1, -g1 - g2 - 1 / R, 1 / R], [g3, 1 / R, -g3 - g4 - 1 / R]])
        dx = np.linalg.solve(J, -F)
        x = x + dx
        if np.max(np.abs(dx)) < 1e-13 and np.max(np.abs(F)) < 1e-12:
            break
    va, vp, vn = x
    dx = -np.linalg.solve(J, np.array([1.0, 0.0, 0.0]))   # d(va, vp, vn)/d(i2) on the current PWL segment
    return va, vp, vn, dx


def rhs(t, y):
    i1, i2 = y[0], y[1]
    va, vp, vn, _ = bridge(i2)
    vs = Vamp * np.sin(2 * np.pi * f * t)
    di = Linv @ np.array([vs - Rpri * i1, va])
    pl = (vp - vn) ** 2 / R
    w = 1.0 if 1.4 <= t < 1.6 else 0.0
    return [di[0], di[1], w * pl, w * vs * i1]


def jac(t, y):
    i1, i2 = y[0], y[1]
    va, vp, vn, dx = bridge(i2)
    vs = Vamp * np.sin(2 * np.pi * f * t)
    w = 1.0 if 1.4 <= t < 1.6 else 0.0
    Jm = np.zeros((4, 4))
    Jm[:2, 0] = Linv @ np.array([-Rpri, 0.0])
    Jm[:2, 1] = Linv @ np.array([0.0, dx[0]])
    Jm[2, 1] = w * 2 * (vp - vn) * (dx[1] - dx[2]) / R
    Jm[3, 0] = w * vs
    return Jm


import sys, time
rtol = float(sys.argv[1]) if len(sys.argv) > 1 else 1e-10
t0 = time.time()
kw = dict(method="Radau", rtol=rtol, atol=rtol * 1e-2, jac=jac)
sol = solve_ivp(rhs, (0, 1.4), [0, 0, 0, 0], **kw)
sol2 = solve_ivp(rhs, (1.4, 1.6), sol.y[:, -1], **kw)
print("rtol", rtol, "nfev", sol.nfev + sol2.nfev, "time", time.time() - t0)
Wl, Ws = sol2.y[2, -1], sol2.y[3, -1]
print("scipy P_load", Wl / 0.2, "P_src", Ws / 0.2, "eta", Wl / Ws)
