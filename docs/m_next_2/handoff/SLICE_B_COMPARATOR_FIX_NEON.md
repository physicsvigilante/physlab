# Slice B Comparator Fix D-1 Return — Neon

- **Author:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as **independent oracle and comparator author** under Contract C-01 (`RC-8d`), C-05, and Multiagent Framework v0.2.
- **Base commit (`FIX_BASE`):** `7982f9d89ec4e1ba6a321eae2f59ef97d8a6f4da` (verified via `git rev-parse HEAD` before starting; clean tree).
- **Scope note:** Targeted fix for comparator defect **D-1** only (`docs/m_next_2/handoff/SLICE_B_COMPARATOR_FIX_BRIEF.md`). **This is not the Gate-B review.**
- **Boundaries observed:** Edited only `tests/r3a_oracles/compare.py`, `benchmarks/r3a/oracles/SPEC.md`, and this return file (`docs/m_next_2/handoff/SLICE_B_COMPARATOR_FIX_NEON.md`). Zero edits to `physlab/**`, `benchmarks/r3a/*.mo`, `benchmarks/r3a/oracles/cases.json`, `benchmarks/r3a/oracles/generate.py`, `benchmarks/r3a/oracles/values/**`, or `tests/test_r3a_electrical.py`. Scratch verification lives under `.physlab_tmp/m_next_2/neon_r3a_fix/`.

---

## 1. Root Cause (Confirmed)

Reproducing on `7982f9d89ec4e1ba6a321eae2f59ef97d8a6f4da` with `tests.r3a_oracles.test_r3a_oracles -v` confirmed `SLICE_B_RECORD.md` §1.2 exactly: 11/11 traps passed, 7/9 cases passed, and **E0c** and **E1** failed with:
- `E0c_LCExchange`: `KeyError 'cap.C'` while evaluating `E_elec = 0.5 * cap.C * cap.v^2 + 0.5 * ind.L * ind.i^2`
- `E1_WheatstoneBridge`: `KeyError 'src.v'` while evaluating `P_source = -src.v * src.i`

Inspecting the refined `*_init.xml` artifacts and `physlab/receipt.py::_native_run` confirmed the mechanism:
1. OMC 1.27.1 emits component parameters bound to top-level parameters (`cap(C=C_val)`, `ind(L=L_val)`, `src(V=V_src)`) in `_init.xml` with `causality="calculatedParameter"` and **no `start` attribute** on `<Real .../>`.
2. `physlab/receipt.py::_native_run` populates those values at runtime by passing `-output=<parameters>` to the compiled executable and parsing its stdout echo, which is persisted into `run_dir/math.json` (`physlab-math/1`, `provenance.evaluated_values == "run -output echo"`), not back into `refined/*_init.xml`.
3. `tests/r3a_oracles/compare.py::_load_refined_env` previously read parameters only from `_init.xml` `causality="parameter"` entries carrying `start`, so `cap.C`, `ind.L`, and `src.V` (and therefore the alias `src.v -> src.V`) were absent from the comparator's evaluation environment.
4. `benchmarks/r3a/oracles/SPEC.md` §1 also stated that observables were "evaluated through `physlab.ledger.evaluate_observables`", whereas `compare.py` directly evaluates the `cases.json` expressions via `physlab.registry.eval_expr` over the refined trajectory environment.

---

## 2. Fix and Fail-Closed Behaviour

### Code change (`tests/r3a_oracles/compare.py`)
Added `_load_math_env(run_dir, model_class, receipt)` and updated `_load_refined_env(run_dir, model_class, receipt)` to load OMC runtime-evaluated Real parameters (including `calculatedParameter` bindings) and signed Real aliases from `run_dir/math.json` and cross-check them against `run_dir/refined/<Class>_init.xml`:
- **Mandatory `physlab-math/1` verification:** Fails closed if `receipt["math"]` metadata is missing/malformed, `schema != "physlab-math/1"`, `math.json` is absent or escapes `run_dir`, its raw-byte SHA-256 disagrees with `receipt["math"]["sha256"]`, `provenance.model_class != model_class`, `provenance.evaluated_values != "run -output echo"`, or provenance invariants (`authoritative_extracted_only=True`, `contains_llm_derivations=False`) are violated.
- **Strict parameter validation:** Rejects malformed parameter entries or non-finite numeric values. Un-evaluated (`value: null`) and non-numeric (`Boolean`/`String`) parameters are never inserted into the numeric environment, so any observable expression referencing them fails closed with `KeyError`. For every `_init.xml` `causality="parameter"` `<Real start="...">` entry (when no overrides are active), disagrees between `math.json` and `_init.xml` fail closed.
- **Strict alias validation & expansion:** Validates every `math.json` alias entry (`type(sign) is int and sign in (1, -1)`), skips Boolean logical-negation aliases (`not ...`, e.g., `sw.off -> not sw.control` in `E2`/`E5`), verifies exact `(sign, target)` agreement on every Real alias between `math.json` and `_init.xml`, detects cyclic alias chains, and expands signed chains into `cols` (time series) or `values` (evaluated parameters). Unresolvable terminal targets remain absent and fail closed on reference.
- **Required `_init.xml`:** Missing `refined/<Class>_init.xml` or missing/empty `time` column in `refined/<Class>_res.csv` now also fails closed.

