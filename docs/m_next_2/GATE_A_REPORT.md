# M-next-2 Slice A: Gate-A precheck report (implementation owner: Opus)

- **Contract:** `docs/m_next_2/CONTRACT.md` (frozen v1, blob `a20640a2…`), plus the pending additive addendum `CONTRACT_v1.1_ADDENDUM.md` (A-1 to A-7).
- **Diff base:** `baabf05`, the owner freeze record. Its physlab code is byte-identical to the R2 freeze `b32b5c2`.
- **Head:** the commit that adds this report (exact SHA in packet rev 13 and in the handoff prompt).
- **Status:**
  - **Gate A items 1–8 pass on the author's prechecks.**
  - **Item 9, Neon's independent exact-commit review, is pending.** It is owner-initiated; see `handoff/GATE_A_REVIEW_BRIEF.md`.
  - **Addendum A-4 is open.** The kernel's line count exceeds the C-08 ceiling, and that is an owner decision.
- **Slice B has not started.**

## 1. Gate A precheck results
| # | Contract item | Result | Evidence |
| --- | --- | --- | --- |
| 1 | R1 regression, with only the listed test edits | **PASS**. `test_lint_and_registry` 32/32, `test_r1a_qualification` 13/13, `test_r1b1_phase_change` 9/9, `test_r1b2_ideal_gas` 12/12. The R1 test edits are exactly the listed ones plus A-1 (§3). | `gate_a/tests/*.log` |
| 2 | Mutant battery | **PASS**. 41 of 41 deterministic mutants are caught, including the re-targeted M4-6 (`L_rod` 25 cm bound as 25.0 m, giving `A-12b`). M6-1 passes G-lint and is the Verdict-2 witness (item 8). 10 of 10 valid controls pass. `test_r2_mutants` 6/6 under the R2-pinned interpreter (A-5). M3-5 is caught by `A-10b` and `A-11a`, M6-2 by `A-10b`, M6-4 by the observable-instance check (`A-12`). | `gate_a/tests/test_r2_mutants.log`, `test_od8_replacement_rules_and_warnings` |
| 3 | R2 archive replay (Track 1) | **PASS**. 100 models: 29 R1 benchmarks and all 71 archived R2 R-mo submissions, run at annotation defaults. **95 of 95 models verified in both runs are identical, max relative difference = 0.0.** That covers every numeric ledger leaf, every observable and every answer. **The only new refusal is `R2/T3/rev/rep2/att1`, refused with `A-13b RF-STRUCTURE`** (the expected true positive). There are 0 false positives and 0 new acceptances. Warnings (non-refusing) are 425 `A-12c` and 2 `A-06d`; the A-06d cases are X2/rev's dead `t_stop` and MB4's `m_eff`. The four baseline refusals at default settings (B2_FiniteWallFreeMotion, I425, MB4_UTube, X2/rev/rep2) are unchanged. | `gate_a/replay_{base,head}.json`, `replay_diff_base_vs_head.json` |
| 3b | C-02.3 identical-ledger witness on identical inputs | **PASS**. The old R1 `rid`-branch ledger ran on the frozen worktree, and all 200 of its `evaluate_ledger` calls (100 models × base and refined) were recorded with inputs and outputs. The new role and connector dispatch reproduces **every leaf bit for bit (max relative difference 0.0), with no missing or extra keys.** | `gate_a/ledger_identity.json` (`scripts/m2_ledger_identity.py`) |
| 4 | P0 witnesses | **PASS**. Covered: `lambda` passes lint and simulate, while `(lambda: 1)()` and `G if G else 1` still raise `ValueError`; `--allow-pack` works for check, simulate, equilibrium and equations, and is still required; nested-pack edits change the cache key; a BOM is accepted with the same `model.sha256`; the `unit=` and `displayUnit=` rules (A-3); `--override` on a `unit=` parameter; the StopTime cases (simulate without the annotation is refused even with `--stop-time`, `check --mode simulate`, StopTime ≤ StartTime, and the `horizon_override` record); `explain` JSON for a row ID, a short class name and a connector. | `tests/test_m2_foundations.py` |
| 5 | Compile-once | **PASS**. **Bit-identical (max \|Δ\| = 0.0) against cold rebuilds** for base, 10× refined, `--stop-time`, changeable override, nonzero→zero override (`W-OVERRIDE-ZERO` recorded), equilibrium, TerminateSimulation and a phase-change event shift (pack). A changeable perturbation makes **0 OMC launches**. A structural key (F3 Pipe `m`, `isValueChangeable=false`) takes the cold-rebuild path and verifies. A read-back mismatch gives `RF-TOOLCHAIN`. A corrupt bundle gives `RF-TOOLCHAIN` and is never silently rebuilt. A simulated publish race recovers and leaves no temp directory. B-04 is checked on the echo (wiring, multi-parameter bounds, waivers; A-6). **Speed: OMC wall time −79.9%** (94.4 s to 19.0 s; 36 launches to 6) and total wall time −73.5%, measured on 6 models × (nominal + P = 1), uncontended, cold cache, with identical verdicts. | `test_bit_identity_*`, `test_receipt_paths_*`, `test_cache_integrity_*`, `test_b04_*`; `gate_a/speed_{old,new}.json`, `speed_compare_old_vs_new.json` |
| 6 | `DATUM-REF` | **PASS**. A synthetic `reference_required` connector family with a four-port in two `port_groups`: an isolated secondary gives `RF-DATUM (DATUM-REF)`, and grounding it passes. Without port groups the device is one island. No Wave-1 connector sets `reference_required`; the replay shows no new RF-DATUM. | `test_datum_ref_galvanic_islands` |
| 7 | G-eq | **PASS**. `physlab-math/1` is schema-valid and **identical to the native XML** (equation texts, ordered variables, aliases with signs, and every parameter with no truncation) on X1/rev, F3/rev att1 and att2, X4/rev, F4/base and all 29 R1 benchmarks. **F3/rev: `F_drive` resolves to `+donor.f` (att1) and `−donor.f` (att2)**, next to `donor.flowPort.p * donor.A = -donor.f`. X4 is complete (the `when` termination with `terminationText`, initial conditions, asserts, zero crossings, Integer and Boolean parameters). The provenance invariants and closed origin enum are enforced (`llm_derived` is rejected). The schema guard refuses truncated, re-rooted or equation-less XML and an `_info.json` without `equations`. `equations --override` values equal those of a cold rebuild. | `GeqAndReviewWitnesses` |
| 8 | G-review | **PASS**. For M6-1, run on the R1b-2 I4.25 grid to 0.5 s, the physical verdict is verified, `--require-review` gives `pending_review`, and `math.json` connections show `heater.port` with `right.heatPort`. Binding a `failed` review gives `refused RF-TRACE`, and the record is retained (`review_packet.json`, `review.json`). A tampered `math_sha256` gives `RF-TOOLCHAIN`, and a `verified` review gives `accepted`. With no review, R1 behaviour is unchanged (`accepted`, `pending_review`). The kernel never imports `physlab.review`; `cli` imports it lazily. | `test_g_review_binding`, `test_kernel_never_imports_review` |
| 9 | Neon exact-commit review | **PENDING**: owner-initiated handoff | `handoff/GATE_A_REVIEW_BRIEF.md` |

