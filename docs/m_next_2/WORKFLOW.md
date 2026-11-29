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

## Mapping onto the contract (no technical change)
| Contract step | Who starts it | Transport |
| --- | --- | --- |
| Slice A implementation and prechecks (C-02, C-03, C-04, C-07 items 1–8) | Owner → Opus | This thread |
| Gate A independent exact-commit review (C-07 item 9) | Owner → Neon (fresh thread) | `handoff/GATE_A_REVIEW_BRIEF.md` + target SHA |
| Slice B oracles and traps (C-05), written before implementation | Owner → Neon (fresh thread) | brief prepared after Gate A passes |
| Slice B implementation, then the Gate B review | Owner → Opus, then Owner → Neon | briefs pinned to exact commits |
