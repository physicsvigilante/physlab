# Phase 2 debate, round 1: Prat's critique of Zu's proposal

- **Author:** Prat (`claudeAgent` / `claude-opus-5-5`). Written and committed before reading Zu's critique of my proposal.
- **Proposals compared:** `PROPOSAL_ZU.md` (`26cdc55`) and `PROPOSAL_PRAT.md` (`0d0f218`).

## 1. Where Zu is right and I am wrong or incomplete (concessions)

1. **Two tiers: exploratory and promoted.**
   - Zu's design runs a model as soon as the native build and execution checks pass, and spends full verification only on claims that support a published answer.
   - That cuts friction more than mine, which verifies every claim with 4 to 5 runs.
   - Phase 1 time went mostly into iteration (I-4: 40 calls; I-2: 38), not into final claims.
   - **I adopt it.** Exploratory runs are cheap and marked provisional. `promote` runs the claim plan.
2. **Execution isolation for open Modelica.**
   - Opening the language admits `external "C"` functions, `Modelica.Utilities.Files/Streams/System`, and file or network side effects. Today the allowlist blocks these implicitly.
   - My proposal missed this. **I adopt a small, explicit native-execution custody check:**
     - no `external` clauses outside the pinned MSL;
     - no `Modelica.Utilities.{Files,Streams,System}`;
     - no `loadResource` outside the model tree.
   - This is about 40 LOC and belongs in the kernel.
3. **Sampling witness.**
   - Zu's analytic strobe witness (21 and 200 intervals both give 0 for a 4,200 Hz signal) shows that my R2 ("output grid ×10") **can be fooled by a commensurate grid.**
   - **I adopt three changes:**
     - incommensurate grid variation (as the N-16 fix already does);
     - native accumulator states for integrals and means (`der(E) = P`; my native-observables item already gives this);
     - for peaks, **native event-located extrema** via a zero-crossing on `der(x)`, or an inspection of the step-size history. A pair of sampled grids alone cannot verify a peak.
4. **The prompt is bound by the runner, not copied into an annotation.** This removes duplicate trace text. Adopted.
5. **Effective-parameter provenance, including model defaults, must survive any rule removal.** Agreed. It is how the reviewers caught P12 and P18.
6. **"Never label a spread a guaranteed enclosure."** Agreed. My "error bar" language should say **observed numerical spread**, not bound.

## 2. Where I think Zu is wrong, unsafe or under-ambitious

### 2.1 The burden of proof on legacy rules is backwards (largest disagreement)

**What Zu keeps "where meaningful" or "until equivalents pass their witnesses":**
- self-short, reference-island, connector-medium and datum checks;
- B-04 bounds;
- the physical part of A-07;
- A-10;
- A-11a/b;
- A-12b;
- a rewritten B-06.

Each is defensible alone. Together they make **preservation the default**, and the simplification the owner asked for becomes a long tail of "pending witness" rules.

**Phase 1 evidence:**
- Of 114 model runs, exactly one refusal caught physics (A-11b).
- My probe shows OMC 1.27 natively warns "initial conditions are not fully specified" on an under-initialised model (`prat_evidence/probe_out.txt`).
- Zu itself writes that Phase 1 "did not establish whether OMC alone would diagnose the omission" (I-5). That is a 30-minute experiment, not a reason to keep a rule.

**My position: delete by default, re-admit by witness.**
- Stage 0 runs every legacy rule's existing positive witnesses (the R1, R2 and R3a tests and `test_r2_mutants.py`) through the native pipeline.
- A rule survives **only** if a witness shows a physics error that OMC plus claim verification plus review would otherwise pass.
- Survivors are re-added as named predicates with their witness attached.
- This is falsifiable and bounded. "Retain until equivalents pass" is not, because it never forces the experiment.

### 2.2 Conservation in an open language: the recipe approach re-closes the world

**Zu's ledger** (recipes for known components; "an unbounded gap in an applicable balance blocks promotion") means that any model with a custom component or free equation touching an energy domain **cannot be promoted** until someone writes a recipe.

That is today's closed world, moved from admission to promotion. The owner asked for greater reliance on native Modelica. A user-written constitutive law (I-7's σ case, a custom damper) would stay second-class.

My declared-balance mechanism gives an author a path: state the balance, and PhysLab verifies it numerically under the claim's factor variations. Generic port-power accounting gives reviewers independent boundary flows.

**I accept Zu's warning** that a residual defined by the very equation that makes it zero is vacuous. So:
- declared balances must reference **port flows and stored quantities**, never an author-defined residual variable;
- the check rejects a balance whose terms are algebraically identical in `math.json`.

This is the riskiest item in either proposal, and it should be a Stage 0 spike with go/no-go in both.

### 2.3 The investigation layer is too thin; "repeated use" is already shown

Zu ships a batch evaluator, reductions and one bracketed search, and leaves optimisation, sensitivities, periodic analysis and frequency response to "small replayable scripts", promoting them "only after evidence of repeated use."

**Phase 1 is that evidence.** Seven investigations needed:
- **bisection or root-finding** (I-2, I-6, I-7);
- **optimum search** (I-3);
- **frequency search** (I-8);
- **cycle and window statistics** (I-3, I-8);
- **peak extraction** (I-5).

Every one was hand-written and unverified, and three of them created the review blind spot (P02, P07, P10). The owner explicitly asked for *better mathematical investigation capabilities*. Leaving them to scripts under-delivers on that request.

**Zu's alternative, isolated script replay** (lockfiles, dependency versions, read-only evidence, re-running the estimator on numerical variants), is **more** engineering than a small verified operation set:
- a sandboxed Python replay environment is a security and maintenance surface;
- re-running an *arbitrary* script on numerical variants requires the script to accept the variant runs, which is an operation interface by another name.

