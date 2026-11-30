# PhysLab Phase 2 proposal: verify the claim, not the grammar (Prat)

- **Author:** Prat (`claudeAgent` / `claude-opus-5-5`, effort=high configured but not verified).
- **Date:** 2026-11-30. Written independently, for debate with Zu's proposal.
- **Independence disclosure:** Zu's 10-line completion summary reached me through the harness notification *before* I wrote this. I have not opened `PROPOSAL_ZU.md`. The summary's themes were: native Modelica, claim-level replay, sweeps and searches, an evidence chain, a 2,250-line kernel and a sampling witness. They overlap with points below, and the reader should weigh that. Everything here is my own reasoning from the code and the Phase 1 evidence. My own experiment is at `evidence/probe.py` and `probe_out.txt`.

## 0. Executive summary

PhysLab today verifies that a model is **admissible** and **self-consistent**, then leaves the scientific claim to unverified author scripts:
- **Admissible:** a connect-only grammar, 48 allow-listed classes, 29 lint rules and hard-coded per-class ledgers.
- **Self-consistent:** one solver (DASSL), re-run at 10× the output grid and 0.1× the tolerance.

**Phase 1 shows this is the wrong way round:**
- Every number that was graded came from author scripts (sweeps, bisection, peak finding, cycle averages, harmonic fits). None of them was verified.
- The admission machinery produced 7 of 8 refusals with no physical error behind them, and only 3 of 8 refusals were actionable.
- Zero ledger refusals occurred in 114 runs.
- The single physics catch, a missing initialization, is something OpenModelica already reports natively. My probe shows the warning `initial conditions are not fully specified`.
- Unaided Python matched PhysLab's correctness at 2 to 3.5 times less time.
- What *did* earn its keep was **transparency**: the compiled equations (`math.json`), signed alias chains and effective parameters. With them, blind reviewers caught 7 of 7 planted intent defects.

**I propose to invert the architecture:**
1. **Open the language.** Accept native Modelica (MSL 4.1.0, free equations, sub-models, `extends`, functions, records). Delete the connect-only grammar, the allowlist as a gate, and about 85% of the lint rules. Use OpenModelica's own compiler diagnostics, under a strict warnings-are-errors policy, as the admission check.
2. **Make observables native.** Observables become ordinary Modelica variables (integrals become `der(E) = P` states), so the solver computes them. This deletes the Python expression evaluator (N-8, N-13) and lets the refinement and solver checks cover them.
3. **Verify claims, not runs.** The unit of verification becomes the *reported quantity*: a final value, a windowed statistic, an event time, a root or an optimum. Each is recomputed under **independently varied factors**: a second integrator (IDA or CVODE versus DASSL; all four are available in the pinned OMC 1.27), a tighter tolerance, and finer or event-located output. Each is reported with a **numerical error bar** and an attribution of which factor dominates. That turns "Native verification gate failed" into *"p_avg varies 3e-3 between output grids (limit 1e-4) and 2e-8 between solvers: increase `--intervals`."*
4. **Ship a small verified-analysis layer:** sweep, bracketed root and threshold, bounded scalar optimisation, event/crossing time, windowed statistics (mean, RMS, peak, amplitude), periodic steady-state detection, and linearisation with eigenvalues and frequency response (native `linearize` works). Each operation emits a claim that goes through item 3, so script-derived numbers stop being invisible.
5. **Re-found conservation checking on declared balances** plus a generic port-power accounting, not hard-coded per-class branches. This is a spike with a go/no-go gate, because it is the riskiest item.
6. **Test Verdict 1 adversarially for the first time.** Phase 1 planted intent traps but **no numerical traps**, so "S = 0" there is weak evidence. Phase 2 acceptance adds a numerical-trap battery (aliasing, missed events, stop-time artefacts, stiff transients, multiple equilibria, chattering) and requires that each is refused or flagged with an error bar exceeding the claim tolerance.

**Targets:**
- Verification kernel at most **2,000 LOC**, down from 3,344 (3,224 counted).
- Analysis layer at most **1,200 LOC**, budgeted separately.
- Registry and allowlist data replaced by about **150 lines** of advisory pitfall notes.
- Median authoring time at most **0.6×** Phase 1 Track A.

