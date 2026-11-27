# Static `R0` Deliverable 1 — Capability Map, Composability Envelope & Staged Roadmap

- **Author:** `Neon` (`antigravity_aggnus` / `gemini-4-neon`, `thought_level=high`) — Stage A disjoint spec slice for Static `R0` (subject to independent cross-review by `Sol` and `Opus` in Stage B).
- **Owner-Authorized Initial Scope:** Forward simulation and equilibrium physics currently covered by **`sim_heat`, `new_therm`, and `sim_fl`**, plus MSL mechanical components wherever required for thermodynamic and fluid-mechanical coupling — achieving **greater cross-domain composability with a simpler Modelica-native architecture**. General mechanics, electrical circuits, magnetism, optics, PDEs, certified interval enclosures, symbolic answers, and multi-root inverse solving remain cleanly outside the initial development scope while preserving clean extension seams.
- **Evidence basis:** Pinned capability records (`sim_heat@ac5f643:docs/CAPABILITIES.md`, `new_therm@4bba3ad:THERMO_REQUIREMENTS_AND_CAPABILITY_MAP.md`, `sim_fl@b07f476:CURRENT_CAPABILITIES.md`), `pin-001` source snapshots, read-only MSL 4.1.0 audit, and `HEAD` Phase 1–2 / Gate 2C records. **Strictly static — zero OpenModelica runs, zero implementation, zero repo creation.**

---

## 1. Strategic Objective of Wave 1 (Heat + Thermodynamics + Fluids + Coupling Mechanics)

Look at what the three pinned engines currently reveal:
- `sim_heat@ac5f643:docs/CAPABILITIES.md:19-63` ships 6 archived native linear-conduction cases (`H1_D1`, `H1_D2`, `DEV_BRIDGE`, `H1_S1`, `TEACH_RING4`, `H1_D2_K2`) plus offline Python analytical tools for radial shells, diffuse-gray radiation shields, latent phase baths, and multi-body phase transients — **with zero native convection, radiation, phase-change, gas, or fluid coupling**.
- `new_therm@4bba3ad:THERMO_REQUIREMENTS_AND_CAPABILITY_MAP.md:31-46,123` catalogues 88 thermodynamics records (`F01`–`F14`) and highlights mechanically coupled sealed ideal-gas chambers (`I4.25` — two gases sharing an insulated sliding divider, generalizing to $N$ chambers!) — **currently blocked from native multi-domain time evolution by record-only `HeatNode` and Python-synthesized balances**.
- `sim_fl@b07f476:CURRENT_CAPABILITIES.md:11,17-104` requires **36 separate versioned static profiles + 14 standalone schemas** because *"supported features cannot be combined unless their exact combination has an admitted profile. No arbitrary topology is implied."*

**Our Wave-1 target:** Replace rigid per-profile silos for forward dynamics and equilibrium with **one native Modelica 4.1.0 composition environment** (direct composition-only `.mo`, zero custom connectors, zero third-party libraries, ≤1.5 kLOC R1 / 2.5 kLOC cap Python guardrails) that:
1. Covers the **bulk of forward & equilibrium physics across `sim_heat`, `new_therm`, and `sim_fl`** using unmodified MSL 4.1.0 components plus a tiny, staged custom pack (`PhaseChangeBody`, `IdealGasCylinder`, and strictly demand-gated `R1c` additions);
2. Unlocks **genuinely novel cross-domain compositions** that *none* of the three engines can currently solve (e.g., heated gas piston + finite conducting/radiating wall + mechanical spring/damper; heated draining tank + phase-change bath; $N$-chamber sliding-divider gas chains with coupled thermal walls and mechanical loads);
3. Keeps clean, zero-cost **native MSL extension seams** for future waves (general 1D/2D/3D mechanics, `Electrical.Analog`/`QuasiStatic`, `Magnetic.FluxTubes`, `PlanarMechanics`).

---

## 2. Three-Engine Forward & Equilibrium Capability Mapping

**Route codes:**
- **`MSL-N`** — Native MSL 4.1.0 unmodified (explicit parameter/modifier conventions only).
- **`MSL-M`** — Native MSL 4.1.0 with mandatory `G-lint` overrides (`allowlist.toml`: explicit `g`, `useHeatPort`, `frictionLoss=1`, `medium`, `pAmbient`, `fixed=true`, ambient datum equality).
- **`PACK-R1b`** — Core Wave-1 custom component (MSL connectors only; ≤35 equation lines).
- **`PACK-R1c`** — Demand-gated Wave-1 custom component (admitted one at a time only if a pre-registered `R2` case needs it).
- **`WAVE-2`** — Deferred past `R2` GO (explicitly tracked, not built in Wave 1).
- **`OUT`** — Cleanly excluded; stays sovereign in existing engines or outside Modelica's scope.

