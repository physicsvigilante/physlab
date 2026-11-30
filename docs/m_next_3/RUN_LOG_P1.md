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
