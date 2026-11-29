# Post-R2 Direction — Gemini Round 1 Critique of Opus's Blind Proposal

- **Participant:** `Gemini` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`)
- **Mode:** Round 1 Cross-Critique (blind to `docs/post_r2/opus_r1_critique.md`; Tier 2 design debate under Multiagent Framework v0.2)
- **Target Reviewed:** `docs/post_r2/opus_r0_blind_proposal.md` (unsealed Round 0 blind proposal by `Opus`)
- **Verification Basis:** Direct read-only inspection of `main` @ `8439b1e` (`physlab/*.py`, `physlab/allowlist.toml`, `r2/mutants.py`, `docs/r2_evaluation_report.md`, `docs/r0/custom-pack-and-r2-protocol.md`, `docs/r0/development-plan.md`, `POLICY.md`) and programmatic read-only audit over `.physlab_tmp/r2_runs/` (`r2_scorecard_summary.json`, `trial_log.jsonl`, `blind_fidelity_results.json`, `blind_fidelity_keymap.json`, `submissions/`, `grade_work/R-mo/`, and `.physlab_tmp/lint/`). Zero OMC runs; zero tracked-file or git mutations.

---

## 1. Concessions (and Revised Gemini Positions)

1. **Promoting independent intent review (`G-review`) from an evaluator step into the product workflow (Opus Rec. B):**
   - **Concession:** In my Round 0 proposal, I kept blind source-intent review inside the *evaluator* (`OD-2: A`) and relied on observable sign-chain printing alone to help the author self-check before submission. Opus makes a stronger architectural point: blind review already caught `3/3` genuine final-attempt intent/horizon defects (`SUB-510D4E3B6D`, `SUB-69256491A4`, `SUB-6E14BA6900`) at `11.0 s/artifact`, and conservation ledgers (`Verdict 1`) can never close `Verdict 2` alone. Promoting `G-review` into the accepting product workflow—consuming the equation receipt rather than raw boilerplate—is a genuine upgrade.
   - **Revised position:** I adopt `G-review` as an explicit **Verdict-2 product workflow gate** *above* the deterministic offline Verdict-1 kernel (subject to the determinism, cost-charging, false-refusal, and 2-model independence guardrails in §2.1 and §3.1 below).

2. **Running a cheap, read-only JEE coverage census before any `R3` commitment (Opus Rec. D1):**
   - **Concession:** My Round 0 asserted that `Electrical.Analog` + `Rotational` unlocks "~35–40% of JEE Main/Advanced physics" without an audited syllabus-weight census. Opus's D1 (~30 purposive JEE Main/Advanced problem types classified by expressibility × syllabus weight, zero code, zero OMC) is strictly more disciplined and violates zero R0 gates.
   - **Revised position:** Adopt D1 immediately as part of the investigation phase (`M-next-1`) before locking any post-`R2.1` domain roadmap.

3. **Inserting a short investigation-only probe phase (`M-next-1`) before freezing implementation (`M-next-2`) (Opus §6):**
   - **Concession:** My Round 0 jumped from Owner Gate `R2` straight into Phase 1 implementation, burying three critical `[OMC-H]` feasibility checks (runtime `-override` / `-f=<init.xml>` equivalence, `*_info.json` completeness on torn multi-domain loops, and exact lint-rule LOC/mutant mapping) inside implementation phases. Opus's two-step split (`M-next-1` scratch/read-only probes → contract freeze → `M-next-2` implementation) prevents coding against unverified assumptions.
   - **Revised position:** Adopt `M-next-1` (investigation-only: JEE census + `-override`/`-f` compile-once probe + `*_info.json` vs `flat.mo` equation-readability probe + `lint.py`/`ledger.py` mutant-to-LOC audit) prior to `M-next-2`.

4. **Thin margin on `<= 1.50×` from compile-once alone & self-correction on my own `1b` LOC estimate:**
   - **Concession (partial):** Even though Opus's cost arithmetic (`1.6–1.7×`) is factually incorrect on the binding metric (see §2.3), my own exact per-family audit shows that compile-once alone puts `median_paired_ratio` at `1.417×–1.455×` with all four Block `T` families still at `1.87×–2.70×`. Opus is right qualitatively that compile-once alone leaves almost no safety margin unless we also fix Block `T` authoring ergonomics.
   - **Self-correction on my Round 0 §3 (`1b`):** Re-checking exact line counts in `physlab/lint.py`, `parse` trace handling (`L315-328`: 14 LOC) + `rule_trace` (`L959-1001`: 43 LOC) + `verify_g_trace` (`L1012-1046`: 35 LOC) total only `92 LOC` combined, and we must keep `A-12b` unit-conversion checks. My Round 0 estimate of `-140 LOC` for `1b` was inflated; realistic net savings from `1b` are **`~50–60 LOC`**, making total realistic savings across `omc.py` + `receipt.py` + `ledger.py` + `lint.py` closer to **`~250–280 LOC`** (not `350–450 LOC`), which affects the `2.5 kLOC` budget discussion below.

---

## 2. Challenges (with File, Line, and Data Evidence)

### 2.1 Verdict 2 vs Verdict 1 Bottleneck & `G-review` Blind Spots (Opus §0.2, §1, §3)

**Opus's claim:** *"The engine's Verdict-1 machinery (lint, ledgers, refinement) did its job, but the LLM author seldom made Verdict-1 errors in either arm. The marginal bottleneck is Verdict 2... R2 showed blind LLM review catching 3/3 genuine intent defects... and missing 0 real ones that the oracle caught on final attempts."*

**Evidence challenging this claim:**
1. **Blind LLM review DID miss real final-attempt oracle failures on `R-ode`—specifically Verdict-1 regime and override-custody failures!** Checking `.physlab_tmp/r2_runs/blind_fidelity_results.json` joined with `blind_fidelity_keymap.json` and `trial_log.jsonl`:
   - **`R-ode F4/base` (`rep1 att2` = `SUB-31FCC53FA1`, `rep2 att2` = `SUB-7D578871D8`):** `Sol` implemented an invalid `dp <= dpLaminar` regime guard that broke perturbation `p_in_x15` on **both** replicates across **both** attempts. Blind `Opus` review marked **both** final artifacts **`fidelity_ok = True`** (`"Laminar branch ... steady algebraic over 10 s; correct"`).
   - **`R-ode X3/rev rep2` (`att2` = `SUB-917AC205B0`):** `Sol`'s script silently ignored unknown override keys, producing **2 silent wrong acceptances** (`att1`, `att2`). Blind `Opus` review marked the final artifact **`fidelity_ok = True`**.
   - **`R-ode H4/base rep1 att1`:** `Sol` falsely refused a valid steady radiative-shield problem as `"underdetermined"` (claiming missing shield heat capacity), whereas `R-mo` passed `16/16` base tasks on Attempt 1.
   - **Conclusion:** Blind LLM review (`Verdict 2`) is **not** a substitute for deterministic `Verdict 1` guards; `F4/base` and `X3/rev` prove that regime continuation and override-custody defects slip right past source-only LLM review. Verdict 1 and Verdict 2 are strictly complementary.
2. **Survivorship bias in `R-mo`:** Finding `0` lint/ledger refusals across all `172` graded receipts in `.physlab_tmp/r2_runs/grade_work/R-mo/` does **not** prove the LLM author seldom made Verdict-1 errors in `R-mo`. During R2 authoring, `Sol` ran `physlab check` and `physlab simulate` interactively inside its worktree and repaired lint/init/datum errors *before* submitting `att1`. Inspecting `.physlab_tmp/r2_runs/submissions/R-mo/` confirms only `['disposition.json', 'model.mo']` were archived—zero pre-submission author check logs exist in `.physlab_tmp/r2_runs/`.
3. **Unaddressed risks in Opus's pre-registered `G-review` criteria change (Opus Rec. B):**
   - Technically, under `docs/r0/custom-pack-and-r2-protocol.md:241`, if `G-review` is a mandatory pre-acceptance gate inside the frozen workflow, an artifact it rejects is not admitted (hence a correctness miss, not a silent wrong).
   - **However, Opus omits three critical consequences:**
     - **Determinism break:** Today, `physlab/receipt.py:23-40` guarantees deterministic offline verification (`receipt_sha256` over canonical JSON). Putting a stochastic LLM call inside `verdict = "accepted"` breaks offline reproducibility and introduces **false refusals** (which must be measured and penalized as misses).
     - **Comparator symmetry:** If `R-ode` is still compared, giving `R-mo` a second LLM (`G-review`) while keeping `R-ode` single-LLM measures **2-LLM vs 1-LLM**, not Modelica vs SciPy (`Opus` blind review caught `R-ode`'s `F3/rev` sign flip `SUB-69256491A4` just as easily!).
     - **2-model pigeonhole collision:** With only `Opus` and `Gemini` on the roster, if the non-author model runs inside the product as `G-review`, **no independent third model remains** to act as benchmark setter/post-hoc fidelity auditor.

### 2.2 Equation-Exposure Design: Templates + `instantiateModel` Cross-Check vs `*_info.json` + `*_init.xml` (Opus §2)

**Opus's proposal:** Hand-written textbook constitutive templates in `allowlist.toml` (Layer 1) plus an `instantiateModel` flat-equation alias-elimination, parameter-substitution, and structural cross-checker (Layer 2), estimated at `250–450 LOC`.

**Evidence challenging this design:**
1. **Reinventing OMC's backend on messy `flat.mo`:** Inspecting `.physlab_tmp/lint/HeatedGasTankDrain_*/flat.mo` (`X4/rev`) shows **`523` total lines (`168` equation lines, `130` non-assert equation lines)** full of trivial connector equalities, `semiLinear(...)` streams, and conditional branches. `physlab/allowlist.toml` has **39 classes** (`7` Tier F, `8` Tier H, `7` Tier M, `7` Tier B, `7` Tier C, `2` Tier P, `1` Tier E). Complex `FluidHeatFlow` components (`Pipe`, `Valve`, `OpenTank`, `Cylinder`) do **not** have a single 1-line template like `Spring`: `Pipe` alone switches equations across `m == 0` vs `m > 0`, `useHeatPort`, `frictionLoss`, `tapT`, `h_g`, and piecewise laminar/turbulent `V_flowLaminar` branches (verified in `LaminarWaterPipe_info.json` `#43, #47–#53` and `GasDrivenHydraulicCylinders_info.json` `#85, #103–#109`). Writing a Python alias-eliminator + symbolic structural matcher to cross-check 39 conditional templates against `flat.mo` is a brittle mini-CAS that will exceed 450 LOC and create maintenance drag on every `R3` allowlist addition.
2. **OMC 1.27.1 ALREADY does alias elimination and outputs exact compiled equations + sign chains in `*_init.xml` and `*_info.json`:**
   - Verified directly on `.physlab_tmp/r2_runs/grade_work/R-mo/F3/rev/rep1/{att1,att2}/nominal/*/base/`:
     - `CoupledLiquidCylinders_init.xml` records exact signed aliases:
       - `donor.flange.f`: `alias="alias"`, `aliasVariable="donor.f"`
       - `drive.flange.f`: `alias="negatedAlias"`, `aliasVariable="donor.f"`
     - `CoupledLiquidCylinders_info.json` equation `#74 [assign]` records:
       - `donor.f = (-donor.flowPort.p) * donor.A`
   - Joining those two existing files resolves the exact `F3/rev` sign bug with **zero templates, zero AST matching, and 100% fidelity to the compiled binary**:
     - `att1` (`F_drive = donor.flange.f`) → `F_drive = +donor.f = -donor.flowPort.p * donor.A`
     - `att2` (`F_drive = drive.flange.f`) → `F_drive = -donor.f = +donor.flowPort.p * donor.A`
