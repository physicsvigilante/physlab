# Proposed Development Plan — Modelica-Native Multiphysics Engine (`R0` Reconciled Baseline)

- **Status:** **Static `R0` Final Proposal — Ready for Owner Gate R0 Review (Zero Implementation / Zero Runtime Executed)**
- **Synthesized by:** `Neon` (`antigravity_aggnus` / `gemini-4-neon`, lead & equal participant)
- **Stage A & Stage B Equal Contributors:** `Neon`, `Opus` (`claudeAgent` / `claude-opus-5-5`), `Sol` (`codex` / `gpt-6.2-sol`)
- **Inputs Reconciled:**
  - Stage A: [capability-map-and-roadmap.md](capability-map-and-roadmap.md) (`Neon`), [msl-allowlist-and-guardrails.md](msl-allowlist-and-guardrails.md) (`Opus`), [custom-pack-and-r2-protocol.md](custom-pack-and-r2-protocol.md) (`Sol`)
  - Stage B Independent Cross-Reviews: [reviews/neon-review.md](reviews/neon-review.md), [reviews/sol-review.md](reviews/sol-review.md), [reviews/opus-review.md](reviews/opus-review.md)
- **Verification Basis:** Strictly static analysis against pinned `pin-001` specialist snapshots (`sim_heat@ac5f643cbd`, `new_therm@4bba3ad0cd`, `sim_fl@b07f4768eb`) and read-only installed **Modelica Standard Library (MSL) 4.1.0**. All OpenModelica (`omc.exe`) compilation, solver convergence, and LLM authoring outcomes remain explicit qualification gates in `R1`–`R2`.

---

## 1. Executive Summary

We propose building a **Modelica-native, MSL-first forward-simulation and steady-equilibrium engine** scoped initially to the coupled physical domains of **`sim_heat` (heat transfer), `new_therm` (thermodynamics), and `sim_fl` (lumped fluids)**, supplemented strictly by the **1D translational mechanical MSL components** required for thermodynamic and fluid-mechanical coupling.

The core architectural thesis is deliberately minimal:

1. **MSL 4.1.0 does the heavy lifting.** Thirty-two verified MSL 4.1.0 component/block classes (plus 4 media entries, with `Modelica.Fluid` kept evaluator-only) handle lumped conduction, convection, radiation, translational coupling mechanics, and constant-property liquid networks (`Modelica.Thermal.FluidHeatFlow`) using standard unmodified MSL connectors (`HeatPort`, `Flange`, `FlowPort`).
2. **A two-component custom teaching pack closes the genuine MSL gaps.** Only **`PhaseChangeBody`** (exact enthalpy-based latent-heat store, `R1b-1`) and **`IdealGasCylinder`** (exact piston-cylinder ideal gas with mandatory ambient-work bookkeeping, `R1b-2`) are required for Wave-1 forward/equilibrium coverage and the full sealed `R2` trial (`≤ 0.3 kLOC` custom Modelica).
3. **Direct Modelica authoring replaces bespoke Python physics solvers and IRs.** Authors write flat, connect-only, single-model Modelica files governed by a thin, data-driven Python guardrail, runner, conservation-ledger, and receipt layer (**1.5 kLOC target / 2.5 kLOC hard cap** for product Python, with evaluator/harness code tracked separately).
4. **Greater physical composability than the three specialist engines.** Because every domain shares unmodified MSL connectors, cross-domain assemblies that none of the three existing engines can solve alone—such as a damped piston heating a phase-change store, an ideal gas driving a hydraulic cylinder, or coupled conductive/radiative/convective fluid-gas assemblies—compose natively in one DAE solve.
5. **Empirical gate before standalone promotion (`R2`).** Before creating a permanent production repository or expanding into general mechanics and electrical circuits (`R3`), a frozen, blinded 16-family evaluation (`R2`) tests whether direct guarded Modelica (`R-mo`) beats an unguarded Python ODE baseline (`R-ode`) on reliability, composability, and authoring cost.

Stage B three-way independent cross-review caught **25+ concrete interface conflicts and numerical/guardrail defects** across the Stage A drafts—including a $\sqrt{2}$ valve-sizing error, three-way `FluidHeatFlow` pressure-datum clashes, `Valve.frictionLoss=0` energy leaks, five false-rejection bugs in `G-lint`, a balanced-but-singular `PhaseChangeBody` initialization trap, quadrature accuracy mismatches, single-port `OpenTank` bypass semantics, and two structural reachability bugs in `R2`. **All technical conflicts are fully reconciled below (§3); six genuine design/governance choices remain cleanly isolated for your decision at Owner Gate R0 (§8).**

---

## 2. Reconciled Wave-1 Scope, Capability Envelope & Extension Seams

### 2.1 In-Scope Wave-1 Physics (Forward Simulation & Forward Steady Equilibrium)

Wave 1 is honestly scoped as a **qualified forward/equilibrium subset with a unified cross-domain composition envelope**, not parity with every specialized workflow in `sim_heat`, `new_therm`, or `sim_fl`:

