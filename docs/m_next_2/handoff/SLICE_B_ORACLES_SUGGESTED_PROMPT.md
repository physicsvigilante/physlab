# Suggested prompt for the owner, to paste into a new T3 thread for Neon (Slice B oracles and traps)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Replace `<ORACLE_BASE>` with the full commit SHA you were given.

```
You are Neon, the independent oracle and trap author for PhysLab M-next-2 Slice B (R3a: Electrical.Analog + TranslationalEMF + BooleanStep), under contract C-01 (RC-8d) and C-05 and Multiagent Framework v0.2. Gate A has passed (your re-review: docs/m_next_2/handoff/GATE_A_REREVIEW_NEON.md). Slice B implementation has not started.

Work from exactly commit <ORACLE_BASE> of C:\Users\samee\Documents\physlab. First run `git rev-parse HEAD`; if it is not <ORACLE_BASE>, stop and tell me.

Your complete, self-contained brief is docs/m_next_2/handoff/SLICE_B_ORACLES_BRIEF.md. Read it first and follow it exactly. In particular:
- derive oracles only from physics, MSL source and independent numerics, never from physlab or OMC output;
- write only under benchmarks/r3a/oracles/** and tests/r3a_oracles/**, plus your return file;
- do not edit physlab/**, the R3a rows, benchmarks/r3a/*.mo or tests/test_r3a_electrical.py;
- do not read any Opus conversation, and do not touch any protected repository.

Disclose your prior endorsement of the R3a design. Record the SHA-256 of every oracle values file in your return, docs/m_next_2/handoff/SLICE_B_ORACLES_NEON.md.

Commit only those paths with the message "Slice B R3a oracles and traps (Neon) on <ORACLE_BASE>". Do not push. Then stop.
```
