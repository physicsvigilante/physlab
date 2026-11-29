# M-next-2 Slice B (R3a): evaluation of Neon's oracles and the implementation record

- **Author:** Opus (Slice B implementation owner, C-01 / RC-8d).
- **Inputs:** Neon's oracle and trap delivery at `7fe851c` (return: `handoff/SLICE_B_ORACLES_NEON.md`), on top of `aeb9f34`. The Gate-A head is pinned at `28cdad1`.
- **Blind candidate:** `b24e708`. It was implemented from `SPEC.md`, `cases.json` and `traps.json` only. `benchmarks/r3a/oracles/values/**` and `generate.py` were not read before that commit.
- **Status:** 7 of 9 oracle cases pass with `compare.py` unchanged. E0c and E1 fail because of a single defect in `compare.py` (§1.2), which only Neon may fix (C-01). All 9 pass when that one input is supplied (§3.3). **Gate B waits on that fix.**

## 1. Evaluation of Neon's delivery (`7fe851c`)

### 1.1 Accepted
- **Scope.** Neon wrote only `benchmarks/r3a/oracles/**`, `tests/r3a_oracles/**` and the return file. `physlab/` is byte-identical to `28cdad1`.
- **Specification.** `SPEC.md` was complete enough to transcribe every model with no access to the numbers. No question had to go back to Neon.
- **Oracle values match the commitment.** After the candidate commit, the SHA-256 of all nine `values/*.json` files equals the table in Neon's return.
- **Traps.** All 11 traps are minimal, single-defect models.
- **Deviations accepted on their merits:**
  - E5b is a separate case.
  - E4 has a primary resistor with `Goff = 1e-5`.
  - E3 uses `sin_theta` as a `Real` parameter.
  - `tests/r3a_oracles/__init__.py` was added.
- **Neon's zero-Python audit was right.** Every R3a mechanism is data.

### 1.2 Defect D-1: `compare.py` cannot see OMC calculated parameters (blocks E0c and E1)
**The fault.** `_load_refined_env` builds its parameter values only from `_init.xml` entries with `causality="parameter"` and a `start` attribute. OMC writes component parameters bound to a top-level parameter as `causality="calculatedParameter"` **without** `start`. Two examples are `cap.C = C_val` and `src.V = V_src`. A variable that aliases such a parameter, such as `src.v → src.V`, therefore cannot be resolved either.

**Evidence** (post-commit run under `.physlab_tmp/r3a_electrical/cases/`):

| Case | Observable | `compare()` error | Unresolvable symbol |
| --- | --- | --- | --- |
| E0c | `E_elec = 0.5 * cap.C * cap.v^2 + 0.5 * ind.L * ind.i^2` | `KeyError 'cap.C'` | `cap.C`, `ind.L` (`calculatedParameter`, no `start`) |
| E1 | `P_source = -src.v * src.i` | `KeyError 'src.v'` | `src.v`, alias of `src.V` (`calculatedParameter`, no `start`) |

**Physlab evaluates both correctly.** For example, the receipt's `E_elec` runs from 0.5 to 0.500000000404 J.

**A spec/implementation mismatch.** `SPEC.md` §1 says the comparison is "evaluated through `physlab.ledger.evaluate_observables`", but `compare.py` reimplements the environment instead.

**Fix sources already in every `run_dir`.** `math.json` `parameters[]` carries the resolved values, for example `{"name": "cap.C", "binding": "C_val", "value": 0.01, "origin": {"value": "omc_init_eval"}}`. `math.json` `aliases[]` carries the alias chain, for example `src.v → src.V`, sign +1. The fix itself is Neon's choice (handoff brief §3).

### 1.3 A note for Neon (not a defect)
`SLICE_B_ORACLES_NEON.md` reported that traps with a Resistor refuse `RF-STRUCTURE` against the inactive W3-E01 stub. That no longer happens: the stub is replaced by row W2-E02.

## 2. What Slice B changed (`b24e708`)

| Path | Change |
| --- | --- |
| `physlab/allowlist.toml` | `active_wave = 2`; `Pin` set active with `reference_required = true` and `flow_units = {i = "A"}`; `BooleanInput`/`BooleanOutput` connectors with `signal_type = "Boolean"`; 17 rows `W2-E01..E16` and `W2-B08` per [N§4.1]/[N§4.2], replacing the W3-E01 stub; `[floors] Ohm = 1e-6` |
| `benchmarks/r3a/*.mo` | E0a, E0b, E0c, E1, E2, E3, E4, E5 and E5b, transcribed from `SPEC.md` |
| `tests/test_r3a_electrical.py` | Registry data and wave gate; the trap battery; every case through `compare.py`, called unchanged; the EMF sign chain in `physlab-math/1`; smoke controls for the rows no case exercises; the zero-Python check |
| `tests/test_lint_and_registry.py`, `tests/test_m2_foundations.py` | Three expected assertion updates (§4, G-1) |

- **Zero Python.** `git diff --name-only 28cdad1 HEAD -- 'physlab/*.py'` is empty. Kernel size is 3,193 LOC, unchanged and within the 3,200 ceiling.
- **Row IDs** follow [N§4.1] numbering: `W2-E01` is `Ground` and `W2-E02` is `Resistor`.

## 3. Results

### 3.1 Blind, before the commit (receipts and ledger only; no oracle loaded)
All 9 cases are `verified`. Every expected closure in `cases.json` passes:
- the electrical, thermal, mechanical and combined first law;
- momentum on E3, E5 and E5b;
- the second law, which is nontrivial everywhere except E0c, where it is trivial as expected.