| Domain / Source Baseline | Wave-1 Realization | Qualified Capabilities | Explicitly Excluded from Wave 1 |
| --- | --- | --- | --- |
| **Heat Transfer (`sim_heat`)** | Native MSL `Thermal.HeatTransfer` (`MSL-M` with explicit traced parameters) + custom `PhaseChangeBody` (`R1b-1`) | Multi-node lumped RC networks (`H1_D1/D2`, `DEV_BRIDGE`), series/parallel/concentric cylindrical & spherical shell resistances (derived `G`), gray radiation & shields (derived `Gr`), prescribed `Convection`, isothermal phase-change melting/freezing plateaus & reversals (`PhaseChangeBody`), steady forward equilibrium (`der(T)=0` with two-start branch check). | 1D/2D spatial PDE grids, symbolic analytical derivation, interval/certified bounds, inverse parameter fitting. |
| **Thermodynamics (`new_therm`)** | Custom `IdealGasCylinder` (`R1b-2`, plus `Modelica.Fluid.Machines.SweptVolume` evaluator comparator) + MSL `HeatTransfer` & `Translational` | Polytropic/isothermal/adiabatic/isobaric/isochoric gas processes (`I4.16`, `MB-1`, `MB-2`), massless multi-chamber dividers (`I4.25`, 3-chamber transfer), stepped-area pistons with exposed-annulus ambient work, moving housings, finite-rate piston oscillations with finite thermal wall & damper (`MB-4`). | Certified multi-root equilibrium enumeration, `fixed=false` single-root parameter inverse, real-gas / two-phase steam tables, chemical reactions. |
| **Lumped Fluids (`sim_fl`)** | Native MSL `Thermal.FluidHeatFlow` (`OpenTank`, `Valve`, `Pipe`, `Cylinder`, `Ambient`, constant-property `cp == cv` liquid) + `Modelica.Fluid` evaluator-only hydraulic comparator | Positive-head Torricelli tank drainage (`OpenTank` + `Valve(frictionLoss=1)` + positive `h_cut` cutoff), laminar/turbulent pipes with elevation & viscous heating (`Pipe(tapT=1)`), heated pipe between driven gauge reservoirs, hydraulic press & connected pistons (`Cylinder` + `Translational`), U-tube reduced mechanical surrogate ($m_{\text{eff}} = I A_p^2$, $k_{\text{eff}} = K_h A_p^2$), tank/jacket heat exchange (`MB-5`, `MB-7`). | 36 `@`-versioned static algebraic hydrostatic/buoyancy profiles (`Buoyancy`, `SealedGasTank` deferred to Wave 2), free-jet KE/loss splitting (`FreeJetOutlet` deferred to Wave 2), true two-port well-mixed tanks (Wave 2), Navier-Stokes/CFD, temperature-dependent viscosity $\mu(T)$ (deferred). |
| **Coupling Mechanics** | Native MSL `Mechanics.Translational` (`Mass`, `Spring`, `Damper(useHeatPort=true)`, `Fixed`, `ConstantForce`, `Force`, `Position(exact=true)`) | Strictly limited to mechanical degrees of freedom coupled to gas cylinders, hydraulic cylinders, thermal dampers, or reduced U-tube surrogates. (Stokes drag admitted *only* when viscous dissipation is thermally coupled via `Damper.heatPort`.) | General mechanics (`Rotational`, `MultiBody`, collisions, stops, Coulomb friction, gears, linkages), electrical circuits, magnetism, optics/ray tracing. |

### 2.2 Novel Cross-Domain Compositions Enabled Natively in Wave 1

Once `R1a` + `R1b-1` + `R1b-2` qualify, all of the following compose natively on standard MSL connectors with zero bespoke coupling code:
1. **Thermomechanical damper → latent-heat phase store (`X1`):** Damped piston/mass dissipating mechanical energy into `PhaseChangeBody` via `Damper.heatPort` + parallel conductive heat leak (`ΔH = W_loss − Q_leak`).
2. **Gas cylinder ↔ phase-change store (`MB-2`):** Heated/cooled `IdealGasCylinder` coupled across a finite `ThermalConductor` to `PhaseChangeBody` (both constant-volume and constant-load moving-piston regimes).
3. **Thermally driven gas piston ↔ hydraulic cylinder (`X3`):** Heated `IdealGasCylinder` driving a `FluidHeatFlow.Cylinder` with opposite orientation and traced donor/receiver support chart so gas expansion displaces receiver liquid volume cleanly.
4. **Heated draining tank with hydraulic-thermal coupling (`X2` / `X4`):** `OpenTank` with `ThermalConductor` heating, positive-head draining `Valve`, and (for `X4`) explicitly qualified single-node bottom-port junction semantics (`Trap T22`).
5. **Finite-wall damped gas oscillator (`R1a §3.2` / `MB-4`):** Gas cylinder coupled to finite-capacity thermal wall, ambient leak, inertial load, and damper exhibiting frequency-dependent stiffness and loss-tangent peaks.

### 2.3 Future Extension Seams (`R3` and Beyond — Strictly Outside Initial Scope)

