# R1a Empirical OpenModelica 1.27.1 + MSL 4.1.0 Runtime Findings

- **Host & Toolchain:** OpenModelica `v1.27.1 (64-bit)`, `omc.exe` SHA-256 `461af7f3a8ea20252fa1659902206598739c49f5f5114617a6d8751173bf1da5`, offline bundled MSL 4.1.0 archive SHA-256 `e1c9f6da69f089328917e6ec2b147f4dbf4730eec8683addfe727be40f6ba5e6`.
- **Isolation Verified:** Zero network index downloads; zero writes outside `physlab\.physlab_tmp\`; `sim_fl` (`55` porcelain), `sim_therm` (`0`), and `multiphysics` (`0`) verified untouched before and after execution.

---

## 1. Empirical Runtime Discoveries (Closing `[OMC-H]` Hypotheses)

1. **`Trap T23` — Zero-Mass `FluidHeatFlow.Components.Pipe(m=0, useHeatPort=true)` Division-by-Zero Tearing Bug:**
   - Passing non-final `tapT=1.0` causes OMC 1.27.1 to treat `pipe.tapT` as a runtime parameter, tear the nonlinear algebraic thermal loop by solving `pipe.dT = (pipe.T - pipe.T_q) / (sign(pipe.volumeFlow) * (1.0 - pipe.tapT))`, and divide by `1.0 - 1.0 = 0.0` at initialization (`pipe.T_a = inf/nan`).
   - **Fix verified live:** Declaring **`final tapT=1.0`** causes OMC to evaluate `1 - 1 = 0` structurally (`T_q = T`), solving `HeatedPipeFHF` to `5.7e-14 K` (`100 kPa`) and `0.0 K` (`80 kPa`). `allowlist.toml` / `G-lint` MUST require `final tapT = 1` on `FluidHeatFlow.Components.Pipe`.
2. **MSL 4.1.0 Exact Parameter Spellings Verified Live:**
   - `FluidHeatFlow.Components.OpenTank`: tank height parameter is **`hTank`** (not `height`).
   - `FluidHeatFlow.Media.Medium`: thermal conductivity and kinematic viscosity fields are **`lambda`** and **`nu`** (MSL 4.x spelling, not 3.x `lamda`/`nue`).
3. **OMC Constant-Parameter Folding:**
   - Variables that depend solely on parameters (zero time-varying inputs) are promoted by OMC 1.27.1 to `causality="calculatedParameter"` in `*_init.xml` and omitted from `*_res.csv`. `physlab/omc.py` includes `read_init_xml_values` for scalar start/parameter inspection.
4. **Live Confirmation of MSL 4.1.0 `SimpleAir.setState_psX` Bug (`Media/package.mo:6280-6281`):**
   - At `p/p_ref = 0.8`, `T = 300 K`: `setState_psX` recovers **`T = 4.86e-26 K`** (confirmed bug); at `p/p_ref = 1.0` it masks the bug (`300.000 K`); `setState_phX` recovers `300.0 K` (`err = 0.0 K`).
5. **`--unitChecking` & Introspection APIs Verified Live:**
   - `setCommandLineOptions("--unitChecking")` catches `p = T` (`Pa` vs `K`) with explicit `"Warning: The following equation is INCONSISTENT due to specified unit information"`.
   - `getConnectionCount(...)` returns exact count (`9` on `DampedThermal`). Note that OMC scripting `getComponents(...)` returns a list (not an array for `size(..., 1)`), and `length(...)` is not a global MOS builtin (`stringLength(...)` is used for strings).
6. **Benign MSL Warning Baseline:**
   - `B1_DampedThermal` emits **0 warnings**.
   - `B2_SweptGas` and all three `B3_FluidNetworks` models emit **exactly 1 identical benign MSL-origin warning**:
     `Warning: The model contains alias variables with redundant start and/or conflicting nominal values. It is recommended to resolve the conflicts, because otherwise the system could be hard to solve. To print the conflicting alias sets and the chosen candidates please use -d=aliasConflicts.`
   - All other OMC warnings remain fatal in `Layer B` unless explicitly classified by evidence.

---

## 2. Pure-MSL `R1a` Benchmark Qualification Summary (All 11 Simulations Passed)

| Benchmark & Case | OMC `ok` | Closed-Form / Physical Metric | Measured Error |
| --- | --- | --- | --- |
| `B1` Adiabatic (`G=0, Gr=0`) | `true` (0 warn) | `max |x - x_exact|`, `max |T - T_exact|` | `1.19e-8 m`, `7.70e-8 K` |
| `B1` Conduction (`G=0.2, Gr=0`) | `true` (0 warn) | `max |T - T_modal_exact|` | `7.07e-8 K` |
| `B1` Radiation (`G=0.2, Gr=0.15`) | `true` (0 warn) | Energy balance `|ΔE_M - (CΔT + ∫L dt)|`; linear envelope; cooler than cond. | `7.84e-8 J`, `envelope_ok=true`, `cooler=true` |
| `B2` Adiabatic `SweptVolume` | `true` (1 MSL alias warn) | `max |Δp|/p_i`, `max |ΔT|`, `|Δm|/m` | `1.94e-8`, `1.79e-6 K`, `3.31e-9` |
| `B2` Isothermal `SweptVolume` (`DynamicFreeInitial`) | `true` (1 MSL alias warn) | `max |Δp|/p_i`, `max |T - 320|` | `1.77e-8`, `0.0 K` |
| `B2` Finite-wall forced cycle work | `true` (1 MSL alias warn) | `|W_cycle - π b² Im K(iω)| / |W_exact|` | `3.79e-5` (`5.2068e-5` vs `5.2066e-5 J`) |
| `B2` Finite-wall free motion | `true` (1 MSL alias warn) | Thermal decay amplitude (`1.00e-4` → `1.74e-6 m`) | `decayed_thermally=true` |
| `B3` Primary FHF Drain (`frictionLoss=1, m=0`, gauge `0 Pa`) | `true` (1 MSL alias warn) | `max |h - h_ex|`, `max |T - T_ex|`, `|t_cut - t_ex|`, effluent `ΔT_0` | `5.55e-16 m`, `2.84e-13 K`, `2.44e-11 s`, `2.342256 mK` (exact!) |
| `B3` `Fluid` Comparator (`Av = sqrt(2)*Cd*a`, hydraulic-only) | `true` (1 MSL alias warn) | `max |h - h_ex|`, `|t_cut,Fluid - t_cut,FHF|` | `7.31e-9 m`, `1.38e-6 s` |
| `B3` Heated Pipe (`+100/0 kPa`, `final tapT=1`) | `true` (1 MSL alias warn) | `|q - q_ex|`, `|T_out - T_ex|` | `0.0`, `5.68e-14 K` |
| `B3` Heated Pipe (`+80/0 kPa`, `final tapT=1`) | `true` (1 MSL alias warn) | `|q - q_ex|`, `|T_out - T_ex|` | `0.0`, `0.0 K` |
