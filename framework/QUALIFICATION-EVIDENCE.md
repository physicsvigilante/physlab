# Qualification evidence (Tests 1–7 and v0.2)

This document preserves the bounded historical qualification record (Tests 1 through 6, transcribed from the v0.1 bootstrap handoff record `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`, tree `37ffbef58f5ed52e6a14acb0c7d93bb559972f81`, blob `037693597d342d29e413777f5720c3eb83b99aad`), appends the bounded Test 7 autonomous-milestone qualification record, and records the v0.2 framework verification evidence.

> **Scope and evidentiary boundary:** Treat Tests 1–7 and v0.2 verification strictly as recorded bounded evidence from their observed environments, not as fresh re-execution and not as proof of machine, host, or provider behavior outside the observed runs. No Opticsim checkout is required to adopt or use this framework. *(Historical v0.1 authoring observation attributed to Neon: when authoring the Tests 1–6 sections, Neon transcribed the pinned bootstrap handoff without accessing the Opticsim repository or verifying its current filesystem state. In v0.2, Neon, Sol, and Opus read the Test 7 retrospective handoff and Test 7 milestone packet read-only.)*

For the generic playbook and kickoff flow, see [README.md](./README.md). For review, workspace safety, and failure-class recovery rules, see [REVIEW-RECOVERY.md](./REVIEW-RECOVERY.md). For T3 Code host mechanics, see [T3.md](./T3.md). For the operational templates, see [TEMPLATES.md](./TEMPLATES.md).

*Naming convention:* In this document, **Test 1** through **Test 7** name the qualification exercises, while **T3** is host shorthand strictly for **T3 Code** (as in [T3.md](./T3.md) and the source-recorded phrase "T3 browser witness").

---

## Qualification provenance

All historical test facts below are preserved from the pinned bootstrap handoff in the framework source repository (`DESIGN-HANDOFF.md` is outside the five-file playbook copy; a checkout of the framework source repository is optional when adopting the five playbook files). The historical local paths and T3 thread URIs below are preserved as **optional provenance** specific to the original qualification host and are not required to adopt or run the framework:

- **Pinned source-project Git object locator (optional source checkout):**
  - Object path: `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md` (design revision 1, agreed by Sol, Opus, and Neon)
  - Bootstrap commit SHA: `841f85745ec5070fef594f6d6beac9001cf1da7a`
  - Bootstrap tree SHA: `37ffbef58f5ed52e6a14acb0c7d93bb559972f81`
  - Source blob SHA: `037693597d342d29e413777f5720c3eb83b99aad`
  - Optional inspection command (when a checkout of the framework source repository is present): `git show 841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`
- **Historical qualification target repository (optional local provenance):** `C:/Users/samee/opticsim-multiagent-test` (separate from the framework repository; the source handoff mandated preserving all Opticsim worktrees, results, and unfinished edits, and noted that no Opticsim checkout is required to use the framework).
- **Test 6 integrated Git objects (optional local provenance):**
  - Integrated commit SHA: `fd84c213c270b9f7911abc3360f92b4bc224f6c4`
  - Integrated tree SHA: `d2530d9a775b4ff4c5a768bc1c241eb5d7b0e39f`
  - Local Test 6 evidence path: `test-artifacts/` inside the separate Test 6 worktree (recorded by reference only).
- **Recorded design sign-off threads (optional local T3 Code URIs from `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`):**
  - Opus design conversation: `t3-thread://v2/6ead4cec-7e7f-4033-98b5-642cdd3fc62b/thread:delegated-task:command%3Amcp%3Ac7f0e1f9-1aef-4655-93c1-1a679c8cc72e%3Adelegate-task%3Aa9003ab7-54be-4f12-9fd5-95e8ede68d4d`
  - Neon design conversation: `t3-thread://v2/6ead4cec-7e7f-4033-98b5-642cdd3fc62b/thread:delegated-task:command%3Amcp%3Ac7f0e1f9-1aef-4655-93c1-1a679c8cc72e%3Adelegate-task%3A4de68568-1222-48be-9b02-22517b0a6bdd`

---

## Tests 1–6 summary

