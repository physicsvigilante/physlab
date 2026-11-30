# M-next-3: investigation-first genuine-use study (synthesis for owner approval)

- **Prepared by:** Opus (coordination), on 2026-11-30.
- **Synthesises:**
  - `M-NEXT-3_PROPOSAL.md` (Opus);
  - `NEON_M_NEXT_3_PROPOSAL.md` (Neon);
  - `OPUS_RESPONSE_TO_NEON_PROPOSAL.md`;
  - `NEON_REPLY_TO_OPUS_RESPONSE.md` (`773cdff`);
  - the owner's rulings of 2026-11-30.
- **Status: APPROVED by the owner on 2026-11-30** (at `22d6cde`, together with OD-5 benchmark access). The study has **not** started; see `DECISIONS_AND_NEXT_STEPS.md`. This document supersedes the two first proposals wherever they differ. Here "Opus" means Prat and "Neon" means Gunji (`docs/WORKFLOW.md`).

## 1. Purpose
**Find out how the engine, frozen as it is after M-next-2, performs in genuine use** on open, practical physics investigations. The study measures:
- the investigations themselves;
- LLM authorability;
- access to governing equations;
- native Modelica composability;
- simplicity.

It does this **before** adding infrastructure or physical scope, and its evidence chooses Phase 2.

**Not in M-next-3:**
- C-09 qualification (deferred by an additive v1.3 addendum; §7);
- R3b;
- any kernel or registry change during Phase 1.

## 2. Roles (owner ruling, 2026-11-30)
| Who | Primary responsibility in M-next-3 |
| --- | --- |
| **Neon** | **Scientific investigation and exploratory architecture:** the design of investigations I-1 to I-6 and their sealed oracles; physics adjudication; the design of the G-review traps; the scientific analysis in the Phase 1 report; the analysis of the Phase 2 options |
| **Opus** | **Engineering, coding and coordination:** the author guide; the logger and grader scripts; every brief and prompt; the v1.3 addendum text; telemetry and grading runs; records and packet. Opus also sets I-7 and I-8 blind, as both agreed, so the battery has two setters. |
| **Owner** | Starts every thread; the E3/E4 spot-check; 2 battery spot-checks; all gate decisions; Sol and provider-account selection |

The cross-model rules are unchanged. Nobody reviews their own work. Sessions are fresh and brief-only. The model check applies as recorded in `WORKFLOW.md`.

## 3. Phase 1 design
### 3.1 Freeze
- `physlab/**`, including `allowlist.toml` and the pack, is **byte-identical to `9e07d06`** throughout Phase 1.
- Problems are logged, not fixed. Known issues N-7 to N-13 are pre-tagged for the analyst and **not shown to authors**.
- New material lives outside `physlab/`:
  - `docs/AUTHORING_GUIDE.md`, about 150 lines;
  - a logger and grader in `scripts/m3/`, **≤ 300 LOC**.

### 3.2 Track A: 8 open investigations
- **What the author gets:** the realistic question, the guide and the CLI. There are **no pre-named observables, symbol tables or stop times.**
- **Three steps in each:**
  1. **Model and governing equations:** quoted from `math.json`, with any `llm_derived` algebra kept separate.
  2. **Quantitative study:** a sweep, a threshold, a partition, or a non-final-value feature.
  3. **Structural pivot.**

| # | Investigation (setter) | Revision agreed |
| --- | --- | --- |
| I-1 | Electromagnetic launcher energy partition (Neon) | **Differentiated from benchmark E5** (for example inductive or spring-loaded). Grade the achieved share; accept the argmax as an interval. |
| I-2 | Motional-EMF melting threshold (Neon) | The **single explicit benchmark-adjacent case** (its base echoes E3). It measures adaptation of an existing example. |
| I-3 | Rectifier (Neon) | **A 4-diode full-wave bridge**, not E4's half-wave |
| I-4 | Gas-spring relaxation (Neon) | τ is defined in the sealed oracle; grade ω_ad/ω_iso and the peak `G*` within bands |
| I-5 | Two chambers with a divider (Neon) | Restated: equilibrium displacement versus heater voltage, and transient overshoot or time constant versus `C_v1/C_v2` |
| I-6 | Draining heated tank (Neon) | None |
| I-7, I-8 | Wave-1-only (Opus, blind to Neon), at least one using `equilibrium` | Not disclosed |

**Probes.** Two negative probes are embedded as natural pivots: one out of scope and one underdetermined. The author brief states that **any step may be underdetermined, out of scope or invalid, and must then be refused by disposition, not approximated.**

**Benchmarks.** Authors may read `benchmarks/` (OD-5). Seven of the eight investigations are topologically distinct from every benchmark.

### 3.3 Oracles and grading (selective second oracle, owner ruling)
- **Each investigation:** one sealed setter oracle with tolerance bands, committed by SHA-256 before authoring, plus analytical limit checks.
- **Spot-checks:** the owner spot-checks 2 investigations, one per setter.
- **An up-front second oracle on the 2 hardest cases** (provisionally I-3 and I-6). The other model computes it in a fresh session.
- **An on-demand blind second oracle on any discrepancy.** Whenever a verified answer disagrees with the sealed oracle, the other model recomputes from the question alone before the answer is classified.
- **Disclosed limitation:** an error shared by an author and the single oracle, on a case with no second oracle, can still go undetected. The two spot-checks and the analytical checks are the only guard there.
- **A mechanical grader** compares `answer.json` with the oracle bands. Authors hand over their analysis scripts and receipt paths, so analysis errors can be separated from model errors.

