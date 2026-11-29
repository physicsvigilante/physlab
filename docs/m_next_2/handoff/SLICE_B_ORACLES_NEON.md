# Slice B (R3a) Independent Oracles & Traps Return — Neon

- **Author:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as **independent oracle and trap author** for PhysLab M-next-2 Slice B (`R3a: Electrical.Analog + TranslationalEMF + BooleanStep`) under Contract C-01 (`RC-8d`), C-05, and Multiagent Framework v0.2.
- **Base commit (`ORACLE_BASE`):** `aeb9f34643a5a29582482b47c7071ad28d5b21e2` (verified via `git rev-parse HEAD` before starting; clean tree).
- **Independence & isolation compliance:**
  - Every oracle value was derived strictly from first-principles physics, pinned MSL 4.1.0 source (`.physlab_tmp/omc_env/roam/.openmodelica/libraries/MSL-4.1.0/`), and independent `mpmath` / `SciPy` / `NumPy` numerics. **Zero** oracle numbers were derived from `physlab` or `OMC` output.
  - No Opus conversation was read; no edits were made to `physlab/**`, `benchmarks/r3a/*.mo`, `tests/test_r3a_electrical.py`, `.physlab_tmp/r2_escrow/`, or any protected repository.
  - Blinding protocol preserved: `benchmarks/r3a/oracles/SPEC.md`, `benchmarks/r3a/oracles/cases.json`, and `tests/r3a_oracles/traps.json` contain complete model transcription specifications and **no** oracle numerical series.

> **Prior-Endorsement Disclosure (Contract C-01 / Multiagent Framework v0.2):**
> Neon authored the R3a scope and benchmark/trap design in Round 0 (`docs/m_next_2/neon_m2_r0_contract_proposal.md` §4), reviewed and endorsed the frozen M-next-2 contract (`docs/m_next_2/CONTRACT.md`), and authored the Gate-A PASS re-review (`docs/m_next_2/handoff/GATE_A_REREVIEW_NEON.md`). Neon is a non-author of the Slice B implementation (`allowlist.toml` R3a rows, `benchmarks/r3a/*.mo`, and `tests/test_r3a_electrical.py`).

---

## 1. Delivered File List

### Oracle Specifications, Generator & Values (`benchmarks/r3a/oracles/**`)
- `benchmarks/r3a/oracles/SPEC.md` — Complete W1-compose transcription specification for all 9 cases (`E0a`, `E0b`, `E0c`, `E1`, `E2`, `E3`, `E4`, `E5`, `E5b`), MSL sign conventions, comparison protocol, and zero-Python audit.
- `benchmarks/r3a/oracles/cases.json` — Machine-readable specification for all 9 cases (`id`, `model_file`, `class`, `mode`, `allow_pack`, `stop_time`, `min_period`, `rtol`, `observables`, `oracle`, `tolerance`, `ledger_expectations`).
- `benchmarks/r3a/oracles/generate.py` — Deterministic standalone generator (`NumPy`, `SciPy`, `mpmath` only; zero `physlab`/`OMC` imports). Verified byte-for-byte reproducible under `C:\Users\samee\miniconda3\envs\simheat-use\python.exe`.
- `benchmarks/r3a/oracles/values/E0a_RCCharging.json`
- `benchmarks/r3a/oracles/values/E0b_RLDecay.json`
- `benchmarks/r3a/oracles/values/E0c_LCExchange.json`
- `benchmarks/r3a/oracles/values/E1_WheatstoneBridge.json`
- `benchmarks/r3a/oracles/values/E2_SwitchedCapShare.json`
- `benchmarks/r3a/oracles/values/E3_SlidingRodPCM.json`
- `benchmarks/r3a/oracles/values/E4_TransformerRectifier.json`
- `benchmarks/r3a/oracles/values/E5_RailGunLauncher.json`
- `benchmarks/r3a/oracles/values/E5b_EmfCapCoupled.json`

### Comparator, Traps & Runner (`tests/r3a_oracles/**`)
- `tests/r3a_oracles/__init__.py`
- `tests/r3a_oracles/compare.py` — `compare(case: dict, receipt: dict, run_dir: Path) -> dict` implementing `|sim - oracle| <= a_z + 2e-4 * S_z`, event-aware span interpolation (never interpolating across discontinuous switch jumps), `_init.xml` alias expansion, equilibrium comparison, and `ledger_expectations` verification.
- `tests/r3a_oracles/traps.json` — Machine-readable manifest for all 11 C-05 traps with C-06 primary `expected_refusal` and `expected_rule`.
- `tests/r3a_oracles/traps/CapUninit.mo` (`RF-INIT` / `B-07`)
- `tests/r3a_oracles/traps/IndUninit.mo` (`RF-INIT` / `B-07`)
- `tests/r3a_oracles/traps/EmfCapDoubleInit.mo` (`RF-INIT` / `B-07`)
- `tests/r3a_oracles/traps/FloatingSecondary.mo` (`RF-DATUM` / `A-09`)
- `tests/r3a_oracles/traps/MissingGround.mo` (`RF-DATUM` / `A-09`)
- `tests/r3a_oracles/traps/SwitchNoHeatPort.mo` (`RF-MODIFIER-BANNED` / `A-07`)
- `tests/r3a_oracles/traps/SwitchZeroRon.mo` (`RF-BOUND` / `A-08`)
- `tests/r3a_oracles/traps/TransformerSingularM.mo` (`RF-BOUND` / `A-08`)
- `tests/r3a_oracles/traps/SelfShortedResistor.mo` (`RF-PORT` / `A-10b`)
- `tests/r3a_oracles/traps/RealToBooleanSignal.mo` (`RF-STRUCTURE` / `A-04`)
- `tests/r3a_oracles/traps/VariableCapacitorBanned.mo` (`RF-ALLOWLIST` / `A-02`)
- `tests/r3a_oracles/test_r3a_oracles.py` — Unittest runner executing all 11 traps and all 9 benchmark cases via `compare(...)` (fails loudly today before Slice B implementation; never skips silently).

