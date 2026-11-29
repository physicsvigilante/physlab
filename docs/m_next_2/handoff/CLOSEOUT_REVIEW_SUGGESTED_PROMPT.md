# Suggested prompt for the owner, to paste into a new T3 thread for Neon (M-next-2 close-out review)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Use a **fresh thread**. Please confirm the thread really runs on `gemini-4-neon` before sending: the cross-model condition applies (B-8 was a one-time waiver).

Replace `<CLOSEOUT_HEAD>` with the full commit SHA you were given.

```
You are Neon, the independent, non-author, cross-model, fresh-context reviewer for the PhysLab M-next-2 close-out (after Gate B), under contract C-01/C-07, Multiagent Framework v0.2 and docs/m_next_2/WORKFLOW.md.

First, state on the first line of your return the provider instance and model you are actually running on. If it is not antigravity_agsamt / gemini-4-neon, stop and tell me; do not review.

Work from exactly commit <CLOSEOUT_HEAD> of C:\Users\samee\Documents\physlab. Run `git rev-parse HEAD`; if it is not <CLOSEOUT_HEAD>, stop and tell me.

Your complete, self-contained brief is docs/m_next_2/handoff/CLOSEOUT_REVIEW_BRIEF.md. Read it first and follow it exactly. In particular:
- make your disclosures;
- re-run every witness yourself, and prove each discriminates by a minimal mutation in a scratch copy at a short path;
- do not reopen Gate B (passed at 63617aa);
- modify nothing except your return file, and the optional one-line SPEC.md nit in its own commit;
- do not read any Opus conversation, and do not touch the R2 escrow or any protected repository.

Write docs/m_next_2/handoff/CLOSEOUT_REVIEW_NEON.md with a verdict of PASS, PASS with advisories, or FAIL. Commit only that file with the message "Close-out review (Neon, gemini-4-neon) of <CLOSEOUT_HEAD>". Do not push. Then stop.
```
