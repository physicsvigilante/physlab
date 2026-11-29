# Post-R2 Direction — Gemini Blind First Proposal (Round 0)

- **Participant:** `Gemini` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`)
- **Mode:** Blind First Proposal (Round 0, Tier 2 design debate under Multiagent Framework v0.2)
- **Repository Base Inspected (read-only):** `C:\Users\samee\Documents\physlab` @ `main` (`8439b1e`), frozen `R2` baseline `b32b5c2`, plus read-only artifacts in `.physlab_tmp/r2_runs/` and `.physlab_tmp/lint/`.
- **Blinding Attestation:** Zero access to `docs/post_r2/` or `C:\Users\samee\AppData\Local\Temp\`; zero OpenModelica runs; zero tracked-file or git mutations.

---

## 1. Headline Position

**Honor the binding R2 `STOP` verdict as an honest engineering signal — do NOT archive `physlab`, and do NOT attempt a cosmetic "retest" of the frozen R2 slate.** Instead, execute a disciplined **two-stage pivot (`R2.1` Core Hardening & Simplification → Owner Gate `R2.1` → JEE-Driven Domain Expansion `R3`)**:

1. **Diagnose what R2 actually proved:** `physlab`'s core scientific thesis **succeeded** — `R-mo` beat `R-ode` on Attempt-1 base reliability (`16/16` vs `14/16`), achieved `100%` topological reuse on revisions (`32/32` vs `28/32` for `R-ode`), had **`0` conservation, regime, or override silent wrongs** across 64 cells (vs `R-ode`'s `F4/base` regime bug and `X3/rev` silent override ignore), and caught `100%` of 7 seeded mutant groups. What caused `STOP` was **not** Modelica's physics or composability, but **three fixable engineering failures**:
   - **~92% redundant OMC/GCC compilation tax** (`4–6` full C compilations + `2–3` separate OMC launches per graded phase, driving total `R-mo` runtime to `59.7 min` vs `8.1 min` for SciPy — fixing compilation redundancy alone drops the counterfactual median paired cost ratio from `1.72×` to `1.45×`, already below `1.50×`).
   - **Self-inflicted authoring boilerplate (~45% of every `.mo` file)** from duplicating every parameter and every `connect(...)` edge inside `__multiphysics(params=..., graph=...)` plus 12 mandatory parameters on `IdealGasCylinder`, which made Block `T` authoring `2.36–3.06×` slower than SciPy even though `R-mo` was *faster* than `R-ode` on every Block `H` revision (`104–119 s` vs `124–153 s`).
   - **Two evaluator/escrow defects + one genuine verification boundary:** The lone `R-mo` silent wrong (`F3/rev rep1 att2` `F_drive` sign flip) was triggered when a broken escrow override (`dp_lam` vs `dpLaminar`) returned empty feedback (`affected_observables=[]`), causing `Sol` to flip `F_drive` in BOTH arms (`R-mo` and `R-ode`). Yet it proved a real limit: conservation ledgers (`Verdict 1`) cannot catch an observable sign-convention flip (`Verdict 2`).
2. **Simplify before adding (product Python is at `2,495 / 2,500 LOC`):** Cut redundant OMC runners, replace hardcoded row-ID dispatch in `physlab/ledger.py:198-315` with genuine role/connector dispatch, relax non-physical boilerplate (`G-trace` manual graph echo, pack sanity-bound defaults), and reclaim ~350–450 LOC of budget headroom without weakening any physical or custody invariant.
3. **Make governing-equation exposure a first-class core capability (Option B — OMC `*_info.json` + `*_init.xml` + `flat.mo`):** OMC 1.27.1 *already* emits `<Model>_info.json` (structured BLT equations, states, derivatives, source line maps) during `buildModel`. Exposing a clean 3-layer equation report (Component Constitutive Laws, Reduced Causal ODE/DAE System, and **Observable Sign/Alias Expansion**) simultaneously attacks the `F3/rev` observable-sign gap AND delivers high-value JEE pedagogy with zero new dependencies and ~180–220 LOC.
4. **Qualify honestly under the 2-agent roster (`Opus` + `Gemini`; `Sol` excluded):** Under `docs/r0/custom-pack-and-r2-protocol.md` §5.5, `STOP` ends the R0 salvage path; any new trial requires explicit owner authorization as a fresh `R2.1` round on **new unseen tasks** (the original 16 R2 tasks are contaminated for both `Opus` and `Gemini` and may only be used as a non-qualifying regression/speedup benchmark). Use a **role-swapped 2-half blind protocol** (`Gemini` sets & blind-reviews Half 1 while `Opus` authors; `Opus` sets & blind-reviews Half 2 while `Gemini` authors) to preserve cross-model non-author blinding and eliminate single-author bias.
5. **High-ROI JEE physics direction (`R3`, owner-gated):** Once `R2.1` clears its gate (or if the owner explicitly transitions `physlab` from an `R-mo vs R-ode` horse-race to a verified JEE multiphysics workbench), expand first into **pure-MSL `Modelica.Electrical.Analog` + `TranslationalEMF`** and **`Modelica.Mechanics.Rotational` + `IdealGearR2T`** — unlocking ~35–40% of JEE Main/Advanced physics and flagship cross-domain compositions (RC/RLC Joule heating into `PhaseChangeBody`/`IdealGasCylinder`, motional-EMF rails, pulley-piston assemblies) with **zero custom Modelica components**.

---

## 2. Diagnosis (Evidence-Based)

### 2.1 Why `R2` Hit `STOP` — Separating Product Signal from Harness/Boilerplate Noise

From [docs/r2_evaluation_report.md](file:///C:/Users/samee/Documents/physlab/docs/r2_evaluation_report.md), [.physlab_tmp/r2_runs/r2_scorecard_summary.json](file:///C:/Users/samee/Documents/physlab/.physlab_tmp/r2_runs/r2_scorecard_summary.json), and [.physlab_tmp/r2_runs/trial_log.jsonl](file:///C:/Users/samee/Documents/physlab/.physlab_tmp/r2_runs/trial_log.jsonl), four distinct mechanisms explain every failure in R2:

#### A. The `1.72×` Wall-Time Cost Gap Is Dominated by 92% Redundant Compilation
Direct timestamp inspection of 25 `R-mo` nominal runs in `.physlab_tmp/r2_runs/grade_work/R-mo/` reveals:

| Stage inside `run_verified_simulation` | Median Wall Time | Mean Wall Time | Share of 2-Grid Run |
| --- | ---: | ---: | ---: |
| `base` OMC + GCC `buildModel` (`receipt.py:88-96`) | `8.17 s` | `7.98 s` | `48.8%` |
| `base` `.exe` simulation (`receipt.py:112`) | `0.28 s` | `0.42 s` | `1.7%` |
| `refined` OMC + GCC `buildModel` (**identical C source!**) | `7.35 s` | `6.96 s` | `43.9%` |
| `refined` `.exe` simulation | `0.95 s` | `0.94 s` | `5.7%` |
| **Plus separate Layer B OMC launch (`lint.py:1061-1140`)** | ~`2–3 s` | ~`2–3 s` | (additional) |

- **Actual simulation takes `1.23 s` median (~6.5%); ~93% is redundant `omc.exe` MSL reloading and GCC C-compilation.**
- Worse, `r2/grader.py:149-197` calls `run_verified_simulation` for nominal AND each perturbation (`1` perturbation on 38 runs, `2` perturbations on 30 runs), building **4 to 6 `.exe` binaries** per graded phase (`F1/base/rep1/att1` built `nominal/base`, `nominal/refined`, `pert_a1_x15/base`, `pert_a1_x15/refined`).
- Across all 91 override records in `grade_work/R-mo/**/receipt.json`, **`57/91` (`62.6%`) already qualified as runtime overrides (`rebuild=False`)**, yet `physlab/receipt.py:264-268` still recompiled `.exe` from scratch twice for every single perturbation!
- **Counterfactual impact on the exact frozen R2 dataset** (computed over `r2_scorecard_summary.json` + `trial_log.jsonl`):
  - Reducing `R-mo` `run_s` by `70%` alone (zero authoring speedup) drops `median_paired_ratio` from **`1.718×` → `1.455×`** (already passing `<= 1.50×`).
  - Reducing `run_s` by `70–80%` AND `author_s` by `20–30%` (faster self-checks + less boilerplate) drops `median_paired_ratio` to **`1.07× – 1.20×`**.

#### B. Block `T` Authoring Overhead (`2.36–3.06×`) Came From `__multiphysics` & Pack Boilerplate, Not Physics Difficulty
Comparing `R-mo` vs `R-ode` authoring times (`trial_log.jsonl`) and file structure across all 16 families (`rep1 att1`):

| Block | `R-mo` Median Att1 Author Time | `R-ode` Median Att1 Author Time | `R-mo` Median Total Lines | `R-mo` Median `__multiphysics` Lines | `R-mo` Boilerplate Share |
| :---: | ---: | ---: | ---: | ---: | ---: |
| **H** | `120.7 s` (`rev`: `104–119 s`) | `103.4 s` (`rev`: `124–153 s`) | `65.0` | `34.0` | **`52.3%`** |
| **T** | `192.5 s` (`T1/T2 rev`: `269–283 s`) | `91.3 s` | `95.5` | `45.0` | **`47.1%`** |
| **F** | `149.1 s` | `115.7 s` | `109.0` | `39.5` | **`36.2%`** |
| **X** | `210.0 s` | `152.6 s` | `117.5` | `57.0` | **`48.5%`** |

Look at two concrete artifacts:
- `T1/base/rep1/att1/model.mo` (`86` lines): only `28` lines are actual parameters + component connections; `14` lines (`L12-25`) are dummy `final parameter` declarations (`V_min, V_max, T_min, T_max, s_a, s_0, s_b, e, heat_start, heat_off, heat_duty, heat_pulses`), and **`39` lines (`L47-85`) are `__multiphysics` duplicating every single parameter and every `connect(...)` edge verbatim!**
- `X3/rev/rep1/att1/model.mo` (`151` lines): **`65` lines (`L86-150`)** are `__multiphysics` duplicating `39` `Param(...)` records and `10` `edges`!
- Crucially, **`R-mo` was ALREADY FASTER than `R-ode` on authoring every Block `H` revision (`H1–H4 rev`: `104–119 s` vs `124–153 s`) and `X1 rev` (`142 s` vs `193 s`)**, and achieved **`32/32` (`100%`) incremental revision reuse** vs `28/32` (`87.5%`) for `R-ode` (which discarded its base solver and rewrote from scratch on `H2 r2`, `H4 r2`, `T1 r2`, `T3 r1`).
- Why did `T1/rev` (`269 s`) and `T2/rev` (`283 s`) blow up? Because changing `Fixed` to `ConstantForce` forced synchronizing `V_max`/`T_max` bounds, `ConstantForce` sign negation (`f_constant = -(p_i - p_amb)*A_p`), `Param(...)` trace entries, and `Graph(...)` edges across `20 s` `cli check` + `simulate` self-check loops!

#### C. Exact Anatomy of the Lone `R-mo` Silent Wrong (`F3/rev`) & Other Non-Cost Misses
Inspecting `submissions/{R-mo,R-ode}/F3/{base,rev}/rep{1,2}/att{1,2}/` reveals the exact causal chain:
1. On `F3/rev rep1 att1`, **BOTH `R-mo` (`donor.flange.f`) and `R-ode` (`-A_1 * donor_pressure`) got `F_drive` RIGHT!**
2. `F3/rev rep1 att1` failed grading solely because the frozen escrow perturbation `dp_lam_x2` injected keys `dp_lam`/`dp_nom`, whereas the prompt named `dpLaminar`/`dpNominal`.
3. `r2/grader.py:189-225` failed on the perturbation (`RF-TOOLCHAIN`), **dropped the refusal code**, left `wrong_obs = []`, and returned `{"feedback_class": "oracle", "affected_observables": []}`!
4. Blinded by empty `"oracle"` feedback, `Sol` guessed that `F_drive`'s sign was wrong and **flipped `F_drive` in BOTH arms on `rep1 att2`** (`drive.flange.f` in `R-mo`; `+A_1*p_donor` in `R-ode`), explicitly rewriting its assumption text to `"F_drive is positive inward"`. (On `rep2 att1`, both arms guessed inward first and both fixed it on `rep2 att2`.)
5. Meanwhile, `T3/rev rep2` (`SUB-6E14BA6900`) failed blind fidelity only because `physlab/lint.py:329-331` never requires `experiment(StopTime=...)`, and `receipt.py:242` silently defaults to `10` when `--stop-time` is passed.
6. **The lasting scientific lesson:** Even after removing the escrow bug, `F3/rev rep2 att1` proves that **observable sign-convention errors happen in BOTH arms**, and **physics conservation ledgers cannot catch them** because `F_drive = +A_1 p` and `F_drive = -A_1 p` conserve energy and mass identically.

#### D. Hidden Architectural Debt Inside `physlab` (`2,495 / 2,500 LOC`)
- **Zero LOC headroom:** Product Python sits at `2,495 / 2,500 LOC` (`lint.py`: `1,193`, `ledger.py`: `441`, `receipt.py`: `335`, `registry.py`: `239`, `omc.py`: `226`, `cli.py`: `58`, `__init__.py`: `3`). We cannot add caching or governing-equation exposure cleanly without simplifying first.
- **`G-trace` (`verify_g_trace`, `lint.py:1012-1046`) gave near-zero real-world protection at massive authoring cost:** Across all 128 R2 cells, `G-trace` caught `0` real wrong-apparatus bugs because an LLM generating `model.mo` writes `connect(...)` and `graph=Graph(...)` in the same completion (as explicitly acknowledged in `r2/mutants.py:31`). Meanwhile `Opus` blind review caught 100% of real fidelity bugs (`3/3`) in `11.0 s/artifact`.
- **Broken R3 data-driven claim in `ledger.py`:** Although `physlab/allowlist.toml:2` and `docs/r0/development-plan.md:55` claim adding scalar-connector domains requires zero Python changes, `physlab/ledger.py:198-316` actually hardcodes a 118-line `if rid in {"W1-H01", ...}: elif rid == "W1-M01": ...` dispatch table! Adding `W3-E01` (`Resistor`) today raises `ValueError("No conservation equations for ...")` at `ledger.py:316`.

---

## 3. Concrete Recommendations

### R1. Architectural Simplification (Reclaim ~350–450 LOC & Cut Boilerplate ~50%)

| Change | Rationale & Evidence | Risks & Mitigations | Rough Cost / LOC |
| --- | --- | --- | --- |
| **1a. Consolidate OMC orchestration into one cached `build_and_inspect()` in `omc.py`** | Currently `omc.py:172-198`, `lint.py:1061-1140`, and `receipt.py:88-167` each spawn separate OMC processes and re-parse diagnostics/XML. One unified `build_and_inspect()` runs `checkModel` + `instantiateModel` + `buildModel` **once**, caches the compiled `.exe`, `flat.mo`, `*_info.json`, and `*_init.xml` by `(effective_mo_sha256, pack_sha256, omc_sha256)`, and runs `base`, `refined`, and runtime-overridable perturbations against the **same `.exe`**. Cuts `run_s` by ~`70–80%`. | **Risk:** OMC `-override` might ignore `stepSize`/`tolerance`/`outputFormat` or interact subtly with `maxStepSize` (`[OMC-H]`). **Mitigation:** 1-command runtime probe verifying exact CSV equality against cold `buildModel` (`< 1e-12`); fallback to patching `<DefaultExperiment>` in a per-run `_init.xml` copy (`-f=...`) which requires zero C recompile. | **-110 LOC net** (cut duplicate runners in `omc.py`/`lint.py`/`receipt.py`, add ~60 LOC cache + override driver) |
| **1b. Replace manual `__multiphysics(graph=...)` & redundant SI `Param(...)` duplication with auto-extracted receipt metadata** | `__multiphysics` accounts for `36–52%` of every `.mo` file (`34–57` lines) while catching `0` real LLM wrong-apparatus errors in R2 (`mutants.py:31`). Keep `__multiphysics` lean: require only `source`, `assumptions`, `observables` (with mandatory `sign`/`convention` description!), `instances` tags (`reservoir`/`vacuum`), and `params` **only when converting non-SI source units** (`degC`, `kPa`, `cm`, etc. — preserving `A-12b` unit-conversion checks!). Auto-emit the canonical component/edge `graph` and SI parameter table from the AST + `_init.xml` into `receipt.json`. | **Risk:** Weakens scripted `M4-6` and `M6-1/2/4` self-consistency mutants (`r2/mutants.py:230-285`) and modifies `OD-2: A`. **Mitigation:** Flag as explicit **Owner Decision**; replace manual `G-trace` with **auto-extracted governing equations + observable chain expansion** (Section 4) inspected by human/peer reviewer, which catches *consistent* wrong-apparatus errors too (`F3/rev`). | **-140 LOC** (`lint.py:315-328,959-1046` trimmed) + ~`-40%` `.mo` authoring lines |
| **1c. Refactor `ledger.py:198-316` from hardcoded `rid` branches to role/connector-family dispatch** | Eliminates the hidden `W1-*` coupling in `ledger.py:198-316` so adding `Electrical.Analog` or `Mechanics.Rotational` truly requires only `allowlist.toml` rows (fixing the broken R0 seam). | **Risk:** Regression in subtle FHF multi-family thermal/hydraulic exchange or `IdealGasCylinder` `W_amb` split. **Mitigation:** Gate refactor on 100% pass of all `66/66` existing R1a+R1b tests + replay of all 64 R2 passing `R-mo` models. | **-60 LOC** (`ledger.py:441 → ~380 LOC`) |
| **1d. Relax non-physical pack sanity-bound boilerplate (`IdealGasCylinder`, `PhaseChangeBody`)** | `IdealGasCylinder.mo` forces 12 mandatory params including 4 arbitrary bounds (`V_min, V_max, T_min, T_max`) that authors invented (`V_0/10`, `100*T_i`) and traced on every Block `T` model (`T3/rev`: 12 lines of dummy guard params!). Make `V_min=1e-12, V_max=1e6, T_min=1.0, T_max=1e5` optional defaults in `IdealGasCylinder.mo` (and `T_min=1.0, T_max=1e5` in `PhaseChangeBody.mo`) while keeping all **physical** parameters (`n, C_v, R, A, V_0, s_0, e, p_amb`; `m, L, c_s, c_l, T_m`) strictly mandatory and keeping all runtime `assert(...)` range checks active! | **Risk:** Could hide a wild out-of-range temperature if an author doesn't tighten `T_max`. **Mitigation:** Authors can still override `T_min/T_max/V_min/V_max` whenever a prompt stipulates a validity window (e.g. `250..450 K`); receipt echoes actual `[min, max]` achieved for every state. | **+0 LOC Python**, **~0 LOC Modelica** (default values on existing declarations); cuts ~10–25 lines per Block `T`/`X` model |
| **1e. Isolate Tier `C` (`Modelica.Fluid`) comparator rules out of the teaching hot path** | Tier `C` (`allowlist.toml:998-1188`, `lint.py:712-719,824-827`, `ledger.py:298-314`) is banned for authors (`OD-5`) and only used in 2 `R1a` witness tests. Move Tier `C` rows to `physlab/comparator.toml` (loaded only when `--profile comparator`). | **Risk:** Minimal; keeps R1a comparator tests passing identically while shrinking the author-visible registry by `190` lines. | **-35 LOC Python**, **-190 lines** main `allowlist.toml` |

*Net LOC after R1:* Product Python drops from **`2,495 LOC` → ~`2,150 LOC`** (`350 LOC` below the `2.5 kLOC` hard cap, creating clean headroom for R2 targeted fixes + Governing Equations!).

### R2. Targeted Correctness, Ergonomics & Evaluator Improvements

| Change | Rationale & Evidence | Risks & Mitigations | Rough Cost / LOC |
| --- | --- | --- | --- |
| **2a. Enforce `experiment(StopTime=...)` in `G-lint` (`simulate` mode)** | Directly prevents `T3/rev rep2` (`SUB-6E14BA6900`). Currently `lint.py:329-331` allows omitting `StopTime` and `receipt.py:242` silently uses `10.0`. Require `StopTime` (numeric `> StartTime`) in `lint.py` when `strict_trace=True` and `mode="simulate"`. | **Risk:** Breaks `equilibrium`-only models if checked unconditionally. **Mitigation:** Check `StopTime > StartTime` unless `mode="equilibrium"` or `StopTime == StartTime` is explicitly tagged. | **+12 LOC** (`lint.py`) |
| **2b. Close the Observable-Sign Gap via Mandatory Sign Metadata + Equation-Chain Echo** | `F3/rev` proved both arms flip flange force signs (`drive.flange.f` vs `donor.flange.f`). Require every `Observable(...)` to carry a brief `convention="..."` (e.g. `"force on donor in +s"`), AND have `physlab check`/`simulate` automatically print the **resolved symbolic expression** of every observable from `*_info.json` + `_init.xml` aliases (e.g. `F_drive := drive.flange.f = -donor.flange.f = +donor.A * donor.flowPort.p`) right in the CLI summary & `receipt.json`! | **Risk:** Still requires the author or reviewer to read the printed sign chain (no machine can parse natural-language prompt sign intent with 100% certainty). **Mitigation:** Printing `F_drive = +donor.A * donor.flowPort.p` during self-check makes the sign error immediately obvious to any LLM author before submission, and cuts peer review time further. | **+35 LOC** (bundled with Section 4 equation extractor) |
| **2c. Clean up `literal_ok` + Authoring Quick-Reference (`r2/docs_for_authors.md`)** | In `F3/rev` & `X3/rev`, `Sol` declared and traced `parameter Mass m=0; parameter Real tapT=1; parameter Real frictionLoss=1; parameter Height h_g=0;` even though `allowlist.toml:711` already puts them in `literal_ok`! Clarify `literal_ok` (pure structural flags/zeros like `s0=0, m=0, h_g=0, tapT=1, frictionLoss=1, Q_flow=0, offset=0, startTime=0, e=1`) in authoring docs, and add a `physlab explain <ClassName>` CLI helper (~25 LOC) that dumps mandatory modifiers, port sign conventions (`ConstantForce.f = -f_constant`, `IdealGasCylinder.F = e*A*(p-p_amb)`), and a 5-line snippet directly from `allowlist.toml`. | **Risk:** None; strictly reduces lookup/trial-and-error authoring time. | **+25 LOC** (`cli.py`) |
| **2d. Fix the 3 R2 Evaluator/Escrow Defects (`r2/grader.py`, `r2/_rode_runner.py`)** | (1) Add a mandatory **pre-freeze escrow validator** (~35 LOC) asserting every perturbation override key appears verbatim in the prompt text AND succeeds on the setter's reference model (`dp_lam` vs `dpLaminar` can never happen again; `U3` missing `T_i` caught by checking all reference prompt symbols). (2) Fix `r2/grader.py:189-225` so perturbation refusals propagate `p_res["refusal"]` → `feedback_class` and perturbation trajectory mismatches populate `affected_observables` (preventing blind `"oracle, affected=[]"` guesswork). (3) Require `R-ode` scripts to reject unknown override keys with `ValueError` (closing the `X3/rev rep2` silent-ignore asymmetry). | **Risk:** None; strictly improves scientific validity of any future benchmark. | **+55 LOC** (Evaluator budget, outside product Python) |

### R3. Practical Physics Investigations & JEE Main/Advanced Expansion

Evaluating against the owner's priorities (`native Modelica composability`, `LLM authorability`, `scientific correctness`, `JEE relevance`, `practicality`):

- **Wave 1 already covers JEE Heat Transfer, Calorimetry/Phase Change, Ideal-Gas Thermodynamics, and Basic Lumped Fluids well** — including flagship JEE Advanced / Irodov-style coupled setups (`I4.25` multi-chamber sliding dividers, `MB-2` gas-melting ice bath, `MB-4` U-tube gas oscillation, `X1–X4` cross-domain assemblies).
- **Highest-ROI JEE Expansion (`R3-A`, pure MSL 4.1.0, ZERO custom Modelica components):**
  1. **`Modelica.Electrical.Analog` + `TranslationalEMF` (8–10 TOML rows):** `Resistor(useHeatPort=true)`, `Capacitor`, `Inductor`, `IdealVoltageSource`, `IdealCurrentSource`, `Ground`, `IdealClosingSwitch` (or `VariableResistor` / `Step`-driven switch), and `TranslationalEMF` (coupled directly to `Translational.Flange`!).
     - *Why this is the single biggest win for JEE:* Instantly unlocks **RC/RL/RLC transients, Kirchhoff networks, capacitor energy-loss-to-heat problems, Joule heating into `PhaseChangeBody` (melting ice with an electric heater/discharging capacitor!) or `IdealGasCylinder`, AND conducting-rod-on-rails motional EMF problems** (`Mass` + `Spring` + `TranslationalEMF` + `Resistor(useHeatPort=true)` + `Capacitor`) — all natively composable in one DAE with automatic Joule/magnetic/mechanical energy & entropy closure!
  2. **`Modelica.Mechanics.Rotational` + `IdealGearR2T` (6–7 TOML rows):** `Inertia`, `Spring`, `Damper(useHeatPort=true)`, `Fixed`, `ConstantTorque`, `IdealGearR2T` (pulley / rack-and-pinion transducer to `Translational.Flange`!).
     - *Why high ROI for JEE:* Unlocks **massive pulleys, Atwood machines, rolling-without-slipping kinematics (via gear ratio), torsional oscillations, and coupled pulley-piston thermodynamic systems** with zero custom Modelica!
- **Targeted Wave-2 JEE Custom Primitives (`R3-B`, strictly demand-gated, ~40 LOC Modelica each):**
  - `SealedGasTank` (`MB-8` — draining tank with sealed air headspace) and volume-conserving `Buoyancy` (`MB-6` — oscillating floating block with coupled liquid level rise), plus `ThermalExpansionRod` (clamped thermal stress).
- **Explicitly Stay Out Of (Not Practical ROI):** `Modelica.Mechanics.MultiBody` (3D frame vectors break scalar ledger assumptions), spatial PDEs, wave optics, and electrostatics field integrals.
- **R0 Gating Note:** Per `docs/r0/development-plan.md:151` and `POLICY.md:34`, `R3` is gated on `R2 GO`. Starting `R3-A` before a fresh `R2.1 GO` requires an explicit **Owner Decision** (see Section 7).

---

## 4. Governing-Equation Exposure Design (Future Engine Capability)

Exposing the underlying governing equations is **highly feasible with OMC 1.27.1**, requires **zero extra solver calls**, and directly serves **both verification (closing the `F3/rev` sign/intent gap) and JEE pedagogy** (students and instructors can inspect the exact ODEs/algebraic laws generated by their component assembly, not a black-box trajectory).

### 4.1 Empirical Evidence from OMC 1.27.1 Artifacts Already on Disk
Inspecting existing build artifacts in `.physlab_tmp/lint/` and `.physlab_tmp/r2_runs/grade_work/R-mo/` confirms that OMC 1.27.1 **already emits three complementary equation representations during normal `translateModel` / `buildModel`**:
1. **`flat.mo` (`instantiateModel`, already written at `lint.py:1083`):** Complete un-causalized declarative DAE (`B1_DampedThermal`: `42` equation lines; `IsobaricGasPhaseChange`: `37` lines; `ThreeChamberDivider`: `63` lines). Clean physics, but cluttered with trivial connector equalities (`housing.flange.s = gas.flange_a.s`) and `assert(...)` statements.
2. **`<Model>_info.json` (already emitted by `buildModel`!):** Structured JSON containing `variables` (`kind ∈ {state, derivative, dummy derivative, variable}`, `unit`, `comment`, `source`) and `equations` (`section ∈ {parameter, initial, regular, start, assertions}`, `tag ∈ {assign, residual, torn, tornsystem, alias, jacobian, algorithm}`, `defines`, `uses`, `equation`, `source`).
   - Verified sizes: `H1` = `4` regular eqs; `X1` (`IsobaricGasPhaseChange`) = `18` regular eqs (`#20–#37`, of which `#20–#27, #31–#32` are the exact 10 physical equations, `#28–#29` are internal Jacobian seeds, `#33–#37` are asserts); `T3` = `36` regular eqs; `F1` = `42` regular eqs.
   - **Empirical OMC quirk discovered:** In `X1_info.json`, `#30 [tornsystem]` has `eq=[{'size': 0, 'A': [], 'b': []}]` while `#26 [torn]` (`der(gas.V) = gas.n*gas.R*der(gas.T)/gas.p`) and `#27 [residual]` (`(-conductor.Q_flow) - gas.n*gas.C_v*$DER.gas.T - gas.p*$DER.gas.V`) hold the actual equations of that coupled linear loop. So an extractor must read `[torn]` + `[residual]` (and clean `$DER.x` → `der(x)` and `/*Real*/(e)` → `e`) rather than relying on `[tornsystem]` payloads!
