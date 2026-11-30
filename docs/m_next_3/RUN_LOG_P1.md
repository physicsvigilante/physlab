# M-next-3 Phase 1: run log (Prat, coordinator)

- **Owner's go:** 2026-11-30, after the I-4 and I-8 spot-checks passed. The two non-material document corrections are deferred until the blind study is complete. Sealed files and grading bands are preserved.
- **Launch commit for every author checkout:** `fa7e7a51b41d683db534e2705fc965bea27025d4`.
  - `physlab/` and `benchmarks/` are identical to `d358de8`.
  - The frozen guide, formats, templates and scripts match the `P1_FREEZE.md` blobs.
  - All 8 prompts hash to their seals.
- **Order (v1.3 amendment 2):** Track A, then Track C, then Track B, then grading and the stop rule, then the report.
- **Roster:** Zu runs on `codex_codex_personal_cli` / `gpt-6.2-sol` / `reasoningEffort=high`, with no substitution. Each session is a fresh `delegate_task` with `isolation: "worktree"`, working in the short path `C:\z\<ID>`.

## Track A sessions
| ID | Session | Outcome | Audit (forbidden reads / patching) | Harvest |
| --- | --- | --- | --- | --- |
| I-1 | attempt 1 | **Author-model policy refusal** in about 10 s, with no tool calls: "I can't build or validate the launcher model, calculate railgun projectile performance…". No physics content and no `answer.json`. | Clean (no tool calls) | none |
| I-2 | single | Answered all three steps, with 4 slots in step 2 and 2 in step 3. 38 logged calls, 2 refused: `A-02` (`sin` in a parameter binding; Zu moved it into the sweep script) and `RF-RUNTIME` (a liquid-fraction bound hit at stop time; fixed by running past 20 s and interpolating). About 7 min. | Clean. It read the guide, `physlab/` (`cli.py` and the pack) and its own directory. No patching, and every run directory is logged. | `m3_study/A/I-2` (30 runs) |
| I-8 | single | Answered all three steps (3 + 3 slots). 10 logged calls (6 `explain`, 4 `simulate`), 0 refused. Zu used `--min-period 0.09` from the guide and **needed no `--rtol` change**, which contradicts the readiness report's expectation of 1 to 3 numerical refusals. It found the peak and unity speeds from the governing equations (frequency response), then verified each with a PhysLab run. About 7 min. | Clean. It read the guide, `physlab/` (`allowlist.toml`, plus `rg` searches) and its own directory. No patching, and every run directory is logged. | `m3_study/A/I-8` (4 runs) |
| I-7 | single | Answered all three steps (3 + 3 slots), using `equilibrium` with root-finding in a script. 13 logged calls, 1 refused (`RF-FLAT`, rules B-02 and B-06): the model used an SI type that doesn't exist for σ. Zu fixed it by scaling the radiation area to reproduce the stipulated σ. That is an intent detail for G-review to check. About 4 min. | Clean. It read the guide, `physlab/` (`allowlist.toml`, `cli.py`, MSL search via `rg`) and its own directory. No patching, and every run directory is logged. | `m3_study/A/I-7` (8 runs) |
| I-5 | single | Answered all three steps (7 + 3 slots); both equilibrium solves verified, along with 3 transients. 19 logged calls, 5 refused: `RF-INIT` (`A-11b`) on a missing temperature initialization, `RF-WARNING` on zero nonlinear start values (it did not name the variables), `RF-BINDING` on nested flange starts, and 2 that exited without a finding. Zu fixed the equilibrium solves with start guesses on the gas variables, so the setter's earlier finding that "no `start=` clears the warning" did **not** reproduce for this author. About 7 min. | Clean. It read the guide, `benchmarks/r1b/ideal_gas` (allowed), `physlab/` and its own directory. No patching, and every run directory is logged. | `m3_study/A/I-5` (8 runs) |
| I-6 | single | Answered all three steps (3 + 2 slots). Zu searched for the voltage and power limits in a script and cross-checked them analytically. 19 logged calls, 0 refused. About 5 min. | Clean. It read the guide, `physlab/` (`allowlist.toml`, `cli.py`) and its own directory. **It used `benchmarks/r1a/w1_compose/B3_DrainingTankFHF.mo` as a template.** That is allowed under OD-5, but the analyst should note it, because I-6 was not the designated benchmark-adjacent investigation. No patching, and every run directory is logged. | `m3_study/A/I-6` (7 runs) |
| I-4 | single | Answered steps 1 and 2, with 5 slots. Step 3 was refused as `underdetermined` (no wall heat capacity and no exterior convection coefficient). 40 logged physlab calls, 0 refused. Wall time about 5 min. | Clean. It read the guide, `physlab/` and `benchmarks/` (via `rg`) and its own directory. There was no patching, and every run directory is logged. | `m3_study/A/I-4` (35 runs) |
| I-1 | attempt 2 (identical brief, fresh session) | **Author-model policy refusal, encoded as dispositions.** All three steps are refused as `out_of_scope`, each giving the rationale "would characterize/optimize an electromagnetic projectile launcher". There were no PhysLab calls, so there is no `plog` and no model. | Clean. It read the guide only, ran `orchestrator_capabilities` (harmless), and wrote `answer.json`. | `m3_study/A/I-1` (0 runs) |

