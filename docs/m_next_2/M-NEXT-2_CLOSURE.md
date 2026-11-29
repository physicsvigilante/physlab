# M-next-2 milestone closure record (prepared by Opus; for owner sign-off)

- **Contract:** `CONTRACT.md` (frozen v1, blob `a20640a2…`), with the additive addenda `CONTRACT_v1.1_ADDENDUM.md` (A-1 to A-9) and `CONTRACT_v1.2_ADDENDUM.md` (B-1 to B-9, N-5 to N-8).
- **Workflow:** human-directed (`WORKFLOW.md`). Every task was started by the owner, and agents exchanged files only.
- **Status:** **technically complete.** Every gate and the close-out have passed their reviews, and there is no blocking finding anywhere. One owner action from C-09 is open: the E3/E4 human spot-check (§4). **Fresh blind qualification has not started.**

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

## 4. Open owner action
- **E3/E4 human spot-check** (`SPOTCHECK_E3_E4.md`). This is the only check aimed at limitation 3.1 (ii). Part A asks about the intended physics; Part B holds exact identities and hand estimates. **It is pending.** The owner may complete it before signing this record, or record it as a C-09 entry condition.

## 5. Backlog for future milestones (recorded, not scheduled)
| ID | Item | Kind |
| --- | --- | --- |
| N-7 | A per-span merge window for refinement event episodes (RR-1) | kernel |
| N-8 | A shared rule-spelling translation for Layer A and B-04; enum paths excluded from the guard; `port_groups` guard extended to the comparator profile (RR-2 and nit) | kernel and tests |
| N-9 | `extract_equations` should remove its `equations-*` folder (about 70 KB per call; 592 found) | kernel, +2 LOC |
| N-10 | Test and replay hygiene: the R1 suites should remove their run roots (about 1.25 GiB per run), and `m2_replay.py` should gain an option to drop `work_<tag>` (about 1 GiB per replay) | tests and scripts |
| N-11 | Clean-checkout wording: a short clone path (MAX_PATH), and explicit corpus and escrow roots (Gate-B review AD-7 and AD-8) | docs |
| N-12 | IdealTransformer `Lm1` friction. It is inert, but must be authored (B-3). A future MSL or registry revision could drop it. | data |
| F-7d | Gate A: a documented fail-closed limitation | note |

## 6. Storage (`PHYSLAB_TMP_CLEANUP_PROPOSAL.md`; nothing deleted)
**The tool:** `scripts/tmp_cleanup.py`.
- `plan` is read-only and writes a manifest.
- `apply <manifest> <sha256>` deletes **only** that manifest's paths. It refuses on any of these:
  - a hash mismatch;
  - a protected path;
  - a path outside the sandbox;
  - any change since the plan.
- The one unique item in Neon's clones, the Gate-B kernel-mutation diff in `ngm`, is saved to `.physlab_tmp/cleanup/ngm_gate_b_kernel_mutation.diff`, which is protected.

| Manifest | Deletes | Keeps | SHA-256 |
| --- | --- | --- | --- |
| **A: Tier A only** (`cleanup/manifest_20261130_005643.json`) | 27.21 GiB (773 paths) | 11.80 GiB | `658c653fbdd8528dae9e937b9487e4c5fdbfb591d7c806b0c642167cf6986dec` |
| **R: recommended**, Tier A plus Neon's clean clones `ngb`, `ncr`, `nrr` and `ngm` (`cleanup/manifest_20261130_005655.json`) | 31.39 GiB (777 paths) | 7.63 GiB | `1852aa854c6c03b0c5d7cdc2a95439578e90bf707b3c96f431010170be87e03b` |

**Always kept (Tier P):**
- the R2 escrow;
- the archived R2 corpus (`r2_runs`);
- `omc_env`, `m_next_1` and `post_r2`;
- `lint`, `r3a_electrical` and `cache`;
- every `replay_*.json`, plus `ledger_dump`;
- all reviewer scratch evidence.

**Left out of both manifests:** the 2.06 GiB of R2-era runs from 28 Nov (`r2-setter-qual-*`, `r2-prefreeze-*`, `r2-x3-*`). No tracked file cites them, but they are R2 records, so they stay unless you confirm otherwise.

**When to apply.** No test, replay or review may be running. If anything under a listed path changes after the plan, `apply` refuses, and a new plan is needed.
