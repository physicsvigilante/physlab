# Static `R0` Deliverable 2 — Wave-1 MSL 4.1.0 Allowlist, Silent-Default Trap Census & Minimal Guardrail Specification

- **Author:** `Opus` (`claudeAgent` / `claude-opus-5-5`) — Stage A disjoint spec slice for Static `R0`. It goes to three-way cross-review (`Neon`, `Sol`, `Opus`) in Stage B.
- **Base:** `HEAD = 33d48a172dc5bbd15f5a5ebeb5b6871a61dd26b0` (tree `2995a2fa48cfc9fb356887f2fd25f4e3d0a5f4e6`). Shared context: [`r0/capability-map-and-roadmap.md`](capability-map-and-roadmap.md) (Deliverable 1, `Neon`), [`modelica-native/modelica-native-synthesis.md`](../modelica-native/modelica-native-synthesis.md) (Owner Gate 2C).
- **Scope:** Owner-authorized Wave 1 covers forward simulation and equilibrium for Heat + Thermodynamics + Fluids, plus the MSL translational parts needed for thermo-fluid coupling. **No general-mechanics, electrical, or magnetic class is on the Wave-1 allowlist.** Future domains appear only as `status = "inactive"` data rows that show the extension seam (§2.4).
- **Evidence basis:** Direct read-only inspection of the installed MSL 4.1.0 tree at `C:\Users\samee\Documents\sim_fl\.omc\roam\.openmodelica\libraries\MSL-4.1.0\Modelica` (cited below as `MSL:<path>:<lines>`). `sim_fl` was at `HEAD = b07f4768…` with 55 porcelain lines before and after every read.
- **Strictly static:** No OpenModelica run, no engine code, no tests, no repo or T3 project creation, and no change to `pin-001` snapshots or active checkouts.
- **Epistemic labels:** **[SRC]** = verified line by line in the MSL 4.1.0 source. **[OMC-H]** = an OpenModelica *tool behaviour* hypothesis that `R1a` must qualify before any rule depends on it. **[PROP]** = a design proposal from this document.

---

## 0. Executive Summary

1. **35 Wave-1 allowlist rows:** 31 instantiable classes plus 4 medium/record rows, in five tiers: `H` (Thermal.HeatTransfer, 8), `M` (Translational coupling parts, 7), `F` (Thermal.FluidHeatFlow, 5 classes + 2 medium records), `B` (bounded Blocks drives and observers, 6), and `C` (Modelica.Fluid/Media comparator tier, 5 classes + 2 media packages). Tier `C` is restricted to `status = "comparator"`: it exists for the `R1a` witnesses and evaluator cross-checks, and `R2` authors cannot use it unless Owner Decision `OD-3` says otherwise.
2. **Silent defaults are the main failure surface.** They fall into 11 trap kinds (`K1`–`K11`, §1.1). The most dangerous findings:
   - **Bound physical defaults that raise no warning at all:** `SimpleFriction.frictionLoss = 0` (`MSL:Thermal/FluidHeatFlow/BaseClasses/SimpleFriction.mo:15`), `FluidHeatFlow.Media.Medium()` with every property = 1 (`Media/Medium.mo:4-12`), `Step.height = 1`, `Position.exact = false` (a hidden 50 Hz Bessel filter), and `System.energyDynamics = DynamicFreeInitial`. Only the authored-AST layer (`G-lint` Layer A) catches these.
   - **Unbound parameters that carry only a `start` value:** `Damper.d(start=0)`, `Mass.m(start=1)`, `OpenTank.pAmbient/ATank/hTank`, and all `FluidHeatFlow.Valve` characteristic parameters. OMC reportedly substitutes the start value with only a *warning* **[OMC-H]**. They are therefore caught twice: by the registry's mandatory list in Layer A, and by the *fatal* warning classification `W-PARAM-START` in Layer B.
3. **Every row carries an `O(P)` `G-ledger` entry.** The first law needs energy expressions only for *storage* and *boundary* rows. Internal transfers cancel through the Kirchhoff flow sums of the connection sets. All boundary work and heat is computed as time or Stieltjes quadratures of sampled observables, so no `der()` value is ever reconstructed numerically.
   - Hydraulic `p·V̇` power and thermal enthalpy are separate ledger families in `FluidHeatFlow`. They are coupled only by `frictionLoss·D`, which must be 1.
   - Ambient work (`p_amb·ΔV`) and elevation export (`ρ g h_g V̇`) are named rows.
   - The second law is checked twice: pointwise `σ ≥ 0` and integrated entropy-balance closure.
4. **Two-layer `G-lint`** runs as Layer A0 (pure-Python lexical custody pre-gate, *before OMC ever loads the file*), then Layer A (authored AST through OMC parse-only API calls), then Layer B (flattened model through `checkModel`/`instantiateModel`). The rule catalogue is closed (§3.2). There are 19 refusal codes (§4.4). Unknown OMC warnings fail closed.
5. **Infrastructure fits the budget:** about 1.45 kLOC of non-test Python across 8 modules (§4.1), with the registry carrying all physics knowledge as data.
6. **Thirteen flagged items for Stage B** (§5). Three are substantive:
   - **CombiTimeTable is an external-C `ExternalObject` even when `tableOnFile = false`** (`MSL:Blocks/Sources.mo:1655-1658`, `Blocks/Types.mo:101,120`). Wave 1 should use the pure-Modelica `TimeTable` and ban `CombiTimeTable`.
   - **The comparator `ValveIncompressible` is isenthalpic** (`MSL:Fluid/Valves.mo:649-651`). Its dissipation never becomes heat, so the comparator can cross-check hydraulics only.
   - **"Zero Python changes" for future domains** holds for scalar-connector domains only.

---

## 1. Wave-1 Allowlist & Silent-Default Trap Census

### 1.1 Trap Taxonomy (referenced as `K#` in the tables)

| Kind | Trap | Detection |
| --- | --- | --- |
| `K1` | **Unbound parameter with only `start=`** (or none). OMC is expected to use the start value (or 0) with a warning **[OMC-H]**. | A-07 mandatory list **and** B-06 `W-PARAM-START` fatal |
| `K2` | **Bound default that masquerades as physical data** (`=1`, `=0`, `=g_n`, `=Medium()`); OMC raises no warning. | A-07 only (registry `mandatory` / `banned`) |
| `K3` | **Conditional port off by default.** Either dissipation leaves the model (`Damper`), or the element is silently adiabatic with no port to connect (`OpenTank`, `Pipe`, `SweptVolume`). | A-07 banned value + ledger first-law failure |
| `K4` | **Unfixed initial state** (`start` is only a guess), or a hidden `fixed=true`. | A-11 + B-07 `W-INIT-UNDER` |
| `K5` | **Sign or observable inversion** (the reported variable differs from the physically applied quantity). | Trap sheet + receipt observable map |
| `K6` | **Implicit grounding** (`useSupport = false` → housing fixed at `s = 0`). | A-07 explicit-value rule |
| `K7` | **Hidden internal dynamics or regularization** (filters, laminarization bands, homotopy). | A-07 explicit value + receipt notes |
| `K8` | **Datum inconsistency** (`g`, ambient pressure, medium, gauge vs absolute). | A-09 datum rules |
| `K9` | **Embedded constants** (`g_n = 9.80665` vs stipulated 9.8 or 10). | A-09 `DATUM-GN` + constants echo |
| `K10` | **Execution custody** (external C, file I/O, vendor flags). | A0 lexical + B-03 |
| `K11` | **Model-assumption energy sink** (energy leaves the balance by design). | Ledger `U_unacc` row; banned in teaching tiers |

### 1.2 Ledger Notation (used in every row)

- `$` is the instance prefix. `∫x dt` is trapezoidal time quadrature over the result grid, split at event instants (§4.3). `∫f ds` is the Stieltjes quadrature `Σ ½(f_k+f_{k+1})(s_{k+1}−s_k)`. `Δx = x(t) − x(0)`. `pos(x) = max(x, 0)`. `upwind(v, a, b) = a if v ≥ 0 else b`.
- **Roles:**
  - `storage`: `E`, `S`.
  - `boundary`: `W_in` = energy delivered into the network; `S_in` = entropy delivered.
  - `transfer`: lossless or dissipative, with dissipation `D ≥ 0`.
  - `transducer`: lossless domain converter.
  - `signal` / `observer` / `environment`: no energy.
- **Optional named terms:** `W_amb` (ambient work exported), `W_exp` (energy exported with outflowing matter), `U_unacc` (documented unaccounted sink; must be identically 0 outside tier `C`).
- **Global identities (§4.3):**
  - First law: `Σ_storage ΔE = Σ_boundary W_in − Σ W_amb − Σ W_exp − Σ U_unacc`.
  - Second law: `σ_j ≥ 0` pointwise, and `Σ_storage ΔS − Σ_boundary S_in = ∫Σσ dt ≥ 0`.

### 1.3 Tier `H` — `Modelica.Thermal.HeatTransfer` (8 classes)

Connector: `HeatPort {T; flow Q_flow}`, where `Q_flow` is positive *into* the component (`MSL:Thermal/HeatTransfer/Interfaces/HeatPort.mo:2-4`, `HeatPort_a.mo:16`). Two-port elements extend `Element1D`: `dT = port_a.T − port_b.T; port_a.Q_flow = Q_flow; port_b.Q_flow = −Q_flow` (`Interfaces/Element1D.mo:13-16`).

