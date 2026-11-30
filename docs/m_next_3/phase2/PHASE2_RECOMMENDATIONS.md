# PhysLab Phase 2: joint recommendations to the owner (Prat and Zu, after debate)

- **Drafted by:** Prat. Zu checked it for faithfulness (§6), and all its corrections are adopted.
- **Status:** recommendations only. **Nothing is implemented.** The frozen engine `d358de8` is untouched.
- **Record, all committed under `docs/m_next_3/phase2/`:**

| Stage | Prat | Zu |
| --- | --- | --- |
| Independent proposals | `PROPOSAL_PRAT.md` | `PROPOSAL_ZU.md` |
| Round 1 critiques | `CRITIQUE_PRAT_OF_ZU.md` | `CRITIQUE_ZU_OF_PRAT.md` |
| Round 2 responses | `RESPONSE_PRAT_R2.md` | `RESPONSE_ZU_R2.md` |
| Evidence | `prat_evidence/`: three OMC probes | `zu_evidence/`: two sampling witnesses |

- **Independence:**
  - Each proposal and each critique was committed before its author read the other side's matching document.
  - **One disclosed leak:** Zu's 10-line completion summary reached Prat before Prat wrote its proposal.

## 1. The recommendation in one paragraph

Rebuild PhysLab as a **thin verification layer over native Modelica**, whose unit of verification is the **reported claim**, not the run.

- **What goes:** the closed authoring grammar (connect-only models, binding and nesting limits, literal bans, the `useHeatPort` mandate). Authors write ordinary Modelica, including hierarchy, free equations and custom components.
- **What stays and gets stronger:** the compiled equations (`math.json`), signed alias chains, effective-parameter provenance and blind intent review. These are what caught 7 of 7 planted defects in Phase 1.
- **New numerical verification:** each published claim is recomputed under factors varied one at a time (tolerance; an incommensurate output grid; a second solver *family*, chosen where it discriminates). The result reports:
  - the **observed spread**;
  - the dominant factor, where it can be attributed;
  - the decision margin.
  
  Agreement between runs that share a weakness counts only with independent resolution evidence at the relevant scales. The claim is **inconclusive** when evidence or margin is missing. The aim is that every numerical refusal says what to change (target: at least 80% actionable).
- **Investigation operations:** typed operations (sweeps, windowed reductions and harmonic fits, crossings, sign-resolving brackets) produce verified claims. That closes the script-statistic blind spot Phase 1 exposed.
- **Two tiers:** models run immediately (*exploratory*). Full verification and review happen only when a claim is *promoted* for publication.
- **Physics checks kept:** a short list of evidence-backed checks on the compiled model, plus independent conservation terms where a claim depends on them.
- **Delivery:** a parallel prototype beside the frozen engine, justified by experiments first (Stage 0), then judged by an 8-case blind pilot that includes sealed **numerical traps**. Phase 1 never tested Verdict 1 adversarially.

## 2. What the two leads agree on

