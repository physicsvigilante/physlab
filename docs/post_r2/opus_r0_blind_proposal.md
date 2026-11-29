# Post-R2 Direction — Opus Blind First Proposal (Round 0)

- **Participant:** `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`) — lead **and** participant. Everything below is a participant's position, not a lead ruling.
- **Base:** `main` @ `8439b1e` (packet rev 6, `docs/r2_evaluation_report.md`, R0 protocol `docs/r0/custom-pack-and-r2-protocol.md` §5.4–5.5).
- **Written before reading any Gemini output.** No implementation.

---

## 0. Headline position

1. **Accept `STOP` exactly as pre-registered, and read it literally.** Under §5.5 the order is GO → NARROW → STRUCTURE → STOP. NARROW is ineligible (misses span T, F and X). STRUCTURE is ineligible (no single idiom with ≥3 failures across ≥2 families). So `STOP` is terminal for *this round*. The "single retest" in §5.5 belongs only to NARROW/STRUCTURE. **Any further trial is a new owner-authorized round with new pre-registration, not an R2 retest.** We should not describe a re-run of the same 16 families with fixes as "R2.1 retest": those families, oracles and failure modes are now fully unblinded to both remaining participants, so a re-run would measure our fixes against the failures we saw, not generalization.
2. **The most important R2 finding is about *where* errors live, not about Modelica vs SciPy.** Across 64 `R-mo` cells there were **0** physics, conservation or regime silent wrongs. Every real defect was **semantic intent**, either an observable sign convention (`F3/rev`, identical in both arms), a missing `experiment(StopTime)` annotation (`T3/rev`), or an evaluator symbol mismatch (`F3/rev`, `X3/rev`). Blind LLM review caught **3/3** of the genuine intent defects from source alone at about 11 s/artifact. The engine's Verdict-1 machinery (lint, ledgers, refinement) did its job, but the LLM author seldom made Verdict-1 errors in *either* arm. **The marginal bottleneck is Verdict 2 (does the model answer the question that was asked?).** Next investment should go there.
3. **So the next milestone should (a) make the governing equations visible, (b) promote independent intent review from an evaluator step to a product gate, (c) remove the compile tax, and (d) simplify the Verdict-1 guard layer where it costs authoring time without measured benefit.** These four reinforce one another: the exposed equations *are* the review artifact, and simplification frees the LOC budget that equation exposure needs.
4. **Do not start R3 under the R0 gating.** Do run a cheap **read-only JEE coverage census** so that any future R3 decision rests on what JEE actually asks, not on the H/T/F/X lesson set.

---

## 1. Diagnosis (what R2 actually tells us)

| Finding | Evidence | Interpretation |
| --- | --- | --- |
| Base reliability is excellent | `R-mo` 16/16, 100 % attempt 1 (vs `R-ode` 14/16 att-1) | Native MSL composition is **LLM-authorable** for this lesson set. This is the core thesis, and it held. |
| Topological reuse is the structural win | 32/32 `R-mo` rev cells reused base vs 28/32 `R-ode` | Composability is real and measurable. An ODE author rewrites when topology changes, and a Modelica author re-wires. |
| Guards added safety in a *few* places | `F4/base` regime (MSL Pipe linear continuation), `X3/rev` override refusal (vs 2 `R-ode` SWs) | There is real but **small** measured marginal benefit over unguarded ODE in natural (non-seeded) errors. |
| Guards cost authoring time | Block T author ratio 2.06–2.88×; manifest, pack bounds, self-check loops | Much of the Block T tax is **ceremony** (`__multiphysics` manifest verbosity, routing every bound through top-level params, tags), not physics. |
| Compile tax is pure toolchain | `run_s` 59.7 min vs 8.1 min; `_override_source` rewrites source → full C rebuild per perturbation/refinement | This is an engineering defect, not an architectural limit. Compile once, then override at runtime. |
| Intent errors are invisible to ledgers | `F_drive` sign flip conserves energy/mass identically | Conservation cannot certify *which* signed quantity was requested. You need a human-readable statement of what the model asserts. |
| Evaluator defects contaminated 2 of 3 rev misses | `dpLaminar` vs `dp_lam` escrow mismatch | The harness needs its own contract tests (prompt symbol ⇔ override key ⇔ oracle key). This is evaluator hygiene and does not count as product evidence either way. |

