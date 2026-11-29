# M-next-1 — Opus Findings: (b) Compile-Once Probe, (c) G-eq Prototype, (e) Authoring-Friction Audit

- **Participant:** `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`). These are investigation findings plus the participant's interpretation.
- **Base:** `main` @ `38be9c1`. **Zero edits to `physlab/`, `r2/`, `tests/` or the escrow.** All probes are scratch scripts under `.physlab_tmp/m_next_1/probe_{b,c,e}/`. They import `physlab.omc` / `physlab.registry` read-only and run pinned OMC 1.27.1 (SHA-256 `461af7f3…`) + MSL 4.1.0 inside the isolated sandbox.
- **Evidence classes are kept separate:** **[RT]** executable runtime evidence, **[SI]** static inspection, **[LOG]** mined R2 authoring logs, **[INT]** interpretation.

---

## (b) Compile-once feasibility

**Question.** Can one compiled OMC executable serve the base grid, the 10× refined grid, and parameter perturbations, without changing any result?

**Method.** The probe used four archived R2 `R-mo` submissions, each of which stresses a different aspect:
- `F1/base`: FHF drain with `TerminateSimulation`, and the dependent `final` parameter `Kv1 = C_d1*a1*sqrt(2*dp0/rho_w)`.
- `T1/base`: pack gas cylinder, plus `Pulse` amplitude and `T_max` that depend on `Q_in`.
- `X1/rev`: gas + phase-change + wall coupling, with events.
- `F3/rev`: hydraulic cylinders, a laminar/turbulent `if` branch, and a ramp.

Each was cold-built twice, matching today's pipeline. Results were then compared against reuse of the base executable.
Scripts: `probe_b/probe_compile_once.py`, `probe_b/probe_init_xml.py`. Reports: `probe_b/work/report*.json`.

| Test | Result | Class |
| --- | --- | --- |
| Refined grid via `-override=stepSize=…,tolerance=…` | **Rejected by OMC 1.27.1**: `override variable name not found in model: stepSize / tolerance`. The run silently used the base grid (601 vs 5,982 rows). | [RT] |
| Refined grid via a **patched copy of `<Model>_init.xml`** (`DefaultExperiment stepSize, tolerance`) passed as `-f=<copy>` + `-maxStepSize` | **Bit-identical to a cold refined build in 4/4 cases**: max \|Δ\| = 0.0 over all columns (F1 5,982 rows × 40 cols; T1 20,002 × 23; X1 30,004 × 51; F3 5,002 × 69). Cold-refined re-run self-diff = 0.0. | [RT] |
| Parameter perturbation via runtime `-override=<p>=<v>` on the base exe vs a cold rebuild with the edited source (`F1 a1=0.0027`, `T1 Q_in=675`) | **Bit-identical trajectories (max \|Δ\| = 0.0)**, and **every parameter read-back is identical**, including dependent `final` bindings (`Kv1`, `T_max`, `heatCommand.amplitude`). Both perturbations were ones the current code classified as `rebuild=True`. | [RT] |
| Zero-value override (`p_atm_fhf=0`) | Works. OMC emits the warning `You are overriding p_atm_fhf with a small value or zero.` That warning is why current code forces a rebuild for \|v\| ≤ 1e-16, so it must be whitelisted or kept on the rebuild path. | [RT] |
| Override of a structurally evaluated parameter (`m` on FHF components) | **OMC refuses**: `It is not possible to override the following quantity: m`. **The current `receipt.py` refusal regex does not match this wording** (it looks for `not found / ignored / not changeable`). Today this is masked by the rebuild path and by the read-back check (`receipt.py` asserts requested == read-back). A compile-once design **must fail closed** on this warning *and* keep the read-back assertion. | [RT] + [SI] |
| Per-launch MSL load overhead (`omc` with `loadFile` only) | 0.93–1.10 s | [RT] |
| Cold `buildModel` (uncontended, empty ccache) | 2.9–3.3 s per build | [RT] |
| Exe run times | base 0.08–0.15 s; refined 0.21–0.96 s | [RT] |
| Full `run_verified_simulation` today (profiled, uncontended) | T1 7.4 s, X1 13.0 s, T1 + perturbation 7.5 s. Breakdown: Layer-B launch about 1.2 s; 2 cold builds + runs about 6–8 s; **pure-Python ledger 0.2–3.3 s** (X1: 30k rows × 2 grids through `eval_expr`). | [RT] |
| R2 graded phases | median **4 exe builds per graded phase** (max 10), from `grade_work/R-mo/**` | [SI] |

