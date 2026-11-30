# M-next-2 Workflow: human-directed multiagent collaboration (owner decision, 2026-11-29)

This record changes **how** work moves between the two participants. It does **not** change the technical scope. The frozen contract `docs/m_next_2/CONTRACT.md` (git blob `a20640a2e169dfb831ca4a8b840b7b25b6b3bbb9`) stays byte-for-byte unchanged and authoritative.

## Retained without change
- Multiagent Framework v0.2 (`framework/`) for all technical, architectural and independent-verification principles:
  - non-author review;
  - cross-model, brief-only, fresh-context reviewers;
  - disclosure of prior endorsement;
  - discriminating executable witnesses;
  - exact-commit reviews;
  - append-only evidence;
  - no auto-failover (Row K).
- Roles, provider instances and settings (contract C-01):

  | Handle | Provider instance | Model | Options | M-next-2 roles |
  | --- | --- | --- | --- | --- |
  | `Opus` | `claudeAgent` | `claude-opus-5-5` | `effort=high` | Lead, implementation owner for Slices A and B, integration, handoff briefs |
  | `Neon` | `antigravity_agsamt` | `gemini-4-neon` | `thought_level=high` | Non-author reviewer; Slice B oracle and trap author; independent exact-commit reviewer for Gate A and Gate B |

- All other provider instances, including Sol, remain excluded.

## Changed: transport and initiation
1. **No automated inter-agent dispatch:**
   - no `delegate_task`, thread messaging or API-based orchestration between agents;
   - no account or provider substitution.
2. **The owner personally starts and directs every agent task,** each in its own T3 thread.
3. **Agents exchange information only through files in the local repository.** Briefs and returns live under `docs/m_next_2/handoff/`.
4. **At every handoff, the handing-over agent prepares:**
   - a **self-contained task brief** (a file under `docs/m_next_2/handoff/`), with no dependence on conversation history;
   - the **exact target commit** (full SHA) that the task is pinned to;
   - a **suggested prompt** for the owner to paste into the new thread.
5. **Fresh-context independence and blind evidence isolation are preserved.** Each brief states:
   - what the recipient may read;
   - what it must not read, for example author conversations, or oracles before an implementation exists;
   - where it writes its return;
   - that it must disclose any prior endorsement of the contract.

   A recipient that cannot comply reports that instead of proceeding.
6. **The receiving agent commits its return under its declared write scope** (contract C-01), or leaves it uncommitted for the owner to commit, as the brief instructs. The next step starts only on the owner's instruction.

## Review independence and attribution (added 2026-11-29, after Gate B)
- **The general policy is unchanged.** Every independent review (gate, close-out, qualification) is cross-model, non-author, brief-only and fresh-context, as Framework v0.2 and contract C-01/C-07 require. Opus's work is reviewed by Neon (`gemini-4-neon`).
- **Waivers are per decision.** Any departure needs an explicit owner decision naming the gate, with its limitations recorded in the contract addendum. The only waiver so far is **Gate B of M-next-2** (`CONTRACT_v1.2_ADDENDUM.md` B-8): the review was by a fresh-context Claude Opus 5.5 session in the Neon role.
- **Attribution rule.**
  - A return file and its commit subject name the model that **actually ran** the task, for example `GATE_B_REVIEW_FRESH_OPUS.md`, not only the role.
  - Every review brief opens with a **model check**: the reviewer states its actual provider instance and model at the top of its return. If those differ from the brief's recipient, it stops and tells the owner before reviewing.
- **Correction on record.** `ee7630f` ("Gate B review (Neon) …") was written by Claude Opus 5.5, as its own §0.1 and its `Co-Authored-By` trailer show. The file was renamed `handoff/GATE_B_REVIEW_FRESH_OPUS.md`, with an attribution banner; its body is verbatim.

## Mapping onto the contract (no technical change)
| Contract step | Who starts it | Transport |
| --- | --- | --- |
| Slice A implementation and prechecks (C-02, C-03, C-04, C-07 items 1–8) | Owner → Opus | This thread |
| Gate A independent exact-commit review (C-07 item 9) | Owner → Neon (fresh thread) | `handoff/GATE_A_REVIEW_BRIEF.md` + target SHA |
| Slice B oracles and traps (C-05), written before implementation | Owner → Neon (fresh thread) | brief prepared after Gate A passes |
| Slice B implementation, then the Gate B review | Owner → Opus, then Owner → Neon | briefs pinned to exact commits |

## Superseded for new work (2026-11-30)
From M-next-3 onward, the project-level workflow is `docs/WORKFLOW.md`. It names the agents Prat (Opus), Gunji (Neon) and Zu (Sol), and records their responsibilities and authorised provider instances. This file remains the record for M-next-2.