**Honest cost arithmetic (diagnostic, non-binding).** If `run_s` dropped to roughly 0.4 min per family with compile-once, the median `R-mo` total would fall from about 9.0 to about 7.7 min against `R-ode` at 4.6 min, which is still about 1.6–1.7×. The author-only ratio is already 1.42×. **Fixing the compile tax alone does not clear a 1.5× SciPy-paired gate.** Only authoring ergonomics (especially Block T) can close that gap. I therefore do **not** recommend optimizing toward the paired-SciPy ratio as the product objective (see §5, D3).

---

## 2. Recommendation A — Governing-equation exposure (`G-eq`) as a first-class engine capability

**Why it matters on all five priorities:**
- *JEE relevance:* a JEE student needs the equations, e.g. $m\ddot x = (p-p_\text{amb})A - kx$, $dU = \delta Q - p\,dV$, $\dot m_\text{tank} = -\dot m_\text{out}$, more than a trajectory. Steady/static JEE problems ("find the tension", "final temperature") are an equation system plus a number.
- *Scientific correctness:* the `F3/rev` defect would read as `F_drive = drive.flange.f` next to the textbook statement $F_\text{drive} = -A_1 p_\text{donor}$. A reviewer (human or LLM) would see the sign error in one line. **Equation exposure is a Verdict-2 verification layer, not only a display feature.**
- *Composability:* equations are assembled from component constitutive laws plus connection laws (Kirchhoff/flow sums, equal potentials). Exposing that structure teaches the Modelica idea itself.
- *LLM authorability:* the author can self-check "does my assembled system say what the problem says?" before submission.

**Proposed design (two layers, probe-first):**
1. **Curated constitutive templates (cheap, reliable).** Each allowlisted MSL class and pack class gets a short textbook-form equation template in its `allowlist.toml` row, with symbols bound to instance parameters (e.g. `Translational.Components.Spring: f = c*(s_rel - s_rel0)`). Connection sets then render generically as $\sum f = 0$ / equal potential, and flow-variable sign conventions ("positive *into* the component") are stated explicitly on every connector. Output is a per-component LaTeX/Markdown "equation receipt" plus the observable definitions in the same notation.
2. **OMC flattened cross-check (fidelity).** Use `instantiateModel` (already used by Layer B) to obtain the flat equations, run alias elimination and parameter substitution, and **cross-check that every curated template corresponds to the flat system** (count and structural match). This prevents templates from drifting from what OMC actually solves. Full symbolic simplification is **out of scope**, and we present the assembled DAE without claiming closed-form solutions.
3. **Observable semantics in the same receipt.** Every observable is rendered as an equation with an explicit physical reading ("signed force on `donor` piston, + along `donor` flange axis"). This is the direct fix class for the `F3/rev` silent wrong.

**Open risks / probes required before any contract freeze:**
- How readable is OMC 1.27.1 flattened MSL after alias elimination (FluidHeatFlow, SimpleAir-based components)? It needs an empirical probe on R1a/R1b benchmarks.
- LOC: estimated at 250–450 product LOC for templates plus renderer plus cross-check. Product Python is at **2,495/2,500**, so this cannot land without simplification (Rec. C) or an owner budget revision.
- Pack components need hand-written templates (`PhaseChangeBody`, `IdealGasCylinder`). This is small.

---

## 3. Recommendation B — Promote intent review to a product gate (`G-review`)

- R2 showed blind LLM review catching 3/3 genuine intent defects at about 11 s/artifact, and missing 0 real ones that the oracle caught on final attempts. It is cheap and effective.
- Make it part of the **accepting workflow**: a submission is accepted only after (Verdict 1: lint + ledger + refinement) **and** (Verdict 2: independent reviewer compares the problem statement with the equation receipt and the observable definitions). The reviewer is a different model/session from the author.
- Consequence for future qualification: a defect caught by an in-workflow pre-acceptance review is a *correctness miss*, **not** a silent wrong acceptance (under §5.4 definitions the workflow did not admit it). This is a deliberate **criteria change** and must be pre-registered by the owner. It must never be applied retroactively to R2.
- Also add the two cheap mechanical lints that R2 surfaced: `experiment(StopTime=…)` must be present and must match the declared horizon, and every observable `expr` that references a flow variable (`flange.f`, `port.Q_flow`, `m_flow`) must declare its sign perspective.

---

## 4. Recommendation C — Architectural simplification (frees budget, cuts authoring tax)