### Return Document
- `docs/m_next_2/handoff/SLICE_B_ORACLES_NEON.md` (this file).

---

## 2. Oracle Values SHA-256 Commitment

Recorded directly from `benchmarks/r3a/oracles/values/*.json` after verifying byte-for-byte determinism across repeated runs of `generate.py`:

| Values File | SHA-256 |
| --- | --- |
| `benchmarks/r3a/oracles/values/E0a_RCCharging.json` | `de1c125182ec785b9ebb05b3db4dd2167b507e8bdae97381816f8904e1f1734c` |
| `benchmarks/r3a/oracles/values/E0b_RLDecay.json` | `68e423adb8ddd8b7e82acc991b4714ccb25f9bb86f250231d62a0dc97876f2d4` |
| `benchmarks/r3a/oracles/values/E0c_LCExchange.json` | `d6c64579b859848284e71702eaf2d9319e329c60a012116b9b49d895dd28ba5a` |
| `benchmarks/r3a/oracles/values/E1_WheatstoneBridge.json` | `97cf75fbc28a4f2d815f88e51e38eeb8bdf595818f7aa8a30d9abeae698886de` |
| `benchmarks/r3a/oracles/values/E2_SwitchedCapShare.json` | `b15ee287de99b8201d40bc7109ca34879910a4fd4c1a2fdc7ea502cbb6f44911` |
| `benchmarks/r3a/oracles/values/E3_SlidingRodPCM.json` | `9aef18909b77aa646f0ba46f5271bfe508855eb0047fe9c0e08e59e2e62bf43a` |
| `benchmarks/r3a/oracles/values/E4_TransformerRectifier.json` | `22b74850bbab9d92dc3b4d7f79afa8eb0d81c23ffbe09fc2d45cad46d73d8b58` |
| `benchmarks/r3a/oracles/values/E5_RailGunLauncher.json` | `4543f81ca41151ec5d3f212c320d97bdfd41637caaa3695eeec667154e71479c` |
| `benchmarks/r3a/oracles/values/E5b_EmfCapCoupled.json` | `0bae4550a640553ff9e5271925a27266fe9673c2867cb00f33a155432b1938c4` |

---

## 3. Oracle Method & Independent Cross-Check Summary

| Case | Mode | Points | Primary Method | Independent Cross-Check |
| --- | --- | ---: | --- | --- |
| `E0a_RCCharging` | `simulate` | 201 | Analytic closed form (`mpmath`, 50 digits) | SciPy `DOP853` (`rtol=1e-12, atol=1e-14`): max err `1.01e-11`; First Law err `2.84e-12 J` |
| `E0b_RLDecay` | `simulate` | 201 | Analytic closed form (`mpmath`, 50 digits) | SciPy `DOP853` (`rtol=1e-12, atol=1e-14`): max err `5.87e-12`; First Law err `1.13e-12 J` |
| `E0c_LCExchange` | `simulate` | 401 | Analytic closed form (`mpmath`, 50 digits) | SciPy `DOP853` (`rtol=1e-12, atol=1e-14`): max err `2.02e-11`; First Law err `0.0 J` |
| `E1_WheatstoneBridge` | `equilibrium` | 1 | Exact Kirchhoff nodal solve (`mpmath`, 50 digits) | NumPy `linalg.solve`: max err `1.78e-15 V`; power balance err `2.14e-50 W` |
| `E2_SwitchedCapShare` | `simulate` | 202 | Piecewise analytic (`mpmath`, 50 digits) with exact event split at `t_sw = 0.1 s` | SciPy `Radau` (`rtol=1e-12, atol=1e-14`): max err `6.79e-13`; First Law err `2.83e-12 J` |
| `E3_SlidingRodPCM` | `simulate` | 303 | SciPy `Radau` (`rtol=1e-12, atol=1e-14`) piecewise across exact state events (`H=0`, `H=m*L`) | SciPy `DOP853`: max err `2.10e-11`, event-time diff `5.06e-14 s`; closed-form plateau check `1.73e-13 m/s` / `1.65e-12 J`; First Law err `8.00e-13 J` |
| `E4_TransformerRectifier` | `simulate` | 608 | SciPy `Radau` (`rtol=1e-12, atol=1e-14`) + analytic Jacobian piecewise across 7 exact diode events (`-i2 = Goff*Vknee`) | SciPy `BDF`: max err `1.22e-10 A`, event-time diff `1.56e-13 s`; quadrature First Law err `2.83e-8 J` |
| `E5_RailGunLauncher` | `simulate` | 202 | Piecewise analytic (`mpmath`, 50 digits) with exact event split at `t_sw = 0.1 s` | SciPy `DOP853` (`rtol=1e-12, atol=1e-14`): max err `1.03e-11`; First Law err `2.84e-12 J` |
| `E5b_EmfCapCoupled` | `simulate` | 201 | Analytic closed form (`mpmath`, 50 digits) for index-2 reduced effective mass `m_eff = m + C*k^2` | SciPy `DOP853` (`rtol=1e-12, atol=1e-14`): max err `1.92e-12`; First Law err `2.25e-12 J` |