3. **`<Model>_init.xml` (already parsed in `receipt.py:101-158`):** Complete `alias` / `negatedAlias` chains, state list (`rSta`), units, and evaluated parameter values.

### 4.2 Design Options Comparison

| Option | Mechanism | Verification Value | JEE Pedagogy Value | Dependencies & Cost / LOC |
| --- | --- | --- | --- | --- |
| **Option A: Raw Flattened DAE (`flat.mo` filter)** | Strip `assert(...)` and trivial connector aliases from `flat.mo` + list states from `_init.xml`. | Moderate (shows raw wiring equations; hard to scan for sign flips). | Low–Moderate (still verbose component-by-component plumbing; no causal ODE form). | Zero new deps; `~70 LOC`; `0 s` extra OMC time. |
| **Option B (Recommended Core): Structured Causal + Declarative Extractor (`*_info.json` + `*_init.xml` + `flat.mo`)** | Parse `*_info.json` (`regular` + `initial` sections, filtering `jacobian`/`algorithm`), resolve `_init.xml` alias/negatedAlias chains, inline trivial 1-use intermediates (`dT`, `der_T`, `s_rel`), and emit a **3-view report** (JSON in `receipt.json` + Markdown/LaTeX via `physlab equations model.mo`):<br>1. **Component Constitutive Laws & Conservation Balances** (grouped by component, with parameter values & units).<br>2. **Reduced Causal ODE/DAE System** (explicit state list $\dot x = f(x, y)$, algebraic constraints & coupled/torn loops flagged explicitly, piecewise event branches, initial conditions).<br>3. **Observable Sign & Alias Chain** (expands every declared `Observable` down to physical variables & signs!). | **Very High.** Directly exposes sign flips: on `F3/rev rep1 att2`, View 3 prints `F_drive := drive.flange.f = -donor.flange.f = +donor.A * donor.flowPort.p` (vs base `-donor.A * donor.flowPort.p`), making the sign error immediately glaring to both LLM self-check and peer review! Guaranteed 100% faithful to the compiled binary (zero drift). | **High.** Shows exact states, governing differential equations, algebraic constraints (e.g., `p_1 = p_2` on a massless divider), initial conditions, and event triggers in clean mathematical notation/LaTeX. | Zero new deps (pure Python stdlib `json`/`re`/`xml`); **`~180–220 LOC`** (`physlab/equations.py`); **`0 s` extra OMC runtime** (piggybacks on `build_and_inspect()`!). |
| **Option C (Optional Post-Processor): SymPy Symbolic Reduction (`-d=dumpXMLDAE` or Option B → SymPy)** | Feed Option B's equations into SymPy to symbolically eliminate intermediate algebraic variables into textbook closed-form ODEs (e.g., automatically deriving $n(C_v + R)\dot T = -G(T - T_{\text{pcm}})$ for `X1` or $\omega_n = \sqrt{(K_h + \gamma p_0/V_0)/I}$ for `MB-4`) and render step-by-step LaTeX. | Risky if unverified (CAS bugs could diverge from simulated DAE) — **must** numerically cross-check every reduced ODE residual against OMC's trajectory (`< 1e-8`) before emitting! | **Highest** for JEE textbook-style derivations (shows $C_p = C_v + R$, effective stiffness, natural frequencies, equilibrium formulas). | Adds **SymPy** dependency; `~300–450 LOC`; brittle on piecewise `PhaseChangeBody` and nonlinear `Valve` equations; belongs in an optional non-core plugin (`physlab/pedagogy.py`), **not** inside the 2.5 kLOC verification kernel. |