### Specification alignment (`benchmarks/r3a/oracles/SPEC.md` §1)
Updated the `Comparison & Tolerance Protocol` paragraph so `SPEC.md` §1 matches `compare.py` exactly: refined CSV + SHA-256-verified `run_dir/math.json` (`run -output echo`) cross-checked against `_init.xml`, with each `cases.json` observable expression evaluated directly via `physlab.registry.eval_expr` and `physlab.ledger.event_split_indices`, plus receipt observable declaration/unit verification and fail-closed guarantees.

### Scratch fail-closed negative tests (`.physlab_tmp/m_next_2/neon_r3a_fix/test_fail_closed.py`)
Verified 13 negative mutations against real `E0c`/`E1` run directories (all 13 failed closed as expected):
1. Missing `math.json`; 2. Missing `receipt["math"]`; 3. Tampered `math.json` (SHA-256 mismatch); 4. `receipt.math.path` directory traversal; 5. `provenance.evaluated_values != "run -output echo"`; 6. Wrong `provenance.model_class`; 7. `cap.C` set to `null` (`E0c` fails closed on `E_elec`); 8. `src.V` set to `null` (`E1` fails closed on aliased `P_source` / `'src.v'`); 9. Parameter disagreement between `math.json` and `_init.xml`; 10. Real alias sign disagreement between `math.json` and `_init.xml`; 11. Cyclic alias chain; 12. Unresolvable symbol in observable expression; 13. Boolean `sign=True` in alias entry.

---

## 3. Test Results

Both required commands ran cleanly from `7982f9d89ec4e1ba6a321eae2f59ef97d8a6f4da` + this fix:

1. `C:\Users\samee\miniconda3\python.exe -m unittest tests.r3a_oracles.test_r3a_oracles -v`
   - Result: **OK** (`Ran 2 tests in 37.187s` — **9/9 oracle cases** and **11/11 traps** passed).
2. `C:\Users\samee\miniconda3\python.exe -m unittest tests.test_r3a_electrical -v`
   - Result: **OK** (`Ran 7 tests in 49.088s` — `test_cases_match_independent_oracles`, `test_emf_sign_chain_in_math`, `test_rows_and_connectors`, `test_wave_gate`, `test_zero_python`, `test_unexercised_rows_verify`, `test_trap_battery` all passed).

### Case-by-case `max_abs_err / limit` for `E0c_LCExchange` and `E1_WheatstoneBridge`

#### `E0c_LCExchange`
| Observable | Unit | `max_abs_err` | `limit` | `max_abs_err / limit` | `worst_t` (s) | Status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `v_cap` | `V` | `3.12555e-05` | `4.00092e-03` | `7.81206e-03` (0.781%) | `0.31375` | pass |
| `i_ind` | `A` | `1.56279e-05` | `2.00097e-03` | `7.81016e-03` (0.781%) | `0.09375` | pass |
| `E_elec` | `J` | `4.27003e-10` | `2.00000e-04` | `2.13502e-06` (0.00021%) | `0.0025` | pass |

#### `E1_WheatstoneBridge`
| Observable | Unit | `max_abs_err` | `limit` | `max_abs_err / limit` | `worst_t` (s) | Status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `v_node_A` | `V` | `0` | `1.47300e-03` | `0` | `0.0` | pass |
| `v_node_B` | `V` | `0` | `9.93000e-04` | `0` | `0.0` | pass |
| `v_bridge` | `V` | `8.88178e-16` | `4.81000e-04` | `1.84652e-12` | `0.0` | pass |
| `i_bridge` | `A` | `2.77556e-17` | `2.02000e-05` | `1.37404e-12` | `0.0` | pass |
| `i_source` | `A` | `0` | `1.40733e-04` | `0` | `0.0` | pass |
| `Q_sink` | `W` | `0` | `1.68680e-03` | `0` | `0.0` | pass |
| `P_source` | `W` | `0` | `1.68680e-03` | `0` | `0.0` | pass |

### All 9 Cases Summary (`compare()` unchanged, worst observable per case)
| Case | Worst Observable | `max_abs_err` | `limit` | `max_abs_err / limit` | Status |
| --- | --- | ---: | ---: | ---: | --- |
| `E0a_RCCharging` | `T_cal` | `2.87315e-09` | `5.10000e-05` | `5.63363e-05` | pass |
| `E0b_RLDecay` | `T_cal` | `5.84407e-10` | `2.10000e-05` | `2.78289e-05` | pass |
| `E0c_LCExchange` | `v_cap` | `3.12555e-05` | `4.00092e-03` | `7.81206e-03` | pass |
| `E1_WheatstoneBridge` | `v_bridge` | `8.88178e-16` | `4.81000e-04` | `1.84652e-12` | pass |
| `E2_SwitchedCapShare` | `T_cal` | `2.61781e-09` | `5.10000e-05` | `5.13296e-05` | pass |
| `E3_SlidingRodPCM` | `i_res` | `3.08515e-09` | `1.30767e-03` | `2.35928e-06` | pass |
| `E4_TransformerRectifier` | `i_pri` | `5.46089e-07` | `9.79634e-04` | `5.57442e-04` | pass |
| `E5_RailGunLauncher` | `T_cal` | `5.52745e-10` | `5.10000e-05` | `1.08381e-05` | pass |
| `E5b_EmfCapCoupled` | `T_cal` | `8.44921e-10` | `4.09998e-05` | `2.06079e-05` | pass |

