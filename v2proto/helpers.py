"""v2 prototype: optional analysis helpers with explicitly defined measures.

Every statistic here is TIME-weighted (trapezoid in elapsed time). That fixes the MEASURE, so row multiplicity and
uneven output spacing do not reweight it; it does not remove quadrature error or reveal features the samples missed.
Event instants appear as two rows at the same time (before / after); they are kept, so a jump is a zero-width step,
and window ends use the one-sided value that belongs to the window. Each helper returns a float, so it can be passed straight to Evidence.claim(analysis=...).
Where a helper's answer depends on an assumption, it raises rather than guessing.
"""
from __future__ import annotations

import numpy as np


def _at(t, y, x, side):
    """Value at time x from the side that belongs to the window: side='right' (window starts at x) takes the
    post-event row if x is an event instant; side='left' (window ends at x) takes the pre-event row."""
    if side == "right":
        i = int(np.searchsorted(t, x, side="right")) - 1          # last row with t <= x
        if t[i] == x:
            return float(y[i])
        return float(y[i] + (y[i + 1] - y[i]) * (x - t[i]) / (t[i + 1] - t[i]))
    j = int(np.searchsorted(t, x, side="left"))                    # first row with t >= x
    if t[j] == x:
        return float(y[j])
    return float(y[j - 1] + (y[j] - y[j - 1]) * (x - t[j - 1]) / (t[j] - t[j - 1]))


def window(run, values, t0, t1):
    """Samples of `values` (array or column name) on [t0, t1]: one-sided values at the ends (right-sided at t0,
    left-sided at t1), all interior rows kept including both sides of interior events (Pro round 2, C)."""
    t = run.t
    y = run[values] if isinstance(values, str) else np.asarray(values, float)
    if not (t[0] - 1e-12 <= t0 < t1 <= t[-1] + 1e-12):
        raise ValueError(f"window [{t0}, {t1}] outside the run [{t[0]}, {t[-1]}]")
    t0, t1 = max(t0, t[0]), min(t1, t[-1])
    inside = (t > t0) & (t < t1)
    tt = np.concatenate([[t0], t[inside], [t1]])
    yy = np.concatenate([[_at(t, y, t0, "right")], y[inside], [_at(t, y, t1, "left")]])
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
    """Per-cycle means over n whole periods from t_start, with a SINGLE-MODE screen (never a settling proof).
    Returns means, drift, rho = drift[-1]/drift[-2] and tail_single_mode = drift[-1]*rho/(1-rho).
    The screen assumes one dominant decaying mode. A slower mode with small drift (e.g. exp(-t) + exp(-t/1e6))
    gives a small, consistent rho and a small 'tail' while the remaining transient is large (Pro round 2, D).
    Use it only to flag unresolved cases (rho near 1, inf tail). Report the FINITE-CYCLE statistic; an
    asymptotic/periodic-state claim needs an independent argument (slowest time scale, periodic solve)."""
    means = np.array([mean(run, values, t_start + j * period, t_start + (j + 1) * period) for j in range(n)])
    drift = np.abs(np.diff(means))
    out = {"means": means.tolist(), "drift": drift.tolist(), "screen_only": True,
           "note": "single-mode screen; cannot rule out slower modes; not evidence of reaching the periodic state"}
    noise = noise_floor * max(np.max(np.abs(means)), 1e-300)
    if len(drift) >= 2 and max(drift[-2:]) <= noise:  # drift is at the solver's noise: rho is meaningless
        return {**out, "rho": float("nan"), "tail_single_mode": float("nan"), "at_noise_floor": True}
    rho = float(drift[-1] / drift[-2]) if len(drift) >= 2 and drift[-2] > 0 else float("nan")
    tail = float(drift[-1] * rho / (1 - rho)) if np.isfinite(rho) and rho < 1 else float("inf")
    return {**out, "rho": rho, "tail_single_mode": tail, "at_noise_floor": False}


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
