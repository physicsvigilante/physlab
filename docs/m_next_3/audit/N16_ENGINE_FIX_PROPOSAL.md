# N-16 engine fix: proposal for owner approval (Prat, with Gunji's design input)

- **Status:** prototype only, in the isolated worktree `C:\Users\samee\pw`. **`physlab/` in the main checkout is unchanged at `9e07d06`.**
- **Diff:** `witnesses/n16_v3.diff` (v2 plus Gunji's review changes; v2 is kept for the record): `receipt.py` and `ledger.py`, **+16 LOC net**, taking the kernel from 3,224 to 3,240 against a ceiling of 3,225. No registry, lint or authoring-rule change.

## 1. Defect
- **What fails:** output-grid aliasing is a silent wrong acceptance (audit F-04, N-16).
  - The integrals, peaks and averages behind physlab's answers and ledgers are computed from output samples.
  - Neither the ledger nor the one-way 10× refinement check notices a grid commensurate with periodic dynamics.
- **Native witnesses at `9e07d06`,** all `accepted` / `verified`:

| Witness | Circuit | Reported | True |
| --- | --- | --- | --- |
| `AliasRig` | Resistive | 1.6e-24 J | 0.5 J |
| `AliasRCPeak` | **With storage** (the owner's challenge) | 1.7e-13 J | 0.25 J |

- **`--min-period`** fixes it when used, but it is opt-in.

## 2. Change (design converged between Prat and Gunji)
1. **The two grids are made incommensurate:** the base grid gets `N + 1` intervals; the refined grid keeps `10·N`.
   - Simultaneous stroboscopic sampling of both grids is broken.
   - The refined grid, from which answers and authors' CSV files come, keeps its round sample times.
   - Prat's first version used `10·N + 1` for the refined grid. That broke analysis code that assumes round times (`test_b2_closed_gas`).
2. **A new resolution check:** in every event span, the base grid's **linear** interpolant, evaluated at the refined times, must match the refined trajectory within **2 % of the signal's range** (`RESOLUTION_RTOL`).
   - Undersampling, whether stroboscopic or drifting, forced or natural, with or without storage, gives O(100 %) disagreement.
   - 2 % requires about 11 samples per period of a sinusoid.
   - It detects undersampling. It does not grade accuracy, which the existing check does.
3. **The existing 5e-5 convergence check** now evaluates refined at base times with **quadratic** interpolation.
   - Since the base times are no longer refined samples, this is needed; linear interpolation would silently tighten the grid requirement.
   - This was Gunji's catch.

## 3. Evidence (prototype)
**Witnesses:**
- `AliasRig`, `AliasRCPeak` and `AliasRCStrobe` are all **refused** (`RF-REFINEMENT`).
- **Controls stay accepted:** the 25 Hz sine (`Ctrl25Hz`, 20 samples per period) with exact heat, and `AliasRCPeak` with `--min-period`, also exact.

**R3a:** all 9 benchmarks are accepted. `test_r3a_electrical` and `tests.r3a_oracles` both pass, 10 tests.
- The smoke model `SmokeTwoWaySources` fails at 1 % (a fast transient in `xf.i2` after pulse edges, at 1.4 % of range) and passes at 2 %. That set the tolerance.

**Other suites, all passing:**
- `test_lint_and_registry`, 32;
- `test_r1a_qualification`, 13;
- `test_r1b1_phase_change`, 9;
- `test_r1b2_ideal_gas`, 12;
- `test_m2_closeout`, 11;
- `test_r2_mutants`, 6.

**R2 replay against `gateb`** (100 models, at 1 %; the final 2 % can only accept more):
- **0 new refusals and 0 new accepts;**
- **answers identical in 100 of 100;**
- 95 "nonidentical" only in their base-grid ledger leaves, which is expected.

**Not yet passing:** `test_m2_foundations` (7 failures). The cause is the environment: the tests resolve the R2 corpus inside the worktree, where it does not exist. The same R2 models pass in the replay. It will be re-run in the main checkout.

**An incident during requalification:** the first run's worktree sandbox was corrupted when Prat stopped a superseded OMC process. That caused `OMC version ?` toolchain refusals. After rebuilding the sandbox, every affected module passed. Logs are in `n16_requal/`.

## 4. Remaining blind spots (disclosed; N-16 residual)
- **Simultaneous stroboscopy of both grids** at special frequencies (measure-zero).
- **High-frequency ripple below 2 % of a signal's range** (for example, riding on a large step).
- **Features narrower than one refined step.**
- **Undeclared algebraic CSV columns**, which are not compared. The guide now tells authors to declare every post-processed quantity.

## 5. Requested owner decision
**Approve applying this diff to `physlab/` before Phase 1, then re-freeze.** That means:
- Gunji's code review of the exact diff;
- the full suite and the R2 replay in the main checkout;
- a new frozen engine SHA recorded as an additive amendment to v1.3 C-2;
- a one-off kernel allowance to 3,240 LOC (the LOC policy is otherwise still deferred to Gate M-next-3a).

The sealed oracles are unaffected, because they are independent of physlab. The pilots would run on the new engine.

## 6. Gunji's code review: APPROVE with changes (`121080d`). All four changes are applied in v3.
1. **Required:** the per-signal `ok` flag now includes the resolution check.
2. **Required:** in `_at`, a repeated time inside a quadratic stencil falls back to **linear** interpolation, not to a held sample.
3. **Optional, applied:** the unused `step` is removed.
4. **Optional, applied:** equilibrium (zero duration) keeps one base interval (`count + bool(duration)`).

**Gunji also confirmed independently:**
- the witnesses and controls, live in the worktree;
- `lcm(N+1, 10N) ≥ N(N+1)`;
- the tolerance separates the cases cleanly: the 25 Hz control sits at 0.61 % of range, aliasing at 50–100 %;
- **v2 also catches the audit's N-7 refined-only 500 J pulse witness.**

**Regression test:** proposed as `tests/test_n16_resolution.py` (copy: `witnesses/test_n16_resolution.py.proposed`), 6 tests, all passing on v3:
- `_at` linear fallback and quadratic exactness;
- a resolved sine passes and a stroboscopic base is refused, with the signal flag false;
- the three native witnesses are refused, and both controls verify with exact heat.

**v3 re-checks (worktree):**
- `test_n16_resolution`, 6;
- `test_r3a_electrical`, `tests.r3a_oracles` and `test_m2_closeout`, 21, OK;
- E1 equilibrium accepted.

**Kernel:** 3,240 LOC.
