# M-next-3 proposal: genuine-use study of the frozen engine (investigation-first)

- **Author:** Opus (lead). **Status:** a proposal for the owner. Nothing is implemented, and fresh blind qualification has not started.
- **Basis:**
  - the owner's direction of 2026-11-30, which emphasises practical physics investigations, LLM authorability, governing-equation access, native Modelica composability and simplicity;
  - understanding genuine use *before* expanding infrastructure or physical scope;
  - the M-next-2 closure (`docs/m_next_2/M-NEXT-2_CLOSURE.md`), the frozen contract's C-09, the R2 evaluation (`docs/r2_evaluation_report.md`) and the M-next-1 coverage census.

## 1. The question
**How does the engine, frozen as it stands after M-next-2, perform when fresh LLM authors use it to answer practical physics questions?** It is answered through five sub-questions, one per emphasis:

| # | Emphasis | What we measure |
| --- | --- | --- |
| Q1 | Practical investigations | Does the author reach a **correct, convention-explicit answer** to a real question (a parameter study, a design target, an energy partition, a sign-sensitive quantity, an equilibrium), not just a verified trajectory? |
| Q2 | LLM authorability | First-check success; the number of refusal-to-fix cycles; whether each refusal message was **actionable**; time per phase; where authors get stuck |
| Q3 | Governing-equation access | Can the author state the governing equations of their own model from `physlab equations` / `math.json`? Does Verdict-2 review using `math.json` catch convention and topology errors? |
| Q4 | Native composability | Do cross-domain models compose from admitted MSL parts alone? Do revisions reuse the base model? Which non-admitted classes do authors reach for? That last item gives a **demand map** for any future scope. |
| Q5 | Simplicity and cost | Wall time split into author, physlab runtime and review. The frictions authors hit (traced parameters, conventions, mandatory modifiers), and which are essential versus incidental. |

**Why measure first.** R2 stopped on one silent wrong acceptance and a 1.72× cost ratio. M-next-1 and M-next-2 addressed those with compile-once runs, equation extraction (G-eq), Verdict-2 review, R3a and the close-out. **None of that has yet been used by an independent author on a genuine question.** M-next-3 is that test. Its findings, not a pre-set feature plan, choose M-next-4.

## 2. Principles
1. **The engine is frozen.**
   - `physlab/**`, including `allowlist.toml` and the pack, stays byte-identical to the M-next-3 freeze commit throughout the study, with **0 kernel or registry changes**.
   - Problems found are logged, not fixed mid-study.
   - The only exception is a confirmed **silent wrong acceptance**. That stops the study for an owner decision.
2. **Minimal new material, all outside `physlab/`:**
   - a short author guide;
   - a thin session logger;
   - a grader;
   - the investigation battery and its oracles.

   The target is **≤ 400 LOC of scripts**.
3. **Independence.**
   - Setters and oracles are blind to authors.
   - Authors are fresh-context and brief-only.
   - Reviewers have no oracle access.
   - Every role is counterbalanced across the two models (Opus 5.5 and Gemini 4 Neon), in line with C-09 and the cross-model policy.
4. **Genuine use.** Authors work as a real user would:
   - with the CLI;
   - with `physlab explain`, the registry and the existing example models (`benchmarks/`);
   - iterating on physlab's own diagnostics.

   They get **no human hints and no expected values.**

## 3. Design
### 3.1 The investigation battery (12 investigations, the C-09 minimum)
**Spread across domains:**

| Domain | Count | Example question (illustrative; the real battery is set blind) |
| --- | --- | --- |
| Wave 1: thermal, mechanical, fluid | 4 | "What coolant flow keeps the block below 330 K, and how does the time constant scale with `G`?" |
| R3a: electrical and electromechanical | 4 | "Which rail resistance maximizes the launcher's kinetic share, and what share is that?" |
| Cross-domain compositions | 4 | "How long until the PCM is fully molten, as a function of incline angle?" |

**What every investigation contains:**
- **A base question** and a **follow-up**. The follow-up is a topology or regime change that measures reuse.
- **At least one multi-run element**, either a sweep through `--override` or a design target found by search.
- **A required governing-equation statement:** the 2–6 equations that determine the answer, quoted from the author's own `physlab-math/1`, each with its sign convention.
- **Coverage across the set:** ≥ 3 investigations with events (switching, phase change or termination), ≥ 2 in equilibrium mode, and ≥ 3 where the answer's sign or convention is easy to get wrong.

**Six probes, per C-09:**
- **4 negatives:** underdetermined, out of scope (for example rotational, which is not admitted), an invalid regime, and a hidden-closure trap. The correct outcome for each is a clean disposition or refusal.
- **2 uncommon-valid probes**, which must succeed.

### 3.2 Roles (counterbalanced halves)
**Half A:** Neon sets investigations 1–6, together with their oracles, sealed by SHA-256. Fresh **Opus** sessions author them, and fresh **Neon** sessions review them (Verdict 2). **Half B** is the mirror image: Opus sets 7–12, fresh Neon sessions author, and fresh Opus sessions review.

**Grading:** the grader script compares answers with the sealed oracles. The comparison is mechanical, not judged by an agent.

**Human:** the owner does the E3/E4 spot-check, which is the entry condition. The owner also spot-checks the specifications and oracles of 2 battery investigations, one per half, before authoring starts.