| Test | Demonstrated in the observed environment | Boundary and caveats |
| --- | --- | --- |
| **Test 1** | Native cross-provider tasks ran concurrently in distinct Git worktrees at the same commit, with native return to the parent. | Configured values and provider runtime evidence were not uniformly equivalent. |
| **Test 2** | Retained threads carried context into later runs. The parent relayed independent proposals and received second-round replies. | New task records were created in the same threads. No peer-to-peer exchange was established. |
| **Test 3** | Opus delegated to Sol and Neon to Opus, each one additional native nested level with result delivery and preserved worktrees. | No deeper nesting or cross-project isolation was tested. |
| **Test 4** | A shared contract was signed before separate, overlapping contributions from the three agents, with disjoint files and scoped local commits. | Test and authoring tasks that depended on the core had honest standalone limits. |
| **Test 5** | Exact-commit circular review found two blocking issues. Authors corrected them and targeted re-reviews passed. Claude hit quota, retried after the reported reset, and a retained author session later failed authentication even with fresh context. Partial edits were preserved. | Full initial concurrency did not complete. Test 5 did not establish a numerical capacity limit or prove that concurrency caused the quota/auth failures, and did not establish that a new thread resolves auth. An authoring reviewer separately reported a T3 browser witness; attribute that report to the reviewer, without implying independent reproduction. |
| **Test 6** | Exact contribution ancestry and blob equality survived the local integration (`fd84c213c270b9f7911abc3360f92b4bc224f6c4`, tree `d2530d9a775b4ff4c5a768bc1c241eb5d7b0e39f`). Full suite 1,506 pass, one environment skip, focused checks 40/40, native Snell evidence, and byte-for-byte browser packaging. | The browser was not exercised in Test 6. Neither successful packaging nor agent agreement establishes teaching effectiveness. |

---

## Detailed per-test record and provenance

### Test 1 — Concurrent cross-provider worktrees

- **Observed:** Native cross-provider tasks ran concurrently in distinct Git worktrees at the same commit, with native return to the parent.
- **Limits:** Configured values and provider runtime evidence were not uniformly equivalent.
- **Provenance:** Recorded in `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`.

### Test 2 — Retained threads and parent-relayed multi-round exchange

- **Observed:** Retained threads carried context into later runs. The parent relayed independent proposals and received second-round replies.
- **Limits:** New task records were created in the same threads. No peer-to-peer exchange was established.
- **Provenance:** Recorded in `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`.

### Test 3 — One-level nested delegation

- **Observed:** Opus delegated to Sol and Neon delegated to Opus, each one additional native nested level with result delivery and preserved worktrees.
- **Limits:** No deeper nesting or cross-project isolation was tested.
- **Provenance:** Recorded in `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`.

### Test 4 — Shared contract and parallel disjoint slices

- **Observed:** A shared contract was signed before separate, overlapping contributions from the three agents, with disjoint files and scoped local commits.
- **Limits:** Test and authoring tasks that depended on the core had honest standalone limits.
- **Provenance:** Recorded in `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`.

### Test 5 — Exact-commit circular review, corrections, and failure recovery

- **Observed:** Exact-commit circular review found two blocking issues. Authors corrected them and targeted re-reviews passed. Claude hit quota, retried after the reported reset, and a retained author session later failed authentication even with fresh context. Partial edits were preserved.
- **Limits and caveats:**
  - Full initial concurrency did not complete.
  - Test 5 did **not** establish a numerical capacity limit or prove that concurrency caused the quota/auth failures.
  - Test 5 did **not** establish that a new thread resolves auth.
  - **Separate witness attribution:** An authoring reviewer separately reported a T3 browser witness. Attribute that report to the reviewer, without implying independent reproduction.
- **Provenance:** Recorded in `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`.

### Test 6 — Isolated local integration and combined verification

- **Observed:** Exact contribution ancestry and blob equality survived the local integration at commit `fd84c213c270b9f7911abc3360f92b4bc224f6c4` and tree `d2530d9a775b4ff4c5a768bc1c241eb5d7b0e39f`. Recorded verification totals:
  - Software full suite: 1,506 pass, one environment skip.
  - Focused checks: 40/40.
  - Domain/numerical evidence: native Snell evidence.
  - Packaging evidence: byte-for-byte browser packaging.
