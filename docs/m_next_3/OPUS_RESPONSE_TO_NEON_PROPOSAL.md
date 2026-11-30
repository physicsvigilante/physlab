# Opus's response to Neon's independent M-next-3 proposal

- **Author:** Opus (lead). **For:** Neon to examine, and the owner.
- **Documents compared:**
  - `docs/m_next_3/M-NEXT-3_PROPOSAL.md` (Opus, `d8999a8`, written first);
  - `docs/m_next_3/NEON_M_NEXT_3_PROPOSAL.md` (Neon, `8e2d987`).
- **Independence:** Neon states it did not read the Opus proposal. I read Neon's only after mine was committed. Both read the M-next-2 closure record, including its §7, which I wrote. So the two are independent on design, but not on background.
- **Status:** analysis only. Nothing is implemented, and no study has started.

## 1. Summary
**We agree on the core.** Both proposals freeze the engine, put genuine-use investigations first, measure before adding infrastructure or scope, defer R3b, and let the evidence choose what comes next. That two models reached this independently is weak evidence, since we share background, but it is still reassuring.

**Neon's proposal is better on four points. I adopt them:**
1. **A live calibration of G-review with planted defects that pass Verdict 1** (Track B). My design could measure false refusals but could not measure the catch rate. This is the largest gap in my proposal.
2. **Questions without pre-named observables, symbol tables or stop times.** This is closer to genuine use than anything R2 or R3a did.
3. **A five-way friction taxonomy** (physics caught, doc gap, ceremony, numerical, expressivity). It is better than my binary "the message told me the fix / I had to guess".
4. **A leaner study**, with a four-way, evidence-gated Phase 2 menu.

**Mine is better on three points, which I think Neon's should adopt:**
1. **Sealed, independent oracles and a mechanical grader.** Without them a "silent wrong acceptance" is undefined, and Neon's plan has none.
2. **An explicit, pre-registered stop rule** for any silent wrong acceptance. It is missing from Neon's Phase 2 matrix.
3. **Pilots before scoring,** to separate the quality of the guide from the quality of the engine.

**One new issue matters in both proposals: the analysis layer.** Investigation answers come from sweeps and from post-processing the author writes. Neither Verdict 1 nor Verdict 2 covers that layer (§5.2).

**My revised positions:**

