# Contract v1.3 addendum: DRAFT (Prat), for Gunji's review and the owner's freeze

- **Status: draft. Not in force.**
- **Nature:** additive to `docs/m_next_2/CONTRACT.md` (blob `a20640a2…`) and its v1.1 and v1.2 addenda, none of which is edited. It records the M-next-3 decisions the owner approved on 2026-11-30 (`docs/m_next_3/M-NEXT-3_PROPOSAL_FOR_APPROVAL.md`, `22d6cde`).

| # | Item |
| --- | --- |
| **C-1** | **C-09 is deferred.** The fresh blind qualification of C-09 does not run in M-next-3. It becomes Phase 2 option 2C, a redesigned investigation-framed qualification, which runs only if chosen at Gate M-next-3a and then under its own freeze. The E3/E4 human spot-check (`SPOTCHECK_E3_E4.md`) is completed **before M-next-3 study preparation**. |
| **C-2** | **The engine is frozen for Phase 1.** `physlab/**`, including `allowlist.toml` and the pack, stays byte-identical to `9e07d06` from the start of preparation to the Phase 1 report. Problems are logged, not fixed. New Phase 1 material lives outside `physlab/` (`docs/AUTHORING_GUIDE.md`, and `scripts/m3/` at ≤ 300 LOC). |
| **C-3** | **Attribution classes.** A wrong or refused answer is classified as follows. **S:** a model accepted though Verdict 1 should have caught it. **R:** a Track A model that passed Verdict 1 carries an intent defect, and G-review passed it. **X:** a verified, correct model with a wrong author analysis. **D:** a correct disposition. Misses on planted Track B traps are catch-rate data, not class R. |
| **C-4** | **The stop rule.** Any class S result stops the study immediately for a root-cause analysis. **One** class R result is binding at Gate M-next-3a (it blocks 2B and 2C and requires a G-review root-cause analysis); **two or more** halt the study. |
| **C-5** | **Oracles.** Every investigation has one oracle, sealed by SHA-256 before authoring, with tolerance bands and analytical limit checks. In addition: the owner spot-checks 2 investigations; the other model computes up-front second oracles on 2 cases; and the other model computes a blind second oracle on any discrepancy before the result is classified. |
| **C-6** | **Gate M-next-3a.** The pre-registered matrix of proposal §5 (2A to 2D, with the safety row first). **The kernel LOC policy is decided at this gate**; the kernel stays at 3,224 through Phase 1. |
| **C-7** | **Roles and roster** follow `docs/WORKFLOW.md`. Gunji leads the scientific design and intellectual direction. Prat handles engineering, coordination and administration. Only provider instances, models and reasoning settings that the owner has explicitly authorised may run. |
| **C-8** | **Backlog.** N-13 is added: `equations.py:116` records `eval_expr` function and constant names as unresolved variables in `math.json`. It is fixed only in Phase 2. |