All Gate-A witnesses: `tests/test_m2_foundations.py` 16/16 (8 static, 8 live OMC).

## 2. What changed (by contract clause)
- **C-02.1, P0 fixes:**
  - keyword-safe `eval_expr` (`registry.py`); the `SyntaxError`→`ValueError` conversion keeps the R1 rejection test intact;
  - `--allow-pack` in every command, defaulting the extra files to `[PACK_PACKAGE_MO]` only when `extra_mo_files is None`; OMC loads only root packages;
  - `pack_sha256` and the cache key hash the full `*.mo` tree;
  - the `utf-8-sig` decode with BOM-stripped hashes;
  - `param_attributes`, with the `unit=`/`displayUnit=` rule;
  - the `_PARAMETER` regex accepts attribute lists;
  - the extended `[units]` and `[si_types]` (A-7);
  - `signal_type` on signal connectors, with mismatches refused by `A-04`.
- **C-02.2, compile-once (`omc.py`):**
  - `compile_model` runs checkModel, instantiateModel, `dumpXMLDAE(flat)` and buildModel in one launch;
  - content-addressed bundles live in `.physlab_tmp/cache/<key24>/`, with the manifest written last, atomic `os.rename`, recovery when a publish race is lost, and SHA validation on every cache hit;
  - `run_bundle` runs the exe against a patched `_init.xml` (`%.15g`, as OMC writes) through `-f`, with `cwd` set to the bundle;
  - `prune_cache` is reachable only from `physlab cache prune`.
