# v1.3 amendment 1: Phase 1 engine freeze moved to `d358de8` (N-16)

- **Status: in force.** The owner approved it on 2026-11-30.
- **Nature:** additive to the frozen `CONTRACT_v1.3_ADDENDUM.md`. It amends **C-2** and **C-6** only.

| # | Item |
| --- | --- |
| **AM1-1** | **The Phase 1 engine freeze is `d358de8`** (formerly `9e07d06`). `physlab/**` stays byte-identical to `d358de8` from now through the Phase 1 report. Every other C-2 rule is unchanged. |
| **AM1-2** | **What `d358de8` changes:** the N-16 aliasing fix (`docs/m_next_3/audit/N16_ENGINE_FIX_PROPOSAL.md`). It closes the output-grid aliasing silent wrong acceptance found by the external audit (F-04), including the storage-containing case the owner raised. Prat and Gunji converged on the design; Gunji's code review gave APPROVE with changes (`121080d`), and every change was applied. Regression tests: `tests/test_n16_resolution.py`. |
| **AM1-3** | **Requalification at `d358de8`** (`docs/m_next_3/audit/n16_requal/main/`): **122 of 122 tests pass**, across all ten suites. **The R2 replay against `gateb`** gives 0 new refusals and 0 new accepts, with **answers identical in 100 of 100**. The 95 models that differ do so only in base-grid ledger leaves, as expected. |
| **AM1-4** | **Kernel:** 3,240 LOC, a one-off owner allowance over the 3,225 ceiling. Otherwise the LOC policy stays deferred to Gate M-next-3a (C-6). |
| **AM1-5** | **Sealed oracles are unaffected,** because they are independent of physlab. The setters' feasibility notes describe the old engine and are re-checked during the pilots. The known-issues register (`audit/AUDIT_RESPONSE_PRAT.md` §4) now records **N-16 as fixed**, apart from the residual blind spots in the proposal's §4. |
