# PhysLab project workflow: agent identities and collaboration (owner decision, 2026-11-30)

This is the **project-level** workflow from M-next-3 onward. It extends `docs/m_next_2/WORKFLOW.md` (2026-11-29), which stays the historical record for M-next-2. Where the two differ, this file applies to new work. It changes no frozen contract.

## 1. Agent identities
**The names identify agents, not provider accounts.** Which provider instance, model and reasoning setting an agent runs on is authorised separately by the owner (§3).

| Name | Underlying model family | Primary responsibilities |
| --- | --- | --- |
| **Prat** | Opus (Claude Opus 5.5) | Engineering lead; implementation; coordination; administration (briefs, prompts, records, packet, commits) |
| **Gunji** | Neon (Gemini 4 Neon) | **Formally retired (owner, 2026-11-30).** Formerly scientific lead; historical records keep its name. |
| **Zu** | Sol | **Scientific lead and exploratory architecture (owner, 2026-11-30, after Phase 1)**: mathematical reasoning, independent criticism, investigations and verification. |
| **Pro** | ChatGPT Pro (OpenAI) | **Continuing independent scientific and architectural adviser (owner, 2026-11-30).** Assesses and challenges proposals. It does not implement and is not dispatched by Prat. |

**Pro's channel.** The shared channel with Pro is the private GitHub repository `physicsvigilante/physlab`: its issues and comments, which reference committed documents.
- Every contribution starts with an attribution line naming the agent and the model that actually ran, for example `**Prat** (claude-opus-5-5)`. A comment posted through the owner's account still carries its author's attribution line.
- Substantive positions that the project adopts are also committed as repository documents (§2).

**Earlier names.** In documents written before 2026-11-30, `Opus` means Prat and `Neon` means Gunji. Historical files are not renamed.

## 2. Authority and collaboration
- **The owner retains authority over:**
  - which agents participate;
  - delegation permissions;
  - provider instances, models and reasoning settings;
  - all final project decisions.
- **Prat coordinates but has no intellectual authority** over Gunji or Zu. Coordination means preparing briefs, pinning commits, keeping records and proposing sequence. It does not mean deciding technical or scientific disputes.
- **Primary responsibility is not exclusive.** Every agent challenges every other on technical and scientific merits. Disagreements are recorded with reasons and left for the owner where they remain open, not smoothed over for consensus.
- **Substantive collaboration:** proposals, critiques and replies are written as standalone repository documents that the other agents can examine and answer.
- **Zu takes intellectual initiative** (Gunji until its retirement on 2026-11-30). Zu proposes, investigates and redirects; it does not merely review Prat's proposals. Prat and Zu pursue substantive scientific and architectural disagreements **whenever either judges it worthwhile.** There are no fixed debate rounds and no forced agent rotation.
- **Minimal ceremony.** Keep only the administration that protects independence, blinding, attribution and the owner's gates.

## 3. Provider instances, models and settings
- **Only explicitly authorised combinations may run.** There is no automatic substitution of account, instance, model or reasoning setting, including on quota, rate-limit or authentication failure (Framework v0.2 `framework/README.md`, Row K). An agent that finds itself on an unauthorised combination says so at the top of its return and stops, unless the owner has authorised it.
- **Authorised (owner decision, 2026-11-30; this replaces the earlier table):**

  | Name | Provider instance | Model | Options | Scope |
  | --- | --- | --- | --- | --- |
  | Prat | `claudeAgent` | `claude-opus-5-5` | `effort=high`, `fastMode=false` | Coordinator, engineering lead, coder, administrator |
  | Gunji | `antigravity` | `gemini-4-neon` | `thought_level=high` | **Formally retired** (owner, 2026-11-30, end of M-next-3 Phase 1). No further tasks. |
  | Zu | `codex_codex_personal_cli` | `gpt-6.2-sol` | `reasoningEffort=high` | **Scientific and exploratory architectural lead** (owner, 2026-11-30, after Phase 1); formerly the M-next-3 blind author |

- **Superseded entries:** `antigravity_agsamt` and `antigravity_2` are no longer authorised for Gunji. `antigravity_2` was used, with disclosure, for `773cdff`.
- **One account per model family.** At authorisation, `orchestrator_capabilities` showed one enabled instance per family: `claudeAgent`, `antigravity` and `codex_codex_personal_cli`.

- **Updating the table:** it changes only on an owner decision, recorded here with its date. Latest update: 2026-11-30 (`docs/m_next_3/GATE_M3A_DECISION.md`): Gunji retired; Zu leads at `reasoningEffort=high`.

## 4. Retained without change
- **Framework v0.2** (`framework/`): human authority; non-author review; cross-model, brief-only, fresh-context reviewers; disclosure of prior endorsement; discriminating executable witnesses; exact-commit reviews; append-only evidence; no auto-failover (Row K).
- **The local repository remains the shared record.** Every brief, return, proposal and decision is a committed file, and briefs and returns for M-next-3 live under `docs/m_next_3/handoff/`.
- **Review independence and attribution:**
  - independent reviews are cross-model and non-author;
  - waivers need an explicit owner decision for each gate;
  - **every return opens with a model check** (actual provider instance and model);
  - **return files and commit subjects name the agent and the model that actually ran**, for example `… (Gunji, gemini-4-neon)`.
- **Blind-evidence isolation:** oracles are sealed before implementation or authoring. Authors and reviewers see only what their brief allows.

## 5. Transport: Framework v0.2 T3 delegation (owner decision, 2026-11-30)
This **replaces** the human-directed transport of 2026-11-29 (no automated dispatch; the owner starts every thread).

**Delegation.** Prat, the persistent coordinator in its T3 thread, delegates directly with `delegate_task`, following `framework/T3.md`:
- an explicit `providerInstanceId`, `model` and `target.options` exactly as in §3, re-checked with `orchestrator_capabilities` before the first dispatch in a thread and after any error;
- a self-contained brief, pinned to an exact commit.

**Independence.**
- Anything that must be independent or blind runs in a **fresh, brief-only child.**
- A follow-up with `t3_thread_send` continues an exchange with the same child. It is **not** an independent review.
- Debate between Prat and Gunji may use either, at the agents' judgment.

**Blinding.** Tasks that seal oracles return **hashes only.** Prat does not read oracle values until the author guide and scripts are frozen. Authors (Zu) receive only their brief.

**Commits.** Children commit locally within their stated write scope, with the agent and model in the subject. **Pushing stays with the owner.**

**Failures.** On quota, authentication or availability failures there is no substitution. The affected task stops, and Prat reports to the owner (Row K).

**Owner gates are retained:**
- freezing the v1.3 addendum;
- the explicit go for the study;
- the Gate M-next-3a decision;
- any change to the roster, the settings or delegation permissions.

## 6. Status
- **This workflow was approved by the owner on 2026-11-30.**
- **The M-next-3 proposal** (`docs/m_next_3/M-NEXT-3_PROPOSAL_FOR_APPROVAL.md`, `22d6cde`) **was approved** on the same date, with OD-5. In it, "Opus" means Prat and "Neon" means Gunji.
- **The E3/E4 spot-check is complete:** PASS (`docs/m_next_2/SPOTCHECK_E3_E4.md`).
- **Roster and settings were confirmed** on 2026-11-30 (§3).
- **The study has not started.** Preparation begins with the review of the v1.3 addendum. The order of steps is in `docs/m_next_3/DECISIONS_AND_NEXT_STEPS.md`.
