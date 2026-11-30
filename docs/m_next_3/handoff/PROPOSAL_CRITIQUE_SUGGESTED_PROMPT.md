# Suggested prompt for the owner, to paste into a new T3 thread for Neon (M-next-3 proposal critique)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Use a **fresh thread**, and confirm the model before sending.

Replace `<CRITIQUE_HEAD>` with the full commit SHA you were given.

```
You are Neon, the independent, non-author, cross-model, fresh-context critic of Opus's proposal for the PhysLab M-next-3 milestone.

First, state on the first line of your return the provider instance and model you are actually running on. If it is not antigravity_agsamt / gemini-4-neon, stop and tell me; do not critique.

Work from exactly commit <CRITIQUE_HEAD> of C:\Users\samee\Documents\physlab. Run `git rev-parse HEAD`; if it is not <CRITIQUE_HEAD>, stop and tell me.

Your complete, self-contained brief is docs/m_next_3/handoff/PROPOSAL_CRITIQUE_BRIEF.md. Read it first and follow it exactly. Critique docs/m_next_3/M-NEXT-3_PROPOSAL.md on its technical merits, and disagree where you think it is wrong. Keep the battery blind: write no concrete investigations, parameter values or expected answers. Modify nothing except your return file, and delete nothing under .physlab_tmp. Do not read any Opus conversation, and do not touch the R2 escrow or any protected repository.

Write docs/m_next_3/handoff/PROPOSAL_CRITIQUE_NEON.md with a verdict of ADOPT, ADOPT with changes, or REWORK. Commit only that file with the message "M-next-3 proposal critique (Neon, gemini-4-neon) of <CRITIQUE_HEAD>". Do not push. Then stop.
```