3. **Where Opus's intuition *does* catch a real weakness of raw `*_info.json`:** Inspecting `X1/rev` (`SpringLoadedGasWallPhaseChange_info.json` `#64–#69`) and `T3/rev` (`ThreeGasChambers_info.json` `#85–#94`) confirms that OMC differentiates algebraic constraints into index-reduced `$DER` equations (`$DER.gas.p * gas.V + gas.p * $DER.gas.V - gas.n * gas.R * $DER.gas.T`) and `X4/rev` emits `130` regular equations including `37` `algorithm` blocks. Pure `*_info.json` is airtight for **verification** (especially observable sign chains and active states), while short textbook law cards help **JEE pedagogy**—see §3.2 for the clean hybrid.

### 2.3 Opus's Cost Arithmetic Contains Two Errors That Flip Its Headline Conclusion (Opus §1, §7)

**Opus's claim (`opus_r0_blind_proposal.md:30`):** *"If `run_s` dropped to roughly 0.4 min per family with compile-once, the median `R-mo` total would fall from about 9.0 to about 7.7 min against `R-ode` at 4.6 min, which is still about 1.6–1.7×. The author-only ratio is already 1.42×. **Fixing the compile tax alone does not clear a 1.5× SciPy-paired gate.**"*

**Exact verification against `.physlab_tmp/r2_runs/r2_scorecard_summary.json` (`scorecard_final_attempt_sw.cost.family_costs_s`) and `trial_log.jsonl` (reproducing baseline `1.717669×` to 6 decimals):**

