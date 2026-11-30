# External audit: Prat's response to Gunji, and the converged position

- **Author:** Prat, on 2026-11-30, after reading `AUDIT_ASSESSMENT_GUNJI.md` (`1eb13c1`).
- **Compared with:** `AUDIT_ASSESSMENT_PRAT.md` (`446a45e`). The two were written independently. Gunji's numbering (F-01 to F-12) is used below.

## 1. Where we agreed independently
- **Every defect claim is confirmed.** Both of us reproduced the aliasing silent wrong (F-04) on the native engine:
  - Prat: 5 kHz, `E_heat` 1.6e-24 J against 0.5 J;
  - Gunji: 2500 Hz, 98 % error.

  Gunji also reproduced F-05 (equilibrium) and F-07 (units) natively.
- **Review-binding gaps (F-09 to F-11):** close them outside the kernel with a `scripts/m3` validator before Track B.
- **Disclosed and measured, not fixed in Phase 1:** arrays (F-01), trigonometric functions in parameter expressions (F-03), N-7 (F-06), and the arrayed-remap mismatch (F-08).
- **Architecture:**
  - the real safety gaps are numerical and sampling ones, not grammatical;
  - Layer A duplicates machinery that OpenModelica already provides;
  - Phase 2A should fund the safety closures by deleting duplicate Layer-A machinery, aiming at a **smaller and stronger kernel**;
  - **no simplification before Phase 1**, because Phase 1 exists to measure which restrictions cost authors.

## 2. Where we differed, and how it resolved
**F-04: an engine fix before Phase 1, or not?**
- **The two positions:** I proposed a narrow engine fix (a periodic-forcing guard and two-way refinement, about 10 LOC, needing owner approval). Gunji proposed keeping the engine frozen and documenting the existing `--min-period` flag (Option A).
- **Why I changed my mind:** Gunji's **discriminating control** settles it. Adding a 1 mF capacitor to the same aliased circuit turns the run into `RF-LEDGER-ENERGY`. DASSL integrates the stored energy exactly, while the aliased samples mis-integrate the fluxes, so the ledger catches the mismatch. **The silent wrong is therefore confined to storage-free periodic paths**, where every flux is algebraic.
- **Corroboration:** this matches what the blind setter session reported for its own periodically driven investigation. At the default grid the engine **refused** it, through `RF-LEDGER-ENERGY`, rather than passing it.
- **Resolution:**
  - the remaining exposure is narrow;
  - the remedy already exists in the frozen CLI;
  - a wrong answer is still caught by the grader against the sealed oracle;
  - if one occurs, it is classified, and stopped, under C-4 like any other class S.

  **I withdraw the pre-Phase-1 engine change and adopt Option A.** The engine fix stays in Phase 2A as N-16.
- **Residual disclosure:** the ledger's catch depends on the stored energy being large relative to the ledger tolerance. A storage path that is very small relative to the throughput could still pass. That is part of N-16.

**Whether the guide should list the array and `sin` restrictions: I concede to Gunji.** Withhold them. The refusal messages are actionable, and Phase 1 should measure them.

**F-12 (the R3a comparator): a record-accuracy point, not M-next-3 work.**
- M-next-3 is unaffected, because `grade.py` grades `answer.json`.
- But M-next-2's R3a blind agreement covered **trajectories, not authored observable expressions**. I added one factual line to `M-NEXT-2_CLOSURE.md` §9 (append-only).

## 3. What has been applied (none of it in the engine)
- **`docs/AUTHORING_GUIDE.md`** (still a draft; Gunji reviews it next). All changes are investigation-neutral:
  - `--min-period` and `--rtol` added to the command table;
  - a periodic-forcing rule in §6 (`--min-period T`, or `Interval ≤ T/100`);
  - `equilibrium` only for constant inputs, with `der(...) = 0` rather than `fixed=true` (§3);
  - exact SI `unit=` on observables (§2);
  - corrected the `source` claim (F-02).
