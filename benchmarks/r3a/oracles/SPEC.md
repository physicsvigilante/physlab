# PhysLab M-next-2 Slice B (R3a) Benchmark & Oracle Specification

- **Author:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, independent oracle and trap author under Contract C-01 / RC-8d and C-05).
- **Base commit:** `aeb9f34643a5a29582482b47c7071ad28d5b21e2`.
- **Blinding notice:** This specification and [`cases.json`](cases.json) contain **no oracle numerical outputs**. Every benchmark model `benchmarks/r3a/<Id>.mo` can be transcribed directly from this specification without reading `benchmarks/r3a/oracles/values/*.json` or `benchmarks/r3a/oracles/generate.py`.

---

## 1. Common Authoring Rules & Sign Conventions

Every benchmark model MUST be authored as a **W1-compose** Modelica model:
- Top-level `parameter` declarations for every numerical model parameter (SI values and `Modelica.Units.SI.*` types, or `Real`/`Boolean` where dimensionless/boolean).
- `connect(...)`-only `equation` section (no authored algebraic or differential equations).
- `annotation(__multiphysics(source=..., assumptions={...}, observables={Observable(name=..., expr=..., unit=..., convention=...)}), experiment(StartTime=0, StopTime=...), uses(Modelica(version="4.1.0")));`.
- Strict compliance with C-05 and `[N§4.2]` R3a clauses:
  - `Resistor`, `IdealClosingSwitch`, `IdealOpeningSwitch`, `IdealTwoWaySwitch`, and `IdealDiode` all declare `useHeatPort = true` and connect `heatPort` to a thermal component;
  - Switches and diodes satisfy `Ron > 0` and `0 <= Goff <= 1e-5` (and `Vknee >= 0` on `IdealDiode`);
  - `Resistor` satisfies `R > 0`, `T_ref >= 150` K (`cryogenic`-waivable), `useHeatPort = true`;
  - Every galvanic electrical island contains a `Modelica.Electrical.Analog.Basic.Ground` (`DATUM-REF`);
  - `Capacitor`, `Inductor`, and `Transformer` initialization follows `init.required = []` in Layer A with `B-07` (`W-INIT-UNDER`/`W-INIT-OVER`) as authority;
  - Only the 17 R3a rows (`E01`–`E16`, `B08`) plus Wave-1 active/pack rows are used (no `[N§4.2.6]` exclusions).

### MSL 4.1.0 Sign Conventions (Authoritative)
All physical connector flows follow MSL's **positive into component** convention:
1. **`OnePort` (`Resistor`, `Capacitor`, `Inductor`, `ConstantVoltage`, `SineVoltage`, `IdealClosingSwitch`, `IdealDiode`):** `v = p.v - n.v`, `i = p.i = -n.i` (positive current flows from pin `p` to pin `n` inside the component). Therefore:
   - Passive / dissipative elements have `v * i >= 0` when absorbing power;
   - Voltage sources (`ConstantVoltage`, `SineVoltage`) delivering power into the circuit have `i = p.i < 0` and power delivered to the circuit is `-v * i > 0`.
2. **`TwoPort` (`Transformer`):** `v1 = p1.v - n1.v`, `i1 = p1.i = -n1.i`; `v2 = p2.v - n2.v`, `i2 = p2.i = -n2.i`; constitutive law `v1 = L1*der(i1) + M*der(i2)`, `v2 = M*der(i1) + L2*der(i2)`. When a secondary load connects `xf.p2 -> load.p`, `load.n -> gnd`, `xf.n2 -> gnd`, KCL gives `xf.i2 = -load.i` (so positive load current corresponds to negative `xf.i2`).
3. **`TranslationalEMF` (`TranslationalEMF.mo:40-49`):** `v = p.v - n.v = k * vel`, `i = p.i = -n.i`, `flange.f = f = -k * i` (cut force directed *into* the EMF flange), `fElectrical = -f = +k * i` (force exerted *by* the EMF *on* an attached mechanical flange in the `+s` direction).
4. **`ConstantForce` (`ConstantForce.mo:7`):** `flange.f = f = -f_constant`, so connecting `grav.flange` to `rod.flange_a` applies `+f_constant` in the `+s` direction on `rod`.
5. **`ConditionalHeatPort` (`ConditionalHeatPort.mo:9`):** `heatPort.Q_flow = -LossPower` (heat leaves the electrical device into the thermal network; an attached `HeatCapacitor`, `PhaseChangeBody`, or `FixedTemperature` receives `+LossPower` into its `port.Q_flow`).

### Comparison & Tolerance Protocol
All cases are evaluated by [`tests/r3a_oracles/compare.py`](../../tests/r3a_oracles/compare.py) on the **refined** simulation trajectory (`run_dir/refined/<Class>_res.csv`), with OMC runtime-evaluated Real parameters (including `calculatedParameter` bindings) and signed Real aliases loaded from `run_dir/math.json` (`physlab-math/1`, SHA-256 verified against `receipt["math"]["sha256"]` with `provenance.evaluated_values == "run -output echo"`) and cross-checked against `run_dir/refined/<Class>_init.xml`. Each observable expression in `cases.json` is evaluated directly via `physlab.registry.eval_expr` with `physlab.ledger.event_split_indices` (while verifying that `receipt["observables"]` declares the observable with the matching SI unit); missing/tampered artifacts, parameter/alias disagreements, cyclic aliases, non-finite values, or unresolvable symbols all fail closed:
- Tolerance rule per observable $z$:
  $$|\text{sim}_z(t) - \text{oracle}_z(t)| \le a_z + 2\times 10^{-4} \cdot S_z$$
  with absolute floors $a_z$: `V: 1e-6`, `A: 1e-6`, `W: 1e-5`, `J: 1e-4`, `K: 1e-6`, `m: 1e-7`, `m/s: 1e-7`, `N: 1e-5`, `Ohm: 1e-6`, `1: 1e-7`, `s: 1e-6`.