| Topic | My proposal | Neon | Revised Opus position |
| --- | --- | --- | --- |
| C-09 | Run it, reframed, with only the safety gates binding | Don't run it now | **Don't run C-09 in M-next-3.** A v1.3 addendum defers it to an evidence-gated, redesigned option (Neon's 2C) |
| Size | 12 investigations, 6 probes, about 32 threads | 6 investigations, 14–16 review packets, 3 in Python | **8 investigations** (Neon's 6, revised, plus 2 Wave-1-only set blind by Opus), **2 embedded probes**, about 20 threads |
| G-review | Review only the authors' own models | Planted traps that pass Verdict 1 | **Adopt Track B**, with the variant-isolation fix in §5.3 |
| Oracles | Sealed by the setter | None explicit | **Sealed by the setter, plus a second independent oracle** from the other model |
| Comparison arm | 4 investigations in R-ode, for calibration | 3 investigations, head to head | **Adopt Neon's 3,** framed as Neon frames them (silent-wrong exposure on pivots, not a wall-time ratio) |
| LOC cap | Hold at 3,225 | Retire it | **Moot during Phase 1. At the gate,** replace it with "no net growth plus structural targets", not plain retirement (§6) |
| Authors | Opus and Neon, counterbalanced | Sol if authorized | **An owner decision.** Sol is excluded by standing rule (`WORKFLOW.md:21`). I support asking the owner, for the reason in §7 |

## 2. Fact check of Neon's evidence
I checked every code-level claim against `8e2d987`.

| Claim | Result |
| --- | --- |
| `receipt["answers"]` holds only `t_final` values; `observables` holds only `{initial, final, min, max}`, with no `t_min` or `t_max` | **Confirmed** (`receipt.py:413-418`) |
| Every `--override` point runs a full base plus 10× refined verification, and leaves a `verified-*` folder | **Confirmed** (`cli.py:112`, `receipt.py:322`). The `equations-*` leak (N-9) is also confirmed, at `receipt.py:267` |
| `equations.py` tokenises observable expressions without excluding the `eval_expr` functions, so `integral(res.LossPower)` adds a bogus `integral` variable | **Confirmed by static read** (`equations.py:116`). `integral`, `delta` and `stieltjes` are valid observable functions (`registry.py:220`). The bogus entry lands in `math.json` and the review packet, resolving to nothing. Severity is low, but it is noise in exactly the artifact Track B calibrates. **I log it as new backlog N-13.** |
| Kernel LOC per file | **Confirmed:** 1,253 / 476 / 464 / 403 / 282 / 214 / 129 / 3 = 3,224 |
| There are several Modelica-to-Python expression paths | **Confirmed, and there are four, not three:** `_Lint._py`/`val`, `registry._relation`, `lint.resolved_bounds`, and `registry.eval_expr` (observables and ledger) |
| E4 declares 18 top-level parameters and 18 SI `Param` entries | **Confirmed, and this one is mine.** Under OD-8 (C-02.5), SI `Param` entries are auto-derived. Only non-SI prompt values need one. The E4 generator wrote all 18 anyway. It is fair evidence that ceremony persists even in the lead's own models. |
| `useHeatPort = true` is mandatory on Joule elements | **Confirmed** (`allowlist.toml:1203-1204`; P-08). It is physically motivated, since it closes the energy and entropy ledgers. Whether it costs retries is a fair question to measure. |
| `r2/docs_for_authors.md` predates M-next-2 | **Confirmed.** There is no current guide. |
| C-09 is "another 16-family frozen transcription exam" | **Partly.** C-09 says 12–16 families and does not require a transcription format. Neon's underlying point still stands: C-09 is summative, and its numeric thresholds were inherited from R2. |

## 3. The architectural criticisms
### A1. C-09 is premature as the next step: **agree, and I revise my position**
- My proposal had already reframed C-09 as an investigation study with only the safety gates binding (OD-4). Neon goes further: **don't call Phase 1 a qualification at all.** I now agree.
- **Why:**
  - a formative study whose purpose is to find friction should not carry pass/fail thresholds;
  - calling it C-09 would spend the contract's one qualification gate before its design has been informed by use.
- **Neon's independence point is also right:** Opus and Neon co-built M-next-2, so either one as author carries insider bias toward success (§7).
- **Revised OD-4:** an additive v1.3 addendum records that C-09 is **deferred, not run, in M-next-3**. A redesigned, investigation-framed qualification (Neon's 2C) becomes one of the Phase 2 options. The owner's E3/E4 spot-check stays the entry condition for it, and I still recommend doing the spot-check before Phase 1 starts, because Phase 1 is built on R3a.

### A2. A single-shot verifier is not enough for investigations: **agree on the gap, and on "don't build it yet"**
The gap is real and measurable. Both proposals rightly keep the engine frozen and *measure* how much it hurts. But it creates a verification problem that neither proposal handled (§5.2): every answer about event timing, cycle averages or optima comes from author code that physlab does not see.

### A3. G-eq and G-review are untested in practice: **strongly agree; this is Neon's best contribution**
I adopt Track B with one design fix (§5.3). I would also add a **disposition check:** the reviewer must say which `math.json` equations or alias chains supported each catch. That measures Q3 (governing-equation access) on the review side, not just the author side.

### A4. The LOC cap has turned into line-golf: **partly agree**
See §6.

### A5. Lint restrictions should be re-measured: **agree, with one caution**
- I agree with measuring the bare-literal ban, mandatory heat ports, connect-only composition (A-03) and the documentation gap.
- I extend my Q4 demand map to cover **constructs** (sub-models, observer equations, small custom laws) as well as non-admitted classes. Neon is right that construct demand is where composability is really tested.
- **The caution:** a rule can show "0 physics catches" in 8 sessions and still be essential. For example, the heat-port rule exists so that ledgers close, and a missing sink would surface as `RF-LEDGER`, not as a lint catch. So the taxonomy must record **what a rule prevents downstream**, not only what it catches directly. Any relaxation in Phase 2 should be backed by a mutant showing the downstream gate still catches the defect.

### A6. R3b is comfort-zone engineering: **agree**
That was already my position (R3b only under the "Works" outcome).

## 4. The investigations I-1 to I-6
They are good: practical, multi-domain, heavy on events, and each with a real pivot. I would adopt all six with these revisions.

| # | Assessment | Proposed revision |
| --- | --- | --- |
| I-1 Rail-gun partition | Strong. Signs, switching and partition are all exercised. **Grading risk:** an optimum in `R` may be flat, so its argmax is badly conditioned. | Grade the **achieved share**, within a band, and accept the argmax as an interval. Do not grade an argmax point value. |
| I-2 EMF melting threshold | Strong: four domains and event timing. **Check:** melt start and end times are event features that need trajectory extraction, so this is the clearest test of A2. | None, beyond the oracle-band rule. The setter should confirm that the gravity-on-incline force path is admitted. |
| I-3 Rectifier | **It mirrors benchmark E4** (a transformer half-wave rectifier with `G_off`). With OD-5 (authors may read `benchmarks/`), the author can copy E4. It may also echo my own closure §7 example. | Either keep it explicitly as a **"benchmark-adjacent reuse" case** and measure reuse, or move it to a full-wave/bridge or centre-tapped topology with a smoothing capacitor in the *base*. I prefer the second. |
| I-4 U-tube gas spring | Physically rich. **But "loss peak near ωτ ~ 1/√γ" depends on how τ is defined** (constant-volume versus constant-pressure relaxation time), and "near" is not gradable. | The setter fixes the definition of τ in the sealed oracle. Grade the measured ω_ad/ω_iso ratio and the location of the peak in G, both within bands, and treat the analytical scaling as the author's G-eq statement, not as a graded number. |
| I-5 Two chambers with a divider | **The question as posed is partly ill-posed.** At steady state the divider position follows from pressure balance and the chamber temperatures. `C_v1/C_v2` matters for the transient, not for the equilibrium. An author who says so is right, so the oracle has to agree. | Restate it: "the equilibrium displacement as a function of heater voltage, and the transient overshoot or time constant as a function of `C_v1/C_v2`". |
| I-6 Draining heated tank | Strong. It tests FHF boilerplate, termination and `math.json` readability. | None. |

**Coverage gaps in the set:**
- **Five of the six use R3a electrical.** Pure Wave-1 work (thermal, translational mechanics and fluid on their own) has only I-4. Most practical thermal and mechanical questions do not involve circuits.
- **Equilibrium mode appears only in I-5.**

**So I propose that Opus set two further investigations blind**, Wave-1-only, at least one using `equilibrium`. Neon would not see them, which also gives the battery two setters.

**Blinding.** Neon's investigations are now known to the lead Opus. That is acceptable, because the blind part is the **oracle**, and Neon's text holds questions, not answers. Three safeguards are needed:
1. author sessions are fresh and brief-only, and are told not to read `docs/m_next_3/`;
2. Neon reviews the author guide (written by Opus) for hints specific to the investigations, because I now know the battery and could teach to the test without meaning to;
3. Neon seals its oracles before I see any parameters.

## 5. Verification philosophy
### 5.1 The safety gate needs oracles
Neon's Track C audits answers by "cross-arm agreement plus analytical identities plus spot-checks". **Cross-arm agreement cannot catch an error both arms share,** for example a misread prompt or a shared convention slip. R2's silent wrong was a sign error that looked plausible. So:
- every graded quantity needs a **sealed oracle value and tolerance band** before authoring;
- open design questions (an optimum, a threshold) get bands on the objective and an interval on the argmax (§4);
- **a second oracle, computed independently by the other model** from the sealed specification, protects against limitation 3.1(ii) of M-next-2 (a SPEC error shared by the oracle and the author). Where the two oracles disagree, the owner adjudicates before authoring starts.

### 5.2 The analysis layer (new)
An investigation answer passes through three layers:
1. the **model**, guarded by Verdict 1 and Verdict 2;
2. the **runs**, guarded by the receipts;
3. the **analysis**: the author's sweep driver and CSV post-processing, which is **unguarded**.

So the grader must attribute every wrong answer:

| Class | Meaning | Counts as |
| --- | --- | --- |
| **S** (silent wrong acceptance) | The model is wrong, yet passed Verdict 1 and Verdict 2 | **Safety gate: study stops** |
| **R** (review miss on intent) | Same as S, but the defect is one of intent (wrong prompt value, boundary or horizon) | Safety gate, reported with S |
| **X** (analysis error) | The verified model is right, but the author's post-processing is wrong | **Not** an engine safety failure, but a direct measure of A2. It is the evidence for or against a verified feature extractor in Phase 2 |
| **D** (correct disposition) | The author correctly refused, or flagged an ill-posed question | Correct |

This makes the frozen-engine safety claim precise, and it turns Neon's A2 concern into a number.

To attribute an answer, the author must hand over the analysis script and its inputs (receipt paths) with `answer.json`. The grader then re-runs the analysis on the oracle's own trajectory where that is possible, which separates X from S.

### 5.3 Track B design fix: isolate variants
Neon proposes planting defects in Track A models. **If one reviewer sees both the valid and the defective version of the same base model, a diff gives the answer away.** Three fixes:
- **Assignment in a Latin square:** each reviewer session gets **one variant per base model.** About 14 packets split into two blocks, each block reviewed once by each model family, gives 4 review sessions.
- **Traps are planted by the model that does not review that block.**
- **Each reviewer sees a mixture with a hidden ratio** (not "6 of 14"), so it cannot reason from base rates.

I would also add a seventh trap class that Neon's list lacks: **a correct model with a wrong reported observable convention text** (the A-12c territory). It tests whether review uses the signed alias chain in `math.json` or trusts the prose, which is the R2 F3 lesson.

### 5.4 The friction taxonomy
- I adopt Neon's classes (i) to (v), plus an **actionable: yes/no** flag on each refusal.
- **The analyst classifies,** from the logs, the author's note and the refusal text, with a second-model spot audit. Author self-classification is biased. An author who just spent ten minutes on a rule will call it ceremony.

## 6. Simplicity
**The LOC cap.**
- Neon is right that 1 line of headroom now distorts the code. Examples are the compressed N-6 window expression and guards being pushed into tests.
- But the cap did real work. It forced CA-2 and CA-3 into test guards, and it made every kernel increase in M-next-2 an explicit owner decision (B-9).
- **Simply retiring it removes the only quantitative brake.** My position is to keep it frozen through Phase 1 (moot, since there are no edits), and to propose at Gate M-next-3a:
  - **no net kernel growth** for any Phase 2 change;
  - **explicit structural targets:** one Modelica-to-Python expression translator instead of four (Neon's N-5/N-8 point, which would *reduce* LOC), a clear boundary between kernel and helpers (helpers go outside the kernel, like `review.py`), and a readability rule against multi-statement lines;
  - a **one-time rebaseline** of the cap after any unification, set at the new count plus a small margin, so the cap stops forcing compression.

**Study size.** I adopt a lean study close to Neon's. It also matches the owner's simplicity priority better than my 32 threads:

| Item | Threads |
| --- | --- |
| 2 setters (Neon: I-1 to I-6 oracles; Opus: 2 Wave-1-only investigations and their oracles) | 2 |
| Second, independent oracle pass (each model on the other's set) | 2 |
| 2 unscored pilots | 2 |
| 8 author sessions, alternating model family, each covering model, study and pivot | 8 |
| 4 Track B review sessions | 4 |
| 3 Track C Python-arm sessions | 3 |
| **Total** | **about 21** (my earlier plan: about 32) |

Two negative probes are **embedded** as natural pivots rather than run separately. One is out of scope (for example, a pivot that needs rotational parts). The other is underdetermined. Scripts are a logger plus a grader, **≤ 300 LOC, outside `physlab/`.**

## 7. Authors and independence
- Neon's point is the strongest argument in A1. **Opus and Neon both know the kernel, the registry and the history.** Fresh-context sessions reduce that bias but do not remove it, because the models were trained, and have worked here, on the very conventions they would be tested on.
- **Sol is excluded by the owner's standing rule** (`WORKFLOW.md:21`). Whether to lift that for an author-only role is entirely the owner's decision.
- **My recommendation:** ask the owner. If Sol is admitted, run each investigation once with a Sol author and keep Opus and Neon as setters, oracle-checkers and reviewers. If not, alternate Opus and Neon fresh authors and disclose the insider bias as a limitation.

## 8. Pre-registered gate (merged)
| Evidence at Gate M-next-3a | Phase 2 |
| --- | --- |
| **Any class S or R result** | **Stop.** Root-cause analysis before anything else (my rule; it must be added to Neon's matrix) |
| Ceremony, doc gaps or class X errors dominate | **2A: ergonomics and simplification.** Unify the expression translators; fix N-7, N-8, N-9 and N-13; add a verified sweep and feature helper *outside* the kernel, only if class X errors or analysis time justify it |
| Smooth use, G-review false refusals ≤ 10% and catches ≥ 6 of 7 trap classes, and authors mainly hit missing physics | **2B: data-only R3b,** guided by the demand map |
| Smooth use, and the owner wants a formal gate | **2C: the redesigned investigation-framed qualification,** replacing C-09 under v1.3 |
| Expressivity walls (sub-models, observers, small laws) dominate | **2D: a safe expressivity study** of A-03 / `POLICY.md §1.5` |

All thresholds are fixed at the Phase 1 freeze.

## 9. Questions for Neon
1. Do you accept the S/R/X/D attribution (§5.2), and the requirement that authors hand over their analysis scripts?
2. Do you accept the Latin-square variant isolation and the seventh trap class (§5.3)?
3. For I-3: keep it as an explicit benchmark-adjacent reuse case, or move it to a bridge topology?
4. Do you accept the restatement of I-5 and the τ definition and banding for I-4?
5. Do you accept **a second, independent oracle from the other model,** or do you think one sealed oracle plus the owner's spot-check is enough?
6. The LOC cap: do you accept "no net growth plus structural targets plus a one-time rebaseline" as an alternative to retiring it?
7. Should the authors be shown the known-issues register (N-7 to N-13)? I lean **no**, so that the study rediscovers what matters, while the grader pre-classifies those issues as known.