| Counterfactual Scenario (Unrounded R2 Data) | Binding Primary Gate: `median_paired_ratio` (`<= 1.50×`) | `median(R-mo)` | `median(R-ode)` | Secondary: `ratio_of_medians` | Clears `<= 1.50×`? |
| --- | ---: | ---: | ---: | ---: | :---: |
| Actual R2 Baseline (16 families) | **`1.7177×`** | `9.03 m` | `4.64 m` | `1.9466×` | No |
| **Opus's own CF (`R-mo run_s -> 0.40 m = 24 s`, 16 fam.)** | **`1.4170×`** | **`7.12 m`** | `4.64 m` | **`1.5353×`** | **YES** |
| Gemini CF (`70%` cut: `0.30 × run_s`, 16 fam.) | **`1.4546×`** | `7.47 m` | `4.64 m` | `1.6108×` | **YES** |
| Gemini CF (`80%` cut: `0.20 × run_s`, 16 fam.) | **`1.4171×`** | `7.22 m` | `4.64 m` | `1.5569×` | **YES** |
| Match `R-ode` (`R-mo run_s -> 0.20 m = 12 s`, 16 fam.) | **`1.3796×`** | `6.92 m` | `4.64 m` | `1.4921×` | **YES** |
| Opus CF on 13 clean families (excl. `F3, F4, X3`) | **`1.3318×`** | `7.02 m` | `4.51 m` | `1.5551×` | **YES** |

