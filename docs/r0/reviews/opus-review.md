# Static `R0` Stage B — Independent Cross-Review by `Opus`

- **Reviewer:** `Opus` (`claudeAgent` / `claude-opus-5-5`). This is one of the three independent Stage B cross-reviews.
- **Base:** `HEAD = 4fd181680fb44d2941d48146a80513d185b1beea`, tree `cb19eedf691d2ff26d2d6738cdfe6a23bde34b13`, verified before writing.
- **Reviewed:**
  - `r0/capability-map-and-roadmap.md` (Deliverable 1, `Neon`), cited as **[D1 §x]**;
  - `r0/msl-allowlist-and-guardrails.md` (Deliverable 2, my own Stage A work, re-audited here), cited as **[D2 §x / row]**;
  - `r0/custom-pack-and-r2-protocol.md` (Deliverable 3, `Sol`), cited as **[D3 §x]**.
- **Other evidence (read-only):**
  - installed MSL 4.1.0 at `C:\Users\samee\Documents\sim_fl\.omc\roam\.openmodelica\libraries\MSL-4.1.0\Modelica`, cited as `MSL:<path>:<line>`;
  - the pinned snapshots under `C:\Users\samee\multiphysics-snapshots\{sim_heat\ac5f643cbd,new_therm\4bba3ad0cd,sim_fl\b07f4768eb}`.
- **Independence:** I did not inspect `r0/neon-review` or any other branch, ref, stash or worktree.
- **Strictly static:** no OpenModelica run, no Python or engine execution, no implementation, no repo or T3 project creation. This file is the only write.
- **Labels:**
  - **[SRC]**: checked line by line against the MSL 4.1.0 source.
  - **[DER]**: re-derived by hand from first principles in this review.
  - **[OMC-H]**: a hypothesis about tool behaviour that `R1a` must qualify.
  - **[PROP]**: a reconciliation proposal.
- **Severity:**
  - **S1**: blocks `R1a`/`R2` validity, or would let a wrong result through as accepted.
  - **S2**: a correct model would be falsely refused, or a guard is missing.
  - **S3**: wording, consistency or hygiene.

---

## 0. Verdict and Top Findings

All three deliverables are sound in direction and broadly compatible. Sol's equations survived every independent re-derivation I attempted (§4.1). The conflicts are in the *interfaces between* the specs: datum conventions, mandatory modifiers, initialization ownership, block coverage, acceptance numerics and the R2 integrity definition. As written, the three specs would reject at least five of Sol's own `R1a`/`R1b` qualification fixtures, and they would make a GO outcome in `R2` structurally unreachable. Every one of these issues has a concrete fix (§8).

**Most consequential catches:**

1. **[S1] Self-correction: my comparator valve sizing is wrong by √2.** `ValveIncompressible` computes `m_flow = Av·sqrt(ρ)·regRoot(dp)` (`MSL:Fluid/Valves.mo:45-47`). Torricelli flow therefore needs `Av = √2·C_d·a`, as Sol states. My [D2 W1-C04] text, `Av = Cd*a`, would under-predict discharge by 29% and stretch the drain time by a factor of √2.
2. **[S1] The FluidHeatFlow pressure datum conflicts three ways:**
   - [D2] makes the gauge datum mandatory (`p_amb_hyd = 0` everywhere).
   - [D3 §3.3] uses absolute 100 kPa for the tank and outlet, and 200 kPa / 100 kPa driven `Ambient`s for the heated pipe.
   - [D1 §2.3] and [D3 §4.3] compensate each exposed piston face.

   My `DATUM-P-FHF` would refuse the heated-pipe fixture outright, even though two reservoirs at different pressures are valid physics. **Fix:** keep the gauge datum for *atmosphere-role* boundaries, allow *reservoir-role* `Ambient` sources at `p_atm + Δp`, and ban face compensation (§1, C-01).
3. **[S1] Sol's primary drain fixture sets `Valve.frictionLoss = 0`.** [D2] bans this, [D1] requires 1, and the ledger would flag `U_unacc = dp·V̇ ≠ 0`. With `m = 0`, setting `frictionLoss = 1` only warms the effluent, by 2.3 mK at 1 m head. Every tank observable in Sol's oracle stays unchanged (C-02).
4. **[S1] Sol's numeric acceptance will falsely refuse correct models at the base run.**
   - The output spacing rule ("shortest prescribed … period … /100") omits *natural* periods. In §3.1's adiabatic and conduction-only controls that gives h = 0.1–0.2 s against a 3.2 s oscillation, so linear interpolation alone errs by about 5×10⁻³ of amplitude.
   - Trapezoidal ledger quadrature at period/100 gives a relative error of about 1.3×10⁻³/(ω_d·T). That is about 2×10⁻⁴ for one-period prefixes, against a 2×10⁻⁵ gate [DER].
   - **Fix:** include natural periods in the spacing rule, gate ledgers on the refined grid (or on a Richardson-combined value), and set the qualification rtol to ≤10⁻⁸ (C-15).
5. **[S1] The R2 hard-integrity gate cannot be met by the specified workflow.** Sol requires *all applicable mutants* to be detected before acceptance, including the group "Conservative wrong intent" (heating the wrong chamber, swapping series and parallel). These models are balanced, conserve energy and pass refinement. No rule in `G-lint` or `G-ledger` can see them; only a comparison of the model graph against the source text can. Without a frozen fidelity step, the first such mutant is a silent wrong acceptance, and that forces STOP (§6.3, owner decision OD-2).
6. **[S1] The R-ode viability rule makes GO nearly unreachable.** STOP is triggered unless R-ode *itself* has zero silent wrong acceptances [D3 §5.4(3), §5.5]. Unguarded Python reductions will very likely have some. The comparator's lack of guards would then kill the arm that has them (OD-3).
7. **[S1] A missing `PhaseChangeBody` guard admits a balanced but singular initialization.** With an initial equation `T = T_m`, the equation count is balanced (so `B-02` passes), yet `H` is undetermined on [0, J]. The nonlinear initial solver will pick *some* `H`, which is a silent wrong result. This is exactly negative N1. [D2] has no rule for it, and neither does any `node_policy` banning ideal clamps or zero-resistance links to the phase store (C-11).
8. **[S2] Modifier and initialization rules that would refuse Sol's fixtures:**
   - the missing `Sine` block;
   - `G > 0` and `c > 0` bounds that block the G = 0 and β = 0 controls;
   - `SweptVolume energyDynamics = FixedInitial` forced even under an isothermal clamp;
   - `T0fixed` not tied to `m = 0` in `Valve` and `Pipe`;
   - no `s` initialization for a massless FluidHeatFlow `Cylinder`;
   - per-instance "exactly once" initialization that over-determines clamped or rigidly coupled states (C-03, C-05, C-06, C-08, C-09, C-10).
9. **[S2] Hidden MSL assumption in X4.**
   - The FluidHeatFlow `OpenTank` has a single bottom port (`SinglePortBottom.mo:24`, `semiLinear`).
   - When supply and drain share that port and net flow is inward, the drain receives the *supply* enthalpy, not the tank enthalpy [DER].
   - A well-mixed two-port oracle would therefore disagree with the model. Sol's X4 sealed oracle must be derived from the single-node semantics (C-17).
10. **[S2] Scope leaks in Neon's roadmap:**
    - `PlanarMechanics` is not part of MSL 4.1.0. The `Mechanics/` tree contains only `MultiBody`, `Rotational` and `Translational`, so naming it contradicts "zero third-party libraries".
    - The "single-root `fixed=false` steady inverse" is an inverse capability that [D2 A-06] does not admit. It also sits next to the owner's excluded inverse solving (C-18, C-19).

---

## 1. Hard Cross-Spec Conflicts and Compatibility Bugs

Each row gives the conflicting specs, the source evidence, what fails, and the fix. The fixes are consolidated into the patch list in §8.