- Scale $S_z$: full excursion $\max(y) - \min(y)$ over the trajectory (or $\max(|y|)$ for non-zero constant/equilibrium quantities; $\max(|T - 273.15|, 1.0)$ for constant temperatures), stored per observable in each oracle file.
- Event handling:
  - Discontinuous switching events (`E2`, `E5` at `t_sw = 0.1 s`): oracle includes exact duplicated event timestamps (`t_sw-`, `t_sw+`); comparator verifies event-time agreement `|t_sim - t_ref| <= 1e-6 + 2e-4 * span_dur` and evaluates left-limit, right-limit, and interior span points strictly within each smooth span (never interpolating across jumps).
  - Continuous state-event cases (`E3`, `E4`): comparator interpolates within non-overlapping spans at every oracle checkpoint (including exact event timestamps) and verifies event-time consistency if recorded.
  - Equilibrium case (`E1`, `StopTime = 0` at run time): compares `sim_y[0]` and `sim_y[-1]` directly against the single-point equilibrium oracle.
- Ledger expectations: every case also asserts that `receipt["verdict_physical"] == "verified"`, `receipt["ledger"]["ok"] is True`, and every expected closure in `cases.json[*].ledger_expectations` passes (and `second_law.trivial` is `false` whenever irreversible dissipation is present).

---

## 2. Case Specifications

### Case `E0a_RCCharging` — Series DC RC Charging with Joule Calorimetry

- **File / Class:** `benchmarks/r3a/E0a_RCCharging.mo` / `E0a_RCCharging`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=10)`, `min_period = 1.0`, `rtol = 1e-6`
- **Physical Scenario:** A constant `10 V` DC source charges an initially uncharged `0.5 F` capacitor through a `2.0 Ohm` temperature-independent resistor (`alpha = 0`, time constant `tau = R*C = 1.0 s`). All Joule dissipation heats an adiabatic `100 J/K` thermal calorimeter initialized at `300 K`. Verifies the classic 50/50 RC charging energy theorem ($W_{\text{src}} = 50\text{ J}$, $E_C(\infty) = 25\text{ J}$, $\Delta E_{\text{th}}(\infty) = 25\text{ J}$).

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `V_src` | `Modelica.Units.SI.Voltage` | `10.0` | `V` |
| `R_val` | `Modelica.Units.SI.Resistance` | `2.0` | `Ohm` |
| `C_val` | `Modelica.Units.SI.Capacitance` | `0.5` | `F` |
| `v_0` | `Modelica.Units.SI.Voltage` | `0.0` | `V` |
| `T_ref` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |
| `alpha_R` | `Modelica.Units.SI.LinearTemperatureCoefficient` | `0.0` | `1/K` |
| `C_th` | `Modelica.Units.SI.HeatCapacity` | `100.0` | `J/K` |
| `T_0` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |

**Components (exact MSL paths & modifiers):**
- `src`: `Modelica.Electrical.Analog.Sources.ConstantVoltage(V=V_src)`
- `res`: `Modelica.Electrical.Analog.Basic.Resistor(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)`
- `cap`: `Modelica.Electrical.Analog.Basic.Capacitor(C=C_val, v(start=v_0, fixed=true))`
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`
- `hcap`: `Modelica.Thermal.HeatTransfer.Components.HeatCapacitor(C=C_th, T(start=T_0, fixed=true))`

**Connections:**
```modelica
connect(src.p, res.p);
connect(res.n, cap.p);
connect(cap.n, gnd.p);
connect(src.n, gnd.p);
connect(res.heatPort, hcap.port);
```

**Initial conditions:** `cap.v(start=v_0, fixed=true)`, `hcap.T(start=T_0, fixed=true)`.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `v_cap` | `cap.v` | `V` | `cap.p.v - cap.n.v`, positive when capacitor top plate is above ground |
| `i_res` | `res.i` | `A` | `res.p.i`, MSL flow positive into `res.p` (charging current from `src.p` toward `cap.p`) |
| `P_loss` | `res.LossPower` | `W` | `res.v * res.i >= 0`, Joule heating power leaving `res.heatPort` into `hcap` |
| `T_cal` | `hcap.T` | `K` | calorimeter temperature |

**Ledger expectations:** `first_law.electrical`, `first_law.thermal`, `first_law.combined`, `second_law.nontrivial`.

---

### Case `E0b_RLDecay` — Free RL Current Decay with Joule Calorimetry

- **File / Class:** `benchmarks/r3a/E0b_RLDecay.mo` / `E0b_RLDecay`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=2.5)`, `min_period = 0.25`, `rtol = 1e-6`
- **Physical Scenario:** A `0.5 H` inductor carrying an initial current of `4.0 A` (`E_0 = 4.0 J`) decays freely through a `2.0 Ohm` resistor (`tau = L/R = 0.25 s`) into an adiabatic `40 J/K` calorimeter at `300 K`. `ind.n` connects to `res.p` so both `ind.i` and `res.i` share positive sign along the loop.

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `L_val` | `Modelica.Units.SI.Inductance` | `0.5` | `H` |
| `R_val` | `Modelica.Units.SI.Resistance` | `2.0` | `Ohm` |
| `i_0` | `Modelica.Units.SI.Current` | `4.0` | `A` |
| `T_ref` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |
| `alpha_R` | `Modelica.Units.SI.LinearTemperatureCoefficient` | `0.0` | `1/K` |
| `C_th` | `Modelica.Units.SI.HeatCapacity` | `40.0` | `J/K` |
| `T_0` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |

**Components:**
- `ind`: `Modelica.Electrical.Analog.Basic.Inductor(L=L_val, i(start=i_0, fixed=true))`
- `res`: `Modelica.Electrical.Analog.Basic.Resistor(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)`
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`
- `hcap`: `Modelica.Thermal.HeatTransfer.Components.HeatCapacitor(C=C_th, T(start=T_0, fixed=true))`