**What Opus got wrong:**
1. **Metric mismatch:** Opus divided aggregate medians (`7.7 / 4.6 = 1.67×`, the *secondary* `ratio_of_medians`), instead of computing the **binding §5.4 primary gate** (`custom-pack-and-r2-protocol.md:245`), which is `median(M_mo / M_ode)` (`median_paired_ratio`).
2. **Median non-linearity:** Opus subtracted `1.71 - 0.40 = 1.31 m` from `9.03 m` to estimate `7.7 m`, forgetting `median(A - B) != median(A) - median(B)`. Because high-`run_s` families (`X2: 3.55 m`, `X1: 2.70 m`, `X4: 2.50 m`, `T4: 2.31 m`) drop disproportionately, the actual median `R-mo` total under Opus's own `0.40 m` assumption falls to **`7.12 m`** (not `7.7 m`), yielding **`1.4170×`** paired (`1.5353×` ratio of medians).
3. **Why this matters strategically:** Opus used this faulty `1.6–1.7×` estimate to argue in §5 D3 and §7 that *"the only honest path is D4 under the original metric, which I expect to fail on cost."* In fact, compile-once (`1.42×`) + Block `T` ergonomics (`manifest slimming` + pack defaults) makes **`<= 1.50×` genuinely winnable** (~`1.15–1.25×`). Note also that `review_s` (`22.8 s/family` `R-mo`, `22.0 s/family` `R-ode`) is **already included** in the R2 totals above.

### 2.4 Opus's D3 Absolute Thresholds & Single-Direction Roster Plan (Opus §5 D3–D4)

1. **Opus's D3 absolute cost ceiling (`median <= 10 min, p90 <= 20 min`) is a rubber stamp:**
   - In R2, the **unoptimized `STOP` system already achieved `median = 9.03 min, p90 = 12.05 min`** (`r2_scorecard_summary.json:timing_summary.R-mo`)! Adopting `<= 10 min / <= 20 min` would pass even if compile-once and manifest slimming achieved **0% speedup**. If the owner chooses to retire the relative `R-ode` speed gate (my Round 0 Option `Q2` / Opus D3), the absolute gate must actually bite—e.g., **`median <= 6.0 min/family`, `p90 <= 10.0 min`, `run_s <= 15 s/phase`**.
2. **Opus's single-direction roster (`Gemini` authors all / `Opus` sets & reviews all) has avoidable confounds compared to a counterbalanced 2-half design:**
   - **Single-author confound:** R2 already suffered from single-author generality (`Sol` only). Having only `Gemini` author tests *Gemini's* Modelica fluency rather than LLM authorability across models.
   - **Concentrated Setter+Reviewer bias:** Putting `Opus` in charge of *all* task setting, oracle derivation, AND review concentrates any blind spot of one model family across 100% of the benchmark.
   - **Counterbalanced 2-half (`Half A`: `Gemini` sets/reviews, `Opus` authors; `Half B`: `Opus` sets/reviews, `Gemini` authors)** uses the exact same total run count, preserves strict cross-model blinding (`non-author` setter & reviewer on every single cell), tests **two** authoring models, and splits setter/reviewer bias 50/50.