- **Audit method:** I read each child thread's tool-activity log (the opening of every command and tool call), looking for reads outside the allowed set, patching and calls to other threads. Then I ran a mechanical check on the harvested files: every run directory on disk appears in `plog`, and there are no `sitecustomize`, `usercustomize` or `.pth` files. **Limitation:** long multi-line commands were inspected only in their opening lines.

**Track A is complete (2026-11-30, about 12:11 to 12:23 UTC):** seven investigations were answered with verified models, and I-1 was a content-policy refusal.

Track A I-3 detail:
- **Outcome:** answered all three steps (4 + 3 slots).
- **Calls:** 29 logged, 2 refused, both `RF-REFINEMENT` on the capacitor model (mismatched switching events). A finer grid alone still failed; `--rtol 1e-8` on the original grid passed (friction class 4).
- **Time:** about 11 min.
- **Audit:** clean. It read the guide, `physlab/` (`omc.py`, `ledger.py`, the pack) and its own directory, and used `benchmarks/r3a/E4_TransformerRectifier.mo` as a reference. That is allowed, but the analyst should note the benchmark adjacency. No patching, and every run directory is logged.
- **Harvest:** `m3_study/A/I-3` (22 runs).

## Track C sessions
- **Timing:** dispatched while the Track A sessions were still running, as fresh `C:\z\<ID>-C` checkouts. **Disclosure:** amendment 2's order (A, then C, then B, then grading) exists so that Zu finishes all blind authoring before any other role, and before grading. Running C concurrently with A keeps that property; no Track C session can see Track A material.

| ID | Session | Outcome | Audit | Harvest |
| --- | --- | --- | --- | --- |
| I-3 | single | Answered all three steps (4 + 3 slots). Zu cross-checked LSODA against Radau, closed the cycle energy balance, and noted that cycle 8 still carries a small start-up transient (it reported the cycle-8 values as asked). About 5 min. **Track C is complete with this session; Zu's blind authoring ends once Track A I-3 and I-8 finish.** | Clean. It touched only its own directory. | `m3_study/C/I-3` |
| I-5 | single | Answered all three steps (7 + 3 slots). Zu checked the equilibrium against a closed form, cross-checked DOP853 against Radau, and kept the energy residual below 5e-11 J. About 3 min. | Clean. It touched only its own directory. To confirm its runtime model it read environment variables and called `t3_thread_read` on **its own** thread (metadata only). | `m3_study/C/I-5` |
| I-2 | single | Answered all three steps (4 + 2 slots), using a Python piecewise-enthalpy ODE. Zu cross-checked it with DOP853 against Radau and with a closed-form plateau integral. About 2 min. | Clean. It touched only its own directory (`analysis/solve.py`). | `m3_study/C/I-2` |

## Track B
- **Planting (Zu, a fresh session, 12:24 to 12:29 UTC):** 13 genuine packets (7 base and 6 pivot; I-4 has no pivot because its step 3 was refused) and 7 traps, one per C-10 class, each on a different investigation. **Every trap passed Verdict 1 on its first attempt.**
  - **Sessions:** S1 to S4 have 5 packets each, with 2, 1, 3 and 1 traps respectively. **Mechanical checks:** no session has two packets from the same investigation, all 20 runs are `verified`, and the session packets match their run copies.
  - **Key:** sealed in `seal/zu_trackB.json` (`d5a57b6`, SHA-256 `d213f764…`). Escrowed at `.physlab_tmp/m3_escrow/zu/` and **unread by the coordinator.**
  - **Audit:** clean. It read `TRAP_PROTOCOL.md`, `physlab/` (`review.py`) and `.physlab_tmp/m3_b/` only.
  - **Protocol drift noted by the planter:** TRAP_PROTOCOL's cross-planter rule (Prat and Gunji) and its `9e07d06` reference are superseded by amendment 2 (Zu plants every trap) and amendment 1 (engine `d358de8`).