### 2.1 `sim_heat` Forward & Equilibrium Coverage (`sim_heat@ac5f643:docs/CAPABILITIES.md`)

| Capability Family | Representative Cases / Objectives | Route | Native MSL / Mini-Pack Realization |
| --- | --- | --- | --- |
| Lumped bodies, conducting rods, steady & transient networks | `H1_D1`, `H1_D2`, `H1_S1`, `DEV_BRIDGE`, `TEACH_RING4`, `MB-1` | **`MSL-M`** | `HeatCapacitor` (explicit `T(fixed=true)` or steady init), `ThermalConductor(G=k*A/L)`, `FixedTemperature`, `FixedHeatFlow`. |
| Radial shells (cylindrical/spherical) & critical insulation radius | `spherical_conduction`, `shell_size_selection` | **`MSL-N`** | `ThermalConductor` with exact analytical shell conductance $G = 2\pi kL/\ln(r_2/r_1)$ or $4\pi k/(r_1^{-1}-r_2^{-1})$ + `Convection` (constant `Gc` source). |
| Diffuse-gray radiation & planar/concentric shields | `radiative_gap`, `radial_radiation_shields`, `radiating_radial_layers` | **`MSL-N`** | `BodyRadiation(Gr = ...)` chained in series for radiation shields; `Gr` formula traced in source table. |
| Time-varying environmental exposure (day/night schedules) | `radial_phase_exposure`, `staged_phase_body_network` | **`MSL-M`** | `PrescribedTemperature` / `PrescribedHeatFlow` driven by `Blocks.Sources.{Constant,Step,Pulse,TimeTable}` (`tableOnFile=false`). |
| Latent phase baths, ice/water plateaus, multi-body + phase transients | `latent_heat_bath`, `body_phase_bath_exchange`, `multibody_phase_network`, `MB-2` | **`PACK-R1b`** | **`PhaseChangeBody`** (solid-referenced enthalpy $H$, `der(H)=Q_flow`, exact plateau $T_m$, finite-resistance rule between equal-$T_m$ stores, 1 MSL `HeatPort`). |
| Temperature-dependent conductivity $k(T)$ | Kirchhoff affine $k(T)$ conduction | **`PACK-R1c`** | `KirchhoffConductor` (~12 lines, 2 MSL `HeatPort`s) — only if `R2` selects a $k(T)$ lesson. |
| 1D spatially discretized conduction (teaching MoL) | Transient 1D rod temperature profile | **`MSL-M`** | Array `HeatCapacitor[N]` + `ThermalConductor[N-1]` with declared `N` (teaching discretization, not a PDE engine). |
| Quasi-steady Stefan moving front (planar/cyl/sph) | `simheat/stefan.py` bounded front ODE | **`WAVE-2`** | Small lumped ODE component if demanded post-`R2`. |
| Exact-rational interval certification, certified mode ordering, interval inverse calibration | `M02`–`M08`, `C_spec` enclosures | **`OUT`** | Remains sovereign in `sim_heat`. |

### 2.2 `new_therm` Forward & Equilibrium Coverage (`new_therm@4bba3ad:THERMO_REQUIREMENTS_AND_CAPABILITY_MAP.md`)