**Interpretation [INT].**
1. **Compile-once is fully feasible and exact.** One `buildModel` per *effective source* can serve base, refined (patched `_init.xml` + `-f`) and every changeable-parameter perturbation (`-override`), bit-identical to today's results. `_override_source` source rewriting is only needed for *structural* parameters (OMC refuses them) and must be **detected, not guessed**. Detection uses `isValueChangeable` in `_init.xml` before the run, plus the refusal-warning match and the read-back assertion after it. This collapses the 37% "rebuild" share almost entirely, and lets the registry's `overridable` lists be deleted as a source of truth.
2. **Expected saving (uncontended).** Today a graded phase is about 2 × (1 + P) builds + (1 + P) Layer-B launches, roughly 25–40 s for P = 1–2 perturbations. Compile-once gives 1 build + 1 launch + (2 + 2P) exe runs, roughly 5–8 s. That is a **≈ 75–85% cut** in OMC wall time, consistent with Neon's 70–80% counterfactual (which gives a median paired ratio ≈ 1.42–1.45×). R2's absolute 52 s/phase also included parallel-trial contention and grader overhead, so I report only the relative cut as robust.
3. **The pure-Python ledger becomes the next bottleneck** on long or stiff grids (X1: 3.3 s, about 25% of the run). This is not a blocker. Note it for M-next-2 (vectorizing the ledger is out of scope while it stays stdlib-only).
4. **Layer B can share the same OMC launch** (`instantiateModel` + `buildModel` in one script), saving about 1 s per check. The `flat.mo` it writes is also View 1's input for G-eq (see (c)).
5. **Contract requirements for M-next-2:** fail closed on `It is not possible to override`; keep the per-parameter read-back assertion; whitelist (or rebuild on) the zero-value warning; key the cache on (effective source SHA, pack SHA, OMC SHA, MSL tree SHA).

---

## (c) Governing-equation exposure (G-eq): prototype and readability probe (decides dissent D-2)

**Method.** Scratch prototype `probe_c/geq_prototype.py`, about 200 lines and **not** product-quality. It compiles each archived model once (`instantiateModel` → `flat.mo`; `buildModel` → `*_info.json` + `*_init.xml`) and renders three views:
- **View 1 (declarative)** from `flat.mo`: connection sets as equal-potential groups, Σ-flow balances, per-component equations with `if` blocks kept and asserts dropped, and referenced parameters with bindings resolved through the `*_info.json` parameter section.
- **View 2 (causal)** from `*_info.json`: states with unit and MSL comment, the regular-section assignment sequence, and torn/residual loops named explicitly.
- **View 3 (observable chains)** from `*_init.xml` alias/negatedAlias + `*_info.json` defining equations.

Outputs: `probe_c/out/<case>.md` (8 cases) + `metrics.json`.

**Results [RT]:**

| Case | flat.mo lines | V1: aliases collapsed / flow balances / component eqs / if-blocks | V2: states / causal eqs / loop eqs / index-reduced `der` uses | V3 observables | Rendered lines V1 / V2 / V3 |
| --- | ---: | --- | --- | ---: | --- |
| H1 base | 34 | 5 / 2 / 5 / 0 | 1 / 4 / 0 / 0 | 2 | 21 / 10 / 6 |
| T3 rev | 190 | 18 / 8 / 25 / 0 | 4 / 32 / 13 / 3 | 7 | 61 / 41 / 16 |
| F3 rev att1 | 259 | 12 / 15 / 36 / 1 | 3 / 34 / 3 / 1 | 5 | 76 / 42 / 12 |
| F4 base | 184 | 13 / 7 / 19 / 1 | 0 / 15 / 4 / 0 | 2 | 45 / 20 / 6 |
| X1 rev | 156 | 17 / 6 / 22 / 0 | 3 / 26 / 6 / 1 | 5 | 54 / 34 / 12 |
| X3 rev | 313 | 19 / 14 / 46 / 1 | 5 / 45 / 8 / 0 | 4 | 91 / 55 / 10 |
| X4 rev | 523 | 32 / 18 / 70 / 1 | 6 / 75 / 16 / 0 | 5 | 124 / 86 / 13 |