| ID | Class (MSL 4.1.0 source) | Ports | Silent / banned defaults → mandatory modifiers | Sign / observable caveats | `G-ledger` row |
| --- | --- | --- | --- | --- | --- |
| `W1-H01` | `Components.HeatCapacitor` — `HeatCapacitor.mo:3,5,9,14-16` (`C*der(T)=port.Q_flow`) | `port` (must connect) | `C` has no default (`K1`). `T(start=293.15)` with no `fixed` (`K4`). **Mandatory:** `C` (traced); exactly one of `T(fixed=true, start=T0)` or an initial equation on `T` / `der(T)=0`. Bound: `C > 0`. | `T` is in **kelvin**; `displayUnit="degC"` affects display only. | `storage`: `E = C*T`, `S = C*ln(T)` |
| `W1-H02` | `Components.ThermalConductor` — `ThermalConductor.mo:4-5,9` (`Q_flow=G*dT`) | `port_a`, `port_b` | `G` has no default (`K1`: OMC is expected to substitute 0 with a warning **[OMC-H]**). **Mandatory:** `G`. Bound: `G > 0`. Shell forms `2πkL/ln(r2/r1)`, `4πk/(1/r1−1/r2)` are authored as traced parameter expressions. | `Q_flow` is positive from a→b. | `transfer`: `σ = Q_flow*(1/port_b.T − 1/port_a.T)` |
| `W1-H03` | `Components.Convection` — `Convection.mo:4-6,12-20` (`Q_flow=Gc*dT`) | `solid`, `fluid`; **`Gc` is a `RealInput`** | `Gc` is an *input*, not a parameter. If unconnected, the model is under-determined (a loud failure). **Mandatory:** `Gc` connected to a tier-`B` source (`Constant(k=h*A)`). Bound: sampled `Gc ≥ 0`. | `Q_flow` is positive solid→fluid. | `transfer`: `σ = Q_flow*(1/fluid.T − 1/solid.T)` |
| `W1-H04` | `Components.BodyRadiation` — `BodyRadiation.mo:4,7` (`Q_flow=Gr*sigma*(Ta^4−Tb^4)`), with `sigma` from `Constants.mo:51` | `port_a`, `port_b` | `Gr` has no default (`K1`). **`Gr` is an effective area in m², not an emissivity.** Two gray parallel plates: `Gr = A/(1/ε1+1/ε2−1)`; enclosed body: `Gr = A1/(1/ε1+(A1/A2)(1/ε2−1))`. **Mandatory:** `Gr` (traced formula). Bound: `Gr ≥ 0`. | Shields are series instances. | `transfer`: `σ = Q_flow*(1/port_b.T − 1/port_a.T)` |
| `W1-H05` | `Sources.FixedTemperature` — `FixedTemperature.mo:4-5,8` | `port` | `T` has no default (`K1`). **Mandatory:** `T` in K. Sanity bound `T ≥ 150 K` unless the trace tags `cryogenic` (catches `T=20` meant as °C). | — | `boundary`: `W_in = ∫(−port.Q_flow)dt`, `S_in = ∫(−port.Q_flow)/T dt` |
| `W1-H06` | `Sources.FixedHeatFlow` — `FixedHeatFlow.mo:3,5,7,12` (`port.Q_flow=−Q_flow*(1+alpha*(port.T−T_ref))`) | `port` | `Q_flow` has no default (`K1`). `alpha=0`, `T_ref=293.15` (`K2` if changed). **Mandatory:** `Q_flow`. **Banned:** `alpha ≠ 0` in Wave 1. **Canonical adiabatic closure:** `FixedHeatFlow(Q_flow=0)`; dangling ports are banned (A-10). | `Q_flow > 0` heats the network. | `boundary`: `W_in = ∫(−port.Q_flow)dt`, `S_in = ∫(−port.Q_flow)/port.T dt` |
| `W1-H07` | `Sources.PrescribedTemperature` — `PrescribedTemperature.mo:5,7,10` | `port`; `RealInput T` | Input must connect (loud). **Mandatory:** `T` driven by a tier-`B` source. | Input `unit="K"`. | `boundary`: as `W1-H05`, using `port.T` |
| `W1-H08` | `Sources.PrescribedHeatFlow` — `PrescribedHeatFlow.mo:3,5,7,12,15` | `port`; `RealInput Q_flow` | `alpha=0` (`K2`). **Banned:** `alpha ≠ 0`. The input must be driven by tier `B`. | — | `boundary`: as `W1-H06` |

### 1.4 Tier `M` — `Modelica.Mechanics.Translational` coupling parts (7 classes)

Connector: `Flange {s; flow f}`, where `f` is the cut force directed *into* the flange (`MSL:Mechanics/Translational/Interfaces/Flange.mo:4-5`). Sources extend `PartialElementaryOneFlangeAndSupport2`: `useSupport=false` means the housing is implicitly grounded with `s_support = 0` (`Interfaces/PartialElementaryOneFlangeAndSupport2.mo:4,14,21-24`).

**There is no gravity field in this library.** Weight is authored explicitly as `ConstantForce(f_constant = −m*g)` with the axis positive upward, where `g` is the model's traced `g` parameter.

| ID | Class (source) | Ports | Silent / banned defaults → mandatory | Sign / observable caveats | `G-ledger` row |
| --- | --- | --- | --- | --- | --- |
| `W1-M01` | `Components.Mass` — `Mass.mo:3,6-8,13-15` (`m*a = flange_a.f + flange_b.f`) | `flange_a`, `flange_b` (at least one connected; an unconnected side gets an explicit zero-force `Force`, or must be declared `free_end` in the trace) | `m(min=0, start=1)` is **unbound** (`K1`). `s(start=0)` and `v(start=0)` are unfixed (`K4`). `L=0`. **Mandatory:** `m`; initial `s` and `v` (fixed or initial equation). Bound: `m > 0`. | `s` is the centre position. | `storage`: `E = 0.5*m*v^2`, `S = 0` |
| `W1-M02` | `Components.Spring` — `Spring.mo:4,6,9` (`f=c*(s_rel−s_rel0)`) | `flange_a`, `flange_b` | `c(start=1)` is unbound (`K1`). `s_rel0 = 0` (`K2`, natural-length trap). **Mandatory:** `c`, `s_rel0`. Bound: `c > 0`. | `f > 0` means tension. | `storage`: `E = 0.5*c*(s_rel − s_rel0)^2` |
| `W1-M03` | `Components.Damper` — `Damper.mo:4,6-7,9-10` (`f=d*v_rel; lossPower=f*v_rel`), via `PartialElementaryConditionalHeatPortWithoutT.mo:4,6-7,11` | `flange_a`, `flange_b`, **`heatPort` (required)** | `d(start=0)` is **unbound and defaults to zero damping** (`K1`). `useHeatPort=false` (`K3`): in the `WithoutT` variant, `lossPower` simply **leaves the model** with no temperature at all. **Mandatory:** `d`, `useHeatPort=true`. **Banned:** `useHeatPort=false`. Bound: `d ≥ 0`. | `heatPort.Q_flow = −lossPower` (heat flows out into the connected node). | `transfer`: `D = lossPower`, `σ = lossPower/heatPort.T` |
| `W1-M04` | `Components.Fixed` — `Fixed.mo:3,9` | `flange` | `s0 = 0` (`K2`, datum). **Mandatory:** `s0` explicit (position datum is visible). | — | `boundary`: `W_in = 0` (asserted `Δflange.s = 0`) |
| `W1-M05` | `Sources.ConstantForce` — `ConstantForce.mo:3-4,7` via `PartialForce.mo:5-8` | `flange` (+ `support` if `useSupport`) | `f_constant` has no default (`K1`). `useSupport=false` (`K6`). **Mandatory:** `f_constant`, `useSupport`. | **Sign trap (`K5`):** `f = flange.f = −f_constant` (`ConstantForce.mo:7`, `PartialForce.mo:8`). The force *applied to the connected body* is **`+f_constant`** in the +s direction, but the observable `$.f` reads `−f_constant`. The receipt reports `applied_force = f_constant`, never `$.f`. | `boundary`: `W_in = f_constant*Δs` with `s = flange.s − s_support` (**exact**, no quadrature) |
| `W1-M06` | `Sources.Force` — `Force.mo:4-5,10` (`flange.f = −f`) | `flange`; `RealInput f` | `useSupport=false` (`K6`). **Mandatory:** `useSupport`; `f` driven by tier `B`. | The input `f` *is* the applied force (no inversion). This contrasts with `W1-M05` — a common confusion. | `boundary`: `W_in = ∫ f ds` |
| `W1-M07` | `Sources.Position` — `Position.mo:7,10,13-20,28-42` | `flange`; `RealInput s_ref` | **`exact=false` (`K7`, `K2`):** inserts a hidden 2nd-order Bessel filter with `f_crit = 50 Hz`, two extra states, and its own `initial equation s = s_ref` (`:28-31`). **Mandatory:** `exact` explicit. If `exact=false`, `f_crit` must be explicit, traced, and flagged in the receipt. With `exact=true` and a `Mass` attached, `s_ref` must be twice differentiable for index reduction **[OMC-H]**. Prefer a quasi-static massless piston. | — | `boundary`: `W_in = ∫(−flange.f) ds` |

### 1.5 Tier `F` — `Modelica.Thermal.FluidHeatFlow` (5 classes + 2 medium records)

Connector: `FlowPort {parameter medium; p; flow m_flow; h; flow H_flow}` (`MSL:Thermal/FluidHeatFlow/Interfaces/FlowPort.mo:4-8`). The enthalpy flux carries `cp·T` only (`BaseClasses/TwoPort.mo:35-38,50-51`, `SinglePortBottom.mo:19-27`). **Hydraulic power `p·m_flow/ρ` is not part of `H_flow`.** It is a separate energy family, conserved across a connection because `p` is equal and `Σm_flow = 0`.

**Proposed tier rules [PROP]:**
- **(i) Gauge datum.** Every `FluidHeatFlow` pressure datum in a Wave-1 model is gauge: `pAmbient = constantAmbientPressure = 0`, bound to one traced parameter `p_amb_hyd = 0`. `Cylinder` uses `flowPort.p*A = −f` with **no ambient back-pressure term** (`Components/Cylinder.mo:18`). Under an absolute datum, every exposed piston face would silently carry 101 kN/m² of unbalanced force.
- **(ii) Liquid-only media (`cp == cv`).** `TwoPort` stores `m*cv*der(T)` (`TwoPort.mo:44`) while it transports `cp*T`, so `cp ≠ cv` breaks the first law of any `Pipe` with `m > 0`.
- **(iii) `frictionLoss = 1` everywhere.**

