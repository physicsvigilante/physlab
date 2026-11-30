# M-next-3 Phase 1: readiness report (Prat, coordinator)

- **Status:** **preparation complete.** The owner's spot-checks of I-4 and I-8 **PASS** (2026-11-30, AI-assisted; `OWNER_SPOTCHECK_P1.md`). The study needs only the owner's explicit go (v1.3 C-4; workflow §5).
- **Open, non-material item:** the owner recorded minor supporting-document corrections privately for the setters. Any sealed-file edit follows the re-seal procedure.

## Fixed for the study
| Item | State |
| --- | --- |
| Engine | `physlab/` frozen at **`d358de8`** (v1.3 amendment 1: the N-16 aliasing fix). 122 of 122 tests pass. The R2 replay shows no verdict changes, and answers are identical in 100 of 100. |
| Contract | v1.3 addendum (`bec334f`), plus amendment 1 |
| Guide, formats, templates, scripts | Frozen at `76ecd79` (`P1_FREEZE.md`). Gunji reviewed them (`a7de755`), and every condition is met. `scripts/m3`: 298 of 300 LOC. |
| Battery, sealed | I-1 to I-6 (Gunji, `seal/gunji.json`, 30 files); I-7 and I-8 (blind Prat setter session, `seal/prat.json`, 16 files) |
| Up-front second oracles (C-5(b)) | I-3 (`57392b3`) and I-5 (`000d0ae`), computed by fresh Prat-model sessions from the question alone. **Gunji's reconciliation: 17 of 17 slots agree** within 1/5 of the band, the dispositions match, no re-seal. I-3's 3 alternative readings are immaterial. |
| Negative probes | I-1 step 3 (`out_of_scope`) and I-4 step 3 (`underdetermined`), unmarked |
| Pilots | P-1 and P-2 **PASS** (`PILOT_RECORD.md`). The findings are fixed: short-path checkouts, logger examples, no patching, harvest. |
| Short-path smoke check | **PASS:** a Zu session worked in a prepared `C:\z\…` copy and physlab ran **unpatched** |
| Known issues (analyst only) | N-7, N-13, N-14 and N-15 to N-22 (`audit/AUDIT_RESPONSE_PRAT.md` §4). N-16 is fixed in `d358de8`, apart from the disclosed residual blind spots. |

## Decisions recorded for the analyst
1. **No `--rtol` advice in the guide.**
   - **What happened:** the blind setter's re-check on `d358de8` found that I-8 needs `--min-period` **and** a tighter `--rtol`; the guide's `--min-period` advice alone is refused by the ordinary refinement tolerance.
   - **Decision:** I did not add general `--rtol` advice, because the coordinator knew of it only through I-8 (teaching to the test). The flag is in the guide's command table.
   - **Expect:** one to three numerical or grid refusals per I-8 author. Classify them as friction class 4 (numerical/grid).
2. **The steady-state difficulty in I-5 stays out of the guide.**
   - **Gunji's feasibility finding:** `equilibrium` mode on coupled `IdealGasCylinder` loops can hit an OMC dummy-derivative warning that no `start=` value clears, whereas a long `simulate` verifies.
   - **Decision:** only the generic algebraic-loop advice is in the guide. The specific case is an engine finding for the analyst.
3. **The short-path workaround to C-7's isolated checkout.**
   - **Setup:** Zu is dispatched with `isolation: "worktree"`, so it starts in a directory with no escrow, and then works in a short-path worktree that Prat prepares (`C:\z\<ID>`).
   - **Why:** T3's default worktree path is too long for physlab's MSL sandbox.

## Launch plan (once the owner says go; order per v1.3 amendment 2)
1. **Track A:** 8 fresh Zu sessions, one per investigation (I-1 to I-8), each in its own `C:\z\<ID>` copy at the freeze commit.
   - **After each session:** audit, then harvest.
   - **Stop immediately** on an unmistakable Verdict-1 breach (C-4).
2. **Track C:** I-2, I-3 and I-5 in Python/SciPy, by fresh Zu sessions. **This completes Zu's blind authoring.**
3. **Track B:**
   - **Planting:** Zu plants the traps (at least 7, one per class) and assigns the Latin square, with a sealed key.
   - **Review:** 4 fresh review sessions, by Prat (Gunji takes 2 blocks if its quota allows), each validated with `check_review.py`.
4. **Grading:** `grade.py` against the escrow, **only now**. Then Prat does the attribution (C-3), with a Zu spot audit, plus on-demand blind second oracles and the stop rule (C-4).
5. **The Phase 1 report:** Zu leads the scientific interpretation, and Prat leads the telemetry and grading. Then Gate M-next-3a.

## Housekeeping (no effect on the study)
- **To remove later with the junction-safe procedure:** the pilot T3 worktrees (`t3-89c5f00d…` and `t3-b1844c61…`, already harvested), the N-16 prototype worktree `C:\Users\samee\pw`, and the smoke-check T3 worktree `t3-d3c0c745…`.
- **Not touched:** older T3 worktrees from earlier milestones.
