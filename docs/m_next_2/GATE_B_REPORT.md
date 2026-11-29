# M-next-2 Slice B (R3a): Gate-B precheck report (implementation owner: Opus)

- **Contract:** `CONTRACT.md` (frozen v1, blob `a20640a2…`), `CONTRACT_v1.1_ADDENDUM.md` (reviewed at Gate A), and the new `CONTRACT_v1.2_ADDENDUM.md` (B-1 to B-7 and N-5, pending review).
- **Diff base:** the pinned Gate-A head `28cdad1`.
- **Head:** the commit that adds this report. Its exact SHA is in packet rev 17 and in the handoff prompt.
- **Status:**
  - **Gate-B items 1–4 pass on the author's prechecks.**
  - **Item 5, Neon's fresh-context exact-commit review, is pending.** It is owner-initiated; see `handoff/GATE_B_REVIEW_BRIEF.md`.
- **C-05 zero-Python hypothesis: CONFIRMED** (no edit to `physlab/*.py`).

## 1. Gate-B precheck results
| # | Item ([N§5.2] Gate B, C-05) | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Zero Python | **PASS.** `git diff --name-only 28cdad1 HEAD -- 'physlab/*.py'` is empty. Slice B is TOML (`allowlist.toml`), Modelica (`benchmarks/r3a/*.mo`) and tests. The tests do not patch the kernel. | `test_r3a_electrical.RegistryR3a.test_zero_python` |
| 2 | Independent oracle accuracy | **PASS.** All 9 cases (E0a, E0b, E0c, E1–E5, E5b) give `verified` under `run_verified_simulation`. That covers G-lint, 10× refinement, every expected first-law closure (electrical, thermal, mechanical, combined), momentum and the second law. All 9 match Neon's independent oracles within `a_z + 2e-4·S_z`. **The worst case is E0c `v_cap`, at 0.78% of its limit**, and every other case is below 0.06% (§2). | `OraclesR3a.test_cases_match_independent_oracles`; Neon's `test_r3a_oracles` |
| 3 | Traps and the EMF sign witness | **PASS.** All 11 traps refuse with the expected C-06 primary refusal and rule. Both `FloatingSecondary` and `MissingGround` give `RF-DATUM/A-09`. The `TranslationalEMF` sign chain is exposed in `physlab-math/1`, with `emf.f = (∓)emf.k·i`, `emf.k·emf.vel = v`, and the `f_elec` alias chain `emf.fElectrical → emf.f` (sign −1) next to its convention. | `TrapsR3a`, `OraclesR3a.test_emf_sign_chain_in_math` |
| 4 | Combined suite and budget | **PASS.** Each suite is green: `test_lint_and_registry` 32/32, `test_r1a_qualification` 13/13, `test_r1b1_phase_change` 9/9, `test_r1b2_ideal_gas` 12/12, `test_m2_foundations` 23/23, `test_r3a_electrical` 8/8, Neon's `test_r3a_oracles` 2/2 (9 cases and 11 traps), and `test_r2_mutants` 6/6 under simheat-use. The R2 archive replay shows no Wave-1 change (§3). The kernel is **3,193 LOC (A-4 ceiling 3,200), unchanged.** The pack is 79 (cap 300). Protected checkouts and the escrow are untouched (§5). | `gate_b/tests/*.log`, `gate_b/replay_*` |
| 5 | Neon exact-commit review | **PENDING:** an owner-initiated handoff. | `handoff/GATE_B_REVIEW_BRIEF.md` |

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