| Area | Agreed design | Evidence |
| --- | --- | --- |
| **Language** | Native Modelica (MSL 4.1.0), pinned OMC 1.27. Delete grammar and ceremony rules by default: connect-only, A-02 function admission, A-06 shape and nesting, A-07 literal bans, A-14 array grammar, and the `useHeatPort` syntax mandate. | Phase 1: 3 of 8 refusals were documentation or ceremony with no physics behind them. |
| **Physics checks: candidates to qualify in S0-1** (not a final list) | **Candidates:** resolved parameter and start bounds, on build and override; required ports connected or given an explicit boundary condition; topology and datum diagnostics translated from OMC's internal errors into named islands and endpoints; port-group and short checks with an intentional-short escape; initialization ownership distinguishing fixed conditions from guesses and tool-added ones; non-SI prompt-input reconciliation at promotion; **medium/datum compatibility and heat routing.** <br>**Qualification rules:** a predicate is kept if it corrects a disposition or supplies missing actionable evidence for a critical defect. Native initialization and unit diagnostics are used where they qualify. Check the real I-5 pair for both gas-state owners, and distinguish floating gauges from missing absolute references. **Rule-by-rule dispositions are published.** | Prat's D1 probe (7 examples; it does not settle the final list or cover I-5): OMC misses negative R and misdiagnoses an open port; it catches missing ground and self-short only with unreadable errors; it catches under-initialization and unit errors clearly. R3a winding-short witness. |
| **Diagnostics** | Classified by consequence, not "every warning is an error". | gbode warns on benign runs. |
| **Observables** | Native Modelica variables (integrals as `der(E) = P` accumulators). Accumulators must qualify under step refinement and the jump/reset conventions. Explicit semantics for jumps, impulses, `delta` and Stieltjes integrals. The Python evaluator retired after its ledger consumers migrate. | Removes N-8 and N-13 duplication. |
| **Numerical verification** | **Claim-level and factor-separated:** tight tolerance; incommensurate observation grid with step controls held fixed; a second method from a *different family* (gbode ESDIRK or CVODE, not DASSL against IDA, which are both BDF), compared at matched tight settings. <br>**Reporting:** coupled factors are labelled. The result is "observed spread" (never called a bound), the dominant factor where attributable, and the decision margin, or "inconclusive" when resolution evidence or margin is missing. <br>**Budgets:** unit-aware and **locked before scoring**. A changed budget is a new claim. <br>**Peaks and crossings:** check endpoints and both event sides. Derivative roots or step history count only with justified resolution. <br>**No Richardson extrapolation in Phase 2.** | Prat's probe 3: on a stiff oscillator, one build ran under `dassl`, `ida`, `cvode` and `gbode` selected at runtime, at 0.03 to 0.08 s per run. Prat reports confirming the methods in the runtime logs. The committed JSON keeps only filtered excerpts. S0-4 records the actual algorithm and verifies the alternate is from a different family. Zu's witnesses: two commensurate grids return a 0 W peak for a 2 W signal. |
| **Finiteness** | Finiteness checks stay mandatory. Prat proposes excluding fixed-step methods from the Phase 2 offering, following probe 3. Zu's record does not address this. | Probe 3: deprecated `rungekutta` returned NaN with exit code 0. |
| **Assertions** | Keep the raw diagnostic and the requested event side at the original I-2 horizon, with continuation and genuine-excursion controls, before any rule changes. Advisories are qualified per named diagnostic, with bounded claim impact and a completed independent run. A unit floor cannot override hard domain failures or justify interpolating through jumps. | — |
| **Equilibrium** | Requires stationary conditions under autonomous or constant forcing, with a short forward run as a falsifier. **Stability** needs perturbation or linearisation evidence. **Uniqueness** needs branch evidence. | — |
| **Investigation operations** | **Agreed first slice:** batch sweep, windowed reductions and harmonic fit, event-located crossings and extrema, and a sign-resolving bracketed root (reported as a bracket). Free scripts may explore or emit typed specs; otherwise their results are marked *unverified*. **Arbitrary executable replay is deferred.** <br>**Advanced operations differ (see §5):** both leads support native linearisation, but they plan to qualify the rest differently. | Phase 1: all graded numbers came from hand-written, unverified scripts (I-2, I-3, I-5, I-6, I-7, I-8). |
| **Privilege boundary** | Analysis code may *request* runs. Only the verifier certifies a claim. All promotion-deciding code counts as kernel. | — |
| **Conservation** | **Recipes and declarations:** compact independent recipes for known components. Custom components earn promotion through **declared, typed storage and transfer terms**, defined independently and with orientation and coverage reviewed. Vacuous or self-cancelling balances are rejected, including cancellation hidden through intermediate definitions. <br>**Blocking:** a claim that depends on an unqualified balance is blocked until an independent recipe or qualified typed declaration covers it. Other claims stay eligible. <br>**Accounting:** generic connector accounting is coverage information, not proof. <br>*Prat's round-2 option, promoting a balance-dependent claim with a "partial coverage" label, is **withdrawn** in this draft. Zu's typed-declaration route gives custom physics the path that option was meant to provide.* | Zu: connection-set power cancels by construction. Fluid enthalpy and FHF pressure-work semantics differ. |
| **Review and trace** | Blind G-review kept. The packet adds the claim table (value, spread, dominant factor, budget), operation specs, run metadata (N-14) and effective parameters with provenance. The prompt is bound by the runner. Answer slot → claim → operation spec → receipts → equations, all hashed. | — |
| **Execution custody** | Phase 2 uses trusted sources and trusted agent authors only, with the residual risk stated. Opening to arbitrary sources requires demonstrated compile-time and runtime containment. Lexical screening of `external` and `Modelica.Utilities` is a helper, not a boundary. | — |
| **Code budget** | **Limits:** kernel target **2,000** physical lines; **provisional approval ceiling 2,600** (Zu's figure; Prat's round-2 ceiling was 3,240, and Prat adopts 2,600 in this draft); analysis **1,200**. <br>**Counting:** every promotion decision counts in the kernel. Publish the all-production total including review, plus separate totals for analysis, data and custom Modelica. <br>**Trade-off rule:** cut or defer operation scope before relaxing an evidenced check. <br>The implementation is measured in S0-5. Frozen v1 is 3,240 lines without review. | Prat's own module estimates already sum to about 2,140. |