| ID | Class (source) | Ports | Silent / banned defaults → mandatory | Sign / observable caveats | `G-ledger` row |
| --- | --- | --- | --- | --- | --- |
| `W1-F01` | `Components.OpenTank` — `OpenTank.mo:3,5-9,11,16,20,32-47`, via `BaseClasses/SinglePortBottom.mo:3,5,7,11,12` | `flowPort`, **`heatPort` if `useHeatPort`**; outputs `level`, `TTank` | `ATank(start=1)`, `hTank(start=1)`, `pAmbient(start=0)` are **unbound** (`K1`). `g = Modelica.Constants.g_n` (`K2`/`K9`, `:8`). `useHeatPort=false` makes it silently adiabatic with no port (`K3`, `:9,34-36`). `medium = Medium()` (all = 1) (`K2`, `SinglePortBottom.mo:3`). `T0fixed=false` (`K4`). **There is no initial-level parameter:** `level(start=0)` (`:20`) means the tank may start empty. **Mandatory:** `ATank`, `hTank`, `pAmbient = p_amb_hyd` (= 0), `g = g` (traced), `useHeatPort` explicit, `medium` (tier-F record), `T0` + `T0fixed=true`, `level(fixed=true, start=h0)` (the MSL idiom, `Examples/TestOpenTank.mo:13`). | Asserts `level ≥ 0` and `level ≤ hTank` (`:38-39`) give a hard stop at empty. Draining lessons need a `TerminateSimulation` cutoff at `h_cut > 0`. `level` and `TTank` are observer outputs that must not be connected (A-04). | `storage` with **two families**. Thermal: `E_th = m*medium.cp*T`, `S = m*medium.cp*ln(T)`, `σ_mix = pos(flowPort.m_flow)*medium.cp*(x−1−ln(x))` with `x = T_port/T`. Hydraulic: `E_hyd = m*g*level/2`; `W_amb = pAmbient*Δm/medium.rho` (≡ 0 under gauge datum). |
| `W1-F02` | `Components.Valve` — `Valve.mo:3,5,9,11,14,17,19,22,32,43,45,47`, via `TwoPort.mo` | `flowPort_a`, `flowPort_b`; `RealInput y` | **Every** characteristic parameter is unbound with only `start` (`K1`): `LinearCharacteristic(start=true)`, `y1(start=1)`, `Kv1(start=1)`, `kv0(start=0.01)`, `dp0(start=1)`, `rho0(start=10)`, `frictionLoss(start=0)`, and `m(start=0)` (`:3`). `T0fixed=false`. **Mandatory:** all of the above explicit; `frictionLoss=1`; `m=0`; `medium`; `y` driven by tier `B`. **Banned:** `frictionLoss<1`. **Torricelli orifice mapping [PROP]:** `y = y1 = 1` (so `kv0` is irrelevant: `Kv/Kv1 = kv0 + (1−kv0)·1 = 1`), `rho0 = medium.rho`, `Kv1 = Cd*a*sqrt(2*dp0/rho0)`, which gives `dp = ρV̇²/(2Cd²a²)`. | `dp = p_a − p_b`; `V_flow` is positive a→b. The quadratic law `dp/dp0 = (ρ/ρ0)(V̇/Kv)·abs(V̇/Kv)` (`:45`) makes `sign(dp) = sign(V̇)`. | `transfer`: `D = dp*V_flow ≥ 0`. Heat to medium: `Q_flow = frictionLoss*D` (`:47`). `U_unacc = (1−frictionLoss)*D ≡ 0`. `σ = abs(flowPort_a.m_flow)*medium.cp*ln(T/upwind(V_flow, T_a, T_b))`. |
| `W1-F03` | `Components.Pipe` — `Pipe.mo:3-4,6,8,10-11,16-18,20-23`, via `BaseClasses/SimpleFriction.mo:3,6,9,12,15,31-38` and `TwoPort.mo:5,9,44` | `flowPort_a`, `flowPort_b`, `heatPort` if `useHeatPort` | **`frictionLoss = 0` is a *bound* default (`K2`, `SimpleFriction.mo:15`) with no OMC warning.** Friction heating is silently erased. `V_flowLaminar(start=0.1)`, `dpLaminar(start=0.1)`, `V_flowNominal(start=1)`, `dpNominal(start=1)`, `h_g(start=0)`, `m(start=1)` (medium mass in pipe, `TwoPort.mo:5`) are all unbound (`K1`). `g = g_n` (`K9`). `useHeatPort=false` (`K3`). **Mandatory:** all friction parameters, `frictionLoss=1`, `h_g`, `g = g`, `m` (≥ 0; `m = 0` drops the thermal transient), `useHeatPort`, `medium`, and `T0` + `T0fixed=true` when `m > 0`. | `h_g` is the height difference from a to b. Flow reversal is handled symmetrically (`SimpleFriction.mo:31-37`; `TwoPort.mo:37,50-51`). | `transfer` (+ `storage` if `m > 0`): `E_th = m*medium.cv*T`, `S = m*medium.cv*ln(T)`. `D = pressureDrop*volumeFlow ≥ 0`; `Q_friction = frictionLoss*D`; `U_unacc ≡ 0`. **`W_exp,elev = ∫ medium.rho*g*h_g*V_flow dt`** (hydraulic potential energy carried by the stream; there is no store). `σ = Q_friction/T + abs(m_flow)*cp*(x−1−ln(x))` with `x = T_upwind/T`. |
| `W1-F04` | `Components.Cylinder` — `Cylinder.mo:4,6-7,8-11,16-22`, via `PartialElementaryOneFlangeAndSupport2` | `flowPort`, `flange` (+ `support` if `useSupport`) | `A` and `L` have no default (`K1`). `useSupport=false` (`K6`). `medium = Medium()` (`K2`). `T0fixed=false` (`K4`). `s(start=small)`. **Mandatory:** `A`, `L`, `useSupport`, `medium`, `T0` + `T0fixed=true`. The initial piston position is set on the attached `Mass`. | **`flowPort.p*A = −f` (`:18`) uses absolute connector pressure, with no ambient term.** This is safe only under the gauge-datum rule. The piston is massless; the asserts `s ≥ small` and `s ≤ L` (`:16-17`) stop the run. | `transducer` + thermal `storage`: `E_th = medium.rho*A*s*medium.cp*T`, `S = medium.rho*A*s*medium.cp*ln(T)`. Hydraulic in = mechanical out (no `E_hyd`). `σ_mix` as `W1-F01`. |
| `W1-F05` | `Sources.Ambient` — `Ambient.mo:4-7,8,11,14,17,43-50` | `flowPort` | `constantAmbientPressure(start=0)` and `constantAmbientTemperature(start=293.15)` are **unbound** (`K1`). `final T0=293.15`. `use*Input=false`. **Mandatory:** `constantAmbientPressure = p_amb_hyd` (= 0), `constantAmbientTemperature` (traced), `usePressureInput`, `useTemperatureInput`, `medium` (identical to the network). | Infinite reservoir: it absorbs any `m_flow`. | `boundary`. Hydraulic: `W_in = ∫(−flowPort.p*flowPort.m_flow/medium.rho)dt` (≡ 0 under gauge datum). Thermal: `W_in = ∫(−flowPort.H_flow)dt`. `S_in = ∫(−flowPort.m_flow)*medium.cp*ln(upwind(−flowPort.m_flow, TAmbient, T_port))dt` **[R1a-qualify upwind]** |
| `W1-F06` | Record `Media.Water` — `Media/Water.mo:3-8` (`rho=995.6, cp=cv=4177, lambda=0.615, nu=0.8e-6`) | — | Datum record: "water at 30 °C, 1 bar". **Allowed** as `medium = Modelica.Thermal.FluidHeatFlow.Media.Water()`. | Properties are constant, not temperature-dependent. | `data`: provides `rho`, `cp`, `cv` |
| `W1-F07` | Record `Media.Medium` — `Media/Medium.mo:4-12` (**all fields = 1**) | — | **Banned:** use as a default, or `Medium()` with any field omitted (`K2`). **Allowed only** as `Medium(rho=…, cp=…, cv=…, lambda=…, nu=…)` with all 5 fields traced and `cp == cv` (liquid rule). Example: glycerin for a Stokes-drag lesson. | — | `data` |

### 1.6 Tier `B` — Bounded `Modelica.Blocks` drives & observers (6 classes)

Block outputs carry no energy. Energy enters only through the boundary rows they drive (`H07`, `H08`, `M06`, `M07`, `F02` and the `H03` coefficient). `SignalSource` defaults `offset=0` and `startTime=0` (`MSL:Blocks/Interfaces.mo:477-480`).

| ID | Class (source) | Silent / banned defaults → mandatory | `G-ledger` |
| --- | --- | --- | --- |
| `W1-B01` | `Sources.Constant` — `Blocks/Sources.mo:164-170` | `k(start=1)` is unbound (`K1`). **Mandatory:** `k` (traced parameter expression). | `signal` |
| `W1-B02` | `Sources.Step` — `Sources.mo:204-210` | `height=1` (`K2`), `offset=0`, `startTime=0`. **Mandatory:** `height`, `offset`, `startTime`. | `signal` (creates a time event; refinement samples both sides) |
| `W1-B03` | `Sources.Ramp` — `Sources.mo:244-253` | `height=1` (`K2`), `duration(start=2)` unbound (`K1`). **Mandatory:** `height`, `duration`, `offset`, `startTime`. Use it as the quasi-static progress parameter λ. | `signal` |
| `W1-B04` | `Sources.Pulse` — `Sources.mo:773-798` | `amplitude=1`, `width=50` (%), `period(start=1)` unbound, `nperiod=−1` (infinite). **Mandatory:** `amplitude`, `width`, `period`, `nperiod`, `offset`, `startTime`. Use it for day/night schedules. | `signal` (time events) |
| `W1-B05` | `Sources.TimeTable` — `Sources.mo:1378-1388` (**pure Modelica**, with internal MSL functions) | `table = fill(0.0,0,2)` (empty). **Mandatory:** `table` as a literal numeric matrix with strictly non-decreasing time, plus `timeScale`, `offset`, `startTime`. **Banned:** any function call or file reference in `table`. Replaces `CombiTimeTable` (see §5 `D1`). | `signal` (time events at breakpoints) |
| `W1-B06` | `Logical.TerminateSimulation` — `Blocks/Logical.mo:966-977` (`when condition then terminate(...)`) | `condition=false` is a *binding* on a `BooleanOutput` (`:968`). **The only permitted non-parameter value binding** (rule A-06c): `condition = <obs> (<,<=,>,>=) <param-expr>`, optionally joined by `and`/`or`. **Mandatory:** `terminationText`. **Banned:** connecting its output. | `observer`. Its event time is compared under refinement (§4.3). |

### 1.7 Tier `C` — `Modelica.Fluid` / `Modelica.Media` comparator tier (5 classes + 2 media; `status = "comparator"`)

These rows serve as `R1a` pure-MSL witnesses (`SweptVolume` gas piston; `OpenTank` + `ValveIncompressible` draining cross-check). They are **not** visible to `R2` authors unless the owner resolves `OD-3` otherwise. Fluid connectors are stream connectors (`FluidPort {p; flow m_flow; stream h_outflow, Xi_outflow, C_outflow}`). The comparator ledger therefore uses **vessel-internal stores plus hydraulic boundary rows only**: `actualStream` enthalpy fluxes are not reconstructed from the result file in Wave 1.

