# M-next-1 — Opus Cross-Review of Neon (a) JEE Census and (d) Coverage Map

- **Participant:** `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`). Participant position.
- **Reviewed:** `.physlab_tmp/m_next_1/neon_a_jee_census.md` and `.physlab_tmp/m_next_1/neon_d_coverage_map.md` (main @ `38be9c1`).
- **Independent checks run:** scratch only, under `.physlab_tmp/m_next_1/xreview/`. **[RT]** marks runtime evidence, **[SI]** static inspection, **[INT]** interpretation.

## (d) Coverage map and OD-8 implications

**Verified.**
1. **[RT] The 42-mutant Layer-A battery was re-run with `verify_g_trace` stubbed out** (`xreview/od8_mutant_check.py`).
   - With G-trace: **42/42** caught. Stubbed: **38/42** caught.
   - `M3-5` is still refused without G-trace (`RF-INIT` from `A-11a`), which confirms Neon's surprise finding. Its expected-refusal set in `r2/mutants.py` would need `RF-INIT`/`RF-PORT` instead of `RF-TRACE`.
   - `M6-1`, `M6-2` and `M6-4` escape entirely. This matches Neon's tally exactly.
2. **[RT] Neon's three proposed deterministic replacements were prototyped** (`xreview/od8_replacements.py`):
   - `A-10b`: a self-shorted two-port, i.e. both ports in one connection set on a non-ideal-boundary row.
   - Observable-instance existence.
   - `A-06d`: an unused parameter.

   Results:
   - They catch **`M3-5` (A-10b `headSpring`), `M6-2` (A-10b `cond`) and `M6-4` (`OBS cap.T` + `A-06d C_body`)**. `M6-1` is correctly left to Verdict 2.
   - False positives: **0/10** valid controls, and **1/66** archived R2 R-mo final models. The one is `A-06d t_stop` in `X2/rev rep1`, where a prompt-given stop time is declared as a parameter but is used only in the experiment annotation or not at all.
   - **Required refinement:** `A-06d` must count `experiment(...)` references, or be a warning rather than a refusal. Otherwise it would refuse valid authoring.
3. **The OD-8 conclusion stands, with the refinement above:** 41/42 mutants stay deterministic (38 as-is + 3 re-targeted), 1/42 (`M6-1`) moves to Verdict 2 (`G-eq` + `G-review`, approved under OD-9), and 0 are lost. The non-SI-omission residual Neon disclosed is real and honestly bounded.
4. **LOC.** Neon's corrected `1a` estimate (≈ −45 LOC, not −100/−120) is consistent with my probe. Compile-once replaces the `overridable`-list rebuild heuristic in `_override_source` with an `isValueChangeable` + refusal-warning + read-back check; it doesn't delete the function. I add about **+25–35 LOC** that Neon's table omits:
   - the three false-refusal bug fixes from (e): keyword-safe `eval_expr`, `--allow-pack` loading the pack, BOM handling (≈ +10);
   - the patched-`_init.xml` refinement path and fail-closed structural-override detection (≈ +15);
   - admitting `unit=` attributes (≈ +5).

   Projection: **≈ 2,650–2,700 LOC** (Option E1). That exceeds 2,500 and fits under the OD-11 conditional 2,750 with about 50–100 LOC headroom. **I agree that OD-11's 2,750 is triggered**, and I agree with E1 (`comparator.toml`, keeping the R1 comparator witnesses).

**Challenges / refinements.**
- The `+16 LOC` replacement rules are *general* structural lint. They also need valid-model regression over the full R1 benchmark set, not just the R2 controls. I add the 66 archived R2 models above as a standing false-positive corpus for M-next-2.
- "85% of lint.py pinned by mutants" is a useful density figure, but it counts *pinning*, not *necessity*. Combined with (e), where 0 natural physics catches occurred in-session, it supports **keeping** the physics guards and **fixing their false refusals**. It does not support pruning them.

## (a) JEE census

**Verified [SI].**
- **ExternalCombiTable1D custody hazard:** confirmed for `Translational.Components.{SupportFriction, Brake}` and `Rotational.Components.{BearingFriction, Brake, Clutch, LossyGear, OneWayClutch}`.
- **Correction:** `Translational.Components.MassWithStopAndFriction.mo` **also** instantiates `ExternalCombiTable1D`. The census called it pure Modelica. This strengthens the case for a pure-Modelica `CoulombFriction` pack primitive.
- `Electrical.Analog.Basic.Resistor` implements `R_actual = R*(1 + alpha*(T_heatPort - T_ref))` (lines 6–12). Confirmed.
- `TranslationalEMF`: `k*vel = v; f = -k*i; fElectrical = -f` (lines 46–48). Confirmed. This is exactly the sign-perspective class that View 3 exposes.

**Assessment [INT].**
1. **Method is honest and appropriately coarse.** Chapter bands are labelled as estimates with ±5–7 pp aggregate uncertainty, and the out-of-scope chapters are kept in the denominator. I accept the headline numbers as order-of-magnitude decision inputs: **W1 ≈ 19%, R3-rows +≈ 27.5% (≈ 46.5% total), packs +≈ 5–8%, out-of-scope ≈ 45%**. The correction of the earlier unverified "35–40%" figure is important, and so is Neon's own self-correction.
2. **"R3 needs zero Python changes once 1c lands" is optimistic and must be a qualification hypothesis, not an assumption.** Electrical ledgers need:
   - per-connector power accounting (`Pin`: `v·i`);
   - Joule heat into `HeatPort` for `Resistor(useHeatPort=true)`;
   - cross-domain conversion in `TranslationalEMF`/`RotationalEMF` (`v·i = −f·vel`);
   - switch leakage accounting (`Ron`, `Goff` dissipation).

   The `1c` role/connector dispatch is *designed* for this, but only a second connector family can prove it. Neon's hazard list (mandatory `Ron > 0` and `useHeatPort = true` on switches/diodes, `BooleanStep` control, excluding `VariableCapacitor`/`VariableInductor`) is correct and should become allowlist contract clauses.
3. **Answer-form observation that matters for G-eq.** Many high-weight R3 types (DC networks J32, steady AC J41, final charge-sharing J29) want a *number with its governing equations*, not a trajectory. That makes `equilibrium` mode + G-eq View 1 the primary JEE output for those types, and it strengthens the governing-equation priority.
4. **OD-12 input: I agree with Neon's scientific case, and add a sequencing argument.**
   - The `1c` ledger refactor's purpose is domain generality. **A refactor qualified only on the Wave-1 domains cannot demonstrate its own purpose.**
   - My recommendation is to include `R3a` (Electrical.Analog + TranslationalEMF + BooleanStep, about 15 rows) as a **second slice of M-next-2, after `1c` + G-eq land and pass all R1/R2 regressions**, so that it serves as the qualification vehicle for `1c` and G-eq across heterogeneous connectors.
   - `R3b` (Rotational) and the pack primitives stay deferred.
   - This changes the R0 "R3 only after GO" lock, so it is an **owner decision** (OD-12 was "retain; reconsider after census"). The census is now in.

## Points of agreement
- OD-8 can be accepted on the evidence: 41/42 deterministic, 1/42 moves to Verdict 2, none lost, provided that `A-06d` is refined and the false-positive corpus is added.
- OD-11: 2,750 is needed; use E1.
- R3a is the highest-value next domain; R3b is second; MultiBody and FluxTubes are deferred or excluded.