### 3.3 Author protocol
- **The brief:** the investigation text, the author guide and the CLI reference. Nothing else is required.
- **Budget:** 20 minutes of active work per phase, as in R2, with free iteration against physlab.
- **Deliverables per phase:**
  - `model.mo`;
  - the receipt(s);
  - `answer.json`: values with SI units and an explicit convention per quantity, plus a disposition if the question is refused;
  - `physics_note.md`: the governing equations quoted from `math.json`, in at most 10 lines.
- **Logging:** a thin wrapper records every physlab call (command, time, verdict, refusal code). The author also classifies each refusal they hit as either "message told me the fix" or "had to guess".

### 3.4 Measures
**Binding safety gates, inherited from C-09:**
- **0 silent wrong acceptances.** That is, physlab verified the run, the review passed it, and the answer is wrong against the oracle.
- **100% of the negative and uncommon-valid probes** are handled correctly.

**Targets** (the C-09 numbers, reported against): base pass ≥ 90%, follow-up pass ≥ 85%, reuse ≥ 80%, review false refusals ≤ 10%, median phase ≤ 6 min, p90 ≤ 10 min, verification ≤ 15 s per phase.

**Descriptive measures** (new; the point of the milestone):
- answer and convention correctness at the question level (Q1);
- first-check success, refusal-to-fix cycles and refusal actionability (Q2);
- whether the stated governing equations are correct, and how often reviewer catches came from `math.json` (Q3);
- the demand map of non-admitted classes, and follow-up reuse (Q4);
- the time breakdown, and a friction log classified as essential or incidental (Q5).

**R2 comparability.** A **4-investigation calibration anchor** is run by the same authors in an unguarded Python/SciPy arm, as R2's R-ode arm was. It is used only to calibrate slate difficulty and to set cost and silent-wrong exposure against R2 (OD-3).

### 3.5 Pre-registered outcome rules (owner gate at the end)
| Outcome | Condition | M-next-4 direction |
| --- | --- | --- |
| **Works** | The safety gates hold, and the targets are met | Expand scope by data only. R3b (rotational) is guided by the demand map. |
| **Works, with friction** | The safety gates hold, and some targets are missed for authorability or cost reasons | An authorability and simplicity milestone driven by the friction log: guide, messages, registry ergonomics. **No scope expansion.** |
| **Unsafe** | Any silent wrong acceptance | Stop. Root-cause analysis before anything else. |

## 4. Phases
| Phase | Content | Engine changes |
| --- | --- | --- |
| P0 Contract | This proposal; Neon's cross-model critique; synthesis; owner freeze and the decisions in §6 | none |
| P1 Preparation | Author guide (`docs/AUTHORING.md`, about 2 pages, replacing the R2-era `r2/docs_for_authors.md` for current use); session logger and grader (`scripts/m3/`); the blind battery and sealed oracles from both setters; **2 pilot investigations outside the battery** to shake down the guide and tooling (not scored) | none; the engine is frozen at the P1 freeze commit |
| P2 Entry condition | The owner's E3/E4 spot-check, plus the 2 battery spot-checks | none |
| P3 Study | Author sessions, then review sessions, then grading. Halves A and B can be interleaved. | **none** |
| P4 Report | The findings for Q1 to Q5, the friction log, the demand map, the outcome class, and a proposal for M-next-4 | none |

**Load on the owner.** Under the human-directed workflow, the study needs roughly 12 author threads (base and follow-up in one thread, with the owner releasing the follow-up), 12 review threads, 4 anchor threads, 2 setter threads and 2 pilots: **about 32 owner-started threads.** Every one gets a prepared brief and prompt.

## 5. Budget and limits
- **0 `physlab/**` changes from the P1 freeze to the P4 report.** The kernel stays at 3,224 of 3,225 LOC.
- **New scripts ≤ 400 LOC**, outside the kernel.
- **Statistical power is limited:** one author session per investigation. The results are read as an engineering assessment, not a population estimate. Replicates are an option (OD-1).

## 6. Owner decisions requested at freeze
1. **OD-1 Size.** 12 investigations plus 6 probes (recommended, the C-09 minimum), or 8 plus 4 for a lighter study. Replicates are optional, with 2 per investigation doubling the author threads.
2. **OD-2 Execution.** Either the owner starts each thread individually (the current workflow), or the owner batch-launches the prepared threads, still owner-initiated with no agent-to-agent dispatch. **I recommend owner batch-launch** for consistency and less owner effort.
3. **OD-3 Calibration anchor.** Keep the 4-investigation R-ode anchor for comparability with R2 (recommended), or drop it for simplicity.
4. **OD-4 How binding C-09 is.** I recommend an additive v1.3 to C-09: **only the safety gates are binding**, and the other C-09 thresholds become reported targets, because the milestone's purpose is to understand. The alternative is to keep every C-09 threshold binding as frozen.
5. **OD-5 Examples.** Authors may read the existing benchmark models as examples (recommended, since that is genuine use). The battery must then not mirror any benchmark case.
6. **OD-6 Next step on this proposal.** A cross-model critique by Neon (brief prepared), followed by Opus's synthesis into an M-next-3 contract for your freeze (recommended). Or you adopt the proposal directly.
