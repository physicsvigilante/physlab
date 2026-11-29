# M-next-2 Slice B (R3a): Gate-B precheck report (implementation owner: Opus)

- **Contract:** `CONTRACT.md` (frozen v1, blob `a20640a2…`), `CONTRACT_v1.1_ADDENDUM.md` (reviewed at Gate A), and the new `CONTRACT_v1.2_ADDENDUM.md` (B-1 to B-8, N-5 and N-6; reviewed, with B-8 the owner waiver).
- **Diff base:** the pinned Gate-A head `28cdad1`.
- **Head:** the commit that adds this report. Its exact SHA is in packet rev 17 and in the handoff prompt.
- **Status (updated after review; see §7):**
  - **Gate B PASSED at `63617aa`.**
  - Items 1–4 passed on the author's prechecks and were independently re-run.
  - Item 5 is a fresh-context exact-commit review: **PASS with advisories**. It was written by Claude Opus 5.5, not cross-model, and counts **under the owner's one-time waiver** (`CONTRACT_v1.2_ADDENDUM.md` B-8).
- **C-05 zero-Python hypothesis: CONFIRMED** (no edit to `physlab/*.py`).

## 1. Gate-B precheck results
| # | Item ([N§5.2] Gate B, C-05) | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Zero Python | **PASS.** `git diff --name-only 28cdad1 HEAD -- 'physlab/*.py'` is empty. Slice B is TOML (`allowlist.toml`), Modelica (`benchmarks/r3a/*.mo`) and tests. The tests do not patch the kernel. | `test_r3a_electrical.RegistryR3a.test_zero_python` |
| 2 | Independent oracle accuracy | **PASS.** All 9 cases (E0a, E0b, E0c, E1–E5, E5b) give `verified` under `run_verified_simulation`. That covers G-lint, 10× refinement, every expected first-law closure (electrical, thermal, mechanical, combined), momentum and the second law. All 9 match Neon's independent oracles within `a_z + 2e-4·S_z`. **The worst case is E0c `v_cap`, at 0.78% of its limit**, and every other case is below 0.06% (§2). | `OraclesR3a.test_cases_match_independent_oracles`; Neon's `test_r3a_oracles` |
| 3 | Traps and the EMF sign witness | **PASS.** All 11 traps refuse with the expected C-06 primary refusal and rule. Both `FloatingSecondary` and `MissingGround` give `RF-DATUM/A-09`. The `TranslationalEMF` sign chain is exposed in `physlab-math/1`, with `emf.f = (∓)emf.k·i`, `emf.k·emf.vel = v`, and the `f_elec` alias chain `emf.fElectrical → emf.f` (sign −1) next to its convention. | `TrapsR3a`, `OraclesR3a.test_emf_sign_chain_in_math` |
| 4 | Combined suite and budget | **PASS.** Each suite is green: `test_lint_and_registry` 32/32, `test_r1a_qualification` 13/13, `test_r1b1_phase_change` 9/9, `test_r1b2_ideal_gas` 12/12, `test_m2_foundations` 23/23, `test_r3a_electrical` 8/8, Neon's `test_r3a_oracles` 2/2 (9 cases and 11 traps), and `test_r2_mutants` 6/6 under simheat-use. The R2 archive replay shows no Wave-1 change (§3). The kernel is **3,193 LOC (A-4 ceiling 3,200), unchanged.** The pack is 79 (cap 300). Protected checkouts and the escrow are untouched (§5). | `gate_b/tests/*.log`, `gate_b/replay_*` |
| 5 | Exact-commit review | **PASS with advisories** (fresh-context Claude Opus 5.5 in the Neon role; counted under the waiver B-8; see §7) | `handoff/GATE_B_REVIEW_FRESH_OPUS.md` (`ee7630f`) |

**Row coverage beyond the oracle cases** (`RowSmokeR3a`): every one of the 17 rows is admitted, lints and simulates `verified` with its electrical, thermal and combined first law closed. Rows that no oracle case uses are covered by three controls:
- `SmokeIdealTransformer` covers IdealTransformer, StepVoltage and IdealOpeningSwitch.
- `SmokeTwoWaySources` covers PulseVoltage, IdealTwoWaySwitch, ConstantCurrent and a Transformer whose `n1` and `n2` share one ground.
- `SmokeEmfSupport` covers TranslationalEMF with `useSupport = true` on a **moving** stator mass. Mechanical first law and momentum close, and the two equal masses end at v₀/2.

