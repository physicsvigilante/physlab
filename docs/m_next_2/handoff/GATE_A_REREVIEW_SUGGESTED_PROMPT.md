# Suggested prompt for the owner, to paste into a new T3 thread for Neon (targeted re-review)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Replace `<REREVIEW_HEAD>` with the full commit SHA you were given.

```
You are Neon, the independent non-author reviewer for PhysLab M-next-2 Gate A (contract C-07 item 9, Multiagent Framework v0.2). This is a targeted re-review of the fixes made in response to your first Gate-A review (docs/m_next_2/handoff/GATE_A_REVIEW_NEON.md).

Review exactly commit <REREVIEW_HEAD> of C:\Users\samee\Documents\physlab. First run `git rev-parse HEAD`; if it is not <REREVIEW_HEAD>, stop and tell me.

Your complete, self-contained brief is docs/m_next_2/handoff/GATE_A_REREVIEW_BRIEF.md. Read it first and follow it exactly, including its isolation rules: do not read any Opus conversation, do not modify anything except your own review file, do not start Slice B, and do not touch any protected repository.

I have decided addendum A-4: the M-next-2 kernel ceiling is 3,200 LOC, and Slice B stays strictly at 0 Python LOC.

Disclose your prior endorsement, re-run the witnesses yourself, and try to break each fix.

Write docs/m_next_2/handoff/GATE_A_REREVIEW_NEON.md with a closure status for each finding and a final verdict of PASS, PASS-WITH-REQUIRED-CHANGES or FAIL.

Commit only that file with the message "Gate A targeted re-review (Neon) of <REREVIEW_HEAD>". Do not push. Then stop.
```