**Connections:**
```modelica
connect(ind.p, gnd.p);
connect(ind.n, res.p);
connect(res.n, gnd.p);
connect(res.heatPort, hcap.port);
```

**Initial conditions:** `ind.i(start=i_0, fixed=true)`, `hcap.T(start=T_0, fixed=true)`.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `i_ind` | `ind.i` | `A` | `ind.p.i`, MSL flow positive from `ind.p` (ground) to `ind.n` (entering `res.p`) |
| `v_res` | `res.v` | `V` | `res.p.v - res.n.v`, positive voltage drop across resistor in direction of `i_ind` |
| `P_loss` | `res.LossPower` | `W` | `res.v * res.i >= 0`, Joule power delivered to `hcap` |
| `T_cal` | `hcap.T` | `K` | calorimeter temperature |

**Ledger expectations:** `first_law.electrical`, `first_law.thermal`, `first_law.combined`, `second_law.nontrivial`.

---

### Case `E0c_LCExchange` — Undamped Parallel LC Harmonic Energy Exchange

- **File / Class:** `benchmarks/r3a/E0c_LCExchange.mo` / `E0c_LCExchange`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=0.5)`, `min_period = 0.125`, `rtol = 1e-6`
- **Physical Scenario:** A `0.01 F` capacitor initially charged to `10 V` (`E_0 = 0.5 J`) oscillates losslessly with a `0.04 H` inductor initially carrying `0 A` (`omega_0 = 50 rad/s`, period `T = 2*pi/50 s`, characteristic impedance `Z_0 = 2 Ohm`).

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `C_val` | `Modelica.Units.SI.Capacitance` | `0.01` | `F` |
| `L_val` | `Modelica.Units.SI.Inductance` | `0.04` | `H` |
| `v_0` | `Modelica.Units.SI.Voltage` | `10.0` | `V` |
| `i_0` | `Modelica.Units.SI.Current` | `0.0` | `A` |

**Components:**
- `cap`: `Modelica.Electrical.Analog.Basic.Capacitor(C=C_val, v(start=v_0, fixed=true))`
- `ind`: `Modelica.Electrical.Analog.Basic.Inductor(L=L_val, i(start=i_0, fixed=true))`
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`

**Connections:**
```modelica
connect(cap.p, ind.p);
connect(cap.n, gnd.p);
connect(ind.n, gnd.p);
```

**Initial conditions:** `cap.v(start=v_0, fixed=true)`, `ind.i(start=i_0, fixed=true)`.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `v_cap` | `cap.v` | `V` | `cap.p.v - cap.n.v`, common top-node voltage above ground |
| `i_ind` | `ind.i` | `A` | `ind.p.i`, MSL flow positive from top node through inductor to ground (`= -cap.i`) |
| `E_elec` | `0.5 * cap.C * cap.v^2 + 0.5 * ind.L * ind.i^2` | `J` | total stored electromagnetic energy (constant invariant) |

**Ledger expectations:** `first_law.electrical`, `first_law.combined`, `second_law.trivial`.

---

### Case `E1_WheatstoneBridge` — Unbalanced DC Wheatstone Bridge (`equilibrium` mode)

- **File / Class:** `benchmarks/r3a/E1_WheatstoneBridge.mo` / `E1_WheatstoneBridge`
- **Mode / Pack:** `mode = "equilibrium"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=1)`, `rtol = 1e-6` (run with `mode="equilibrium"` so `start = stop = 0.0`)
- **Physical Scenario:** Unbalanced five-resistor DC Wheatstone bridge excited by `12 V` (`R1 = 10`, `R2 = 20`, `R3 = 30`, `R4 = 15`, bridge `R5 = 25 Ohm`), with all five resistors' heat ports sunk to an isothermal `300 K` environment (`FixedTemperature`). Tests exact steady-state Kirchhoff nodal voltages, bridge current, and electrical-thermal power closure ($P_{\text{source}} = \sum_{k=1}^5 P_{R_k} = Q_{\text{sink}}$).

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `V_src` | `Modelica.Units.SI.Voltage` | `12.0` | `V` |
| `R1` | `Modelica.Units.SI.Resistance` | `10.0` | `Ohm` |
| `R2` | `Modelica.Units.SI.Resistance` | `20.0` | `Ohm` |
| `R3` | `Modelica.Units.SI.Resistance` | `30.0` | `Ohm` |
| `R4` | `Modelica.Units.SI.Resistance` | `15.0` | `Ohm` |
| `R5` | `Modelica.Units.SI.Resistance` | `25.0` | `Ohm` |
| `T_ref` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |
| `alpha_R` | `Modelica.Units.SI.LinearTemperatureCoefficient` | `0.0` | `1/K` |
| `T_amb` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |

