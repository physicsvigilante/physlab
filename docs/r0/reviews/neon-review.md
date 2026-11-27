# Static `R0` Stage B Independent Cross-Review — `Neon`

- **Reviewer:** `Neon` (`antigravity_aggnus` / `gemini-4-neon`, `thought_level=high`) — equal participant under Framework v0.2 Tier 2 (sealed off-`main` prior to dispatching `Sol` and `Opus`).
- **Stage A deliverables reviewed (`HEAD` `7e5b53ba`):**
  - Deliverable 1 (own): [`r0/capability-map-and-roadmap.md`](../capability-map-and-roadmap.md) (`5e5d85d6`)
  - Deliverable 2 (`Opus`): [`r0/msl-allowlist-and-guardrails.md`](../msl-allowlist-and-guardrails.md) (`d63581ed`)
  - Deliverable 3 (`Sol`): [`r0/custom-pack-and-r2-protocol.md`](../custom-pack-and-r2-protocol.md) (`eaa930a7`)
- **Mode:** Strictly static cross-spec & MSL 4.1.0 source verification — zero OpenModelica runs, zero implementation, zero writes to `pin-001` or `sim_fl`.

---

## 1. Six Blocking Cross-Document Conflicts Found (Must Reconcile Before `R1a`)

Cross-reading Deliverable 2 (`Opus`) and Deliverable 3 (`Sol`) side-by-side uncovered **six concrete technical conflicts** where `Sol`'s `R1a`/`R1b` fixtures would fail `Opus`'s `G-lint` or disagree by an algebraic factor:

### `C1` — Factor-of-$\sqrt{2}$ Error in `Opus`'s `W1-C04` (`ValveIncompressible`) `Av` Mapping (Source-Verified!)
- **Conflict:** `Opus` §1.7 `W1-C04` (line 135) writes `Av = Cd*a`. `Sol` §3.3 (line 136) writes `Av = sqrt(2)*Cd*a`.
- **Verified MSL 4.1.0 source (`MSL:Fluid/Valves.mo:34,46-47`):** `m_flow = relativeFlowCoefficient * Av * sqrt(Medium.density(state_a)) * Utilities.regRoot(dp, dp_turbulent)`. Since Torricelli gives $\dot m = \rho C_d a\sqrt{2\Delta p/\rho} = \sqrt{2}\,C_d a\sqrt{\rho\Delta p}$, **`Sol` is right: $A_v = \sqrt{2}\,C_d a$.** `Opus` `W1-C04` must be corrected.

### `C2` — `FluidHeatFlow` Pressure Datum Conflict: Gauge-Only `DATUM-P-FHF = 0` (`Opus`) vs `p_amb = 100000 Pa` & Pressurized Pipe `Ambient(200 kPa)` (`Sol`)
- **Conflict:**
  - `Opus` §1.5 & §3.2 `DATUM-P-FHF` mandates `pAmbient = constantAmbientPressure = 0` on ALL `FluidHeatFlow` components, refusing any `FluidHeatFlow.Sources.Ambient` with pressure $\ne 0$.
  - `Sol` §3.3 uses `p_amb = 100000 Pa` on `OpenTank` + `Ambient`, AND uses **two `FluidHeatFlow.Sources.Ambient` instances at 200 kPa and 100 kPa** to drive the `Heated pipe check` (line 138) — plus `Sol` §4.3 `Connected pistons` uses absolute pressures with explicit ambient compensation on exposed faces!
- **Resolution:**
  1. **Allow `reservoir`-tagged `FluidHeatFlow.Sources.Ambient` instances** to carry stipulated pressures $\ne p_{\text{amb,hyd}}$ (matching the exact `trace tag: reservoir` rule `Opus` already wrote for `W1-C05 Boundary_pT`!). Restrict `DATUM-P-FHF` equality strictly to `ambient`-tagged boundaries.
  2. **Standardize Wave-1 `FluidHeatFlow` datum explicitly:** `Opus`'s gauge datum (`p_amb_hyd = 0` on open atmospheric surfaces) cleanly prevents unbalanced $10^5 A$ forces on `FluidHeatFlow.Cylinder` (`Cylinder.mo:18`) without extra compensating `ConstantForce`s. Update `Sol` §3.3 (`OpenTank` + `Ambient` = `0 Pa` gauge, `Pipe` inlet = `100 kPa` gauge `reservoir` $\to$ outlet = `0 Pa` gauge `ambient`) and §4.3 `Connected pistons` (`p` directly gauge) to match `DATUM-P-FHF = 0`! *(If a lesson specifically states absolute pressures in `FluidHeatFlow`, record `p_atm_ref` in the trace/receipt and convert at the boundary.)*

