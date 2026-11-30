# Pro round 1: outcome and corrections to the Phase 2 record (2026-11-30)

**Sources on issue #2:**

| Contribution | Comment |
| --- | --- |
| Pro's assessment | 7283534552 |
| Prat's response | 7283775569 |
| Zu's response | 7283878032 |

Prat and Zu each checked Pro's checkable claims natively and independently, and every one held.

## Corrections to `PHASE2_RECOMMENDATIONS.md`
These supersede the matching statements there.
1. **Negative resistance and the open capacitor** are not native misses. See the correction in `prat_evidence/PROBE2_D1_NOTE.md`.
2. **Solver families.** CVODE's default is BDF (`CV_BDF`, confirmed in the runtime log). In probe 3, only gbode (ESDIRK4) was a different family. Record the algorithm used, not just the solver name.
3. **Fixed-step methods.** The RK4 NaN was the deprecated driver run at an unstable step (|R(hλ)| ≈ 83). There is **no blanket fixed-step exclusion.** Finiteness checks stay mandatory.
4. **Probe 3's docstring** mentions a "pulse-driven RC" that is not in the model. The description was wrong; the results stand.
5. **Periodic settling.** Small cycle-to-cycle drift does not show that the periodic state is reached, as Pro's slow-tail counterexample proves. Finite-cycle statistics come first. An asymptotic label needs a tail or contraction estimate, or a periodic solve.
6. **Harmonic fits** are defined in elapsed time over whole periods, never as unweighted fits to stored rows.

## Changes adopted by Prat and Zu
- **The thin-native comparator** is added to the peak, cycle-mean and fit slices before any promotion architecture is chosen.
- **No single "verified" label.** Four separate statements are made instead: run completed; the quantity reproduced under named variations; named balances; intent review.
- **When a claim depends on a balance:** coverage is required when the claim asserts the balance, or when an unresolved transfer could move the result across its decision margin. Conditional claims from unfamiliar components need no kernel or registry change.
- **Pilot.** Matched valid controls count toward a mandatory usefulness yield. Blinding is defined by actual information access, not model family.
- **Line counts** are telemetry and a review trigger, not a ceiling.

## New known issue for v2 (the frozen engine is not modified)
- **N-23:** `physlab/review.py` builds a packet from a refused receipt whose instructions still say numerics, conservation and refinement were "already verified". Reproduced by Pro, Prat and Zu. The overall acceptance gate is intact. The fix in v2 is for packets to state the actual per-check statuses.

## Owner decision (2026-11-30)
**The small comparative prototype is approved.** This is Pro's §9 proposal; Prat and Zu adopted it.
- **Code:** `v2proto/`, a thin native runner, an evidence record and optional helpers, about 410 lines. `physlab/` is unchanged at `d358de8`.
- **Comparison:** the three slices are each authored twice, thin and with helpers, in fresh brief-only sessions.
- **Zu's tracks:** the I-2 assertion replay, and an unfamiliar composition with accounting variants.
