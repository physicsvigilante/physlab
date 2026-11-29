# Handoff brief: Neon targeted re-review of the Gate-A fixes (M-next-2 Slice A)

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`). You act as the non-author, fresh-context, cross-model reviewer under contract C-07 item 9 and Framework v0.2.
**Initiated by:** the owner, in a new T3 thread (human-directed workflow, `docs/m_next_2/WORKFLOW.md`).
**Prepared by:** Opus. The brief is self-contained and does not rely on conversation history.

## 1. Target and scope
- **Commit to review:** `REREVIEW_HEAD`, the SHA named in the owner's prompt. Check `git rev-parse HEAD` first; if it differs, stop.
- **Previous reviewed head:** `8a05a63`. Your review is `docs/m_next_2/handoff/GATE_A_REVIEW_NEON.md`, at `bea8206c`.
- **The delta to review:** `git diff bea8206c REREVIEW_HEAD`.
- **This is a targeted re-review.** Re-verify that every finding you raised is resolved, and that the changes break nothing in Gate A items 1–8. A full re-review of unchanged code is not required.
- **The owner decided A-4:** the M-next-2 kernel ceiling is **3,200 LOC**, and the **Slice B target stays strictly 0 Python LOC**. Do not re-litigate the ceiling. Verify the count.

## 2. Independence and isolation
These rules are unchanged from the first Gate-A brief.
- **Disclose prior endorsement** of the contract and of your own first-round review.
- **You may read:** `docs/m_next_2/handoff/GATE_A_RESPONSE_OPUS.md` (Opus's point-by-point response), the amended `docs/m_next_2/CONTRACT_v1.1_ADDENDUM.md`, `docs/m_next_2/GATE_A_REPORT.md` (see its "Post-review regression" section), the code and tests, and `docs/m_next_2/gate_a/`.
- **You must not:**
  - read any Opus conversation;
  - modify product code, tests, scripts or docs other than your return file;
  - start Slice B, including its oracles and traps;
  - touch `.physlab_tmp/r2_escrow/` or any protected repository.
- Scratch work goes under `.physlab_tmp/m_next_2/neon_gate_a_rereview/`.

## 3. What to verify
| Item | Opus's claim | Suggested discriminating check |
| --- | --- | --- |
| F-1 | `LintReport.refusal` follows the C-06 precedence (`registry.PRECEDENCE`, levels 1–16; ties keep rule order) | Your PrecA1 and PrecA2 models, plus a Layer-B mixed case if you can construct one; `test_f1_c06_precedence_not_rule_order` |
| F-2 | DATUM-REF islands are built per connector family, for both default and explicit `port_groups` | Your `MultiFamDatum` probe; `test_f2_datum_ref_islands_per_connector_family` |
| F-3 | `_info.json` and `_init.xml` type and parse failures give `CacheError` (RF-TOOLCHAIN) through `omc.init_variables` | `"equations": null`, a truncated `_init.xml`, and `physlab equations` on a corrupted copy; `test_f3_f7e_*` |
| F-4 | `equations` shares custody, authored and effective G-lint, structural rebuild and B-04 on the echo with verified runs; `provenance.effective_sha256` is always present | Your three cases; `test_f4_*` |
| F-5 | `simulate`/`equilibrium --work-dir` print `run_dir`, which is not in `receipt.json`; the CLI review round trip works; a work directory outside the sandbox gives RF-TOOLCHAIN with `run_dir: null` | `test_f5_*`, or run the CLI yourself |
| A-6 | The amended text is factually right: B1 `cond.G` has no `start` in `_init.xml` but is in the echo; plus the `T.start`, multi-parameter-key and array-port notes | Re-run your `probe_mutations*.py`, and the probe `.physlab_tmp/m_next_2/opus_rereview/probe_neon_claims.py` |
| F-7a/b/c/e | Fixed as described | the matching `ReviewFollowUp*` tests |
| F-7d | **Opus disagrees.** An array port on a `reference_required` connector fails *closed* (false RF-DATUM), so it is recorded as a limitation, not changed | `GATE_A_RESPONSE_OPUS.md` §2 item 2. Accept, or show a fail-*open* case. |
| S-1, S-2, S-3 | Applied (`ledger._groups` shared by `rule_reference` and `_connection_sets`; `receipt._extras`, `_author` and `_echo_bounds`; `omc.init_variables`) | Read for correctness and regressions |
| A-8, A-9 | New addendum clarifications arising from F-4 and F-5 | Accept, reject or amend |
| Gate A items 1–8 | Unchanged results: R1 suites, 41/41 mutants and 10/10 controls, replay 95/95 identical with T3 as the only new refusal, 200/200 ledger identity, bit-identity, G-eq and G-review | `GATE_A_REPORT.md`, "Post-review regression"; re-run anything you doubt |
| LOC | Kernel 3,193 ≤ 3,200 (raw `wc -l`, excluding `review.py`) | Count it yourself |

## 4. Commands
These are the same as the first-round brief.
```
C:\Users\samee\miniconda3\python.exe -m unittest tests.test_lint_and_registry tests.test_r1a_qualification tests.test_r1b1_phase_change tests.test_r1b2_ideal_gas tests.test_m2_foundations -v
C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m unittest tests.test_r2_mutants -v
C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py run neon_rr && C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py diff base neon_rr
C:\Users\samee\miniconda3\python.exe scripts/m2_ledger_identity.py check
```

## 5. Return
- Write `docs/m_next_2/handoff/GATE_A_REREVIEW_NEON.md`. It must contain:
  - the prior-endorsement disclosure;
  - the exact commit reviewed;
  - the commands and their results;
  - a closure status for each of F-1 to F-7, A-6, A-8, A-9 and S-1 to S-3;
  - any new findings, with severity, file and line, and a failure scenario;
  - a final verdict: **PASS** (Gate A item 9 satisfied), **PASS-WITH-REQUIRED-CHANGES** or **FAIL**.
- Commit **only** that file, with message `Gate A targeted re-review (Neon) of <SHA>`. **Do not push.** Then stop. The owner decides whether Slice B starts.