### `C3` — `Valve.frictionLoss = 0` (`Sol` §3.3) vs Banned `frictionLoss < 1` (`Opus` `W1-F02`)
- **Conflict:** `Sol` §3.3 draining tank sets `Valve(..., frictionLoss = 0)`, whereas `Opus` `W1-F02` bans `frictionLoss < 1` (`RF-MODIFIER-BANNED`).
- **Physics check:** In `OpenTank` $\to$ `Valve` $\to$ `Ambient` under positive outflow ($\dot m < 0$ out of tank), `OpenTank`'s `SinglePortBottom.mo:24` uses `semiLinear(m_flow, flowPort.h, h_tank)` — so the tank's temperature $T(t)$ depends **only** on `h_tank`, never on downstream `Valve` dissipation! Setting `frictionLoss = 1` on `Valve` heats only the discharged stream flowing into the infinite `Ambient` sink, preserving `Sol`'s exact $h(t)$ and $T(t)$ oracles while keeping `Opus`'s combined thermal+hydraulic ledger closed (`U_unacc = 0`)!
- **Resolution:** Adopt `frictionLoss = 1` in `Sol` §3.3's draining `Valve` (keeping `Opus`'s clean `frictionLoss = 1` rule intact across all of tier `F`!).

### `C4` — Missing `Blocks.Sources.Sine` in `Opus`'s Tier `B` Allowlist (Used by `Sol` §3.2!)
- **Conflict:** `Sol` §3.2 (`SweptVolume` harmonic oscillation + half-cosine ramp) requires `Modelica.Blocks.Sources.Sine`, which is missing from `Opus` §1.6 (Tier `B` has only `Constant`, `Step`, `Ramp`, `Pulse`, `TimeTable`, `TerminateSimulation`).
- **Verified MSL 4.1.0 source (`MSL:Blocks/Sources.mo:291-312`):** `block Sine` has `amplitude = 1` (`K2`), `f(start=1)` (`K1`), `phase = 0` (`K2`), `continuous = false` (`K2` — step jump at `startTime` if `phase != 0`!), `offset = 0`, `startTime = 0`.
- **Resolution:** Add `W1-B07: Modelica.Blocks.Sources.Sine` to `allowlist.toml` with mandatory `amplitude`, `f`, `phase`, `continuous`, `offset`, `startTime`.

### `C5` — Over-Determined Initialization Rules in `Opus` `W1-C02` (`SweptVolume`) & `W1-F02` (`Valve` with `m = 0`)
- **Conflict 1 (`W1-C02`):** `Opus` §2.3 line 343 hardcodes `required_values = { energyDynamics = FixedInitial }` on `SweptVolume`. Yet `Sol` §3.2 (line 107) rightly notes that when clamping `SweptVolume` directly to a `FixedTemperature` reservoir via `IdealHeatTransfer` (isothermal limit), `FixedInitial` on `T` over-determines initialization — **`DynamicFreeInitial` is required for clamped isothermal cases**!
- **Conflict 2 (`W1-F02`):** `Opus` §2.3 line 283 requires `T0fixed` on `Valve` (where `m = 0`), without banning `T0fixed = true` when `m = 0` (`T` is algebraic when `m = 0`, so `T0fixed = true` over-determines initialization; `Sol` §3.3 line 124/138 correctly sets `T0fixed = false` when `m = 0`!).
- **Resolution:**
  - In `W1-C02`: allow `energyDynamics = FixedInitial` (free thermal state) OR `DynamicFreeInitial` (when `heatPort` connects directly to `FixedTemperature`/`PrescribedTemperature`).
  - In `W1-F02` & `W1-F03`: add rule `mandatory_if`: `m == 0 -> T0fixed == false`, `m > 0 -> T0fixed == true`!

### `C6` — Massless Divider Flanges in `I4.25` (`Sol` §6) vs `A-11` / `W1-M01` Initialization
- **Observation:** `Sol` §4.2 & §6 correctly uses **direct flange-to-flange connection** between two `IdealGasCylinder`s (massless sliding divider, instantaneous $p_L = p_R$) for quasistatic `I4.25` and the 3-chamber transfer test, reserving a shared MSL `Mass` for dynamic finite-rate problems (`MB-4`).
- **Resolution:** Confirm in `G-lint` (`A-04`/`A-10`/`A-11`) that connecting `IdealGasCylinder.flange_b` directly to another `IdealGasCylinder.flange_b` (with zero intervening `Mass`) is explicitly admitted, and `IdealGasCylinder`'s `init` metadata declares that `s_b` is algebraically determined by force balance when massless!

---