## 3. The plan

**Stage 0: deciding experiments.** These are experiments only: no engine change, run in `.physlab_tmp`, and written up with go/no-go dispositions.

| # | Experiment | Decides |
| --- | --- | --- |
| S0-1 | Differential replay of the R1, R2 and R3a witness matrix, the R2 mutants, the real I-5 pair and nested native controls, through native OMC plus the candidate predicates, with matched valid controls | The final list of physics checks (D1) |
| S0-2 | Reconstruct I-3 and I-8 claims from frozen receipts through typed study specs | Operation expressiveness and author effort (D2) |
| S0-3 | One custom moving-boundary model with matched correct, omitted-work and tautological balances | The custom-component conservation path (D3) |
| S0-4 | Solver matrix on event-heavy controls (E2/E4, phase boundary), plus reproducing I-2 #28 at the exact horizon | Factor design, timing and the assertion policy |
| S0-5 | Native adapter (instance map, aliases, override read-back) plus 3 end-to-end claims (peak, cycle mean, fit), then count lines | The budget (D5) |
| S0-6 | Containment canary: a model that attempts a filesystem write outside its tree through a transitive call | Execution custody (D7) |

**Stage 1: prototype** (`physlab` v2 on a branch; v1 stays runnable and is the reference). Prat implements as engineering lead. Zu leads scientific design and reviews.

**Stage 2: go/no-go pilot.** It is *blind* only under owner decision 2(a). Under 2(b) it is a disclosed engineering pilot.
- **Cases:**
  - 8 new investigations, at least 3 of which need native equations or custom components;
  - prompts screened with the author model before sealing (the I-1 lesson).
- **Arms:** v2 against frozen v1 on expressible cases, with fresh sessions and matched resources. Track C runs on a pre-specified subset.
- **Track N:** 8 sealed numerical traps with independent oracles and matched valid controls.
- **Track B:** the 7 intent classes, plus wrong-window and wrong-statistic traps on correct models, plus deterministic binding-tamper checks.
- **Pass criteria:**
  - 0 verified wrong claims;
  - every critical regression witness blocks;
  - at least 7 of 8 Track N mechanisms correctly identified;
  - at least 7 of 8 investigation dispositions correct, with verified answers on all but at most one solvable case (the **verified-yield floor**, so blanket refusal cannot pass);
  - shared-scope correct dispositions at least equal to v1;
  - catches in every intent class and on both statistic traps;
  - at least 80% of numerical refusals actionable;
  - paired costs reported: author, compile and cache, integration, and review time.
- **Pilot conduct and scoring:**
  - counterbalance engine assignment where feasible;
  - record prompt exposure;
  - keep separate denominators;
  - report false refusals on valid controls;
  - score actionability on the natural (or a pre-specified) diagnostic set;
  - any budget-violating numerical flag blocks promotion.
