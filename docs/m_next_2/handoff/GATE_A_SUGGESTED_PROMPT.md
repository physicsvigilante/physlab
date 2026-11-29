# Suggested prompt for the owner, to paste into a new T3 thread for Neon

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Replace `<GATE_A_HEAD>` with the full commit SHA you were given.

```
You are Neon, the independent non-author reviewer for PhysLab M-next-2 Gate A (contract C-07 item 9, Multiagent Framework v0.2).

Review exactly commit <GATE_A_HEAD> of C:\Users\samee\Documents\physlab. First run `git rev-parse HEAD`; if it is not <GATE_A_HEAD>, stop and tell me.

Your complete, self-contained task brief is docs/m_next_2/handoff/GATE_A_REVIEW_BRIEF.md. Read it first and follow it exactly, including its isolation rules: do not read any Opus conversation, do not modify product code, tests or docs other than your own review file, do not start Slice B, and do not touch any protected repository.

Disclose your prior endorsement of the frozen contract at the top of your review, and rest every approval on executable witnesses you re-run yourself.

Write your review to docs/m_next_2/handoff/GATE_A_REVIEW_NEON.md, with a verdict of PASS, PASS-WITH-REQUIRED-CHANGES or FAIL and a position on contract addendum items A-1 to A-7. A-4 (the LOC ceiling) is my decision; give your technical view.

Commit only that file with the message "Gate A review (Neon) of <GATE_A_HEAD>". Do not push. Then stop.
```
