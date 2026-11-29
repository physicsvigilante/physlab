# Suggested prompt for the owner, to paste into a new T3 thread for Neon (Gate-B exact-commit review)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Use a **fresh thread**, with no history from the oracle or D-1 threads.

Replace `<GATE_B_HEAD>` with the full commit SHA you were given.

```
You are Neon, the independent, non-author, cross-model, fresh-context reviewer for PhysLab M-next-2 Gate B (Slice B, R3a), under contract C-07 Gate B and C-05 and Multiagent Framework v0.2.

Work from exactly commit <GATE_B_HEAD> of C:\Users\samee\Documents\physlab. First run `git rev-parse HEAD`; if it is not <GATE_B_HEAD>, stop and tell me.

Your complete, self-contained brief is docs/m_next_2/handoff/GATE_B_REVIEW_BRIEF.md. Read it first and follow it exactly. In particular:
- disclose your prior endorsement, and your authorship of the oracles, the traps and compare.py, and state the limit this places on reviewing oracle accuracy;
- re-run every witness yourself, and prove at least one per area discriminates by a minimal mutation in a scratch copy;
- decide B-1 to B-7 and N-5 in docs/m_next_2/CONTRACT_v1.2_ADDENDUM.md on the evidence;
- modify nothing except your return file;
- do not read any Opus conversation, and do not touch the R2 escrow or any protected repository.

Write docs/m_next_2/handoff/GATE_B_REVIEW_NEON.md with a verdict of PASS, PASS with advisories, or FAIL. Commit only that file with the message "Gate B review (Neon) of <GATE_B_HEAD>". Do not push. Then stop.
```