| ID | Class (source) | Silent / banned defaults → mandatory | Caveats | `G-ledger` row |
| --- | --- | --- | --- | --- |
| `W1-C01` | `Fluid.System` (inner) — `Fluid/System.mo:8,11,14,19,22-27,44,47,60,63` | `p_ambient=101325`, `T_ambient=293.15`, `g=g_n` (`K2`/`K9`). **`energyDynamics = DynamicFreeInitial`** and `massDynamics = energyDynamics` (`:22-27`, `K4`): every Fluid volume starts with *free* (unfixed) initial states. `allowFlowReversal=true`; `dp_small=1 Pa`, `m_flow_small=1e-2` (`K7` regularization). **Mandatory:** exactly one `inner Modelica.Fluid.System system(p_ambient=p_amb, T_ambient=…, g=g, energyDynamics=FixedInitial, massDynamics=FixedInitial, allowFlowReversal=…)`. | Components read `system.*` *by default*. The datum rule binds every local override to the same traced parameter. | `environment`: echo `g`, `p_ambient`, `T_ambient` |
| `W1-C02` | `Fluid.Machines.SweptVolume` — `Fluid/Machines.mo:5-32` (`V = clearance + flange.s*pistonCrossArea` `:27`; `0 = flange.f + (medium.p − system.p_ambient)*pistonCrossArea` `:29`; `Wb_flow = medium.p*pistonCrossArea*(−der(flange.s))` `:32`), via `Vessels.mo:188-245` and `Interfaces.mo:501-654` | `pistonCrossArea` and `clearance` have no default (`K1`). `use_HeatTransfer=false` gives a **silently adiabatic vessel with no port** (`Vessels.mo:227,245`, `K3`). `nPorts=0` (`:193`). `use_portsData=true` (`:201`). `replaceable HeatTransfer = IdealHeatTransfer` (`:230-235`). `p_start = system.p_start` and `T_start = system.T_start` (`Interfaces.mo:530,536`). **Mandatory:** `redeclare package Medium = Modelica.Media.Air.SimpleAir`, `pistonCrossArea`, `clearance`, `nPorts=0` (closed Wave-1 piston), `use_HeatTransfer` explicit (true → wall via `HeatPort` + tier `H`), `p_start`, `T_start`, `energyDynamics`/`massDynamics = FixedInitial`. **Banned:** `redeclare model HeatTransfer` (wall resistance is composed from tier `H` instead). | **Ambient pressure comes from `system.p_ambient`, not a local parameter** (`:29`). The housing is implicitly grounded (no support flange). `flange.s ≥ 0` is asserted (`:24`). `setState_psX` defect (`Media/package.mo:6280-6281`) is not called here **[R1a: grep + round-trip]**. | `storage`: `E = U` (public, `Interfaces.mo:559`), `S = m*(Medium.cp_const*ln(medium.T) − Medium.R_gas*ln(medium.p))` (+ const). **`W_amb = system.p_ambient*ΔV` (exact)**. Mechanical work leaves through `flange` to tier `M`. |
| `W1-C03` | `Fluid.Vessels.OpenTank` — `Fluid/Vessels.mo:47-182` (`:51,56-57,60,63,68,88,91-96,100,104,107-108`) | `height` and `crossArea` have no default (`K1`). `level_start = 0.5*height` (`K2`, `:68`) applies **only** if `massDynamics == FixedInitial` (`:107-108`); otherwise the level is free. `p_ambient = system.p_ambient`, `T_ambient = system.T_ambient`. The hydrostatic port pressure uses `system.g` (`:100`). `use_HeatTransfer=false` (`K3`). `use_portsData=true` requires `portsData` (loud). **Mandatory:** `redeclare package Medium = Modelica.Media.Water.ConstantPropertyLiquidWater`, `height`, `crossArea`, `level_start`, `nPorts`, `use_portsData=false` (Wave 1: bottom ports, no port losses), `use_HeatTransfer`, `p_ambient = p_amb`, `T_start`, FixedInitial dynamics. | Asserts `level > 0` (`:104`), so a `TerminateSimulation` cutoff `h_cut > 0` is needed. `Wb_flow = 0` for single-state media (`:91-93`). | `storage`: `E_th = U`; `E_hyd = m*system.g*level/2`; `W_amb = p_ambient*ΔV` |
| `W1-C04` | `Fluid.Valves.ValveIncompressible` — `Valves.mo:5-56`, via `PartialValve` `:484-546,649-651` | `CvData = OpPoint` (`:492`) requires `dp_nominal` and `m_flow_nominal` (no default, `K1`). `Av` is then *computed* by an initial equation (`:27-31`). `rho_nominal = Medium.density_pTX(defaults)` (`:511`, `K2`). `checkValve=false`. `filteredOpening=false` (`:519`). `leakageOpening=1e-3`. `regRoot` laminarization below `dp_turbulent ≥ dp_small` (`:21-23,37-56`, `K7`). `homotopy`. **Mandatory:** `redeclare package Medium` (same as the network), `CvData` explicit (prefer `CvTypes.Av` with traced `Av = Cd*a`), `dp_nominal`, `m_flow_nominal`, `rho_nominal`, `checkValve`, `filteredOpening=false`; `opening` driven by tier `B`. | **Isenthalpic** (`:649-651`, comment "no storage and no loss of energy") with `h = cp_const*(T−T0)` (`Media/package.mo:~6086`). Dissipation `dp·V̇` **never becomes heat** (`K11`). Torricelli holds only for `ρ g h ≫ dp_turbulent`. | `transfer`: `D = dp*m_flow/Medium.d_const`, **`U_unacc = D` (documented comparator sink; hydraulic ledger only)** |
| `W1-C05` | `Fluid.Sources.Boundary_pT` — `Fluid/Sources.mo:126-269` (`:131-146`), via `PartialSource:712-716` | `p = Medium.p_default` and `T = Medium.T_default` (`K2`). `nPorts=0`. `use_*_in=false`. **Mandatory:** `redeclare package Medium`, `nPorts`, `p` (= `p_amb` when it represents the atmosphere, otherwise trace tag `reservoir`), `T`. | Infinite reservoir. | `boundary` (hydraulic): `W_in = ∫(−Σ ports.p*ports.m_flow/Medium.d_const)dt` |
| `W1-C06` | Media package `Modelica.Media.Air.SimpleAir` — `Media/Air/SimpleAir.mo:2-14` (`cp_const=1005.45`, `R_gas=R/MM`, `T ∈ [0,100] °C`), via `PartialSimpleIdealGasMedium` (`Media/package.mo:6192-6215`) | Use only in `W1-C02`. Validity `273.15–373.15 K` through the `Temperature(min,max)` attribute → classified fatal `R-RANGE` **[OMC-H]**. `cv_const = cp_const − R_gas`. | Upstream `setState_psX` missing `/cp_const` (`package.mo:6280-6281` vs `specificEntropy :6342-6343` and `isentropicEnthalpy :6446-6447`). `R1a` round-trip test at `p/p_ref = 0.8, 1.2`. | `data` |
| `W1-C07` | Media package `Modelica.Media.Water.ConstantPropertyLiquidWater` — `Media/Water/package.mo:34-65` (`cp=cv=4184`, `d=995.586`, `T ∈ [−1,130] °C`), via `PartialSimpleMedium` (`singleState=true`, `package.mo:5895-5899`) | Use only in tier `C`. | — | `data` |

**Global constants (`Modelica.Constants`):** `g_n = 9.80665` (`Constants.mo:38`), `R = k*N_A` (`:49`), `sigma` derived from CODATA (`:51`), `T_zero = −273.15` (`:58`). **`Modelica.Constants.g_n` is banned by name** in authored modifiers (rule `DATUM-GN`). `sigma` and `R` are allowed; they are echoed in the receipt, and a lesson may stipulate an overriding value through a traced top-level parameter where the specific row allows it (`BodyRadiation` cannot override `sigma`, so its stipulation is recorded only as a tolerance note).

### 1.8 Considered & Excluded From Wave 1 (with reasons)

| Class | Reason |
| --- | --- |
| `Blocks.Sources.RealExpression`, `BooleanExpression`, `IntegerExpression` (`Sources.mo:8-10,79-82`) | Binding escape hatch: arbitrary physics can be smuggled into `y = …`. **Banned by class and by A-06.** |
| `Blocks.Sources.CombiTimeTable` (`Sources.mo:1588-1674`) | `ExternalObject` → `external "C" ModelicaStandardTables_*` (`Blocks/Types.mo:101,120`) **even with `tableOnFile=false`**. Execution custody (`K10`). |
| `HeatTransfer.Components.ThermalResistor`, `Translational.Components.SpringDamper`, `Sources.ForceStep` | Redundant: they compose from allowlisted rows. Each can be admitted later as a data row. |
| `HeatTransfer.Components.ThermalCollector` | `m`-port arrays are not needed for Wave-1 lessons. Candidate R2 data row. |
| `FluidHeatFlow.Sources.AbsolutePressure` (`AbsolutePressure.mo:7,10,12`) | Fixes `p` and `H_flow = 0` with **free `m_flow`**. It can act as a silent mass source or sink in a closed loop. |
| `FluidHeatFlow.Sources.{VolumeFlow, IdealPump, PressureIncrease}`, `Components.OneWayValve`, `Fluid.Machines.Pump` | Active hydraulic power or switching behaviour. Not needed for Wave-1 forward cases; Wave 2 candidate. |
| `Translational.Sources.Speed` | Hard-codes `s(fixed=true, start=0)` (`Speed.mo:5-8`, hidden fixed `K4`). |
| `Translational.Components.{Brake, MassWithStopAndFriction, ElastoGap, SupportFriction, Rod, Vehicle, IdealGearR2T, IdealRollingWheel}` | General mechanics or rotational coupling: **outside the owner's Wave-1 scope.** |
| `Fluid.Vessels.ClosedVolume`, `Fluid.Pipes.*`, `Fluid.Fittings.*` | The comparator tier is limited to the three `R1a` witnesses. |
| All `Modelica.Electrical.*`, `Magnetic.*`, `Mechanics.Rotational.*`, `MultiBody.*` | Outside the Wave-1 scope. They appear only as `status = "inactive"` seam rows (§2.4). |

---

## 2. Draft `allowlist.toml` Schema & Representative Entries

### 2.1 Design Rules [PROP]

- **One file is the single source of physics knowledge** for `G-lint` and `G-ledger`. Python holds **zero class names** and only generic rule engines.
- **Versioned and hashed:** the `[meta]` table pins MSL `4.1.0`, the library tree SHA-256, and `schema = 1`. The registry SHA-256 enters every receipt. `R2` freezes it with an empty-diff gate.
- **`status ∈ {active, comparator, inactive, pack}`.** Lint admits `active`, admits `comparator` only under `--profile comparator`, and admits `pack` only when the custom-pack file hash matches. `wave ≤ meta.active_wave` is required in all cases.
- **Expression language** for `ledger`, `bounds` and `mandatory_if`: a whitelisted Python-`ast` subset. It allows numbers, `$.path` names, `+ − * / **`, unary `−`, comparisons, `and/or/not`, the functions `ln exp sqrt abs min max pos upwind`, and three quadrature operators: `integral(x)`, `stieltjes(f, s)`, `delta(x)`. No attribute access, calls outside the whitelist, subscripts beyond `[i]` on named arrays, or lambdas are permitted.

### 2.2 Schema (normative shape)

```toml
[meta]
schema          = 1
msl_version     = "4.1.0"
msl_tree_sha256 = "<pinned at R1a>"
omc_version     = "1.27.1"            # exact string pinned at R1a
active_wave     = 1
profiles        = ["teach", "comparator"]

# ---------- connector families: drive port typing, dangling-flow detection, ledger power ----------
[[connector]]
path        = "Modelica.Thermal.HeatTransfer.Interfaces.HeatPort"
family      = "thermal"
potential   = ["T"]
flow        = ["Q_flow"]
power_in    = "integral($.Q_flow)"             # energy into the owning component
entropy_in  = "integral($.Q_flow / $.T)"

[[connector]]
path        = "Modelica.Mechanics.Translational.Interfaces.Flange"
family      = "translational"
potential   = ["s"]
flow        = ["f"]
power_in    = "stieltjes($.f, $.s)"

[[connector]]
path        = "Modelica.Thermal.FluidHeatFlow.Interfaces.FlowPort"
family      = "fhf"
potential   = ["p", "h"]
flow        = ["m_flow", "H_flow"]
power_in    = { hydraulic = "integral($.p * $.m_flow / $.medium.rho)", thermal = "integral($.H_flow)" }
same_param  = ["medium"]                       # DATUM-MED: identical medium across a connection set

[[connector]]
path        = "Modelica.Blocks.Interfaces.RealInput"
family      = "signal"
flow        = []

# ---------- classes ----------
[[class]]
path      = "Modelica.Thermal.HeatTransfer.Components.HeatCapacitor"
id        = "W1-H01"
tier      = "H"
wave      = 1
status    = "active"
source    = { file = "Thermal/HeatTransfer/Components/HeatCapacitor.mo", lines = "3,5,9,14-16" }
ports     = [ { name = "port", connector = "HeatPort", must_connect = true } ]
mandatory = ["C"]
literal_ok = []                                # numeric literals allowed only for these params; all else via traced top-level params
bounds    = { C = "C > 0" }
overridable = ["C"]
init      = { vars = ["T"], required = [["T"]] }   # each inner list: exactly one of fixed=true / initial equation
traps     = ["K1", "K4"]
notes     = ["T is kelvin; displayUnit is cosmetic"]
[class.ledger]
role = "storage"
E    = "$.C * $.T"
S    = "$.C * ln($.T)"
```