**Components:**
- `src`: `Modelica.Electrical.Analog.Sources.ConstantVoltage(V=V_src)`
- `r1`: `Modelica.Electrical.Analog.Basic.Resistor(R=R1, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)` (top-left: `src.p` to node A)
- `r2`: `Modelica.Electrical.Analog.Basic.Resistor(R=R2, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)` (bottom-left: node A to ground)
- `r3`: `Modelica.Electrical.Analog.Basic.Resistor(R=R3, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)` (top-right: `src.p` to node B)
- `r4`: `Modelica.Electrical.Analog.Basic.Resistor(R=R4, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)` (bottom-right: node B to ground)
- `r5`: `Modelica.Electrical.Analog.Basic.Resistor(R=R5, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)` (bridge arm: node A to node B)
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`
- `amb`: `Modelica.Thermal.HeatTransfer.Sources.FixedTemperature(T=T_amb)`

**Connections:**
```modelica
connect(src.p, r1.p);
connect(src.p, r3.p);
connect(r1.n, r2.p);
connect(r1.n, r5.p);
connect(r3.n, r4.p);
connect(r3.n, r5.n);
connect(r2.n, gnd.p);
connect(r4.n, gnd.p);
connect(src.n, gnd.p);
connect(r1.heatPort, amb.port);
connect(r2.heatPort, amb.port);
connect(r3.heatPort, amb.port);
connect(r4.heatPort, amb.port);
connect(r5.heatPort, amb.port);
```

**Initial conditions:** None (purely algebraic steady-state network).

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `v_node_A` | `r2.v` | `V` | potential of left bridge node A (`r1.n`/`r2.p`/`r5.p`) above ground |
| `v_node_B` | `r4.v` | `V` | potential of right bridge node B (`r3.n`/`r4.p`/`r5.n`) above ground |
| `v_bridge` | `r5.v` | `V` | `v_node_A - v_node_B`, bridge voltage drop from node A to node B |
| `i_bridge` | `r5.i` | `A` | `r5.p.i`, MSL flow positive from node A (`r5.p`) to node B (`r5.n`) |
| `i_source` | `src.i` | `A` | `src.p.i`, MSL flow positive into `src.p` (negative when source delivers power) |
| `Q_sink` | `amb.port.Q_flow` | `W` | MSL heat flow positive into `amb.port` (equals total resistor Joule power) |
| `P_source` | `-src.v * src.i` | `W` | electrical power delivered by `src` into the bridge (`> 0`) |

**Ledger expectations:** `first_law.electrical`, `first_law.thermal`, `first_law.combined`, `second_law.nontrivial`.

---

### Case `E2_SwitchedCapShare` — Switched Capacitor Bank Charge Sharing + Joule Heat (`J29`)

- **File / Class:** `benchmarks/r3a/E2_SwitchedCapShare.mo` / `E2_SwitchedCapShare`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=1)`, `min_period = 0.05`, `rtol = 1e-6`
- **Physical Scenario:** Equal `1.0 F` capacitors `c1` (initially `10 V`) and `c2` (initially `0 V`) are isolated until `t_sw = 0.1 s`, when `BooleanStep` closes `IdealClosingSwitch(Ron=0.1 Ohm, Goff=0.0 S, useHeatPort=true)`. Half of the initial `50 J` electrical energy (`25 J`) dissipates in the switch resistance into an adiabatic `100 J/K` calorimeter (`300 K` initial) with decay time constant `tau = Ron * C / 2 = 0.05 s`. Exercises discontinuous current jump at `t_sw` and event-side 10x refinement.

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `C1` | `Modelica.Units.SI.Capacitance` | `1.0` | `F` |
| `C2` | `Modelica.Units.SI.Capacitance` | `1.0` | `F` |
| `v1_0` | `Modelica.Units.SI.Voltage` | `10.0` | `V` |
| `v2_0` | `Modelica.Units.SI.Voltage` | `0.0` | `V` |
| `R_on` | `Modelica.Units.SI.Resistance` | `0.1` | `Ohm` |
| `G_off` | `Modelica.Units.SI.Conductance` | `0.0` | `S` |
| `t_sw` | `Modelica.Units.SI.Time` | `0.1` | `s` |
| `C_th` | `Modelica.Units.SI.HeatCapacity` | `100.0` | `J/K` |
| `T_0` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |

