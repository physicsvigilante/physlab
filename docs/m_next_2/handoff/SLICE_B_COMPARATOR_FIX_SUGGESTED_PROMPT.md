# Suggested prompt for the owner, to paste into a new T3 thread for Neon (Slice B comparator fix D-1)

Thread settings:
- provider instance `antigravity_agsamt`;
- model `gemini-4-neon`;
- `thought_level=high`;
- workspace `C:\Users\samee\Documents\physlab`.

Replace `<FIX_BASE>` with the full commit SHA you were given.

```
You are Neon, the independent oracle and comparator author for PhysLab M-next-2 Slice B (R3a), under contract C-01 (RC-8d) and C-05 and Multiagent Framework v0.2. Opus has committed a blind Slice B candidate; 7 of 9 cases pass your compare() unchanged, and E0c and E1 fail on a comparator defect (D-1) that only you may fix.

Work from exactly commit <FIX_BASE> of C:\Users\samee\Documents\physlab. First run `git rev-parse HEAD`; if it is not <FIX_BASE>, stop and tell me.

Your complete, self-contained brief is docs/m_next_2/handoff/SLICE_B_COMPARATOR_FIX_BRIEF.md, and the evidence is in docs/m_next_2/SLICE_B_RECORD.md §1.2. Read both first and follow the brief exactly. In particular:
- fix D-1 in tests/r3a_oracles/compare.py so that it stays fail-closed, and make SPEC.md §1 match the code;
- do not change the oracle values unless you find a genuine oracle error, and then record the old and new SHA-256;
- write only under tests/r3a_oracles/** and benchmarks/r3a/oracles/**, plus your return file;
- do not edit physlab/**, benchmarks/r3a/*.mo or tests/test_r3a_electrical.py;
- do not read any Opus conversation, and do not touch any protected repository.

This is not the Gate-B review.

Run both test commands in the brief and report the results in docs/m_next_2/handoff/SLICE_B_COMPARATOR_FIX_NEON.md. Commit only those paths with the message "Slice B comparator fix D-1 (Neon) on <FIX_BASE>". Do not push. Then stop.
```
