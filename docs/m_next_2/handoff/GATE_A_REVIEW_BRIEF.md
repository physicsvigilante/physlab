# Handoff brief: independent Gate-A exact-commit review (M-next-2 Slice A)

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as non-author, cross-model, fresh-context reviewer under contract C-07 item 9 and Framework v0.2.
**Initiated by:** the owner, in a new T3 thread (human-directed workflow, `docs/m_next_2/WORKFLOW.md`). No agent dispatches this task.
**Prepared by:** Opus (implementation owner). This brief is self-contained: do not rely on any conversation history.

## 1. Target
- **Repository:** `C:\Users\samee\Documents\physlab` (`origin` = `github.com/physicsvigilante/physlab`, branch `main`).
- **Exact commit under review:** `GATE_A_HEAD` = the commit named in the owner's prompt. Run `git rev-parse HEAD` first and stop if it differs. Review that exact tree.
- **Diff base:** `baabf05` (owner freeze record, packet rev 12; physlab code identical to the R2-frozen `b32b5c2`). Use `git diff baabf05 GATE_A_HEAD`.

## 2. Independence, disclosure and isolation
- You co-designed and reviewed the frozen contract. **State this prior endorsement at the top of your review**, and base approval only on discriminating executable witnesses (Framework v0.2 `REVIEW-RECOVERY.md` §1).
- **You may read:**
  - the frozen contract `docs/m_next_2/CONTRACT.md` (blob `a20640a2`);
  - `docs/m_next_2/CONTRACT_v1.1_ADDENDUM.md`, `docs/m_next_2/GATE_A_REPORT.md` and `docs/m_next_2/WORKFLOW.md`;
  - `packets/milestone-packet.md`;
  - all code, tests and scripts in the repository, plus the evidence under `docs/m_next_2/gate_a/`;
  - MSL 4.1.0 sources under `.physlab_tmp/omc_env/roam/.openmodelica/libraries/MSL-4.1.0/`.