---

## 4. Oracle Values SHA-256 Commitments (Unchanged)

No oracle error was found; `benchmarks/r3a/oracles/values/**`, `generate.py`, and `cases.json` are **byte-identical** to `7fe851c` / `SLICE_B_ORACLES_NEON.md`:

| Values File | SHA-256 | Status |
| --- | --- | --- |
| `benchmarks/r3a/oracles/values/E0a_RCCharging.json` | `de1c125182ec785b9ebb05b3db4dd2167b507e8bdae97381816f8904e1f1734c` | unchanged |
| `benchmarks/r3a/oracles/values/E0b_RLDecay.json` | `68e423adb8ddd8b7e82acc991b4714ccb25f9bb86f250231d62a0dc97876f2d4` | unchanged |
| `benchmarks/r3a/oracles/values/E0c_LCExchange.json` | `d6c64579b859848284e71702eaf2d9319e329c60a012116b9b49d895dd28ba5a` | unchanged |
| `benchmarks/r3a/oracles/values/E1_WheatstoneBridge.json` | `97cf75fbc28a4f2d815f88e51e38eeb8bdf595818f7aa8a30d9abeae698886de` | unchanged |
| `benchmarks/r3a/oracles/values/E2_SwitchedCapShare.json` | `b15ee287de99b8201d40bc7109ca34879910a4fd4c1a2fdc7ea502cbb6f44911` | unchanged |
| `benchmarks/r3a/oracles/values/E3_SlidingRodPCM.json` | `9aef18909b77aa646f0ba46f5271bfe508855eb0047fe9c0e08e59e2e62bf43a` | unchanged |
| `benchmarks/r3a/oracles/values/E4_TransformerRectifier.json` | `22b74850bbab9d92dc3b4d7f79afa8eb0d81c23ffbe09fc2d45cad46d73d8b58` | unchanged |
| `benchmarks/r3a/oracles/values/E5_RailGunLauncher.json` | `4543f81ca41151ec5d3f212c320d97bdfd41637caaa3695eeec667154e71479c` | unchanged |
| `benchmarks/r3a/oracles/values/E5b_EmfCapCoupled.json` | `0bae4550a640553ff9e5271925a27266fe9673c2867cb00f33a155432b1938c4` | unchanged |

---

## 5. Optional Non-Binding Comments on `SLICE_B_RECORD.md` §4

*(Non-binding advisory input only; formal evaluation belongs to the separate fresh-context exact-commit Gate-B review.)*

- **G-1 (Expected test updates):** The three assertion updates (`active_wave` 1→2, Resistor admission replacing W3-E01 stub, `Pin` `reference_required`) are direct consequences of activating Wave 2 and preserving wave-gate coverage in `test_r3a_electrical.RegistryR3a.test_wave_gate`.
- **G-2(a) (`^` vs `**` in `Transformer` bound) & Advisory N-5:** Strongly endorse logging **N-5** for the post-Gate-B kernel close-out alongside `N-1..N-3`. Silent skipping of unparseable registry `bounds` in both Layer A (`A-08`) and `resolved_bounds` (`B-04`) is a real fail-open hazard in registry data validation; failing closed at registry load (e.g., `RF-TOOLCHAIN` / `ValueError`) will eliminate an entire class of silent data typos. (Also note: `SPEC.md` §3 reminder wrote `L1 * L2 > M ** 2`; Modelica syntax `L1 * L2 > M ^ 2` is the right spelling for Layer A.)
- **G-2(b) (`IdealTransformer` `Lm1`) & G-2(c) (`E4` `Interval=1e-4`):** Both look clean and well-motivated under C-05 (grid hints and `W-PARAM-START` hygiene), and worth documenting cleanly in the Gate-B report / v1.2 addendum.
- **G-3 (`self_short_ok = true` on `Transformer` / `IdealTransformer`):** Good transparent disclosure of the coarse tradeoff (allowing shared-ground `n1`–`n2` at the cost of A-10b no longer catching `p1`–`n1` self-short). Worth considering port-group-aware self-short checking (`A-10b` scoped per `port_groups` entry rather than whole-component) as a future post-Gate-B enhancement alongside N-5.
- **G-4 (EMF witness test):** Matching constitutive equation shape and the `emf.fElectrical -> emf.f` (`sign: -1`) alias chain is more robust to OMC's alias-representative choice than asserting a single algebraic spelling.
