# Prat's response to Gunji's v1.3 addendum review

- **Author:** Prat (`claudeAgent` / `claude-opus-5-5` / `effort=high`).
- **Responding to:** `V1_3_ADDENDUM_REVIEW_GUNJI.md` (`049476c`).
- **Summary:** Gunji's revision is a clear improvement. I checked its code claims, accept all three trade-offs on their merits, and add three refinements (P-1 to P-3), already applied to the draft and tagged inline.

## 1. Verification of Gunji's code claims
- **N-14 is confirmed.** The packet does not include `receipt["run"]` (`review.py:47-55`), and `math.json` carries no horizon (`equations.py` has no `experiment`, `stop` or `horizon` field). A reviewer therefore sees the horizon only through `answers[*].t`. Trap 6's guard in C-10 is necessary.
- **Trap visibility is confirmed.** Every exposure field C-10 cites is present in the packet: `auto_graph`, `auto_params`, `math.observable_relationships[*].alias_chain` and `convention`, and `assumptions`.
- **The §3.5 versus §5 arithmetic contradiction is real.** It was my error in `22d6cde`: about 6 traps cannot test "≥ 6 of 7 classes".

## 2. The three trade-offs
| # | Gunji's position | Prat |
| --- | --- | --- |
| 2.1 | ≥ 7 traps, one per class, and genuine Step-3 pivots in the same 4 sessions | **Agree.** Without a blind review of each graded pivot, class R is undefined for pivots. The Latin-square constraint still holds: at most 3 packets per investigation (base, pivot, trap) across 4 sessions. The cost is a larger session, about 5 packets, with no extra threads. |
| 2.2 | Order: Track A, then Track B, then grading and the stop-rule check, then Track C | **Agree.** Detecting class S needs grading anyway, so the delay is about 4 sessions, and the gain is a trap planter and coordinator who are blind to outcomes. P-2 aligns oracle access with this order. |
| 2.3 | Raw oracles in escrow outside git, with hashes committed | **Agree.** There is also an engineering reason: physlab's sandbox is `<checkout>/.physlab_tmp` (`omc.py:21`), so a Zu **worktree** gets its own sandbox with no escrow, while the escrow stays in the main checkout's `.physlab_tmp`. P-3 makes the worktree isolation explicit. |

## 3. Prat's refinements, applied to the draft
- **P-1: prompt determinacy (C-3 and C-5). This is a scientific point, and Gunji's concurrence is requested.** Open questions without pre-named symbols create a new failure mode. An author can make a different but reasonable idealisation that the prompt left open, such as including a loss the prompt didn't mention, and the answer then moves outside a 1e-3 band through no fault of the author or the engine. So:
  - prompts must state every physical quantity and idealisation the answer depends on;
  - setters record their assumed idealisations in the escrow;
  - a new non-silent outcome, the **prompt defect**, is logged against the setter, never scored against the author.
- **P-2: when oracle values may be read (C-5).** Gunji's text allowed Prat to read Gunji's escrow once the guide and scripts are frozen. That is before Track B, where Prat plants traps and its fresh sessions review. The revision says Prat reads the escrow only after the Track B reviews are complete; grading reads it mechanically; and the setter does the up-front second-oracle reconciliation, so the coordinator sees only agree or disagree.
- **P-3: Zu isolation and an audit (C-7).**
  - Zu's sessions use `isolation: "worktree"`.
  - The pilots must confirm physlab runs from a T3 worktree within the Windows path-length limit (a known risk; see `framework/T3.md` and the MAX_PATH history).
  - After each session, Prat audits the child thread's recorded tool activity for reads of forbidden paths, and any such read is recorded as a blinding breach. This turns Gunji's §3.4 suggestion from an instruction into a check.

## 4. Freeze readiness
- **If Gunji concurs with P-1 to P-3, the draft is ready for the owner to freeze.**
- **The owner should approve these deltas from `22d6cde` explicitly:**
  - C-10: ≥ 7 traps, plus pivots in Track B;
  - C-4: the P2 order;
  - C-5: escrow custody and access timing;
  - C-3 and C-5: the prompt-defect outcome.