### 2.3 Representative Wave-1 Entries

```toml
[[class]]
path      = "Modelica.Mechanics.Translational.Components.Damper"
id        = "W1-M03"
tier      = "M"
wave      = 1
status    = "active"
source    = { file = "Mechanics/Translational/Components/Damper.mo", lines = "4,6-7,9-10" }
ports     = [ { name = "flange_a", connector = "Flange", must_connect = true },
              { name = "flange_b", connector = "Flange", must_connect = true },
              { name = "heatPort", connector = "HeatPort", must_connect = true, exists_if = "useHeatPort" } ]
mandatory = ["d", "useHeatPort"]
banned    = { useHeatPort = [false] }
literal_ok = ["useHeatPort"]
bounds    = { d = "d >= 0" }
overridable = ["d"]
traps     = ["K1", "K3"]
notes     = ["d(start=0) is unbound: omitted d means zero damping",
             "WithoutT conditional port: useHeatPort=false makes lossPower leave the model entirely"]
[class.ledger]
role  = "transfer"
D     = "$.lossPower"
sigma = "$.lossPower / $.heatPort.T"

[[class]]
path      = "Modelica.Mechanics.Translational.Sources.ConstantForce"
id        = "W1-M05"
tier      = "M"
wave      = 1
status    = "active"
source    = { file = "Mechanics/Translational/Sources/ConstantForce.mo", lines = "3-4,7" }
ports     = [ { name = "flange",  connector = "Flange", must_connect = true },
              { name = "support", connector = "Flange", must_connect = true, exists_if = "useSupport" } ]
mandatory = ["f_constant", "useSupport"]
literal_ok = ["useSupport"]
traps     = ["K1", "K5", "K6"]
observables = { applied_force = "$.f_constant" }   # receipt never reports $.f (= -f_constant)
[class.ledger]
role = "boundary"
W_in = "$.f_constant * delta($.s)"                # exact; s = flange.s - s_support

[[class]]
path      = "Modelica.Thermal.FluidHeatFlow.Components.Valve"
id        = "W1-F02"
tier      = "F"
wave      = 1
status    = "active"
source    = { file = "Thermal/FluidHeatFlow/Components/Valve.mo", lines = "3,5,9,11,14,17,19,22,32,43,45,47" }
ports     = [ { name = "flowPort_a", connector = "FlowPort", must_connect = true },
              { name = "flowPort_b", connector = "FlowPort", must_connect = true },
              { name = "y", connector = "RealInput", must_connect = true, driven_by_tier = ["B"] } ]
mandatory = ["medium", "m", "T0", "T0fixed", "LinearCharacteristic", "y1", "Kv1", "kv0", "dp0", "rho0", "frictionLoss"]
banned    = { frictionLoss = "frictionLoss < 1" }
literal_ok = ["frictionLoss", "LinearCharacteristic", "T0fixed", "m", "y1"]
bounds    = { Kv1 = "Kv1 > 0", dp0 = "dp0 > 0", rho0 = "rho0 > 0", kv0 = "kv0 > 0 and kv0 < 1" }
overridable = ["Kv1"]
traps     = ["K1", "K11"]
templates = { torricelli = "y1=1; y via Constant(k=1); rho0=medium.rho; Kv1=Cd*a*sqrt(2*dp0/rho0)" }
[class.ledger]
role    = "transfer"
D       = "$.dp * $.V_flow"
U_unacc = "(1 - $.frictionLoss) * $.dp * $.V_flow"    # identically 0 when frictionLoss = 1
sigma   = "abs($.flowPort_a.m_flow) * $.medium.cp * ln($.T / upwind($.V_flow, $.T_a, $.T_b))"

[[class]]
path      = "Modelica.Thermal.FluidHeatFlow.Components.OpenTank"
id        = "W1-F01"
tier      = "F"
wave      = 1
status    = "active"
source    = { file = "Thermal/FluidHeatFlow/Components/OpenTank.mo", lines = "3,5-9,11,16,20,32-47" }
ports     = [ { name = "flowPort", connector = "FlowPort", must_connect = true },
              { name = "heatPort", connector = "HeatPort", must_connect = true, exists_if = "useHeatPort" } ]
outputs_observer_only = ["level", "TTank"]
mandatory = ["ATank", "hTank", "pAmbient", "g", "useHeatPort", "medium", "T0", "T0fixed"]
datum     = { pAmbient = "p_amb_hyd", g = "g" }      # must reference these top-level params by identity
literal_ok = ["useHeatPort", "T0fixed"]
bounds    = { ATank = "ATank > 0", hTank = "hTank > 0" }
init      = { vars = ["level", "T"], required = [["level"]] }   # T covered by T0fixed=true
traps     = ["K1", "K2", "K3", "K4", "K8", "K9"]
[class.ledger]
role  = "storage"
E     = { thermal = "$.m * $.medium.cp * $.T", hydraulic = "$.m * $.g * $.level / 2" }
S     = "$.m * $.medium.cp * ln($.T)"
W_amb = { hydraulic = "$.pAmbient * delta($.m) / $.medium.rho" }
sigma = "pos($.flowPort.m_flow) * $.medium.cp * (($.T_port/$.T) - 1 - ln($.T_port/$.T))"

[[class]]
path      = "Modelica.Blocks.Logical.TerminateSimulation"
id        = "W1-B06"
tier      = "B"
wave      = 1
status    = "active"
source    = { file = "Blocks/Logical.mo", lines = "966-977" }
mandatory = ["condition", "terminationText"]
binding_ok = { condition = "relational" }          # the ONLY non-parameter value binding admitted (A-06c)
outputs_unconnectable = ["condition"]
[class.ledger]
role = "observer"

[[class]]
path      = "Modelica.Fluid.Machines.SweptVolume"
id        = "W1-C02"
tier      = "C"
wave      = 1
status    = "comparator"
source    = { file = "Fluid/Machines.mo", lines = "5-32" }
ports     = [ { name = "flange",   connector = "Flange",   must_connect = true },
              { name = "heatPort", connector = "HeatPort", must_connect = true, exists_if = "use_HeatTransfer" } ]
mandatory = ["Medium", "pistonCrossArea", "clearance", "nPorts", "use_HeatTransfer", "p_start", "T_start",
             "energyDynamics", "massDynamics"]
required_values = { nPorts = 0, energyDynamics = "Modelica.Fluid.Types.Dynamics.FixedInitial",
                    massDynamics = "Modelica.Fluid.Types.Dynamics.FixedInitial" }
redeclare_ok = { Medium = ["Modelica.Media.Air.SimpleAir"] }
banned_redeclare = ["HeatTransfer"]
datum     = { "system.p_ambient" = "p_amb" }
traps     = ["K1", "K3", "K4", "K8"]
[class.ledger]
role  = "storage"
E     = "$.U"
S     = "$.m * (Medium.cp_const * ln($.medium.T) - Medium.R_gas * ln($.medium.p))"
W_amb = "system.p_ambient * delta($.V)"

# ---------- closed warning classification (fail-closed for anything unmatched) ----------
[[warning]]
id = "W-PARAM-START";  match = "has no value, and is fixed during initialization"; disposition = "fatal"; refusal = "RF-WARNING"
[[warning]]
id = "W-INIT-UNDER";   match = "initial conditions are not fully specified";       disposition = "fatal"; refusal = "RF-INIT"
[[warning]]
id = "W-STATESEL";     match = "dummy derivative|state selection";                 disposition = "record"
```

*(Match strings are **[OMC-H]** placeholders. `R1a` replaces them with OMC message IDs from `getMessagesStringInternal` wherever IDs are stable.)*

### 2.4 Future-Domain Seam Rows (inactive; data only, illustrating zero rule-logic change)

```toml
[[connector]]
path = "Modelica.Electrical.Analog.Interfaces.Pin";  family = "electrical"
potential = ["v"]; flow = ["i"]; power_in = "integral($.v * $.i)"

[[connector]]
path = "Modelica.Mechanics.Rotational.Interfaces.Flange"; family = "rotational"
potential = ["phi"]; flow = ["tau"]; power_in = "stieltjes($.tau, $.phi)"

[[connector]]
path = "Modelica.Magnetic.FluxTubes.Interfaces.MagneticPort"; family = "magnetic"
potential = ["V_m"]; flow = ["Phi"]; power_in = "stieltjes($.V_m, $.Phi)"   # V_m dPhi: energy, not V_m*Phi

[[class]]
path = "Modelica.Electrical.Analog.Basic.Resistor";  id = "W3-E01"; tier = "E"; wave = 3; status = "inactive"
mandatory = ["R", "useHeatPort", "alpha", "T_ref"]; banned = { useHeatPort = [false] }
traps = ["K1", "K3"]          # PartialConditionalHeatPort: useHeatPort=false exports loss to fixed T=293.15 K
[class.ledger]
role = "transfer"; D = "$.LossPower"; sigma = "$.LossPower / $.heatPort.T"

[[class]]
path = "Modelica.Electrical.Analog.Basic.TranslationalEMF"; id = "W3-E02"; tier = "E"; wave = 3; status = "inactive"
mandatory = ["k", "useSupport"]; traps = ["K6"]
[class.ledger]
role = "transducer"            # lossless: electrical in == mechanical out, checked by global first law

[[class]]
path = "Modelica.Mechanics.Rotational.Components.Inertia"; id = "W3-R01"; tier = "R"; wave = 3; status = "inactive"
mandatory = ["J"]; init = { vars = ["phi", "w"], required = [["phi"], ["w"]] }
[class.ledger]
role = "storage"; E = "0.5 * $.J * $.w^2"
```

**Honest boundary of "zero Python changes" [PROP]:**
- It holds for **scalar-connector domains**: `Electrical.Analog`, `Mechanics.Rotational`, general `Translational`, and `Magnetic.FluxTubes`. Port typing, dangling detection, mandatory and datum checks, and the first and second law all run from the connector and class rows above.
- It does **not** hold unchanged for:
  - `Electrical.QuasiStatic`: complex phasor power `Re(v·conj(i))` needs a complex type in the evaluator.
  - `MultiBody` / `PlanarMechanics`: frame vectors and orientation objects need `½ωᵀIω` and vector Stieltjes terms.