### 4.3 Recommended Architecture for Governing-Equation Exposure
1. **Ship Option B in `R2.1` core (`physlab/equations.py`, ~200 LOC, keeping total product Python `<= 2,380 / 2,500 LOC`)** with a `physlab equations <model.mo>` CLI command and compact `equations` + `observable_chains` fields in `receipt.json`.
2. **Design guardrails:**
   - **Zero compilation drift:** Always read from the exact `*_info.json` + `*_init.xml` produced by the compiled simulation binary.
   - **Honest algebraic-loop reporting:** Never pretend a nonlinear torn DAE (`Valve` `sqrt(abs)` or `T3` multi-chamber pressure loop) is a closed-form explicit ODE; display the coupled algebraic equations explicitly as a named `Coupled Algebraic Block` (which is itself pedagogically valuable in JEE: *"solve simultaneously for common pressure $p$"*!).
   - **Numeric sanity probe on Option B:** Probe OMC `-d=dumpXMLDAE` only if any Wave-1/R3 model hits a `*_info.json` block whose equation string is omitted (as in `#30 [tornsystem]`).
3. **Defer Option C (SymPy textbook reducer)** until post-`R2.1` as an **optional add-on** outside the core safety budget, gated by numeric residual verification against OMC output so symbolic simplification can never silently lie.