| ID | Sev | Conflict | Evidence | Consequence | Resolution |
| --- | --- | --- | --- | --- | --- |
| **C-01** | S1 | **FluidHeatFlow pressure datum.** [D2 §1.5(i), A-09 `DATUM-P-FHF`]: every `pAmbient`/`constantAmbientPressure` must equal `p_amb_hyd`, which must be 0. [D3 §3.3]: `p_amb = 100000` on tank and outlet; heated pipe between `Ambient`s at 200 kPa and 100 kPa. [D3 §4.3] and [D1 §2.3]: absolute pressure with per-face ambient compensation. | `Cylinder.mo:18` `flowPort.p*A = -f` (no ambient term); `OpenTank.mo:47` `flowPort.p = pAmbient + m*g/ATank`; `Ambient.mo:49` `flowPort.p = pAmbient` [SRC]. | Under D2, both R1a FluidHeatFlow fixtures are refused (`RF-DATUM`), and the driven-pipe case cannot be expressed at all. Under Sol's convention, every FluidHeatFlow `Cylinder` needs an extra `ConstantForce` per exposed face. That cannot be linted, and it collides with the "double atmospheric forces" mutant. | **[PROP]** (1) *Atmosphere-role* FluidHeatFlow boundaries (`OpenTank.pAmbient`, atmospheric `Ambient`) bind by identity to `p_atm_fhf`, which is required to be 0 (gauge). (2) *Reservoir-role* `Ambient` sources carry trace tag `reservoir` and are written `p_atm_fhf + Δp_j` with a traced `Δp_j`. (3) Face-compensation forces on FluidHeatFlow `Cylinder` are banned (the gauge datum already implies them). Sol's FluidHeatFlow oracles depend only on pressure differences, so they are unchanged [DER]. Absolute datums remain in tier `C` (`system.p_ambient`) and `IdealGasCylinder.p_amb`. |
| **C-02** | S1 | **`Valve.frictionLoss`.** [D3 §3.3 primary]: `frictionLoss=0`. [D2 W1-F02]: values below 1 are banned. [D1 §1 `MSL-M`]: `frictionLoss=1`. | `Valve.mo:22` (`frictionLoss(start=0)`, unbound); `Valve.mo:47` `Q_flow = frictionLoss*V_flow*dp`; `TwoPort.mo:46` (with `m=0`, the heat goes entirely into the outlet stream) [SRC]. | The D3 fixture is refused (`RF-MODIFIER-BANNED`), or else it runs with `U_unacc = ρghq ≠ 0` (`RF-LEDGER-ENERGY`). | Set `frictionLoss = 1` in the D3 fixture. With `m = 0`, the tank level, the tank temperature `T(t)` and `t_cut` are unaffected [DER]. Effluent warming is `ΔT = Δp/(ρc_p) = g h/c_p ≈ 2.3 mK` at h = 1 m, and the outlet `Ambient` absorbs it as enthalpy. Reword D3's sentence "The discharge fixture does not allocate that power…": with `frictionLoss = 1`, the FluidHeatFlow valve *does* allocate all available head to effluent heat. That is the lumped "all loss, no jet KE" split, and it is exactly the case `FreeJetOutlet` would refine. |
| **C-03** | S2 | **Initialization of zero-mass `Pipe`/`Valve`.** D3 uses `m=0, T0fixed=false`, which is correct. D2 lists `T0fixed` as mandatory without tying it to `m`. | `TwoPort.mo:17` `T(start=T0, fixed=T0fixed)`; `TwoPort.mo:43-46`: when `m ≤ small`, `T` is algebraic [SRC]. | `m=0, T0fixed=true` puts `fixed=true` on an algebraic variable. The result is an over-determined initialization (`B-07` fatal), or, under [OMC-H], a silently dropped start value. | Registry rule `required_if`: `m == 0 ⇒ T0fixed = false`; `m > 0 ⇒ T0fixed = true`. `Valve.m` (`m(start=0)`, `Valve.mo:3`, unbound K1) is required to be 0. |
| **C-04** | S1 | **Comparator valve coefficient.** [D2 W1-C04]: "`CvTypes.Av` with traced `Av = Cd*a`". [D3 §3.3]: `A_v = √2·C_d·a`. | `Valves.mo:45-47` `m_flow = relCoeff*Av*sqrt(ρ_a)*regRoot(dp, dp_turbulent)`; `Valves.mo:496` (`Av` is fixed when `CvData==Av`) [SRC]. Torricelli `m = ρ C_d a √(2Δp/ρ) = √2 C_d a √(ρΔp)` [DER]. | D2's value gives a discharge 1/√2 too small and a drain time √2 too long. The cross-check would fail, or would be "fixed" by retuning. | Adopt Sol: `Av = sqrt(2)*Cd*a`. Also adopt `System(use_eps_Re=false, dp_small=1)` and `ValveIncompressible.use_Re=false` (`Valves.mo:12`, `:538`). Correct D2 (§5, E-01). |
| **C-05** | S2 | **`SweptVolume` energy initialization under an isothermal clamp.** [D2 W1-C01/C02]: `energyDynamics = massDynamics = FixedInitial` is required. [D3 §3.2]: `DynamicFreeInitial` "with prescribed temperature". | `Vessels.mo:506` `IdealHeatTransfer: Ts = heatPorts.T`; `Interfaces.mo:624/633` `FixedInitial ⇒ medium.T = T_start`; `:653` `medium.p = p_start` [SRC]. | With the heat port clamped by `FixedTemperature`, `FixedInitial` adds a redundant initial equation on an already-determined temperature. That is over-determined, so `B-07` refuses Sol's isothermal witness. | `energyDynamics ∈ {FixedInitial, DynamicFreeInitial}`. A Layer-A graph rule selects `DynamicFreeInitial` **iff** the vessel `heatPort` connection set contains `FixedTemperature` or `PrescribedTemperature`, and `FixedInitial` otherwise. `massDynamics = FixedInitial` with `p_start` is always required. The `System`-level dynamics values are echoed and are not themselves gated. |
| **C-06** | S2 | **Tier `B` has no smooth periodic source.** [D3 §3.2] drives `Position` with `Blocks.Sources.Sine`. [D3 §2.2 topology 2] uses `x = 0.0025[1 − cos(2πt/10)]`. [D2 §1.6] admits only `Constant`, `Step`, `Ramp`, `Pulse`, `TimeTable` and `TerminateSimulation`. | `Blocks/Sources.mo:~293-305` `Sine` (`amplitude=1`, `f(start=1)`, `phase=0`, `continuous=false` bound defaults); `Cosine` at `:349` [SRC]. | `RF-ALLOWLIST` on two qualification fixtures. Substituting `Ramp` or `TimeTable` creates velocity jumps; with `Position(exact=true)` driving a `Mass`, those become impulsive forces. | Add row `W1-B07 Sources.Sine`. Mandatory: `amplitude`, `f`, `phase`, `offset`, `startTime`, `continuous`. Use it for `Position` inputs. A raised cosine is `Sine(phase=π/2)` with a negative amplitude, so `Cosine` is optional. Add lint rule: **if a `Position(exact=true)` shares a flange set with a `Mass`, its driver must be `Sine` or `Constant`**, because `Position` needs a C² reference (`Position.mo:33-35`). |
| **C-07** | S2 | **`Position(exact=true)` observables.** Neither D2 nor D3 notes that in exact mode `v` and `a` are dummies. | `Position.mo:33-36`: `if exact then s = s_ref; v = 0; a = 0;` [SRC]. | An answer or ledger that reads `$.v` gets 0. That is an observable inversion (K5), and it is silent. | Trap sheet entry `T21`. Registry `observables_banned = ["v","a"] if exact`. Also add `useSupport` to `W1-M07` mandatory (K6 was missing there). |
| **C-08** | S2 | **Bounds versus controls.** [D2 W1-H02] requires `G > 0` and [D2 W1-M02] requires `c > 0`. [D3 §3.1] uses G = 0 for the adiabatic control. [D3 §3.2] varies G from 0 to 1. [D3 §4.2 MB-3] uses β = 0 as a limit. | `Spring.mo:4` `c(final min=0, start=1)` [SRC]; MSL itself allows c = 0. | Sol's control cases are refused (`RF-BOUND`). | Change the bounds to `G ≥ 0`, `c ≥ 0` and `Gr ≥ 0` (already so). Keep `C > 0` and `m > 0`. |
| **C-09** | S2 | **Stroke initialization for a massless FluidHeatFlow `Cylinder`.** [D2 W1-F04]: "initial piston position is set on the attached `Mass`", with no `s` in `init.vars`. [D3 §4.3]: the receiver carries a massless `ConstantForce` + `Spring` load, "initially 0.05 m stroke on each". | `Cylinder.mo:19-20` `m = ρAs; der(m) = flowPort.m_flow`, so `s` is a state; `s(start=small)` [SRC]. | `A-05` refuses `cyl.s = …`. Without it, the receiver starts at `s ≈ small` and the bottom assert (`:15`) fires. | `W1-F04 init.vars = ["s","T"]`. `s` is required unless its flange set contains `Mass`, `Position` or `Fixed`, which is decided by the graph rule in C-10. |
| **C-10** | S2 | **D2 `A-11` requires initialization "exactly once per instance".** That conflicts with Sol's ownership rule: "fix one independent thermal condition if free and let a prescribed temperature boundary determine it otherwise". The same applies to two `Mass`es joined flange-to-flange and to `HeatCapacitor` / `IdealGasCylinder` under a temperature clamp. | [D3 §2.2]: "Clamp both gas temperatures". [D2 A-11] wording. | Correct clamped or rigidly coupled models are refused, either by `A-11` (missing) or by `B-07` (over-determined). | **[PROP]** Split `A-11` into: **A-11a**, *at most once* per state group (no double specification); **A-11b**, a per-DOF graph rule in which a state group is *exempt* when its connection set contains an ideal source (`FixedTemperature`, `PrescribedTemperature`, `Position`, `Fixed`) or a rigid link to an already-initialized group; and **B-07** for determinacy. The pack rows in C-11 keep their stricter semantic rules. |
| **C-11** | S1 | **`PhaseChangeBody` guard rules absent.** [D3 §2.1] disallows (a) a plateau-temperature-only start and (b) ideal clamps and zero-resistance links between latent stores. [D2 §2.5] requires only that pack rows declare `mandatory/init/ports/ledger`. | [DER]: with `pcb.T = T_m` as an initial equation, `T(H)` has zero slope on [0, J], so the initial Jacobian is singular. With a direct `connect` of two stores at `T_m`, the constraint `T(H₁) = T(H₂)` differentiates to `0 = 0`, so the heat split is undetermined. | Case (a) is **balanced**: `B-02` passes, and the init solver returns an arbitrary `H`. That is a silent wrong result (N1). Case (b) either fails at index reduction or, worse, resolves the split arbitrarily. | Pack row: `init.vars = ["H"]`, so only `H(fixed=true, start=H0)` or `pcb.H = <param-expr>` is accepted. Branch-temperature starts are written as parameter expressions (for example `H0 = C_s*(T0 − T_m)` with a bound `T0 < T_m`). New registry attribute **`node_policy = "finite_resistance_only"`**: the connection set of `pcb.port` may contain only `transfer`-role ports (`ThermalConductor`, `Convection`, `BodyRadiation`) or rate sources (`FixedHeatFlow`, `PrescribedHeatFlow`, `Damper.heatPort`). Violations get a new refusal code `RF-NODE`. |
| **C-12** | S2 | **`IdealGasCylinder` ambient datum.** [D3 §2.2]: `p_amb ≥ 0`, with zero "reserved for explicit vacuum or a documented internal absolute-force datum". [D2 A-09] has no gas datum rule. | Algebra [DER]: binding every cylinder to the same `p_amb` makes the annulus force `p_amb(A_L − A_R)` appear exactly once and cancel for equal areas, which is what Sol's opposed-faces case requires. | Mismatched `p_amb` values across cylinders, or between a cylinder and tier `C`'s `system.p_ambient`, would be admitted silently. | **`DATUM-P-GAS`**: every `IdealGasCylinder.p_amb` references the single top-level `p_amb` by identity, and that value equals `system.p_ambient` when tier `C` is present. A literal 0 is allowed only with trace tag `vacuum`. Sol's "internal datum zero" variant is unnecessary, because identity binding already gives the cancellation. |
| **C-13** | S2 | **Derived observables.** [D2 A-06(d)] allows top-level `output` only as a pure alias. [D3] asks for divider shifts `Ax = V − V₀`, gauge and absolute pressure, X2 "reports volume/levels", and level from an equivalent `Mass.s`. | — | R-mo cannot state its answer, or does so in an unlinted way. | Add `__multiphysics(observables={name="…", expr="…", unit="…"})`, evaluated *post hoc* by `G-receipt` with the registry's restricted expression language over result variables. It never enters the equations and cannot be connected. Ledger rows never read author observables. |
| **C-14** | S2 | **Ledger semantics.** [D2 §4.3]: global per-family residual; internal transfers cancel through Kirchhoff sums; `E_scale = max(Σ|ΔE|, Σ|W_in|)`; `ε_E = 1e-4`. [D3 §1]: per-element and aggregate closure over all prefixes and event segments; transfers recorded before cancellation; `S_E = max(Σ|ΔE_i|, Σ∫|P_j|dt)`; `2×10⁻⁵`. | — | The two specs produce different pass/fail verdicts on the same run. | Adopt D3's scales and tolerances with the numerical caveat in C-15. Implement per-element closure for **storage, boundary and pack rows** (MSL transfer rows are tautological, so they are reported but not gated). Record every port-power integral before cancellation; this is `O(ports)` with generic code from the connector rows. Gate per family *with explicit inter-family transfer terms* (`Damper.lossPower`, friction `Q_friction`, gas `p·V̇`, FluidHeatFlow `Cylinder` `p·A·ṡ`, `Pipe` elevation export) **and** combined. |
| **C-15** | S1 | **Numerics of acceptance and refinement.** [D2 §4.3]: `ε_ref = 1e-4` relative to `max(‖y‖∞, y_scale)`, which is far too weak for absolute T and p levels (0.03 K at 300 K). [D3 §1]: excursion-scaled `r = 2×10⁻⁴`, which is strict but numerically fragile. | [DER] (1) §3.1's adiabatic and conduction-only controls have no prescribed period, and thermal τ = C/G = 10 s or none, so h = 0.1–0.2 s, while the damped period is 2π/1.936 = 3.25 s. Linear interpolation error h²ω²/8 ≈ 4.7×10⁻³ of amplitude is about 25× r. (2) Trapezoid error ≈ (h²/12)·Δf′ gives a relative ledger error of 1.3×10⁻³/(ω_d T) at h = period/100: about 2×10⁻⁴ for one-period prefixes and 3.4×10⁻⁵ at 20 s, against 2×10⁻⁵. (3) DASSL at rtol 10⁻⁶ on T ≈ 300 K carries a per-step error tolerance of about 3×10⁻⁴ K, against `r·S_z = 4×10⁻⁴ K` for a 2 K excursion. | Correct models are refused in R1a (`RF-REFINEMENT` / `RF-LEDGER-ENERGY`), which pushes authors toward per-case tuning. | **[PROP]** (1) The spacing rule includes the **shortest natural period or time constant from the oracle eigenvalues**. Oracle comparison uses native output points (place the 201 points on the output grid) or spacing/1000. (2) **Gate the ledger on the refined run** (spacing/10, which reduces the error 100×), or on the Richardson value `R* = (100·R_fine − R_base)/99`. Report the base run. (3) Qualification fixtures use rtol 10⁻⁸ / 10⁻⁹, which is cheap for models of this size, or add the floor `a_z ≥ 10·rtol·|z|`. Keep D3's excursion scale and retire D2's `‖y‖∞` scale (E-12). |
| **C-16** | S2 | **Python budget scope and gate.** [D1 §5] makes `R1a` "Python ≤1.5 kLOC" a *gate*. [D2] and [D3] treat it as a target with a 2.5 kLOC cap. None of the specs says whether evaluator code counts: oracles, the 201-point comparator, the mutant harness and blinding/grading. | D2's ~1.45 kLOC estimate predates C-10, C-11, C-13, C-14 and P-20, which add about 150–300 LOC [PROP estimate]. | The target is likely missed (an expected 1.6–1.8 kLOC), so the cap becomes the real limit. If the evaluator were counted, the cap itself would be blown. | The **product** budget covers `registry`, `lint_*`, `omc`, `run`, `ledger`, `receipt` and `cli`: target 1.5, hard cap 2.5. Exceeding 1.5 requires a recorded justification and is not a gate. **Evaluator/harness** code is reported separately with its own soft budget (suggest 1.5 kLOC) and is excluded from the product cap. Fix D1's R1a gate wording. |
| **C-17** | S2 | **Single-port tank semantics in X4.** [D3 §5.1 X4]: "Liquid supplied to an open tank also drains to ambient", with separate inventories. | `SinglePortBottom.mo:24` `H_flow = semiLinear(m_flow, h_port, h)`; `TwoPort.mo:50-51` [SRC]. Node algebra [DER]: with net inflow, `Σ H = 0` gives `h_node = h_supply`. | The drain carries supply enthalpy. The tank then receives only the net inflow at supply temperature, not the well-mixed "in at `T_s`, out at `T_tank`" behaviour. A well-mixed oracle disagrees whenever `T_s ≠ T_tank` (for example 24 mK from 1 bar of friction heating). | The X4 oracle and task text must state single-node junction semantics, or the setter must keep supply and tank temperatures equal. Add trap `T22`. A true two-port tank is a Wave-2 candidate, as are tier `C` `Fluid.Vessels.OpenTank(nPorts=2)` routes under OD-5. |
| **C-18** | S2 | **`PlanarMechanics` named as a pinned seam.** [D1 §1, §4, §5 R3]. | The MSL 4.1.0 `Mechanics/` tree contains only `MultiBody`, `Rotational` and `Translational`; `PlanarMechanics` occurs only in `UsersGuide/ReleaseNotes.mo` [SRC]. | This contradicts "zero third-party libraries" and the single `MSL 4.1.0` tree hash in `B-01`. | Remove it from the Wave-1/R3 seam text, or list it as a separate owner-gated non-MSL pin (OD-7). |
| **C-19** | S2 | **Single-root inverse.** [D1 §2.2]: "Single-root numerical `fixed=false` steady inverse is natively available". [D2 A-06(b)] allows `fixed` only on `row.init.vars`, never on parameters. [D2 §4.2] defines `equilibrium` as a steady forward solve. | — | It is unclear whether Wave 1 includes parameter inverse. It is excluded by D2, and it is adjacent to the owner's exclusion of inverse solving. | Exclude parameter inverse from Wave 1. `equilibrium` is a steady *forward* solve only (unknown states, known parameters, no uniqueness claim). Keep the inverse as a seam (OD-6). |
| **C-20** | S3 | **U-tube slug mass.** [D1 §2.3]: "slug `Mass` (ρAL)". [D3 §4.2 MB-4]: `I·A_p²` with `I = ρΣℓ_i/A_i`. | [DER]: the two agree only for uniform area `A = A_p`. | It is wrong for stepped or unequal arms. | Use D3's `I·A_p²` and `K_h·A_p²` (`K_h = ρg(1/A₁ + 1/A₂)`). With D3's numbers these give 20 kg and 196 N/m, which matches ρAL and ρgA(1 + A_p/A_r) for equal areas. |
| **C-21** | S2 | **Neon's novel composition #4** ("`OpenTank(useHeatPort=true)` exchanging heat with `PhaseChangeBody`"). [D1 §3]. | C-11 `node_policy`. | A direct port connection clamps the tank to `T_m` and puts a singular plateau on a store-to-store node. | Route the heat through a `ThermalConductor`. State the finite-resistance rule in the capability map. |
| **C-22** | S3 | **Redeclaring `SweptVolume` heat transfer.** [D3 §3.2]: "enable with `…IdealHeatTransfer`". [D2 W1-C02]: `banned_redeclare = ["HeatTransfer"]`. | `Vessels.mo` sets the default `replaceable HeatTransfer = IdealHeatTransfer` [SRC; D2 row cites `:230-235`]. | Only a conflict if Sol means an explicit `redeclare`. | Use the default without a `redeclare`. State that in the D3 fixture text. |
| **C-23** | S3 | **R1a fixture authoring style.** D3 fixtures use inline literals (`kv0=0.01`), an unconnected `Mass` far end, and an unstated `Fixed.s0`. D2 `A-07` admits literals only on `literal_ok`, `A-10` demands explicit free ends, and `W1-M04` requires `s0`. | — | Fixtures are refused unless they are written in profile `W1-compose`. | R1a fixtures **must** pass through the same `teach`/`comparator` profiles with traced top-level parameters, `free_end` trace tags and explicit `s0`. Otherwise R1a does not qualify the pipeline it gates. |
| **C-24** | S3 | **D2 `A0-02` bans `uses(`.** | Authors and tools commonly emit `annotation(uses(Modelica(version="4.1.0")))`. | A harmless annotation triggers `RF-CUSTODY`, and in R2 that is a charged refusal of at least 30 minutes. | Allow exactly `uses(Modelica(version="4.1.0"))` and ban every other `uses`. |
| **C-25** | S2 | **`Pipe.tapT` is missing from the D2 mandatory list**, although D3 mutates it ("change `tapT`"). | `TwoPort.mo:12` `tapT=1` (bound default, K2); `:39` `T_q = T − sign(V)(1−tapT)·dT`; `Valve.mo:3` (`final tapT=1`) [SRC]. Entropy [DER]: with `tapT=0`, `T_q = T_in` and σ_pipe = ṁc_p ln(T_out/T_in) − Q/T_in < 0 for any Q ≠ 0. With `tapT=½`, σ < 0 under cooling. Only `tapT = 1` gives σ = Φ/T + ṁc_p(x − 1 − ln x) ≥ 0 in both directions. | A changed `tapT` is accepted by lint and then refused by the entropy ledger as `RF-LEDGER-ENTROPY`. That refuses an MSL-legal model for the wrong reason. | `Pipe` row: `required_values = { tapT = 1 }`. Record in the trap sheet that lumped `tapT < 1` is second-law-inconsistent. The D3 mutant is then caught by `A-07`. |