**Components:**
- `c1`: `Modelica.Electrical.Analog.Basic.Capacitor(C=C1, v(start=v1_0, fixed=true))`
- `c2`: `Modelica.Electrical.Analog.Basic.Capacitor(C=C2, v(start=v2_0, fixed=true))`
- `sw`: `Modelica.Electrical.Analog.Ideal.IdealClosingSwitch(Ron=R_on, Goff=G_off, useHeatPort=true)`
- `ctrl`: `Modelica.Blocks.Sources.BooleanStep(startTime=t_sw, startValue=false)`
- `hcap`: `Modelica.Thermal.HeatTransfer.Components.HeatCapacitor(C=C_th, T(start=T_0, fixed=true))`
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`

**Connections:**
```modelica
connect(c1.p, sw.p);
connect(sw.n, c2.p);
connect(c1.n, gnd.p);
connect(c2.n, gnd.p);
connect(ctrl.y, sw.control);
connect(sw.heatPort, hcap.port);
```

**Initial conditions:** `c1.v(start=v1_0, fixed=true)`, `c2.v(start=v2_0, fixed=true)`, `hcap.T(start=T_0, fixed=true)`.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `v_c1` | `c1.v` | `V` | `c1.p.v - c1.n.v`, voltage of initially charged capacitor `c1` |
| `v_c2` | `c2.v` | `V` | `c2.p.v - c2.n.v`, voltage of initially uncharged capacitor `c2` |
| `i_sw` | `sw.i` | `A` | `sw.p.i`, MSL flow positive from `c1.p` through `sw` into `c2.p` (jumps at `t_sw`) |
| `T_cal` | `hcap.T` | `K` | calorimeter temperature |

**Ledger expectations:** `first_law.electrical`, `first_law.thermal`, `first_law.combined`, `second_law.nontrivial`.

---

### Case `E3_SlidingRodPCM` — Flagship Multi-Domain: Motional-EMF Sliding Rod on Inclined Rails + $R(T)$ + `PhaseChangeBody` (`J38 + J33 + J22`)

- **File / Class:** `benchmarks/r3a/E3_SlidingRodPCM.mo` / `E3_SlidingRodPCM`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = true`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=15)`, `min_period = 0.4`, `rtol = 1e-6`
- **Physical Scenario:** A `2.0 kg` conducting rod slides from rest down frictionless rails inclined at `30 deg` (`sin_theta = 0.5`, driving gravity component `F_grav = m_rod * g_acc * sin_theta = 9.8 N`) through a uniform magnetic field (`k_emf = B * L_rail = 1.5 N/A`, `TranslationalEMF`). The induced EMF drives current through a temperature-dependent resistor (`R_ref = 0.5 Ohm` at `T_ref = 300 K`, `alpha_R = 0.004 1/K`) whose `heatPort` directly heats a `PhaseChangeBody` (`m_pcm = 0.002 kg`, `L_fus = 80000 J/kg`, `T_melt = 303 K`, `c_s = 2000 J/(kg.K)`, `c_l = 2500 J/(kg.K)`, initialized solid at `H_0 = -40 J`, `T_0 = 293 K`). The rod accelerates, heats the solid PCM up to `T_melt`, melts it completely across the isothermal plateau while approaching plateau terminal speed, and then accelerates a second time in the liquid regime as rising `T_pcm` increases `R_actual` and weakens magnetic braking.
- **Note on `sin_theta`:** `sin(...)` is not in Wave-1 `meta.expr.functions`; `sin_theta = 0.5` (`sin 30 deg` exact) is therefore declared as a dimensionless top-level `Real` parameter (see §3).

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `m_rod` | `Modelica.Units.SI.Mass` | `2.0` | `kg` |
| `g_acc` | `Modelica.Units.SI.Acceleration` | `9.8` | `m/s2` |
| `sin_theta` | `Real` | `0.5` | `1` |
| `F_grav` | `Modelica.Units.SI.Force` | `m_rod * g_acc * sin_theta` | `N` |
| `s_0` | `Modelica.Units.SI.Position` | `0.0` | `m` |
| `v_0` | `Modelica.Units.SI.Velocity` | `0.0` | `m/s` |
| `k_emf` | `Modelica.Units.SI.ElectricalForceConstant` | `1.5` | `N/A` |
| `R_ref` | `Modelica.Units.SI.Resistance` | `0.5` | `Ohm` |
| `T_ref` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |
| `alpha_R` | `Modelica.Units.SI.LinearTemperatureCoefficient` | `0.004` | `1/K` |
| `m_pcm` | `Modelica.Units.SI.Mass` | `0.002` | `kg` |
| `L_fus` | `Modelica.Units.SI.SpecificEnthalpy` | `80000.0` | `J/kg` |
| `c_sol` | `Modelica.Units.SI.SpecificHeatCapacity` | `2000.0` | `J/(kg.K)` |
| `c_liq` | `Modelica.Units.SI.SpecificHeatCapacity` | `2500.0` | `J/(kg.K)` |
| `T_melt` | `Modelica.Units.SI.Temperature` | `303.0` | `K` |
| `H_0` | `Modelica.Units.SI.Energy` | `-40.0` | `J` |

**Components:**
- `rod`: `Modelica.Mechanics.Translational.Components.Mass(m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_0, fixed=true))`
- `grav`: `Modelica.Mechanics.Translational.Sources.ConstantForce(f_constant=F_grav, useSupport=false)`
- `emf`: `Modelica.Electrical.Analog.Basic.TranslationalEMF(k=k_emf, useSupport=false)`
- `res`: `Modelica.Electrical.Analog.Basic.Resistor(R=R_ref, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)`
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`
- `pcm`: `PhysLab.Pack.PhaseChangeBody(m=m_pcm, L=L_fus, c_s=c_sol, c_l=c_liq, T_m=T_melt, H(start=H_0, fixed=true))`

**Connections:**
```modelica
connect(grav.flange, rod.flange_a);
connect(rod.flange_b, emf.flange);
connect(emf.p, res.p);
connect(res.n, gnd.p);
connect(emf.n, gnd.p);
connect(res.heatPort, pcm.port);
```

**Initial conditions:** `rod.s(start=s_0, fixed=true)`, `rod.v(start=v_0, fixed=true)`, `pcm.H(start=H_0, fixed=true)`.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `s_rod` | `rod.s` | `m` | rod position down the inclined rails (`+s` downslope) |
| `v_rod` | `rod.v` | `m/s` | rod velocity down the inclined rails (`+v` downslope) |
| `i_res` | `res.i` | `A` | `res.p.i`, MSL flow positive from `emf.p` through `res` to ground (`= -emf.i > 0` during braking) |
| `f_elec` | `emf.fElectrical` | `N` | `-emf.flange.f = +k_emf * emf.i = rod.flange_b.f`, electromagnetic force exerted ON `rod` in `+s` direction (negative = magnetic braking) |
| `R_actual` | `res.R_actual` | `Ohm` | temperature-dependent resistance `R_ref * (1 + alpha_R * (pcm.T - T_ref))` |
| `H_pcm` | `pcm.H` | `J` | PCM enthalpy relative to pure solid at `T_melt` |
| `T_pcm` | `pcm.T` | `K` | PCM temperature (`= res.heatPort.T`) |
| `f_liq` | `pcm.f_liq` | `1` | PCM liquid mass fraction in `[0, 1]` |

**Ledger expectations:** `first_law.electrical`, `first_law.mechanical`, `first_law.thermal`, `first_law.combined`, `momentum`, `second_law.nontrivial`.

---

### Case `E4_TransformerRectifier` — AC Mutual-Inductance `Transformer` + `IdealDiode` Half-Wave Rectifier (`J40 + J41`)