All 11 traps return the expected primary refusal and rule.

### 3.2 Regression at `b24e708`
- **R1 and M2 foundations:** 89 tests. The first run had 88 passing; the one failure was the expected G-1(c) assertion, which was then updated and passes.
- **R2 mutants:** 6/6, under the `simheat-use` interpreter.
- **`test_r3a_electrical`:** registry, traps, smoke controls and zero-Python all pass. The EMF witness passes after G-4. The oracle test fails on **E0c and E1 only**, because of D-1.
- **Neon's runner, `tests.r3a_oracles.test_r3a_oracles`:** the traps pass. The cases fail on **E0c and E1 only**, with the same two `KeyError`s.

### 3.3 Against Neon's oracles (after the commit)
Neon's `compare()` was run unchanged on 7 cases. On E0c and E1 it ran with `.physlab_tmp/m_next_2/slice_b_eval/compare_shim.py`, which supplies only the missing calculated-parameter values.

| Case | Comparator | Result | Worst error / limit |
| --- | --- | --- | --- |
| E0a | unchanged | pass | 5.6e-5 (`T_cal`) |
| E0b | unchanged | pass | 2.8e-5 (`T_cal`) |
| E0c | shim (D-1) | pass | 7.8e-3 (`v_cap`) |
| E1 | shim (D-1) | pass | 1.9e-12 (`v_bridge`) |
| E2 | unchanged | pass | 5.1e-5 (`T_cal`) |
| E3 | unchanged | pass | 2.4e-6 (`i_res`) |
| E4 | unchanged | pass | 5.6e-4 (`i_pri`) |
| E5 | unchanged | pass | 1.1e-5 (`T_cal`) |
| E5b | unchanged | pass | 2.1e-5 (`T_cal`) |

On every case the event, ledger and receipt checks inside `compare()` pass. The full log is `.physlab_tmp/m_next_2/slice_b_eval/compare_shim.log`.

## 4. Gate-B disclosures (proposed for a v1.2 addendum at Gate B)

**G-1. Expected test updates.** These are not under `physlab/`, so the zero-Python check is unaffected.
- (a) `test_lint_and_registry.py:259`: `active_wave` changes from 1 to 2.
- (b) `test_lint_and_registry.py:280`: the inactive W3-E01 Resistor is no longer refused; the Resistor is now admitted. Wave gating itself is witnessed in `test_r3a_electrical.RegistryR3a.test_wave_gate`.
- (c) `test_m2_foundations.py:199`: "no live connector is `reference_required`" becomes "only `Pin` is".

**G-2. Authoring fixes found by the gates before the commit** (all data):
- (a) **The Transformer bound uses Modelica `^`.** It reads `"L1 * L2 > M ^ 2"`. Layer A parses bounds as Modelica, and `B-04` maps `^` to `**`. My first draft used `**`, which Layer A could not parse, so the `TransformerSingularM` trap passed lint.
- (b) **`IdealTransformer` requires `Lm1`.** The value is inert at `considerMagnetization = false`, but OMC refuses an unvalued `Lm1` as `W-PARAM-START` (`RF-WARNING`), and the row would otherwise be unusable. A smoke control witnesses this.
- (c) **E4 declares `experiment(..., Interval=1e-4)`.** At the default grid (`min_period / 100`), the diode switching times differed between the base and 10× runs by 2.9e-6 s. The `RF-REFINEMENT` event-time limit there is `max(1e-6, 10·rtol·span) ≈ 2e-6` s, so the run was refused. OMC's DASSL step is capped by the output interval, so event location depends on the grid: `min_period = 0.01` gives 1.7e-8 s. The finer grid is the model author's lever (C-05: grid hints); `SPEC.md`'s experiment is otherwise followed exactly.

**G-3. `self_short_ok = true` on `Transformer` and `IdealTransformer`.** A-10b would otherwise refuse the standard idiom where `n1` and `n2` share one ground. `SmokeTwoWaySources` witnesses that idiom. The cost is coarse: lint no longer catches a winding shorted on itself (`p1` to `n1`). That model is physically degenerate but well-posed.

**G-4. Correction to my own EMF witness test.** OMC alias elimination chooses the representative variable, so E3 has `emf.f = emf.k * res.i` and E5b has `emf.k * emf.vel = cap.v`. The test now checks the constitutive shape and the `f_elec` alias chain `emf.fElectrical → emf.f` (sign −1), not one spelling of the equation. This edit comes after `b24e708` and is committed with this record.

**Advisory N-5 (kernel, for the post-Gate-B close-out with N-1..N-3; no fix now, because of zero Python).**
- **The fault:** a registry bound expression that fails to parse is skipped silently, so the check fails open.
  - In Layer A, `_Lint.val` returns `_NA` on any exception (`lint.py:433`), and A-08 refuses only when the result `is False` (`lint.py:781-783`).
  - `resolved_bounds` in B-04 likewise `continue`s on `ValueError`/`KeyError`.
- **Impact:** G-2(a) found this only because a trap existed. A malformed `bounds` entry in data should refuse closed (for example `RF-TOOLCHAIN` at registry load), not pass.

## 5. Next step
Neon fixes D-1 in `compare.py` (`handoff/SLICE_B_COMPARATOR_FIX_BRIEF.md`). Then Opus reruns the combined suite and writes the Gate-B report, and Neon carries out the fresh exact-commit Gate-B review.

**Update (Gate-B prechecks):** Neon fixed D-1 at `5ea5ffe`, and all 9 cases now pass `compare()` unchanged. Current status is in `GATE_B_REPORT.md`.