| Capability Family | Representative Records (`F01`–`F14`) | Route | Native MSL / Mini-Pack Realization |
| --- | --- | --- | --- |
| Closed constant-$C_v$ ideal gas + rigid / constant-$p$ / spring / mass piston loads | `F01`, `F02`, `F06`, `I4.16`, `E4.2.1/2`, `E4.3.3`, `MB-3` | **`MSL-M`** (`R1a` witness) + **`PACK-R1b`** (`R1b` teaching) | **`R1a`:** MSL `Fluid.Machines.SweptVolume` + `SimpleAir` (pure-MSL comparator within 0–100 °C). **`R1b`:** **`IdealGasCylinder`** (`n, Cv, R, p_amb, A, V0`; MSL `HeatPort` + housing `flange_a` + piston `flange_b`; named ambient work $p_{\text{amb}}\dot V$). |
| Mechanically coupled multi-chamber gases with insulated sliding dividers | `F07`, `I4.25` (2 chambers) & **3-chamber blind transfer test** (cap map line 133!) | **`PACK-R1b`** | Chain 2 or 3 **`IdealGasCylinder`** instances onto shared MSL `Translational.Mass` (or massless coupling flange) with `Fixed` outer walls and heater on 1 chamber (`Adiabatic` = `FixedHeatFlow(0)` on others). **Zero new solver code!** |
| Reciprocal gas-thermal-mechanical dynamics & thermal damping | `MB-4`, finite-wall heated piston oscillations | **`PACK-R1b`** + **`MSL-M`** | `IdealGasCylinder` + `ThermalConductor` + `HeatCapacitor` (finite wall) + MSL `Mass`, `Spring`, `Damper(useHeatPort=true)`. |
| Quasistatic equilibrium processes (isothermal, adiabatic, isobaric, isochoric) & cycles | `F03`, `F09`, `I4.20`, `I4.31` | **`PACK-R1b`** + **`MSL-M`** | Prescribed boundary sources (`FixedTemperature`, `FixedHeatFlow(0)`, `ConstantForce`, `Position` progress parameter $\lambda$) with massless/quasi-static piston; $Q, W$ from registry ledger. |
| Second-Law Clausius entropy production $\sigma \ge 0$ | `F02`, `T07`/`T09` | **`MSL-M`** | Registry-derived `G-ledger` check ($\sigma_{\text{cond}} = \dot Q(1/T_b - 1/T_a) \ge 0$, $\sigma_{\text{diss}} = \Phi/T \ge 0$, gas $S = nC_v\ln T + nR\ln V$). |
| Ideal non-reacting mixtures (effective molar $C_v$) | `F05`, `E4.2.6/7` | **`PACK-R1b`** | Parameter-binding arithmetic ($n_{\text{tot}} = \sum n_i$, $C_{v,\text{mix}} = \sum n_i C_{v,i}/n_{\text{tot}}$) into `IdealGasCylinder`. |
| Phase load + heat-leak calorimetry & thermal expansion stress | `F13`, `I4.46`, `E4.4.9`, thermo-mechanics | **`PACK-R1b`** / **`PACK-R1c`** | `PhaseChangeBody` (`R1b`); thermoelastic `ThermalExpansionRod` (`R1c`, only if demanded). |
| Timeless $P$–$V$ ellipses, irreversible free expansion without dynamics, Carnot/COP symbolic inequalities, multi-root inverse branch proofs | `F04`, `F08`, `F10`–`F12`, `F14`, `E4.1.4/5`, `E4.4.7` | **`OUT`** | Remains sovereign in `new_therm`. (Single-root numerical `fixed=false` steady inverse is natively available, never claiming uniqueness.) |

### 2.3 `sim_fl` Forward & Equilibrium Coverage (`sim_fl@b07f476:CURRENT_CAPABILITIES.md`)