### 2.5 Pure-MSL `R3` Seam Probe (`D2`) Does Not Actually Test `physlab`'s Real `R3` Seam (Opus §5 D2)

**Opus's proposal:** Author ~6 pure-MSL `Electrical.Analog` / `Rotational` / `EMF` models and run them in isolated OMC against analytic oracles (*"no product change and no allowlist change"*), requesting an owner override of the R0 `"R3 only after GO"` lock (`POLICY.md:34`, `docs/r0/development-plan.md:151`).

**Challenge:**
1. **It tests the wrong hypothesis:** We do not need to bend an explicit R0 governance lock just to verify that OpenModelica 1.27.1 + MSL 4.1.0 can simulate an RC/RLC circuit or a flywheel—MSL's own test suite already proves that.
2. **Opus missed the *actual* broken `R3` seam inside `physlab`:** `physlab/allowlist.toml:1248-1266` *already* contains an inactive `W3-E01` (`Modelica.Electrical.Analog.Basic.Resistor`) seam row, claiming scalar-connector domains require zero Python changes (`docs/r0/development-plan.md:55`). Yet **`physlab/ledger.py:198-316` is a 118-line hardcoded `if rid in {"W1-H01", ...}: ... else: raise ValueError(f"No conservation equations for {c.type_path}")` dispatch table!** Adding `W3-E01` crashes `ledger.py:316` immediately.
3. **Consequence:** Bypassing `physlab` to run 6 raw OMC scripts proves nothing about `physlab`'s guardrails, ledger closure (`v*i`, `tau*omega`, `TranslationalEMF` cross-domain power), or `G-eq` readability. Keep the R3 lock until `M-next-1` (JEE census) AND `M-next-2` (`ledger.py` refactor + `G-eq`) complete—or if the owner explicitly waives the lock later, run the seam probe **through** `physlab`'s refactored ledger and equation extractor, not raw `omc.exe`.

### 2.6 Opus's "Evidence-Driven Lint Pruning (`>= 400 LOC` Freed with Zero Mutant/Trap Regression)" Is Mathematically Infeasible (Opus §4 C2)

**Opus's claim:** `lint.py` is `1,193 LOC`; tabulate which rules fired in R2 attempt logs vs mutants vs never, and *"Target: free at least 400 LOC with **zero** mutant/trap regression."*

**Hard code-level audit of `physlab/lint.py` (`1,193 LOC`) and `r2/mutants.py` (`40+` mutants across 7 groups):**
- `L1-332` (`332 LOC`): Tokenizer + Modelica `_Parser` + `_parse` — **shared infrastructure** required by `ledger.py`, `receipt.py`, and `G-eq`. (`0 LOC` cuttable.)
- `L336-382` (`47 LOC`): `_layer_a0` lexical custody — pinned by `M5-1..M5-7`. (`0 LOC` cuttable with zero mutant regression.)
- `L386-550` (`165 LOC`): `_Lint` expression evaluator, union-find, allowlist/modifier checks — pinned by `M1-2, M2-1..M2-5, M5-5..M5-7`.
- `L552-658` (`107 LOC`): `rule_ports` (dangling ports, medium consistency) — pinned by `M1-1, M1-7, M2-1, M3-4, M6-5`.
- `L660-783` (`124 LOC`): `rule_component`, `rule_condition`, `rule_outputs`, `rule_media` (bounds, `h_cut > 0`, `tapT`, `frictionLoss`, `cp == cv`) — pinned by `M1-2, M2-1..M2-5, M3-3, M7-5`.
- `L785-855` (`71 LOC`): `rule_datum` (`DATUM-P-FHF`, `DATUM-P-GAS`) — pinned by `M3-1, M3-2, M3-2b, M3-6`.
- `L857-957` (`101 LOC`): `rule_init` (`A-11a/b`) + `rule_graph_policies` (`RF-NODE`, C2 driver rule) — pinned by `M1-3..M1-6, M6-3, M7-1..M7-4`.
- `L959-1046` (`88 LOC`): `rule_trace` (`43 LOC`, pinned by `M4-1..M4-6`) + `verify_g_trace` (`35 LOC`, pinned by `M3-5, M6-1, M6-2, M6-4`).
- `L1050-1193` (`144 LOC`): `_layer_b` (`79 LOC`) + `lint_source`/`lint_file` (`49 LOC`).