- **C-02.2, Layer B and receipt:**
  - Layer B reuses the same bundle;
  - `_native_run` remains the per-grid hook;
  - the `overridable` lists are retired, so `isValueChangeable` decides runtime versus rebuild;
  - the refusal regex now also matches `not possible to override`;
  - the read-back assertion runs on both grids;
  - B-04 is checked on the echo, honouring `bound_waivers`.
- **C-02.3, ledger:**
  - the 17 `rid` branches are replaced by `storage`/`transfer`/`transducer`/`boundary` plus inert roles, driven by row data (`family`, `volume_work`, `friction`, `exchange`, `momentum`, `potential_lock`, `support_work`, `temp_invariance`, `sink_ok_profiles`) and connector data (`energy_family`, `flow_units`, `flow_ledger`, `mass_flow`, `stream`, and `$$.` for instance-relative terms);
  - Kirchhoff checks are driven by connector data;
  - `[floors]` lives in the TOML;
  - energy families are dynamic, and so is the S6 loop;
  - an unknown role raises `ValueError`;
  - there are no class names in Python.
- **C-02.4:** `DATUM-REF` (`rule_reference`) over galvanic islands with `port_groups`.
- **C-02.5:**
  - G-trace and the "parameter not traced" refusal are retired;
  - `receipt.model.auto_graph` and `auto_params` are added;
  - `A-10b` is a hard error (`self_short_ok` exemption, A-2);
  - the observable-instance check (`A-12 RF-TRACE`) is added;
  - `A-06d` and `A-12c` are warnings, kept in `LintReport.advisories` and `receipt.lint.advisories` (never in `findings`);
  - `T ≥ 150 K` start bounds are added (waivable as `cryogenic`);
  - the mutants are re-targeted.
- **C-02.6:**
  - pack envelope defaults: `T_min`/`T_max`/`V_min`/`V_max` are optional (A-1);
  - `comparator.toml` holds the Tier-C rows and `FluidPort`, and `load_registry(path=None, *, profile="teach")` hashes both files;
  - StopTime `A-13b`, with the `horizon_override` record;
  - `physlab explain`.
- **C-03:**
  - `equations.py` produces `physlab-math/1` from native `dumpXMLDAE(flat)`, `_init.xml`, the echo and `_info.json`, behind a fail-closed guard;
  - `math.json` and a byte copy of `<M>_dae_flat.xml` are written into every run directory that compiles;
  - `physlab equations [--override] [--solver] [--mathml] [--out]` evaluates values through an init-only run;
  - receipt `physlab-receipt/2` carries `math`, `auto_graph`, `auto_params`, `horizon_override` and `review`; `effective_sha256` is always populated, and `code_sha256` includes `equations.py`.
- **C-04:**
  - `review.py` (outside the kernel) provides `review-packet` (hash-bound) and `bind-review`;
  - `receipt.attach_review` is deterministic and stale-proof;
  - `--require-review` yields `pending_review`.