---

## 2. `G-lint` Audit Against the Benchmark Topologies

### 2.1 False rejections, i.e. valid topologies D2 would refuse (fixed in §1)

| Topology (source) | D2 rule that fires | Fix |
| --- | --- | --- |
| Heated pipe between `Ambient`s at 200 kPa / 100 kPa (D3 §3.3) | `DATUM-P-FHF` | C-01: reservoir role |
| Drain tank and outlet at absolute 100 kPa (D3 §3.3) | `DATUM-P-FHF` | C-01: rewrite at gauge; oracle unchanged |
| Drain valve with `frictionLoss=0` (D3 §3.3) | `A-07` banned | C-02: the fixture changes, not the rule |
| Adiabatic control with `G=0`, and G varied 0–1 (D3 §3.1, §3.2) | `A-08` / `B-04` bound | C-08 |
| Isothermal `SweptVolume` (D3 §3.2) | `required_values` FixedInitial, then `B-07` | C-05 |
| `Sine`-driven `Position` (D3 §3.2, §2.2) | `A-02` allowlist | C-06 |
| Massless receiver piston (D3 §4.3, F3, X3) | `A-05` (`s` not in `init.vars`) | C-09 |
| Clamped gas or capacitor temperatures; rigidly joined masses (D3 §2.2) | `A-11` "exactly once", then `B-07` | C-10 |
| Zero-mass pipe or valve with `T0fixed=true` copied from the trap sheet `RIGHT:` idiom | `B-07` | C-03, plus a trap sheet `T02` addendum |
| Models carrying `uses(Modelica(version="4.1.0"))` | `A0-02` | C-24 |