- **You must not:**
  - read any Opus conversation or thread;
  - modify `physlab/**`, `tests/**`, `r2/**`, `benchmarks/**`, `scripts/**` or `docs/m_next_2/*.md` (other than your own return file);
  - write anything to `.physlab_tmp/r2_escrow/`, `docs/r2_evaluation_report.md`, `docs/post_r2/` or `docs/m_next_1/`;
  - touch any protected repository: `multiphysics`, `sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `C:\Users\samee\multiagent`, `C:\Users\samee\multiphysics-snapshots`.
- **Slice B has not started.** Do not write the R3a oracles or traps (`benchmarks/r3a/oracles/**`, `tests/r3a_oracles/**`) in this task. The owner starts that work separately after Gate A.
- If you cannot comply with any of the above, report that instead of proceeding.

## 3. What to verify (C-07 Gate A items 1–8, plus the addendum)
For each item, re-run the witness yourself. At least once per area, try to make it fail with a minimal mutation of the code or data in a scratch copy, which proves the witness discriminates.

| Item | Claim | How to check |
| --- | --- | --- |
| 1 | R1 regression passes; only the listed R1 test edits exist | `git diff baabf05 GATE_A_HEAD -- tests/test_lint_and_registry.py tests/test_r1a_qualification.py tests/test_r1b1_phase_change.py tests/test_r1b2_ideal_gas.py`. Every hunk must be one of: comparator `profile=` (RC-4c), schema /2, `test_r1b1:86` (RC-3), `test_lint_and_registry:534-540` with the line-19 import, `test_r1a:460-461` (RC-v1-1), `test_lint_and_registry:529`, `test_lint_and_registry:789-791`, or addendum **A-1** (`test_r1b1:186-190`). Then run the four R1 suites. |
| 2 | Mutant battery: 41 of 42 caught deterministically (new M4-6 included), M6-1 as the Verdict-2 witness, 10 of 10 controls pass | `tests/test_r2_mutants.py` under the **simheat-use** interpreter (addendum A-5), and the M3-5/M4-6/M6-2/M6-4 rule attributions in `tests/test_m2_foundations.py` |
| 3 | Track-1 R2 replay: identical ledgers and observables (≤ 1e-12 relative) on every passing archived model except `T3/rev/rep2/att1`; that model is the only new refusal (`A-13b`); 0 false positives; F3/rev att1 and att2 expose `+donor.f` and `−donor.f` | `docs/m_next_2/gate_a/replay_diff_base_vs_head.json`, `ledger_identity.json`. Re-run with `scripts/m2_replay.py run <tag>` then `diff base <tag>`, about 10 minutes |
| 4 | P0 witnesses: `lambda`; `--allow-pack` in all commands; nested-pack cache invalidation; BOM; `unit=` rules; `--override` on a `unit=` parameter; StopTime cases; `explain` | `tests/test_m2_foundations.py` (`StaticWitnesses`, `test_p0_*`, `test_cache_*`) |
| 5 | Compile-once: bit-identical (max \|Δ\| = 0.0) for base, refined, changeable override, nonzero→zero override, equilibrium, `--stop-time`, TerminateSimulation and phase-change event shift; structural override uses the cold rebuild; a read-back mismatch gives RF-TOOLCHAIN; a corrupt bundle gives RF-TOOLCHAIN; a publish race recovers; B-04 on the echo with waivers and multi-parameter bounds; OMC wall time cut ≥ 60% at P = 1 | `test_bit_identity_*`, `test_receipt_paths_*`, `test_cache_integrity_*`, `test_b04_*`; `docs/m_next_2/gate_a/speed_compare_old_vs_new.json` (`scripts/m2_speed.py`; the "old" half was run from a frozen `baabf05` worktree) |
| 6 | `DATUM-REF` galvanic islands with `port_groups`; Wave 1 unchanged | `test_datum_ref_galvanic_islands`, plus the replay (no new RF-DATUM) |
| 7 | G-eq: schema-valid `physlab-math/1` on X1/rev, F3/rev att1 and att2, X4/rev, F4/base and every R1 benchmark; consistent with the native XML; X4 complete; provenance invariants hold; the schema guard refuses mutated or truncated XML and JSON; `equations --override` values equal a cold rebuild's | `GeqAndReviewWitnesses` |
| 8 | G-review: M6-1 `failed` gives RF-TRACE; a tampered `math_sha256` gives RF-TOOLCHAIN; no review leaves R1 behaviour unchanged; `--require-review` gates acceptance; the kernel never imports `physlab.review` | `test_g_review_binding`, `test_kernel_never_imports_review` |
| A-1..A-7 | Contract v1.1 addendum | Accept, reject or amend each item with reasons. **A-4 (LOC ceiling) is the owner's decision**; give your technical view and any concrete simplification candidates |

Also check C-02/C-03/C-04 clause by clause against the code (`physlab/*.py`, `physlab/allowlist.toml`, `physlab/comparator.toml`, the pack). Look in particular for:
- domain-specific class names in Slice A Python (C-02.3);
- unknown-role fail-closed behaviour;
- the closed `origin` enum and `llm_derived` never emitted;
- the receipt `physlab-receipt/2` keys, with `effective_sha256` always present;
- cache publish and validation semantics on Windows;
- the 17-level precedence (C-06).

## 4. Environment and commands
- **physlab and R1 suites:**
  ```
  C:\Users\samee\miniconda3\python.exe -m unittest tests.test_lint_and_registry tests.test_r1a_qualification tests.test_r1b1_phase_change tests.test_r1b2_ideal_gas tests.test_m2_foundations -v
  ```
- **Mutants and R2 harness:**
  ```
  C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m unittest tests.test_r2_mutants -v
  ```
- **Replay:**
  ```
  C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py run neon_head
  C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py diff base neon_head
  ```
  The baseline is `.physlab_tmp/m_next_2/gate_a/replay_base.json`, also committed under `docs/m_next_2/gate_a/`.
- **Ledger identity** on recorded old-pipeline inputs (pickles under `.physlab_tmp/m_next_2/ledger_dump/`):
  ```
  C:\Users\samee\miniconda3\python.exe scripts/m2_ledger_identity.py check
  ```
- OMC 1.27.1 (pinned SHA-256 `461af7f3…`) and MSL 4.1.0 run fully offline inside `.physlab_tmp/`. The bundle cache is `.physlab_tmp/cache/`. To test cold-cache behaviour, patch `physlab.omc.CACHE_ROOT` to a scratch directory rather than deleting the shared cache.
- Scratch work goes only under `.physlab_tmp/m_next_2/neon_gate_a/`.

## 5. Return
- Write `docs/m_next_2/handoff/GATE_A_REVIEW_NEON.md`. It must contain:
  - the prior-endorsement disclosure;
  - the exact commit reviewed;
  - the commands you ran and their results;
  - per-item findings (items 1–8 and A-1 to A-7), each with severity `blocking`, `required` or `advisory`, file and line, and a failure scenario;
  - the discriminating mutations you tried;
  - an overall verdict: **PASS**, **PASS-WITH-REQUIRED-CHANGES** or **FAIL**.
- Commit **only** that file, with message `Gate A review (Neon) of <SHA>`. **Do not push.** Do not change any other file. Then stop. The owner decides the next step.