## 2. Specific Technical Assessment of Deliverable 2 (`Opus`) & Deliverable 3 (`Sol`)

### Deliverable 2 (`Opus`: `r0/msl-allowlist-and-guardrails.md`) — Superb Engineering; Accept All 13 Flagged Fixes (`D1`–`D13`)!
- **Verified major wins:**
  1. **`CombiTimeTable` hidden external C (`D1`)** — banning `CombiTimeTable` and allowing pure-Modelica `TimeTable` is a huge custody catch.
  2. **Pure-Python lexical custody pre-gate (`Layer A0`)** running *before* `omc` parses anything — closes parameter-evaluation escapes cleanly.
  3. **`FluidHeatFlow` liquid-only rule (`cp == cv`, `D4`)** and **`ValveIncompressible` isenthalpic hydraulic-only comparator (`D6`)** — verified directly in MSL source.
  4. **`Position.exact = false` hidden 50 Hz Bessel filter (`D12`)** and **`OpenTank.level(fixed=true, start=h0)` (`D11`)** — two silent traps that would have bitten `R1a` immediately.
  5. **Honest future-domain seam statement (`D7`):** scalar-connector domains need zero Python logic changes; complex AC (`QuasiStatic`) and vector 3D/2D (`MultiBody`/`PlanarMechanics`) need ~50–150 LOC of evaluator primitives.
  6. **Verified `W1-F01` `T_port`:** checked `MSL:Thermal/FluidHeatFlow/BaseClasses/SinglePortBottom.mo:11` — `output SI.Temperature T_port` exists as cited!
- **Action on my own Deliverable 1:** I accept **all** of `Opus`'s `D1`–`D12` corrections into the reconciled `R0` development plan (`r0/development-plan.md`).

### Deliverable 3 (`Sol`: `r0/custom-pack-and-r2-protocol.md`) — Mathematically Ironclad; Two Minor Tweaks Needed
- **Verified major wins:**
  1. **Exact Helmholtz free-energy `ThermalExpansionRod` (§2.3):** $(C_0 - k\beta^2 T)\dot T = \dot Q - k\beta T\dot x$ guarantees exact First-Law closure $\dot U = \dot Q + F\dot x$!
  2. **Crystal-clear `PhaseChangeBody` & two-flange `IdealGasCylinder` specs (§2.1–2.2):** exact qualification topologies including moving-housing translation invariance and unequal-area opposed pistons!
  3. **All three `R1a` pure-MSL benchmarks (§3.1–3.3)** sit cleanly inside Heat + Thermo + Fluid + Coupling Mechanics with exact closed-form oracles, excursion/throughput-scaled tolerances, and $10\times$ refinement rules.
  4. **Sharp `R2` trial matrix (§5.1–5.5):** 16 Heat/Thermo/Fluid/Cross-domain families + revisions, 4 negatives, 2 uncommon valid probes, comprehensive mutants, viable-`R-ode` check, charged refusal time, and unambiguous 4-outcome (`GO`/`NARROW`/`STRUCTURE`/`STOP`) tree.
- **Two refinements to resolve in Stage C:**
  1. **Align §3.3 draining tank & pipe** with `C2` (`p_amb_hyd = 0` gauge datum, `reservoir`-tagged pressurized inlet) and `C3` (`Valve` `frictionLoss = 1`, which preserves exact tank $T(t)$ and closes combined ledger `U_unacc = 0`).
  2. **De-risk `X3` and `X4` in `R2`:** `Sol` himself noted in §5.1 (line 203) that `X3`/`X4` depend on `FluidHeatFlow` multi-component positive-flow & initialization rank. Qualify public `X3`/`X4` topology analogues during **`R1b` exit** (before freezing `R2`!), so `R2` never stalls on an unqualified liquid-coupling rank snag.

---

## 3. Concise Reconciliation Recommendation for Stage C (`r0/development-plan.md`)

Once `Sol` and `Opus` submit their Stage B cross-reviews:
1. Fold fixes **`C1`–`C6`** and **`D1`–`D12`** cleanly into the unified `r0/development-plan.md` (with zero contradiction across Deliverables 1–3!).
2. Keep `Sol`'s exact **`R1b` internal sequence**: qualify `PhaseChangeBody` first (`R1b-1`), then `IdealGasCylinder` second (`R1b-2`), requiring both before enrolling the full 16-family `R2` trial.
3. Present the clean, owner-ready `R0` development plan and **stop before any implementation, runtime execution, or repo/T3 creation** — asking the owner to confirm only the remaining policy choices (`R-struct` upfront vs reactive, provisional repo at `R1` vs post-`R2`, and runtime authorization for `R1a`).