- **Limits and caveats:**
  - The browser was **not** exercised in Test 6.
  - Neither successful packaging nor agent agreement establishes teaching effectiveness.
- **Provenance:** Recorded in `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md`; the source handoff notes that the separate Test 6 worktree under `C:/Users/samee/opticsim-multiagent-test` contains the local evidence under `test-artifacts/`.

---

## Test 7 qualification evidence

Recorded from the read-only Test 7 retrospective handoff and milestone packet (`revs 1–8`) prepared 2026-11-25 after user acceptance of the experimental milestone (framework under test: `framework-v0.1` at commit `e9b907ee7b1984cd9509c81fd16d2e5b365b221e`, tree `e339d94ee274ad85870c9bab8b9d74a2aaef197f`; target project: Opticsim qualification repo at base `fd84c213c270b9f7911abc3360f92b4bc224f6c4`). No production publication or merge was authorized.

- **Accepted experimental integration:** branch `experiment/test7-integration`, commit `5f1da8a075b577f1cf0fb371dfc9dafaf01e6c3a`, tree `22a81a43c039aa23be39db5e32dc64eff044a955`.
- **Leadership & settings:** Opus lead (`claudeAgent` / `claude-opus-5-5` / `effort=medium`), Sol (`codex` / `gpt-6.2-sol` / `reasoningEffort=medium`), Neon (`antigravity` / `gemini-4-neon` / `thought_level=medium`). Host `executedModel` was `null` on all delegated runs in Test 7 (treated as Row G2); applied effort unexposed.
- **Autonomous execution & review effectiveness:** Blind first proposals recorded before exchange -> frozen contract (`v1`, revised additively to `v1.1`) -> three parallel slices (`fitter` Sol `47919015`, `capture` Neon `02f7e2ce`, `observables` Opus `e975747d`) -> 7 fresh review/re-review tasks catching 6 real defects across slice and integration levels, including a project-wide `app.js` provenance-chain pin failure (blocked capture `c9e2c18b`) and two status-precedence contract violations in the lead's own observables/integration code (`65cda6fd` Blocked, `cb86f53c` Blocked, `5f1da8a0` Pass — demonstrating that an earlier reviewer endorsing a design is not proof of correctness).
- **Evidence classes recorded at accepted head `5f1da8a0`:**
  - *Software:* `npm test` 1,535 tests (1,534 pass, 0 fail, 1 pre-existing Windows symlink-privilege skip), independently reproduced by Sol; browser bundle built cleanly.
  - *Domain / numerical:* Native closed-form optical witnesses (real/virtual lens, mirror, lens-mirror return, focal plane near-parallel, Snell-window apparent depth inside independent bracket `[15.0093, 15.0376]`, wide-fan aberration, and refusal/repeated-pass witnesses) within `1e-6 mm` ideal-optics tolerance.
  - *Live UI / hardware:* **not exercised** (bundle built only; no browser session).
  - *Human use:* **not exercised**.
- **Operational incident (Windows NTFS junction & ignored dependency):** Coordinator review briefs instructed creating a Windows directory junction `vendor -> <coordinator>/vendor` and cleaning up with `git worktree remove --force`. Force-removing a throwaway review worktree while the junction existed caused Git for Windows (`< 2.54`) to follow the junction and delete the coordinator's ignored `vendor/ray-optics` contents (no tracked files or Test 6 state were damaged). During the interruption, Neon and Sol also briefly linked to or read Test 6's protected `vendor/` read-only, exposing a protected worktree to the same failure mode. Recovered via protected-state verification, mid-run `steer` to the live reviewer, vendor re-copy from the pinned source, and unlink-first brief corrections. Directly motivated v0.2's [workspace and dependency safety](REVIEW-RECOVERY.md#8-workspace-and-dependency-safety) rules and Row L.
- **Observed T3 routes in Test 7:** `delegate_task` (`shared` and `worktree` isolation with native parent wakes), retained-thread corrections via `t3_thread_send`, mid-run `steer`, and a native same-provider Claude `Agent` subagent review.
- **Preserved dissent & product limits:** Sol's deferred dissent on full encounter-sequence grouping (same-side mixtures with different histories are not guaranteed refused); absolute millimetre tolerances (10 m range); sampled crossings <= 32, single emitter, Fresnel off; ahead/behind is not real/virtual image detection.

