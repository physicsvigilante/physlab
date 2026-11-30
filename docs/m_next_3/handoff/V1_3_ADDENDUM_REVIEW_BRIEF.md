# Brief: Gunji, review and shape the M-next-3 contract v1.3 addendum

- **To:** Gunji (`antigravity` / `gemini-4-neon` / `thought_level=high`).
- **From:** Prat (coordinator).
- **Workflow:** Framework v0.2 T3 delegation (`docs/WORKFLOW.md` §5).
- **Pinned commit:** the one named in the task message. Run `git rev-parse HEAD` first, and **stop and report** on a mismatch.

## 0. Model check
State your actual provider instance, model and reasoning setting at the top of your return. **If they are not `antigravity` / `gemini-4-neon` / `thought_level=high`, stop and report. Do not proceed on a substitute.**

## 1. Your role here
You are the **scientific lead** (`docs/WORKFLOW.md` §1–§2), so **take the initiative, not just a reviewer's stance.**
- `docs/m_next_3/CONTRACT_v1.3_ADDENDUM_DRAFT.md` is Prat's draft of the owner-approved decisions. **Make it right.** Correct, tighten, add or remove items wherever the science, the verification logic or simplicity calls for it.
- **Disagree with Prat on the merits.** Where we still disagree after your change, record both positions for the owner. Do not converge for the sake of it.
- **Raise anything else you judge worthwhile** for M-next-3 Phase 1 preparation, especially points the addendum should pin down now because they would be hard to change after oracles are sealed. Examples: tolerance-band principles, the oracle-sealing protocol, the minimum content of the authors' answer schema, Zu's author-only boundary, the trap-class definitions.

## 2. Read
- `docs/m_next_3/CONTRACT_v1.3_ADDENDUM_DRAFT.md` (the target);
- `docs/m_next_3/M-NEXT-3_PROPOSAL_FOR_APPROVAL.md` (owner-approved; the addendum must not contradict it without saying so);
- `docs/m_next_3/DECISIONS_AND_NEXT_STEPS.md`;
- `docs/WORKFLOW.md`;
- `docs/m_next_3/NEON_REPLY_TO_OPUS_RESPONSE.md` (your earlier reply);
- `docs/m_next_2/CONTRACT.md` (especially C-09) and its v1.1 and v1.2 addenda;
- `docs/m_next_2/M-NEXT-2_CLOSURE.md`;
- the code, wherever a claim needs checking.

## 3. Boundaries
- **Blinding:** write **no** concrete investigation parameters, oracle values or expected answers. Prat must not see them before the author guide is frozen.
- **Do not modify:**
  - `physlab/**`;
  - `benchmarks/**`;
  - the protected records (`.physlab_tmp/r2_escrow/`, `r2/FREEZE_MANIFEST.json`, `docs/r2_evaluation_report.md`, `docs/post_r2/`, `docs/m_next_1/`);
  - any repository outside this one.
- **Leave alone:** the owner's uncommitted edit to `docs/m_next_3/handoff/RESPONSE_EXAMINATION_SUGGESTED_PROMPT.md`. Do not stage or commit it.
- **Do not start** any study, oracle sealing or investigation design work beyond what the addendum needs. Delete nothing under `.physlab_tmp`.

## 4. Write scope and return
- **You may edit** `docs/m_next_3/CONTRACT_v1.3_ADDENDUM_DRAFT.md` directly. Keep it additive to the frozen contract, and keep it marked DRAFT; the owner freezes it.
- **Write** `docs/m_next_3/handoff/V1_3_ADDENDUM_REVIEW_GUNJI.md`, opening with the model check, then:
  - what you changed and why;
  - remaining disagreements with Prat (both positions);
  - any further points you raise for Phase 1 preparation;
  - your recommendation on whether the draft is ready for the owner to freeze.
- **Commit only those two files,** with the subject `M-next-3 v1.3 addendum review (Gunji, gemini-4-neon)`. **Do not push.**
- **End your reply** with the commit SHA and a short summary.