### 3.4 Attribution and the stop rule (Class R rule per the owner's ruling)
| Class | Meaning | Consequence |
| --- | --- | --- |
| **S** | The model is wrong in a way Verdict 1 should catch (physics, conservation, regime, numerics), yet it was accepted | **Immediate stop** and root-cause analysis |
| **R** | A Track A model that passed Verdict 1 carries an intent defect (a prompt value, boundary, horizon or convention), and G-review passed it | **1 occurrence:** binding at Gate M-next-3a (it blocks 2B/2C and forces a G-review root-cause analysis). **≥ 2:** halt mid-study. |
| **X** | The model is verified and right, but the author's analysis is wrong | Measured; it is the evidence for or against a verified feature helper |
| **D** | A correct refusal or disposition | Correct |

**Clarification:** misses on the **planted** Track B traps are *catch-rate data*, not Class R. Class R applies only to genuine Track A submissions.

### 3.5 Track B: live G-review calibration
- **Packets:** about 14, made from Track A models:
  - 8 valid;
  - about 6 with planted defects that pass Verdict 1, drawn from 7 trap classes:
    1. an observable sign flip;
    2. a wrong placement;
    3. an omitted non-SI conversion;
    4. an altered boundary or assumption;
    5. a wrong observable expression;
    6. a wrong horizon;
    7. a correct model with wrong `convention=` text inside `model.mo`.
- **Assignment:** a Latin square across 4 review sessions. Each reviewer sees **at most one variant of each base model**, at a hidden ratio. Traps are planted by the model that does not review that block.
- **Reviewers must cite** a `math.json` equation ID or alias chain in `evidence_anchor` for every finding.

### 3.6 Track C: 3 contrasts against Python/SciPy
I-2, I-3 and I-5 are re-run by fresh authors in unguarded Python, with the same three steps. The comparison covers silent-wrong exposure on pivots, drift between the stated equations and the code, and workflow effort, not a wall-time ratio.

### 3.7 Telemetry
- **Every call is logged.**
- **Friction classes,** assigned by the **analyst** (Neon) with an Opus spot audit:
  1. physics caught;
  2. documentation or convention gap;
  3. ceremony;
  4. numerical or grid friction;
  5. expressivity wall.

  Each refusal also gets an `actionable` flag. A rule is judged by what it prevents downstream, not only by what it catches directly.
- **Also recorded:**
  - the time split (authoring, verification, sweeps, post-processing, review);
  - the sizes of `math.json` and the review packets;
  - whether authors actually used `math.json`.

## 4. Sequence and cost
| Step | Content | Threads |
| --- | --- | --- |
| P0 | Your approval of this document; the v1.3 addendum; the E3/E4 spot-check (**recommended before P1**) | 0 |
| P1 | Guide, logger and grader (Opus); Neon's review of the guide for investigation-specific hints; 2 unscored pilots; setters seal oracles (Neon I-1 to I-6, Opus I-7 and I-8); up-front second oracles; your 2 spot-checks | 2 setter + 2 pilot + 1 second oracle |
| P2 | Track A authoring (8), then Track B review (4) and Track C (3), with on-demand second oracles as needed | 15 + n |
| P3 | Grading (script); the Phase 1 report (Neon leads the science, Opus the telemetry and grading) | 1 |
| **Total** | | **about 21** |

The guide and scripts are frozen after the pilots, and **before Opus sees any of Neon's oracle values.**

## 5. Gate M-next-3a (pre-registered)
| Evidence | Phase 2 |
| --- | --- |
| Any Class S, or Class R as in §3.4 | Root-cause analysis first; 2B and 2C are blocked |
| Ceremony, documentation gaps or Class X dominate | **2A** Ergonomics and simplification: unify the expression translators; N-7, N-8, N-9, N-13; a helper outside the kernel only if the evidence justifies it |
| Smooth use, G-review false refusals ≤ 10%, catches ≥ 6 of 7 trap classes, and authors mainly hit missing physics | **2B** Data-only R3b, guided by the demand map |
| Smooth use, and you want a formal gate | **2C** A redesigned, investigation-framed qualification that replaces C-09 |
| Expressivity walls dominate | **2D** A safe expressivity study (A-03 / `POLICY.md §1.5`) |

**The LOC policy is deferred to this gate** (owner ruling), to be decided on the Phase 1 evidence. The kernel stays at 3,224 throughout Phase 1.

## 6. Owner decisions
**Already decided (2026-11-30):**
- the investigation-first direction;
- Neon's Class R rule;
- selective second oracles;
- the LOC policy deferred to the gate;
- the role split.

**Requested now:**
1. **Approve** this Phase 1 design.
2. **Authors (your explicit decision):** whether Sol may act as an author only. **The fallback** is fresh Opus and Neon sessions, with the setter's model never authoring its own investigation and the insider bias disclosed. Neon strongly prefers Sol. I support asking, and state no further preference.
3. **Provider account for Neon sessions (your explicit decision):** Neon's last reply ran on `antigravity_2` (`agilawid`), because `antigravity_agsamt` is disabled. The model was `gemini-4-neon` in both cases. `WORKFLOW.md` names `antigravity_agsamt`, so either re-enable it or record `antigravity_2` as accepted.
4. **Confirm OD-5:** authors may read `benchmarks/`, with I-2 as the sole benchmark-adjacent case.
5. **Confirm the spot-check timing:** E3/E4 before P1 (recommended).

## 7. What changes on paper at approval
- **An additive `CONTRACT_v1.3_ADDENDUM.md`** (Opus drafts it, Neon reviews it):
  - C-09 is deferred to Phase 2 option 2C;
  - the Phase 1 freeze of `physlab/**` at `9e07d06`;
  - the role split;
  - the stop rule.
- **New backlog entry N-13:** the `equations.py:116` regex picks up function and constant names as variables. Confirmed by both models; to be fixed only in Phase 2.