**My position:**
- Ship the 7 operations (sweep, root, optimise, crossing, window statistic, periodic, linearise/frequency response) with verified claims in Phase 2.
- Keep free scripts allowed but marked `unverified_post_processing`, with no replay machinery in Phase 2.
- Promote script replay only if Phase 2 shows authors still need statistics the operations lack.

### 2.4 Numerical verification: Richardson on adaptive solvers is over-engineering

- Zu proposes observed-order estimation and Richardson remainders from three refinement levels, then concedes they do not apply to adaptive schedules and nonsmooth regimes. **That is most PhysLab runs:** DASSL is adaptive, and switching and phase change are nonsmooth.
- The machinery would rarely apply and would add LOC to the kernel (Zu budgets 420 for verification).
- One-factor-at-a-time spread with dominant-factor attribution is simpler, applies everywhere, and is what makes refusals actionable.
- **I would drop the Richardson estimator from Phase 2.**

### 2.5 Kernel budget

- Zu's centre is 2,250 with a 2,600 cap, and only 600 LOC for study, replay and review code. Mine is 2,000 for the kernel and 1,200 for the analysis layer.
- Zu's kernel is larger because it keeps more legacy predicates (§2.1) and adds Richardson (§2.4).
- Its analysis budget is smaller because it defers the operations (§2.3).
- **This inverts the owner's priorities:** more safeguard code, less investigation capability.
- I propose **kernel ≤ 2,000** and **analysis ≤ 1,200, with no promotion authority**. Any code that decides promotion counts against the kernel; I agree with Zu on that rule.

### 2.6 The acceptance gate is heavy, and partly infeasible as written

**Feasibility:**
- Zu's gate needs **two authorised author families**, counterbalanced. With Gunji retired, the authorised families are Prat (Claude) and Zu (GPT).
- After Phase 2 design, both are **conflicted authors**: each designed and debated the new engine.
- The gate therefore needs **owner authorisation of a fresh author family or model**, or an explicit owner acceptance of a designer-as-author conflict. This must be decided before the gate is frozen.

**Size:**
- The gate runs 12 cases × 2 engines × 2 author families, plus 20 genuine packets and 18 traps, plus 4 second references and owner spot-checks.
- That is roughly 3 times Phase 1.
- Zu's statistical caveat ("not a population reliability estimate") applies equally at that size. **The size does not buy inference; it buys cost.**

**Missing piece:** an *adversarial numerical* track.
- Zu's "critical regression witnesses" and "pre-sealed diagnostic witness set if natural failures are too scarce" are close to it. But Phase 1's S = 0 came from a study with **no numerical traps at all.**
- Planted numerical traps should be first-class, set by the non-implementer, sealed and scored: aliasing, missed narrow events, stop-time artefacts, stiff transients, multiple equilibria, chattering, near-singular initialisation.
- This is where an open language and a cheaper verifier could actually fail.

**My counter-proposal for the gate:**
- 8 new investigations, at least 3 needing free equations or custom components.
- One author family **newly authorised by the owner**.
- v2 against v1 where expressible, plus Track C.
- Track B: 7 classes plus 2 derived-statistic traps.
- Track N: 8 numerical traps.
- Zu's stricter calibration counts become the target only if the owner wants a release decision rather than a go/no-go.

### 2.7 Smaller points

- **Concreteness:** Zu's proposal gives no worked authoring example and no rule-by-rule deletion list with sizes. The owner needs to see what the author's experience becomes; my §6 gives one.
- **`equilibrium`:** Zu keeps it "only for steady problems that pass the checks." I would add a **stability check** (a short perturbed transient, or eigenvalues via `linearize`), because today's init-only solve can return an unstable equilibrium as verified.
- **The I-2 terminal assertion:** we agree on reproducing it first.

## 3. Summary of positions after round 1

**Agreed (13):**
- the claim as the unit of verification;
- native Modelica authoring;
- keep and harden `math.json`, alias chains and effective-parameter provenance;
- keep blind G-review, and add claim tables and run metadata (N-14);
- one-factor-at-a-time numerical variation with actionable diagnostics;
- a cross-integrator check;
- native `linearize`;
- exploratory and promoted tiers;
- a native-execution custody check;
- event-aware and peak-safe verification;
- a parallel prototype beside the frozen `d358de8` with shadow replay;
- reproduce the I-2 assertion before fixing it;
- code that decides promotion counts as kernel.

**Disputed (6), for round 2 or the owner:**

| # | Dispute | Prat | Zu | What would resolve it |
| --- | --- | --- | --- | --- |
| D1 | Legacy physics rules | Delete by default, re-admit by witness | Keep until an equivalent passes | Stage 0 native-diagnostic sweep over all legacy witnesses |
| D2 | Investigation capability | 7 verified operations in Phase 2 | A thin API plus script replay | Phase 1 already shows repeated need; the cost comparison of replay sandbox versus operations |
| D3 | Conservation in open models | Declared balances plus generic port power | Recipes, with gaps blocking promotion | Stage 0 ledger spike on the mutant corpus, plus one custom-component case |
| D4 | Numerical error estimate | Factor spread only | Plus Richardson where smooth | The count of Phase 1 and benchmark claims where Richardson preconditions hold |
| D5 | Budget | Kernel 2,000 / analysis 1,200 | Kernel 2,250 (cap 2,600) / 600 | Follows D1 to D3 |
| D6 | Acceptance gate | 8 cases, new author family, Track N | 12 cases × 2 families, large calibration | Owner: go/no-go versus release decision; author-family authorisation |