| Capability Family | Representative Profiles / Benchmarks | Route | Native MSL / Mini-Pack Realization |
| --- | --- | --- | --- |
| Homogeneous open-tank draining, level dynamics & wall heating | `MB-5`, Torricelli draining | **`MSL-M`** | **`Thermal.FluidHeatFlow.OpenTank`** + **`Valve`** (quadratic $\Delta p \propto \rho \dot V|\dot V|$ mapped to $C_d a$) + **`Ambient`** + `TerminateSimulation` nonempty cutoff $h_{\text{cut}} > 0$ (with **`Modelica.Fluid.Vessels.OpenTank`** + `ValveIncompressible` + `ConstantPropertyLiquidWater` as `R1a` cross-check). |
| Heated/viscous pipe flow with elevation & friction heating | `MB-7`, `poiseuille_network` (forward) | **`MSL-M`** | `FluidHeatFlow.Pipe` with mandatory `frictionLoss = 1`, explicit `medium`, `h_g`, `g`, `useHeatPort` (non-reversing regime). |
| Hydraulic press / connected sealing pistons with shared incompressible liquid | `connected_pistons@1`, Pascal press | **`MSL-M`** | Two `FluidHeatFlow.Cylinder`s + MSL `Mass`/`Spring`/`ConstantForce` loads (explicit ambient datum on exposed faces). |
| Liquid-column oscillation & inertance (U-tube, gas-over-column) | `MB-3b`, `MB-4` | **`MSL-M`** + **`PACK-R1b`** | Equivalent slug `Mass` ($\rho A L$) + hydrostatic `Spring` ($c = \rho g A(1 + A_p/A_r)$) coupled directly to `IdealGasCylinder` flange! |
| Stokes drag / viscous terminal velocity | Viscous drag lessons | **`MSL-N`** | MSL `Mass` + `Damper(d = 6\pi\eta r, useHeatPort=true)` + net weight/buoyancy force. |
| Heated sealed tank draining through bottom orifice (gas headspace + liquid) | `MB-8` | **`WAVE-2`** | Compound `SealedGasTank` (`FlowPort` + `HeatPort`) post-`R2` — triggers `SpacePort` only if $\ge 3$ compound gas+liquid parts emerge. |
| Floating/immersed body with coupled level rise (volume-conserving buoyancy) | `layered_shared`, `owner-assembly-v1`, `MB-6` | **`WAVE-2`** | Volume-conserving `Buoyancy` + tank inventory pair (Sol's rule: solved $V_{\text{sub}}$ enters both buoyant force and liquid inventory once). |
| Multi-layer immiscible static hydrostatics, accelerating/rotating vessels, prism stability, exact-`Fraction` V4 certificates | 36 static profiles & 14 standalone schemas | **`OUT`** | Remains sovereign in `sim_fl` (static geometric hydrostatics grows $O(K)$ per shape and is not dynamic composition). |

---

## 3. Novel Cross-Domain Compositions Enabled (Beyond Any Existing Engine)

These concrete multi-domain assemblies require **zero new solver or verifier code** under Wave 1 (`MSL-M` + 2 `PACK-R1b` components):
1. **Heated Gas Piston With Finite Radiating Wall & Visco-Thermal Damper:** `IdealGasCylinder` ↔ `ThermalConductor` ↔ `HeatCapacitor` ↔ `BodyRadiation` ↔ `FixedTemperature`, while the piston flange drives `Mass` + `Spring` + `Damper(useHeatPort=true)` whose friction heat feeds back into the cylinder wall!
2. **$N$-Chamber Coupled Gas Chain With Phase-Change Thermal Sink:** Two or three `IdealGasCylinder`s sharing movable `Mass` dividers (`new_therm` `I4.25` generalized dynamically!) with one chamber heated by a `FixedHeatFlow` and another thermally coupled to a melting `PhaseChangeBody` (`sim_heat` + `new_therm` united!).
3. **Thermal-Mechanical Viscous Heating Into a Melting Ice Bath:** Damped oscillating mass (`Mass` + `Spring` + `Damper(useHeatPort=true)`) depositing mechanical dissipation directly into `PhaseChangeBody` + `ThermalConductor` to ambient — measuring exact melt fraction from mechanical energy loss!
4. **Heated Draining Tank Coupled to a Phase-Change Jacket or Hydraulic Piston Load:** `FluidHeatFlow.OpenTank(useHeatPort=true)` exchanging heat with `PhaseChangeBody` while draining through `FluidHeatFlow.Valve` or driving `FluidHeatFlow.Cylinder` + `Spring` (`sim_heat` + `sim_fl` united!).

---

## 4. Clean Architectural Seams Preserved for Future Domains (Outside Initial Scope)

Without adding a single general-mechanics or electrical class to the Wave-1 allowlist, three architectural choices guarantee effortless Wave 3+ expansion:
1. **Unmodified MSL connectors everywhere:** Because Wave 1 uses standard `HeatPort`, `Translational.Flange`, and `FlowPort` (zero custom connectors), future `Modelica.Electrical.Analog` (`Resistor`, `TranslationalEMF`, `RotationalEMF`), `Modelica.Magnetic.FluxTubes`, `Modelica.Mechanics.Rotational`, `MultiBody`, and pinned `PlanarMechanics` plug straight into Wave-1 `IdealGasCylinder`, `PhaseChangeBody`, and `HeatCapacitor` with zero adapter code!
2. **Data-driven `allowlist.toml` registry:** Adding a future MSL domain (e.g., `Electrical.Analog`) adds rows to `allowlist.toml` (mandatory modifiers + energy/dissipation/entropy expressions) — **zero changes to `G-lint` or `G-ledger` Python logic**.
3. **Uniform receipt & query envelope:** `receipt.json` and the `simulate` / `equilibrium` / `linearize` / `-override` runner commands are completely domain-agnostic.

---

## 5. Practical Staged Capability Roadmap (`R0` → `R1` → `R2` → `R3`)

*(Exact technical details of the MSL allowlist/lint live in `r0/msl-allowlist-and-guardrails.md`; exact custom-pack equations, `R1a` benchmarks, and `R2` trial protocol live in `r0/custom-pack-and-r2-protocol.md`.)*

| Stage | Runtime / Repo? | Concrete Scope & Deliverables | Hard Exit / Decision Gate |
| --- | --- | --- | --- |
| **`R0` (Now — Static Spec)** | No runtime; inside `multiphysics` | Complete & cross-review: (1) this capability map & roadmap; (2) ~30-class MSL 4.1.0 Heat/Thermo/Fluid/Coupling-Mech allowlist, silent-default trap census & two-layer `G-lint`/`G-ledger` spec; (3) `PhaseChangeBody` & `IdealGasCylinder` math specs (+ R1c/Wave-2 backlog); (4) `R1a` pure-MSL benchmarks & pre-registered `R2` blind trial protocol + 4-outcome gate. | **Owner Gate R0:** Owner approves development plan, confirms `R1b` increment (1 vs 2 parts) & `R2` arm choices, and separately authorizes `R1` runtime & provisional repo/checkout. |
| **`R1a` — Pure-MSL Foundation & Toolchain Qualification** | Yes (provisional repo or isolated checkout) | Provision fresh repo-local OMC 1.27.1 + MSL 4.1.0 (pinned SHA-256; zero dependency on `sim_therm/.tools`). Build minimal Python core (**target ≤1.5 kLOC**: `G-run`, two-layer `G-lint`, $10\times$ refinement, $O(P)$ `G-ledger`, `G-receipt`). Qualify **3 pure-MSL benchmarks within Heat+Thermo+Fluid+Coupling-Mech**: (1) damped mass-spring heating a finite thermal body (`Mass`+`Spring`+`Damper(useHeatPort=true)`+`HeatCapacitor`+`BodyRadiation`); (2) heated `Fluid.Machines.SweptVolume` gas piston + ambient-work ledger; (3) homogeneous positive-head draining tank (`FluidHeatFlow.OpenTank`+`Valve`+`Ambient`+cutoff, cross-checked against `Modelica.Fluid.Vessels.OpenTank`+`ValveIncompressible`). Probe OMC AST API, `-override`, `--unitChecking`, and `setState_psX` round-trip. | **Gate R1a:** All 3 MSL-only benchmarks match closed-form limits & perturbations with zero per-case solver tuning; two-layer lint catches all planted MSL default traps; Python ≤1.5 kLOC. |
| **`R1b` — Core Custom Mini-Pack** | Yes | Implement & qualify **`PhaseChangeBody`** (solid-referenced $T(H)$) and **`IdealGasCylinder`** (mandatory `p_amb`, named ambient-work ledger, cross-checked against `R1a`'s `SweptVolume` witness) — each on $\ge 2$ structurally distinct topologies (including 2-chamber sliding-divider gas chain!). Zero custom connectors; custom Modelica ≤0.3 kLOC. | **Gate R1b:** Closed-form accuracy within pre-registered tolerances; $10\times$ refinement & `G-ledger` close (including ambient work & $\sigma \ge 0$); zero per-topology Python. |
| **`R1c` — On-Demand Additions (Optional)** | Yes | Admit `KirchhoffConductor`, thermoelastic `ThermalExpansionRod`, or `FreeJetOutlet` **only if** a pre-registered `R2` lesson specifically requires it. Custom Modelica ≤0.8 kLOC; Python hard cap 2.5 kLOC. | Same two-topology qualification + full regression replay. |
| **`R2` — Sealed Blind Authoring Trial (THE Strategic Gate)** | Yes | Freeze library, `allowlist.toml`, and Python (empty diff hard gate). Run **16 sealed Heat+Thermo+Fluid+Coupling-Mech tasks** (12–16 supported with topological revisions + 4 negatives + 2 uncommon valid false-refusal probes + seeded mutant battery) comparing **direct composition-only Modelica (`R-mo`)** vs **capable reduced-ODE Python (`R-ode`)** (and optional thin `R-struct` arm). | **Gate R2 (Pre-Committed 4-Outcome Rule):** 0 silent-wrong accepts; 4/4 negatives refused; $\ge 87.5\%$ supported correct post-repair; median cost $\le 1.5\times$ `R-ode`. Outcomes: **GO** (promote standalone GitHub repo & T3 project $\to$ `R3`), **NARROW** (1 failing domain dropped), **STRUCTURE** (targeted rule for 1 repeated idiom), or **STOP** (archive provisional code; donate trap census). |
| **`R3` — Post-GO Expansion** | Yes (promoted repo) | Wave 2 physics (`SealedGasTank`, volume-conserving `Buoyancy`, `SpacePort` only if $\ge 3$ compound gas+liquid parts emerge, optional quasi-steady Stefan); rebuild-verified `-override` sweeps + thin receipt-only viewer; **future domain expansion** (general mechanics + `PlanarMechanics` evaluation, `Electrical.Analog`/`QuasiStatic`, `Magnetic.FluxTubes`) via pure `allowlist.toml` rows. | Demand-driven; every release publishes held-out silent-wrong rate & replay cost. |