## 3. R1 test edits (complete list; `git diff baabf05 -- tests/test_lint_and_registry.py tests/test_r1a_qualification.py tests/test_r1b1_phase_change.py tests/test_r1b2_ideal_gas.py`)
| File:line | Edit | Contract basis |
| --- | --- | --- |
| `test_lint_and_registry.py:19` | drop the `verify_g_trace` import | RC-v1-1 |
| `test_lint_and_registry.py` (registry setup, `_Base.lint`, `live`, counts and admission and FluidPort asserts) | `REG_C = load_registry(profile="comparator")`, used where `profile="comparator"`; plus an assert that the teach registry has no Tier C | RC-4c (comparator `profile=`) |
| `test_lint_and_registry.py:529` | an untraced SI `Mass` parameter now passes | C-02.5 (listed) |
| `test_lint_and_registry.py:534-540` | `test_g_trace` now asserts the retirement (a declared graph is not refused) | RC-v1-1 |
| `test_lint_and_registry.py:789-791` | `W1-F99` replaced by unknown `ledger.role="bogus"`, which raises `ValueError` | C-02.3 (listed) |
| `test_r1a_qualification.py:81` | `registry_for_tests()` uses `profile="comparator"` | RC-4c |
| `test_r1a_qualification.py:460-461` | G-trace planted mutant removed | RC-v1-1 |
| `test_r1b1_phase_change.py:86` | `pack_sha256` keys are the full pack tree (`PhysLab/...`) | RC-3 |
| `test_r1b1_phase_change.py:186-190` | the pack contract test accepts optional envelope bounds with defaults | **A-1 (addendum)** |

`test_r1b2_ideal_gas.py` is unchanged. Schema `/2`: no R1 test asserted `/1`, so nothing changed there.

## 4. Kernel LOC (C-08, OD-14); raw `wc -l`, the same method as the 2,495 baseline
| File | Baseline (`baabf05`) | Gate-A head | Δ |
| --- | ---: | ---: | ---: |
| `__init__.py` | 3 | 3 | 0 |
| `cli.py` | 58 | 119 | +61 |
| `equations.py` (new) | 0 | 221 | +221 |
| `ledger.py` | 441 | 467 | +26 |
| `lint.py` | 1,193 | 1,250 | +57 |
| `omc.py` | 226 | 398 | +172 |
| `receipt.py` | 335 | 436 | +101 |
| `registry.py` | 239 | 264 | +25 |
| **Kernel total** | **2,495** | **3,158** | **+663** |
| `review.py` (outside the cap) | 0 | 104 | +104 |

**3,158 exceeds the 2,850 ceiling by 308 lines.** The overrun is disclosed as **addendum A-4, an open owner decision**. One genuine dedupe pass was done (a shared init-only echo through `_native_run`, a shared read-back helper, and one instance-expansion helper). No code was compressed merely to save lines, per OD-14. The pack stays at 79 LOC (cap 300).

## 5. Integrity
- **Protected repositories** (HEAD and porcelain line count, unchanged from their pre-existing state):
  - multiphysics `6e613f5` (0)
  - sim_heat `f3b8842` (1; the pre-existing untracked `SIM_HEAT_HANDOFF.md`)
  - sim_heat-use `ac5f643` (0)
  - sim_fl `b07f476` (55; pre-existing)
  - new_therm `7b08bf3` (0)
  - sim_therm `f50fe26` (0)
  - multiagent `841f857` (0)
  - pin-001 snapshots `4bba3ad0cd`, `b07f4768eb` and `ac5f643cbd` (0 each)
- `.physlab_tmp/r2_escrow/` is only read, by the R2 harness test. `r2/FREEZE_MANIFEST.json` is untouched (RC-8e).
- The frozen baseline worktree `C:\Users\samee\Documents\physlab_m2base` (detached at `9adb89b`, whose code equals `baabf05`) was used only to record the baseline replay, ledger-identity inputs and old-pipeline speed. It is kept for the reviewer's reproduction and can be removed afterwards with `git worktree remove`.

## 6. Reproduce
```
C:\Users\samee\miniconda3\python.exe -m unittest tests.test_lint_and_registry tests.test_r1a_qualification tests.test_r1b1_phase_change tests.test_r1b2_ideal_gas tests.test_m2_foundations
C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m unittest tests.test_r2_mutants
C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py run <tag>   &&   ... scripts/m2_replay.py diff base <tag>
C:\Users\samee\miniconda3\python.exe scripts/m2_ledger_identity.py check
```