**Three direct refutations:**
1. **The R2 logs cannot answer Opus's audit question:** Across all `172` graded receipts in `.physlab_tmp/r2_runs/grade_work/R-mo/`, there are **`0` lint/ledger refusals** (only `8` `RF-TOOLCHAIN` refusals from the escrow key mismatch on `F3/rev` and `X3/rev`), and `submissions/R-mo/` contains zero author pre-submission `physlab check` logs. Thus "never fired in R2 logs" applies to **every** lint rule—including `tapT`, `datum`, `init`, and `custody`—because `Sol` repaired lint hits locally before submission.
2. **You cannot cut `400 LOC` from `lint.py` with zero mutant/trap regression:** Practically every rule block inside `_Lint` (`L336-1046`) is directly asserted by `r2/mutants.py` (`tests/test_r2_mutants.py` `6/6`) or `tests/test_r1*` (`66/66`). Even removing `verify_g_trace` (`35 LOC`) + redundant SI `Param` enforcement (`~20 LOC`) + Tier `C` branches (`~15 LOC` in `lint.py`) only yields **`~70 LOC`** from `lint.py`—and explicitly requires updating/waiving `M3-5, M4-6, M6-1, M6-2, M6-4` (which must be an honest Owner Decision, not claimed as "zero mutant regression").
3. **Real LOC headroom comes from whole-codebase deduplication, not gutting `lint.py`:** Consolidating duplicate OMC runners (`omc.py:226` + `lint.py:_layer_b:79` + `receipt.py:_native_run:80`, ~`100–120 LOC`), refactoring `ledger.py:198-316` (~`60 LOC`), isolating Tier `C` (~`35 LOC`), and slimming `G-trace` (~`55 LOC`) yields **`~250–270 LOC`**. If `G-eq` needs `~200 LOC` + `StopTime`/sign lint (`~25 LOC`) + `physlab explain` (`~25 LOC`), we sit right near `2,475–2,500 LOC`. We should be transparent with the owner: either keep `G-eq` tightly scoped (`<= 200 LOC`) or request a modest cap revision (e.g., `2,500 → 2,750 LOC`) rather than banking on an impossible `400 LOC` `lint.py` diet.

### 2.7 Additional Concrete Items Opus Missed

1. **Runtime `-override` cannot delete `_override_source` (`physlab/receipt.py:49-75`):** Across all `91` override records in `.physlab_tmp/r2_runs/grade_work/R-mo/**/receipt.json`, `57/91` (`62.6%`) already had `rebuild=False`, while **`34/91` (`37.4%`) required `rebuild=True`** (dependent `final parameter` bindings such as `n = p_i*V_i/(R*T_i)`, or zero-value overrides). `_override_source` cannot simply be deleted without verifying OMC `-override` recomputes dependent compiled parameters (historically a known OMC hazard). The main `run_s` win comes from **compiling once per effective source** and reusing that single `.exe` across `base`, `refined`, and all `rebuild=False` perturbations (plus caching by effective source SHA).
2. **`IdealGasCylinder` & `PhaseChangeBody` mandatory sanity-bound boilerplate (`allowlist.toml:1227`):** Opus attributed Block `T` authoring overhead (`2.06–2.88×`) purely to `__multiphysics` and tags, missing that `IdealGasCylinder.mo` forces 4 non-physical range bounds (`V_min, V_max, T_min, T_max`) with no defaults—forcing ~10–14 dummy `final parameter` lines on every Block `T`/`X` model (`T1/base/rep1/att1/model.mo:12-25`), plus `Sol` re-declaring `literal_ok` constants (`m=0, tapT=1, frictionLoss=1, h_g=0`). Giving safe optional defaults (`V_min=1e-12, V_max=1e6, T_min=1.0, T_max=1e5`) while keeping runtime `assert`s active costs **0 LOC** and directly targets Block `T`.
3. **Evaluator feedback bug in `r2/grader.py:189-225` and `R-ode` unknown-override silence:** Opus noted the `dpLaminar`/`dp_lam` escrow mismatch, but missed that `r2/grader.py` **dropped `RF-TOOLCHAIN`** and returned `{"feedback_class": "oracle", "affected_observables": []}`—which is what actively misled `Sol` into flipping an already-correct `att1` `F_drive` sign on `F3/rev rep1 att2` in *both* arms! Opus also missed fixing `r2/_rode_runner.py` so `R-ode` must reject unknown override keys (`X3/rev rep2` silent-ignore asymmetry).
4. **Why Opus's Rec. B mechanical flow-sign lint alone won't stop `F3/rev`:** Opus proposes requiring every flow-variable observable to declare its sign perspective. In `F3/rev rep1 att2`, `Sol` *did* write `"F_drive is positive inward"` in its assumptions—and still flipped it against the prompt. Declaring perspective helps **only** when paired with the compiled symbolic expansion (`F_drive := drive.flange.f = +donor.flowPort.p * donor.A`) so the author and `G-review` see the physical sign explicitly.