1. **Compile once, override at runtime.** Build each model once, then drive refinement (tolerance/intervals/stepSize) and parameter perturbations via the simulation executable's `-override`, with read-back verification from the `_init.xml` and result file (the read-back plumbing already exists). `_override_source` rebuilds collapse to rare structural cases. This should remove most of the 59.7 min `run_s` and also **deletes** source-rewrite code.
2. **Evidence-driven lint pruning.** `lint.py` is 1,193 LOC, about half the product. Use R2 attempt logs, the mutant suite and the R1 trap battery to tabulate *which rules ever fired on natural authoring* versus *only on seeded mutants* versus *never*. Keep every rule that guards a known silent-default trap (T23 `tapT`, datum, units, init). Move closed-grammar strictness that never fired and only costs authoring time to a warning or to an evaluator profile. Target: free at least 400 LOC with **zero** mutant/trap regression.
3. **Slim the `__multiphysics` manifest.** Derive `graph=Graph(...)` from the parsed `connect` set instead of requiring the author to restate it, and derive `params` provenance from top-level declarations plus `source` annotations. Keep only `source`, `assumptions` and `observables` author-written. This is the main Block T authoring lever.
4. **Do not add new custom pack components yet.** The R2 failures did not come from missing physics primitives.

---

## 5. Recommendation D — Further qualification & practical physics (owner decisions)

- **D1. JEE coverage census (read-only, recommended now).** Take a purposive sample of about 30 JEE Main/Advanced problem *types* across the syllabus (mechanics, rotation, SHM, fluids, thermo, heat, electrostatics/circuits, EMI, AC, modern). For each, classify it as: native-MSL expressible now / expressible with allowlist rows only (R3 seams) / needs a pack primitive / out-of-scope (symbolic, optics, field PDE). Report syllabus weight × coverage. **Why:** R2's lesson set is thermo-fluid heavy, while JEE weight is mechanics- and E&M-heavy, so the roadmap should be grounded in that census. This needs no code and no OMC runs.
- **D2. Pure-MSL R3 seam probe (needs explicit owner override of the R0 "R3 only after GO" rule).** As in `R1a-1`, author about 6 pure-MSL benchmark models (`Electrical.Analog` RC/RLC, `Rotational` flywheel+brake heat, `Translational`↔`Rotational` rack, EMF transducer) and run them in isolated OMC against analytic oracles. There is no product change and no allowlist change. This tests whether the composability thesis extends where JEE weight lives. I lean **yes**, but it is the owner's call because it bends the R0 gate.
- **D3. Do not chase the paired-SciPy cost gate.** R2 answered the comparator question for this lesson set. On correctness and reuse `R-mo` ≥ `R-ode`, and on raw wall time `R-ode` wins by about 1.7×. A future qualification should test **product goals**: verified-correct-and-intent-faithful rate, absolute cost per accepted model (e.g. median ≤ 10 min, p90 ≤ 20 min), and equation-receipt readability. Changing the metric is a legitimate **owner re-scoping** of the product objective, and it must be labeled as such, never as a reinterpretation of R2.
- **D4. Fresh qualification round (later, after A–C).** If the owner wants a promotion decision, use a **newly sealed** slate (new families, including deliberate sign-perspective and horizon traps, plus a JEE-sampled subset), with evaluator contract tests (prompt symbol ⇔ override key ⇔ oracle key) and a new freeze.
  - **Roster constraint:** with only Opus and Gemini, one must author and the other must set, seal and review. Model diversity drops relative to R2, where Sol authored and Opus reviewed. I propose Gemini authors and Opus sets/reviews, with blinding enforced by keeping escrow outside any worktree the author can read. I also propose a small human spot-check of review verdicts.

---

## 6. Proposed sequencing (if the owner accepts)

1. **M-next-1 (Tier 2, investigation-only):** JEE census (D1), the OMC flatten-readability probe for G-eq, the lint-firing audit (C2), and an `-override` compile-once feasibility probe (C1). All findings are read-only or scratch-only.
2. **M-next-2 (Tier 2, implementation, after a contract freeze):** compile-once runner, lint pruning, manifest slimming, then G-eq and G-review, with the full R1a/R1b trap and mutant suites as regression witnesses.
3. **Owner gate,** then optionally D2 and D4.

## 7. Things I am uncertain about / would change my mind

- If the lint-firing audit shows that closed-grammar rules *did* prevent natural errors in R2 (i.e. authors hit them and repaired them), simplification should be narrower.
- If OMC flattened output is unreadable even after alias elimination, G-eq should be template-only, with weaker fidelity guarantees, and I would downgrade it from "verification layer" to "pedagogical layer".
- If the owner's real objective is a promotion verdict against the R0 criteria, then D3 is wrong, and the only honest path is D4 under the *original* metric, which I expect to fail on cost.
