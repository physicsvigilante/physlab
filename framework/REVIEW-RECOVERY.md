# Review, safety, and recovery

This file covers risk-matched collaboration and review, exact-object verification and corrections, isolated integration, failure-class recovery, cold starts, escalation, and host-neutral workspace and dependency safety. It is strictly provider-neutral and host-neutral. Host-specific mechanics and OS shell procedures live in [T3.md](T3.md). Operational record schemas live in [TEMPLATES.md](TEMPLATES.md) and are linked without repeating field tables. Correctness definitions, protected records, and required evidence come from the target project's policy.

Roles used below:

- **User**: the human acceptance owner named in the [Mandate](TEMPLATES.md#mandate). Sets objectives, the Authorized Roster and settings, repository permissions, continuity authority, and final acceptance.
- **Lead** (also called coordinator): coordinates the milestone across work areas by evidence and contract; does not outrank owners or reviewers. Any authorized participant can hold this role. Architectural continuity across milestones belongs to the target project's [Architecture record](TEMPLATES.md#architecture-record) (or project policy) and its recorded **subsystem owner**, not to the milestone lead's coordination authority.
- **Technical / Implementation Owner** (also called author): owns a coherent vertical slice or subsystem and its branch, and owns follow-on corrections to that work. One participant may hold both Lead and Technical Owner when authorized.
- **Reviewer / Verifier**: assesses an exact object it did not author, without modifying the owner's branch.

## 1. Match review to risk

Select the operating tier when scoping the work (summarized in [README.md#operating-tiers](README.md#operating-tiers)) and record it in the [Milestone packet](TEMPLATES.md#milestone-packet) (for Tiers 1–2). Project policy may require a higher tier for specific paths or change classes. If owner and lead disagree on the tier for a material change, the user decides.

| Tier | Typical work | Minimum review & contract gates | Acceptance evidence |
| --- | --- | --- | --- |
| **Tier 0 — Routine** | One owner, reversible, localized, no interface/contract/protected-record/numerical change, and **no** link creation, auto-executed setup hook, or destructive cleanup/reset command ([section 8](#8-workspace-and-dependency-safety)) | Author runs normal project checks. Independent reviewer optional. | [Light handback](TEMPLATES.md#light-handback) |
| **Tier 1 — Substantial** | Multi-file changes, shared interfaces, work others depend on, parallel writers, or any task carrying link, setup, or destructive steps | Lite [Contract](TEMPLATES.md#contract) before dependent work; proportional precheck; at least one independent review of each exact head before integration. | Fresh combined acceptance in an isolated checkout ([section 4](#4-integrate-and-run-combined-acceptance)) |
| **Tier 2 — Consequential or coupled** | Architecture, physics or numerical modeling, tightly coupled subsystems, protected records, security or permissions, or hard-to-reverse changes | Blind first proposals (commitment hash recorded in packet before peer dispatch); full [Contract](TEMPLATES.md#contract) with **non-author contract review before freeze** and executable witnesses; optional project [Architecture record](TEMPLATES.md#architecture-record); proportional precheck; derivation/invariant checks and independent oracles where critical; fresh exact-commit and integration reviews. | Combined acceptance with each evidence class reported separately ([section 4](#4-integrate-and-run-combined-acceptance)) |

### Canonical upward escalation triggers

Escalate a running task to a higher tier mid-flight whenever any of the following occurs:

1. An unexpected interface, convention, mathematical assumption, or numerical/invariant change appears.
2. A cross-slice regression or project-wide pin/provenance test fails.
3. A `major` finding is disputed or a `blocking` finding remains unresolved.
4. The task needs to create links/junctions, invoke or modify an auto-executed setup hook, or run any destructive cleanup/reset command (`--force`, recursive delete, `git clean`, `reset --hard`, or `checkout --`) — **immediately leaving Tier 0** and invoking [section 8](#8-workspace-and-dependency-safety).

### Practical collaboration, independence, and closure rules

- **Default topology for coupled work:** Choose write boundaries from shared invariants. Assign **one implementation owner** for tightly coupled changes rather than forcing artificial parallel slices; peers contribute blind proposals, contract and derivation review, adversarial tests, independent oracles for critical kernels, and exact-commit review. Parallel writers must have strictly disjoint path ownership; serialize intentional overlap and pin the later slice to the earlier reviewed head.
- **Debate hygiene (lead-as-moderator-and-participant):** Record the lead's blind proposal commitment hash in the packet *before* dispatching peers. Debate briefs link verbatim proposals (never filtered summaries alone), label the lead's own views explicitly as a participant's positions, record each participant's final position and dissent by reference, and escalate unresolved material disagreements to the user.
- **Contract review gate & clause invalidation:** For Tier 2, a non-author reviews the [Contract](TEMPLATES.md#contract) before freeze (competing conditions, precedence, testable invariants, pins, falsification criteria). For a solo (`N=1`) Tier 2 mandate, the contract-review gate stays in `pending review` for the user. A clause author may review implementation conformance to that clause while independent verification of the clause itself stays `pending review`. When an additive contract revision modifies any clause, list the changed clause IDs explicitly; every previously reviewed head or witness citing a changed clause moves immediately to **`stale: pending targeted re-review`** (never counts toward `ready`) until re-verified.
- **Proportional precheck before formal review:** When multiple slices, shared interfaces, or implicitly coupled project pins (such as provenance chains or generated bundles) interact, run a combined/full-suite precheck (for example, a throwaway precheck merge or full-suite run on the candidate) *before* commissioning formal reviews. Single writers run the full relevant suite unless policy forbids it and record any omission.
- **Independence provenance (four separate fields) & solo (`N=1`) gate:** Never collapse independence into a single vague claim. Every review verdict and final handback records four separate facts:
  1. **Authorship:** `non-author` | `author`
  2. **Context exposure:** `brief-only fresh session` (context excludes the author's conversation) | `retained / shared-context`
  3. **Model diversity:** `cross-model` | `same-model` | `human`
  4. **Evidence & oracle provenance:** exact commands/witnesses run, plus oracle provenance (`independent oracle` derived from the spec by a non-author or user | `author-written oracle` | `none`)
  - Summary relationship labels: `cross-model`, `same-model, separate participant`, `fresh-context self-review`, and `human`.
  - **What satisfies "independent review":** ONLY a **`non-author`** review whose context **does not include the author's conversation** (`cross-model` or `same-model, separate participant` paired with `brief-only fresh session`), OR a **`human`** review by the acceptance owner (human reviewers are explicitly exempt from the context-exclusion requirement because they oversee the thread). A `fresh-context self-review` (brand-new brief-only session of the sole authorized participant — never a fork, retained thread, or in-place session restart on the author's checkout) can provide useful adversarial checking when authorized, but does **not** satisfy an independent review requirement.
  - **Solo (`N=1`) gate:** If a mandate requires independent review and authorizes only one participant, the head remains in canonical state **`pending review`** until the user acts as reviewer, authorizes an independent reviewer, or explicitly updates the mandate/scope to remove the peer gate (recorded as a scope disposition, never as a review pass).
- **Prior endorsement rule:** *"Previously endorsed"* means the reviewer previously approved or endorsed the specific behavior, design choice, or contract clause now under verification (distinct from merely reading a brief). Do not impose a blanket ban that would deadlock a two-agent team. Instead, re-verification of previously endorsed behavior MUST disclose `"reviewer previously endorsed this behavior"` and rest on **discriminating evidence against the contract** — executable witnesses that fail under the plausible wrong reading for code/numerical work, or discriminating checkable assertions/diffs/scenario proofs for non-executable prose or policy work (never prose re-affirmation). A prior endorser's `Pass` without both disclosure and discriminating evidence does not satisfy readiness ([section 2](#2-review-the-exact-object)). Prefer an available qualified reviewer who did not author or endorse the disputed behavior, especially on Tier 2 consequential checks.
- **An agent's agreement is not evidence:** Checks, discriminating reproductions, independent derivations/oracles, and human use are evidence. Fast three-way convergence is a design claim awaiting verification, not proof.
- **Closure & stopping rule:** Investigations and reviews close when the **open-question list** is empty or every remaining item has a named owner and recorded disposition (`blocking` and `major` findings still obey their hard gates in [section 2](#2-review-the-exact-object)). Starting another review round requires **new evidence**, a **new testable disagreement**, or a **required recheck after a change** (the same principle applies to recorded dissent: do not reopen it without new evidence). A user-set budget is legitimate; exhausting it is recorded as remaining open questions with owners, **never as closure**.

## 2. Review the exact object

A review is valid only for the exact object it names. Brief each reviewer with a [Kickoff](TEMPLATES.md#kickoff) whose scope is the commit under review. The reviewer works read-only.

Before reading any content, the reviewer confirms its binding and the object:

```sh
# Binding: assigned checkout vs owning repository
git rev-parse --show-toplevel                             # equals the assigned checkout root in the brief
git rev-parse --path-format=absolute --git-common-dir     # equals the registered project's repository
git worktree list                                         # assigned checkout appears as its own entry when mandated

# Object identity
git cat-file -t <commit>                                  # prints "commit": the object exists here
git rev-parse "<commit>^{tree}"                           # equals the tree in the brief
git merge-base --is-ancestor <base> <commit>              # exit status 0: head descends from the stated base

# Complete scope against the base, with renames split into deletion + addition
git diff --name-status --no-renames <base> <commit>       # every changed path: A, M, D or T
git diff --raw --no-renames <base> <commit>               # old and new mode and blob
```

If binding or identity checks differ from the brief, stop and report the mismatch ([failure table](#5-recover-by-failure-class), Row E). Check the complete diff, not only expected files. A change outside owned scope or to a project-protected path is a `blocking` finding unless authorized in the brief.

Read the exact object via `git show <commit>:<path>` rather than a working tree. If content must be read from a checkout, confirm each file matches the commit: `git ls-tree <commit> -- <path>` gives the expected mode and blob, and `git hash-object <path>` (without `--no-filters`, matching Git's commit filters) must print the same blob. Raw-byte snapshots of dirty work use `--no-filters` ([Row H inventory](#row-h-inventory)). Never review a branch name, working tree, or "latest version" in place of the named commit.

Each finding uses [Review finding](TEMPLATES.md#review-finding). A finding without a reproduction or evidence anchor is an open question until supplied, and does not yet gate readiness. Severity gating:

| Severity | Gate | Dispositions that close it |
| --- | --- | --- |
| `blocking` | No integration of this head while open | **Fixed** and confirmed at the new exact head ([section 3](#3-correct-and-re-review)), or **withdrawn** by the reviewer on the owner's evidence. Agents cannot defer a blocking finding. The user resolves one only by changing authorized scope in the [Mandate](TEMPLATES.md#mandate). |
| `major` | Not ready while open | **Fixed** and confirmed at the new exact head, **withdrawn** on evidence, or a **user disposition** (accept, defer with owner, or change scope) recorded in the packet. The lead cannot dispose of a major finding on the user's behalf. |
| `minor` | Does not gate unless mandate or project policy says so | Fixed, or a recorded disposition from the owner or lead (for example, deferred with owner). |
| `note` | Does not gate | None needed. |

Every reviewer ends with one verdict for the exact commit reviewed, plus the four independence provenance fields ([section 1](#1-match-review-to-risk)) and an explicit statement of **what was not checked**:

- **Pass**: finished with no open `blocking` or `major` findings.
- **Blocked**: at least one open `blocking` or `major` finding.
- **Incomplete**: could not finish; states what was not checked and why.

A verdict describes one review; **head state** tracks readiness of a head: `pending review` | `blocked` | `correction pending` | `stale: pending targeted re-review` | `ready`. Record a head as **`ready`** only when all four hold:

1. Every review required by tier, mandate, contract, or project policy has a finished `Pass` verdict at this exact head (or a qualifying targeted re-review in [section 3](#3-correct-and-re-review)) meeting the independence and prior-endorsement evidence rules in [section 1](#1-match-review-to-risk), and no clause invalidation has marked it `stale: pending targeted re-review`.
2. No `blocking` finding is open.
3. Every `major` finding is closed by a valid disposition citing its evidence or the user's decision.
4. Every `minor` finding has a recorded disposition.

An incomplete, missing, or absent review never counts as a pass. At Tier 0 (where independent review is optional), readiness means the author's checks passed and no review that did run left a `blocking` or `major` finding open.

## 3. Correct and re-review

The technical owner owns corrections on its own branch. For each finding, record in the handback:

- **Fixed** at a named new commit (stays open until re-review confirms).
- **Disputed**, with evidence (stays open until reviewer withdraws or user decides).
- **Deferral requested**, with owner and next safe action (`minor`: owner or lead; `major`: user only; `blocking`: cannot defer).

Preserve every reviewed object by adding follow-on commits on top of the reviewed head (never amend, rebase away, or force-move a reviewed commit without first preserving an explicit ref to the original).

Re-review rules at the new exact head:

| Change | Re-review |
| --- | --- |
| Changes behavior, interface, numbers, a protected record, or scope beyond the finding | Targeted re-review of `git diff --no-renames <reviewed> <new-head>` plus the finding's reproduction at `<new-head>`. Use the original reviewer in a fresh session if available; otherwise brief another authorized non-author reviewer with the finding and both SHAs. |
| Purely mechanical (typo, link, formatting) with no behavior change | Lead or original reviewer confirms via `git diff --raw --no-renames <reviewed> <new-head>` that the diff is strictly limited to that fix and records it. If the lead authored the work, a non-author confirms. |
| Contract revision invalidating a prior review or witness | Re-review the affected clauses and re-run invalidated witnesses at the exact head, moving the head out of `stale: pending targeted re-review` only when confirmed. |
| Disputed by the owner | Reviewer answers the owner's evidence once, either withdrawing on that evidence or keeping the finding. Kept `blocking` or `major` findings escalate to the user with both positions; kept `minor` findings get a recorded lead disposition. Record outcomes and dissent in the packet. |

Until its re-review or confirmation finishes, a corrected head is **`correction pending`**, never `ready`. Update the packet's base, heads, revisions, head states, and finding dispositions after each pass.

## 4. Integrate and run combined acceptance

Slice reviews do not prove combined behavior. For Tiers 1 and 2:

1. **Isolate.** Create a new integration branch in its own verified worktree from the pinned base (never inside `.git` and never in an author's or reviewer's checkout). For single-owner work, verify the exact candidate head in a clean verified checkout.
2. **Integrate full contributions at `ready` heads.** Merge each `ready` head intact; do not cherry-pick partial commits or silently rewrite contributions.
3. **Verify ancestry and file identity:**

   ```sh
   git merge-base --is-ancestor <ready-head> <integration-head>                       # for each merged slice
   git diff --raw --no-renames <ready-head> <integration-head> -- <owned paths>        # empty: identical modes and blobs
   git ls-tree -r <ready-head> -- <owned paths>                                       # mode, type, blob
   git ls-tree -r <integration-head> -- <owned paths>                                 # identical entries
   git diff --name-status --no-renames <base> <integration-head>                      # every changed path within owned scope
   git diff --check <base> <integration-head>                                         # clean whitespace/conflict markers
   ```

   If a cherry-pick or squash was explicitly authorized, rely on `ls-tree` equality and record why. Any integration-introduced edit (conflict resolution or coordinator doc note) is a new change requiring non-author review at the integration head.
4. **Run fresh combined acceptance.** Run the target project's full required checks again on the combined checkout. Do not reuse slice results. Record exact commands, 40-char commit & tree SHAs, and environment.
5. **Report evidence classes separately**, each as `passed`, `failed`, or `not exercised`:
   - software checks (tests, builds, linters, packaging);
   - domain or numerical evidence (reference comparisons, tolerances, invariants, oracles — labeling `independent oracle` vs `author-written oracle`);
   - live UI or hardware evidence (who observed it, and on what);
   - human-use evidence (actual human use for its intended purpose).
   Never let one class stand in for another.
6. **Verify protected state and hand back.** Verify protected checkouts, frozen upstreams, and ignored shared dependencies (pins/hashes per the Dependency manifest). Return a [Handback](TEMPLATES.md#handback) stating exact objects, provenance, evidence, and explicit limits. Agents report "ready for acceptance"; only the human owner accepts.

## 5. Recover by failure class

Before acting on any failure:

1. Read the host's native result signal (status, exit code, error text), never guess from silence.
2. Classify the failure below. If two rows apply, follow the stricter containment rule first (for example, Row L containment before Row K authority).
3. Preserve state first: record task identity, branch, head, `git status`, and affected shared dependencies before changing anything.
4. Keep four things distinct: a live task, committed partial work, an uncommitted dirty tree, and Git-invisible shared dependencies.

| Row | Failure class | Typical signals | Do | Do not | Resume when |
| --- | --- | --- | --- | --- | --- |
| A | Still running or slow | Native status is running or queued; no error | Wait on the native completion signal. Cancel through the host's supported mechanism before replacing if the user or stop point requires it. | Duplicate work on the same scope. Treat silence as failure. | Task returns or terminal cancellation is confirmed. |
| B | Known transient | Rate limit or usage quota with a stated reset, provider overload, or host-documented retryable network error | First check whether **host auto-resume** on the same authorized instance is enabled **and** that this specific failed run is eligible or armed for auto-resume (for example, an unarchived, unsettled usage-limit failure with a valid reset time after the failed run's completion within the host's arming window and no pending request — not overload, missing/stale reset, or a blocked state). Only when confirmed eligible/armed is host auto-resume the one bounded retry (wait on the native signal rather than duplicating it; same instance after a stated reset is not quota circumvention). Otherwise allow one bounded manual retry at the exact same authorized instance, model, and options after any stated reset, **if the host supports it and the mandate allows it**. Reuse a **request idempotency key** ONLY when recovering an uncertain submission of the same operation within the **same caller session namespace**; after a **confirmed terminal failure**, issue a fresh request identity for the authorized new attempt. | Switch provider, instance, account, model, or options (switching instances is always Row K). Wait indefinitely for an ineligible auto-resume. Retry in a loop. Reuse a terminal request key blindly. | The retry or confirmed host auto-resume succeeds. If it fails, treat as Row C, F1, or F2 (remembering quota/auth failures never trigger automatic standby failover). |
| C | Authentication or access | Expired credential, permission denied, or unauthenticated session | Preserve work. Stop that participant. Preserve the head's existing non-ready state (`pending review`, `correction pending`, or `stale: pending targeted re-review`) and record the outage separately (F1/F2). Ask the user to run the host's supported operator recovery. Do not dispatch through the failed route until recovery is confirmed. | Retry blindly. Switch to another account/instance automatically (even if a standby is listed — Row K). Expect an in-place session restart or new thread to cure auth. Ask for secrets in chat. | User confirms recovery; resume in session, via verified in-place provider-session restart (non-blind recovery only), or [cold start](#6-cold-start-from-the-packet). |
| D | Session or context lost | Clear session-specific evidence that a session cannot resume or its context is corrupted while the service works | Start a fresh session with a self-contained brief ([section 6](#6-cold-start-from-the-packet)), or use a host **in-place provider-session restart** in the same checkout after re-verifying binding (caveat: thread records and workspace artifacts stay reachable, so never use in-place restart for blind proposals or independent reviews). | Claim retained context after reset. Start a replacement while the old task may still be alive (Row A). | Fresh or restarted session has verified binding and restated its brief. |
| E | Environment or checkout mismatch | Assigned checkout root, `git-common-dir`, base, tree, branch, or remote differs from brief, or unexpected dirty state does not match authorized Row H inventory | Stop dependent work. Report observed vs expected values. Finish only truly independent tasks. | Redirect writes elsewhere. Create an ad-hoc checkout. Reset, clean, or stash someone else's state. | Lead or user corrects the binding and re-briefs. |
| F1 | Reviewer unavailable | No result after confirmed end, repeated Row B/C failures, or unrun review | **Preserve the head's existing non-ready state** (`pending review`, `correction pending`, or `stale: pending targeted re-review`) and record the reviewer outage separately. For **non-quota, non-auth** unavailability (such as unrecoverable session loss or a non-returning task), if the Authorized Roster pre-authorizes an eligible non-author `standby` replacement, brief it on the exact commit, tree, focus, and prior findings. For **quota, rate-limit, or authentication** failures — or when no eligible standby exists — **never** auto-switch to another instance/account; escalate to the user (**Row K**) to recover the route, wait, explicitly authorize an alternate, perform human review, or change scope. | Overwrite an existing `stale` or `correction pending` state with `pending review`. Count an absent/incomplete review as Pass. Activate an excluded/unlisted reviewer or auto-failover across instances/accounts on quota or auth failure. Re-point a replacement to a new head without a new brief. | Replacement or recovered reviewer returns a finished verdict on that exact object (or user updates scope, recorded as removed, never passed). |
| F2 | Technical owner unavailable | No result after confirmed end, repeated Row B/C failures, or unrecoverable session | Leave slice pending; capture [Row H inventory](#row-h-inventory). Only for **non-quota, non-auth** unavailability may a pre-authorized roster `standby` replace the owner, starting in a fresh verified checkout from the pinned base or last exact commit (resuming dirty state only when explicitly authorized with verified Row H inventory). Any instance/account switch after **quota, rate-limit, or authentication** failure — or when no standby exists — escalates to the user (**Row K**). | Adopt, discard, or overwrite dirty work without authorization. Auto-failover across instances/accounts on quota or auth failure. Carry earlier-head reviews to the replacement's head. | Replacement or recovered owner delivers a new exact head through normal review, or user drops slice from scope. |
| G1 | Credible settings mismatch at runtime | Documented host/provider runtime field with known mapping names a different provider, model, or option, or provider rejects configured option | Stop affected work, preserve state, escalate to user. Mark affected outputs in the packet. | Substitute, auto-escalate, continue affected work, or count affected output toward required reviews. | The user confirms or fixes the settings **and a new run verifies them**, or the user records a mandate change authorizing different settings. The user also decides whether affected output is kept, re-reviewed, or redone. |
| G2 | Runtime telemetry unverified | Runtime field absent, blank, ambiguous, or uses an unverified mapping without credibly showing a mismatch | Record exact observable, source, and reason once per host build + provider instance in the packet baseline (noting exceptions). Continue at verified configured settings, reporting `configured, not verified at runtime`. | Claim applied effort from configuration alone. Stop work solely for an absent field unless the **mandate or project policy** requires verified runtime telemetry (then Row K). | Work continues while configuration was verified before dispatch and no credible contradiction appears; escalate to G1 if one does. |
| H | Partial work or dirty tree after failure | Staged/unstaged edits, deletions, untracked files, or unfinished slice after task end | Capture the [Row H inventory](#row-h-inventory). Leave work in place or let its owner make a WIP commit on its own branch. Record inventory, location, and owner in packet. | Rerun a task over a dirty tree. Discard, overwrite, or adopt another's edits without authorization. | Owner, or an explicitly authorized replacement verified against the inventory ([section 6](#6-cold-start-from-the-packet)), resumes cleanly. |
| I | Check or test failure | Deterministic failure in project checks or contract witnesses | Treat as a finding; owner fixes on its branch ([section 3](#3-correct-and-re-review)). | Rerun until it passes. Label flaky without evidence. | Check passes at a new exact head (nondeterministic failures get only bounded reruns allowed by project policy, with evidence). |
| J | Ownership overlap or concurrent edits | Two writers touched the same path, or a slice depends on unmerged work | Pause the later writer; serialize and pin dependent work to the exact head needed, or consolidate under a single implementation owner. | Merge both and hope. Silently rewrite another's slice. | Ownership is disjoint again, explicitly serialized, or consolidated under one owner. |
| K | Mandate gap, unsupported setting, or authority needed | Missing/disabled roster participant, unsupported option, unlisted shared dependency, instance switch after quota/auth, or scope/acceptance decision needed | Do not dispatch affected work. Ask the user. | Infer approval. Pick user-controlled defaults. Substitute models or switch accounts. | User updates the [Mandate](TEMPLATES.md#mandate) or gives explicit authorization. |
| L | Damage to Git-invisible shared dependency or workspace state | Missing, empty, modified, or corrupted ignored dependency directory, build cache, or local evidence asset, or unsafe link reaching protected state | **Containment first:** stop all writers/reviewers depending on the damaged state immediately. Preserve remaining state and verify all protected checkouts and dependency pins. Fix the faulty brief or setup hook before resuming. Re-provision from the verified pinned source **only** inside checkouts owned by the current scope; re-provisioning a **protected checkout or another agent's checkout requires its owner or the user (Row K)**. Record the incident and pin verification in the packet. *(If an unlisted dependency [Row K] is damaged, apply Row L first for containment, then Row K for authority.)* | Continue builds against empty/corrupt state. Run forced recursive deletes over links. Silently re-provision inside a protected or peer-owned checkout without authority. | Protected checkouts and pins are verified intact, faulty brief/hook is corrected, authorized re-provisioning passes pin verification, and incident is recorded. |

After any recovery, update the packet's unfinished work, owner, and next safe action, and cite which row applied in the next handoff.

### Row H inventory

Capture the complete index and raw working state (short status lines miss staged blob differences):

```sh
git rev-parse HEAD "HEAD^{tree}"                                     # base commit under dirty state
git --no-optional-locks status --porcelain=v2 --untracked-files=all  # modes, HEAD and index blobs
git ls-files --stage                                                 # full index including conflicts
git diff --cached --binary --no-renames HEAD                         # exact staged patch
git diff --binary --no-renames                                       # exact unstaged patch
git ls-files --deleted                                               # tracked paths missing from worktree
git ls-files --others --exclude-standard                             # untracked paths
git hash-object --no-filters <path>                                  # raw bytes on disk per modified/untracked path
```

Store outputs in the named evidence location and record each output's hash in the packet. Ignored shared dependencies are tracked separately in the packet's **Dependency manifest** and governed by [section 8](#8-workspace-and-dependency-safety) and Row L.

### Worked cases

| Case | Rows | Outcome |
| --- | --- | --- |
| Required owner loses access partway with uncommitted edits; no standby in roster | C, H, F2 | Stop dispatching to owner; capture Row H inventory; slice and dependent reviews stay pending. Ask user to recover access, wait, authorize standby, or change scope. |
| Usage-limited thread fails with stated reset while host auto-resume is enabled and the specific run is confirmed eligible/armed (unarchived, unsettled, no pending request, valid reset after run completion) | B, A | Confirmed host auto-resume is the one bounded retry; wait on the native completion signal rather than issuing a duplicate retry. If the specific run is not confirmed eligible/armed, do not wait indefinitely (use one authorized manual retry after reset if host-supported and mandate-allowed, else F1/F2 -> Row K). Never switch to a second instance (Row K). |
| Throwaway review worktree with a shared ignored dependency link is force-removed, deleting the owner's ignored `vendor/` contents (Test 7 incident) | L, E, K | Stop dependent reviewers immediately; verify protected checkouts and pins; correct the brief (unlink-first + reparse scan); re-provision only inside checkouts owned by the current scope (any repair inside a protected checkout or another agent's peer-owned checkout requires its owner or the user under Row K); verify pin hash before resuming. |
| Mandate authorizes 1 participant (`N=1`) and requires independent review | §1, K | Head remains in `pending review` (not `ready`). Escalate to user to review, authorize an independent reviewer, or update mandate scope. |
| Contract `v1.1` updates `C-03` precedence after slice head `AAAA` passed review under `v1.0` | §1, §3 | Head `AAAA` moves immediately to `stale: pending targeted re-review` until re-verified against `C-03` under `v1.1`. |

## 6. Cold start from the packet

A cold start is a brief-only fresh session with no prior conversation, thread memory, or debate transcript. It receives only the repository, the [Milestone packet](TEMPLATES.md#milestone-packet) at a cited revision, any active [Contract](TEMPLATES.md#contract), project policy, and a [Kickoff](TEMPLATES.md#kickoff).

### Procedure for the cold-started agent

1. **Read only what you were given.** If the host injected memory or earlier thread history, state so — the start is then not history-free.
2. **Verify binding and workspace state** before any write ([section 2](#2-review-the-exact-object) commands), plus any Dependency manifest entries needed by your scope. Default expectation is a clean tree; accept a dirty tree only when the kickoff authorizes resuming a recorded [Row H inventory](#row-h-inventory) and every inventory command matches byte-for-byte (any discrepancy is Row E).
3. **Verify settings and eligibility** against the Authorized Roster and host eligibility check. Record configured settings separately from execution telemetry (Rows G1/G2).
4. **Inventory unfinished work and open questions** from the packet, distinguishing live tasks (Row A), `stale` or `pending review` heads, preserved dirty state (Row H), and shared dependencies (Row L).
5. **Restate before acting:** objective, tier, stop point, topology, owned scope, exact base/contract revisions, open questions, and owner + next safe action for each unfinished item. List anything missing from the packet.
6. **Describe context accurately:** state `"cold start from packet rev <N>"`; never claim to remember earlier discussion.

### Testing cold-start readiness

Before relying on a packet for major resumption, test it once with a fresh brief-only agent given only the packet, contract, and candidate files (no debate transcript): confirm it accurately restates mandate, roster, base, heads/states (including any `stale` invalidation), open questions, dissent, and next actions, and dry-runs unavailable-reviewer recovery and handback. Fix any gap in a new packet revision, not in chat.

## 7. Escalate and hand back

Escalate to the user rather than resolving inside the agent team:

- a `blocking` or `major` finding kept after one exchange of evidence, or any request to defer a `major` finding;
- a disagreement between the milestone lead and a recorded subsystem owner over changing the project's [Architecture record](TEMPLATES.md#architecture-record);
- an unresolved material design debate item after verbatim exchange;
- a required independent review or Tier 2 contract review that cannot be satisfied by the Authorized Roster (including solo `N=1` gates or unavailable participants with no pre-authorized standby);
- an access failure needing operator recovery (Row C), or any proposal to switch to another provider instance/account after quota or auth failure (Row K);
- credible settings mismatch (Row G1), required but unverified telemetry (Row G2), mandate/eligibility gap (Row K), or damage requiring re-provisioning inside a protected or peer-owned checkout (Row L -> K);
- any decision changing scope, authority, protected records, or final acceptance.

Present each position by reference, its evidence, and practical consequences. Record the user's decision and any remaining dissent in the packet. Every task ends with a [Handback](TEMPLATES.md#handback) (or [Light handback](TEMPLATES.md#light-handback) for Tier 0).

## 8. Workspace and dependency safety

Git worktree isolation protects tracked paths only; it does **not** protect ignored dependencies (`vendor/`, `node_modules/`, build caches, local evidence), external targets behind links/junctions, or host-run setup hooks. Apply these host-neutral rules across every milestone (host and OS specifics live in [T3.md#worktrees-setup-scripts-and-windows-safety](T3.md#worktrees-setup-scripts-and-windows-safety)):

1. **Inventory shared and ignored dependencies before dispatch.** Record every ignored or shared dependency relied on in the packet's **Dependency manifest** (path, owner, pin/hash, provisioning method, sharing mode, protected flag, verification command). Unlisted shared dependency state is a Row K gap.
2. **Follow the provisioning hierarchy (safest first):**
   - *Preferred (Tier 1):* Isolated per-checkout copy or install from a verified read-only source, OR an external read-only cache referenced by path or environment variable with **zero links inside the worktree**. A **blocking host worktree setup hook** (committed and passing **non-author code review**) is a conditional Tier 1 option **only where verified for the host's worktree creation route**; treat unverified host setup routes as conditional until qualified.
   - *Explicit exception only (Tier 2):* Links or directory junctions only when explicitly authorized, targeting a dedicated read-only cache — **never pointing into another agent's worktree or a protected worktree**. Record every created link in the manifest.
3. **Inspect effective host setup hooks before launch.** Because a host worktree setup hook can execute *before* a child reads its brief or runs its binding check — and live host project or environment overrides can supersede a repository file — the dispatching owner MUST inspect and authorize **both** the repository setup definition at the selected base **and** the host's effective live project/environment setup configuration **before launching** any worktree task.
4. **Enforce the inline safety block and non-author check triggers on briefs.** Any brief that creates links, invokes an auto-executed setup hook, or runs destructive cleanup/reset commands (`--force`, recursive delete, `git clean`, `reset --hard`, or `checkout --`) leaves Tier 0 ([section 1](#1-match-review-to-risk)) and MUST carry the [Kickoff](TEMPLATES.md#kickoff) inline safety block (resolved target path, pre-removal link/reparse scan, non-reachability of protected state, non-recursive unlink-first order). Require a **non-author check** (folded into an existing review, or the user in `N=1`) whenever a brief:
   - deviates from the canonical safe teardown procedure below;
   - creates links or junctions;
   - reaches outside the assigned checkout; or
   - triggers an auto-executed setup hook.
5. **Follow canonical safe teardown order.** Prefer verified host-managed worktree removal where locally qualified. For manual removal: (a) scan the target tree recursively for links/reparse points without modifying targets; (b) **procedural stop** — refuse removal while any link/reparse point exists; (c) unlink each link non-recursively (deepest first); (d) re-scan confirming zero links remain and verify external targets survive intact; (e) run unforced `git worktree remove` (never `--force` while links exist).
6. **Keep worktrees outside `.git`.** Never create or nest worktrees inside a repository's `.git` directory.
7. **Account for host automatic cleanup and verify protected state at handback.** Check whether host automatic worktree cleanup is enabled and whether its protection rule deletes ignored files; keep durable packets and evidence outside disposable worktrees. At handback, verify every protected checkout **and** its ignored dependency pins/hashes remain intact.