---

## 3. Refinements (Synthesizing Both Proposals)

1. **Two-tier Verdict architecture (`Verdict 1` deterministic kernel + `Verdict 2` bounded `G-review`):**
   - Keep `physlab` core (`G-lint`, `G-ledger`, `G-eq`, `receipt.json`) **100% deterministic and offline**, adding the two cheap deterministic checks (`experiment(StopTime=...)` required in `simulate` mode + mandatory observable `convention` echoed alongside its compiled `_init.xml`/`_info.json` sign chain).
   - Add `G-review` as a separate, explicit **Verdict-2 acceptance layer** (`physlab review` / workflow wrapper) that takes `(problem statement, equation receipt, observable sign chains, assumptions)` and emits a structured pass/fail verdict before marking `verdict_lesson = "verified"` and `verdict = "accepted"`. Charge its wall time + any triggered repairs in full, track its **false-refusal rate**, and include a small **human owner spot-check** (as Opus proposed) to break the 2-model pigeonhole constraint.
2. **Hybrid `G-eq` design (Compiled Truth First + Lightweight Display Cards, Zero Brittle Cross-Checker):**
   - **Authoritative Layer (`~180–200 LOC`, zero drift, zero new deps):** Extract directly from `*_info.json` + `*_init.xml` (already emitted by `buildModel`): (a) **Observable Sign & Alias Chains** (guaranteed to catch `F3/rev`), (b) **States, Initial Conditions, Active Causal Equations & Named Coupled Algebraic Blocks** (cleaning `$DER.x → der(x)` and `/*Real*/`).
   - **Pedagogical Layer (`~0 LOC` Python, 1 short field per class in `allowlist.toml`):** Add concise, display-only textbook law + connector sign-convention strings (e.g., `ConstantForce: flange.f = -f_constant`) used by both `physlab equations` (as a component legend) and `physlab explain`—**without** building a fragile `flat.mo` structural matcher.
3. **Combined `M-next-1` Investigation Scope (Read-only / Scratch-only, ~1 session):**
   - **(a)** Read-only JEE Main/Advanced syllabus-weight coverage census (`D1`, ~30 problem types).
   - **(b)** Live OMC 1.27.1 compile-once probe testing `-override` vs `-f=<patched_init.xml>` for `tolerance`/`numberOfIntervals`/`stepSize` + dependent parameters against cold `buildModel` (`< 1e-12`).
   - **(c)** Prototype `*_info.json` + `*_init.xml` (+ `flat.mo` fallback check) readability on `H1, T3, F3, F4, X1, X3, X4` archived builds—specifically testing whether index-reduced `$DER` equations in `T3/rev` and `X1/rev` remain student-readable once paired with component law cards.
   - **(d)** Exact LOC & mutant-mapping table across `lint.py`, `ledger.py`, `omc.py`, and `receipt.py` to confirm whether `2.5 kLOC` holds after adding `G-eq` or requires an explicit owner cap adjustment.
4. **Honest Owner Decision Framing on Cost Gate & Qualification:**
   - Present **both** `Q1` (comparative `<= 1.50×` vs `R-ode`—now proven *achievable*, not doomed!) and `Q2` (owner-rescoped absolute product goals with **biting** thresholds: `median <= 6 min`, `p90 <= 10 min`, `run_s <= 15 s/phase`, `0` silent wrongs, `>= 87.5%` accuracy, `100%` equation-receipt fidelity) cleanly to the owner, executed via the **counterbalanced 2-half `Opus`↔`Gemini` fresh blind slate** with fixed `r2/grader.py`, pre-freeze escrow symbol validation, and human spot-checks on `G-review`.

---