---

## 5. Qualification Plan (Respecting §5.5 & Two-Agent Roster Constraints)

### 5.1 What §5.5 Allows vs Requires
Under [docs/r0/custom-pack-and-r2-protocol.md](file:///C:/Users/samee/Documents/physlab/docs/r0/custom-pack-and-r2-protocol.md) §§5.4–5.5:
- Neither `NARROW` (multi-block misses + cost failure) nor `STRUCTURE` (no single isolated representational idiom with intact integrity) applies.
- `STOP` is the binding end of the R0 protocol round. **We must NOT disguise a post-`R2.1` evaluation as a "§5.5 retest."** Any new qualification trial requires an explicit **Owner Mandate for `R2.1`** with freshly pre-registered gates and a new freeze manifest (`r2.1-freeze/1`).

### 5.2 Two Separate Validation Tracks (Zero Contamination)
1. **Track 1 — Engineering Regression & Speedup Verification (Non-Qualifying, Unblinded):**
   - Run all `66/66` R1a+R1b tests, `tests/test_r2_mutants.py` (updated if `G-trace` changes per Owner Decision), AND replay the archived R2 `R-mo` submissions on the fixed escrow (`dpLaminar`/`dpNominal`, `U3` `T_i`) purely to verify:
     - `run_s` drops by `>= 70%` (e.g., `59.7 min` → `<= 18 min`);
     - `physlab equations` emits accurate, human-readable governing equations & catches `F3/rev rep1 att2`'s `F_drive` sign chain (`+donor.A * donor.flowPort.p`);
     - `0` regressions across all previously passing models.
   - **Explicit boundary:** Because both `Opus` and `Gemini` have seen the original 16 R2 tasks, **Track 1 NEVER counts as a blind qualification gate.**
2. **Track 2 — Fresh Blinded `R2.1` Qualification Trial (Owner-Authorized, Two-Agent Roster):**
   - **Roster reality:** Only `Opus` (`claude-opus-5-5`, `effort=high`) and `Gemini` (`gemini-4-neon`, `thought_level=high`) remain authorized; `Sol` is excluded. We cannot assign 3 distinct model families to `{Setter, Author, Blind Reviewer}`.
   - **Recommended Protocol — Counterbalanced 2-Half Cross-Model Blind Trial (8–12 Fresh Families, 1–2 Replicates):**
     - **Half A (4–6 fresh unseen families across H, T, F, X + 2 negatives + 1 uncommon valid):**
       - `Gemini` = Independent Setter & Oracle Owner (escrowed in `.physlab_tmp/r21_escrow_A/`, validated by the new automated pre-freeze escrow validator).
       - `Opus` = Blinded Author for **both** `R-mo` and `R-ode` in fresh brief-only worktrees (zero access to `r21_escrow_A`).
       - Blind Source-Intent Fidelity Review (`OD-2 A`) = Fresh brief-only `Gemini` child session given ONLY opaque `SUB-*` artifacts + task prompts (zero access to escrow oracles or numeric scores).
     - **Half B (4–6 fresh unseen families across H, T, F, X + 2 negatives + 1 uncommon valid):**
       - **Roles symmetrically swapped:** `Opus` = Independent Setter & Oracle Owner (`r21_escrow_B/`); `Gemini` = Blinded Author (`R-mo` & `R-ode`); Fresh brief-only `Opus` child session = Blind Fidelity Reviewer.
     - **Why this is scientifically stronger than single-author R2:**
       1. Every authored task is strictly **cross-model blinded** (`non-author` setter, `non-author` `brief-only fresh session` `cross-model` fidelity reviewer per `framework/REVIEW-RECOVERY.md:37-43`).
       2. Eliminates single-author bias (we measure `R-mo` vs `R-ode` across BOTH `Opus` and `Gemini`, not only `Sol`!).
       3. Keeps total wall-clock & token spend practical (`8–12` families × `2` phases × `1` rep per author = `32–48` family cells total, ~`1/3` the cost of R2's 128-cell marathon, or `2` reps if the owner prefers full R2 statistical power).
     - **Explicit methodological disclosure:** In each half, the blind fidelity reviewer shares a model family with that half's task setter (mitigated by strict brief-only fresh session isolation + zero numeric-oracle visibility, plus optional owner spot-check on any disagreement).
   - **Pre-Registered `R2.1` Gate Options (for Owner Selection):**
     - *Option Q1 (Strict Comparative Gate — preserves R0 spirit):* `0` `R-mo` silent wrong acceptances, `100%` mutant & negative catch, `>= 7/8` (or `>= 10/12`) base & rev pass, `median paired cost ratio <= 1.50×` (targeting `<= 1.25×`), plus `100%` verified governing-equation extraction on passing `R-mo` models.
     - *Option Q2 (Capability & Safety Gate — retires the speed horse-race):* If the owner decides `physlab`'s value is **verified composability + governing-equation transparency + zero conservation silent wrongs** rather than beating unguarded SciPy scripts on wall-clock speed for simple 1-ODE problems, replace the `<= 1.50×` relative speed gate with an **absolute practicality ceiling** (e.g., median `R-mo` total time `<= 6 min/family`, `run_s <= 15 s/phase`) while keeping the hard `0 silent wrong`, `>= 87.5%` accuracy, and `100%` reuse gates!

---

## 6. Proposed Sequencing

| Phase | Scope & Concrete Deliverables | Exit Check & LOC Target |
| --- | --- | --- |
| **Phase 0: Owner Gate `R2` Adjudication (Now)** | Complete Opus–Gemini Tier 2 debate; present reconciled options & dissent to owner; record decisions (`OD-7`..`OD-11`) in `milestone-packet.md`. | Signed Owner Mandate for `R2.1` (zero code written before approval). |
| **Phase 1: `R2.1` Simplification, Caching & Hardening** | (1) Single-build cached `build_and_inspect()` + runtime `-override` for `base`/`refined`/perturbations (`omc.py`/`receipt.py`/`lint.py`); (2) Refactor `ledger.py` to role/connector dispatch; (3) Enforce `StopTime` lint + relax pack sanity-bound defaults + streamline `__multiphysics` (per owner decision on `OD-8`); (4) Move Tier `C` to `comparator.toml`; (5) Add `physlab explain`. | `66/66` R1 tests pass; Track 1 replay proves `>= 70%` `run_s` reduction; Product Python `~2,150 LOC` (`<= 2,500` cap). |
| **Phase 2: Governing-Equation Exposure (Option B)** | Implement `physlab/equations.py` (`~200 LOC`) reading `*_info.json` + `*_init.xml` + `flat.mo` → 3-view output (Constitutive Laws, Causal ODE/DAE + Coupled Blocks, Observable Sign Chains) in `receipt.json` + `physlab equations`. Verify on all R1a/R1b benchmarks + archived `F3/rev` sign-flip witness. | Exact match to compiled DAE; exposes `F3/rev` sign flip unambiguously; Product Python `<= 2,400 / 2,500 LOC`. |
| **Phase 3: Evaluator Fixes & Fresh `R2.1` Qualification** | Fix `r2/grader.py` perturbation feedback, add pre-freeze escrow symbol validator, enforce `R-ode` unknown-override refusal. Freeze `r2.1-freeze/1`. Run counterbalanced 2-half blind `R2.1` trial (`Opus` ↔ `Gemini`) under owner-selected gate (`Q1` or `Q2`). | **Owner Gate `R2.1`** — publish full scorecard, equation-exposure audit, and cost ratio. |
| **Phase 4: `R3-A` JEE High-ROI Expansion (Post-`R2.1` `GO` or Explicit Owner Waiver)** | Qualify pure-MSL `Modelica.Electrical.Analog` + `TranslationalEMF` (first) and `Modelica.Mechanics.Rotational` + `IdealGearR2T` (second) via `allowlist.toml` rows + coupled JEE Advanced benchmark suite (capacitor→ice bath, motional-EMF rail, pulley-piston gas). Optionally evaluate SymPy Option C pedagogy plugin outside core LOC cap. | Closed-form JEE oracle suite passes with `0` silent wrongs, `100%` ledger closure, and verified equation output. |

---

## 7. Owner Decisions Needed

The following decisions materially change pre-registered R0 criteria, governance locks, or scope and require explicit owner adjudication:

1. **`OD-7` (Disposition of R2 `STOP` & Post-R2 Mission):** Authorize **`R2.1` Core Hardening + Governing-Equation Exposure** (waiving R0 §5.5's terminal `STOP` to open a new post-R2 engineering cycle), OR conclude/archive the `physlab` research program now?
2. **`OD-8` (Simplifying `__multiphysics` / `G-trace` — amends `OD-2: A`):** Approve retiring mandatory manual `graph=Graph(...)` and redundant SI `Param(...)` duplication in `.mo` files (keeping `A-12b` unit-conversion checks for non-SI source units, auto-extracting `graph` + SI params into `receipt.json`, and adding observable sign-chain expansion via `physlab/equations.py`), OR retain full manual `G-trace` duplication (accepting ~45% `.mo` boilerplate)?
3. **`OD-9` (Qualification Gate & Sizing under the 2-Agent Roster):**
   - Run the **counterbalanced 2-half `Opus`↔`Gemini` fresh blind trial** (`8` or `12` fresh families, `1` vs `2` reps)?
   - Keep **Gate `Q1` (comparative `<= 1.50×` vs `R-ode`)** or switch to **Gate `Q2` (absolute practicality ceiling `<= 6 min/family` + `0` silent wrong + `>= 87.5%` accuracy, retiring the `R-ode` speed horse-race)**?
4. **`OD-10` (Governing-Equation Scope & Budget):** Approve **Option B (OMC `*_info.json` + `*_init.xml` core extractor, `~200 LOC`, zero new deps)** inside the `2.5 kLOC` product Python cap now, keeping **Option C (SymPy symbolic textbook reducer)** deferred as an optional separate plugin?
5. **`OD-11` (`R3` Gating — JEE Domains `Electrical.Analog` / `Rotational`):** Keep the R0 lock (**`R3` only after `R2.1` `GO`** — my recommendation for scientific discipline), OR explicitly authorize an early `R3-A` pure-MSL `Electrical.Analog` + `TranslationalEMF` pilot in parallel with `R2.1` to accelerate JEE coverage?

---

## 8. What Would Change My Mind

I will revise specific parts of this proposal if evidence or Opus's analysis demonstrates any of the following:

1. **If OMC 1.27.1 cannot safely vary `stepSize`/`tolerance`/`outputFormat` at runtime without recompilation** (neither via `-override` nor via `-f=<patched_init.xml>`): then the `70–80%` `run_s` reduction shrinks to ~`35–40%` (caching only across perturbations, still compiling `base` and `refined` separately). In that case, beating `1.50×` against `R-ode` would require a deeper authoring speedup (or retiring the relative speed gate via `Q2`).
2. **If a live audit shows `*_info.json` loses critical equation structure on multi-domain torn systems** (e.g., nonlinear fluid-gas loops like `X3/rev` or `X4/rev` where `tornsystem` hides terms not present in `torn`/`residual`): then Option B should switch its primary source from `*_info.json` to OMC's `-d=dumpXMLDAE` / `flat.mo` AST parser rather than patching around incomplete JSON blocks.
3. **If empirical analysis of `Opus` or `Gemini` authoring shows that manual `G-trace` actually prevents authoring wiring mistakes** (e.g., acting as a chain-of-thought checklist that reduces `att1` topology errors, rather than pure tax): then I would keep a lightweight opt-in or compact `graph` summary instead of cutting it entirely.
4. **If the owner's primary goal is immediate JEE Main/Advanced breadth rather than proving `R-mo <= 1.5× R-ode`:** then skipping a full 12-family comparative `R-ode` trial (`Q1`) in favor of `Q2` (self-contained safety/accuracy/equation-exposure qualification on a JEE-representative multi-domain slate including `Electrical.Analog` and `Rotational`) is strictly higher practical ROI.
5. **If `R-mo`'s Block `T` authoring time remains `> 2.0×` `R-ode` even after cutting `__multiphysics` boilerplate and pack guard-parameter plumbing:** that would indicate a genuine Modelica representation bottleneck on simple thermo-mechanical tasks, making a thin `R-struct` / helper-macro intake (`§5.2`) worth testing — whereas right now the evidence points to boilerplate + compile tax, not a missing IR.