**Topologies I specifically checked that D2 correctly admits:**
- **Massless dividers** (I4.25, three-chamber). The `IdealGasCylinder` `flange_b` ports share one set with no `Mass`. `A-10` is satisfied and nothing in `A-11` requires a mechanical start. Force balance gives `p_L = p_R` with `p_amb` cancelling [DER].
- **Dual-chamber stepped pistons** (D3 §2.2). Two grounded housings and one `Position`-driven common flange. With C-12 identity binding, the annulus atmospheric force `p_amb(A_L − A_R)` appears once [DER].
- **Moving housing** (D3 §2.2 / U2). `flange_a` driven by `Position`.
- **Single `OpenTank` port shared by supply and drain** (X4). Admitted, subject to the C-17 caveat.

### 2.2 False acceptances, i.e. physical bugs D2's lint and ledger would miss

| # | Bug class | Why D2 misses it | Fix |
| --- | --- | --- | --- |
| FA-1 | `PhaseChangeBody` initialized by `T = T_m` (N1) | Balanced (`B-02` passes) but singular; the arbitrary `H` produces no OMC warning [OMC-H] | C-11 `init.vars=["H"]` |
| FA-2 | Two `PhaseChangeBody` stores, or a phase store plus an ideal T source, on one node | No node rule | C-11 `node_policy`, `RF-NODE` |
| FA-3 | `273.0` instead of `273.15`; kPa entered as Pa in a *dimensionally valid* slot | `--unitChecking` sees no dimension error; `FixedTemperature ≥ 150 K` passes | **A-12b [PROP]:** every traced parameter records its *source literal and source unit*. `G-lint` recomputes the SI value from a pinned conversion table (°C → K +273.15, kPa ×10³, bar ×10⁵, L ×10⁻³, g ×10⁻³, mol and kmol, …) and requires exact equality; mismatch gives `RF-TRACE`. About 40 LOC. This directly catches Sol's "273.0 offset" and "kPa as Pa" mutants. |
| FA-4 | `IdealGasCylinder.p_amb` mismatched across cylinders, or against `system.p_ambient` | No gas datum rule | C-12 `DATUM-P-GAS` |
| FA-5 | Changed `Pipe.tapT` | Not a mandatory parameter | C-25 |
| FA-6 | `Position(exact=true)` driven by `Ramp` or `TimeTable` while a `Mass` shares the flange | The velocity jump makes an impulsive force that sampled Stieltjes quadrature misses. The ledger *refuses*, so it is not silent, but the refusal reason is wrong | C-06 driver rule |
| FA-7 | `TerminateSimulation` threshold `h_cut ≤ 0` (N4) | The run ends at the `OpenTank` assert (`RF-RUNTIME`), not as a named regime refusal | Bound rule: the threshold parameter of a `TerminateSimulation` guarding `OpenTank.level` must be > 0 (`RF-BOUND`, reason "positive inventory required") |
| FA-8 | **Conservative wrong intent**: heating the wrong chamber, series and parallel swapped, a grounded versus floating support swapped, the wrong heat port, a double atmospheric force, an extra adiabatic spring, an inverted `ConstantForce` sign, mismatched divider areas | These models are physically valid. They are balanced, close every ledger and pass refinement. No guard can see them; only a check of graph fidelity against the source text can | **Not fixable inside `G-lint`/`G-ledger`.** See §6.3 and OD-2: either a frozen `G-trace` graph manifest plus an independent fidelity review, or a reclassification of these mutants |