## 2. Oracle process and the D-1 comparator correction
- **Blinding held.**
  - Neon committed the oracles at `7fe851c`.
  - Opus's candidate `b24e708` was implemented from `SPEC.md`, `cases.json` and `traps.json` only. It was committed before any read of `values/**` or `generate.py`.
  - After that commit, the SHA-256 of all nine values files matched Neon's commitment. They are still byte-identical at this head, with `generate.py`, `cases.json` and the traps.
- **D-1 (`SLICE_B_RECORD.md` §1.2).**
  - **The defect:** Neon's `compare.py` dropped OMC `calculatedParameter`s, which carry no `start` in `_init.xml`. E0c `E_elec` (`cap.C`, `ind.L`) and E1 `P_source` (`src.v → src.V`) could not be evaluated, while the other 7 cases passed unchanged.
  - **The fix:** Neon fixed it at `5ea5ffe` (`handoff/SLICE_B_COMPARATOR_FIX_NEON.md`).
- **My evaluation of the fix (on technical merit): accepted.**
  - **Source of the values.** They come from `run_dir/math.json`, which is the run's own `-output` echo (`provenance.evaluated_values == "run -output echo"`). They are the simulation-side inputs, not oracle data, so the comparator's independence from physlab's *results* is unaffected.
  - **Fail-closed checks.** `compare()` refuses the case in each of these situations:
    - the SHA-256 of `math.json` differs from `receipt["math"]["sha256"]`;
    - the path escapes `run_dir`;
    - the model class is wrong;
    - the provenance invariants are violated;
    - a value is non-finite;
    - a parameter (when there are no overrides) or a signed alias disagrees with `_init.xml`;
    - an alias chain is cyclic;
    - an unevaluated parameter is referenced.
  - **Neon's 13 scratch mutations all fail closed.**
  - **`SPEC.md` §1 now matches the code.**
  - **Residual nit (non-blocking):** `SPEC.md` §3 still writes the Transformer bound as `M ** 2`, where the Modelica spelling `M ^ 2` is required (B-2). The values are agreed in Neon's return and in §1.
- **Per-case margins** (`max_abs_err / limit`, worst observable):

| Case | Worst observable | Margin |
| --- | --- | --- |
| E0a | `T_cal` | 5.6e-5 |
| E0b | `T_cal` | 2.8e-5 |
| E0c | `v_cap` | 7.8e-3 |
| E1 | `v_bridge` | 1.8e-12 |
| E2 | `T_cal` | 5.1e-5 |
| E3 | `i_res` | 2.4e-6 |
| E4 | `i_pri` | 5.6e-4 |
| E5 | `T_cal` | 1.1e-5 |
| E5b | `T_cal` | 2.1e-5 |

## 3. Track-1 R2 archive replay (non-qualifying witness)
`scripts/m2_replay.py` was run on all 100 models (29 R1 benchmarks and 71 archived R2 R-mo submissions) against the Gate-A head replays. It was diffed against `neon_rr` (Neon's re-review replay of `28cdad1`) and `head2` (Opus's post-review replay), and both diffs are identical:
- **100 of 100 verdicts and refusal codes are unchanged.**
  - There are 0 new refusals and 0 new acceptances.
  - The 5 baseline refusals are the same: B2_FiniteWallFreeMotion, I425, MB4, X2/rev/rep2 and T3/rev/rep2 (`A-13b`).
- **All 95 verified models are bit-identical, with max relative difference 0.0** over every pre-existing ledger, observable and answer leaf.
  - **The only new leaves** are `first_law.electrical`, the newly active energy family. Its flux is zero on Wave-1 models.
- **Lint warnings are identical** in all 100 models.
- **Wall time** (404 s against 232 s) is not a speed witness. The run was concurrent, and the new registry SHA cold-starts the bundle cache.

## 4. Gate-B disclosures
- **`CONTRACT_v1.2_ADDENDUM.md` B-1 to B-7:**
  - **B-1:** the three expected test updates.
  - **B-2:** the Modelica `^` in the Transformer bound.
  - **B-3:** mandatory `Lm1` on IdealTransformer.
  - **B-4:** the E4 output `Interval`.
  - **B-5:** `self_short_ok` on the transformers.
  - **B-6:** row details, including E07 without `support_work`, now witnessed by `SmokeEmfSupport`.
  - **B-7:** D-1.