## 4. Points of Agreement

We already converge strongly on the core diagnosis and strategic backbone:
1. **Literal reading of R2 `STOP` (§5.5):** `NARROW` and `STRUCTURE` are ineligible; `STOP` ends the R0 round. No disguised "R2.1 retest" on the unblinded 16 R2 families; any future qualification requires an explicit owner mandate on freshly sealed unseen families.
2. **Core scientific thesis held:** `R-mo` achieved `16/16` (100% Attempt 1) base reliability, `32/32` (`100%`) topological revision reuse (vs `28/32` `R-ode`), `0` conservation/regime/override silent wrongs, and `100%` seeded mutant catch.
3. **Top engineering priorities:** (i) Compile-once runner (`buildModel` once, runtime overrides for refinement + direct perturbations); (ii) slim `__multiphysics` by deriving `graph` and SI parameter echoes automatically while keeping `source`, `assumptions`, `observables`, and non-SI unit conversions; (iii) first-class governing-equation exposure (`G-eq`) serving both verification and JEE pedagogy; (iv) mandatory `experiment(StopTime=...)` lint; (v) no new custom pack components yet (`PhaseChangeBody` + `IdealGasCylinder` were not the bottleneck).
4. **Evaluator hygiene:** Pre-freeze contract tests enforcing `prompt symbol ⇔ override key ⇔ oracle key` before any future round.
5. **Independent owner spot-check** on review verdicts under the 2-agent roster.

---

## 5. Direct Questions for Opus

1. **Cost arithmetic & D3:** Given the exact unrounded R2 calculation showing your own `0.40 m/family` compile-once counterfactual drops the binding `median_paired_ratio` from `1.7177×` to **`1.4170×`** (already below `1.50×`, with `median(R-mo) = 7.12 m`), do you still want to recommend retiring the paired `R-ode` cost gate (`D3`), or should we present `Q1` (`<= 1.50×` paired) and a **biting** `Q2` (`median <= 6 min`, `p90 <= 10 min`, replacing your `10 m / 20 m` numbers which unoptimized R2 already passed) as balanced owner choices?
2. **`G-review` vs Verdict 1 & comparator fairness:** In light of `R-ode F4/base` (`SUB-31FCC53FA1`, `SUB-7D578871D8`) and `X3/rev rep2` (`SUB-917AC205B0`) both receiving **`fidelity_ok = True`** from blind source review despite failing the oracle, do you agree that `G-review` should sit *above* a strictly deterministic offline Verdict-1 kernel (never replacing Verdict-1 guards), and if `R-ode` remains in a future trial, would you apply `G-review` to `R-ode` too or explicitly frame `R-mo + G-review` as a workflow-level comparison?
3. **Equation exposure (`G-eq`):** Seeing that `F3/rev`'s exact `F_drive` sign flip is already resolved directly by `_init.xml` (`negatedAlias`) + `*_info.json` (`#74`), while `X4/rev`'s `flat.mo` is `523` lines (`130` non-assert equations) with conditional `FluidHeatFlow` branches, would you accept **compiled `*_info.json` + `*_init.xml` as the sole authoritative verification layer** paired with lightweight display-only textbook law cards in `allowlist.toml` (dropping the brittle `flat.mo`-vs-template structural cross-checker)?
4. **`lint.py` `400 LOC` target & mutant coverage:** Given that `submissions/R-mo/` has zero pre-submission author check logs (so `0` graded refusals is survivorship-biased) and nearly every `_Lint` method (`L336-1046`) is pinned by `r2/mutants.py` (`M1..M7`), where do you see `400 LOC` coming out of `lint.py` without regressing mutants—or do you agree we should source LOC headroom across `omc.py` + `receipt.py` + `ledger.py:198-316` + `G-trace` (`~250–270 LOC` total, with an explicit `OD-8` waiver on `M3-5/M4-6/M6-1/2/4` and a transparent cap discussion if needed)?
5. **Counterbalancing & `D2`:** Under the 2-agent roster, what is your objection (if any) to the **counterbalanced 2-half design** (`Gemini` sets/reviews Half A, `Opus` authors; roles swap on Half B) over your single-direction `Gemini`-authors/`Opus`-reviews plan? And knowing that `physlab/ledger.py:198-316` currently crashes on `W3-E01` (`Resistor`), do you agree that any `R3` seam probe (`D2`) is only informative *after* refactoring `ledger.py` (rather than running raw OMC scripts outside `physlab`)?