---

## 3. Ledger and Conservation Closure Audit (MSL 4.1.0 source versus D2 rows versus D3 oracles)

| Domain / row | Closure check [SRC + DER] | Verdict |
| --- | --- | --- |
| **FluidHeatFlow thermal** (`TwoPort`, `OpenTank`, `Cylinder`) | Enthalpy flux `cp·T` (`TwoPort.mo:35-38, 50-51`). `OpenTank`: `H = m·h; der(H) = H_flow + Q` (`OpenTank.mo:44-45`), so the dynamic capacity is `m·c_p`, which **confirms D3 §3.3**. `Cylinder`: `der(H) = H_flow` (adiabatic, `Cylinder.mo:21`). `TwoPort` with `m > 0` stores `m·cv·der(T)` (`:44`), which confirms D2's `cp == cv` rule. | D2 rows correct. Add the C-17 caveat. |
| **FluidHeatFlow hydraulic** | Port power `p·m_flow/ρ` is conserved at connections. `Valve` and `Pipe` dissipation `dp·V̇` goes to heat with `frictionLoss`. `Pipe` elevation `ρ g h_g V̇` (`Pipe.mo:21`) is *not* turned into heat (`:23` uses `Q_friction` only), so D2's `W_exp,elev` row is right. MB-7 `ΔT = ΔΨ/(ρc_p)` holds because `Q_friction = pressureDrop·V̇` with `pressureDrop = dp − ρ g h_g` [DER]. | Correct. Needs `frictionLoss = 1` (C-02) and `tapT = 1` (C-25). |
| **FluidHeatFlow entropy** | D2's σ for `Pipe` reproduces `ṁc_p ln(T_out/T_in) − Q_hp/T_q` **only for `tapT = 1`** [DER, C-25]. `OpenTank` and `Cylinder` mixing σ use `pos(m_flow)·cp·(x − 1 − ln x)`, which is correct for inflow at port temperature. | Correct after C-25. |
| **Thermal (`HeatTransfer`)** | `HeatCapacitor` `E = C·T`. Conductor and radiation σ = Q(1/T_b − 1/T_a) ≥ 0. `BodyRadiation.Gr` is an area. D3's concentric `R*_j` equals D2's enclosed-body `Gr` formula inverted [DER]. | Correct. |
| **Translational** | `Mass` KE and `Spring` PE (`f = c(s_rel − s_rel0)`). `Damper` `lossPower` goes to `heatPort`. `ConstantForce` applied force is `+f_constant` while the observable `$.f = −f_constant` (K5). `Position` exact gives `v = 0` (C-07). | Correct after C-07. |
| **`IdealGasCylinder`** (D3 §2.2) | With MSL flange convention (`f` = force on the component at its flange): `P_in = f_a v_a + f_b v_b = −F(v_b − v_a) = −eA(p − p_amb)·e·u̇ = −(p − p_amb)V̇` (using e² = 1). Then `ΔU = ∫(Q + P_in − p_amb V̇) = ∫(Q − pV̇)`. ΔS = nC_v ln(T/T_i) + nR ln(V/V_i) = ∫Q/T. Orientation check: with e = −1, the gas pushes the piston toward −s [DER]. | **Correct.** D2 §2.5's pack ledger (`E = nCvT`, `S = nCv lnT + nR lnV`, `W_amb = p_amb ΔV`) is consistent. |
| **`PhaseChangeBody`** (D3 §2.1) | `Ḣ = q`. Relative entropy branches C_s ln(T/T_m), H/T_m and J/T_m + C_l ln(T/T_m) are continuous at both thresholds and satisfy dS = dH/T on each branch [DER]. | Correct. The ledger row is `E = H` with S as stated. |
| **Tier `C` `SweptVolume`** | `Wb_flow = p·A·(−ṡ)` while the force uses `p − system.p_ambient` (`Machines.mo:29, 32`), so `W_amb = system.p_ambient·ΔV` [SRC]. SimpleAir gives `u = cp(T − T0) − R_gas·T`, so `cv = cp − R` (`Media/package.mo:6336`). | Correct. A closed vessel closes both laws. |
| **Tier `C` `OpenTank` + `ValveIncompressible`** | The isenthalpic valve is a documented `U_unacc` sink (D2 D6). | Hydraulic-only, as D3 §3.3 already says: "Compare hydraulic observables". Consistent. |
| **Cross-family gating** | D2 reports thermal and hydraulic per family "and combined" but never says which is gated. | C-14: gate per family *with explicit inter-family transfer rows*, and also combined. |

**SimpleAir `setState_psX`** [SRC `Media/package.mo:6280-6281`]: `T = exp(s/cp + ln T_ref + R_gas·ln(p/p_ref))`. It should be `exp((s + R_gas·ln(p/p_ref))/cp + ln T_ref)`, because `specificEntropy` at `:6342-6343` uses `cp ln(T/T0) − R ln(p/p_ref)` and `T0 = reference_T` (`:6211`). D2 and D3 both confirm the defect. D3's probe at `p/p_ref = 0.8 and 1.2` is the right discriminator, and excluding the function from the sealed route is correct.

---

## 4. Physics and Math Verification

### 4.1 Sol's specifications, independently re-derived [DER]: all correct

- **`PhaseChangeBody` topology 1.**
  - Chronology: C_s = 210 J/K and J = 33,400 J. Melt entry at 21 s, exhaustion at 355 s, reversal at 380 s with H = 35,900 J (T = T_m + 5.95 K), plateau re-entry at 405 s, solid re-entry at 739 s, and H(760) = −2,100 J.
  - Variant: 22,700 J at the switch, then solid re-entry 227 s later.
- **`PhaseChangeBody` topology 2.**
  - Plateau fluxes: +120 W from the hot reservoir and −20 W to the cold one, net +100 W.
  - Exhaustion at 167 s. After exhaustion θ = 100(1 − e^{−9τ/420})/9, and H₂ follows the stated formula.
  - Store 2 stays on its plateau through τ = 100 s, gaining ≤ 3.3 kJ against the 22.3 kJ it has left.
- **`IdealGasCylinder` topology 2.**
  - Net port work p_amb ΔV − p_iV_i ln(V/V_i).
  - Opposed-faces force and ambient work p_amb(A_L − A_R)x.
  - Stroke stays inside the volume bounds: V_R ≥ 0.77 L and V_L ≤ 1.05 L.
- **R1a §3.1.** ω_d = √3.75 = 1.936 rad/s (d = 2) and 1.854 rad/s (d = 3).
  - The linear oracle with G + 4G_rσ·300³ is an upper bound on T, and the one with T_max = 300 + E_M(0)/C is a lower bound. This holds because L(θ) is monotone and θ ≥ 0 (scalar comparison theorem).
  - G_rσ·4·300³ = 0.919 W/K.
- **R1a §3.2.**
  - Stiffness: K(s) = p_iA²/V_i + (p_i²A²/T_i)·s/Z(s), with Z = C_g s + G(C_w s + G_a)/(C_w s + G + G_a).
  - Limits: the G = 0 limit gives γp_iA²/V_i, and the insulated long-time limit gives p_iA²/V_i + p_i²A²/[T_i(C_g + C_w)].
  - The forced-response formula θ(t) = Re[(iωI − B)⁻¹(e^{iωt}I − e^{Bt})u] and the free-motion linearization are both correct.
  - SimpleAir range: the adiabatic excursion is about ±6 K, inside 273–373 K.
- **R1a §3.3.**
  - Valve law: Kv = Kv1 at y = y1 = 1 (`Valve.mo:43`), which gives q = C_d a √(2gh).
  - Draining: T(t) as stated, and t_cut ≈ 94.1 s, inside the 200 s horizon.
  - Pipe: `SimpleFriction` with dpNominal = dpNomMin gives k = 0, so the law is purely linear with R_h = 10⁸ (`SimpleFriction.mo:22, 29, 36`). q = 0.001 lies in the laminar band.
  - Heated pipe: T_out = T_i + (P_h + Φ)/(ρqc_p + G_w) holds for `m = 0`, `tapT = 1` (`TwoPort.mo:39, 46`).
  - Fluid cross-check: regRoot regularization at dp = ρgh_cut ≈ 2.4 kPa with δ = 1 Pa is negligible (~4×10⁻⁸).
- **§4 catalogue.**
  - H1_D2 mean 308.15 K; the DEV_BRIDGE L and b.
  - The radial and radiation resistances.
  - MB-1, and MB-2's t_ex = −125·ln(0.332) ≈ 138 s at C* = nC_v, plus the triple-mass incomplete melt.
  - I4.16: 675 K and 3.6 MPa.
  - I4.25: p_f = 32p₀, T_R = 4T₀, T_L = 60T₀, Q = 152nRT₀. Monotone pV_i(p), so the root is unique.
  - MB-3 C_eff.
  - MB-4: the clamped cubic, the finite-wall polynomial, and both loss-tangent peaks (√((K_h + k₀)/(K_h + γk₀)) and 1/√γ).
  - MB-5: the jacket exponent and the μ(T) separated integral.
  - MB-7: T_*.