- **File / Class:** `benchmarks/r3a/E4_TransformerRectifier.mo` / `E4_TransformerRectifier`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=0.6)`, `min_period = 0.05`, `rtol = 1e-6`
- **Physical Scenario:** A `24 V`, `5 Hz` sinusoidal source excites the primary of a coupled mutual-inductance `Transformer` (`L1 = 0.4 H`, `L2 = 0.1 H`, `M = 0.16 H`, coupling `k = 0.8`) through a `2.0 Ohm` primary winding resistor. The galvanically isolated secondary (with its own `Ground`, `gnd2`) feeds an `IdealDiode(Ron=0.1 Ohm, Goff=1e-5 S, Vknee=0.7 V, useHeatPort=true)` in series with a `10.0 Ohm` load resistor over 3 full AC cycles (`0.6 s`). All three dissipative elements reject heat to a `300 K` `FixedTemperature` sink.

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `V_amp` | `Modelica.Units.SI.Voltage` | `24.0` | `V` |
| `f_ac` | `Modelica.Units.SI.Frequency` | `5.0` | `Hz` |
| `phi_0` | `Modelica.Units.SI.Angle` | `0.0` | `rad` |
| `V_off` | `Modelica.Units.SI.Voltage` | `0.0` | `V` |
| `t_0` | `Modelica.Units.SI.Time` | `0.0` | `s` |
| `R_pri` | `Modelica.Units.SI.Resistance` | `2.0` | `Ohm` |
| `L_1` | `Modelica.Units.SI.Inductance` | `0.4` | `H` |
| `L_2` | `Modelica.Units.SI.Inductance` | `0.1` | `H` |
| `M_12` | `Modelica.Units.SI.Inductance` | `0.16` | `H` |
| `i1_0` | `Modelica.Units.SI.Current` | `0.0` | `A` |
| `i2_0` | `Modelica.Units.SI.Current` | `0.0` | `A` |
| `R_on` | `Modelica.Units.SI.Resistance` | `0.1` | `Ohm` |
| `G_off` | `Modelica.Units.SI.Conductance` | `1e-5` | `S` |
| `V_knee` | `Modelica.Units.SI.Voltage` | `0.7` | `V` |
| `R_load` | `Modelica.Units.SI.Resistance` | `10.0` | `Ohm` |
| `T_ref` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |
| `alpha_R` | `Modelica.Units.SI.LinearTemperatureCoefficient` | `0.0` | `1/K` |
| `T_amb` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |

**Components:**
- `src`: `Modelica.Electrical.Analog.Sources.SineVoltage(V=V_amp, f=f_ac, phase=phi_0, offset=V_off, startTime=t_0)`
- `r_pri`: `Modelica.Electrical.Analog.Basic.Resistor(R=R_pri, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)`
- `xf`: `Modelica.Electrical.Analog.Basic.Transformer(L1=L_1, L2=L_2, M=M_12, i1(start=i1_0, fixed=true), i2(start=i2_0, fixed=true))`
- `diode`: `Modelica.Electrical.Analog.Ideal.IdealDiode(Ron=R_on, Goff=G_off, Vknee=V_knee, useHeatPort=true)`
- `r_load`: `Modelica.Electrical.Analog.Basic.Resistor(R=R_load, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)`
- `gnd1`: `Modelica.Electrical.Analog.Basic.Ground()`
- `gnd2`: `Modelica.Electrical.Analog.Basic.Ground()`
- `amb`: `Modelica.Thermal.HeatTransfer.Sources.FixedTemperature(T=T_amb)`

**Connections:**
```modelica
connect(src.p, r_pri.p);
connect(r_pri.n, xf.p1);
connect(xf.n1, gnd1.p);
connect(src.n, gnd1.p);
connect(xf.p2, diode.p);
connect(diode.n, r_load.p);
connect(r_load.n, gnd2.p);
connect(xf.n2, gnd2.p);
connect(r_pri.heatPort, amb.port);
connect(diode.heatPort, amb.port);
connect(r_load.heatPort, amb.port);
```

**Initial conditions:** `xf.i1(start=i1_0, fixed=true)`, `xf.i2(start=i2_0, fixed=true)`.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `i_pri` | `xf.i1` | `A` | `xf.p1.i`, MSL flow positive into primary winding pin `xf.p1` |
| `i_sec` | `xf.i2` | `A` | `xf.p2.i`, MSL flow positive into secondary winding pin `xf.p2` (`= -diode.i`, negative during forward conduction) |
| `i_load` | `r_load.i` | `A` | `r_load.p.i`, MSL flow positive through diode and load toward `gnd2` (`= diode.i = -xf.i2`) |
| `v_load` | `r_load.v` | `V` | `r_load.p.v - r_load.n.v`, rectified load voltage above `gnd2` |
| `P_load` | `r_load.LossPower` | `W` | instantaneous Joule power dissipated in `r_load` |
| `P_diode` | `diode.LossPower` | `W` | instantaneous conduction/leakage loss power in `diode` |

**Ledger expectations:** `first_law.electrical`, `first_law.thermal`, `first_law.combined`, `second_law.nontrivial`.

---

### Case `E5_RailGunLauncher` — Switched Capacitor Rail-Gun Launcher (`J29 + J38`)

- **File / Class:** `benchmarks/r3a/E5_RailGunLauncher.mo` / `E5_RailGunLauncher`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=1)`, `min_period = 0.0625`, `rtol = 1e-6`
- **Physical Scenario:** A `0.25 F` capacitor bank pre-charged to `20 V` (`E_0 = 50 J`) is switched at `t_sw = 0.1 s` via `IdealClosingSwitch(Ron=0.05 Ohm, Goff=0.0 S, useHeatPort=true)` through a `0.45 Ohm` rail resistor (`R_tot = 0.50 Ohm`) into a `TranslationalEMF(k=2.0 N/A)` driving a `1.0 kg` projectile mass from rest. Because the dimensionless coupling ratio `beta = C*k^2 / m = 1.0`, the initial `50 J` partitions asymptotically into exactly 25% kinetic (`12.5 J`), 25% residual capacitor (`12.5 J`), and 50% Joule heat (`25.0 J`, shared across switch + rail resistor into a single adiabatic `100 J/K` calorimeter).

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `C_bank` | `Modelica.Units.SI.Capacitance` | `0.25` | `F` |
| `v_0` | `Modelica.Units.SI.Voltage` | `20.0` | `V` |
| `R_on` | `Modelica.Units.SI.Resistance` | `0.05` | `Ohm` |
| `G_off` | `Modelica.Units.SI.Conductance` | `0.0` | `S` |
| `t_sw` | `Modelica.Units.SI.Time` | `0.1` | `s` |
| `R_rail` | `Modelica.Units.SI.Resistance` | `0.45` | `Ohm` |
| `T_ref` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |
| `alpha_R` | `Modelica.Units.SI.LinearTemperatureCoefficient` | `0.0` | `1/K` |
| `k_emf` | `Modelica.Units.SI.ElectricalForceConstant` | `2.0` | `N/A` |
| `m_rod` | `Modelica.Units.SI.Mass` | `1.0` | `kg` |
| `s_0` | `Modelica.Units.SI.Position` | `0.0` | `m` |
| `v_rod0` | `Modelica.Units.SI.Velocity` | `0.0` | `m/s` |
| `C_th` | `Modelica.Units.SI.HeatCapacity` | `100.0` | `J/K` |
| `T_0` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |

