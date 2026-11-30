# M-next-2 milestone closure record (CLOSED: accepted by the owner on 2026-11-30)

- **Contract:** `CONTRACT.md` (frozen v1, blob `a20640a2…`), with the additive addenda `CONTRACT_v1.1_ADDENDUM.md` (A-1 to A-9) and `CONTRACT_v1.2_ADDENDUM.md` (B-1 to B-9, N-5 to N-8).
- **Workflow:** human-directed (`WORKFLOW.md`). Every task was started by the owner, and agents exchanged files only.
- **Status: CLOSED.** The owner accepted closure on 2026-11-30 **with all disclosed limitations** (§3).
  - **Carried forward:** the E3/E4 human spot-check (`SPOTCHECK_E3_E4.md`) is an **entry condition for fresh blind qualification (C-09)**.
  - **Fresh blind qualification has not started,** and needs a separate authorization.

## 1. What was delivered
| Stage | Head | Result | Review (actual model) |
| --- | --- | --- | --- |
| **Slice A** (foundations) and **Gate A** | `28cdad1` | **PASSED.** Compile-once bundle cache; P0 fixes; a role and connector ledger (no class names in Python); DATUM-REF; G-eq `physlab-math/1`; receipt `/2`; G-review binding. Kernel 3,193 against an owner ceiling of 3,200 (A-4). | Neon (`gemini-4-neon`): review `bea8206` and re-review `8b6ac67`, **PASS** |
| **Slice B** (R3a: Electrical.Analog, TranslationalEMF, BooleanStep) and **Gate B** | `63617aa` | **PASSED. The C-05 zero-Python hypothesis is CONFIRMED:** no `physlab/*.py` change between `28cdad1` and `63617aa`.<br>• 17 wave-2 rows (TOML only).<br>• 9 benchmark cases match Neon's independent oracles (written before implementation, SHA-256-committed, implemented blind) within `a_z + 2e-4·S_z`; the worst is 0.78% of its limit.<br>• All 11 traps refuse as specified, and the EMF sign chain is exposed in `physlab-math/1`. | Fresh-context **Claude Opus 5.5** in the Neon role, `ee7630f`: **PASS with advisories**. It counted **only under the one-time owner waiver B-8** (§3). |
| **Close-out** (after Gate B) | `d309ae9` | N-1, N-2, N-3, N-5, N-6 (diode-chatter event episodes, tightened after CA-1), port-group `A-10b`, the CA-2 and CA-3 registry guards, and the E3/E4 spot-check aid. **Kernel 3,224** against an owner ceiling of 3,225 (B-9). | Neon (`gemini-4-neon`, model-checked): review `0ccf425` and targeted re-review `2ca7504`, **PASS with advisories** |

**Final regression at `d309ae9`:** 115/115 tests. The R2 archive replay (100 models) gives the same verdicts as at Gate B, and the 95 verified models are bit-identical. The pack is 79 of 300. Protected repositories, the R2 escrow and frozen paths were checked unchanged at every gate.

## 2. Final review's findings (re-review `2ca7504`), evaluated by Opus
| Item | Neon | Opus's evaluation | Disposition |
| --- | --- | --- | --- |
| RR-1 | The N-6 window uses the run-level scale `10·rtol·duration` (capped at one base step). On long runs it can exceed the per-span timing tolerance of very short spans. Synthetic 100 s probes show missing, shifted or pulse events closer than 1 ms being accepted. | **Valid, but bounded.** Merging happens only for events closer than `min(base step, 10·rtol·T)`. On long spans the per-span tolerance is already of that order (`10·rtol·span`). Signal comparisons at base samples, and G-ledger closure, still apply. E4's chatter margin is 4.7×, and on short runs the gate fails closed. No shipped or replayed case is affected. | **Recorded as N-7 for future work:** a per-span merge window. Not extending M-next-2. |
| RR-2 | The CA-2 guard binds every name to 1.0, so: (a) the loader rejects Modelica `<>` while the guard accepts it; (b) Layer-B `resolved_bounds` does not apply Layer A's `<>`, `true`/`false` or `Modelica.Math` translation; (c) a dotted enum comparison passes the guard; (d) there are minor fail-closed quirks. | **Valid as guard-fidelity notes.** No shipped rule uses these forms. **(a) is fail-closed:** a `<>` rule is refused at load with a clear error. It also corrects my `CLOSEOUT_REPORT.md` §6.1, which said the guard "accepts `<>`" without adding that the loader refuses it. **(b) would be a B-04-only fail-open** if a future bound used those spellings. | **Recorded as N-8 for future work:** one shared Modelica-to-Python rule translation for Layer A and B-04, and enum paths excluded from the guard. |
| Nit | The `port_groups` guard checks only the teach profile. | Valid. No comparator row has `port_groups`. | Recorded in N-8 |