- **R1c and Wave-2 specs.**
  - `ThermalExpansionRod`: S = C₀ ln(T/T₀) + βF, (C₀ − kβ²T)Ṫ = Q − kβTẋ, and clamped Q = C₀ΔT − ½kβ²(T² − T_i²). Here C₀ is the *constant-force* capacity and c_x = C₀ − kβ²T; please say so in the parameter text.
  - `FreeJetOutlet`: P_j = C_v²qΔp and Φ = (1 − C_v²)qΔp.
  - `SealedGasTank`: energy balance and the monotone stall residual.
  - `Buoyancy`: ∂E_l/∂z = −F_b at fixed inventory, and the equilibrium draft and level.

### 4.2 Sol's specifications: issues (beyond §1)

| # | Item | Issue | Fix |
| --- | --- | --- | --- |
| S-1 | §1 spacing and tolerance | Natural periods are omitted, ledger quadrature is not robust at 2×10⁻⁵, and the absolute-level tolerance sits near DASSL's error tolerance | C-15 |
| S-2 | §2.1 events | Equilibrium exactly at a threshold (for example H → 0⁻ against a T_m reservoir) can make the branch indicator chatter | Add an R1b qualification case: a phase store relaxing to a T_m reservoir from the solid side. Assert that the event count stays bounded and that the result is unchanged under refinement. |
| S-3 | §2.2 | The `p_amb = 0` "internal datum" option is unnecessary and is a route to FA-4 | C-12 |
| S-4 | §3.3 | `frictionLoss = 0`, the absolute datum, and the wording "does not allocate" | C-01, C-02 |
| S-5 | §4.3, connected pistons | "Compensate each exposed face once" | C-01: gauge, no compensation |
| S-6 | §5.1 X4 | Single-node tank port semantics | C-17 |
| S-7 | §2.1 `ThermalExpansionRod` | Name C₀ as the constant-force capacity | §4.1 |

### 4.3 Neon's capability map: issues

| # | Item | Issue | Fix |
| --- | --- | --- | --- |
| N-1 | §2.1, §2.3 `MSL-N` routes | `G`, `Gr`, `C`, `Damper.d` and `Mass.m` are K1, so these routes are not "unmodified" (D2 D2) | Reclassify as `MSL-M`, or redefine `MSL-N` |
| N-2 | §2.1 "`TimeTable (tableOnFile=false)`" | `TimeTable` has no such parameter, and `CombiTimeTable` is external C (D2 D1) | Use `TimeTable` with a literal table; ban `CombiTimeTable` |
| N-3 | §2.2 I4.25 "shared MSL `Translational.Mass`" | A mass turns the quasistatic I4.25 into an undamped oscillator and adds an initial DOF | Massless dividers for I4.25, as D3 §6 proposes. Mass + `Damper` only for finite-rate lessons. |
| N-4 | §2.2 single-root inverse | Not admitted by D2 `A-06`; scope-adjacent | C-19 |
| N-5 | §2.3 `Pipe` "(non-reversing regime)" | The source handles reversal (D2 D9) | Drop it as a lint rule |
| N-6 | §2.3 hydraulic press, "explicit ambient datum on exposed faces" | Conflicts with gauge | C-01 |
| N-7 | §2.3 slug `Mass` (ρAL) | Holds only for uniform area | C-20 |
| N-8 | §3 #4, tank ↔ `PhaseChangeBody` | Needs a finite resistance | C-21 |
| N-9 | §4 "zero changes to `G-lint`/`G-ledger` Python" and "zero adapter code" | True for scalar connectors only (D2 D7); D3 §6 also requires *qualified physical transducers* | Restate as "zero rule-logic changes; bounded evaluator-primitive additions; transducers qualified per domain" |
| N-10 | §4, §5 `PlanarMechanics` | Not MSL | C-18 |
| N-11 | §5 R1a gate "Python ≤1.5 kLOC"; R2 "12–16 supported" | A target is used as a gate, and the R2 count is ambiguous | C-16; R2 enrolls exactly 16 families |
| N-12 | §2.3 Stokes drag | Realized purely mechanically (`Mass` + `Damper` + force); it is general mechanics in fluid clothing | Keep it only if the lesson couples viscous heat into a thermal body (`useHeatPort=true` into a capacitor). Otherwise it is out of Wave-1 scope. |

**Snapshot citations spot-checked (all match):**
- `sim_fl`: exactly 36 `@`-versioned profile rows in `CURRENT_CAPABILITIES.md:17-104`, plus the "cannot be combined unless … admitted profile" statement at `:11`.
- `new_therm`: "88 problem records" at `:7`; the I4.25 design at `:123`; the three-chamber blind test at `:133`.
- `sim_heat`: "no native convection, radiation or phase-change component library" at `docs/CAPABILITIES.md:67`.

---

## 5. Errata to My Own Deliverable 2 (`r0/msl-allowlist-and-guardrails.md`)

| ID | Location | Error | Correction |
| --- | --- | --- | --- |
| E-01 | W1-C04 and §0 | `Av = Cd*a` | `Av = sqrt(2)*Cd*a`; add `use_Re=false` and `System(use_eps_Re=false, dp_small=1)` (C-04) |
| E-02 | §1.5(i), A-09 `DATUM-P-FHF` | All FluidHeatFlow ambients forced to 0 | Atmosphere role = gauge; reservoir role `p_atm_fhf + Δp` allowed (C-01) |
| E-03 | W1-H02, W1-M02 bounds | `G > 0`, `c > 0` | `G ≥ 0`, `c ≥ 0` (C-08) |
| E-04 | W1-C01, W1-C02 `required_values` | `FixedInitial` always | `DynamicFreeInitial` iff an ideal temperature clamp is present (C-05) |
| E-05 | W1-F02, W1-F03 | `T0fixed` not tied to `m`; `Pipe.tapT` absent | `m=0 ⇒ T0fixed=false`; `tapT = 1` required (C-03, C-25) |
| E-06 | W1-F04 | Stroke "set on the attached Mass" | `init.vars = ["s","T"]` plus the graph exemption (C-09) |
| E-07 | §1.6 tier B | No `Sine` | Add `W1-B07 Sine`; Position driver rule (C-06) |
| E-08 | W1-M07 | `v`/`a` dummies not flagged; `useSupport` not mandatory | C-07 |
| E-09 | A-11 | "Exactly once per instance" | A-11a/A-11b plus B-07 (C-10) |
| E-10 | A-06(d) | Only pure-alias outputs | Post-hoc `observables` annotation (C-13) |
| E-11 | A0-02 | `uses(` banned | Allow exactly `uses(Modelica(version="4.1.0"))` (C-24) |
| E-12 | §4.3 | `ε_ref = 1e-4` relative to `‖y‖∞`; ledger `ε_E = 1e-4` on net `W_in` | Adopt D3 §1 with the C-15 amendments |
| E-13 | §2.5 pack slot | No `node_policy` or init-variable restriction; no `DATUM-P-GAS` | C-11, C-12 |
| E-14 | §5 | Missed the `PlanarMechanics` non-MSL pin and Neon's inverse claim | C-18, C-19 |
| E-15 | §4.1 budget | 1.45 kLOC omits the reconciled rules | C-16: expect 1.6–1.8 kLOC product, under the 2.5 kLOC cap |
| E-16 | §4.4 refusal codes | No code for node violations | Add `RF-NODE`, making 20 codes |

The silent-default census K1–K11 and the other rows survived re-audit. I re-checked the following against source: `Valve` `m(start=0)` and `frictionLoss(start=0)`; `SimpleFriction` `frictionLoss = 0` (bound); `OpenTank` `level(start=0)` and `pAmbient(start=0)`; `Ambient` `final T0fixed=false`; `Cylinder` `p·A = −f`; `Position` `exact=false`, `f_crit=50`; `Spring` `s_rel0=0`; and `SweptVolume` `system.p_ambient`.

---

## 6. Staging, Budget and R2 Protocol Audit

### 6.1 Staging: `R1a → R1b-1 (PhaseChangeBody) → R1b-2 (IdealGasCylinder) → R1c → R2`