**Verification witness: the F3/rev sign flip is exposed in one line by View 3 [RT]:**
- att1 (correct): `F_drive := donor.flange.f = +donor.f = ((-donor.flowPort.p) * donor.A)`
- att2 (silent wrong): `F_drive := drive.flange.f = −donor.f = −((-donor.flowPort.p) * donor.A)`

**Readability assessment [INT]** (Opus's own reading; Neon scores the same outputs independently in cross-review):
- **View 1 (flat.mo) is close to textbook form and is the best pedagogical view.** In X1/rev, every component reduces to its constitutive law with no further work:
  - gas: `gas.p*gas.V = gas.n*gas.R*gas.T`, `gas.n*gas.C_v*der(gas.T) = gas.heatPort.Q_flow - gas.p*der(gas.V)`, `gas.F = e*A*(p - p_amb)`;
  - phase-change body: a piecewise `T(H)` with the latent plateau;
  - Hooke spring, Fourier conductors and wall capacitance, followed by connection sets and Σ-flow node balances.
  Residual clutter is solvable, mostly in the renderer:
  - `/*Real*/(e)` casts;
  - helper equations such as `wall.der_T = der(wall.T)`;
  - FHF components such as `Pipe` in F3/F4/X3/X4, which bring 15–36 extra statements of internal bookkeeping (enthalpy flow, `semiLinear`, tapT mixing);
  - parameter displays, which should show evaluated numbers. That needs the base run's `-output` echo, which the receipt already collects.
- **View 2 (info.json) is a solver view, not a textbook view.** OMC's state selection can pick `gas.V` instead of `gas.T` (X1). Torn loops appear in residual form (13 loop equations in T3/rev), and index reduction introduces differentiated constraints (`$DER.gas.p * gas.V + …`). It is valuable for "what is actually integrated" and for honesty about algebraic loops, but it is **not** suited to JEE presentation without further reduction.
- **View 3 is the verification workhorse.** It is short (6–16 lines), exact, and directly reviewable against a problem statement.
- **D-2 resolution (Opus revises toward Neon):** the evidence supports **parsed `flat.mo` as View 1**, the declarative laws read directly from compiled truth. Hand-written law cards are unnecessary as a primary layer. At most, one-line display-only notes for FHF internals are needed, or a per-class "collapse internal bookkeeping" rule. I withdraw my Round 2 "cards as View 1" position.
- **Product implications:** View 1 + View 3 are the G-eq default (receipt + `physlab equations`), and View 2 is an opt-in `--solver` view. All three come from artifacts the compile-once build already produces, at **zero extra OMC cost**. Prototype size is about 200 scratch lines; product estimate is 200–250 LOC including a schema guard for `*_info.json` (fail closed on format drift).

---

## (e) Authoring-friction audit (mined Sol R2 `R-mo` session logs)

**Method.** `probe_e/mine_friction.py` reads Codex rollout logs (read-only) in `C:\Users\samee\.codex\sessions\2026\11\28` and `C:\Users\samee\.codex_t3_personal\sessions\2026\11\2[89]`:
- It selects sessions whose task prompt is an `Arm R-mo` authoring task and maps them to family/phase/rep/attempt via the worktree path recorded in `.physlab_tmp/r2_runs/batch_*.json`.
- It extracts every `physlab.cli check` and `run_rmo_submission` self-check call and its output.
- Coverage: **58** R-mo authoring sessions found and mapped (5 more unmapped); the remaining R2 `R-mo` attempts are not present in local logs. Output: `probe_e/out/friction.json`.

**Results [LOG]:**
- 148 self-check calls across the 58 sessions. **30 failed self-checks in 21/58 sessions (36%).** Every one was repaired before submission, which explains the zero refusals in graded receipts.
- **Failed self-checks, classified by cause:**

| Cause | Failed self-checks | Nature |
| --- | ---: | --- |
| **`A-08` false refusal on `lambda`.** Authors named the parameter `lambda` (mirroring MSL `Medium.lambda`); `registry.eval_expr` parses with Python `ast`, where `lambda` is a keyword, so it raises `SyntaxError` and the check reports "field lambda must be positive and finite". **Verified [RT]:** `eval_expr("lambda", {"lambda": 0.6})` raises SyntaxError, while `lam`/`nu` evaluate. | **12** | **Tooling bug: false refusal of valid Modelica** |
| **`B-02`/`B-06` RF-FLAT `Class PhysLab.Pack.IdealGasCylinder not found`.** `physlab.cli check --allow-pack` does not pass the pack sources to Layer B (seen in T1, T2, T3, X2 sessions; in T1/rev rep1 the author spent about 1.5 min investigating). | **4** | **Tooling bug: false refusal; hits exactly Blocks T/X** |
| **`A0-01` tokenizer rejects UTF-8 BOM** (`'\ufeff'`), written by Windows PowerShell tooling | **3** | **Tooling bug / encoding** |
| `A-12b` trace requires a numeric `value=` for numeric parameters (`trace cv/A_unit/s_a/e/y/T_i…`), plus one unknown unit string `W/(m2.K)` | **≈ 9** | **Manifest ceremony** (the `Param(...)` duplication that OD-8 removes) |
| `A-06` `parameter X(unit="…")`: attribute not admitted | **4** | **Closed-grammar ceremony** |
| `G-trace` graph mismatch | **1** | Manifest ceremony |
| **Physics / datum / initialization / T23 / node-policy / conservation catches** | **0** | — |

(Counts are per failed self-check; one failed check can carry more than one rule, so causes overlap slightly.)

**Interpretation [INT].**
1. **About 63% of in-session guard friction (19/30) came from three tooling bugs that wrongly refused valid models**: the `lambda` keyword, the CLI not loading the pack, and the BOM. All three are cheap to fix. The pack-loading bug and the `A-12b` / `Param` ceremony concentrate in pack-using Blocks T and X, which are exactly the blocks with the 1.9–2.7× authoring gap.
2. **The rest (≈ 11–14) is trace and grammar ceremony** that the OD-8 slimming, plus admitting `unit=` attributes and a broader unit vocabulary, would remove.
3. **Zero natural physics catches in-session.** This does **not** show the physics guards are useless:
   - Seeded mutants show they catch the targeted errors (6/6 tests, 7/7 groups).
   - Sol is a strong author, and in R2 the guards were never exercised by *natural* errors.
   - The deterministic kernel stays. But the evidence says R2's authoring tax came from bugs and ceremony, not from the physics guards.
4. Neon's Round 0 remark that "`G-trace` is the main tax" is confirmed only in part. The largest single source of friction was a **lint false refusal**, not ceremony.

---

## Consolidated implications for the M-next-2 contract (Opus participant position)

1. **Fix three lint/CLI false-refusal bugs first.** They are tiny, high-value and need no owner decision:
   - make the Python-keyword-safe evaluator rename identifiers before `ast` parsing;
   - make `cli --allow-pack` load the pack sources;
   - strip or accept a BOM.
2. **Compile-once runner:** one OMC launch (Layer B + build), patched `_init.xml` for refinement, `-override` for changeable parameters, fail-closed structural detection, read-back assertion, content-addressed cache.
3. **G-eq:** View 1 (parsed `flat.mo`) + View 3 (observable chains) by default; View 2 opt-in; `*_info.json` schema guard; FHF-internal collapse rule.
4. **OD-8 slimming** removes the `A-12b` / `Param` / `G-trace` ceremony seen in the logs. Coverage implications are in Neon's (d) map. Admit the `unit=` attribute and a broader unit vocabulary under A-12b's unit tracing.
5. Ledger vectorization or caching is deferred. Note it as the next performance limit.
