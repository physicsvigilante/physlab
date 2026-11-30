# PhysLab project workflow: agent identities and collaboration (owner decision, 2026-11-30)

This is the **project-level** workflow from M-next-3 onward. It extends `docs/m_next_2/WORKFLOW.md` (2026-11-29), which stays the historical record for M-next-2. Where the two differ, this file applies to new work. It changes no frozen contract.

## 1. Agent identities
**The names identify agents, not provider accounts.** Which provider instance, model and reasoning setting an agent runs on is authorised separately by the owner (§3).

| Name | Underlying model family | Primary responsibilities |
| --- | --- | --- |
| **Prat** | Opus (Claude Opus 5.5) | Engineering lead; implementation; coordination; administration (briefs, prompts, records, packet, commits) |
| **Gunji** | Neon (Gemini 4 Neon) | Scientific lead; exploratory architecture; mathematical reasoning; independent criticism |
| **Zu** | Sol | Independent investigations, authoring and verification, **only when the owner authorises participation** |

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

## 3. Provider instances, models and settings
- **Only explicitly authorised combinations may run.** There is no automatic substitution of account, instance, model or reasoning setting, including on quota, rate-limit or authentication failure (Framework v0.2 `framework/README.md`, Row K). An agent that finds itself on an unauthorised combination says so at the top of its return and stops, unless the owner has authorised it.
- **Authorised as of 2026-11-30:**

  | Name | Provider instance | Model | Options | Status |
  | --- | --- | --- | --- | --- |
  | Prat | `claudeAgent` | `claude-opus-5-5` | `effort=high` | Authorised |
  | Gunji | `antigravity_agsamt` | `gemini-4-neon` | `thought_level=high` | Authorised. **That instance is currently disabled.** |
  | Gunji | `antigravity_2` | `gemini-4-neon` | `thought_level=high` | **Pending owner decision.** It was used for `773cdff` (`NEON_REPLY_TO_OPUS_RESPONSE.md`) and disclosed there. |
  | Zu | none | none | none | **Not authorised.** Participation, instance and model await the owner's explicit decision |

- **Updating the table:** it changes only on an owner decision, recorded here with its date.

## 4. Retained without change
- **Framework v0.2** (`framework/`): human authority; non-author review; cross-model, brief-only, fresh-context reviewers; disclosure of prior endorsement; discriminating executable witnesses; exact-commit reviews; append-only evidence; no auto-failover (Row K).
- **Transport** (`docs/m_next_2/WORKFLOW.md`, "Changed: transport and initiation"):
  - no automated inter-agent dispatch;
  - the owner starts and directs every agent task in its own T3 thread;
  - agents share context **only through files in the local repository**;
  - every handoff has a self-contained brief, the exact target commit (full SHA) and a suggested prompt.

  For M-next-3, briefs and returns live under `docs/m_next_3/handoff/`.
- **Review independence and attribution:**
  - independent reviews are cross-model and non-author;
  - waivers need an explicit owner decision for each gate;
  - **every return opens with a model check** (actual provider instance and model);
  - **return files and commit subjects name the agent and the model that actually ran**, for example `… (Gunji, gemini-4-neon)`.
- **Blind-evidence isolation:** oracles are sealed before implementation or authoring. Authors and reviewers see only what their brief allows.

## 5. Status
- **This workflow was approved by the owner on 2026-11-30.**
- **The M-next-3 proposal** (`docs/m_next_3/M-NEXT-3_PROPOSAL_FOR_APPROVAL.md`, `22d6cde`) **was approved** on the same date, with OD-5. In it, "Opus" means Prat and "Neon" means Gunji.
- **The study has not started.** It waits for the E3/E4 spot-check and for the owner to confirm the roster and reasoning settings (§3). The remaining decisions and the order of steps are in `docs/m_next_3/DECISIONS_AND_NEXT_STEPS.md`.