---

## 4. Capability Gaps & Zero-Python Hypothesis Assessment

- **Flagged Slice-A Python capability gaps:** **None.** Static inspection of `physlab/lint.py`, `physlab/ledger.py`, `physlab/receipt.py`, `physlab/registry.py`, and `physlab/equations.py` at `aeb9f34643a5a29582482b47c7071ad28d5b21e2` confirms that all 9 benchmark cases and all 11 traps are expressible using existing Slice-A generic machinery (`DATUM-REF` with `port_groups`, signal-type enforcement, 5-role ledger dispatch, connector-driven KCL, `finite_resistance_ok`, `potential_lock`, and `B-07` initialization authority).
- **TOML data reminders for Slice B (0 Python LOC):**
  1. Add `"Ohm" = 1e-6` (and remaining electrical units per `[N§1.3]`) to `[floors]` in `physlab/allowlist.toml`.
  2. Activate `Pin` (`status = "active"`, `flow_units = { i = "A" }`, `reference_required = true`), add `BooleanInput`/`BooleanOutput` (`signal_type = "Boolean"`), and raise `active_wave = 2`.
  3. Key `Transformer`'s `L1 * L2 > M ** 2` bound on `"M"` per Addendum A-6(iii).
- **Pre-Slice-B verification notes:**
  - All 11 trap fixtures parse cleanly through `physlab.lint.lint_file(..., run_layer_b=False, mode="simulate")` with 0 syntax/trace/structure errors and 0 advisories (`A-06d`/`A-12c`). Today they refuse with `RF-ALLOWLIST` (or `RF-STRUCTURE` solely on traps containing `Resistor` because the pre-Slice-B inactive `W3-E01` seam stub omits `heatPort` from its `ports` list).
  - Running `tests/r3a_oracles/test_r3a_oracles.py` today executes cleanly and fails loudly (19/20 subtests fail as expected before Slice B; `VariableCapacitorBanned` already passes `RF-ALLOWLIST` / `A-02`).
  - `tests/r3a_oracles/compare.py` was independently verified in scratch (`.physlab_tmp/m_next_2/neon_r3a_oracles/verify_comparator.py`) against synthetic exact runs, `_init.xml` alias expansion, equilibrium runs, discontinuous event splits, missing events, sign flips, and ledger-expectation failures.

---

## 5. Deviations from C-05 / `[N§4.3]` (with Reasons)

1. **`E5b_EmfCapCoupled` split out as a dedicated 9th case:** `[N§4.3]` described `E5` as the switched capacitor rail-gun launcher "(plus parallel-`Capacitor` + `TranslationalEMF` index-2 coupled variant `EmfFixed`)". Delivering `E5_RailGunLauncher` and `E5b_EmfCapCoupled` as two separate cases keeps every case single-model and ensures `EmfFixed` (the positive control for `init.required = []` pairing with trap `EmfCapDoubleInit`) has its own exact analytic oracle and ledger verification.
2. **`E4_TransformerRectifier` primary winding resistor and `Goff = 1e-5 S`:** Added a `2.0 Ohm` primary winding resistor (`r_pri`, using the admitted `Resistor` row) so primary magnetizing current decays cleanly without unbounded DC drift, and set `IdealDiode` `Goff = 1e-5 S` (MSL default, within `0 <= Goff <= 1e-5`) so the secondary remains a smooth, non-singular, continuous index-1 ODE across all 7 diode switching events.
3. **`E3_SlidingRodPCM` incline parameter `sin_theta = 0.5`:** Because `sin` is not in `[meta.expr].functions` in `physlab/allowlist.toml`, the 30-degree rail incline is parameterized as `parameter Real sin_theta = 0.5;` (`F_grav = m_rod * g_acc * sin_theta`) rather than calling `sin(...)` in a parameter expression.
4. **`tests/r3a_oracles/__init__.py` added:** Minimal package marker so `from tests.r3a_oracles.compare import compare` resolves uniformly across `unittest` and `pytest`.