## 7. Post-review regression (after Neon's Gate-A review `bea8206c`; appended, §1–§6 above unchanged)
- **Changes:** F-1 to F-5 fixed; F-7a, b, c and e fixed; F-7d recorded as a fail-closed limitation; A-6 amended; S-1 to S-3 applied; new clarifications A-8 and A-9. Details are in `handoff/GATE_A_RESPONSE_OPUS.md` and `CONTRACT_v1.1_ADDENDUM.md`.
- **Owner decision on A-4:** the kernel ceiling is **3,200**, and Slice B stays at **0 Python LOC**. The kernel is now **3,193**.
- **Results** (logs in `gate_a/tests_r2/`):
  - **R1 suites:** `test_lint_and_registry` 32/32, `test_r1a_qualification` 13/13, `test_r1b1_phase_change` 9/9, `test_r1b2_ideal_gas` 12/12.
  - **Gate-A witnesses:** `tests/test_m2_foundations.py` 23/23. That is the original 16 plus 7 follow-up witnesses for F-1, F-2, F-3/F-7e, F-4, F-5, F-7a and F-7b/F-7c. The 3 static follow-up witnesses fail on the unfixed `8a05a63` kernel, so they discriminate.
  - **Mutants:** `test_r2_mutants` 6/6 under simheat-use (41 of 41 deterministic, M6-1 as the Verdict-2 witness, 10 of 10 controls).
  - **Ledger identity:** 200 of 200 calls, max relative difference 0.0.
  - **Track-1 replay (`replay_head2`):**
    - 95 of 95 verified-both models identical (max relative difference 0.0);
    - the only new refusal against the baseline is `T3/rev/rep2/att1` (`A-13b`);
    - **no refusal code changed against the `8a05a63` head**, so C-06 precedence altered no corpus outcome;
    - 0 false positives;
    - advisories unchanged: 425 `A-12c` and 2 `A-06d`.
- **Kernel LOC:**

  | File | LOC |
  | --- | ---: |
  | `__init__.py` | 3 |
  | `cli.py` | 129 |
  | `equations.py` | 214 |
  | `ledger.py` | 467 |
  | `lint.py` | 1,247 |
  | `omc.py` | 403 |
  | `receipt.py` | 460 |
  | `registry.py` | 270 |
  | **Kernel total** | **3,193** (ceiling 3,200) |
  | `review.py` (outside the cap) | 104 |

## 8. Gate A closure
- **Neon's targeted re-review** (`handoff/GATE_A_REREVIEW_NEON.md`, `8b6ac67e`) of `28cdad1` returned **PASS**:
  - F-1 to F-5, A-6, F-7a/b/c/e and S-1 to S-3 are closed;
  - the F-7d disagreement is accepted (verified fail-closed);
  - A-8 and A-9 are accepted.
- **Gate A items 1–9 all pass.**
- **Pinned Gate-A head for the Slice B zero-Python test (C-05):** `28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`.
  - Later documentation-only commits leave `physlab/` byte-identical to it: `git diff --stat 28cdad1 HEAD -- physlab` is empty.
  - The Gate-B check is `git diff --name-only 28cdad1 <GateB> -- physlab/*.py` and must be empty.
- **Advisories N-1 to N-4** (all non-blocking):

  | # | Advisory | Disposition | Reason |
  | --- | --- | --- | --- |
  | N-4 | Archival probe path depth | **Fixed** (documentation only) | Also refreshed the addendum header. |
  | N-1 | `set` iteration order of multi-family DATUM-REF messages | **Deferred** to the M-next-2 close-out | Not reachable in Wave 1 or R3a, which has one `reference_required` family. `refusal` is already deterministic. |
  | N-2 | `read_init_xml_values` outside the Layer-B `CacheError` guard | **Deferred** to the M-next-2 close-out | Refinement: under `run_verified_simulation` the leaked `CacheError` becomes a refusal labelled `RF-STRUCTURE` (the stage code), not RF-TOOLCHAIN. Under `extract_equations` it is RF-TOOLCHAIN. Either way it fails closed, and it needs OMC to emit a malformed `_init.xml` that is then hashed into a new manifest. |
  | N-3 | `extract_equations(work_dir=…)` lacks a sandbox-containment check | **Deferred** to the M-next-2 close-out | API-only; the CLI `equations` has no `--work-dir`. |

  The deferred items touch kernel Python. Fixing them now would make the reviewed Gate-A head stale and confound the Slice B zero-Python falsification test. They are queued for a separately reviewed close-out change after Gate B.