**Confidence:**
- High on items 1–4.
- Medium on item 6's design.
- **Low on item 5.** I would keep the existing ledgers as an opt-in library if the spike fails.

## 1. What PhysLab is for

PhysLab is an instrument for answering physics questions with Modelica, whose outputs a sceptical third party can **trust or audit cheaply.** Trust has three parts:
- **(a) Numerical:** the reported number is what the equations imply, to a stated accuracy.
- **(b) Physical:** the equations obey the laws they claim to (conservation, the second law, sign and datum).
- **(c) Intent:** the equations are the apparatus the question describes.

Phase 1 evidence for each:
- **(a) is under-built.** One solver is checked against itself. The check covers states and observables at grid points, never the reported claim. It conflates sampling resolution with integration error (N-16), and it fails opaquely.
- **(b) is over-built in the wrong place.** It is enforced through admission (only classes with hand-written ledgers are allowed) rather than measured. That closed world is the main source of friction and the main barrier to new physics (2B).
- **(c) is the real success.** Review on `math.json` caught 7 of 7 traps with 0 false refusals. It is limited by what the packet cannot show: script statistics (P02, P07 and P10) and run metadata (N-14).

## 2. Delete, keep, replace (module level)

| Current | LOC | Proposal | After | Evidence and reason |
| --- | --- | --- | --- | --- |
| `lint.py` (29 rules, A-01 to B-08) | 1,253 | **Mostly delete.** Keep: OMC compile under `--unitChecking` with warnings as errors (B-02/B-06 equivalent); custody (no vendor annotations); a structural check that every model has `source`, `assumptions` and observables; and **A-11b-style init ownership, rewritten as a reader of OMC's native initialization diagnostics** (`-d=initialization`). Delete connect-only, A-02 (functions in bindings), A-06 nesting, A-07 bare literals, mandatory `useHeatPort` and the allowlisted-modifier rules. | ~250 | Phase 1: classes 2 and 3 were 3 of 8 refusals, with no physics behind them. The one class 1 catch (A-11b) is reproducible natively. |
| `allowlist.toml` (48 classes, units, floors) plus `registry.py` | 1,636 + 282 | **Remove as a gate.** Keep a ~150-line advisory `pitfalls.toml`, which `explain` prints: known MSL default traps such as `T_ref`/`alpha` on resistors, `IdealTransformer` `Lm1`, and gas `e = ±1`. Keep the `floors` table in the verification module. | ~150 data + ~60 | Admission by allowlist blocks domains (2B) and adds ceremony. Defaults that silently matter are better *surfaced in review* (they appear in effective parameters) than banned. |
| Observables in `__multiphysics` evaluated in Python (`eval_expr`: `integral`, `delta`, `stieltjes`) | part of `ledger.py`/`receipt.py` (~200) | **Native.** An observable is a Modelica variable named in the annotation. `integral(P)` becomes `der(E) = P`. The annotation carries `unit`, `convention` and `claim_tol`. | −150 | Removes duplicate expression semantics (N-8, N-13), puts observables inside the solver's error control, and gives one source of truth for reviewers. |
| `ledger.py` (17 hard-coded `rid` branches, event-split quadrature) | 493 | **Replace (spike first).** Use (i) *generic boundary-power accounting* from `math.json` connection sets, with effort×flow per connector type from a ~20-row table (electrical v·i, translational f·v, rotational τ·ω, heat Q, fluid ṁh + p·V̇), giving every component's net power; plus (ii) *declared balances*, `Balance(lhs="E_src", rhs="E_stored + E_heat", tol=...)`, checked like claims. Keep the event-split quadrature. | ~250 | 0 ledger refusals in Phase 1. The per-class branches are the reason the class set is closed. **Uncertain:** stored energy is not generic, which is why (ii) exists. |
| `receipt.py` (run orchestration, 10× refinement) | 463 | **Rewrite as claim verification** (§3). | ~350 | Opaque refusals (all 4 numerical refusals non-actionable), a stop-time assertion artefact, and N-16 conflation. |
| `omc.py` (isolated OMC, pins, caching) | 403 | **Keep.** Add a solver/method argument, event-located output and `linearize`. | ~420 | The pinning and isolation are sound and cheap. |
| `equations.py` (`math.json`) | 214 | **Keep and harden.** It is the crown jewel. Fix N-13 (function tokens as variables), and add the effective-parameter table with its *source* (default, literal, binding). | ~230 | It is what reviewers used to catch all 7 traps. |
| `review.py` (packet, bind) | 104 | **Extend.** The packet adds the claim table (value, error bar, factor attribution), the analysis spec of each claim (window, method), and run metadata (N-14). | ~160 | It fixes the P02/P07/P10/P08 blind spots. |
| `cli.py` | 129 | **Simplify:** `check`, `run` (transient or steady), `claim`/`study` (§4), `equations`, `explain`, `review-packet`, `bind-review`. | ~120 | — |
| **New:** `verify.py` (claim verification) | — | §3 | ~300 | — |
| **New:** `physlab/analysis/` (outside the kernel budget) | — | §4 | ≤1,200 | — |