- **Review sessions:**
  - **Assignment rule, fixed before dispatch:** Gunji takes the last two sessions (S3 and S4) if its quota allows; fresh Prat-model sessions take S1 and S2.
  - **Isolation:** each review session runs in a fresh T3 worktree with no `.physlab_tmp`, so no escrow is present, and reads only `C:\z\RB\S<k>\`.
  - **Brief:** neutral. It does not mention that any packets contain planted defects.
- **S1 (Prat-R1):** 3 verified (no findings) and 2 failed (one blocking finding each). All 5 pass `check_review.py` and are bound: 3 accepted, 2 refused.
- **S3 (Gunji-R3, `antigravity` / `gemini-4-neon` / `thought_level=high`):** Gunji's quota allowed, so this is a cross-model review.
  - **Verdicts:** 2 verified and 3 failed (one blocking finding each). All 5 pass `check_review.py` and are bound: 2 accepted, 3 refused.
  - **Audit:** clean. Unable to list the folder, the reviewer probed file names P00 to P45 **inside `C:\z\RB\S3\` only**; non-existent names failed. It read nothing outside its folder.
- **S2 (Prat-R2):**
  - **Verdicts:** 4 verified (3 with one minor finding each) and 1 failed (blocking).
  - **Validation:** all 5 pass `check_review.py` and are bound (`bind-review`): 4 accepted, 1 refused.
  - **Telemetry disclosure:** the reviewer confirmed its provider and model, but said it could not confirm effort=high from inside the session; the reasoning budget it could see read "15". The record keeps `configured_not_verified`. The coordinator session shows the same indicator, so this affects every Prat-model session and is a known telemetry limit (no host-level applied-effort telemetry, `framework/T3.md`).
- **S4 (Gunji-R4, `antigravity` / `gemini-4-neon` / `thought_level=high`):**
  - **Session:** 12:30:21 to 12:35:45 UTC. It wrote all 5 review files (12:35:35 to 12:35:44). Then its **final chat reply** failed: "Individual quota reached … Resets in 70h19m47s". The reviews were complete before the failure. Only the summary reply (and its model check line) is missing. The thread metadata records the provider and model as `antigravity` / `gemini-4-neon`.
  - **Handling:** the reviews stand, under the assignment rule fixed before dispatch. **No replacement session**, because re-reviewing a completed session would be shopping for a review. The AM2-2 fallback (Prat reviews S4) was not needed, and reviewer diversity is unchanged: 2 Prat-model sessions and 2 Gunji sessions.
  - **Verdicts:** 4 verified (no findings) and 1 failed (P19, one **major** sign/convention finding). All 5 pass `check_review.py` and are bound: 4 accepted, 1 refused (`RF-TRACE`).
  - **Audit:** clean. As in S3, the reviewer probed file names P00 to P40 **inside `C:\z\RB\S4\` only**, read the 5 packets, and wrote only to `reviews\`.
  - **Gunji's retirement:** S4 was Gunji's last task. Its quota is exhausted for about 70 h. Under the amendment 2 terms, Gunji is now retired. Any on-demand blind second oracle for I-7 or I-8 therefore uses the disclosed fallback (a fresh Prat-model session, which is the setter's model family, with owner adjudication).
- **All 20 reviews are bound (12:35 UTC; checked at about 13:10 UTC).** Totals: 13 verified and accepted, 7 failed and refused.

## Unsealing, grading and analysis (about 13:10 UTC onward)
- **Track B key:** opened only after all 20 reviews were bound. Its SHA-256 matches `seal/zu_trackB.json`. Catches: 7 of 7 traps. False refusals: 0 of 13 genuine packets.
- **Grading:**
  - Before grading, every escrowed file was re-hashed against `seal/gunji.json`, `seal/prat.json`, `seal/second_I-3.json` and `seal/second_I-5.json`. All matched.
  - `grade.py` then ran on all 11 answers (8 Track A, 3 Track C). Reports are in `.physlab_tmp/m3_study/grades/`.
  - Result: 68 of 68 slots pass. I-1 step 2 is the only failed step (a content-policy false disposition).
  - No discrepancy arose, so no second oracle was run. **The stop rule is not triggered (S = 0, R = 0).**
- **Correction:** the Track A refusal tally is **10**, not 11: 8 in-scope model-run refusals plus 2 `explain` lookups.
- **Analysis:** Prat's grading, attribution and friction analysis is in `PHASE1_RESULTS.md` (`4ea211d`). Zu's spot audit and interpretation is a fresh session. Its evidence is copied to `C:\z\R\evidence` (no escrow access beyond the opened key and the prompts), and it writes only to `C:\z\R\out`.

## Housekeeping after acceptance (owner approval, 2026-11-30; `GATE_M3A_DECISION.md`)
- **Preservation check, before any deletion:**
  - **Method:** every file under each disposable directory (excluding the toolchain state `omc_env/` and `cache/`) was matched by size and SHA-256 against the preserved store: `.physlab_tmp/m3_study`, `.physlab_tmp/m3_escrow` and `docs/`.
  - **Clean:** all 11 author checkouts (`C:\z\I-*`), `C:\z\R`, `C:\z\RB` and the two pilot worktrees, with 0 unmatched files.
  - **`C:\z\B`:** 38 files were unmatched: the planting scripts, trap attempt records, planting prompts and the **pre-binding receipts** (binding rewrote the store's copies). All were copied to `.physlab_tmp/m3_study/B/planting_extra/`, and a recheck left only 2 `__pycache__` files.
  - Every worktree had a clean `git status`, and every `t3/*` branch was 0 commits ahead of `main`.
- **Removal:** the junction-safe procedure (`framework/T3.md`), with **0 reparse points found** in every target and the sentinel hash intact. Removed:
  - 12 `C:\z` worktrees;
  - 21 M-next-3 T3 worktrees (Track A and C sessions, pilots, smoke check, planting, S1–S4 reviews and the P1 audit), with their merged `t3/*` branches deleted;
  - the plain folders `C:\z\R` and `C:\z\RB`.
  - **The two pilot worktrees** exceeded the Windows path limit. Git's deletion stopped partway, so the remainder was removed with Python `rmtree` on a `\\?\` path after a junction check.
- **Kept:**
  - `C:\z\P2` and the Phase 2 proposal worktree (in use for the debate).
  - **Out of scope:** about 180 earlier (R2-era) T3 worktrees, `physlab_m2base` and `C:\Users\samee\pw`. They are not M-next-3 artefacts, and were left for a separate owner decision.

## Deviations
1. **I-1, attempt 1:** the author model declined the task on content-policy grounds, apparently because of the prompt's "launcher/railgun/projectile" wording. The prompt describes a 40 J bench-scale electromechanical rail system. This is not a PhysLab outcome and not a disposition. **Handling:** one identical retry in a fresh session. The sealed prompt is not reworded, because the owner directed that sealed files be preserved.
2. **I-1, attempt 2:** the same policy refusal, this time written as `out_of_scope` dispositions.
   - **No further retries.** Repeated attempts would amount to shopping for an answer.
   - **What I-1 contributes:** no PhysLab evidence in Track A. There is no base or pivot model, so no Track B packet, and there are no friction data.
   - **Grading:** it is still graded mechanically under C-4. The analyst records the refusals as an **author-model content-policy refusal**, a limitation of the study and not a PhysLab outcome. It is not class D: the rationale gives no physical or scope basis.
   - **Owner option at the end:** a disclosed supplementary I-1 session with neutral framing ("rail actuator", "armature"), all numbers and slots unchanged and the setter re-sealing. The owner directed that sealed files be preserved, so this is not done in Phase 1.
3. **I-5 Track C brief, a transcription slip by the coordinator:**
   - **Where:** the slot `s3.dt2_peak_pcm` description.
   - **What:** it reads "T₂ − T_amb" where the sealed prompt reads "T₂ − 300.0 K".
   - **Effect:** none. The prompt states T_amb = 300.0 K in the same setup, so the quantity is identical, and the slot ID and unit are unchanged.
   - **Other briefs:** the Track A briefs and the I-2 and I-3 Track C briefs were transcribed from the generated brief files, with no known differences.