- Each of these needs a **bounded, versioned evaluator-primitive extension** of roughly 50–150 LOC. The rule logic does not change, but the change is not zero (§5 `D7`).

### 2.5 Custom-Pack Slot

`PhaseChangeBody` and `IdealGasCylinder` (Deliverable 3) enter as `status = "pack"` rows in exactly the same schema. Their `source` points at the pack `.mo` file hash rather than MSL lines. This document does not specify their equations. It requires only that each pack row declare `mandatory`, `init`, `ports`, and a complete `ledger` (for `IdealGasCylinder`: `E = n*Cv*T`, `S = n*Cv*ln(T) + n*R*ln(V)`, named `W_amb = p_amb*delta(V)`), so that pack and MSL rows are verified by identical code paths.

---

## 3. Two-Layer `G-lint` Specification

### 3.1 Authored-Model Profile `W1-compose` [PROP]

A Wave-1 authored model is **one file containing one `model`** with:
- **Component declarations** of allowlisted classes with modifiers.
- **Top-level `parameter`** declarations of `Real`/`Integer`/`Boolean`/`Modelica.Units.SI.*`, each traced.
- Optional `output <SI type> name = inst.path;` **pure-alias observers**.
- In the comparator profile only: exactly one `inner Modelica.Fluid.System system(...)`.
- An **`equation` section of `connect` statements only**, with optional `for i in 1:N loop connect(...); end for;` where `N` is a parameter expression.
- An optional **restricted `initial equation`** section.
- `annotation(experiment(...), Documentation(...), __multiphysics(source=…, assumptions={…}, params={…}))`. Inert graphics annotations are tolerated and ignored.

### 3.2 Closed Rule Catalogue

**Layer A0 — Lexical custody pre-gate (pure Python; runs before OMC loads anything).** The order is security-relevant: flattening can evaluate parameter-binding functions, so custody must be decided before `instantiateModel`.

| Rule | Check | Refusal |
| --- | --- | --- |
| `A0-01` | Single UTF-8 file of at most 64 KiB; exactly one top-level `model`; no `within <pkg>`. | `RF-STRUCTURE` |
| `A0-02` | After comment stripping, banned tokens anywhere: `external`, `Modelica.Utilities`, `loadResource`, `ModelicaServices`, `ExternalObject`, `tableOnFile`, `fileName`, `CombiTimeTable`, `CombiTable`, `Modelica.Blocks.Tables`, any `__Vendor` annotation except `__multiphysics`, `uses(`. String literals are scanned too, because file paths hide there. | `RF-CUSTODY` |
| `A0-03` | Banned structural keywords: `function`, `algorithm`, `when`, `connector`, `package`, `record`, `block`, `class`, `type`, `operator`, `extends`, `import`, `replaceable`, `outer`, `encapsulated`, `partial`, `expandable`, `stream`, `flow`, `protected`, `reinit`, `pre`, `edge`, `sample`, `assert`, `terminate`, `noEvent`, `smooth`, `delay`, `homotopy`, `cardinality`, `Clock`. Also: `redeclare` except `redeclare package Medium = <row.redeclare_ok>` (comparator profile); `inner` except `inner Modelica.Fluid.System system`. | `RF-STRUCTURE` |

**Layer A — Authored AST (OMC parse-only queries; no instantiation).**

| Rule | Check | Refusal |
| --- | --- | --- |
| `A-01` | Class restriction is `model`; no nested classes (cross-check of A0-03 via `getClassNames(recursive)`). | `RF-STRUCTURE` |
| `A-02` | **Allowlist:** every component type is a registry row with `status` admitted by the profile and `wave ≤ active_wave`. Top-level parameters are primitive or SI types only. Fully qualified paths are required (there is no `import`). | `RF-ALLOWLIST` |
| `A-03` | **`connect`-only `equation` section** (`for` loops only around `connect`, over parameter ranges). | `RF-STRUCTURE` |
| `A-04` | **Port typing:** connects join same-family connectors (registry `connector.family`). `RealOutput → RealInput` is allowed only from tier `B` into a registry `driven_by_tier` input. Physical-component outputs (`level`, `TTank`, `opening_actual`, …) and `TerminateSimulation.condition` are unconnectable. Wave 1 has no feedback control. | `RF-STRUCTURE` |
| `A-05` | **Restricted `initial equation`:** only `inst.var = <param-expr>` or `der(inst.var) = 0`, with `var ∈ row.init.vars`. | `RF-INIT` |
| `A-06` | **Binding-modifier restriction** (closes the escape hatch): **(a)** a parameter modifier is a `<param-expr>` (literals, traced top-level parameters, `Modelica.Constants.{pi,sigma,R}`, allowlisted medium-record constructors, permitted enum literals, `+ − * / ^`, `sqrt exp log Modelica.Math.log abs min max`, array literals for `table`) with no `time`, no non-parameter reference, and no `if`. **(b)** On variables, only the attributes `start`, `fixed`, `nominal`, `displayUnit` are allowed, and `fixed` only on `row.init.vars`. **(c)** The single value binding allowed on a non-parameter is `TerminateSimulation.condition = <obs> relop <param-expr>` (`and`/`or` chains), where `<obs>` is a public variable of a non-`B` allowlisted instance. **(d)** Top-level `output` bindings are pure component references (no arithmetic). **(e)** The `RealExpression`/`BooleanExpression`/`IntegerExpression` classes never resolve (A-02). | `RF-BINDING` |
| `A-07` | **Mandatory and banned modifiers:** every `row.mandatory` (and `mandatory_if`) present; `row.banned` values absent; `row.required_values` matched; numeric literals allowed only on `row.literal_ok` parameters. All other physical numbers must flow through traced top-level parameters. | `RF-MODIFIER-MISSING` / `RF-MODIFIER-BANNED` |
| `A-08` | **Bounds** evaluable from literals and top-level parameters (same restricted evaluator). Non-evaluable bounds are deferred to B-04. | `RF-BOUND` |
| `A-09` | **Datum consistency across the model:** `DATUM-G` (every `g`, `system.g`, and weight `ConstantForce` bound by *reference identity* to one top-level `g`); `DATUM-GN` (`Modelica.Constants.g_n` banned); `DATUM-P-FHF` (every `FluidHeatFlow` `pAmbient`/`constantAmbientPressure` = the same `p_amb_hyd`, which must be 0); `DATUM-P-FL` (`system.p_ambient`, `OpenTank.p_ambient`, and atmospheric `Boundary_pT.p` = the same `p_amb`); `DATUM-MED` (one medium expression per `FlowPort` connection set and one `Medium` package per Fluid network); `DATUM-SYS` (`inner system` present iff a tier-`C` row is present, and unique). | `RF-DATUM` |
| `A-10` | **Dangling physical ports:** every `must_connect` port (including conditional ports enabled by `exists_if`) appears in at least one `connect`. Adiabatic, force-free, or closed ends must be explicit (`FixedHeatFlow(Q_flow=0)`, `Force` driven by `Constant(k=0)`, etc.). | `RF-PORT` |
| `A-11` | **Initialization completeness:** each `row.init.required` group is covered exactly once (a `fixed=true` modifier XOR an initial equation). There must be no double specification. | `RF-INIT` |
| `A-12` | **Provenance:** `__multiphysics(params={…})` traces every top-level parameter (`source`, value, unit, and `stipulated`/`derived`/`assumed`). `assumptions` lists idealizations (lumped, gauge datum, constant properties, …). | `RF-TRACE` |
| `A-13` | **Annotations:** only `experiment(StartTime, StopTime, Interval)`, `Documentation`, `__multiphysics`, and inert graphics. An authored `Tolerance` is ignored and recorded, because `G-run` owns solver settings. | `RF-STRUCTURE` |
| `A-14` | **Arrays:** component arrays need parameter sizes of at most `N_max = 200` and `each` modifiers; array connects only in `for` loops. | `RF-STRUCTURE` |

**Layer B — Flattened model (OMC instantiation and translation).**

| Rule | Check | Refusal |
| --- | --- | --- |
| `B-01` | **Toolchain pin:** OMC version string and binary SHA-256; `MODELICAPATH` = pinned repo-local library dir only; `getVersion(Modelica) == "4.1.0"`; library tree hash. | `RF-TOOLCHAIN` |
| `B-02` | **Balance:** `checkModel` succeeds and reports `#equations == #variables`. | `RF-FLAT` |
| `B-03` | **No external code reachable:** the `instantiateModel` text contains no `external` function other than `external "builtin"`. This is defense in depth behind A0. | `RF-CUSTODY` |
| `B-04` | **Resolved values:** flattened parameter bindings satisfy every row bound. The effective `g`, `p_amb`, `sigma`, `R`, and medium fields are echoed. | `RF-BOUND` |
| `B-05` | **Dangling-flow cross-check:** generated `<inst>.<port>.<flowvar> = 0.0` equations for registry physical ports **[OMC-H: OMC emits these for unconnected flow variables]** must be empty. This duplicates A-10 by construction. | `RF-PORT` |
| `B-06` | **Configured warning classification** (not blanket fail-on-warning): every translation message from `getMessagesStringInternal` is matched against the registry `[[warning]]` table → `fatal` or `record`. **Unmatched messages are fatal** (closed world). | `RF-WARNING` |
| `B-07` | **Initial-system structure:** under-determined ("not fully specified" / "assuming fixed start value") or over-determined initialization is fatal. | `RF-INIT` |
| `B-08` | **Units:** with `--unitChecking` **[OMC-H]**, unit inconsistencies whose source position is in the authored file are fatal; MSL-origin findings are recorded. | `RF-WARNING` |

**Initial warning classification [PROP; strings OMC-H]:**

| ID | Disposition |
| --- | --- |
| `W-PARAM-START` (parameter has no value, start value used) | **fatal** |
| `W-INIT-UNDER`, `W-INIT-OVER` | **fatal** |
| `W-UNIT-AUTH` | **fatal** |
| `W-UNIT-MSL` | record |
| `W-ITER-START` (iteration variable without start) | record (escalates if the solver fails) |
| `W-STATESEL` / dummy derivative | record |
| `W-HOMOTOPY` | record |
| `W-DEPRECATED` | record |
| Runtime: assert fired, `min`/`max` attribute violation, step-size collapse, nonlinear solver failure | **fatal** (`RF-RUNTIME`) |
| Anything unmatched | **fatal** |

### 3.3 Authored-AST vs Flattened — Division of Labour

- **Only Layer A can see:**
  - authored intent: which modifiers were *written*, as opposed to inherited from bound `K2` defaults;
  - binding shapes (A-06);
  - reference identity for datum rules (A-09);
  - provenance (A-12);
  - lexical custody (A0).
- **Only Layer B can see:**
  - global balance (B-02);
  - resolved parameter values through MSL default chains such as `system.*` (B-04);
  - initial-system determinacy (B-07);
  - OMC's own diagnostics (B-06, B-08);
  - external functions pulled in transitively (B-03).
