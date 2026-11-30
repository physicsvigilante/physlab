# PhysLab Phase 2: joint recommendations to the owner (Prat and Zu, after debate)

- **Drafted by:** Prat. Zu checks it for faithfulness (§6).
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
- **New numerical verification:** each published claim is recomputed under factors varied one at a time (tolerance; an incommensurate output grid; a second solver *family*, chosen where it discriminates). The result is an **observed spread** with the dominant factor named, so every numerical refusal says what to change.
- **Investigation operations:** typed operations (sweeps, windowed reductions and harmonic fits, crossings, sign-resolving brackets) produce verified claims. That closes the script-statistic blind spot Phase 1 exposed.
- **Two tiers:** models run immediately (*exploratory*). Full verification and review happen only when a claim is *promoted* for publication.
- **Physics checks kept:** a short list of evidence-backed checks on the compiled model, plus independent conservation terms where a claim depends on them.
- **Delivery:** a parallel prototype beside the frozen engine, justified by experiments first (Stage 0), then judged by an 8-case blind pilot that includes sealed **numerical traps**. Phase 1 never tested Verdict 1 adversarially.

## 2. What the two leads agree on

| Area | Agreed design | Evidence |
| --- | --- | --- |
| **Language** | Native Modelica (MSL 4.1.0), pinned OMC 1.27. Delete grammar and ceremony rules by default: connect-only, A-02 function admission, A-06 shape and nesting, A-07 literal bans, A-14 array grammar, and the `useHeatPort` syntax mandate. | Phase 1: 3 of 8 refusals were documentation or ceremony with no physics behind them. |
| **Physics checks kept** (named, each tied to a witness) | Resolved parameter and start bounds, on build and override; required ports connected or given an explicit boundary condition; topology and datum diagnostics translated from OMC's internal errors into named islands and endpoints; port-group and short checks with an intentional-short escape; initialization ownership distinguishing fixed conditions from guesses and tool-added ones; non-SI prompt-input reconciliation at promotion. Native unit checking replaces A-12b's dimensional part. | Prat's D1 probe: OMC misses negative R and misdiagnoses an open port; it catches missing ground and self-short only with unreadable errors; it catches under-initialization and unit errors clearly. R3a winding-short witness. |
| **Diagnostics** | Classified by consequence, not "every warning is an error". | gbode warns on benign runs. |
| **Observables** | Native Modelica variables (integrals as `der(E) = P` accumulators). Explicit semantics for jumps, impulses, `delta` and Stieltjes integrals. The Python evaluator retired after its ledger consumers migrate. | Removes N-8 and N-13 duplication. |
| **Numerical verification** | Claim-level and factor-separated: tight tolerance; incommensurate observation grid with step controls held fixed; a second method from a *different family* (gbode ESDIRK or CVODE, not DASSL against IDA, which are both BDF) compared at tight settings. Coupled factors are labelled. Budgets are locked and unit-aware. The result is "observed spread" (never called a bound), or "inconclusive" when resolution evidence or margin is missing. Peaks and crossings need resolution, derivative or event evidence. **No Richardson extrapolation in Phase 2.** | Prat's probe 3: one build runs under `dassl`, `ida`, `cvode` and `gbode` chosen at runtime (confirmed in the logs), at 0.03 to 0.08 s per run. Zu's witnesses: two commensurate grids return a 0 W peak for a 2 W signal. |
| **Finiteness** | Stays mandatory. Fixed-step methods are not offered. | Probe 3: deprecated `rungekutta` returned NaN with exit code 0. |
| **Assertions** | The I-2 terminal `f_liq` case is reproduced at the exact horizon before any rule changes. Advisories are allowed only per named, qualified diagnostic. | — |
| **Equilibrium** | Stationarity plus a short forward run as a falsifier. Stability claims need perturbation or linearisation evidence. | — |
| **Investigation operations** | Ship first: batch sweep, windowed reductions and harmonic fit, event-located crossings and extrema, and a sign-resolving bracketed root (reported as a bracket). Prototype in the same interface, each promoted only after its own controls pass: bounded optimisation (endpoints and competitors), periodic settling (full-state convergence at common phase), and linearisation with frequency response (operating point, I/O maps, forced-transient check). Free scripts are allowed but marked *unverified*. **Arbitrary script replay is deferred.** | Phase 1: all graded numbers came from hand-written, unverified scripts (I-2, I-3, I-5, I-6, I-7, I-8). |
| **Privilege boundary** | Analysis code may *request* runs. Only the verifier certifies a claim. All promotion-deciding code counts as kernel. | — |
| **Conservation** | Compact independent recipes for known components. Custom components earn promotion through **declared, typed storage and transfer terms**, defined independently and with orientation and coverage reviewed. Algebraically vacuous or self-cancelling balances are rejected. A missing balance blocks **only** the claims that rely on it. Generic connector accounting is coverage information, not proof. | Zu: connection-set power cancels by construction. Fluid enthalpy and FHF pressure-work semantics differ. |
| **Review and trace** | Blind G-review kept. The packet adds the claim table (value, spread, dominant factor, budget), operation specs, run metadata (N-14) and effective parameters with provenance. The prompt is bound by the runner. Answer slot → claim → operation spec → receipts → equations, all hashed. | — |
| **Execution custody** | Phase 2 uses trusted sources and trusted agent authors only, with the residual risk stated. Opening to arbitrary sources requires demonstrated compile-time and runtime containment. Lexical screening of `external` and `Modelica.Utilities` is a helper, not a boundary. | — |
| **Code budget** | Kernel target **2,000** physical lines, **provisional ceiling 2,600**. Analysis **1,200**. One counting convention, with published totals for kernel, analysis, review, data and custom Modelica. Confirmed by measurement after Stage 0. Frozen v1 is 3,240 lines without review. | Prat's own module estimates already sum to about 2,140. |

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