**Components:**
- `cap`: `Modelica.Electrical.Analog.Basic.Capacitor(C=C_bank, v(start=v_0, fixed=true))`
- `sw`: `Modelica.Electrical.Analog.Ideal.IdealClosingSwitch(Ron=R_on, Goff=G_off, useHeatPort=true)`
- `ctrl`: `Modelica.Blocks.Sources.BooleanStep(startTime=t_sw, startValue=false)`
- `res`: `Modelica.Electrical.Analog.Basic.Resistor(R=R_rail, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)`
- `emf`: `Modelica.Electrical.Analog.Basic.TranslationalEMF(k=k_emf, useSupport=false)`
- `rod`: `Modelica.Mechanics.Translational.Components.Mass(m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_rod0, fixed=true))`
- `hcap`: `Modelica.Thermal.HeatTransfer.Components.HeatCapacitor(C=C_th, T(start=T_0, fixed=true))`
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`

**Connections:**
```modelica
connect(cap.p, sw.p);
connect(sw.n, res.p);
connect(res.n, emf.p);
connect(emf.n, gnd.p);
connect(cap.n, gnd.p);
connect(ctrl.y, sw.control);
connect(emf.flange, rod.flange_a);
connect(sw.heatPort, hcap.port);
connect(res.heatPort, hcap.port);
```

**Initial conditions:** `cap.v(start=v_0, fixed=true)`, `rod.s(start=s_0, fixed=true)`, `rod.v(start=v_rod0, fixed=true)`, `hcap.T(start=T_0, fixed=true)`.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `v_cap` | `cap.v` | `V` | `cap.p.v - cap.n.v`, capacitor bank voltage above ground |
| `i_loop` | `emf.i` | `A` | `emf.p.i`, MSL flow positive from `cap.p` through `sw`, `res`, `emf` to ground (jumps at `t_sw`) |
| `v_rod` | `rod.v` | `m/s` | projectile velocity in `+s` launch direction |
| `s_rod` | `rod.s` | `m` | projectile displacement in `+s` launch direction |
| `f_elec` | `emf.fElectrical` | `N` | `-emf.flange.f = +k_emf * emf.i = rod.flange_a.f`, electromagnetic launch force exerted ON `rod` (`> 0` during launch) |
| `T_cal` | `hcap.T` | `K` | calorimeter temperature (absorbs both `sw.LossPower` and `res.LossPower`) |

**Ledger expectations:** `first_law.electrical`, `first_law.mechanical`, `first_law.thermal`, `first_law.combined`, `momentum`, `second_law.nontrivial`.

---

### Case `E5b_EmfCapCoupled` — Index-2 Parallel `Capacitor` + `TranslationalEMF` + `Mass` Variant (`EmfFixed`)

- **File / Class:** `benchmarks/r3a/E5b_EmfCapCoupled.mo` / `E5b_EmfCapCoupled`
- **Mode / Pack:** `mode = "simulate"`, `allow_pack = false`
- **Experiment / Grid:** `experiment(StartTime=0, StopTime=6)`, `min_period = 1.0`, `rtol = 1e-6`
- **Physical Scenario:** Positive control for the R3a `init.required = []` clause (`[N§4.2.5]` / `[N§4.3]`). A `0.25 F` capacitor is wired directly in parallel with a `TranslationalEMF(k=2.0 N/A)` and a `2.0 Ohm` braking resistor, rigidly coupled to a `1.0 kg` mass launched with initial velocity `v_0 = 4.0 m/s`. Because `cap.v = emf.v = k_emf * rod.v` is an index-2 algebraic coupling, **only `rod.v` is fixed** (and `cap.v` is intentionally NOT fixed). Index reduction yields an effective electromechanical mass `m_eff = m_rod + C_val * k_emf^2 = 2.0 kg` and decay time constant `tau = R_val * m_eff / k_emf^2 = 1.0 s`, dissipating all `16 J` of initial kinetic + capacitive energy into an `80 J/K` calorimeter.

**Top-level parameters:**
| Name | Modelica Type | Value | SI Unit |
| --- | --- | --- | --- |
| `m_rod` | `Modelica.Units.SI.Mass` | `1.0` | `kg` |
| `s_0` | `Modelica.Units.SI.Position` | `0.0` | `m` |
| `v_0` | `Modelica.Units.SI.Velocity` | `4.0` | `m/s` |
| `k_emf` | `Modelica.Units.SI.ElectricalForceConstant` | `2.0` | `N/A` |
| `C_val` | `Modelica.Units.SI.Capacitance` | `0.25` | `F` |
| `R_val` | `Modelica.Units.SI.Resistance` | `2.0` | `Ohm` |
| `T_ref` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |
| `alpha_R` | `Modelica.Units.SI.LinearTemperatureCoefficient` | `0.0` | `1/K` |
| `C_th` | `Modelica.Units.SI.HeatCapacity` | `80.0` | `J/K` |
| `T_0` | `Modelica.Units.SI.Temperature` | `300.0` | `K` |

**Components:**
- `rod`: `Modelica.Mechanics.Translational.Components.Mass(m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_0, fixed=true))`
- `emf`: `Modelica.Electrical.Analog.Basic.TranslationalEMF(k=k_emf, useSupport=false)`
- `cap`: `Modelica.Electrical.Analog.Basic.Capacitor(C=C_val)` *(intentionally NO `v(fixed=true)`!)*
- `res`: `Modelica.Electrical.Analog.Basic.Resistor(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true)`
- `hcap`: `Modelica.Thermal.HeatTransfer.Components.HeatCapacitor(C=C_th, T(start=T_0, fixed=true))`
- `gnd`: `Modelica.Electrical.Analog.Basic.Ground()`

**Connections:**
```modelica
connect(emf.flange, rod.flange_a);
connect(emf.p, cap.p);
connect(emf.p, res.p);
connect(emf.n, gnd.p);
connect(cap.n, gnd.p);
connect(res.n, gnd.p);
connect(res.heatPort, hcap.port);
```

**Initial conditions:** `rod.s(start=s_0, fixed=true)`, `rod.v(start=v_0, fixed=true)`, `hcap.T(start=T_0, fixed=true)`. `cap.v` is left unfixed (`init.required = []`); `cap.v(0) = k_emf * v_0` follows from index-2 algebraic coupling.

**Observables:**
| Name | Expression | Unit | Convention |
| --- | --- | --- | --- |
| `v_rod` | `rod.v` | `m/s` | rod velocity in `+s` direction |
| `s_rod` | `rod.s` | `m` | rod displacement in `+s` direction |
| `v_cap` | `cap.v` | `V` | `cap.p.v - cap.n.v = k_emf * rod.v`, bus voltage above ground |
| `i_res` | `res.i` | `A` | `res.p.i`, MSL flow positive from bus through resistor to ground |
| `T_cal` | `hcap.T` | `K` | calorimeter temperature |

**Ledger expectations:** `first_law.electrical`, `first_law.mechanical`, `first_law.thermal`, `first_law.combined`, `momentum`, `second_law.nontrivial`.

---

## 3. Slice-A Capability Gap & Zero-Python Audit

Static inspection of `physlab/lint.py`, `physlab/ledger.py`, `physlab/receipt.py`, `physlab/registry.py`, and `physlab/equations.py` at base commit `aeb9f34643a5a29582482b47c7071ad28d5b21e2` found **zero Python capability gaps** required for `E0a`–`E5b` or the 11 traps. Every required mechanism already exists generically in Slice A and is controlled purely via `physlab/allowlist.toml`:

1. **`DATUM-REF` (`physlab/lint.py:920-940`):** Fully supports `reference_required = true` on `Pin`, `reference_node = true` on `Ground`, and `port_groups = [["p1", "n1"], ["p2", "n2"]]` on `Transformer` / `IdealTransformer`.
2. **Signal-type safety (`physlab/lint.py:678-686`):** Fully enforces `Real` vs `Boolean` mismatch as `A-04 RF-STRUCTURE` once `BooleanInput` / `BooleanOutput` declare `signal_type = "Boolean"`.
3. **Role-driven G-ledger (`physlab/ledger.py`):**
   - `storage` handles `Capacitor`, `Inductor`, `Transformer` (`family = "electrical"`).
   - `transfer` handles `Resistor`, `IdealClosingSwitch`, `IdealOpeningSwitch`, `IdealTwoWaySwitch`, `IdealDiode` (`D = "$.LossPower"`, `sigma = "$.LossPower / $.heatPort.T"`, `finite_resistance_ok = true` for `PhaseChangeBody`'s `node_policy`) and `IdealTransformer` (`D = "0"`).
   - `transducer` handles `TranslationalEMF` (`exchange = { from = "electrical", to = "mechanical", expr = "integral($.v * $.i)" }`, with port sums automatically handling `useSupport = false` and `useSupport = true`).
   - `boundary` handles `ConstantVoltage`, `ConstantCurrent`, `SineVoltage`, `StepVoltage`, `PulseVoltage` (`W_in = "integral(-$.v * $.i)"`) and `Ground` (`W_in = "0"`, `potential_lock = { var = "$.p.v", target = "0", unit = "V" }`).
   - Connector-driven KCL checks (`ledger.py:337-353`) activate automatically once `Pin` sets `flow_units = { i = "A" }`.
4. **TOML data reminders for Slice B (zero Python):**
   - Add `"Ohm" = 1e-6` (and optionally `"S"`, `"F"`, `"H"`, `"C"`, `"Wb"`, `"N/A"`, `"N.m"`, `"N.s"`) to `[floors]` in `physlab/allowlist.toml` (note: `E3` observes `res.R_actual` with unit `"Ohm"`; `evaluate_refinement` falls back to `floors["1"] = 1e-7` if absent, so adding `"Ohm" = 1e-6` gives the exact floor).
   - Key `Transformer`'s multi-parameter bound `L1 * L2 > M ** 2` on `"M"` in `bounds` per Addendum A-6(iii) so both Layer-A `A-08` and echo-based `B-04` evaluate it.
   - Note: `sin` / `cos` are not in `[meta.expr].functions` in `allowlist.toml:59`; `E3` therefore parameterizes the 30-degree incline with `parameter Real sin_theta = 0.5;` rather than calling `sin(...)` in a parameter expression. (This is recorded for awareness, not as a Slice-B Python blocker.)