- **Both layers check:** dangling ports (A-10/B-05) and `K1` start-only parameters (A-07/B-06), as deliberate redundancy.

### 3.4 OMC Scripting API Calls to Qualify in `R1a` (all **[OMC-H]**)

| Purpose | Calls (exact names, output formats, and parse-only semantics to verify against OMC 1.27.1) | Fallback if unavailable |
| --- | --- | --- |
| Pinned load | `setModelicaPath`, `loadModel(Modelica, {"4.1.0"})`, `getVersion(Modelica)`, `getVersion()`, `getInstallationDirectoryPath` | Hash-verify the library dir; refuse on mismatch |
| Parse authored file without instantiation | `parseString` / `parseFile`, `loadString` (into a scratch session), `list` | Embedded minimal tokenizer (A0 already covers custody) |
| Class structure | `getClassNames(recursive=true)`, `getClassRestriction`, `getInheritanceCount`, `getImportCount`, `getAlgorithmCount`, `getInitialAlgorithmCount` | `list()` text + regex over the normalized dump |
| Components and modifiers | `getComponents` (or `getElements`), `getComponentModifierNames` / `getComponentModifierValue` (or `getElementModifierNames` / `getElementModifierValue` in newer OMC), `getComponentComment` | `list()` normalized dump |
| Equations | `getConnectionCount`, `getNthConnection`, `getEquationItemsCount`, `getNthEquationItem`, `getInitialEquationItemsCount`, `getNthInitialEquationItem` | `list()` dump |
| Annotations | `getAnnotationCount`, `getNthAnnotationString`, `getAnnotationNamedModifiers` / `getAnnotationModifierValue` (for `__multiphysics`, `experiment`) | Regex on the annotation block |
| Flatten and check | `checkModel`, `instantiateModel`, `getErrorString`, **`getMessagesStringInternal`** (structured: id, kind, level, file position) | Parse `getErrorString` text (weaker; disables ID-based classification) |
| Build and run | `setCommandLineOptions("--unitChecking")` (**verify the flag**), `buildModel`, `simulate`, `linearize`; executable flags `-override`, `-overrideFile`, `-outputFormat`/`outputFormat="csv"`, `-lv LOG_EVENTS` | — (core; must work) |

`R1a` must also verify four behaviours:
1. Whether `-override` of an `Evaluate=true` / structural parameter (`useHeatPort`, `nPorts`, `exact`) is ignored, rejected, or applied. Proposal: `G-run` rebuilds for structural changes and reads the echoed value back from the result.
2. Whether the CSV/MAT result duplicates the time row at events (the event-side sampling hook depends on it).
3. That the `W-PARAM-START` message is emitted for every `K1` parameter in the planted-trap battery.
4. That `B-05` generated zero-flow equations appear in the `instantiateModel` output.

---

## 4. Minimal Infrastructure Blueprint (`G-run`, `G-lint`, `G-ledger`, `G-receipt`)

### 4.1 Modules & Budget (non-test Python; target ≤1.5 kLOC, hard cap 2.5 kLOC)

| Module | Responsibility | Est. LOC |
| --- | --- | --- |
| `registry.py` | Load `allowlist.toml` (`tomllib`), validate the schema, index rows and connectors, compute the registry SHA-256, restricted expression parser/evaluator (`ast` whitelist), quadrature operators. | 220 |
| `lint_lex.py` | Layer A0 (comment/string-aware tokenizer, banned-token and keyword sets). | 90 |
| `lint_ast.py` | Layer A rules A-01…A-14 over OMC parse-only queries; generic over registry data. | 380 |
| `lint_flat.py` | Layer B rules B-01…B-08; message classification. | 150 |
| `omc.py` | Thin OMC session wrapper (ZeroMQ/`OMPython`-free subprocess `omc` + script file, or `OMPython` if qualified), pinned env, timeouts. | 120 |
| `run.py` | `simulate` / `equilibrium` / `linearize` / `sweep`; build cache keyed by `.mo` + registry + pin hashes; `-override` with structural-rebuild detection; 10× refinement orchestration; result reader (CSV). | 230 |
| `ledger.py` | Instance → row binding; per-family first-law residuals; `σ` pointwise + integrated entropy closure; event-split quadrature. | 170 |
| `receipt.py` + `cli.py` | Canonical JSON (sorted keys, stable floats), refusal mapping, CLI entry. | 90 |
| **Total** | | **≈1,450** |

Data (not counted): `allowlist.toml` ≈ 900 lines for 35 rows; trap sheet ≈ 250 lines.

### 4.2 `G-run` Commands [PROP]

- **`simulate`:** run `G-lint` (A0 → A → B), build, base run, refined run, ledger, receipt.
- **`equilibrium`:** the authored `initial equation` uses `der(x) = 0` forms (A-05). The build runs with `stopTime = 0`, giving an init-only solve. The receipt reports a *single root found from the stated start values* and **never claims uniqueness** (multi-root inverse is `OUT`). A perturbed-start re-solve is recorded if requested.
- **`linearize`:** OMC `linearize` at a time point. The receipt reports eigenvalues as `V`-tier numerical values.
- **`sweep`:** `-override` on `row.overridable` non-structural parameters only. Structural changes trigger a rebuild. Effective values are read back from the result and must equal the request (`RF-TOOLCHAIN` otherwise).

### 4.3 Verification Mechanics

**10× tolerance refinement + event-side sampling hook:**
1. **Runs:** a base run at `rtol = τ0` (default `1e-6`, DASSL) and a refined run at `τ0/10`, both on the **same output grid** (`Interval ≤ StopTime/500`, capped by `G-run`). An optional third run uses `Interval/10` to bound ledger quadrature error.
2. **Event detection:** event instants are taken from duplicated time rows in the result **[OMC-H]**, or from `LOG_EVENTS`. `event_split(traj)` is shared by refinement and ledger.
3. **Event-side comparison:** for every event `t_e`, the left value `y(t_e⁻)` and the right value `y(t_e⁺)` are compared *separately*. Grid points inside `(min(t_e0,t_e1), max(t_e0,t_e1))` are excluded from pointwise comparison and listed. There is no interpolation across an event.
4. **Pass criteria:**
   - `max_k abs(y0−y1)/max(‖y1‖∞, y_scale) ≤ ε_ref` (pre-registered per lesson; default `1e-4`);
   - `abs(t_e0 − t_e1) ≤ max(10·τ0·StopTime, 1e-9·StopTime)`;
   - termination time (`TerminateSimulation`) compared as an event;
   - the ledger residual must not grow under refinement.

**`G-ledger` (`O(P)` in the number of instances):**
- **Binding:** each instance binds to its row. `E`, `S`, `σ` are evaluated pointwise. `W_in`, `S_in`, `W_amb`, `W_exp`, `U_unacc` are evaluated by event-split quadrature (`integral`, `stieltjes`) or exactly (`delta`).
- **First law per family:** families are thermal, mechanical, and FHF-hydraulic. Thermal and hydraulic are reported separately *and* combined, because `frictionLoss·D` and `Damper.lossPower` move energy between families.
  - Residual: `r_E(t) = Σ ΔE − (Σ W_in − Σ W_amb − Σ W_exp − Σ U_unacc)`.
  - Pass: `max_t abs(r_E) ≤ ε_E · E_scale`, with `E_scale = max(Σ abs(ΔE_i), Σ abs(W_in))` and default `ε_E = 1e-4`.
  - In tiers `H`/`M`/`F`, any nonzero `U_unacc` → `RF-LEDGER-ENERGY`. In tier `C`, `U_unacc` is reported as a documented sink.
- **Second law:**
  - (i) `min_t σ_j(t) ≥ −ε_σ` for every row.
  - (ii) Entropy closure: `abs(Σ ΔS − Σ S_in − ∫Σσ dt) ≤ ε_S·S_scale`.
  - (iii) `Σ ΔS − Σ S_in ≥ −ε_S·S_scale`.
- **Never author-written probes:** ledger expressions come only from the frozen registry. The author cannot declare their own energy.

### 4.4 Closed Refusal Code Set (19)

| Code | Meaning |
| --- | --- |
| `RF-CUSTODY` | External code, file I/O, or vendor flags (A0-02, B-03) |
| `RF-STRUCTURE` | Forbidden construct, section, or annotation; illegal connection |
| `RF-ALLOWLIST` | Class not admitted by profile, wave, or status |
| `RF-BINDING` | Value binding escape (A-06) |
| `RF-MODIFIER-MISSING` | A mandatory modifier is absent |
| `RF-MODIFIER-BANNED` | A banned default or value is present |
| `RF-BOUND` | Parameter outside registry bounds |
| `RF-DATUM` | `g`, ambient-pressure, medium, or system datum inconsistency; `g_n` used |
| `RF-PORT` | Dangling physical port or disabled required conditional port |
| `RF-INIT` | Missing, duplicate, ill-formed, or under-/over-determined initialization |
| `RF-TRACE` | Missing provenance |
| `RF-FLAT` | Compile, flatten, or balance failure |
| `RF-WARNING` | Classified-fatal or unclassified translation message |
| `RF-RUNTIME` | Assert, range violation, solver failure, or timeout |
| `RF-REFINEMENT` | 10× refinement disagreement (values or event times) |
| `RF-LEDGER-ENERGY` | First-law residual exceeded, or nonzero `U_unacc` in a teaching tier |
| `RF-LEDGER-ENTROPY` | `σ < 0` or entropy closure failure |
| `RF-SCOPE` | Request outside the envelope (symbolic answer, certified enclosure, multi-root/uniqueness claim, static multi-liquid hydrostatics) |
| `RF-TOOLCHAIN` | Pin or hash mismatch; override read-back mismatch |

### 4.5 Canonical `receipt.json` (`V`-tier point trajectory only)

```json
{
  "schema": "mp-receipt/1",
  "tier": "V",
  "tier_definition": "Verified point trajectory: numerical solution of the stated model that passed G-lint, 10x refinement and G-ledger closure. NOT certified; no enclosure, uniqueness or symbolic claim.",
  "verdict": "accepted | refused",
  "refusal": null,
  "toolchain": { "omc_version": "...", "omc_sha256": "...", "msl_version": "4.1.0", "msl_tree_sha256": "...",
                 "registry_sha256": "...", "gcode_sha256": "...", "python": "3.x.y" },
  "model": { "file": "...", "sha256": "...", "class": "...", "profile": "teach",
             "rows_used": ["W1-H01", "W1-M03", "..."], "trace": { "params": {}, "assumptions": [] } },
  "constants_echo": { "g": 9.8, "p_amb_hyd": 0.0, "sigma": 5.670374419e-8, "R": 8.31446261815324,
                      "media": { "Water": { "rho": 995.6, "cp": 4177, "cv": 4177 } } },
  "overrides": [ { "param": "...", "requested": 0.0, "read_back": 0.0, "rebuild": false } ],
  "lint": { "A0": "pass", "A": [ { "rule": "A-07", "status": "pass" } ], "B": [ { "rule": "B-06", "status": "pass" } ] },
  "messages": [ { "id": "W-STATESEL", "origin": "msl|authored", "disposition": "record", "text": "..." } ],
  "run": { "solver": "dassl", "rtol": 1e-6, "start": 0.0, "stop": 10.0, "interval": 0.02,
           "events": [ { "t": 3.21, "kind": "time|state|terminate" } ],
           "termination": { "reason": "stopTime|TerminateSimulation", "t": 10.0 } },
  "refinement": { "ratio": 10, "max_rel_dev": 3.1e-6, "event_time_dev": 2e-7, "excluded_points": [], "verdict": "pass" },
  "ledger": {
    "first_law": { "thermal": { "max_abs_residual": 0.0, "rel": 0.0 }, "mechanical": {}, "hydraulic": {}, "combined": {} },
    "named_terms": { "W_amb": 0.0, "W_exp_elev": 0.0, "U_unacc": 0.0 },
    "second_law": { "sigma_min": 0.0, "entropy_closure_rel": 0.0, "net_entropy_generated": 0.0 },
    "verdict": "pass" },
  "answers": [ { "query": "...", "observable": "tank.level", "t": 12.5, "value": 0.1234, "unit": "m",
                 "observable_note": "applied_force reported as f_constant, not $.f" } ]
}
```