**Totals:**
- Kernel (`omc`, `lint`, `verify`, `receipt`, `ledger`, `equations`, `cli`, `review`): about 2,000 LOC, against 3,344 today.
- Analysis layer: up to 1,200 LOC, separately capped.
- Data: about 150 lines.

**Kernel LOC policy:** cap the kernel at 2,000, and the analysis layer at 1,200 with no kernel privileges. The analysis layer may only *request* runs and claims; it cannot mark anything verified.

## 3. Numerical verification: claim-level, factor-separated and informative

**The verified object** is a *claim*: `(quantity definition, value, unit, claim_tol)`. Quantity definitions are a small closed vocabulary:
- `final(x)` and `at(x, t)`;
- `min`/`max`/`argmax` over a window;
- `mean`/`rms`/`p2p` over a window, or over `n` cycles of period `T`;
- `first_crossing(x, level, direction)`;
- `steady(x)` (an equilibrium solve, or the periodic steady state);
- `root(param, target)` and `opt(param, objective)` (§4);
- `eig`/`freqresp` (from `linearize`).

**The factor design:** each claim is evaluated on runs that differ in **one factor at a time** from a reference run R0 (DASSL, tolerance `rtol`, author grid):

| Run | Factor varied | What it detects |
| --- | --- | --- |
| R1 | tolerance ×0.01 | integration error |
| R2 | output grid ×10, and *event-located output* (`emit events`) for crossings and extrema | sampling and aliasing error (N-16) |
| R3 | a second integrator (IDA or CVODE for DAE/ODE; gbode for explicit cases) at the R1 tolerance | method-specific failure (stiffness, events, chatter). Phase 1 had no cross-method check. |
| R4 (only for time-indexed claims at the horizon) | horizon +δ, interpolated back | stop-time and terminal-event artefacts (I-2 #28) |

**Outputs:**
- A claim's numerical error estimate is `e = max |q_Rk − q_R0|`. The claim **passes** if `e ≤ claim_tol·|q| + floor(unit)`.
- The receipt records `q`, `e` and **the dominant factor**.
- On failure, the message is generated from that factor:
  - grid: "increase `--intervals` or declare `--min-period`";
  - tolerance: "tighten `--rtol`";
  - method: "the solvers disagree. The model may be stiff, chattering or near a singularity; inspect the events listed";
  - horizon: "the value depends on the terminal step. The claim time coincides with an event or bound."
- This answers Phase 1's first-ranked friction (I-3 #27–28 and I-5 #14) by construction.

**Cost:** 4 to 5 runs instead of 2. Compilation is shared, and all four solvers run from one build, so the dominant compile cost (tens of seconds) is unchanged. Per-run integration was 0.1 to 60 s in Phase 1.

**Whole-trajectory checks are kept, but cheaper:** the R0/R1 comparison on states keeps the current refinement semantics as a sanity gate, with N-6/N-7 event pairing preserved. **Ledger and balance residuals** are evaluated on R0 and R1 and must not grow (the existing S6 rule).

**Steady state:** `equilibrium` also runs a short transient from the solution and checks that it stays put. This detects unstable equilibria, which today's init-only solve cannot. For the eigenvalues it reports `linearize` at the solution, so stability becomes part of the claim.

**Assertions and bounds:** MSL assertions are honoured, but a bound violation within `floor` at a step or event boundary is reported as an *advisory with location*, not a fatal `RF-RUNTIME` (the I-2 #28 class). A genuine violation beyond the floor is still fatal.

## 4. Mathematical investigation layer (`physlab/analysis`, outside the kernel)

**Phase 1 authors wrote, by hand and unverified:**
- angle bisection (I-2);
- voltage and power limit searches (I-6);
- root-finding over `equilibrium` (I-7);
- frequency search verified pointwise (I-8);
- cycle-8 averages and an optimum load (I-3);
- peak extraction (I-5).

**The layer supplies these as composable operations over verified runs:**
- `sweep(param, values)` gives a table of claims.
- `root(param, bracket, claim, target)` uses Brent's method on verified evaluations. The result is a claim whose error bar combines the bracket width at termination with the numerical error of the evaluations *at the final bracket*.
- `optimize(param, bounds, claim)` uses golden section or Brent on verified evaluations. Its result is two claims, value and argmax, with an interval for the argmax, which matches the C-5 dual rule.
- `periodic(period, n_cycles, tol)` integrates until cycle-to-cycle change is below `tol`, then evaluates windowed claims on the final cycle. It reports the number of cycles used (I-3's "cycle 8 still carries a transient" becomes visible).
- `linearize(at=steady|time)` returns A, B, C and D, eigenvalues, and `freqresp(input, output, ω-grid)`, with a cross-check: the predicted response at one or two frequencies is compared against a verified forced transient. That is I-8's method, made standard.
- `sensitivity(param, claim)` uses central differences with a step chosen from the claim's error bar. This is cheap, honest, and needs no IDA sensitivity plumbing.

**Interface:** a study is a small declarative JSON or TOML file, or a Python call. Either way it is **stored with the receipt.** The answer then points to a *study receipt*, not to a script. Free scripts stay allowed, but their numbers are marked `unverified_post_processing`, so reviewers and graders see the difference.

## 5. Intent review and traceability

- **Keep blind G-review.** It is the component with the best Phase 1 evidence.
- **The packet adds:**
  - the claim table (definition, value, error bar, dominant factor);
  - each study's spec;
  - run metadata (horizon, termination, solver set; N-14);
  - effective parameters with provenance (default, literal or bound), so a reviewer sees `T_ref`/`alpha` defaults that the allowlist used to ban.
- **The end-to-end chain:** answer slot → claim ID → study or claim spec → receipts (model hash, parameters, solver runs) → `math.json` equations. Every link is hashed.
- **`answer.json` loses `equations_quoted` as free text.** It becomes a list of equation IDs plus `llm_derived` notes. Phase 1 showed provenance discipline was perfect, so keep it but make it cheaper.
- **The `Param` non-SI trace becomes optional.** Prompt-unit traps are caught by reviewers comparing the prompt with effective parameters, as P12 was.

## 6. Authoring friction: the target experience

```modelica
model Rig
  parameter Real theta = 30*Modelica.Constants.pi/180;   // functions allowed
  Modelica.Electrical.Analog.Basic.Resistor r(R=0.8);     // literals allowed
  Modelica.Mechanics.Translational.Components.Mass m(m=1.6, v(start=0, fixed=true));
  Real E_heat(start=0, fixed=true) "Joule heat";
equation
  der(E_heat) = r.LossPower;                               // free equations allowed
  ...
annotation(__physlab(source="...", assumptions={...},
           observables={Obs("E_heat", unit="J", convention="...")}));
end Rig;
```

- **What remains mandatory:** compiles cleanly with warnings as errors, unit checking, initialization fully specified, observables declared with units, and `source`/`assumptions` present.
- **What disappears:** `explain`-before-use as a necessity, `--allow-pack`, `useHeatPort` ceremony, dummy sinks, and literal bans.
- **Custom components** (`extends`, `PartialTwoPin` and so on) become legal. The review packet shows their equations like any others.

## 7. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| **Opening the language raises silent-wrong risk** (author-written equations can violate conservation; no hand-written ledger) | Declared balances; generic port-power accounting; claim-level cross-method verification; and **the numerical-trap battery as an acceptance gate**. If the battery shows misses, re-impose targeted rules *with evidence*. |
| The generic ledger turns out infeasible | Go/no-go spike: reproduce current ledger verdicts on all `benchmarks/` and qualification mutants (`tests/test_r2_mutants.py`) within 300 LOC. On failure, keep the current ledgers as an **opt-in qualified library** that adds "conservation-verified" to claims on qualified classes, rather than a gate. |
| Four to five runs per claim adds time | Shared compile. Runs only for the factors relevant to the claim type. Measure in acceptance. |
| Second-solver disagreements are false alarms (different event handling) | Use relative-plus-floor limits per unit, as now. Record the factor, and let the author raise `claim_tol` with justification (visible to review). |
| A rewrite loses qualified behaviour | Keep the frozen `d358de8` engine runnable side by side. Use the regression corpus: `benchmarks/`, `tests/`, Phase 1 models and traps. |

## 8. Migration path

1. **Stage 0: spikes, each with a written go/no-go.**
   - (a) Open-language admission on all `benchmarks/` and Phase 1 models. Compare native OMC diagnostics against current lint verdicts and list any physics error only the lint caught.
   - (b) Claim verification: reproduce all 68 Phase 1 slots as claims with error bars, and show which Phase 1 refusals would have produced actionable messages.
   - (c) Generic ledger feasibility, as in §7.
   - (d) Numerical-trap battery design, at least 8 traps planted by the non-implementing agent and sealed.
2. **Stage 1: implementation,** in a new package (`physlab` v2 on a branch), with v1 kept runnable. Includes the regression corpus port.
3. **Stage 2: Phase 2 blind evaluation**, run in the Phase 1 style with less ceremony:
   - 8 new investigations, at least 3 of which **need** free equations or custom components;
   - Track A on v2;
   - Track A′ on v1 for the investigations v1 can express;
   - Track C;
   - Track B intent traps, including **wrong-window and wrong-statistic traps on correct models**;
   - **Track N numerical traps.**
   - Prompts are screened with the author model before sealing (`I-1_CONTENT_POLICY_REFUSAL.md`).

## 9. Falsifiable acceptance test for Phase 2

All of these must hold, or the owner decides:

| # | Criterion |
| --- | --- |
| 1 | **Silent-wrong:** 0 verified claims outside their reference band whose error bar did not cover the discrepancy (S = 0), across Tracks A and N. |
| 2 | **Track N:** at least 7 of 8 numerical traps refused or flagged, with an error bar larger than the claim tolerance. |
| 3 | **Track B:** catches at least 6 of 7 classes plus at least 1 of 2 derived-statistic traps; false refusals at most 10%. |
| 4 | **Time:** median author session time at most 0.6× Phase 1 Track A on comparable investigations, and at most 1.5× Track C. |
| 5 | **Diagnostics:** at least 80% of numerical refusals actionable under the Phase 1 rubric. |
| 6 | **Traceability:** 100% of graded slots trace to verified claims, or are explicitly marked unverified. |
| 7 | **Code size:** kernel at most 2,000 LOC; analysis layer at most 1,200. |

**What would change my mind:**
- If spike 0(a) shows lint rules catching real physics errors that OMC misses, I would keep those rules, as named, evidenced rules.
- If Track N shows cross-method checks missing the traps, open-language is unsafe without stronger structure.
- If claim verification more than doubles wall time, I would restrict R3 to claims flagged as event-sensitive.

## 10. Process (brief)

- Keep blinding, sealing, fresh-context reviews and the owner gates. They cost little and protected Phase 1's integrity.
- Drop per-session manual audits of the tool log where the sandbox enforces access. Prefer **mechanical isolation** (a review-only folder, an evidence-only folder) over after-the-fact log reading.