- **N-5** (registry bounds that fail to parse are skipped silently, so the check fails open) is deferred to the post-Gate-B close-out with N-1 to N-3. Neon endorses it.
- **Test changes after the blind candidate:**
  - the alias-robust EMF witness (G-4, `7982f9d`);
  - the `SmokeEmfSupport` control, in this head.

  Neither touches an oracle case.

## 5. Integrity
- **Protected repositories** (HEAD and porcelain line count, read-only check; all identical to Gate A):
  - multiphysics `6e613f5` (0)
  - sim_heat `f3b8842` (1, pre-existing)
  - sim_heat-use `ac5f643` (0)
  - sim_fl `b07f476` (55, pre-existing)
  - new_therm `7b08bf3` (0)
  - sim_therm `f50fe26` (0)
  - multiagent `841f857` (0)
  - snapshots `4bba3ad0cd`, `b07f4768eb` and `ac5f643cbd` (0 each)
- **`.physlab_tmp/r2_escrow/`:** 13 files, none modified since Gate A.
- **Frozen paths:** `r2/`, `docs/r2_evaluation_report.md`, `docs/post_r2/` and `docs/m_next_1/` are unchanged since `28cdad1`.
- **Ownership (RC-8d):**
  - Neon's commits touch only `benchmarks/r3a/oracles/**`, `tests/r3a_oracles/**` and Neon's handoff returns.
  - Opus's commits never touch those paths.

## 6. Reproduce
```
C:\Users\samee\miniconda3\python.exe -m unittest tests.test_lint_and_registry tests.test_r1a_qualification tests.test_r1b1_phase_change tests.test_r1b2_ideal_gas tests.test_m2_foundations tests.test_r3a_electrical tests.r3a_oracles.test_r3a_oracles
C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m unittest tests.test_r2_mutants
C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py run <tag>   &&   ... scripts/m2_replay.py diff head2 <tag>
git diff --name-only 28cdad1 HEAD -- "physlab/*.py"
```

The logs in `gate_b/tests/` come from a run on `5ea5ffe`, with this head's single test addition (`SmokeEmfSupport`) present in the working tree. `test_r3a_electrical` 8/8 includes that addition.

## 7. Gate-B closure (after the review; appended, §1–§6 above unchanged except the status lines)
- **The review.** `handoff/GATE_B_REVIEW_FRESH_OPUS.md` was committed as `ee7630f` under the misattributed name `GATE_B_REVIEW_NEON.md`.
  - **Who wrote it:** a fresh-context, brief-only **Claude Opus 5.5** session in the Neon role. It disclosed this in its own §0.1.
  - **What it re-ran:** every witness, in a clean clone.
  - **What it showed discriminates:** each area, by mutation. This covered 10 registry mutations, a kernel mutation, 54 lint probes, oracle-side perturbations and EMF polarity swaps.
  - **Its own closed forms:** E0a, E0b, E0c, E1 and E2.
  - **Verdict:** **PASS with advisories**, with no blocking finding.
- **The owner's decision.** It is **B-8**, a one-time waiver of the cross-model condition for Gate B only. Its limitations are in `CONTRACT_v1.2_ADDENDUM.md` B-8. The general cross-model policy is unchanged (`WORKFLOW.md`).
- **The attribution correction.** The file was renamed, with a banner, and its body is verbatim (`ee7630f` blob `00bba2d…`). Git history is not rewritten.
- **Gate B: PASSED at `63617aad750cd2d200271bcab5991f336e17101f`**, the pinned Gate-B head.
  - The C-05 zero-Python hypothesis is **CONFIRMED** (`git diff --name-only 28cdad1 63617aa -- 'physlab/*.py'` is empty).
  - Commits after `63617aa` are records only (docs, the packet, and the review rename). They do not change any reviewed file under `physlab/`, `benchmarks/` or `tests/`.