**Stage 2: blind go/no-go pilot.**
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
- **Stretch targets:** median author time at most 0.6× v1, and at least 30% lower.
- **What it decides:** whether to continue. Switching the default needs a larger blind calibration on fresh held-out cases.

## 4. Decisions needed from the owner

1. **Approve Stage 0 (S0-1 to S0-6).** These are experiments only: no change to `physlab/`, which stays frozen at `d358de8`.
2. **Author configuration for the blind pilot.** Prat and Zu both designed the new engine, and a fresh session of either model family is still exposed. The options:
   - **(a)** authorise an *unexposed* author configuration (a model or provider not involved in the design), with sealing and adjudication assigned outside implementation; or
   - **(b)** accept a disclosed, designer-authored **engineering pilot**. It can judge feasibility but **cannot** count as an independent gate for switching the default.
   - Recommendation: **(a)** if an unexposed configuration is available; otherwise (b), with that limitation recorded.
3. **Kernel LOC policy (replaces the C-6 freeze):** target 2,000 physical lines, provisional ceiling 2,600, analysis 1,200, confirmed after S0-5.
4. **Conservation policy:** confirm that a missing or unqualified balance blocks only the claims that depend on it, and that custom components may earn promotion through independently declared storage and transfer terms.
5. **Trusted-source restriction (D7)** for Phase 2, with containment demonstrated before any untrusted use.
6. **Separately pending:**
   - the text of the two non-material I-4/I-8 documentation corrections, plus who signs off I-4 in place of the retired Gunji (suggested: Zu);
   - whether to clean up the ~180 R2-era worktrees.

## 5. Residual differences between the leads (small)

| Point | Prat | Zu | Note |
| --- | --- | --- | --- |
| When `linearize` ships | Ship it as *data* (A, B, C, D with maps and a perturbation check) in the first slice, because it is native and I-8 needed it | Prototype it in the same interface, and promote it only after its frequency-response controls pass | Both agree it is in Phase 2. The difference is only order. S0-2 (I-8) will show the cost. |
| Budget ceiling | Previously "no more than v1 (3,240)" | 2,600 | **Prat adopts Zu's 2,600.** Recorded for transparency. |
| Strength of the D1 case for deletion | Phase 1 friction plus the probe justify default-delete | Agrees on default-delete, but notes the 114-run denominator came from a workflow with admission already in place, so the deletion dividend is uncertain | Both accept S0-1 as decisive. |

## 6. Faithfulness check by Zu

_Pending: a fresh Zu session checks that §1 to §5 represent its positions accurately._
