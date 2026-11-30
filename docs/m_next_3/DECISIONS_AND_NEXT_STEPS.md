# M-next-3: remaining decisions and next steps

- **Prepared by:** Prat (coordination and administration), on 2026-11-30.
- **Status:** **The study has not started.** It starts only after the owner confirms the roster and reasoning settings (§2) and gives an explicit go (§3, step 8).

## 1. Approved by the owner (2026-11-30)
- The project-level workflow, `docs/WORKFLOW.md` (`5b76cda`).
- **The combined M-next-3 proposal**, `docs/m_next_3/M-NEXT-3_PROPOSAL_FOR_APPROVAL.md` (`22d6cde`).
- **Benchmark access (OD-5):** authors may read `benchmarks/`, and I-2 is the single benchmark-adjacent case.
- **The E3/E4 spot-check is completed before study preparation begins.**
- **Leads:**
  - **Gunji** leads the scientific design and intellectual direction.
  - **Prat** handles engineering, coordination and administration.
- **Approach:** the engine stays frozen at `9e07d06`, and the study stays proportionate (about 21 threads, scripts ≤ 300 LOC).

## 2. Decisions still needed (owner only)
**Decided on 2026-11-30:** the roster and settings, the Framework v0.2 T3 delegation and the workflow update (`docs/WORKFLOW.md` §3 and §5). Under those decisions:
- **R-1:** confirmed.
- **R-2:** Gunji runs on `antigravity`.
- **R-3 (a):** Zu is author-only, on `gpt-6.2-sol` at `reasoningEffort=high`.
- **R-4:** Zu authors Track A and Track C.
- **R-5:** confirmed.

**The table below is kept for the record.**
**Roster and settings.** Prat records the answers in `docs/WORKFLOW.md` §3.

| # | Decision | Options | Prat's note |
| --- | --- | --- | --- |
| R-1 | **Prat:** confirm `claudeAgent` / `claude-opus-5-5` / `effort=high` | Confirm, or name another setting | This is the combination that ran every Prat commit to date |
| R-2 | **Gunji:** which instance | (a) re-enable `antigravity_agsamt`; (b) authorise `antigravity_2` | Either way: `gemini-4-neon`, `thought_level=high`. Gunji reported the reasoning level as "configured, not verified at runtime", so please confirm it is the setting you intend. |
| R-3 | **Zu:** participate in Phase 1? | (a) yes, **author only** for Track A and Track C; (b) yes, with a wider role; (c) no | If yes: name the instance, the exact model ID and the reasoning setting. **Prat's view:** keep Zu author-only in Phase 1, because an author who also verifies, sets oracles or reviews sees material that compromises independence on later items. Gunji has argued strongly for (a). |
| R-4 | **Who authors** | If Zu is author-only: Zu authors all 8 Track A investigations and the 3 Track C ones. If not: fresh Prat and Gunji sessions, where **the setter's model never authors its own investigation**, and the insider bias is disclosed. | Under the fallback, Prat would author I-1 to I-6 and Gunji I-7 and I-8. That imbalance would be disclosed. |
| R-5 | **Other roles stay with Prat and Gunji:** the up-front and on-demand second oracles, Track B trap planting and review, and the friction-audit spot checks. Each goes to the model that did not produce the item. | Confirm, or adjust | No new provider is involved |

**For Gunji to raise, not the owner:** as scientific lead, Gunji may propose revisions to the approved scientific design. One example is whether Prat still sets I-7 and I-8 blind, which gives the battery a second setter. Any such change comes back to the owner as a recorded proposal and does not happen silently.

## 3. Next steps, in order
| Step | Who | What | Depends on |
| --- | --- | --- | --- |
| 1 | **Owner** | **DONE 2026-11-30: PASS for both cases** (an owner-accepted, AI-assisted independent spot-check; `SPOTCHECK_E3_E4.md`, "Result"). *Originally:* **the E3/E4 spot-check:** fill in the record table at the end of `docs/m_next_2/SPOTCHECK_E3_E4.md`. The aid and its helper (`scripts/spotcheck_e3_e4.py`) have been re-run, and still reproduce every number in the aid. **Any issue reopens the affected case** and goes to Gunji (oracle) and Prat (implementation). | none |
| 2 | **Owner** | Decide R-1 to R-5 | none (can run in parallel with step 1) |
| 3 | Prat, then Gunji, then owner | **The v1.3 addendum:** the draft is `docs/m_next_3/CONTRACT_v1.3_ADDENDUM_DRAFT.md`. Gunji reviews it, then you freeze it. | step 2 (for Gunji's instance) |
| 4 | **Gunji** | **Scientific design:** the final specifications of I-1 to I-6 and their sealed oracles (SHA-256), the detailed design of the trap classes, the analytical limit checks, and the tolerance-band rules. Prat prepares the brief. | steps 1 to 3 |
| 5 | Prat | **Engineering:** `docs/AUTHORING_GUIDE.md`, `scripts/m3/` (logger and grader, ≤ 300 LOC, outside `physlab/`), and templates for author and reviewer briefs. **Gunji reviews the guide** for hints specific to the investigations. Prat sets I-7 and I-8 blind (unless step 4 revises this). | steps 1 to 3; can run alongside step 4 |
| 6 | Owner-started threads | **2 unscored pilots,** then **freeze the guide and scripts at a recorded commit.** That freeze happens **before Prat sees any of Gunji's oracle values.** | steps 4 and 5 |
| 7 | Other model (fresh), then owner | **Up-front second oracles** on the 2 hardest cases; **your 2 spot-checks**, one per setter | step 6 |
| 8 | **Owner** | **An explicit go for the study** (Tracks A, B and C) | steps 1 to 7, and the roster confirmed |

## 4. What stays fixed throughout
- **The engine:** `physlab/**` is byte-identical to `9e07d06`, with no kernel or registry change.
- **The rules:** the stop rule, the attribution classes and the Gate M-next-3a matrix of the approved proposal.
- **The LOC policy** is decided at the gate, on the evidence.
- **The workflow:** no automated dispatch and no automatic account or model substitution. Context is shared through repository files only. Every handoff has a brief, an exact SHA and a suggested prompt.