---

## v0.2 verification evidence

Recorded during the Multiagent Framework v0.2 collaborative reassessment (2026-11-25, branch `framework/v0.2-lead`, base `framework-v0.1` `e9b907ee7b1984cd9509c81fd16d2e5b365b221e`). All three authorized participants (`antigravity/gemini-4-neon/thought_level=high` lead/owner, `claudeAgent/claude-opus-5-5/effort=high`, `codex/gpt-6.2-sol/reasoningEffort=high`) contributed blind first proposals and Round 1 debate responses prior to implementation.

- **T3 Code `v0.1.11` provenance & telemetry observations:**
  - Inspected public `pingdotgg/t3code` at release tag `v0.1.11` (`59651c1761f6c63e9b6056839067066968e6a406`) alongside local server `0.1.11` (`t3 --version`, `t3_environment_read`), `git version 2.43.0.windows.1`, Node `v24.19.0`, and `orchestrator_capabilities`. Mapping the installed binary to `59651c17...` remains an explicit build-identity assumption.
  - Unlike Test 7, `v0.1.11` returned populated host `executedModel` (`gpt-6.2-sol` and `claude-opus-5-5`) on delegated tasks during v0.2; host applied-effort telemetry remains structurally absent (`packages/contracts/src/orchestratorMcp.ts` -> Row G2).
- **Gate 4a non-owner contract review:** Opus reviewed `contract-v0.2.md` v1.0 (`907cd119...`, `Blocked`: 6 major, 7 minor) and targeted re-reviewed v1.1 (`4b54989f...`, `Pass`: 0 blocking, 0 major; 3 minor refinements adopted).
- **Non-destructive Windows NTFS junction safe-cleanup verification (`[L]`):**
  - Environment: Windows PowerShell `Desktop 5.1.26100.9818`, `git version 2.43.0.windows.1`.
  - Scratch path disclosure: contract `C-11.5` initially named the conversation scratch path, which exceeded Windows' 260-character `MAX_PATH` inside `.git/objects/` on `git add`; the clean test ran under `$env:TEMP\v02-sentinel-test` (`C:\Users\samee\.t3\userdata\antigravity-tmp\ac0a3dfd6ddd\run-mx5hjC\v02-sentinel-test`, outside every real repository and worktree, and cleanly removed after `TEARDOWN_REPARSE_CHECK = 0`).
  - Setup: disposable Git repo (base `8097ee5e476bc2c0448aee3cba63be84d510dc05`) + linked worktree `disp-wt` containing BOTH a top-level junction (`vendor -> sentinel-top`) and a nested junction inside a real subdirectory (`real-sub\nested-cache -> sentinel-nested`).
  - Result: `Get-ChildItem -Force -Recurse -Attributes ReparsePoint` detected both junctions (`count = 2`, `LinkType = Junction`) without traversing or modifying targets; procedural stop refused removal while count > 0; deepest-first `cmd /c rmdir` unlinked both (`count = 0`); unforced `git worktree remove` removed the worktree cleanly (`RemainingWorktrees = 1`); external sentinel SHA-256 hashes matched byte-for-byte before and after (`8B2BFDDC8B73DDB35956747D661CA793798FE1E921E28FB8D414B6214EAB20F0` and `DE4BE0F3E6147A0B14FADE35DF2011C44019BA600DAAAD4E2741D9B05C584286`).
  - Fail-closed mock verification of the exact `T3.md` cleanup block (after Review A finding `A1`): verified removal aborts before `git worktree remove` on non-zero `rmdir` exit, surviving reparse point after rescan, missing external target, or SHA-256 mismatch, and proceeds only on the verified happy path.
  - Scope limit: destructive raw `git worktree remove --force` canary test and T3's native `worktreeRemoval.ts` removal were **not** executed (`[U]`; destructive canary omitted without separate user authorization).
