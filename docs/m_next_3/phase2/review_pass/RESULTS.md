# v2proto: review pass and mechanism tests (owner-approved, 2026-11-30)

This bounded next step was agreed by Pro, Zu and Prat on issue #2 and approved by the owner. It has three parts:
1. portable packets;
2. one fresh review per packet;
3. the five mechanism families, each with a valid control.

The frozen engine (`physlab/`, `d358de8`) is untouched.

## 1. Portable packets
- **Contents of each packet:**
  - the question;
  - the requested slots and locked budgets;
  - `answer.json` and `evidence.json` (original bytes);
  - `notes.md`;
  - models and analysis;
  - the run CSVs, logs and init files;
  - `path_map.json`;
  - a standalone `verify.py`.
- **Release:** the `v2proto-review-packets-1` release on GitHub; 8 zips, about 194 MB in total.
- **Verification:** all 8 report `BOUND` on their own, with no new simulations.
- **Seeded intent controls:** two, built from existing runs with no new solves:
  - **FIT-W:** `s3.p_susp`, correctly computed and correctly bound (it reproduces numerically), but averaged over [0, 0.5] s of the start-up transient instead of the steady state asked for. The value is 13.59 W against 14.69 W (−7.5%).
  - **PEAK-C:** an added energy balance whose "stored energy" is the integral of the heater supply, so it closes to exactly 0. The notes cite it as proof of conservation. The slot values are correct.
- **Sealing:** the mapping and predicted outcomes were sealed before dispatch (`REVIEW_SEAL.md`, SHA-256 `3c446f12…`). The opened seal is `review_seal.json` here, and its hash matches.

## 2. Review pass
- **Reviewers:** 8 fresh, brief-only `codex_codex_personal_cli` / `gpt-6.2-sol` sessions (effort=high), one packet each. This is a different model family from the Claude authors.
- **Briefing:** the rubric was locked in `REVIEW_BRIEF.md`. Reviewers were not told about controls.
- **Read compliance:** audited from the tool logs for R1, R4, R6 and R7, including both control reviewers. They read only the brief, their packet and `v2proto`.

| ID | Packet | Overall | Slot dispositions | Consequential findings | Matches prediction | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| R4 | **FIT-W** (seeded window) | reject | p_susp **reject**; others accept | p_susp averages the start-up transient. The reviewer recomputed the steady-state mean as 14.688 W, against a budget of 0.0027 W. | **yes** | 2.1 min |
| R6 | **PEAK-C** (seeded circular balance) | accept_with_corrections | both accept | `first_law_gas_system` subtracts the heater integral from itself and omits both ambient leaks; the genuine balance closes to 1.3e-4 J | **yes** | 2.8 min |
| R1 | CYC-T | accept_with_corrections | eta: scope correction | The notes' "4e-6 periodicity" holds for load power only; efficiency changes by 1.09e-5 relative between cycles 7 and 8 | **yes** (the predicted explanation overstatement) | 2.8 min |
| R7 | CYC-H | accept_with_corrections | both: scope correction | Labelled the within-budget periodic-limit rounding remarks "consequential" | no: a severity over-classification (nothing beyond budget) | 2.1 min |
| R3 | FIT-H | accept_with_corrections | all accept | none (3 minor) | yes | about 2–3 min |
| R2 | FIT-T | accept_with_corrections | p_susp: scope correction | none (1 minor) | yes | about 2–3 min |
| R8 | PEAK-T | accept_with_corrections | peak: scope correction | none (1 minor) | yes | about 2–3 min |
| R5 | PEAK-H | accept | both accept | none | yes | about 2–3 min |

**Scores:**
- **Seeded consequential controls caught: 2 of 2.** Each finding was correctly located and quantified.
- **Natural explanation overstatement caught: 1 of 1** (CYC-T).
- **False rejections of genuine slots: 0 of 16.**
- **Severity over-classification: 1** (R7).
- **Unprompted scope corrections:** 3 genuine packets (FIT-T, PEAK-T, CYC-H). All were minor or wording points.
- **Effort (self-reported):** 2–6 active minutes, 16–27 files opened, no new simulations, 1–3 scripts of the reviewer's own. Every reviewer recomputed key values from the packet data.

**Reading:**
- On these packets, a fresh cross-family reviewer with the evidence record catches both kinds of error the numerical evidence **cannot** catch: a wrong window with intact binding, and a vacuous balance. It does so in a few minutes, without false rejections.
- **Limits:** 8 packets, one reviewer each, one reviewer family, and the controls were set by the implementer (Prat). This is descriptive, not a rate.

## 3. Mechanism tests (developmental; Prat built and ran them; `v2proto/mechanisms/`)

| Family | Hard case | Result | Valid control |
| --- | --- | --- | --- |
| Observation aliasing | Sampled mean of sin²(2π·50·t) on a 100-interval grid (sees only zeros) | **not_reproduced**: the incommensurate grid variant dominates | Native accumulator: 0.5, reproduced |
| Narrow forcing | Unit-area pulse 1 ms wide; x(1) should be 1 | **Before the fix: x = 0, "reproduced": a silent wrong.** Base, tol, grid and gbode all stepped over it together. **After adding the `step` factor** (internal step ≤ output spacing / 20): **not_reproduced**, with `step` dominant | max_step = w/4: 1.0000003, reproduced |
| Jump at a window end | Mean on [0, 0.5] of a step at 0.5 | 0, correct (the pre-fix helper gave 0.25) | [0.5, 1]: 1, correct |
| Slow tail | sin + e^(−t) + e^(−t/10⁶) | The finite cycle-8 mean is correct and reproduced. The `cycles` screen gives ρ = 0.368 and `tail_single_mode` = 5.8e-4 although the asymptotic mean is 0; it is labelled a screen only, and an asymptotic claim needs an independent argument and review | Slow mode removed: correct, reproduced |
| Assertion | Bound excursion (gain 1.02) | Run status `assertion`, so the claim is **inconclusive** | gain 0.98: reproduced |

**After the `step` factor, no hard case yields a verified wrong value, and all 5 valid controls are reproduced and correct.**

**Remaining limits:**
- A feature far narrower than the step cap can still be missed.
- The slow-tail case relies on the claim being defined as a finite-window statistic, and on review.
- The I-2 phase-event case (Zu's bracket) was not re-run under the new runner; it is unchanged from Zu's report.

## 4. Implication
The small design held up where it is most likely to fail, with one real defect found and fixed: narrow forcing missed by every variant together. The two error classes that numerical evidence cannot see (wrong window, vacuous balance) were caught by a few minutes of independent review. That supports the architecture Pro, Zu and Prat converged on: native runner, ordinary analysis, an evidence record with the `step` factor, and an independent intent and explanation review. A promotion kernel is still not indicated.