### 7.1 Evaluation of the review's findings (Opus, on technical merit)
| Item | Review says | My evaluation | Disposition |
| --- | --- | --- | --- |
| AD-1 | Refinement event pairing breaks under diode chatter; E4 with in-bound `G_off = 5e-6` gives a false `RF-REFINEMENT` | **Valid; reproduced independently.** As a runtime override, `5e-6` gives `event_time_dev = 0.2008 s` and `max_rel_dev = 0.767`; `1e-5` gives `verified`. It fails closed, but it would depress C-09 pass rates on switched circuits. | **N-6**, a close-out item (Python) |
| AD-2 | N-5 reproduced; add a test-only guard | Valid and cheap | Close-out: kernel fix plus a permanent registry guard test |
| AD-3 | The B-5 cost is real (`p1`–`n1` lints clean) | Valid; it is the cost I disclosed, now reproduced | Close-out: port-group-scoped `A-10b`, then remove `self_short_ok` from the transformer rows |
| AD-4 | The EMF witness shows the convention, not model polarity | Correct, and by design. Polarity is discriminated by the oracle (E3, E5) and by G-review. | Close-out: a docstring note in `test_emf_sign_chain_in_math`; no logic change |
| AD-5 | `SPEC.md:568` still has `M ** 2` | Valid nit | Neon's file: a one-line fix in the close-out |
| AD-6 | `nperiod` was undisclosed | Valid | Recorded as B-6(f) (done) |
| AD-7 | MAX_PATH blocks deep clean clones | Valid | Future briefs name a short clean-clone path (for example `.physlab_tmp/ngb`) |
| AD-8 | A bare clone lacks the untracked R2 corpus and escrow | Valid. The reproduce line needs the roots. | Future reproduce commands name `PHYSLAB_CORPUS_ROOT` and the escrow root. A C-07 wording note goes in the close-out record |
| B-3 option | `Lm1` in `literal_ok` would reduce friction | Sound, and data only (the value is inert) | Optional close-out data item |
| Spot-check | C-09 human spot-check of E3 and E4 (a common-mode `SPEC.md` error is undetectable) | **I concur.** It is the one residual risk that neither the blind protocol nor a same-family review can close (B-8 (ii)). | **Owner decision** |

### 7.2 The proposed M-next-2 close-out (not started)
| Area | Items | Estimated net kernel LOC |
| --- | --- | --- |
| Kernel (Python) | N-1 (sort the DATUM-REF set), N-2 (`read_init_xml_values` inside the guard), N-3 (`extract_equations` `work_dir` containment), N-5 (fail-closed bound validation), N-6 (event-tolerant refinement pairing), port-group `A-10b` | about **+10 to +22** (N-1 ≈ 0, N-2 ≈ +1, N-3 ≈ +2, N-5 ≈ +4, N-6 ≈ +6, A-10b ≈ +3) |
| Data | Drop `self_short_ok` from the transformers once `A-10b` is port-group-scoped; optionally add `Lm1` to `literal_ok` | 0 |
| Tests | A witness per fix: E4 at `G_off = 5e-6` is `verified`; a transformer `p1`–`n1` short is refused while `n1`–`n2` on a shared ground passes; a malformed bound fails closed; the N-1 to N-3 witnesses; the registry guard | n/a |
| Neon | AD-5 (`SPEC.md`) | n/a |
| Review | A **cross-model** exact-commit review by Neon (`gemini-4-neon`), opening with the model check | n/a |

- **Budget.** The kernel is 3,193 against the 3,200 ceiling (A-4), so there are 7 lines of headroom. **The close-out does not fit without either a ceiling decision or offsetting changes.** The owner has said that line-count compression is not wanted.
- **Regression requirement.** All 9 R3a oracle cases, the 11 traps and the full suite must stay green. The R2 replay must stay identical, except for intended effects of N-6, which must be listed case by case.

### 7.3 Owner decisions needed (Opus stops here)
1. **Close-out scope and kernel ceiling.** Opus recommends the full §7.2 scope with a **close-out ceiling of 3,225 LOC**. Alternatives: a subset, for example N-5 and N-6 first, or holding the ceiling at 3,200 with offsets.
2. **The C-09 human spot-check of E3 and E4.** Recommended. On request, Opus can prepare a spot-check aid (scenario, expected energy partition and key observables) that does not depend on reading the oracle code.
3. **Order relative to C-09.** Opus recommends the close-out **before** any fresh blind qualification, because N-6 affects switched-circuit pass rates. **Fresh blind qualification has not started and will not start without your authorization.**