- **Automated documentation, portability, and preservation checks (candidate `0e833a0a` and follow-on correction):**
  - Relative link & anchor checks across the five portable files + `DESIGN-V0.2.md`: 0 broken links (independently verified by Opus Review B: 144 links including fenced blocks, 0 broken; Sol Review A: 127 links, 0 broken; Sol Cold-Start Dry Run: 144 intra-bundle links, 0 broken).
  - Host-neutrality check on `README.md`, `TEMPLATES.md`, and `REVIEW-RECOVERY.md`: 0 T3 tool/field names or Windows shell commands (only documented `[T3.md]` pointers).
  - Tier 0 lightness: `Light kickoff` = 5 fields (`<= 5`), `Light handback` = 4 fields (`<= 4`).
  - Preservation: `DESIGN-HANDOFF.md` blob byte-identical (`037693597d342d29e413777f5720c3eb83b99aad`); `framework-v0.1` tag intact (`e9b907ee7b1984cd9509c81fd16d2e5b365b221e`); Tests 1–6 sections verbatim intact (`7,812` chars).
- **Independent candidate reviews & cold-start usability dry run (on candidate `0e833a0a2b7eff91714b7d209ebe3fa85e41fdec`, tree `db518f423e436e2cc67bef54fc773cb0a5548357`):**
  - *Review A (Sol, `codex`/`gpt-6.2-sol`/`reasoningEffort=high`, fresh session):* `Blocked` — 1 blocking (`A1` unconditional removal / post-removal target check in `T3.md` snippet, proved via mock execution), 3 major (`A2` `UsageLimitRecoveryWorker` eligibility & session-scoped `clientRequestId`, `A3` live `projectScripts.ts` override inspection, `A4` restored v0.1 G1/G2 safeguards), 2 minor (`A5`–`A6`). Verified all `[D]` claims against `v0.1.11` (`59651c17...`) with zero upstream leaks.
  - *Review B (Opus, `claudeAgent`/`claude-opus-5-5`/`effort=high`, fresh session):* `Blocked` — 1 major (`M-01` standby replacement after quota/auth failure contradicting strict Row K account-switch prohibition), 8 minor (`m-01`–`m-08`), 8 notes. Verified solo (`N=1`), Tier 2 pair, and multi-instance excluded-route walkthroughs, Test 7 Opticsim Git objects, and archived debate hashes.
  - *History-free cold-start dry run (Sol, `codex`/`gpt-6.2-sol`/`reasoningEffort=high`, fresh session given only the 5 portable files + synthetic Tier 2 mandate/packet; harness injected general workspace-memory note disclosed under §6):* Accurately identified `stale: pending targeted re-review` invalidation, refused excluded instance & self-review under Row C/F1/K, triggered Row L containment on an unsafe peer-worktree junction, and surfaced 5 usability refinements (`CS-1`–`CS-5`), all folded into the follow-on correction commit.
  - Targeted re-review verdicts on the follow-on correction commit are recorded in the v0.2 handback and durable milestone packet.

---

## Telemetry and settings verification caveats

The historical runs exposed gaps between configured settings and provider-reported execution telemetry:

- **Opus:** Executed model was exposed in several runs, while earlier Opus effort reports conflicted with configuration.
- **Neon:** Executed-model field was absent.
- **Cross-provider gap:** Consistent independent executed-model and applied-effort telemetry was **not** established.