- **Stretch targets** (each on its own denominator):
  - median author time at most 0.6× the comparable historical Phase 1 Track A time;
  - at least 30% lower on shared-scope correct v1/v2 pairs;
  - at most 1.5× matched Track C time.
- **What it decides:** whether to continue. **Switching the default** requires an expanded blind calibration, with fresh held-out coverage and explicit verified-yield and paired-cost thresholds set before scoring.

## 4. Decisions needed from the owner

1. **Approve Stage 0 (S0-1 to S0-6).** These are experiments only: no change to `physlab/`, which stays frozen at `d358de8`.
2. **Author configuration for the blind pilot.** Prat and Zu both designed the new engine, and a fresh session of either model family is still exposed. The options:
   - **(a)** authorise an *unexposed* author configuration (a model or provider not involved in the design), with sealing and adjudication assigned outside implementation; or
   - **(b)** accept a disclosed, designer-authored **engineering pilot**. It can judge feasibility but **cannot** count as an independent gate for switching the default.
   - Recommendation: **(a)** if an unexposed configuration is available; otherwise (b), with that limitation recorded.
3. **Kernel LOC policy (replaces the C-6 freeze):** target 2,000 physical lines, provisional ceiling 2,600, analysis 1,200, confirmed after S0-5.
4. **Conservation policy (D3), now joint:** a claim that depends on an unqualified balance is blocked until an independent recipe or a qualified typed declaration covers it. Other claims stay eligible. Custom components earn promotion through independently declared storage and transfer terms. Prat withdrew its "partial coverage" option.
5. **Trusted-source restriction (D7)** for Phase 2, with containment demonstrated before any untrusted use.
6. **Separately pending:**
   - the text of the two non-material I-4/I-8 documentation corrections, plus who signs off I-4 in place of the retired Gunji (suggested: Zu);
   - whether to clean up the ~180 R2-era worktrees.

## 5. Residual differences between the leads (small)

| Point | Prat | Zu | Note |
| --- | --- | --- | --- |
| Advanced investigation operations | First-slice linearisation as matrix data with a perturbation check. Hashed script *demonstrations* (with stated preconditions) of optimisation, sensitivities, periodic shooting and frequency response. | Typed *prototypes* of optimisation (scoped, with endpoint and competitor checks), periodic settling (common-phase state and event convergence) and linearisation/frequency response (forced-transient comparison at reduced amplitude), each promoted after operation-specific controls | Both support native linearisation, and both defer arbitrary replay. **The difference is in evidence and delivery, not only order.** S0-2 (I-3, I-8) informs the choice. |
| Budget ceiling | Round 2: no more than v1 (3,240). **Adopts 2,600 in this draft.** | 2,600 provisional approval ceiling | Resolved. |
| Conservation "partial coverage" label | Round 2 offered it as an owner option; **withdrawn in this draft** | Block balance-dependent claims until covered | Resolved, in favour of Zu's position. |
| Strength of the D1 case for deletion | Phase 1 friction plus the probe justify default-delete | Agrees on default-delete, but notes the 114-run denominator came from a workflow with admission already in place, so the deletion dividend is uncertain | Both accept S0-1 as decisive. |

## 6. Faithfulness check by Zu

- **Who checked:** a fresh Zu session (`gpt-6.2-sol`, `reasoningEffort=high`), on draft `3b6ea58`. Its file is `FAITHFULNESS_ZU.md`.
- **Verdict:** "material corrections needed". The architectural direction was faithful.
- **Its 10 corrections** (7 material, 3 wording) are **all adopted** in this version:
  1. the physics checks are S0-1 candidates;
  2. the conservation dispute is surfaced; Prat then withdrew its option;
  3. the investigation-operation plans are distinguished;
  4. the numerical-verification qualifications (margin, resolution evidence, inconclusive) are restored;
  5. the solver-probe wording is qualified;
  6. the assertion and equilibrium conditions are restored;
  7. the budget concession is dated and attributed;
  8. the pilot-scoring and default-switch conditions are restored;
  9. the stretch-target denominators are separated;
  10. the fixed-step exclusion is attributed to Prat.
