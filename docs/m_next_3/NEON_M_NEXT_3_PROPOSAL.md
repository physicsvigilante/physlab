# M-next-3 Independent Direction Proposal (Neon)

- **Author:** Neon (`gemini-4-neon`, independent non-author proposal)
- **Baseline studied:** `physlab` at M-next-2 closure (`9e07d06`, 116/116 tests passing, R2 archive replay 100/100 identical, kernel `3,224 / 3,225 LOC`, pack `79 LOC`, `allowlist.toml` `1,636` lines / 55 active+pack rows across Wave 1 + R3a).
- **Isolation disclosure:** Written strictly independently from the M-next-2 closure state (`9e07d06`) and codebase inspection. **Opus's `M-NEXT-3_PROPOSAL.md` and its associated critique brief were not read, listed, or inspected.**
- **Status:** Proposal only — zero edits to code, tests, registry, or existing docs; zero qualification runs started.

---

## 1. Executive Thesis: Test Real Physics Investigations Before Freezing Another Exam or Adding More Domains

M-next-2 was a genuine engineering success. It proved four hard things:
1. **Zero-Python multi-domain extensibility works** (Slice B added 17 `Electrical.Analog` + `TranslationalEMF` + `BooleanStep` rows with `0` edits to `physlab/*.py`, matching 9 blind oracles within `<0.8%` of tolerance and catching 11/11 traps).
2. **Compile-once caching works and is exact** (`-78.2%` OMC wall time, `max |Δ| = 0.0` bit-identity across refined grids and runtime `-override` perturbations).
3. **Authoritative machine-readable equations exist natively** (`physlab-math/1` backed by OMC's `dumpXMLDAE(translationLevel="flat")`, `_init.xml`, `-output` echo, and `_info.json`, with signed alias chains and strict provenance separation).
4. **The deterministic verification core is rock-solid** (116/116 tests, 41/41 deterministic mutants, 0 physics-ledger silent wrongs across 100 replayed models).

**Yet after four milestones (R0 → R1 → R2 → M-next-2), PhysLab has an unmistakable blind spot:**
> **We have built a formidable verification fortress, and almost nobody has tried to do actual physics inside it.**

Every evaluation so far—R1a, R1b, R2 (16 families), and R3a (9 benchmarks)—has been **closed-specification transcription** ("transcribe these exact symbols, parameters, observables, and stop time into a `.mo` file and verify a single trajectory"). Meanwhile:
- **Zero** live LLM sessions have used PhysLab to conduct an open-ended **practical physics investigation** (design optimization, parameter sweep, regime-boundary discovery, energy-partition diagnosis, or structural "what-if" comparison).
- **Zero** live LLM sessions have consumed `physlab-math/1` (`math.json`) to explain physics, derive scaling laws, or execute the new `G-review` (`review-packet` → `review.json` → `bind-review`) workflow.
- **Zero** blind LLM authoring sessions have run **since M-next-2** removed the bugs (`lambda`, `--allow-pack`, BOM) and `G-trace` ceremony that dominated R2 friction.

**Core recommendation for M-next-3:**
Do **not** jump straight into `C-09` (another 16-family frozen transcription exam) and do **not** jump straight into `R3b` (Rotational mechanics). Instead, run a **two-phase, evidence-first M-next-3**:
- **Phase 1 (Frozen Engine — Zero Kernel Edits):** A lean, pre-registered **Practical Investigation & Live `G-eq`/`G-review` Crucible** (6 multi-step investigations + first live calibration of `G-review` including planted `Verdict 1`-passing traps + 2–3 head-to-head contrasts against ad-hoc Python/SciPy on the same multi-step investigations).
- **Owner Gate M-next-3a → Phase 2 (Strictly Evidence-Gated):** Only after seeing where the frozen engine actually shines or breaks in real use, choose **one** focused follow-up: **(A) Investigation ergonomics & kernel simplification**, **(B) Data-only `R3b` domain expansion**, **(C) Redesigned investigation-framed qualification**, or **(D) Safe expressivity extension** (sub-models / custom pure-Modelica laws).

---

## 2. Six Existing Assumptions We Should Explicitly Question

Before choosing M-next-3, we should audit six architectural and qualification assumptions inherited from R0–M-next-2 against the owner's five priorities (*practical physics investigations, LLM authorability, governing-equation access, native Modelica composability, simplicity*):

### Assumption 1: "`C-09` (12–16 blinded families + 4 paired `R-ode` anchor) is the right next step"
- **Why this should be questioned:**
  - `C-09` as written in `CONTRACT.md` §C-09 is a **summative exam** in R2's exact closed-spec transcription format (`base pass ≥ 90%`, `rev pass ≥ 85%`, `median ≤ 6.0 min`).
  - Running a heavyweight frozen escrow exam *before* a single live session has exercised `math.json`, `review-packet`/`bind-review`, `physlab explain`, R3a authoring, or multi-run sweeps risks repeating R2's exact mistake: discovering avoidable usability, documentation, or workflow bugs *after* locking a 16-family escrow.
  - Worse, even a 100% pass on `C-09` would still leave us blind to whether PhysLab is actually usable for **practical physics investigations** (where there is no pre-specified symbol list, no single `t_final` scalar answer, and the real work is sweeps, timing/feature extraction, equation derivation, and structural pivots).
  - Finally, `C-09`'s Opus⇄Neon counterbalancing has weaker independence than R2's 3-model design because Opus and Neon co-designed and reviewed M-next-2 together.

### Assumption 2: "A single-shot verifier (`model.mo` → `receipt.json` with `t_final` scalars) is sufficient for practical investigations"
- **Evidence directly from `physlab/receipt.py` and `physlab/cli.py`:**
  - `receipt["answers"]` (`receipt.py:417-418`) records **only `t_final` values**, and `receipt["observables"]` (`receipt.py:414-416`) records only `{initial, final, min, max}`—without even `t_min` or `t_max`!
  - Practical physics questions routinely ask for **trajectory features**: *When does the PCM start and finish melting? What is the peak current and its timestamp? What is the steady-cycle average rectified power over the last AC period? What is the exponential decay rate or oscillation frequency? What fraction of initial capacitor energy became kinetic energy vs Joule heat?* Today, every one of these forces the LLM to write ad-hoc Python to parse `<run_dir>/refined/<Model>_res.csv`.
  - Worse, every `--override` sweep point runs full dual-grid verification (`base` + `10× refined`) + pure-Python `ledger.py` on both grids (1–4 s/point) and leaves behind a full multi-megabyte `verified-*` folder (plus `extract_equations` still leaks `equations-*` folders per `N-9`).
  - **Key discipline:** Don't build a sweep/query engine *speculatively* right now—let Phase 1 measure how severely this actually hurts real investigations and what minimal surface (if any, outside the kernel) is genuinely needed.

### Assumption 3: "Schema-tested `math.json` + `review.py` means `G-eq` and `G-review` work in practice"
- **Evidence directly from `physlab/equations.py` and `physlab/review.py`:**
  - Neither `math.json` nor `review_packet.json` has ever been evaluated by a real LLM on a real task.
  - `math.json` dumps raw `dae_flat.xml` equations verbatim (30–80+ flat equations on `FluidHeatFlow` models with `semiLinear`/enthalpy/mixing boilerplate, plus OMC-chosen alias representatives). We have **zero data** on whether raw `review_packet.json` causes high `G-review` false refusals on valid FHF/R3a models, or misses subtle defects buried in equation noise.
  - Minor latent defect already visible by static read: `equations.py:116` extracts regex tokens from observable expressions without excluding `eval_expr` function names (`integral`, `delta`, `stieltjes`, `sqrt`, `abs`), so an investigation observable like `Observable(name="E_joule", expr="integral(res.LossPower)", unit="J")` injects a bogus `"integral"` variable into `resolved_vars`.
  - And while `physlab-math/1` enforces `contains_llm_derivations = false` inside the JSON file, we have zero evidence on whether LLMs consuming `math.json` reliably keep `omc_dae_flat` facts separated from `llm_derived` algebra in their final physics answers.

### Assumption 4: "Holding the raw kernel LOC cap (`3,224 / 3,225`) enforces simplicity"
- **Evidence directly from `physlab/*.py`:**
  - The LOC cap evolved from `1,500` target / `2,500` cap (R0) → `2,750` (M-next-1) → `2,850` (M-next-2 contract) → `3,200` (Gate A) → `3,225` (Close-out), leaving **literally 1 line of headroom** (`lint.py` 1,253; `ledger.py` 476; `receipt.py` 464; `omc.py` 403; `registry.py` 282; `equations.py` 214; `cli.py` 129; `__init__.py` 3).
  - At 1 line of headroom, raw LOC stops measuring simplicity and starts **degrading** it: forcing cramped multi-statement lines, single-letter identifiers, and pushing invariant checks out into test-only guards (`CA-2`, `CA-3`) while leaving real structural duplication intact—notably **three separate Modelica-to-Python rule/expression paths** (`_Lint._py`, `registry._relation`, and `lint.resolved_bounds` — the root cause of `N-5`, `CA-2`, and `N-8`).
  - **Simplicity should mean fewer moving parts, fewer duplicated translators, fewer arbitrary rules for authors to memorize, and clear code**—not 1-line-headroom golf.

### Assumption 5: "All Wave-1 `lint.py` restrictions are permanent physics safeguards"
- `POLICY.md §1.5` explicitly states that Wave-1 `G-lint` restrictions are **provisional safety rails, not permanent architectural ceilings**. Yet `lint.py` is now **1,253 LOC (39% of the entire kernel)** and enforces several rules whose post-OD-8 cost/benefit has never been re-measured:
  - **Bare-literal ban (`A-07` / piecemeal `literal_ok`):** After OD-8 retired `G-trace` for SI parameters, models still must declare top-level parameters for trivial non-overridden constants (`E4_TransformerRectifier.mo` declares 18 top-level parameters, nearly half of them `0.0` or `300.0` defaults like `T_ref`, `alpha_R`, `phi_0`, `V_off`, `t_0`, `i1_0`, `i2_0`).
  - **Mandatory `useHeatPort=true` + dummy `FixedTemperature` sink on every electrical resistor/switch/diode:** Physically rigorous (closes thermal First & Second Laws), *but* adds 4–6 lines of thermal wiring to every pure-circuit investigation (`E4` lines 28, 38–40). Does it help or mainly cause retry friction?
  - **No sub-models, no observer equations, no pure-Modelica custom components (`A-03`):** Flat connect-only composition shines when all parts are in `allowlist.toml` (55 classes), but prevents natural Modelica hierarchical reuse (e.g., defining a sub-circuit or thermal wall stage once and instantiating it twice) or a 10-line custom physical primitive (e.g., `CoulombFriction` or `ElectromechanicalCapacitor`) or a clean scalar observer variable.
  - **Stale authoring docs:** `r2/docs_for_authors.md` is frozen pre-M-next-2 (still prescribes `graph=` and full SI `Param(...)`, and predates `R3a`, `explain`, and `equations`). Even Opus's own R3a benchmarks (`E3`, `E4`, `E5`) still wrote out 14–18 verbose SI `Param(...)` lines by habit!
  - **Key discipline:** Do *not* weaken any guardrail on speculation. Measure in Phase 1 which rules catch genuine physics bugs vs which ones generate pure ceremony retries.

### Assumption 6: "Adding `R3b` (Rotational) next is high-leverage"
- `R3b` (`Mechanics.Rotational` + `IdealGearR2T` + `IdealRollingWheel` + `RotationalEMF`) is clean and adds ~8.5% JEE coverage—**but it is comfort-zone engineering**.
- Wave 1 + R3a **already** covers ~38% of JEE Physics and **6 of the top 10 cross-domain flagship compositions** across 4 coupled domains (Thermal + Ideal Gas + Fluid + Translational + Electrical/EMI).
- Adding `R3b` right now would confirm the zero-Python TOML pattern a *second* time while answering **none** of the open questions about practical investigations, LLM authorability, `G-eq` usability, or `G-review` accuracy. Earn `R3b` *after* Phase 1 proves the existing 4-domain engine works smoothly in genuine use.

---

## 3. Proposed M-next-3 Plan: "Practical Investigation Crucible" (Two Gated Phases)

### Pre-Flight (Owner + Tiny Non-Kernel Prep, Zero Code Changes)
1. **Complete `SPOTCHECK_E3_E4.md`** (owner action, ~20 min) to close the carried-forward B-8(ii) physics-intent check on R3a.
2. **Write one concise, current authoring guide (`docs/AUTHORING_GUIDE.md`, ~150 lines):** Document the actual post-M-next-2 workflow (`explain`, `check`, `simulate`, `equilibrium`, `equations`, `review-packet`, `bind-review`, `--override`, OD-8 slimmed `__multiphysics`, Wave 1 + R3a conventions, and `origin="llm_derived"` discipline). Keep `r2/docs_for_authors.md` untouched as historical record.

---

### Phase 1: Empirical Genuine-Use Study on the Frozen M-next-2 Engine (`9e07d06`)

**Hard rule:** **Zero edits to `physlab/` or `allowlist.toml` during Phase 1.** Every observation is on the exact closed M-next-2 engine.

Phase 1 consists of **three tightly scoped, high-signal tracks**:

#### Track A — Six Multi-Step Practical Physics Investigations (Wave 1 + R3a + Cross-Domain)
Each investigation is given to a **fresh-context LLM author** (strictly *not* given pre-named parameter tables, pre-named observables, or pre-chosen stop times—only the realistic physics question + `docs/AUTHORING_GUIDE.md` + `physlab` CLI). Ideally, use an author model that did **not** build M-next-2 (e.g., `Sol` if authorized on the roster; otherwise a strictly fresh, brief-only cross-model session with explicit disclosure).

Every investigation follows a realistic **3-step workflow**:
1. **Model & Governing Equations:** Compose the apparatus in native Modelica, pass `Verdict 1`, run `physlab equations` / inspect `math.json`, and present the governing equations + a back-of-the-envelope analytical prediction (`origin="llm_derived"` cleanly separated from `omc_dae_flat`).
2. **Quantitative Study:** Answer a practical question requiring multi-run sweeps, threshold/regime discovery, energy partitioning, or non-`t_final` trajectory analysis (using `--override` and the compile-once bundle cache).
3. **Compositional "What-If" Pivot:** Apply a genuine structural/domain change to the apparatus (snapping on a new domain or modifying topology) and quantify how the physical answer changes.

| # | Investigation | Domains Exercised | Practical Question + Compositional Pivot | What It Specifically Stress-Tests |
| :---: | --- | --- | --- | --- |
| **I-1** | **Rail-Gun Efficiency & Energy Partition** | `R3a` + `M` + `H` | Find the rail resistance (or capacitance) that maximizes projectile kinetic energy share from a switched capacitor bank; verify exact energy split ($E_{\text{kin}} + E_{\text{cap,rem}} + E_{\text{Joule}} = E_0$). **Pivot:** Turn on copper `R(T)` heating into a finite calorimeter (`HeatCapacitor`) and re-evaluate peak launch velocity. | Switching (`IdealClosingSwitch` + `BooleanStep`), `TranslationalEMF` sign chain, `--override` optimization sweep, `R(T)` pivot, energy-partition reporting. |
| **I-2** | **Motional-EMF Melting Threshold on Inclined Rails** | `R3a` + `M` + `PCM` | A sliding rod heats a `PhaseChangeBody` via `R(T)`. Find the minimum magnetic coupling $k=BL$ (or incline angle) to achieve complete melting within $15\text{ s}$, reporting melt start/end times and terminal speed jump across solid→plateau→liquid. **Pivot:** Add convective cooling to ambient (`Convection` + `FixedTemperature`) and find the new melting threshold. | 4-domain native composition, **non-`t_final` event timing extraction**, binary-search/sweep workflow, `PhaseChangeBody` + `R(T)`. |
| **I-3** | **Transformer Rectifier: Leakage, Load & Smoothing** | `R3a` (AC + `Transformer` + `IdealDiode`) + `H` | Quantify how diode reverse leakage (`G_off`) and load resistance affect cycle-averaged rectified power and efficiency in a galvanically isolated half-wave rectifier. **Pivot:** Add a parallel smoothing `Capacitor` across the load and measure ripple voltage, peak diode current, and conduction-angle shrinkage. | `DATUM-REF` multi-island grounding, **cycle-averaged AC metrics beyond `t_final`**, diode switching / `N-6` chatter under real sweeps, `Interval` grid sensitivity, pure-circuit `useHeatPort` ceremony. |
| **I-4** | **Thermo-Mechanical Relaxation Peak in a Gas–Liquid U-Tube** | `IdealGasCylinder` + `M` + `H` | Sweep wall conductance $G$ across 4 decades (adiabatic → isothermal) for an oscillating liquid slug against a sealed gas pocket; locate the maximum thermal-damping loss peak near $\omega\tau \sim 1/\sqrt{\gamma}$ and verify the frequency shift $\omega_{\text{ad}}/\omega_{\text{iso}} = \sqrt{\gamma}$. **Pivot:** Replace the fixed-temperature wall with a finite radiating wall (`HeatCapacitor` + `BodyRadiation`). | Multi-decade `--override` sweep speed, **oscillation decay-rate & frequency extraction**, `G-eq` analytical scaling derivation vs verified numerics, multi-domain pivot. |
| **I-5** | **Electrically Heated 2-Chamber Gas With Sliding Divider** | `R3a` + `IdealGasCylinder` + `H` | Chamber 1 (heated by a constant-voltage `R(T)` coil) shares a movable insulated divider with Chamber 2. Compare `equilibrium` steady state (with fixed heat leak) against transient heating: how does divider displacement depend on $C_{v1}/C_{v2}$? **Pivot:** Couple Chamber 2 thermally to a melting `PhaseChangeBody` sink. | `equilibrium` + `simulate` together, `R3a` + custom pack composition, coupled nonlinear algebraic + transient governing equations in `math.json`. |
| **I-6** | **Heated Draining Tank Thermal-Runaway Boundary** | `R3a` + `FHF` + `TerminateSimulation` | A water tank drains through a valve while heated by a constant-voltage `R(T)` coil. As inventory $m(t)$ drops, heating accelerates; find the maximum safe supply voltage (or minimum valve opening) keeping $T < 360\text{ K}$ before the low-level cutoff. **Pivot:** Compare against a constant-power heater (`FixedHeatFlow`) of equal initial power. | `FluidHeatFlow` + `R3a` + `TerminateSimulation` cutoff, **FHF authoring boilerplate**, and **`math.json` FHF equation readability under real LLM & `G-review` use**. |

#### Track B — First Live Empirical Calibration of `G-review` & `G-eq` (12–16 Blinded Review Packets)
Before trusting `G-review` in any future qualification gate, calibrate it directly on real `physlab review-packet` outputs:
- **Packet set (~14–16 packets, opaque randomized IDs):**
  - **8–10 valid verified models** from Track A (base + pivots, explicitly including FHF-heavy `I-6` and diode-switched `I-3`).
  - **6 planted subtle-defect models that PASS `Verdict 1`** (all conservation ledgers and refinement pass cleanly):
    1. Observable sign flip (`emf.flange.f` instead of `emf.fElectrical`, or inverted current direction);
    2. Wrong-component placement (`M6-1` class: heater or sensor wired to Chamber 2 instead of Chamber 1);
    3. Non-SI prompt omission (prompt specifies `25 °C` or `50 mF`; author omits `Param` and enters wrong SI scale);
    4. Quietly altered boundary/assumption (adiabatic instead of specified ambient loss, or wrong incline angle);
    5. Wrong observable expression (reporting final instantaneous power instead of cumulative energy, or wrong algebraic sign in a composite observable);
    6. Wrong time horizon / regime mismatch (model stops before the transient/melting event asked by the prompt, though `StopTime` is syntactically valid).
- **Protocol:** A fresh-context cross-model reviewer runs strictly via `physlab review-packet` → `review.json` → `physlab bind-review`, with zero knowledge of which packets are valid vs planted traps.
- **Measured outputs:**
  - True-catch rate on the 6 `Verdict 1`-passing defects;
  - False-refusal rate on the 8–10 valid models (specifically checking if FHF `math.json` clutter triggers false alarms!);
  - Review latency, token size of `review_packet.json`, and failure modes of `review.py`'s `INSTRUCTIONS`;
  - Independent audit of Track A's governing-equation writeups for any `omc_dae_flat` vs `llm_derived` attribution errors.

#### Track C — Focused Comparative Reality Check vs Ad-Hoc Python/SciPy (3 Investigations Only)
Run **3 of the Track A investigations** (`I-2` 4-domain PCM/EMF/R(T), `I-3` Transformer Rectifier + Smoothing Cap, `I-5` Electrically Heated 2-Chamber Gas + Ice Bath) in a separate fresh-context LLM arm using **unguarded Python/SciPy** (`numpy`, `scipy`, stdlib) under the exact same 3-step prompts (equations + quantitative study + structural pivot).
- **Why 3 cases instead of 16?** Not for a statistical wall-time ratio (R2 already measured single-shot speed), but to establish **concrete, apples-to-apples evidence** on where PhysLab genuinely wins vs loses on *practical investigations*:
  - Does ad-hoc Python silently drop a back-reaction term, flip a sign, break conservation on a pivot, or drift between its written equations and its ODE code?
  - How much faster or easier is ad-hoc Python at parameter sweeps, event timing, cycle averaging, and optimization—and what exact fraction of that gap is fixable in PhysLab without compromising verification?
  - Audit both arms' final physical answers against independent cross-checks (cross-arm agreement + analytical identities + spot-checks).

#### Mandatory Quantitative Telemetry Across Phase 1
Every Phase 1 run records a lightweight structured log (zero hidden retries!):
1. **Authoring friction breakdown:** Every failed `check`/`simulate`/`equations` call classified into:
   - *(i) Real physics/modeling error caught by PhysLab* (datum, init, conservation, sign, bound, regime);
   - *(ii) Doc / MSL convention gap*;
   - *(iii) Pure lint ceremony* (`literal_ok`, dummy thermal sink for pure circuits, `Lm1`, `__multiphysics` syntax);
   - *(iv) Numerical/grid friction* (e.g., `Interval` tuning for `RF-REFINEMENT` / diode chatter);
   - *(v) Expressivity wall* (wanted a sub-model, observer equation, or missing component).
2. **Time & artifact budget:** Authoring time vs compile/verify time vs sweep time vs ad-hoc CSV post-processing time vs `G-review` time, plus disk footprint per investigation.
3. **`G-eq` & `G-review` telemetry:** `math.json` and `review_packet.json` byte/token sizes, reviewer accuracy/false-refusal rate, and whether the author actually used `math.json` vs bypassing it to read `.mo` source.

---

### Owner Gate M-next-3a (End of Phase 1) → Evidence-Gated Phase 2 Decision Matrix

Phase 1 ends with a concise, cross-reviewed **M-next-3 Phase 1 Empirical Report** (including raw investigation transcripts/summaries the owner can read directly as a physicist!). No code is written until the owner picks a Phase 2 direction based on the actual evidence:

| If Phase 1 Evidence Shows… | Recommended Phase 2 Action |
| --- | --- |
| **Workflow & ceremony are the main drag** (e.g., LLMs repeatedly write brittle CSV scripts for sweeps/timing/averages, hit `literal_ok`/FHF/`G-review` packet friction, or waste time on `N-6`/`N-7`/`N-8`/`N-9` edges) | **Option 2A — Investigation Ergonomics & Kernel Simplification:**<br>• Close backlog `N-7`, `N-8` (unify duplicated expression/rule translation—*reducing* structural duplication), `N-9` (clean `equations-*` temp dirs), and the `equations.py` `integral`/`delta` token bug.<br>• Add only the **empirically proven** thin investigation utilities *outside* the deterministic kernel (e.g., verified sweep runner + trajectory feature extractor, alongside `review.py`).<br>• Trim only the lint ceremonies Phase 1 proved produce repeated retries with zero physics catches, and tune `review_packet.json` if `G-review` false-refusal rate exceeds 10%.<br>• **Retire the `3,225` line-golf cap** in favor of architectural simplicity metrics (single rule/expression translator, clear kernel vs non-kernel boundary, readability). |
| **Frozen engine handles practical investigations cleanly, `G-review` calibrates well (`≤10%` FR, `≥5/6` catches), and authors mainly bump into missing physics** | **Option 2B — Data-Only `R3b` Domain Expansion:**<br>• Activate `Rotational.Flange` + `Mechanics.Rotational` + `IdealGearR2T` + `IdealRollingWheel` + `RotationalEMF` (`+8.5%` JEE coverage, zero Python) with blind cross-model oracles and cross-model review (no B-8 waiver). |
| **Frozen engine + `G-review` are already smooth and the owner wants a formal pass/fail qualification gate** | **Option 2C — Redesigned Investigation-Framed Qualification (replaces old `C-09`):**<br>• Replace the 16-family transcription exam with **8–10 blinded multi-step investigations** (modeling + `G-eq` + sweep/pivot + `G-review`), using an independent author (`Sol` if authorized) and gating on what actually matters: `0` silent wrongs (`V1+V2`), `G-review` catch & false-refusal bounds, governing-equation provenance accuracy, and compositional pivot reuse. |
| **Flat connect-only Modelica repeatedly blocks natural investigations** (e.g., authors cannot reuse sub-models, express simple feedback/observers, or model dry friction / electromechanical capacitance) | **Option 2D — Safe Compositional Expressivity Study:**<br>• Revisit `POLICY.md §1.5` (`A-03` provisional connect-only rail) to evaluate scoped hierarchical sub-models, pure-Modelica observer bindings, or demand-gated small pack primitives (`CoulombFriction`, `ElectromechanicalCapacitor`) without weakening `G-ledger` or custody. |

---

## 4. Why This Proposal Maximizes Value Per Unit Effort

1. **Directly aligned with all five owner priorities:** Every track produces direct, readable evidence on *practical physics investigations* (Track A), *LLM authorability* (friction telemetry on a clean post-M-next-2 guide), *governing-equation access* (`G-eq` + `G-review` live calibration in Track B), *native Modelica composability* (structural pivots in Track A + Python contrast in Track C), and *simplicity* (zero kernel growth in Phase 1; structural simplification over line-count golf in Phase 2).
2. **Low cost, zero premature freeze, zero wasted engineering:** Phase 1 writes **0 lines of production code** and requires **0 escrow-harness engineering**, yet tests every untested assumption in the M-next-2 engine simultaneously.
3. **Falsifiable and honest:** If PhysLab's compile-once cache, `math.json`, `G-review`, and 55-row vocabulary genuinely make practical multiphysics investigations reliable and pleasant—and visibly safer than ad-hoc Python on structural pivots—Phase 1 will show it vividly in real artifacts. If instead `review_packet.json` is noisy, FHF clutter confuses LLMs, sweeps are too clunky, or `lint.py` ceremony still dominates authoring time, Phase 1 will pinpoint the exact bottleneck with hard numbers before we write a single line of M-next-3 code.

---

## 5. Concrete Decisions Requested From the Owner (Stop Point)

1. **Direction:** Approve the **freeze-first, two-phase M-next-3** (Phase 1 empirical crucible on `9e07d06` → Gate M-next-3a → evidence-gated Phase 2), or prefer a different sequence (e.g., immediate `C-09`, immediate `R3b`, or immediate kernel/ergonomics work)?
2. **Scope of Phase 1 (if approved):**
   - Confirm the 6 investigations (`I-1`–`I-6`), Track B (`G-review` live calibration with 6 planted `V1`-passing traps), and Track C (3 head-to-head Python/SciPy investigation contrasts).
   - Confirm the **author/reviewer roster** for Phase 1 (specifically: whether `Sol` may serve as the independent author for Track A/C—which gives much stronger independence than Opus/Neon authoring on the engine they built—while Opus and Neon handle Track B cross-model `G-review` and audit).
3. **Pre-flight:** Confirm whether to complete `SPOTCHECK_E3_E4.md` before or in parallel with Phase 1 (note: it is a hard prerequisite only for formal `C-09` qualification, though doing it early closes B-8(ii) cleanly).
4. **Simplicity policy:** Confirm whether to retire the `3,225` raw LOC cap after M-next-2 in favor of structural simplicity discipline (single expression/rule translator, non-kernel boundary for workflow helpers, no speculative abstractions, readable code).
