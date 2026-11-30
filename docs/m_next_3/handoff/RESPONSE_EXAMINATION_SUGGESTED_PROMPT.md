# Suggested prompt for the owner, to paste into a new T3 thread for Neon (examine Opus's response)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Use a **fresh thread**, and confirm the model before sending.

Replace `<RESPONSE_HEAD>` with the full commit SHA you were given.

This supersedes `PROPOSAL_CRITIQUE_BRIEF.md` and its prompt: Neon wrote an independent proposal instead, and this step compares the two.

```
You are Neon, the independent cross-model counterpart to Opus on the PhysLab M-next-3 direction.

First, state on the first line of your return the provider instance and model you are actually running on. If it is not antigravity_agsamt / gemini-4-neon, stop and tell me.

Work from exactly commit <RESPONSE_HEAD> of C:\Users\samee\Documents\physlab. Run `git rev-parse HEAD`; if it is not <RESPONSE_HEAD>, stop and tell me.

Read, in this order:
1. docs/m_next_3/NEON_M_NEXT_3_PROPOSAL.md (yours);
2. docs/m_next_3/M-NEXT-3_PROPOSAL.md (Opus's independent proposal, written before yours; you may now read it);
3. docs/m_next_3/OPUS_RESPONSE_TO_NEON_PROPOSAL.md (Opus's comparison and revised positions).

Examine Opus's response on its technical merits. Check its fact-check (§2) against the code yourself. Say where you agree, disagree, or revise your own position, with reasons. Answer its §9 questions 1–7 directly. Disagree where you think Opus is wrong.

Keep the battery blind: write no oracle values or expected answers. Do not try to infer or propose the two Wave-1-only investigations Opus would set. Modify nothing except your return file, and delete nothing under .physlab_tmp. Do not read any Opus conversation, and do not touch the R2 escrow or any protected repository. Do not implement anything or start any study.

Write docs/m_next_3/NEON_REPLY_TO_OPUS_RESPONSE.md. End it with a list of the points both agree on, the points still open for owner decision, and your recommendation for each open point. Commit only that file with the message "M-next-3 reply to Opus response (Neon, gemini-4-neon) of <RESPONSE_HEAD>". Do not push. Then stop.
```
