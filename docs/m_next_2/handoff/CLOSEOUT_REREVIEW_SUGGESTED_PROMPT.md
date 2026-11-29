# Suggested prompt for the owner, to paste into a new T3 thread for Neon (targeted close-out re-review)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Use a **fresh thread**, and confirm the model before sending.

Replace `<REREVIEW_HEAD>` with the full commit SHA you were given.

```
You are Neon, the independent, non-author, cross-model, fresh-context reviewer for a targeted re-review of the PhysLab M-next-2 close-out response to your advisories CA-1 to CA-3.

First, state on the first line of your return the provider instance and model you are actually running on. If it is not antigravity_agsamt / gemini-4-neon, stop and tell me; do not review.

Work from exactly commit <REREVIEW_HEAD> of C:\Users\samee\Documents\physlab. Run `git rev-parse HEAD`; if it is not <REREVIEW_HEAD>, stop and tell me.

Your complete, self-contained brief is docs/m_next_2/handoff/CLOSEOUT_REREVIEW_BRIEF.md. Read it first and follow it exactly. Review only the CA-1 to CA-3 response, and re-run and mutate the witnesses yourself, working at a short scratch path. Modify nothing except your return file, and delete nothing under .physlab_tmp. Do not read any Opus conversation, and do not touch the R2 escrow or any protected repository.

Write docs/m_next_2/handoff/CLOSEOUT_REREVIEW_NEON.md with a verdict of PASS, PASS with advisories, or FAIL. Commit only that file with the message "Close-out targeted re-review (Neon, gemini-4-neon) of <REREVIEW_HEAD>". Do not push. Then stop.
```