**Neon's acceptance:** the CA-1 to CA-3 closures are complete for M-next-2.

## 3. Disclosed limitations carried forward
1. **The Gate-B waiver (B-8).** The Gate-B exact-commit review was same-model (Claude Opus 5.5).
   - (i) The two sessions may share blind spots.
   - (ii) An error in `SPEC.md`'s physics would be reproduced by both the oracle and the implementation.
   - (iii) Neon's comparator and its D-1 fix have had no cross-model review. The non-author review on record is Opus's, plus closed forms for 5 of 9 cases.
   - (iv) It sets no precedent.

   **The cross-model policy is unchanged** (`WORKFLOW.md`). Every later review in this milestone was cross-model and model-checked.
2. **The registry is developer data.** N-5's load check is a syntax screen. Full Layer-A fidelity is enforced by test guards (CA-2), so a registry change must pass the suite before it can be relied on.
3. **N-6 design.** A chatter episode is paired at its *end*. A real jump at an episode's first event is refused, which is fail-closed. The merge window is limited by RR-1 / N-7.

## 4. Carried forward: entry condition for C-09
- **The E3/E4 human spot-check** (`SPOTCHECK_E3_E4.md`). It is the only check aimed at limitation 3.1 (ii): an error in `SPEC.md`'s physics, shared by the oracle and the implementation. **It must be completed and recorded before fresh blind qualification starts** (owner decision, 2026-11-30).

## 5. Backlog for future milestones (recorded, not scheduled)
| ID | Item | Kind |
| --- | --- | --- |
| N-7 | A per-span merge window for refinement event episodes (RR-1) | kernel |
| N-8 | A shared rule-spelling translation for Layer A and B-04; enum paths excluded from the guard; `port_groups` guard extended to the comparator profile (RR-2 and nit) | kernel and tests |
| N-9 | `extract_equations` should remove its `equations-*` folder (about 70 KB per call; 592 found) | kernel, +2 LOC |
| N-10 | Test and replay hygiene. **Done at closure (owner-approved):** the R1 suites remove their run root only after a fully passing class (`tests/_runroot.py`), and keep it on any failure or with `PHYSLAB_KEEP_TEST_RUNS=1`. `m2_replay.py --drop-work` keeps only non-verified cases' run directories. | tests and scripts (closed) |
| N-11 | Clean-checkout wording: a short clone path (MAX_PATH), and explicit corpus and escrow roots (Gate-B review AD-7 and AD-8) | docs |
| N-12 | IdealTransformer `Lm1` friction. It is inert, but must be authored (B-3). A future MSL or registry revision could drop it. | data |
| F-7d | Gate A: a documented fail-closed limitation | note |

## 6. Storage cleanup (executed 2026-11-30)
**Approval:** the owner approved manifest **R** (`1852aa854c6c03b0c5d7cdc2a95439578e90bf707b3c96f431010170be87e03b`), subject to final verification of the deletion list, protected evidence and path safety, and to preserving historical R2 records and evidence from failed runs.

**Final verification found two things in R to keep:**
- 48 entries last modified **before M-next-2 began** (`baabf05`, 2026-11-29 16:08:58). These are R1/R2-era run roots and R2 harness scratch from 2026-11-28, some predating the R2 freeze. They count as historical records.
- The two Opus probe directories holding the **refused runs** cited as evidence for B-4, AD-1 and N-6 (`opus_r3a_probe`, `opus_r3a_blind`).

**What was applied:** a **strict subset R′** of R (`docs/m_next_2/cleanup/manifest_20261130_010502_subset.json`, SHA-256 `7891329524a0a177a70c3c60269469f122a4b3a492c4e0422e6d774fa90df02c`; its parent and hash are recorded inside it and re-verified at apply).
- **Deleted:** 725 paths, **27.25 GiB**.
- **Kept from R:** 52 entries, 4.13 GiB (the 48 historical, the 2 cited probe directories, and 2 small others).

**Safety checks, all passed:**
- every path is inside the sandbox;
- there are 0 symlinks or junctions;
- nothing overlaps the protected set;
- no R2-era names are in the deletion set;
- nothing changed after the plan.