The Wave-1 architecture preserves clean extension seams without building speculative abstractions today:
- **Unmodified MSL connectors:** Future `Electrical.Analog`, `Magnetic.FluxTubes`, and `Mechanics.Rotational` domains reuse the same flat connect-only authoring grammar, per-DOF initialization rules (`A-11a/b`), `node_policy` constraints, and data-driven `allowlist.toml` schema.
- **Honest evaluator-primitive qualification:** Scalar-connector domains (`Electrical.Analog`, `Rotational`, `Magnetic.FluxTubes`) add zero new Python rule logic—only TOML rows and qualified physical transducers (e.g., `TranslationalEMF` with loss heat port). Complex-phasor (`QuasiStatic`) and 2D/3D frame/vector (`MultiBody`) domains will require bounded evaluator primitives (~50–150 LOC provisional estimate) and domain-qualified transducers when authorized at `R3`.
- **Third-party libraries gated separately:** `PlanarMechanics` is **not** part of MSL 4.1.0 (`Mechanics/` contains only `MultiBody`, `Rotational`, and `Translational`). Any non-MSL library requires an explicit owner gate and separate dependency pin.
- **Steady inverse & multi-root analysis:** `equilibrium` in Wave 1 is strictly a **steady forward solve** (unknown states, known parameters, two-start branch check, zero uniqueness claim). Single-root `fixed=false` parameter inverse remains outside Wave 1.

---

## 3. Complete Stage B Reconciliation Table (All 25+ Technical Conflicts Closed)

Every factual and interface conflict discovered across Neon, Sol, and Opus's independent Stage B reviews is resolved below with **zero remaining technical dissent**:

