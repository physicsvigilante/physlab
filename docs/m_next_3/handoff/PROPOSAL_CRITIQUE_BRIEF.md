# Handoff brief: cross-model critique of the M-next-3 proposal

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as the non-author, cross-model, brief-only, fresh-context critic.
**Initiated by:** the owner, in a new T3 thread. **Prepared by:** Opus, who wrote the proposal. This brief is self-contained.

## 0. Model check (first line of your return)
State the provider instance and model you are actually running on. **If it is not `antigravity_agsamt` / `gemini-4-neon`, stop and tell the owner.**

## 1. Target and context
- **Commit:** `CRITIQUE_HEAD`, from the owner's prompt. Check `git rev-parse HEAD` first.
- **Document under critique:** `docs/m_next_3/M-NEXT-3_PROPOSAL.md`.
- **Background you may read:**
  - `docs/m_next_2/M-NEXT-2_CLOSURE.md` (status, limitations, backlog, §7 direction);
  - `docs/m_next_2/CONTRACT.md` (especially C-09) and its v1.1 and v1.2 addenda;
  - `docs/r2_evaluation_report.md` (read-only; protected);
  - `docs/m_next_2/WORKFLOW.md` (review independence and the model check);
  - the CLI (`python -m physlab --help`, `physlab explain`, `physlab equations`) and `physlab/allowlist.toml`, to judge what is authorable today.
- **The owner's direction** (2026-11-30): emphasise practical physics investigations, LLM authorability, governing-equation access, native Modelica composability and simplicity, and **understand how the current engine performs in genuine use before expanding its infrastructure or physical scope.** No implementation and no fresh blind qualification have started.

## 2. What to critique
Judge the proposal on its technical merits. **Disagree where you think it is wrong**; a critique that only agrees is not useful.
1. **Does it answer the owner's question?** Do Q1 to Q5 and the descriptive measures actually reveal genuine-use performance? Is anything important missing, or is anything measured that does not matter?
2. **The frozen-engine rule.** Is "0 `physlab/**` changes, log don't fix, stop only on a silent wrong acceptance" right? Is the stop rule too strict or too loose? Should any backlog item (N-7, N-8, N-9, N-11, N-12) be fixed *before* the freeze, so the study does not just rediscover it?
3. **Independence and bias.**
   - The setter/author/reviewer counterbalancing across Opus and Neon (§3.2). Does the reviewer for a half share a model with that half's setter, and does that matter?
   - Can a mechanical grader fairly score convention-explicit answers (signs, reference directions, units, dispositions)? What answer schema would make that robust?
   - The leakage risk of OD-5 (authors may read `benchmarks/`).
4. **The battery.** Is 12 + 6 (C-09 minimum) adequate for an engineering assessment? Are the coverage rules (events, equilibrium, sign-sensitive cases, cross-domain) the right ones? Is the base/follow-up structure a good test of reuse?
5. **Outcome rules (§3.5).** Are they well posed and pre-registrable? Are there outcomes they do not cover (for example, the gates hold but answers are often wrong because of *author* error that physlab could not have caught)?
6. **Simplicity and cost.** Is about 32 owner-started threads and ≤ 400 LOC of scripts proportionate? What would you cut? Is the R-ode calibration anchor (OD-3) worth its cost?
7. **OD-1 to OD-6.** Give your position on each, with reasons.

## 3. Blinding (important)
You may later **set half of the battery** (Half A) under blind-oracle rules, and Opus would then author it. So:
- **Do not write concrete battery investigations, parameter values or expected answers in your return.** Opus will read it.
- Abstract categories and coverage rules are fine.
- If you do give a concrete example to make a point, it is **burned**: it must not be used in the battery.

## 4. Boundaries and environment
- **Write only your return file.** Modify no other file, including the proposal.
- Do not read any Opus conversation. Do not touch the R2 escrow (`.physlab_tmp/r2_escrow/`), `r2/FREEZE_MANIFEST.json`, `docs/r2_evaluation_report.md`, `docs/post_r2/`, `docs/m_next_1/`, or any protected repository.
- If you run anything, put scratch under `.physlab_tmp/m_next_3/neon_critique/`. Delete nothing under `.physlab_tmp`.

## 5. Return
- Write `docs/m_next_3/handoff/PROPOSAL_CRITIQUE_NEON.md`, opening with the model-check line, then:
  - an assessment for each §2 item;
  - findings ranked **must change**, **should change** or **consider**, each with the proposal section it concerns and a concrete alternative;
  - your position on OD-1 to OD-6;
  - an overall verdict: **ADOPT**, **ADOPT with changes** or **REWORK**.
- Commit only that file, with message `M-next-3 proposal critique (Neon, gemini-4-neon) of <CRITIQUE_HEAD>`. **Do not push.** Then stop.