**Evidence preserved before any deletion:**
- The receipts, logs and reports (under 5 MB each) of every deleted run were zipped: `.physlab_tmp/cleanup/preserved_text_manifest_20261130_010502_subset.zip` (6,070 files, 30.9 MiB, SHA-256 `9402729c5d7bd1a77d9ef15f8f8d83a2f3886cae7e0837090873bae5cb5ed847`).
- Neon's Gate-B kernel-mutation diff from `ngm` is preserved as well (`docs/m_next_2/cleanup/ngm_gate_b_kernel_mutation.diff`).

**Clones and reproduction:** the review docs cite Neon's clean clones (`ngb`, `ncr`, `nrr`, `ngm`). Those clones were removed. To reproduce, make a fresh short-path `git clone` at the cited commit. Neon's scratch logs under `.physlab_tmp/m_next_2/neon_*` are kept.

**Incident (handled):** the first pass stopped on read-only git object files inside `ncr`. `scripts/tmp_cleanup.py` gained a per-file clear-and-retry for those files, and a resume that reuses the archive written before the first deletion. The resumed apply covered exactly the same approved subset.

**Result:** `.physlab_tmp` went from **39.02 GiB to 11.79 GiB** (12.14 GiB after the closure regression).
- **Kept intact:** the R2 escrow, `r2_runs`, `omc_env`, `m_next_1`, `post_r2`, `lint`, every `replay_*.json`, `ledger_dump` and all reviewer evidence.
- **R2-era runs from 28 Nov** (`r2-setter-qual-*`, `r2-prefreeze-*`, `r2-x3-*`) were never listed.

**Closure regression** (`closure/tests/`), run after the cleanup and the N-10 changes:
- **116/116 tests**, including the new `RunRootHygiene` witness.
- **The run-root count is unchanged** (14 before, 14 after), so passing suites no longer leave roots.
- **R2 replay `closure --drop-work` against `gateb`:** 100/100 identical, with 95 verified models bit-identical. Its work directory is 32 MB (5 non-verified cases kept), against about 1 GiB before.

## 7. Recommended next direction (Opus)
**My recommendation: M-next-3, "investigation-first", with no growth in the kernel.** It would run in three steps.

1. **Entry condition, then C-09 on the current scope.**
   - **First** the owner's E3/E4 spot-check.
   - **Then** the contract's fresh blind qualification. Its families should be framed as *practical investigations* rather than single-number benchmarks: a design question, a parameter study, or an energy-partition or sign-convention question.
     - Examples: "which load resistance maximizes the rail-gun's kinetic share?"; "how long until the PCM is fully molten, as a function of slope?"; "how does diode leakage change rectified power?"
   - **Why:** this measures what matters, namely whether an author can go from a physics question to a verified, convention-explicit answer by native Modelica composition. It uses only what already exists (Wave 1 plus R3a), and its failures tell us where to invest. The investigation framing also exercises the existing `--override` path and compile-once caching, which is cheap.
2. **Then R3b** (`Mechanics.Rotational` plus rotational `EMF`, with the `Rotational.Flange` connector already seeded inactive) **as a data-only wave.** The zero-Python hypothesis gets the same falsification test, and the same blind-oracle protocol is used.
   - **Why:** DC-motor spin-up, regenerative braking and flywheel storage are classic electro-mechanical investigations that compose naturally with R3a. R3a showed that a well-factored registry can absorb a domain without code.
3. **Simplicity as a constraint, not a task.** Hold the kernel at or below 3,225. Fund any backlog item that needs code (N-7, N-8, N-9) by an equal simplification elsewhere, never by a new ceiling. Prefer test guards for developer-authored registry data, as CA-2 and CA-3 did.

**Not recommended next:**
- more R3a-style breadth before qualification data exists;
- any kernel work beyond the recorded backlog.

## 8. Addendum: carried-forward spot-check completed (2026-11-30)
The E3/E4 spot-check (§4) is **complete. Both cases PASS**, accepted by the owner, and no material physics defect was found.
- **Nature:** an owner-accepted, independent, AI-assisted physics spot-check, done with ChatGPT assistance. It is not an unaided human derivation.
- **Details:** `SPOTCHECK_E3_E4.md`, under "Result".
- **No engine change.** This record is otherwise unchanged.

## 9. Addendum: scope of the R3a blind agreement (2026-11-30, after the external audit)
The R3a oracle comparator (`tests/r3a_oracles/compare.py`) evaluates oracle expressions on the run's trajectory columns. It does **not** check the emitted answers or the authored observable expressions. **The blind agreement reported for E0a to E5b therefore verifies trajectories, not the signs or forms of authored observables** (audit F-12, backlog N-22). See `docs/m_next_3/audit/`.
