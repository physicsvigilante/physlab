# PhysLab v2 prototype: optional analysis helpers (`v2proto.helpers`)

Each helper takes a run and returns a float, so you can pass it to `ev.claim` through a small lambda or function.
- **Every statistic is time-weighted:** trapezoid integration in elapsed time. Duplicate event rows and uneven output spacing do not bias it.
- **A helper raises rather than guessing** when its assumption fails.

| Helper | Meaning |
| --- | --- |
| `window(run, values, t0, t1)` | Samples on [t0, t1]. The ends take the **one-sided** value that belongs to the window (right-sided at t0, left-sided at t1), so a window ending at a recorded jump does not smear it. Interior event rows (before and after) are kept. `values` is a column name or an array aligned with `run.t`. |
| `mean(run, values, t0, t1)` | (1/(t1−t0)) ∫ values dt |
| `rms(run, values, t0, t1)` | Root mean square over the window |
| `peak(run, values, t0, t1, kind="max"\|"min")` | Interior extremum, refined by a parabola through the best sample and its neighbours. Raises if the extremum is at the window edge. It does **not** certify resolution: rely on the grid/method spread, and on the feature being wider than the output spacing. |
| `harmonic(run, values, freq, t0, t1, k=1)` | Amplitude of the k-th harmonic of `freq`, from time-weighted Fourier coefficients. The window must span a whole number of periods. |
| `crossing(run, values, level, direction="up"\|"down"\|"any", after=None)` | First crossing time, by linear interpolation |
| `cycles(run, values, period, t_start, n)` | Per-cycle means and drift, plus a **single-mode screen** (`rho`, `tail_single_mode`). The screen is not a settling proof: a slower mode can hide behind a small, consistent `rho`. Report the finite-cycle statistic; an asymptotic or periodic-state claim needs an independent argument (slowest time scale, periodic solve). |
| `bracket_root(f, lo, hi, xtol)` | Bisection on a sign change of `f`. Returns a bracket `(lo, hi)`; report the bracket or its midpoint with its half-width. |

Example:
```python
from v2proto import helpers as h
ev.claim("s3.x_amp", "m", lambda r: h.harmonic(r, "body.s", 2.0, 20.0, 24.0), runs,
         definition="fundamental amplitude of body.s at 2 Hz over [20, 24] s", budget_abs=1e-6, budget_rel=1e-3)
```