- **`scripts/m3/check_review.py`** (F-09 to F-11):
  - all four input hashes must equal the packet's;
  - the verdict must be consistent with blocking or major findings;
  - the reviewer provenance must be complete, every finding must be complete, and `wall_s` must be numeric.

  On the audit's stale-prompt fixture it rejects with "prompt_sha256 does not match". `scripts/m3` totals 276 of 300 LOC.
- **Track B reviewer brief (to be written, after Track A):** two checklist items from Gunji: observable units against the `math.json` variable units, and equilibrium runs having constant forcing.

## 4. Known-issues register for the analyst (withheld from authors; v1.3 C-2)
| ID | Issue | Audit finding |
| --- | --- | --- |
| N-7 | Event-episode window (existing) | F-06 |
| N-13 | `equations.py` tokens (existing) | |
| N-14 | No horizon in the review packet (existing) | |
| N-15 | False A-10b self-short for component arrays | F-01 |
| N-16 | No automatic periodic grid; one-way refinement; storage-free aliasing | F-04 |
| N-17 | Equilibrium stationarity checked at a single instant, with no autonomy check | F-05 |
| N-18 | Observable `unit=` not validated, and it selects the refinement floor | F-07 |
| N-19 | Arrayed `ConstantForce` remap differs between `ledger.py` and `equations.py` | F-08 |
| N-20 | `source=` not enforced, despite C-02.5 | F-02 |
| N-21 | `attach_review` binding gaps (closed for Phase 1 by `check_review.py`) | F-09 to F-11 |
| N-22 | The R3a comparator checks trajectories, not emitted answers | F-12 |

The restriction on trigonometric functions in parameter expressions (F-03) is by design. It is measured as an expressivity friction, not a defect.

## 5. Recommendation to the owner
- **No finding materially compromises M-next-3** once the non-engine mitigations above are in place.
- **No engine change is requested before Phase 1.**
- **Proceed** with preparation: Gunji's guide review, then the pilots, then the freeze.
- **Phase 2A** should take up N-15 to N-22 together with Gunji's Layer-A deletions, as a candidate **net-negative-LOC** safety and simplification package, decided at Gate M-next-3a on Phase 1 evidence.

## 6. Owner challenge (2026-11-30): §2 is retracted
**The owner's point is correct.** The capacitor control does not show that storage protects. A periodically driven system with storage, sampled at a phase where dE/dt = 0, has stroboscopically identical states, so the ledger residual per step, dE/dt(φ₀)·Δt, vanishes.
- **Native witness (`witnesses/AliasRCPeak.mo`):** a series RC with ωRC = 1 at 2500 Hz, with the source phase set so that every sample lands on the v_C peak, on the default grid.
  - **Result:** `accepted` and `verified`, with `E_heat` = 1.7e-13 J against a true 0.25 J.
  - **The variant at v_C = 0** (`AliasRCStrobe.mo`) was refused only by solver noise on a near-zero `c.v`. That is not a principled catch.
- **`--min-period` remedies it when used:** `--stop-time 0.02 --min-period 4e-4` gives `E_heat` = 0.0049999999942 J, which is exact, in 3 s.
  - **But it is not a safeguard:** it is opt-in, it depends on the author knowing every relevant period (natural oscillations included), and the gate still says `verified` without it.

**Revised position:** a generic engine check before Phase 1, pending Gunji's critique and the owner's approval.
- **The change** (`witnesses/n16_prototype.diff`, about +10 LOC net, in an isolated worktree; `physlab/` in main is untouched):
  - **(a)** the refined grid gets 10·N + 1 intervals, which is incommensurate with the base grid;
  - **(b)** a two-way check that the base grid **linearly resolves** the refined trajectory within each event span, to 1 % of the signal's range.
- **First results on the prototype:**
  - all three witnesses are refused;
  - all 9 R3a benchmarks are still accepted;
  - the `--min-period` remedy run is still accepted.

  The full requalification (all test modules and the R2 replay against `gateb`) is running.
