"""v2 prototype: optional analysis helpers with explicitly defined measures.

Every statistic here is TIME-weighted (trapezoid in elapsed time), so duplicate event rows and adaptive output spacing
do not change it. Each helper returns a float, so it can be passed straight to Evidence.claim(analysis=...).
Where a helper's answer depends on an assumption, it raises rather than guessing.
"""
from __future__ import annotations

import numpy as np


def window(run, values, t0, t1):
    """Samples of `values` (array or column name) on [t0, t1], with the window ends interpolated in."""
    t = run.t
    y = run[values] if isinstance(values, str) else np.asarray(values, float)
    if not (t[0] - 1e-12 <= t0 < t1 <= t[-1] + 1e-12):
        raise ValueError(f"window [{t0}, {t1}] outside the run [{t[0]}, {t[-1]}]")
    inside = (t > t0) & (t < t1)
    tt = np.concatenate([[t0], t[inside], [t1]])
    yy = np.concatenate([[np.interp(t0, t, y)], y[inside], [np.interp(t1, t, y)]])
    return tt, yy


def mean(run, values, t0, t1):
    """(1/(t1-t0)) * integral of values dt over [t0, t1]."""
    tt, yy = window(run, values, t0, t1)
    return float(np.sum(np.diff(tt) * (yy[1:] + yy[:-1]) / 2) / (t1 - t0))


def rms(run, values, t0, t1):
    tt, yy = window(run, values, t0, t1)
    return float(np.sqrt(np.sum(np.diff(tt) * (yy[1:] ** 2 + yy[:-1] ** 2) / 2) / (t1 - t0)))


def peak(run, values, t0, t1, kind="max"):
    """Largest (or smallest) value on [t0, t1], refined by a parabola through the best sample and its neighbours.
    Raises if the extremum sits at a window end (then it is a boundary value, not a peak). Resolution is NOT
    certified here: check the claim's grid/tolerance/method spread and that the feature is wider than the spacing."""
    tt, yy = window(run, values, t0, t1)
    s = 1.0 if kind == "max" else -1.0
    i = int(np.argmax(s * yy))
    if i in (0, len(yy) - 1):
        raise ValueError(f"extremum at the window boundary t={tt[i]}: not an interior peak")
    (ta, tb, tc), (ya, yb, yc) = tt[i - 1:i + 2], yy[i - 1:i + 2]
    den = (ta - tb) * (ta - tc) * (tb - tc)
    if den == 0:
        return float(yb)
    a = (tc * (yb - ya) + tb * (ya - yc) + ta * (yc - yb)) / den
    b = (tc ** 2 * (ya - yb) + tb ** 2 * (yc - ya) + ta ** 2 * (yb - yc)) / den
    c = yb - a * tb ** 2 - b * tb
    tv = -b / (2 * a) if a != 0 else tb
    return float(a * tv ** 2 + b * tv + c) if ta <= tv <= tc and s * a < 0 else float(yb)


def harmonic(run, values, freq, t0, t1, k=1):
    """Amplitude of the k-th harmonic of `freq` over [t0, t1]: time-weighted Fourier coefficient
    sqrt(a^2 + b^2), a = (2/T) integral y cos(2 pi k f t) dt. The window must span a whole number of periods."""
    n = (t1 - t0) * freq
    if abs(n - round(n)) > 1e-6 or round(n) < 1:
        raise ValueError(f"window spans {n} periods; use a whole number of periods")
    tt, yy = window(run, values, t0, t1)
    w = 2 * np.pi * k * freq
    T = t1 - t0
    trap = lambda g: np.sum(np.diff(tt) * (g[1:] + g[:-1]) / 2)
    return float(np.hypot(2 / T * trap(yy * np.cos(w * tt)), 2 / T * trap(yy * np.sin(w * tt))))


def crossing(run, values, level, direction="up", after=None):
    """First time `values` crosses `level` (linear interpolation between the bracketing samples)."""
    t = run.t
    y = (run[values] if isinstance(values, str) else np.asarray(values, float)) - level
    for i in range(len(t) - 1):
        if after is not None and t[i + 1] <= after:
            continue
        a, b = y[i], y[i + 1]
        if (direction in ("up", "any") and a < 0 <= b) or (direction in ("down", "any") and a > 0 >= b):
            return float(t[i] + (t[i + 1] - t[i]) * (-a) / (b - a)) if b != a else float(t[i + 1])
    raise ValueError(f"no {direction} crossing of {level} found")


def cycles(run, values, period, t_start, n, noise_floor=1e-10):
    """Per-cycle means over n whole periods from t_start, and a settling screen.
    Returns dict(means, drift, rho, tail): rho = drift[-1]/drift[-2] (single-mode contraction estimate),
    tail = drift[-1]*rho/(1-rho) (remaining-transient estimate; inf if rho >= 1). A small drift alone does NOT
    show the periodic state is reached: report a finite-cycle statistic unless the tail is inside the budget."""
    means = np.array([mean(run, values, t_start + j * period, t_start + (j + 1) * period) for j in range(n)])
    drift = np.abs(np.diff(means))
    noise = noise_floor * max(np.max(np.abs(means)), 1e-300)
    if len(drift) >= 2 and max(drift[-2:]) <= noise:  # drift is at the solver's noise: rho is meaningless
        return {"means": means.tolist(), "drift": drift.tolist(), "rho": float("nan"), "tail": float("nan"),
                "at_noise_floor": True,
                "note": "cycle drift is at numerical noise; settling must be shown another way (e.g. slowest-mode decay)"}
    rho = float(drift[-1] / drift[-2]) if len(drift) >= 2 and drift[-2] > 0 else float("nan")
    tail = float(drift[-1] * rho / (1 - rho)) if np.isfinite(rho) and rho < 1 else float("inf")
    return {"means": means.tolist(), "drift": drift.tolist(), "rho": rho, "tail": tail, "at_noise_floor": False}


def bracket_root(f, lo, hi, xtol, max_iter=60):
    """Bisection on a sign change of f over [lo, hi]. Returns (lo, hi) with hi - lo <= xtol; raises if f(lo) and
    f(hi) do not differ in sign. Report the bracket (or its midpoint with half-width) - not a point with no width."""
    flo, fhi = f(lo), f(hi)
    if np.sign(flo) == np.sign(fhi):
        raise ValueError("no sign change on the initial bracket")
    for _ in range(max_iter):
        if hi - lo <= xtol:
            break
        mid = (lo + hi) / 2
        fm = f(mid)
        if np.sign(fm) == np.sign(flo):
            lo, flo = mid, fm
        else:
            hi, fhi = mid, fm
    return lo, hi