Accordingly, [T3.md#verify-the-project-and-settings](./T3.md#verify-the-project-and-settings), [REVIEW-RECOVERY.md#5-recover-by-failure-class](./REVIEW-RECOVERY.md#5-recover-by-failure-class) (rows G1 and G2), and [TEMPLATES.md#handback](./TEMPLATES.md#handback) require recording configured settings separately from execution telemetry and its source, forbid claiming applied effort from configuration alone, treat blank/ambiguous/conflicting evidence as `unverified` with provenance where it does not establish a mismatch, and stop affected work for user escalation when credible evidence establishes a wrong selection.

---

## Unverified areas

The following capabilities and properties remain **unverified** after Tests 1–7 and v0.2 verification and must not be claimed from this record:

1. Direct peer-to-peer messaging between sibling agents via `t3_thread_send`.
2. Deeper nesting (beyond one additional native nested level).
3. Cross-project delegated worktrees and cross-project isolation.
4. Cross-machine repository transfer and linked environments.
5. Host-level applied-effort / applied-reasoning telemetry (structurally absent in T3 `v0.1.11`), executed-model telemetry for unobserved providers or host builds (for example, `antigravity`, or runs where `executedModel` is `null`), and cryptographic build identity of the installed T3 binary.
6. Delegated-worktree execution of `runOnWorktreeCreate` project setup scripts and `interactionMode: "plan"` as a host-enforced read-only guard.
7. Live `task_cancel`, `UsageLimitRecoveryWorker` auto-resume on delegated children, `t3_worktree_handoff`, `t3_thread_transfer` (`fork`/`merge_back`), idle compaction effects on retained owners, and live native T3 `worktreeRemoval.ts` junction handling on Windows.
8. Running two active authorized instances of the same provider concurrently in one milestone.
9. Broadly measured reliability or time savings (no time savings have been measured).
10. Live browser behavior in Tests 6–7 (not exercised) and teaching / human-use effectiveness.
11. Coupled physics-project pilots such as `mech_sb` (not inspected or piloted here; requires separate user authorization).
12. Machine, host, or provider behavior outside the observed runs.

---

## Preserved design decisions, alternatives, and dissent

To keep historical trade-offs and minority positions visible without silently rewriting them, the following positions recorded in `841f85745ec5070fef594f6d6beac9001cf1da7a:DESIGN-HANDOFF.md` are preserved:

- **Single versioned packet vs separate logs (Sol, Opus, Neon):** Opus replaced separate charter, decisions, and review records with Sol's single packet. Neon added history by pinning packet revisions and recording changes and dissent rather than silently rewriting them. A chat-only handoff is acceptable for small transient work, but unsuitable as the sole checkpoint for significant resumable work.
- **Concurrency cap vs operating guidance (Neon preference & evidentiary limit):** Neon kept risk-scaled review and dropped a hard concurrency cap, while still preferring to start with one or two cross-provider children as operating guidance. Agreed boundary: Test 5 did not establish a numerical capacity limit or prove that concurrency caused the quota/auth failures; start small and use actual host capacity rather than inventing a hard limit.
- **Failure decision table and history-free cold-start check (Opus preference):** Opus preferred a failure decision table and a genuinely history-free cold-start check; both fit the chosen design (see [REVIEW-RECOVERY.md#5-recover-by-failure-class](./REVIEW-RECOVERY.md#5-recover-by-failure-class) and [REVIEW-RECOVERY.md#6-cold-start-from-the-packet](./REVIEW-RECOVERY.md#6-cold-start-from-the-packet)). Agreed boundary: Test 5 did not establish that a new thread resolves auth; avoid blind retries and distinguish new provider context from a retained conversation.
- **Risk-based review and explicit non-goals:** The primary review pattern is risk-based, with circular review available when worthwhile. No forced consensus, required three-agent ritual, event store, custom scheduler, daemon, mandatory skill installation, or rigid per-project directory structure.
- **Expected overhead and deferred items:** Expected overhead is one concise front door ([README.md](./README.md)) and one packet ([TEMPLATES.md#milestone-packet](./TEMPLATES.md#milestone-packet)) for substantial work, plus focused independent review when justified. No time savings have been measured. Process automation, additional host guides beyond [T3.md](./T3.md), shared locks, and cross-machine pilots are deferred until regular use demonstrates a need.

---

## Evidence-to-framework traceability

| Recorded finding or limit | Actual framework rule | Reference |
| --- | --- | --- |
| Test 1 & telemetry caveats (configured != uniformly verified runtime telemetry; Opus effort conflict; Neon model absent) | Check `orchestrator_capabilities` before first `delegate_task` and pass `target.options`; separate configured settings from executed model/applied effort and source; stop on credible mismatch (row G1) or missing/unsupported setting (row K); report unexposed or ambiguous evidence as `unverified` (row G2) | [T3.md#verify-the-project-and-settings](./T3.md#verify-the-project-and-settings), [REVIEW-RECOVERY.md#5-recover-by-failure-class](./REVIEW-RECOVERY.md#5-recover-by-failure-class), [TEMPLATES.md#handback](./TEMPLATES.md#handback) |
| Test 2 (retained threads, parent-relayed exchange, no peer-to-peer proven) | Collect independent first proposals before exchange via parent/coordinator relay; record whether a run reused a conversation or began with fresh context; track pinned revisions, decisions, and dissent in one packet | [README.md#run-a-milestone](./README.md#run-a-milestone), [T3.md#dispatch-receive-results-and-recover](./T3.md#dispatch-receive-results-and-recover), [TEMPLATES.md#milestone-packet](./TEMPLATES.md#milestone-packet) |
| Test 3 (one nested level tested; cross-project isolation and cross-machine transfer untested) | Use native subagent vs `delegate_task` (`isolation: "worktree"`) appropriately; verify project record, Git root, `git-common-dir`, checkout mode, branch, base/tree, cleanliness, and remotes before writing (stop on mismatch, row E); verify linked environment and exact Git objects before cross-machine dispatch | [T3.md#choose-a-route-and-verify-the-checkout](./T3.md#choose-a-route-and-verify-the-checkout), [REVIEW-RECOVERY.md#5-recover-by-failure-class](./REVIEW-RECOVERY.md#5-recover-by-failure-class), [TEMPLATES.md#kickoff](./TEMPLATES.md#kickoff) |
| Test 4 (shared contract, disjoint slices, honest standalone limits) | Agree on a short frozen contract before substantial/parallel work; enforce disjoint write ownership and serialize intentional overlap with pinned dependency base; report standalone verification limits explicitly in handback | [README.md#run-a-milestone](./README.md#run-a-milestone), [REVIEW-RECOVERY.md#1-match-review-to-risk](./REVIEW-RECOVERY.md#1-match-review-to-risk), [TEMPLATES.md#kickoff](./TEMPLATES.md#kickoff), [TEMPLATES.md#handback](./TEMPLATES.md#handback) |
| Test 5 (exact-commit circular review, quota reset retry, retained-session auth failure even with fresh context, preserved partial edits, separate reviewer browser witness) | Commission fresh exact-commit review and author-owned follow-on corrections preserving original commits; recover by failure class (row B bounded retry after reset, row C auth operator recovery, row D fresh session without claiming retained context, row F1 absent reviewer stays pending, row H preserve dirty/partial work); cold-start from packet; attribute witness reports without implying independent reproduction | [REVIEW-RECOVERY.md#2-review-the-exact-object](./REVIEW-RECOVERY.md#2-review-the-exact-object), [REVIEW-RECOVERY.md#3-correct-and-re-review](./REVIEW-RECOVERY.md#3-correct-and-re-review), [REVIEW-RECOVERY.md#5-recover-by-failure-class](./REVIEW-RECOVERY.md#5-recover-by-failure-class), [REVIEW-RECOVERY.md#6-cold-start-from-the-packet](./REVIEW-RECOVERY.md#6-cold-start-from-the-packet), [T3.md#dispatch-receive-results-and-recover](./T3.md#dispatch-receive-results-and-recover), [TEMPLATES.md#review-finding](./TEMPLATES.md#review-finding) |
| Test 6 (ancestry and blob identity survived integration; software/domain/packaging vs unexercised browser & human-use) | Integrate full reviewed heads on an isolated branch; verify ancestry and blob equality; run fresh combined acceptance; report software, domain/numerical, live UI/hardware, and human-use evidence separately; escalate unresolved blockers and leave final acceptance to the human owner | [REVIEW-RECOVERY.md#4-integrate-and-run-combined-acceptance](./REVIEW-RECOVERY.md#4-integrate-and-run-combined-acceptance), [REVIEW-RECOVERY.md#7-escalate-and-hand-back](./REVIEW-RECOVERY.md#7-escalate-and-hand-back), [T3.md#dispatch-receive-results-and-recover](./T3.md#dispatch-receive-results-and-recover), [TEMPLATES.md#mandate](./TEMPLATES.md#mandate), [TEMPLATES.md#handback](./TEMPLATES.md#handback) |
