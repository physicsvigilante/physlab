# v2 comparative prototype: results (2026-11-30)

**Context:** owner-approved after Pro's round 1 (issue #2). `physlab/` is untouched at `d358de8`.

**Prototype code:** `v2proto/`, about 420 lines:

| Module | What it does |
| --- | --- |
| `runner.py` | Native build once (reusing the frozen engine's isolated OMC path read-only), runtime solver selection, recorded settings, actual solver, effective parameters, raw diagnostics, termination and result digest |
| `evidence.py` | Per-claim evidence: the same analysis applied to one-factor variants (tolerance, incommensurate grid, cross-family method); four separate statements; deterministic answer binding |
| `helpers.py` | Optional time-weighted statistics |

## 1. The three slices, two arms each

**Arms:**
- **Thin:** runner, evidence record and the author's own NumPy/SciPy analysis.
- **Helpers:** the same, plus `v2proto.helpers`.

**Sessions:**
- Six fresh, brief-only `claudeAgent` / `claude-opus-5-5` sessions (effort=high configured, not verifiable in-session), one slice and arm each, so there are no order effects.
- They read only the prompt, the guide and v2proto. Locked numerical budgets.
- Correctness was scored against the **sealed Phase 1 reference bands**.
- The extra `s3.a_rms` slot was scored against `a_occupant/√2`. Both FIT authors independently showed the response is a pure sinusoid (second harmonic about 1e-10).

| Arm | Slots | Pass vs reference | Max relative error | Claims reproduced | Binding | Stale-digest tamper detected | Builds / runs (author-reported) | Analysis lines | Time to bound answer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PEAK-T (I-5) | dt2_peak_a, t90_a | 2/2 | 5e-9 | 2/2 | ok | yes | 2 / 13 | 86 | about 4 min |
| PEAK-H | same | 2/2 | 3e-8 | 2/2 | ok | yes | 2 / 11 | 73 | about 3–4 min |
| CYC-T (I-3) | p_load_base, eta_base | 2/2 | 6e-8 | 2/2 | ok | yes | 1 / 5 | 109 | **about 2.5 min** (27 min total, including a voluntary SciPy cross-check) |
| CYC-H | same | 2/2 | 6e-8 | 2/2 | ok | yes | 1 / 10 | 59 | about 6 min |
| FIT-T (I-8) | a_occupant, x_body, p_susp, a_rms | 4/4 | 1e-9 | 4/4 | ok | yes | 1 / 8 | 112 | about 3 min |
| FIT-H | same | 4/4 | 3e-7 | 4/4 | ok | yes | 2 / 16 | 109 | about 6 min |

**Totals:**
- **16 of 16 slots correct.**
- Every claim reproduced within budget, with observed spreads 20 to 1,400 times below budget.
- Binding is intact in all 6 arms, and the tamper control was detected in all 6.

**Independent references:** 5 of the 6 authors added an independent check without being asked:
- PEAK: hand-derived x_eq;
- CYC-T: a SciPy integration;
- FIT-T and FIT-H: frequency-domain solves.

**Settling** was shown properly in each case:
- CYC: the cycle-7 to cycle-8 change is below budget, plus a periodic-steady-state check;
- FIT: the slowest-mode decay, about 1e-15 by the start of the analysis window.

**Reading the result:**
- **The helpers arm was not faster, not more correct and not materially smaller.** The analysis was 73/59/109 lines with helpers against 86/109/112 without.
- The unfamiliar statistic (RMS) was handled equally easily in both arms.
- On these slices, **"thin native runner + evidence record + the author's own analysis" is sufficient.** The helpers are a convenience at most.
- **No general promotion kernel, grammar, allowlist or typed-only operation set was needed** to get correct, reproduced and bound answers.

**What this does not show (limits):**
- **Sample:** 3 slices, 1 author family, 1 session per arm.
- **Workloads:** benign, all well within budget. No trap, aliasing, event-sensitive or slow-tail cases were in these slices.
- **Review:** not measured; there was no reviewer pass on these packets.
- **Comparator scope:** both arms used the evidence record, which Pro also proposed, so this compares helpers against no helpers. A **bare** native workflow with no evidence record was not run.
- **Compliance audit:** only CYC-T's tool log was read in full. For the other thin arms, compliance rests on their code (no `helpers` import).

## 2. Findings that changed the prototype

1. **Bound assertions are logged at info level, and OMC exits 0** (Zu, I-2 track). With a genuine sustained excursion (`f_liq` up to 1.02), OMC still reports success. The prototype runner listed the assertion as a warning but marked the run `completed`.
   - **Fixed** (after the trial, so both arms ran on the same code): such runs now have status `assertion`, keep the raw text, and make every dependent claim `inconclusive`.
   - Verified on Zu's excursion model: gain 1.02 gives `assertion`, and gain 0.98 gives `completed`.
2. **`helpers.cycles` reported `tail = inf` when the cycle drift was already at solver noise** (FIT-H). It now reports `at_noise_floor` with a note, so settling must be shown another way.
3. **The grid variant can be nearly inert** for smooth problems (PEAK-T noticed this: about 1e-13). The other factors and independent checks carry the evidence. This is consistent with Pro's point that agreement across variants is not resolution evidence.
4. **Author-set balance budgets are not locked.** FIT-H raised its own balance budget, from 1e-6 to 1e-5 J, and disclosed it. Balance budgets should be locked like claim budgets.

## 3. Zu's tracks
Full report: `zu_proto/PROTO_ZU_REPORT.md`, with models, scripts and run records.

**I-2 terminal assertion:**
- **Mechanism:** a phase-event timing and rounding artefact. The pre-switch row at t = 20 s holds `f_liq = 1.000000000000127` (the plateau branch extrapolated), and the post-switch row holds exactly 1.
- **Controls:**
  - the same 2 ms grid reproduces it away from the stop time;
  - shifted grids and restarts remove it;
  - neighbouring incline values form a bracket;
  - the genuine excursion control stays above 1.
- **Recommended handling:** keep the refusal at that exact point and attach the explanation and bracket. If needed later, test event-free saturation of the *reported* fraction. Do **not** downgrade the log generally, because that would also admit the genuine excursion.

**Accounting variants (native):**
- Both valid gas inventories (U with ambient work, and E′ = U + p_a·V) close to 1.4e-8 J.
- Omitting ambient work leaves the predicted −30 J.
- The circular inventory closes by construction, so it must be rejected on provenance.
- Both motor polarities close energetically, but the reversed one runs at −8.55 rad/s against the stipulated direction. That is an **intent-review** catch.
- An unfamiliar prescribed-stroke actuator supports a **conditional** load-force claim (+10.5 N at 2 s) with no registry or kernel change.

## 4. Implication (for the owner and Pro's round 2)
The evidence so far favours the **smallest architecture**:
- native Modelica;
- a thin runner that records what actually ran;
- an evidence record that re-applies the author's own analysis to numerical variants and binds the answer;
- optional helpers;
- the independent intent review;
- applicable balance checks with provenance.

It does not support building a general promotion kernel or a typed-only operation set.

**Open before any default switch:**
- review cost and catches on these evidence packets;
- adversarial numerical cases (aliasing, narrow events, slow tails, assertions) under the thin design;
- a bare-workflow comparator if Pro still considers it necessary.

## 5. Corrections and fixes after Pro round 2 and Zu (issue #2: comments 7285494998 and 7285670085)

**Report corrections.**
- **RMS:** the RMS slot was **not** "a statistic no helper covers". `helpers.rms` exists. It shows that ordinary analysis is allowed, not that an operation was missing.
- **Analysis lines:** the helpers arm **did** reduce them, from 307 to 241 overall (CYC: 109 to 59). This is confounded by voluntary reference work and one author per arm. The correct summary is: no demonstrated overall productivity or accuracy advantage on these three slices.
- **CYC-T's notes** (the author's file, left unedited) overstate two things:
  - that cycle 8 is periodic to a stated precision;
  - that the SciPy agreement *rules out* a shared modelling weakness.
  The finite eighth-cycle answer stands, but neither statement is established. This is exactly what an explanation-level review should catch.