Canonicalization: UTF-8, sorted keys, floats in shortest round-trip repr, no timestamps inside the hashed body (a wrapper carries `created_at`).

### 4.6 Exemplar-Based LLM Trap Sheet (structure; no card generator)

One hand-maintained Markdown page, shipped beside `allowlist.toml` and frozen with it at `R2`. It is **not generated**. Each entry is ≤10 lines:

```
### T03 · OpenTank starts empty / free temperature      [rows W1-F01 · kinds K1 K4 · caught by A-07 A-11 B-06 B-07]
WRONG:  Modelica.Thermal.FluidHeatFlow.Components.OpenTank tank(ATank=A, hTank=H, useHeatPort=false);
RIGHT:  Modelica.Thermal.FluidHeatFlow.Components.OpenTank tank(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(),
          ATank=A, hTank=H, pAmbient=p_amb_hyd, g=g, useHeatPort=true, T0=T_init, T0fixed=true,
          level(fixed=true, start=h0));
WHY:    no initial-level parameter exists (OpenTank.mo:20 level start=0); pAmbient/ATank/hTank are start-only.
```

Planned entries (one line each in the index):
- `T01` Damper `useHeatPort` / `d(start=0)`
- `T02` `frictionLoss=0` bound default in Pipe and start-only in Valve
- `T03` OpenTank level/T init
- `T04` ConstantForce observable sign
- `T05` kelvin vs °C in `FixedTemperature`
- `T06` `BodyRadiation.Gr` is ε·area, not ε
- `T07` `g_n` vs stipulated `g`
- `T08` `Medium()` all-ones
- `T09` Valve → Torricelli mapping
- `T10` FHF Cylinder absolute-pressure / gauge-datum rule
- `T11` `Convection.Gc` is an input
- `T12` `Position.exact=false` hidden filter
- `T13` Fluid `System` DynamicFreeInitial
- `T14` comparator valve is isenthalpic
- `T15` RealExpression escape
- `T16` Spring `s_rel0`
- `T17` unbound `G`/`Gr`/`C` silently 0 [OMC-H]
- `T18` `TerminateSimulation` cutoff `h_cut > 0` vs `level > 0` asserts
- `T19` adiabatic closure must be explicit `FixedHeatFlow(0)`
- `T20` `CombiTimeTable` → `TimeTable`

Every planted-trap mutant in the `R1a`/`R2` battery maps to at least one sheet entry *and* at least one rule. A mutant caught by no rule is an `R1a` exit blocker.

---

## 5. Flagged Disagreements & Open Items for Stage B

| # | Location | Issue | Proposed resolution |
| --- | --- | --- | --- |
| `D1` | Capability map §2.1 row "Time-varying environmental exposure" and route `MSL-M` text (`tableOnFile=false`) | `TimeTable` has no `tableOnFile` parameter. `CombiTimeTable` is backed by `ExternalCombiTimeTable` → `external "C"` **even with `tableOnFile=false`** (`Blocks/Sources.mo:1655-1658`, `Blocks/Types.mo:101,120`). | Wave 1 admits `Blocks.Sources.TimeTable` (pure Modelica, literal table) and **bans `CombiTimeTable`**. Keep `tableOnFile`/`fileName` as lexical custody tokens. |
| `D2` | Capability map §2.1 (radial shells, radiation) and §2.3 (Stokes drag) marked `MSL-N` | `G`, `Gr`, `C` have no defaults (`K1`; OMC is expected to substitute 0 with a warning [OMC-H]). Stokes drag needs `Damper(useHeatPort=true)` plus an explicit weight force with traced `g`. | Reclassify as `MSL-M`, or redefine `MSL-N` as "only traced mandatory physical parameters, no trap overrides". |
| `D3` | Capability map §2.3 hydraulic-press row ("explicit ambient datum on exposed faces") | `FluidHeatFlow.Cylinder` force uses absolute port pressure with no ambient term (`Cylinder.mo:18`). Mixed datums are not lint-checkable in general. | **Mandatory gauge datum (`p_amb_hyd = 0`) in the `FluidHeatFlow` tier** (rule `DATUM-P-FHF`). Absolute datums live only in tier `C` and `IdealGasCylinder` (`p_amb`). |
| `D4` | Capability map §2.3 (generic `FluidHeatFlow` use) | `TwoPort` stores `m·cv·T` (`TwoPort.mo:44`) but transports `cp·T`, so `cp ≠ cv` media (e.g. `Air_30degC`) break the first law in `Pipe(m>0)`. | **Liquid-only media (`cp == cv`) in tier `F`.** Gas belongs to `SweptVolume` / `IdealGasCylinder`. |
| `D5` | Synthesis §2.2 item 2 ("ConditionalHeatPort … exports dissipation to invisible fixed temperature") | That is true for `PartialElementaryConditionalHeatPort` (Resistor). `Damper` uses the **`WithoutT`** variant (`PartialElementaryConditionalHeatPortWithoutT.mo:4-11`), where `lossPower` simply leaves the model with no temperature. | Correct the wording. The remedy is unchanged (`useHeatPort=true` mandatory; the ledger catches both). |
| `D6` | Capability map §2.3 / roadmap `R1a` (3): Fluid `OpenTank`+`ValveIncompressible` cross-check | `PartialValve` is isenthalpic (`Valves.mo:649-651`), so valve dissipation never becomes heat (`K11`). Laminarization below `dp_turbulent` (`:21-23`) distorts the Torricelli tail. | Narrow the comparator to a **hydraulic-only** cross-check (level trajectory, drain time to `h_cut` with `ρ g h_cut ≫ dp_small`). Combined thermal-hydraulic closure is claimed only for tier `F` with `frictionLoss = 1`. |
| `D7` | Capability map §4 item 2 ("zero changes to `G-lint` or `G-ledger` Python logic") | True for scalar-connector domains. `QuasiStatic` (complex power) and `MultiBody`/`PlanarMechanics` (vector/frame energy) need evaluator primitives. | Restate as **"zero rule-logic changes; bounded, versioned evaluator-primitive additions (~50–150 LOC) for complex/vector domains"**. |
| `D8` | Capability map §2.2 `R1a` `SweptVolume` witness | Ambient pressure comes from `system.p_ambient` (`Machines.mo:29`), not a local parameter. `System.energyDynamics = DynamicFreeInitial` (`System.mo:22-27`) leaves gas states unfixed. | Rule `DATUM-P-FL` plus mandatory `FixedInitial`, `p_start`, `T_start`, `nPorts=0`, `use_HeatTransfer` explicit (row `W1-C02`). |
| `D9` | Capability map §2.3 "`FluidHeatFlow.Pipe` … (non-reversing regime)" | Source handles reversal symmetrically (`SimpleFriction.mo:31-37`, `TwoPort.mo:37,50-51`). The ledger's `upwind` terms cover reversal. | Drop the restriction, or keep it only as a lesson-level simplification (not a lint rule). |
| `D10` | Synthesis §5 `R1a` benchmark 1 ("EMF-damped spring + optional R(T)") | Superseded by owner scope (no Electrical in Wave 1). Capability map §5 already substitutes `Mass`+`Spring`+`Damper(useHeatPort=true)`+`HeatCapacitor`+`BodyRadiation`. | Stage B should record the supersession explicitly so `R1a` does not inherit the stale benchmark. |
| `D11` | Capability map §2.3 `MB-5` draining row | The `FluidHeatFlow.OpenTank` initial level has **no parameter**. It must use `level(fixed=true, start=h0)` (MSL idiom `Examples/TestOpenTank.mo:13`) plus `T0fixed=true`. The `Valve` Torricelli mapping needs `rho0 = medium.rho`, `Kv1 = Cd·a·sqrt(2·dp0/rho0)`, `y ≡ y1`. | Add to the map row and to trap sheet `T03`/`T09`. |
| `D12` | Capability map §2.2 quasi-static row (`Position` progress parameter λ) | `Position.exact=false` (the default) inserts a hidden 50 Hz Bessel filter with its own initial equation (`Position.mo:7-10,28-42`). | `exact` is mandatory and explicit; prefer `exact=true` with a massless quasi-static piston driven by `Ramp`. |
| `D13` | Open item (`OD-3`) | Whether tier `C` is visible to `R2` authors. | Default `status = "comparator"` (`R1a` witnesses and evaluator only), unless the owner chooses the `Modelica.Fluid` teaching route. |

**`[OMC-H]` items to resolve before any dependent rule is frozen (`R1a` exit checklist):**
- the exact `W-PARAM-START` / `W-INIT-*` message IDs, and whether a parameter with *no* binding and *no* start becomes 0 with a warning;
- the parse-only AST API names and outputs (§3.4);
- generated zero-flow equations for unconnected ports;
- `--unitChecking` behaviour and its MSL noise level;
- `-override` handling of structural parameters;
- duplicated event rows in CSV output;
- range-attribute violation severity for `SimpleAir`;
- index reduction of `Position(exact=true)` with a `Ramp` input.

---

## 6. Provenance & Telemetry

- **Executed model (self-reported):** `claude-opus-5-5` (`claudeAgent`). The configured effort and option values (Row G2) are not observable from inside the run: `configured, not verified at runtime`.
- **Read-only sources:**
  - MSL 4.1.0 files cited in §1 (Thermal/HeatTransfer, Thermal/FluidHeatFlow, Mechanics/Translational, Blocks/{Sources,Logical,Interfaces,Types}, Fluid/{System,Machines,Vessels,Valves,Sources,Interfaces}, Media/{package,Air/SimpleAir,Water/package}, Constants);
  - `HEAD` documents `r0/capability-map-and-roadmap.md` and `modelica-native/modelica-native-synthesis.md`;
  - `snapshots/MANIFEST.json` in the root checkout (read to obtain the pin verification commands).
- **Zero writes** outside this single file. No OpenModelica, engine, or test execution.