- **Order of review gates:** agree with Sol. `PhaseChangeBody` is lower risk and has no mechanical coupling.
- **Critical path:** `IdealGasCylinder` gates 8 of the 16 families (T1–T4 and X1–X4), plus the public MB-1/MB-2 controls. `PhaseChangeBody` gates only X1, U1 and N1. **Implement both in parallel and review them sequentially.** Do not serialize the implementation.
- **No single-part R2.** D3 already notes that a single-part R1b would need a re-registered scope. I recommend R2 enrollment requires both increments.
- **R1c is empty by construction for the first R2.** D3 §2.3 states: "The initial matrix below uses neither R1c nor Wave 2". Move R1c to an explicitly post-R2 slot in the plan so that it carries no R1 schedule or budget. Keep the 0.8 kLOC cap as a ceiling only.
- **The R1a gate must include** the planted-trap battery mapped one-to-one to rules (D2 §4.6), *and* the C-06, C-11 and C-12 rules exercised on pack stubs, because those rules gate R1b.

### 6.2 Budgets

- **Custom Modelica.** `PhaseChangeBody` is about 40–60 lines with asserts and documentation, and `IdealGasCylinder` about 60–80. That fits the 0.3 kLOC R1b cap comfortably. Neon's "≤35 equation lines" per part is consistent.
- **Python.** See C-16. Make the product-versus-evaluator split explicit, or the R2 harness will silently consume the cap.

### 6.3 Sealed R2 trial: gaps and biases

| # | Sev | Finding | Recommendation |
| --- | --- | --- | --- |
| R-1 | **S1** | **The integrity gate is unreachable for one mutant group.** §5.3 "Conservative wrong intent" mutants are valid physics (FA-8). §5.4(1) still requires "All applicable mutants detected", and §5.4 counts any admission by "the frozen workflow" as a silent wrong acceptance. The frozen workflow has no source-fidelity step. | **OD-2.** Option A (recommended): add a frozen **`G-trace` manifest**. The author declares source nouns → instances and source relations → connections (with signed heat and force directions); `G-lint` machine-checks it against the actual connect graph (about 60 LOC); and an **independent blind reviewer** context (charged to both arms equally) checks the manifest against the source text. Option B: reclassify those mutants as grader-only and report them separately, outside the hard gate. Option B is weaker, because it concedes that the workflow cannot catch intent errors. |
| R-2 | **S1** | **The R-ode viability rule** (§5.4(3), §5.5) demands zero silent wrong acceptances from the *unguarded* comparator, or no promotion and STOP. | **OD-3.** R-ode viability should depend on correctness only (≥ 14/16 per phase, 3/4 per block) so that the cost ratio means something. R-ode silent wrongs are *reported* and count as evidence for R-mo's guards. If R-ode is not viable on correctness, fall back to an absolute cost bound (for example median R-mo ≤ 45 min per family) instead of STOP. |
| R-3 | S2 | **Topologies are not blind.** §5.1 requires "qualify each topology using a distinct *public* instance". The T3 revision (insert a third gas, relocate the heater) is the D3 §4.2 public control almost exactly. So R2 tests parameter-blind authoring, not composability on unseen topologies, even though `new_therm:133` explicitly wants the three-chamber arrangement "chosen *after implementation freeze*" by an independent author. | **OD-4.** Qualify at least half of the *revision* topologies (8 families) on **sealed** instances, run by the independent setter before unsealing, with results escrowed. Change T3's revision so it differs from the public control (for example a heated end gas plus unequal divider areas with an exposed annulus). |
| R-4 | S2 | **Negatives are too easy to recognize.** N3 (certified multi-root enumeration) is trivially out of scope, and keyword-detectable. No negative probes the *plausible-approximation* boundary. | Replace N3, or add N5: a task that *looks* composable but needs unadmitted physics. Examples: a sealed gas headspace over a draining liquid (MB-8, Wave 2), μ(T) capillary feedback, or a floating body. The correct disposition names the missing physics. Keep "certified enclosure" in mutant/scope tests. |
| R-5 | S3 | **Uncommon probes are both pack-centric** (U1 tests `PhaseChangeBody`, U2 tests `IdealGasCylinder`). Both components and both probes were authored by the same participant. | Make one uncommon probe MSL-native. For example: flow reversal through a FluidHeatFlow `Pipe` with `m > 0` between two tanks, or a radiation-shield chain where a finite hot body cools *below* the shield temperature. |
| R-6 | S2 | **NARROW ignores block dependencies.** The X families use T-block and F-block parts. Dropping T leaves X unsupported in practice. | Under NARROW, dropping block T or F also drops every X family whose failure *or* composition depends on the dropped parts. Re-check the "≥ 12 families, ≥ 4 reciprocal" eligibility after that cascade. |
| R-7 | S2 | **X3 and X4 are named GO requirements, but their qualification is uncertain** (D3: "If X3/X4 do not qualify … withhold"). | Pre-register the substitute rule now: if X3 or X4 fail *pre-freeze* qualification, replace them with pre-sealed alternates of equal block and reciprocity class. Do not re-negotiate after unsealing. |
| R-8 | S3 | **The per-phase budget is identical across arms**, but `A-12` traces and C-13 observables add tokens to R-mo. | Acceptable, provided R-ode carries the same source/assumption trace burden. D3 says "same observable, precision and review requirements", so make the trace format common to both arms. |
| R-9 | S3 | Statistical reporting is honest: rule of three, purposive slate, clustered replicates. | No change. |
| R-10 | S3 | Over-engineering check. The D3 R1c and Wave-2 specs (`FreeJetOutlet`, `SealedGasTank`, `Buoyancy`, `SpacePort`) are detailed but unused by R2. | Keep them as a backlog appendix of the development plan. They are not R1 deliverables. |

---

## 7. Scope Discipline and Extension Seams

- **Clean:**
  - D2's allowlist has no Electrical, Magnetic, Rotational or MultiBody rows, and excludes `Brake`, `MassWithStopAndFriction`, `ElastoGap`, `IdealGearR2T` and similar.
  - D3's matrix stays within heat, thermodynamics, fluids and coupling mechanics.
  - N3 and `RF-SCOPE` keep certified, symbolic and multi-root work out.
- **Leaks to close:**
  - `PlanarMechanics` (C-18).
  - The single-root inverse (C-19).
  - Stokes drag as pure mechanics (N-12).
  - `ThermalExpansionRod` (R1c) is solid thermo-mechanics. That is acceptable only because it is demand-gated and none is demanded.
- **Seams:** the three specs agree on unmodified MSL connectors, data-row domain admission, and a domain-agnostic receipt. The honest qualifications are:
  - (a) complex-phasor and frame/vector domains need bounded evaluator primitives (D2 D7);
  - (b) every new domain needs *qualified transducers* (D3 §6), such as `TranslationalEMF` with a loss heat port;
  - (c) new domains inherit the C-10 per-DOF initialization rule and the C-11 `node_policy` mechanism. Both are generic, so they strengthen the seam.

---

## 8. Reconciliation Patch List for `r0/development-plan.md`

"Owner" names the spec whose text changes. "Plan" means the change is stated directly in the development plan.