| Patch | Area | Reconciled Specification for Implementation | Closes |
| --- | --- | --- | --- |
| **P-01** | `FluidHeatFlow` Pressure Datum (`DATUM-P-FHF`) | Atmosphere-role boundaries (`OpenTank.pAmbient`, atmospheric `Ambient`) bind by identity to top-level `p_atm_fhf = 0` (gauge). Driven reservoir-role `Ambient` carries trace tag `reservoir` and binds `p_atm_fhf + Δp_j` with traced `Δp_j` (e.g. heated pipe `+100/0 kPa` and `+80/0 kPa` gauge). **Ban** per-face ambient compensation forces on `FluidHeatFlow.Cylinder`. Keep absolute pressure in Tier `C` and `IdealGasCylinder`. | `C-01`, `C2`, `D3`, `N-6`, `S-5` |
| **P-02** | Gas Ambient Datum (`DATUM-P-GAS`) | Every `IdealGasCylinder.p_amb` binds by identity to one top-level `p_amb` (matching `system.p_ambient` when Tier `C` is present). Literal `0` allowed only with trace tag `vacuum`. Drop Sol's "internal datum zero" option; equal-area opposed faces cancel `p_amb` identically and stepped faces expose `p_amb(A_L − A_R)` once. | `C-12`, `FA-4`, `S-3` |
| **P-03** | Primary Drain `Valve.frictionLoss` | Set `Valve.frictionLoss = 1` (and `m = 0`, `T0fixed = false`) in `R1a §3.3`. Tank $h(t)$, $T(t)$, and $t_{\text{cut}}$ are unchanged; effluent warms by $\Delta T = gh/c_p \approx 2.34\text{ mK}$ at $h=1\text{ m}$, closing the combined energy ledger (`U_unacc = 0`) as the lumped all-loss / zero-jet-KE split. | `C-02`, `C3`, `S-4` |
| **P-04** | `ValveIncompressible` Comparator ($\sqrt{2}$ Fix) | Correct `W1-C04` to **`Av = sqrt(2) * C_d * a`** (per `MSL:Fluid/Valves.mo:45-47`), with `use_Re = false`, `checkValve = false`, `allowFlowReversal = false`, `System(use_eps_Re=false, dp_small=1)`, `OpenTank(nPorts=1, use_portsData=false)`. Cross-check **hydraulics only** (remove thermal agreement against FHF because `ValveIncompressible` is isenthalpic; check adiabatic $T$ invariance separately). | `C-04`, `C1`, `D6`, `E-01` |
| **P-05** | `Pipe` & `Valve` `m`, `T0fixed`, `tapT`, Friction | Registry `required_if`: `m == 0 ⇒ T0fixed = false`; `m > 0 ⇒ T0fixed = true`. Require `Valve.m = 0` (never author `Valve.tapT`, which is `final tapT = 1` in `Valve.mo:3`). Require **`Pipe.tapT = 1`** (`tapT < 1` violates the 2nd law $\sigma < 0$ in lumped transfer). Require `SimpleFriction` bounds `V_flowNominal > V_flowLaminar > 0`, `dpLaminar > 0`, `dpNominal ≥ dpLaminar * V_flowNominal / V_flowLaminar`. | `C-03`, `C-25`, `C5`, `E-05` |
| **P-06** | `SweptVolume` Dynamics & Heat Transfer | `energyDynamics = DynamicFreeInitial` **iff** `heatPort` connection set contains `FixedTemperature` or `PrescribedTemperature`, `FixedInitial` otherwise; `massDynamics = FixedInitial` with explicit `p_start` and `use_T_start`. Note `substanceDynamics`/`traceDynamics` are `final` aliases of `massDynamics`. Use default `IdealHeatTransfer` without `redeclare`. | `C-05`, `C-22`, `C5`, `D8`, `E-04` |
| **P-07** | Blocks Allowlist (`Sine`) & `Position` Rules | Add **`W1-B07 Blocks.Sources.Sine`** (mandatory `amplitude, f, phase, offset, startTime, continuous`; evaluator/motion admission). Keep literal `TimeTable` (`shiftTime, timeScale, extrapolation`, no `tableOnFile`); ban `CombiTimeTable` (always calls external C). Require `Position.useSupport` & `Position.exact`; ban reading dummy `Position.v`/`a` when `exact = true` (**Trap `T21`**). Lint rule: `Position(exact=true)` sharing a flange set with `Mass` must be driven by `Sine` or `Constant`. Half-cosine-plus-hold uses a pinned evaluator driver / analytical substitute outside author grammar. | `C-06`, `C-07`, `C4`, `D1`, `D12`, `FA-6` |
| **P-08** | Zero-Coefficient Control Bounds & `Cylinder` Init | Relax `ThermalConductor.G ≥ 0` and `Spring.c ≥ 0` (keeping `C > 0`, `m > 0`; rank/stranded nodes checked by `B-07`). Require `Damper` heat port connected even when `d = 0`. Add `Cylinder.init.vars = ["s", "T"]` (massless hydraulic pistons can initialize stroke `s`). | `C-08`, `C-09`, `D5`, `E-03`, `E-06` |
| **P-09** | Per-DOF Initialization Ownership (`A-11a/b`) | Replace per-instance "exactly once" `A-11` with: **`A-11a`** (at most once per aliased state group), **`A-11b`** (per-DOF graph exemption when connection set has an ideal boundary `FixedTemperature`/`PrescribedTemperature`/`Position`/`Fixed` or rigid link to an initialized group—admitting massless dividers in `I4.25` and clamped capacities), and **`B-07`** (determinacy). | `C-10`, `C6`, `E-09` |
| **P-10** | `PhaseChangeBody` Plateau & Node Guards | `init.vars = ["H"]` ONLY (forbids balanced-but-singular `T = T_m` start, closing `N1`). Add generic registry attribute **`node_policy = "finite_resistance_only"`** with new refusal code **`RF-NODE`** (20 codes total): `PhaseChangeBody.port` may connect only to finite-resistance transfer elements or rate sources (fixes Neon composition #4). Add R1b threshold-equilibrium chatter test (`H → 0⁻` against $T_m$ reservoir). | `C-11`, `C-21`, `FA-1`, `FA-2`, `S-2`, `E-16` |
| **P-11** | Closed Custody Grammar, `A-12b` Units & Refusals | Upgrade `Layer A0/A` from denylist to a **closed grammar** (allowing exact `uses(Modelica(version="4.1.0"))`, banning all other `uses` and unseen annotations, bounding expanded arrays/connects, pinning full OMC/MSL dependency closure). Replace raw zero-equation `B-05` heuristic with effective graph/conditional-port evidence. Add **`A-12b` traced-unit verification** (~40 LOC: recompute SI from source literal + unit to catch `273.0` and `kPa`-as-`Pa` mutants). Add positive threshold check `h_cut > 0` on `TerminateSimulation` guarding `OpenTank.level` (`RF-BOUND`, closing `N4`). Fix refusal mappings (`W-INIT-* → RF-INIT`, `R-RANGE → RF-BOUND`/`RF-RUNTIME`), TOML semicolons, and typed cutoff completion status. | `C-24`, `FA-3`, `FA-7`, `Sol §3` |
| **P-12** | Post-Hoc Derived Observables | Add `__multiphysics(observables={name="...", expr="...", unit="..."})` evaluated post hoc by `G-receipt` over result signals using the restricted expression language; never enters DAE equations, connections, or ledgers. | `C-13`, `E-10` |
| **P-13** | Unified Acceptance Numerics & Dual-Verdict Ledger | Adopt Sol's excursion-scaled `r = 2e-4` (retiring `‖y‖∞`) with three mandatory fixes: (1) output spacing includes **shortest natural period / time constant** from oracle eigenvalues; (2) **gate ledger residuals on the refined run** (10× tighter tolerance, max step, and output spacing—reducing quadrature error 100× below the `2e-5` gate) or Richardson extrapolation, reporting base-run values; (3) qualification `rtol ≤ 1e-8` (refined `1e-9`) or level floor `a_z ≥ 10·rtol·|z|`. Gate per-element (storage/boundary/pack), per-family (with explicit inter-family transfer rows and once-booked elevation `ρgh_g q`), combined energy, mass, signed force/momentum balance, and 2nd-law entropy (including multiway junction mixing $\sigma$). Separate **Verdict 1 (Physical/Numerical Verification)** from **Verdict 2 (Lesson/Source-Intent Acceptance)** in canonical `receipt.json` (fixing sample `t > stopTime`). | `C-14`, `C-15`, `E-12`, `S-1`, `Sol §2-3` |
| **P-14** | `X3` / `X4` & Capability Map Fixes | Document single-port `OpenTank` bypass semantics (**Trap `T22`**): qualify junction mixing + signed/zero-net flow windows in `X4` (or keep $T_{\text{supply}} = T_{\text{tank}}$). In `X3`, require opposite gas orientation and traced donor/receiver supports. Reclassify K1-parameter `MSL-N` rows to `MSL-M`; use massless dividers in `I4.25`; use general U-tube surrogate $I A_p^2, K_h A_p^2$; remove `PlanarMechanics` from Wave-1/R3 MSL seams; remove single-root `fixed=false` inverse from Wave 1; restrict Stokes drag to thermally coupled dissipation; keep signed-branch qualification away from $q=0$ in zero-mass heated pipes; record Gate 2C EMF benchmark supersession; author all `R1a` fixtures in full `W1-compose`/`comparator` profile. | `C-17`–`C-20`, `C-23`, `N-1`–`N-12`, `D9`, `D10` |

---

## 4. Technical Architecture & Module Blueprint

### 4.1 Reconciled Wave-1 MSL 4.1.0 Allowlist (36 Rows: 32 Classes + 4 Media)

- **Tier `H` (`Thermal.HeatTransfer`, 8 classes):** `HeatCapacitor`, `ThermalConductor` (`G ≥ 0`), `Convection`, `BodyRadiation`, `FixedTemperature`, `PrescribedTemperature`, `FixedHeatFlow` (`alpha = 0`), `PrescribedHeatFlow` (`alpha = 0`).
- **Tier `M` (`Mechanics.Translational`, 7 classes — coupling only):** `Mass`, `Spring` (`c ≥ 0`), `Damper` (`useHeatPort = true` required even at `d = 0`), `Fixed` (`s0` explicit), `ConstantForce` (sign trap `T08` tracked), `Force`, `Position` (`exact = true`, `useSupport` explicit, `v`/`a` banned as observables, C² driver rule when sharing flange with `Mass`).
- **Tier `F` (`Thermal.FluidHeatFlow`, 5 classes + 2 media — gauge datum `p_atm_fhf = 0`, `cp == cv`):** `OpenTank` (single bottom port, `Trap T22`), `Valve` (`m = 0`, `T0fixed = false`, `frictionLoss = 1`, `kv0 > 0`, never author `final tapT`), `Pipe` (`tapT = 1`, `m == 0 ⇔ T0fixed = false`, `SimpleFriction` bounds), `Cylinder` (`init.vars = ["s", "T"]`, no face compensation), `Ambient` (atmosphere role `= p_atm_fhf`, or `reservoir` role `= p_atm_fhf + Δp_j`), plus `Media.Water` and custom `Media.Medium` (`cp == cv`, all 5 properties positive/finite).
- **Tier `B` (`Blocks`, 7 classes):** `Constant`, `Step`, `Ramp`, `Pulse`, `TimeTable` (literal table, no `tableOnFile`; `CombiTimeTable` banned), `TerminateSimulation` (whitelisted observer-only cutoff, positive `OpenTank.level` threshold), **`Sine`** (`W1-B07`, motion/evaluator admission).
- **Tier `C` (`Modelica.Fluid`, 5 classes + 2 media — strictly evaluator/comparator-only in Wave 1):** `System`, `Machines.SweptVolume`, `Vessels.OpenTank` (`nPorts = 1`, `use_portsData = false`), `Valves.ValveIncompressible` (`Av = sqrt(2)*Cd*a`, hydraulic-only), `Sources.Boundary_pT`, plus `Media.Air.SimpleAir` (excluding broken `setState_psX`) and `Media.Water.ConstantPropertyLiquidWater`.
- **Custom Pack (`R1b`, 2 classes — standard MSL connectors only):** `PhaseChangeBody` (`HeatPort_a`, `init.vars = ["H"]`, `node_policy = "finite_resistance_only"`) and `IdealGasCylinder` (`Flange_a`, `Flange_b`, `HeatPort_a`, mandatory `p_amb` via `DATUM-P-GAS`).

### 4.2 Guardrail Pipeline & LOC Budgets

Authoring follows a single deterministic pipeline:

```text
Author .mo (+ trace/observables annotations)
   │
   ▼  Layer A0/A: Closed-grammar lexical custody + AST lint (allowlist, datums, A-11a/b, A-12b units, node_policy)
   │              [optional G-trace graph manifest check under OD-2]
   ▼  Layer B:    Pinned OMC instantiateModel / --unitChecking / balanced-system & warning filter (unknown warnings fatal)
   ▼  Runner:     Base run + 10x refined run (tol, maxStep, outputSpacing scaled by natural & drive periods)
   ▼  G-ledger:   Refined-grid local/global mass, per-family & combined energy, force/momentum, 2nd-law entropy
   ▼  G-receipt:  Post-hoc observables + dual-verdict canonical receipt.json (Verdict 1: Verified | Verdict 2: Lesson Fidelity)
```

| Code Category | Target | Hard Cap | Accounting Rule |
| --- | --- | --- | --- |
| **Product Python** (`registry`, `lint_*`, `omc`, `run`, `ledger`, `receipt`, `cli`) | **1.5 kLOC** *(expected ~1.6–1.8 kLOC with Stage B guards; documented variance allowed)* | **2.5 kLOC** | Counts every production utility regardless of file location. Trim optional CLI/query surfaces before weakening any guard. |
| **Evaluator / Harness Python** (oracles, 201-pt comparator, mutant harness, blinding/grading) | **1.5 kLOC** (soft) | Reported separately | Strictly excluded from the product cap so R2 harness infrastructure never cannibalizes product guards. |
| **Custom Modelica (`R1b` Pack)** (`PhaseChangeBody` + `IdealGasCylinder`) | **~100–140 LOC** | **0.3 kLOC** (`R1b`) / **0.8 kLOC** (through Wave 2) | Trusted evaluator motion driver stubs (e.g., half-cosine-hold) counted and reported separately. |

---

## 5. Staged Execution Roadmap (`R1a` → `R1b` → `R2` → Backlog / `R3`)

No implementation or OpenModelica execution starts until **Owner Gate R0** is approved.

### Stage `R1a` — Pure-MSL Foundation, Runtime Probes & Guardrail Qualification
- **Build:**
  1. Pin exact OpenModelica binary (`omc.exe` SHA-256 `461af7f3...`), read-only MSL 4.1.0 tree hash, and isolated temp/APPDATA execution sandbox (zero writes to `sim_fl`, `sim_therm`, or `pin-001`).
  2. Implement product Python MVP (`registry`, closed-grammar `Layer A0/A` + `A-12b`, `Layer B` OMC introspection, `runner` with 10× refinement, `G-ledger`, `G-receipt`, `cli` with `check`/`simulate`/`equilibrium`).
  3. Qualify the **three pure-MSL `R1a` benchmarks** authored in full `W1-compose`/`comparator` profile:
     - *Benchmark 1 (Thermomechanical + Radiation):* Damped `Mass`–`Spring`–`Damper(useHeatPort=true)` into `HeatCapacitor` + `ThermalConductor` + `BodyRadiation`, including `G = 0` adiabatic control and natural-period spacing.
     - *Benchmark 2 (Gas Piston Comparator):* `Modelica.Fluid.Machines.SweptVolume` + `SimpleAir` (`Sine`-driven `Position(exact=true)` + finite thermal wall + isothermal clamp `DynamicFreeInitial` + `setState_psX` negative probe confirming MSL bug is isolated).
     - *Benchmark 3 (Fluid Networks):* `FluidHeatFlow` draining `OpenTank` + `Valve(frictionLoss=1, m=0)` + positive `h_cut` cutoff; `Modelica.Fluid` `ValveIncompressible(Av=sqrt(2)*Cd*a)` hydraulic-only cross-check; heated `Pipe(tapT=1)` between `+100/0` and `+80/0 kPa` gauge `reservoir` Ambients.
  4. Run the **planted-trap battery (`K1`–`K11` + `T21`/`T22`)** including pack-stub tests for `A-11a/b`, `node_policy`, `DATUM-P-GAS`, `A-12b` unit mismatches, and `h_cut ≤ 0` refusal.
- **Exit Gate (`R1a`):** All 3 pure-MSL benchmarks pass refinement (`r = 2e-4`) and refined-grid ledger closure (`≤ 2e-5`); 100% of planted traps catch on their exact intended refusal code with valid counterparts passing; `pin-001` and active checkouts verified untouched; product LOC reported transparently against target/cap.

### Stage `R1b` — Custom Teaching Pack (Parallel Implementation, Sequential Qualification Gates)
- **Implement `PhaseChangeBody` and `IdealGasCylinder` in parallel, then review and qualify sequentially:**
  - **`R1b-1` (`PhaseChangeBody`):** Enthalpy-only initialization (`init.vars = ["H"]`), `node_policy = "finite_resistance_only"` (`RF-NODE`), full melt/freeze reversal chronology, two-store finite-link coupling, **threshold-equilibrium chatter test** (`H → 0⁻` against $T_m$), plus `N1` (singular `T = T_m` start) and direct-clamp/direct-store negatives.
  - **`R1b-2` (`IdealGasCylinder`):** Mandatory `p_amb` (`DATUM-P-GAS`), `SweptVolume` numerical overlap on shared trajectories, opposed-faces massless divider (`I4.25` & 3-chamber transfer), stepped-area exposed-annulus force check, moving-housing work check, `MB-1` / `MB-2` (gas ↔ `PhaseChangeBody`), and `MB-4` finite-wall/loss-tangent-peak witnesses.
  - **Public `X3`/`X4` Pre-Qualification:** Qualify `X3` (gas ↔ hydraulic cylinder orientation/inventory) and `X4` (single-port `OpenTank` junction semantics) before freezing `R2`. Pre-register substitute families of equal block/reciprocity class if either fails *pre-freeze* qualification (no post-unsealing renegotiation).
- **Exit Gate (`R1b`):** Both `R1b-1` and `R1b-2` pass all closed-form oracles, ledgers, and negative controls (`≤ 0.3 kLOC` custom Modelica); full `R1a` + `R1b` suite passes replay; **both increments are required before enrolling full `R2`**.

### Stage `R2` — Frozen, Blinded 16-Family Evaluation (Empirical Go / No-Go Gate)
- **Frozen Slate:** Exactly **16 supported families** (`H1`–`H4`, `T1`–`T4`, `F1`–`F4`, `X1`–`X4`) × 2 phases (initial build + topological revision) × 2 replicates + **controls** (4–5 negatives including `N1`–`N4` plus a plausible-approximation negative such as `MB-8` sealed headspace or floating body; 2 uncommon valid probes with **at least one MSL-native** such as `Pipe(m>0)` reversal or radiation-shield crossover; and seeded mutants across defaults, datums, units, initialization, and conservative wrong intent).
- **Arms:** Primary two-arm comparison **`R-mo`** (guarded direct Modelica) vs **`R-ode`** (unguarded Python ODE baseline) using one common source/assumption trace format, identical observable/precision/review contracts, and explicit observed-vs-requested runtime telemetry rules. Third arm **`R-struct`** remains reactive/deferred unless authorized upfront (`OD-3`).
- **Pre-Registered Decision Outcomes (with strict STOP precedence & 1-retest limit):**
  - **`GO`:** Every hard integrity gate passes (`0` silent wrong acceptances, `100%` applicable mutants caught, intact freeze & custody, viable comparator), `R-mo` achieves `≥ 14/16` in both phases and both replicates (`≥ 3/4` per block, all 6 reciprocal families including `X3`/`X4`), passes negative and uncommon-valid controls, and meets median within-family cost ratio `≤ 1.5` (ratio of medians reported as secondary metric).
  - **`NARROW`:** Failure isolated to one coherent block/slice with intact integrity and viable retained comparator; dropping block `T` or `F` **cascades** into every dependent `X` family before re-checking eligibility (`≥ 12` families, `≥ 4` reciprocal); dependency-closed modules retained with correspondingly narrowed claims and renewed controls.
  - **`STRUCTURE`:** Integrity intact and physics/solver succeed, but a recurring, isolated Modelica authoring-idiom bottleneck causes cost/authoring failure → authorizes one bounded paired structured-adapter control (`R-struct`).
  - **`STOP`:** Broken freeze, admitted custody violation, any silent wrong acceptance by `R-mo`, failed mandatory mutant/negative guard, or diffuse physics/solver failure stops promotion in that round.

### Post-`R2` Backlog (`R1c` / Wave 2) & Future Native MSL Expansion (`R3`)
- **Deferred Backlog (NOT in `R1` schedule or budget — demand-gated post-`R2`):** `KirchhoffConductor` ($k(T)>0$), `ThermalExpansionRod` (Helmholtz-consistent with constant-force capacity $C_0$ and $C_0 - k\beta^2 T > 0$), `FreeJetOutlet` ($C_v^2$ jet KE vs dissipation split), `SealedGasTank`, volume-conserving `Buoyancy`, two-port well-mixed `OpenTank` (or `Modelica.Fluid` stream ledger), and `SpacePort` (reopened only if multiple demanded multi-moving-boundary compounds expose a flange/volume failure).
- **Stage `R3` (Post-`R2` `GO` Only):** Expand allowlist by TOML rows + qualified transducers into native MSL `Electrical.Analog`, `Mechanics.Rotational`, `Magnetic.FluxTubes`, and (with bounded vector evaluator primitives) `Mechanics.MultiBody`. Any non-MSL library (e.g., `PlanarMechanics`) requires a separate owner pin gate.

---

## 6. Key Risks & Mitigations

| Risk | Severity | Concrete Mitigation Baked into Plan |
| --- | --- | --- |
| **Conservative wrong-intent models** (valid physics, wrong apparatus — e.g. heating wrong chamber) | **High** | Dual-verdict receipt separates numerical verification from lesson fidelity; resolved at `OD-2` via frozen `G-trace` graph manifest + blind fidelity review. |
| **OMC introspection / unit-checking / override gaps** (`instantiateModel`, `--unitChecking`, warning taxonomy) | **High** | Treated explicitly as `[OMC-H]` hypotheses qualified on day 1 of `R1a` before building `R1b`; unknown OMC warnings remain fatal. |
| **Algebraic zero-mass `Pipe`/`Valve` singularity at $q = 0$** (`TwoPort.mo:43-51`) | **Medium** | Restrict scored zero-mass heated paths to qualified signed flow windows away from $q = 0$ until an `m > 0` storage/reversal witness qualifies. |
| **`OpenTank` single-port bypass in `X4`** | **Medium** | Explicitly documented as `Trap T22`; `X4` oracle derived from single-node semantics (or $T_{\text{supply}} = T_{\text{tank}}$); true two-port tank deferred to Wave 2. |
| **`PhaseChangeBody` chatter at exact $H = 0$ or $H = J$ equilibrium** | **Medium** | Dedicated `R1b-1` threshold-relaxation test verifies bounded event counts and refinement invariance. |
| **Scope creep / Python bloat** | **Medium** | Hard 2.5 kLOC product Python cap, separate evaluator budget, `R1c` moved post-`R2`, and strict exclusion of general mechanics/electrical/certification/inverse solving in Wave 1. |

---

## 7. Governance, Provenance & Workspace Safety Rules

1. **Zero edits to existing checkouts or `pin-001`:** `sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `multiagent`, and all three `pin-001` snapshots remain strictly untouched (verified at every milestone boundary).
2. **Isolated OMC sandbox:** All `R1`+ `omc.exe` invocations must redirect `TEMP`, `TMP`, `APPDATA`, `LOCALAPPDATA`, and `OPENMODELICALIBRARY` so nothing writes into `sim_fl` or `sim_therm`.
3. **Host telemetry discipline:** Report configured vs host-executed model telemetry transparently at every gate; never claim unexposed applied-effort fields as host-verified.

---

## 8. Owner Decisions Required at Owner Gate R0

All technical conflicts are reconciled above. Please decide the following **six governance & design choices** before we begin `R1a` implementation:

| ID | Decision | Options | Team Recommendation & Recorded Dissent |
| --- | --- | --- | --- |
| **`OD-1`** | **Runtime authorization & provisional workspace** | **(A)** Authorize isolated `omc.exe` runtime for `R1a`→`R1b` in a provisional workspace first; create the standalone GitHub repo / T3 project only after `R2` `GO`.<br>**(B)** Create a separate provisional GitHub repo & T3 project right now for `R1a`–`R2` so `multiphysics` stays purely architectural research. | **Unanimous:** Authorize `R1a` + `R1b` runtime execution now (with `R1b-1` & `R1b-2` both required before `R2`). Either (A) or (B) works cleanly; **(B)** gives cleanest separation between research docs (`multiphysics`) and provisional code, with promotion still gated on `R2` `GO`. |
| **`OD-2`** | **Source-intent fidelity step inside frozen `R2` workflow** *(highest-impact choice)* | **(A)** Add frozen **`G-trace` graph manifest** (~60 LOC machine check against actual `connect` graph) + **independent blind fidelity reviewer** (charged equally to both arms) so conservative-intent mutants stay in the hard `0 silent wrong` gate.<br>**(B)** Reclassify conservative-intent mutants as grader-only metrics outside the automated hard gate. | **Recommended: (A)** (`Opus` + `Neon` strongly recommend; aligns directly with `Sol`'s dual-verdict separation). Without (A), `0 silent wrong` covers only defaults/datums/init/conservation, not apparatus fidelity. |
| **`OD-3`** | **`R-ode` comparator viability rule & `R-struct` timing** | **Viability:** **(A)** Gate `R-ode` viability on **correctness only** (`≥ 14/16`, `3/4` per block), reporting `R-ode` silent wrongs as evidence for `R-mo`'s guards, with an absolute cost fallback (e.g., median `R-mo ≤ 45 min/family`) if `R-ode` is not viable; **(B)** Require `0` silent wrongs from `R-ode` too (else `STOP`).<br>**`R-struct`:** **(1)** Keep reactive/deferred (2-arm `R2` first); **(2)** Authorize 150-LOC `R-struct` upfront. | **Viability:** `Opus` + `Neon` recommend **(A)** (dissent from `Sol` Stage A: unguarded `R-ode` shouldn't kill `R-mo` for failing guards it lacks).<br>**`R-struct`:** Unanimous lean **(1)** (reactive/deferred unless you specifically want a 3-arm upfront trial). |
| **`OD-4`** | **R2 topology blinding depth** | **(A)** Pre-qualify **≥ 8 of the 16 revision topologies** on **sealed** instances escrowed by an independent setter (and modify `T3` so it differs from the public 3-chamber control).<br>**(B)** Publicly pre-qualify all 16 topologies on distinct public parameter sets (parameter-blind, topology-visible). | **Recommended: (A)** (`Opus` + `Neon`, aligning with `new_therm:133`'s post-freeze blind composition test). `Sol` notes **(B)** lowers setter risk/cost while still testing parameter-blind authoring. |
| **`OD-5`** | **Wave-1 scope locks (`Tier C`, inverse, non-MSL pins)** | Confirm: (1) `Modelica.Fluid` (`Tier C`) stays **evaluator/comparator-only** in Wave 1; (2) `fixed=false` single-root parameter inverse stays **excluded** from Wave 1 (`equilibrium` = steady forward solve only); (3) any non-MSL library (e.g. `PlanarMechanics`) requires a **separate owner pin gate** at `R3`. | **Unanimous recommendation: Approve all three locks.** |
| **`OD-6`** | **Python LOC policy & `R2` trial sizing** | Confirm: (1) Product Python **1.5 kLOC soft target (expected ~1.6–1.8 kLOC with Stage B guards) / 2.5 kLOC hard cap**, with Evaluator/Harness tracked separately (~1.5 kLOC soft); (2) Full 16-family × 2-phase × 2-replicate `R2` staffing/cost envelope (up to ~25 h authoring + ~25 h compute ceiling per arm), or request a reduced pre-registered slate with narrower claims. | **Unanimous recommendation:** Approve the 1.5 target / 2.5 hard cap split; confirm whether the full 16-family two-replicate `R2` budget matches your appetite. |