- **Portability:** the six committed records are not portable. Their run folders point to the removed `C:\z\V-*` checkouts. The CSVs are archived locally (`.physlab_tmp/v2proto_trial_archive`), and a reviewer needs a packaged copy.

**Defects fixed** (all reproduced first by Pro, Zu and Prat at `cdf6c5d`; regression tests in `v2proto/test_proto.py`, 10 passing):

| | Defect | Fix |
| --- | --- | --- |
| A | A non-finite variant was labelled `reproduced` | Every variant value is checked. A non-finite value, a failed analysis or a missing reporting run gives `inconclusive`, naming the run. There is no silent fallback. |
| A′ (Zu) | A partial variant set was `reproduced` | Required comparisons default to tol, grid and method. The record lists what was required and what executed; a missing comparison gives `inconclusive`. |
| B | Binding ignored unit, status, slot identity and the parent document | The answer binds value, unit, status and slot, the claim digest, and a digest of the whole evidence document (prompt, models and balances). |
| B′ (Zu) | An empty answer passed binding | It now fails. An optional `expected_slots` check compares coverage against the brief. Analysis provenance now records the whole source file's hash and the NumPy version. This detects stale or mixed evidence; it does not authenticate an author. |
| C | A window ending at a recorded jump was smeared (mean 0.25 instead of 0) | Window ends take the one-sided value belonging to the window, and interior event rows are kept. The docstring is narrowed: time weighting fixes the measure, not quadrature error or missed features. |
| D | The single-mode tail screen gave a small "tail" on a two-mode signal | `cycles` is now labelled a **screen only**. Its output is `tail_single_mode` with an explicit note, and nothing reads as a settling result. Finite-cycle statistics are what get reported. |
| E | A quoted CSV header (`"a[1,1]"`) broke parsing; `effective_params` echoed the request; any matching Real was accepted | The standard CSV reader is used. Requested values are separate from **native readback** (`-output`), and a mismatch fails the run. Only parameters that are changeable in the build (`causality=parameter`, `isValueChangeable=true`) are accepted. Verified natively: `a[i,j]` columns parse, `k=1.5` is read back, and a `final` parameter is rejected. |