| # | Plan section | Patch | Owner | Resolves |
| --- | --- | --- | --- | --- |
| P-01 | Datum conventions | FluidHeatFlow: atmosphere-role boundaries bound by identity to `p_atm_fhf = 0` (gauge). Reservoir-role `Ambient` sources written `p_atm_fhf + Δp_j` with tag `reservoir`. No per-face compensation on FluidHeatFlow `Cylinder`. Absolute datums only in tier `C` and `IdealGasCylinder`. | D2, D3, D1 | C-01, N-6, S-5 |
| P-02 | Datum conventions | `DATUM-P-GAS`: all `IdealGasCylinder.p_amb` share one `p_amb`, which equals `system.p_ambient` when tier C is present. Literal 0 only with tag `vacuum`. Drop D3's "internal datum zero" option. | D2, D3 | C-12, S-3, FA-4 |
| P-03 | R1a fixture §3.3 | `Valve.frictionLoss = 1`. Fix the "does not allocate" wording. The oracle is unchanged. | D3 | C-02 |
| P-04 | R1a fixture §3.3 cross-check, and D2 W1-C04 | `Av = sqrt(2)*C_d*a`; `use_Re=false`; `System(use_eps_Re=false, dp_small=1)`. | D2 | C-04, E-01 |
| P-05 | Registry rules | `m == 0 ⇒ T0fixed=false`; `m > 0 ⇒ T0fixed=true` (`Valve`, `Pipe`); `Valve.m = 0` required; `Pipe.tapT = 1` required. | D2 | C-03, C-25 |
| P-06 | Registry rules | `SweptVolume.energyDynamics = DynamicFreeInitial` iff its `heatPort` set holds an ideal T source, `FixedInitial` otherwise; `massDynamics = FixedInitial`. Use the default `IdealHeatTransfer` without a `redeclare`. | D2, D3 | C-05, C-22 |
| P-07 | Allowlist | Add `W1-B07 Blocks.Sources.Sine` (mandatory `amplitude, f, phase, offset, startTime, continuous`). Lint: `Position(exact=true)` sharing a flange set with a `Mass` must be driven by `Sine` or `Constant`. | D2 | C-06, FA-6 |
| P-08 | Allowlist | `W1-M07`: `useSupport` mandatory; `v` and `a` banned as observables when `exact=true`. Add trap `T21`. | D2 | C-07 |
| P-09 | Bounds | `ThermalConductor.G ≥ 0`; `Spring.c ≥ 0`. | D2 | C-08 |
| P-10 | Initialization ownership | Replace A-11 with A-11a (at most once) + A-11b (per-DOF graph exemption for ideal sources and rigid links) + B-07 (determinacy). `Cylinder.init.vars = ["s","T"]`. | D2 | C-09, C-10 |
| P-11 | Pack registry | `PhaseChangeBody`: `init.vars = ["H"]` only; `node_policy = "finite_resistance_only"`; new refusal `RF-NODE`. Add an R1b threshold-chatter qualification case. | D2, D3 | C-11, C-21, FA-1, FA-2, S-2 |
| P-12 | Observables | `__multiphysics(observables=…)` evaluated post hoc by `G-receipt`. Never part of the model equations. | D2 | C-13 |
| P-13 | Acceptance numerics | Adopt D3 §1 with three amendments: the spacing rule includes natural periods and time constants; the ledger is gated on the refined run or a Richardson combination; qualification rtol is 10⁻⁸ / 10⁻⁹, or a level floor `a_z ≥ 10·rtol·|z|`. Retire D2's `‖y‖∞` scale. | D3, D2 | C-15, E-12, S-1 |
| P-14 | Ledger | Per-element closure for storage, boundary and pack rows. Record port-power integrals before cancellation. Gate per family with explicit inter-family transfer rows, and also combined. | D2 | C-14 |
| P-15 | Budget | Product Python: target 1.5 kLOC (justification required above it), hard cap 2.5 kLOC. Evaluator/harness reported separately (soft 1.5 kLOC) and excluded from the cap. Fix D1's R1a gate wording. | D1, D2, D3 | C-16, E-15, N-11 |
| P-16 | R2 matrix | X4 task and oracle state single-node `OpenTank` port semantics, or the setter keeps supply and tank temperatures equal. Add trap `T22`. | D3 | C-17, S-6 |
| P-17 | Scope | Remove `PlanarMechanics` from the Wave-1 and R3 seam text, or gate it as a separate non-MSL pin. | D1 | C-18, N-10 |
| P-18 | Scope | No parameter inverse in Wave 1. `equilibrium` is a steady forward solve with no uniqueness claim. | D1 | C-19, N-4 |
| P-19 | Capability map | Reclassify the `MSL-N` routes to `MSL-M`; `TimeTable` literal; massless I4.25 dividers; drop "non-reversing"; use D3's `I·A_p²` / `K_h·A_p²` U-tube map; finite G in composition #4; restate the seam claims; Stokes drag only with a thermal sink. | D1 | N-1…N-12, C-20, C-21 |
| P-20 | Lint | A-12b: each trace records source literal and unit; `G-lint` recomputes the SI value from a pinned conversion table. | D2 | FA-3 |
| P-21 | Lint | `TerminateSimulation` guarding `OpenTank.level` must have a threshold > 0 (`RF-BOUND`, reason "positive inventory"). | D2 | FA-7, N4 |
| P-22 | Lint | A0-02 allows exactly `uses(Modelica(version="4.1.0"))`. | D2 | C-24 |
| P-23 | R1a fixtures | All fixtures authored in profile `W1-compose` / `comparator`: traced parameters, `free_end` tags, explicit `Fixed.s0`. | D3 | C-23 |
| P-24 | Staging | Implement R1b-1 and R1b-2 in parallel and review them sequentially. R2 requires both. R1c moves to the post-R2 backlog. | D1, D3 | §6.1 |
| P-25 | R2 integrity | Per OD-2: a frozen `G-trace` manifest plus independent fidelity review (recommended), or reclassify the conservative-intent mutants. | D3 | R-1, FA-8 |
| P-26 | R2 comparator | Per OD-3: R-ode viability by correctness only; R-ode silent wrongs reported; absolute cost fallback instead of STOP. | D3 | R-2 |
| P-27 | R2 blinding | Per OD-4: at least 8 revision topologies sealed-qualified; T3's revision differs from the public control. | D3 | R-3 |
| P-28 | R2 controls | Replace or augment N3 with a plausible-approximation negative. Make one uncommon probe MSL-native. | D3 | R-4, R-5 |
| P-29 | R2 outcomes | NARROW cascades block dependencies into the X families. Pre-registered X3/X4 alternates. | D3 | R-6, R-7 |
| P-30 | R2 fairness | One common source/assumption trace format for R-mo and R-ode. | D3 | R-8 |
| P-31 | Text hygiene | `ThermalExpansionRod` C₀ is the constant-force capacity. R2 enrolls exactly 16 families. Record that Gate 2C's EMF benchmark is superseded (D2 D10). | D1, D3 | S-7, N-11 |

---

## 9. Owner Decisions and Recorded Dissent for Owner Gate R0

| ID | Decision | Options | Opus recommendation and dissent |
| --- | --- | --- | --- |
| **OD-1** | R1b increment | (a) two separately reviewed increments, both before R2; (b) one part with a re-registered R2 | **(a)**, implemented in parallel. Agrees with Sol; Neon's single-stage grouping becomes parallel implementation with two review gates. |
| **OD-2** | Does the frozen R2 workflow include a fidelity step? | (A) `G-trace` manifest + machine check + independent blind review, charged to both arms; (B) conservative-intent mutants are grader-only and outside the hard gate | **(A).** Without it, the strategic claim "zero silent wrong" holds only for default, datum and init errors, not for intent. This is the most important architectural trade-off at this gate. |
| **OD-3** | R-ode viability | (a) D3 as written: R-ode must have zero silent wrongs, else STOP; (b) correctness-only viability; silent wrongs reported; absolute cost fallback | **(b).** Dissent from D3: under (a), the guarded arm is penalized for the unguarded arm's failures. |
| **OD-4** | Topology blindness | (a) all topologies publicly pre-qualified (D3); (b) at least 8 revision topologies sealed-qualified | **(b).** It aligns with `new_therm:133`'s post-freeze blind composition test. |
| **OD-5** | Tier `C` visibility to R2 authors (D2 OD-3) | comparator-only, or `Modelica.Fluid` teaching route | **Comparator-only** for the first R2. A two-port `Fluid.Vessels.OpenTank` would fix C-17, but it brings in stream-connector ledgers (`actualStream`) that are not yet specified. |
| **OD-6** | Parameter inverse in Wave 1 | include single-root `fixed=false`; exclude | **Exclude** (scope discipline). Keep it as a seam. |
| **OD-7** | Non-MSL libraries (`PlanarMechanics`) | allowed at R3 by pin; requires a separate owner gate | **Separate owner gate.** It breaks the single-tree pin and custody model otherwise. |
| **OD-8** | R-struct authorization before freeze | authorize (150 LOC adapter); do not | Authorize **only** if the owner wants STRUCTURE to be reachable without a minimized paired witness. Otherwise D3's witness path suffices. No strong preference. |
| **OD-9** | Python budget semantics | as P-15 | Approve P-15. Note the expected 1.6–1.8 kLOC product size, under the 2.5 kLOC cap. |

**No dissent remains** on the technical fixes C-01 to C-25. Each one either follows from MSL 4.1.0 source or from a derivation given above, and each fix fits inside every spec's stated architecture: no custom connectors, connect-only authoring, and a data-driven registry.

---

## 10. Provenance

- **Executed model (self-reported):** `claude-opus-5-5` (`claudeAgent`). Configured effort and options are not observable from inside the run (`configured, not verified at runtime`).
- **MSL 4.1.0 files read (read-only):**
  - `Thermal/FluidHeatFlow/{BaseClasses/{TwoPort,SinglePortBottom,SinglePortLeft,SimpleFriction},Components/{OpenTank,Valve,Pipe,Cylinder},Sources/Ambient}.mo`
  - `Fluid/{Valves,Machines,Vessels,Interfaces,System}.mo`
  - `Media/package.mo` (SimpleAir base, `:6185-6346`)
  - `Mechanics/Translational/{Sources/Position,Components/{Spring,Fixed,Mass}}.mo`
  - `Blocks/Sources.mo` (`Sine`, `Cosine`)
  - a directory listing of `Mechanics/` and a search for `PlanarMechanics`
- **Snapshot files read (read-only):**
  - `sim_fl@b07f4768eb/CURRENT_CAPABILITIES.md`
  - `new_therm@4bba3ad0cd/THERMO_REQUIREMENTS_AND_CAPABILITY_MAP.md`
  - `sim_heat@ac5f643cbd/docs/CAPABILITIES.md`
- **Writes:** only `r0/reviews/opus-review.md` in this worktree. No OpenModelica, Python or engine execution.
