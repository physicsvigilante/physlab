# Templates

This file is the single source of truth for the framework's operational record formats (host-neutral):

- [Mandate](#mandate) (with Authorized Roster)
- [Milestone packet](#milestone-packet)
- [Contract](#contract) (Tier 1 lite / Tier 2 full)
- [Architecture record](#architecture-record) (optional, long-lived Tier 2 projects)
- [Kickoff](#kickoff) and [Light kickoff](#light-kickoff) (Tier 0)
- [Review finding](#review-finding)
- [Handback](#handback) and [Light handback](#light-handback) (Tier 0)

For tier selection, execution topologies, and the milestone lifecycle, see [README.md](./README.md). For review criteria, head states, workspace and dependency safety, and failure-class recovery, see [REVIEW-RECOVERY.md](./REVIEW-RECOVERY.md). For T3 Code host mechanics, see [T3.md](./T3.md). For bounded qualification evidence, see [QUALIFICATION-EVIDENCE.md](./QUALIFICATION-EVIDENCE.md).

## Usage rules

- **Match overhead to risk.** Tier 0 routine work uses only [Light kickoff](#light-kickoff) (5 fields) and [Light handback](#light-handback) (4 fields) with no packet or contract. Tiers 1–2 use one durable, append-only [Milestone packet](#milestone-packet) rather than per-turn logs or duplicate status documents.
- **Preserve history.** Append numbered packet revisions and contract revisions rather than silently rewriting prior decisions, reviewed SHAs, or substantive dissent. State explicitly whether the packet's storage location is Git-versioned.
- **Keep live handoffs self-contained.** Every kickoff cites the exact packet and contract revisions (or mandate for Tier 0) and exact binding so a fresh session requires no hidden chat history.
- **Separate configuration from execution telemetry.** Record a recurring telemetry baseline once per host build and provider instance in the packet, noting per-run exceptions. Never claim applied reasoning strength or executed model from configuration alone; mark unexposed, ambiguous, or conflicting values as `unverified` and escalate credible mismatches immediately.
- **Keep sensitive material out.** Never place credentials, secrets, or project-protected evaluation material in packets, contracts, kickoffs, findings, or handbacks. Reference large outputs by exact path and hash in their named evidence location.

---

## Mandate

Defines human authority, scope, the **Authorized Roster** (supporting 1, 2, 3, or more participants, explicit exclusions, and multiple instances of the same provider or model), ownership and continuity rules, and final acceptance. Only the human owner sets or changes these fields.

| Field | Required | Contract |
| --- | --- | --- |
| Objective & tier | Yes | Concrete goal, definition of done, initial operating tier (`0`, `1`, or `2`), and any user-set budget (budget exhaustion records open questions, never closure). |
| Scope & stop point | Yes | In-scope work, explicit exclusions, and the exact stop point requiring separate human authorization (for example, remote push, publication, deployment, or follow-on project work). |
| Authorized Roster | Yes | Explicit table of 1..N participants: unique handle, exact **provider instance ID** (never a bare driver family), driver/family, model, **all execution-affecting options written explicitly**, permitted roles, and status (`active`, `standby`, or `excluded`). Verify roster and live host eligibility together before dispatch. Never activate an excluded or unlisted participant, substitute models, or alter reasoning strength without explicit user authorization. Pre-authorized `standby` activation ([Rows F1/F2](./REVIEW-RECOVERY.md#5-recover-by-failure-class)) applies only to non-quota, non-auth unavailability; switching to another instance or account after a quota, rate-limit, or authentication failure is **always** a user mandate decision ([Row K](./REVIEW-RECOVERY.md#5-recover-by-failure-class)), never an automatic failover. |
| Leadership, ownership & continuity | Yes | User-selected **Lead** (coordinates by evidence; does not outrank), **Technical / Implementation Owner** (may be the same participant), **Reviewer / Verifier** assignments, and the **Independent review gate** disposition (`required`, `optional (Tier 0)`, or `waived by user scope disposition` — never recorded as a review pass). State explicitly whether this milestone is authorized to modify decisions in the target project's [Architecture record](#architecture-record) (or project policy); disagreements between a milestone lead and a recorded subsystem owner escalate to the user. State the role/ownership transfer rule (explicit packet revision within authorized roles). |
| Repository & host permissions | Yes | Allowed and forbidden actions (for example, local commits in isolated worktrees only; no remote push; no child dispatch by authors; whether non-destructive local verification tests are authorized). Host-level project provider switches are user-owned optional reinforcements of exclusions; agents never flip them without authorization. |
| Human acceptance owner | Yes | Named human owner holding sole final acceptance authority. |

### Template: Mandate

```markdown
### Mandate — <milestone or task title>

- **Objective & tier:** <goal and definition of done> | Tier `<0 | 1 | 2>` | User budget: `<none | explicit limit>`
- **Scope / stop point:**
  - In scope: <bounded local work, target repository/paths>
  - Out of scope: <explicit exclusions>
  - Stop point: <exact boundary requiring separate human authorization>
- **Authorized Roster (per-mandate only; never standing defaults):**
  | Handle | Provider instance ID | Driver / family | Model | Explicit options | Permitted roles | Status |
  | --- | --- | --- | --- | --- | --- | --- |
  | `<handle-1>` | `<exact instance ID>` | `<driver>` | `<model>` | `<all options explicit>` | `<lead, technical-owner>` | `active` |
  | `<handle-2>` | `<exact instance ID>` | `<driver>` | `<model>` | `<all options explicit>` | `<reviewer, critic>` | `active \| standby (for X) \| excluded` |
  - Enforcement rule: check roster and live host eligibility together before dispatch; never activate excluded/unlisted participants, substitute models, or change options. Pre-authorized `standby` replacement applies only to non-quota, non-auth unavailability; any instance/account switch after quota, rate-limit, or auth failure always requires explicit user authorization (Row K).
- **Leadership, ownership & continuity:**
  - Lead: `<handle>` | Technical owner(s): `<handle(s)>` | Reviewer(s): `<handle(s) or user>`
  - Independent review gate: `<required | optional (Tier 0) | waived by user scope disposition (recorded separately from any verdict)>`
  - Continuity authority: `<may propose only | authorized to update Architecture record via reviewed commit>`; disagreements with a recorded subsystem owner escalate to `<human owner>`.
  - Transfer rule: transfer lead or ownership only via an explicit packet revision within authorized roles.
- **Repository & host permissions:** <allowed / forbidden actions>
- **Human acceptance owner:** `<named human owner>` (sole final acceptance authority)
```

---

## Milestone packet

One durable, append-only versioned checkpoint for Tier 1–2 work, stored in the repository or a named authorized durable location. Update at meaningful milestones rather than every turn.

| Field | Required | Contract |
| --- | --- | --- |
| Packet metadata & storage | Yes | Revision ID (`rev N`), timestamp, exact path, and explicit disclosure of whether the storage location is **Git-versioned** or **non-Git durable** (if non-Git, protect history via recorded blob/content hashes and preserved snapshots). |
| Current mandate, tier & topology | Yes | Active mandate summary/link, operating tier, stop point, Authorized Roster reference, and chosen **Execution Topology** (`solo direct`, `single implementation owner + peer critics/verifiers`, `serialized dependent slices`, or `disjoint parallel slices`) with coupling rationale. |
| Project policy, binding & Architecture record | Yes | Target repository identity (Git root, expected branch, remote posture), correctness definition, frozen upstreams, protected records, required evidence classes, and cited [Architecture record](#architecture-record) revision (or `none`). |
| Dependency manifest | Yes (when any ignored/shared dependency exists) | Table of every ignored or shared dependency relied on: path, kind, tracked/ignored, owner, pin/hash, provisioning method, sharing mode, protected flag, and verification command. Unlisted shared state is Row K. |
| Telemetry baseline | Yes | Recurring host telemetry baseline keyed to **host build + provider instance** (what the host exposes vs does not expose), updated on host/provider updates; per-run entries record only references and exceptions. |
| Reviewed base, heads & revisions | Yes | Exact local base commit & tree SHAs; active contract revision & hash; per-slice/owner branch, worktree, current head & tree SHAs, last reviewed SHA & verdict (`none \| Pass \| Blocked \| Incomplete`), and canonical **head state** (`pending review \| blocked \| correction pending \| stale: pending targeted re-review \| ready`); integration candidate SHA & tree. |
| Decisions, commitment hashes, changes & dissent | Yes | Blind proposal commitment hashes recorded **before** peer dispatch; verbatim proposal/debate references; revision-to-revision deltas; active decisions; recorded substantive dissent (author, objection, practical implication, status). |
| Open questions | Yes | Living table of unresolved technical, mathematical, or safety questions (ID, question, owner, status/disposition) governing [open-question closure](./REVIEW-RECOVERY.md#1-match-review-to-risk). |
| Evidence with provenance & limits | Yes | Verification results and external artifact paths/hashes separated by evidence class (`software`, `domain/numerical`, `live UI/hardware`, `human-use`), each with provenance and explicit limits. |
| Unfinished work, owner & next safe action | Yes | Live tasks vs preserved partial/dirty state (kept distinct), named owner, and single next safe action citing full 40-char SHAs or human decision gate. |

### Template: Milestone packet

```markdown
### Milestone packet — <milestone title> (rev <N>)

- **Packet metadata:** `rev <N>` | Updated `<YYYY-MM-DD HH:MM TZ>` | Location `<path>` | Storage: `<Git-versioned | non-Git durable (integrity via recorded hashes)>`
- **Current mandate, tier & topology:**
  - Mandate & stop point: <summary or link> | Tier `<1 | 2>` | Lead: `<handle>` | Human owner: `<name>`
  - Execution topology: `<solo direct | single implementation owner + peer critics/verifiers | serialized dependent slices | disjoint parallel slices>` — <coupling rationale>
- **Project policy, binding & Architecture record:**
  - Repository: `<repo root>` | Remote posture: `<no remote | origin read-only | ...>` | Architecture record: `<none | path @ exact commit SHA>`
  - Correctness & required evidence: <project policy pointer; applicable evidence classes>
  - Frozen upstreams & protected records: <paths excluded from edits and packet text>
- **Dependency manifest:** (`none` if no ignored/shared dependencies)
  | Path | Kind | Tracked / ignored | Owner | Pin / hash | Provisioning | Sharing mode | Protected | Verify command |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | `<path>` | `<vendor/cache/evidence>` | `ignored` | `<owner>` | `<SHA/hash>` | `<copy \| read-only cache \| conditional setup hook \| authorized link>` | `<private \| read-only shared>` | `<yes \| no>` | `<cmd>` |
- **Telemetry baseline (keyed to host build + provider instance):**
  - Host build `<version>`: `<instance-1>` exposes `<fields / none>` (unexposed fields = G2 `configured, not verified at runtime`); re-baseline on host or provider update.
- **Reviewed base, heads & revisions:**
  - Local base: commit `<40-char SHA>`, tree `<40-char SHA>` | Active contract: `<none | path rev X (blob SHA)>`
  - Work table:
    | Slice / owner | Branch / worktree | Current head & tree | Last reviewed SHA & verdict | Head state |
    | --- | --- | --- | --- | --- |
    | `<slice>` / `<owner>` | `<branch>` (`<worktree>`) | `<40-char SHA>` / `<40-char tree>` | `<none \| 40-char SHA (Pass \| Blocked \| Incomplete)>` | `<pending review \| blocked \| correction pending \| stale: pending targeted re-review \| ready>` |
  - Integration candidate: `<none | branch, 40-char commit SHA, 40-char tree SHA>`
- **Decisions, commitment hashes, changes & dissent:**
  - Blind proposal commitment hashes (recorded before peer dispatch): `<handle: path (blob SHA)>`
  - Changes since `rev <N-1>`: <append-only delta>
  - Active decisions & recorded dissent: <decisions; dissent author, objection, practical consequence, reference>
- **Open questions:**
  | ID | Question | Owner | Status / disposition |
  | --- | --- | --- | --- |
  | `OQ-01` | <specific open technical/safety question> | `<owner>` | `<open \| closed (evidence) \| deferred (owner + consequence)>` |
- **Evidence with provenance & limits:**
  - Software / Domain-numerical / Live UI-hardware / Human-use: <separate entries or "not exercised", with exact SHA, observer, and limits>
- **Unfinished work, owner & next safe action:**
  - Open work (`live` vs `partial` vs `dirty` vs `blocked`): <item | state | owner>
  - Next safe action: <exact next step naming full SHAs, or human decision gate>
```

---

## Contract

Freezes shared semantics, interfaces, ownership, and executable acceptance before dependent Tier 1–2 work. Use **Contract-lite** (clauses marked `[L1+]`) for Tier 1, and **Full Contract** (all applicable clauses + mandatory non-author contract review before freeze) for Tier 2. Every clause carries a stable ID (`C-01`, `C-02`, ...) so additive revisions can declare exact invalidations.

### Template: Contract

```markdown
### Contract — <milestone or subsystem title> (v<major>.<minor>)

- **Owner:** `<handle>` | **Tier:** `<1 (lite) | 2 (full)>` | **Status:** `<draft | frozen | superseded>`
- **Base commit / tree:** `<40-char SHA>` / `<40-char SHA>`
- **Architecture record cited:** `<none | path @ 40-char SHA>`

#### `C-01` Scope, execution topology, and ownership `[L1+]`
- Topology & rationale: <single owner + verifiers | serialized | disjoint parallel>
- Owned paths & write boundaries: <table of owner -> paths / deliverables>
- Out of scope / frozen paths: <explicit exclusions>

#### `C-02` Domain and mathematical conventions `[Tier 2 / when applicable]`
- Units, coordinate frames, sign conventions, tolerances (with scaling rationale), and domain of validity / refusal scope.
- **Departures from project Architecture record:** `<none | convention departed from, rationale, and authorizing mandate/owner>`.

#### `C-03` Interface shapes, always-present fields, and status/error precedence `[L1+]`
- Request/result shapes and required ("always present") fields across every return path.
- **Status / refusal precedence table** (ordered highest to lowest when multiple conditions co-occur, e.g., stale/incomplete vs scope refusal vs missing target) and error/reason-code taxonomy.

#### `C-04` Invariants and implicitly coupled project pins `[L1+]`
- Cross-cutting behavioral or numerical invariants.
- **Implicitly coupled pins:** repo-wide tests, blob/provenance chains, generated artifacts, or schemas outside owned paths that can fail when owned paths change.

#### `C-05` Executable contract witnesses and acceptance checks `[L1+]`
- Discriminating test cases, analytical/numerical references, independent oracle requirements, and exact test locations/commands (committed early where entry points exist).

#### Open questions
| ID | Question | Owner | Status / disposition |
| --- | --- | --- | --- |
| `OQ-01` | <open semantic or interface question> | `<owner>` | `<open \| closed \| deferred>` |

#### Append-only revision log & invalidation
- **v1.0:** Initial frozen contract. **Contract-review verdict (Tier 2 non-author):** `<Pass | Blocked | pending review | n/a (Tier 1)>` by `<reviewer>` (authorship: `<non-author | human>`, context: `<brief-only fresh session (excludes author's conversation) | human reviewer>`, model diversity: `<cross-model | same-model | human>`, evidence/oracle: `<checks run>`, prior-endorsement disclosure: `<none | disclosed>`).
- **v1.1 (additive):** Changed clauses: `<e.g., C-03>`. Invalidated heads/witnesses moved to `stale: pending targeted re-review`: `<list or none>`. **Semantic-revision review / freeze verdict:** `<Pass | Blocked | pending review | n/a (mechanical/Tier 1)>` by `<reviewer>` (same 4 provenance fields + prior-endorsement disclosure).
```

---

## Architecture record

> **Strictly optional — long-lived Tier 2 coupled projects only.** Create this only when durable cross-milestone coupling meets a real project documentation gap; skip it for Tier 0–1 work or when the target repository already maintains an equivalent architecture document. Lives in the **target project repository** under project policy and changes only through reviewed commits. Packets cite its exact commit SHA.

### Template: Architecture record

```markdown
### Architecture record — <project or subsystem name>

- **Maintained at:** `<project-repo path>` | **Policy:** changes require reviewed commits; milestone contracts departing from recorded conventions must declare the departure and authority.
- **Subsystem architectural owners:** `<subsystem -> recorded owner (continuity authority across milestones)>`
- **Authoritative conventions & invariants:** <coordinate frames, units, sign conventions, conservation/numerical invariants, tolerance regimes, coupling boundaries>
- **Durable decisions & rejected alternatives / dissent:** <decision, rationale, rejected alternatives, recorded dissent and practical consequence>
- **Active contract index:** `<subsystem/milestone -> contract path and frozen revision>`
```

---

## Kickoff

A self-contained live handoff for one Tier 1–2 implementation, review, or integration task. Always state exact binding, checkout mode, branch, remote posture, and object identities so a fresh session requires no hidden chat history.

### Template: Kickoff

```markdown
### Kickoff — <task or slice name>

- **Packet & contract revisions:** Packet `rev <N>` (`<path>`) | Contract `<none | vX.Y (path, blob SHA)>`. Session context: `<brief-only fresh session (no prior context) | retained session | in-place provider-session restart (recovery only, non-blind)>`.
- **Exact base / binding:**
  - Target repository: `<registered repo path/name>` (confirm `git rev-parse --path-format=absolute --git-common-dir` resolves here)
  - Expected checkout mode: `<distinct assigned worktree (mandated) | shared/inherited checkout (read-only or single-writer) | verified snapshot>`
  - Assigned branch: `<exact branch name | detached/read-only | n/a>` | Remote posture: `<no remote | origin read-only | authorized rule>`
  - Working-tree state: `<clean (default) | authorized Row H resume: exact recorded Row H inventory>`
  - Assigned checkout base: commit `<40-char SHA>` | tree `<40-char SHA>` (pinned dependency base, if serialized: `<none | 40-char SHA>`)
  - Review target object / snapshot (if review; distinct from assigned checkout base): `<n/a | commit <40-char SHA>, tree <40-char SHA> | verified snapshot>`
  - Pre-action verification: confirm shell cwd == `git rev-parse --show-toplevel`, `git-common-dir` matches target repo, distinct worktree appears in `git worktree list` when mandated, base commit/tree, branch, remote posture, and working-tree state match (and review target matches read-only). Stop on any mismatch (Row E); never redirect writes, overwrite partial work, or create an ad-hoc checkout.
- **Owned scope:**
  - Owned paths / review focus: `<disjoint or sole-owner paths | read-only review focus and contract clauses>`
  - Deliverables & contract anchors: <exact requirements, clause IDs, and prior findings/SHAs if targeted re-review>
  - Out of scope: <protected paths, sibling slices, historical records, unrelated repos>
- **Inline workspace & destructive-operation safety block (mandatory whenever the brief creates links, invokes setup hooks, or runs `--force`, recursive delete, `git clean`, `reset --hard`, or `checkout --`; see [REVIEW-RECOVERY.md#8-workspace-and-dependency-safety](./REVIEW-RECOVERY.md#8-workspace-and-dependency-safety)):**
  - Resolved target path(s): `<absolute path(s)>` | Non-reachability of protected state: `<why no protected or peer checkout can be reached>`
  - Pre-removal link/reparse scan & unlink-first order: `<scan -> procedural stop -> non-recursive unlink -> re-scan = 0 -> unforced remove>`
  - Non-author check (required if non-canonical, creates links, reaches outside assigned checkout, or triggers an auto-executed setup hook): `<n/a (canonical in-checkout) | checked by <non-author or user>>`
- **Checks:**
  - Required checks: <exact test, precheck, diff, link, or witness commands> | Required handback: [TEMPLATES.md#handback](./TEMPLATES.md#handback)
- **Settings / actions / stop:**
  - Authorized roster entry: `<handle>: <provider instance ID> / <model> / <all explicit options>`
  - Allowed actions: <e.g., edit owned paths, run local checks, make scoped local commit | read-only inspection only>
  - Forbidden actions: <e.g., no child dispatch, no remote push/publication, no acceptance on behalf of human owner>
  - Stop conditions: stop on binding mismatch (Row E), unsupported/disabled eligibility (Row K), setup-script uncertainty, or unresolved material blocker
```

---

## Light kickoff

Strictly for **Tier 0 (Routine)** tasks only — one owner, reversible, no interface/contract/protected-record/numerical change, and **no** link creation, auto-executed setup hook, or destructive cleanup/reset command (any of those leaves Tier 0 per [REVIEW-RECOVERY.md#1-match-review-to-risk](./REVIEW-RECOVERY.md#1-match-review-to-risk)). Exactly 5 fields:

```markdown
### Light kickoff (Tier 0) — <short task title>

1. **Objective:** <concrete reversible change and done criteria>
2. **Exact binding:** Repo `<path>` (`git-common-dir` verified), checkout `<path>`, branch `<branch>`, clean at base `<40-char SHA>` / tree `<40-char SHA>`, remote `<posture>`, no auto-executed setup hook at base or in live host config (verified by dispatcher before launch).
3. **Owned scope:** Edit `<exact path(s)>` only; out of scope `<everything else>`.
4. **Checks:** Run `<exact local check command(s)>` and return a [Light handback](#light-handback).
5. **Settings & stop:** `<handle>: <provider instance ID> / <model> / <explicit options>`; local commit only; stop on binding mismatch, unexpected interface/pin impact, or any need for links/setup/destructive commands (escalate to Tier 1).
```

---

## Review finding

Structured format for exact-object review, used by [REVIEW-RECOVERY.md](./REVIEW-RECOVERY.md) without restating fields. Every review targets an exact commit SHA (or verified snapshot), and authors own follow-on fixes on their branches preserving original commits.

| Field | Required | Contract |
| --- | --- | --- |
| Exact revision & anchor | Yes | Exact reviewed commit SHA (and tree SHA), repo-relative path, and line range, heading, or symbol anchor. |
| Reproduction | Yes | Concrete command, discriminating input, trace, or inspection path reproducing the issue. Attribute provenance if not independently reproduced. |
| Practical impact | Yes | Concrete consequence for correctness, safety, authority boundaries, portability, or maintainability. |
| Severity | Yes | `blocking` (no integration while open), `major` (not ready while open; fix, withdraw, or user disposition), `minor` (non-blocking unless mandated), or `note` (informational). |
| Remedy & re-review check | Yes | Actionable fix within owner's scope (preserving reviewed commit) plus the targeted verification check at the new exact head. |

### Template: Review finding

```markdown
### Review finding — <ID, e.g., F-01>

- **Exact revision and anchor:** commit `<40-char SHA>` (tree `<40-char SHA>`), `<relative/path>:<start>-<end>` (`<section/symbol>`)
- **Reproduction:** <exact command, discriminating input, or inspection trace; attribute indirect provenance>
- **Practical impact:** <what breaks, misleads, or violates the mandate/contract>
- **Severity:** `<blocking | major | minor | note>`
- **Remedy:** <actionable fix on owner's branch> | **Re-review check:** <targeted check at new exact head>
```

---

## Handback

Structured completion or stop report for Tier 1–2 implementation, review, or integration runs.

### Template: Handback

```markdown
### Handback — <task or slice name>

- **Exact objects / paths:**
  - Branch: `<branch>` | Checkout / worktree: `<path>` (`<distinct worktree | shared checkout | verified snapshot>`)
  - Git verification: `show-toplevel` = `<path>`, `git-common-dir` = `<repo .git>`, remote = `<none | verified state>`
  - Base commit: `<40-char SHA>` (tree `<40-char SHA>`) | Head commit: `<40-char SHA>` (tree `<40-char SHA>`)
  - Paths changed: `<exact list>` (or `none — read-only review`)
- **Settings configured vs execution telemetry / source:**
  - Configured: `<handle>: <provider instance ID> / <model> / <all explicit options>` (source: `<mandate/kickoff>`)
  - Execution telemetry: `<reference packet baseline for host build + instance, plus any run-specific exposed model/fields or exceptions>`
  - Telemetry status: `<matched | unverified (reason) | mismatch (stopped & escalated, Row G1)>`
- **Review & verification provenance (four separate fields — required on reviews and final handbacks):**
  - Authorship: `<non-author | author | n/a (stop checkpoint)>` | Context exposure: `<brief-only fresh session (excludes author's conversation) | retained / shared-context | injected-context exception (describe) | human reviewer>`
  - Model diversity: `<cross-model | same-model | human | n/a>` | Summary label: `<cross-model | same-model, separate participant | fresh-context self-review | human | unverified / not exercised>`
  - Prior-endorsement disclosure: `<none | reviewer previously endorsed this behavior — verified via discriminating executable/checkable evidence | unverified>`
  - Evidence & oracle provenance: `<commands/witnesses run or not exercised; oracle: independent oracle | author-written oracle | none>`
- **Checks / evidence classes / limits (`passed` | `failed` | `not exercised`):**
  - Software: `<status>` — `<command and outcome at exact 40-char head SHA>`
  - Domain / numerical: `<status>` — `<reference comparisons, tolerances, or n/a>`
  - Live UI / hardware: `<status>` — `<observer and target, or not exercised>`
  - Human-use: `<status>` — `<human use observation, or not exercised>`
  - Protected-state check (incl. ignored dependencies): `<verified intact (pins/hashes) | unverified (reason) | not exercised | n/a>`
  - Limits: `<what was not exercised or cannot be claimed>`
- **Unresolved work, open questions, owner & next safe action:**
  - Open items / caveats (`live` vs `partial` vs `dirty` vs `blocked`): `<none | list with owner>`
  - Next safe action: `<exact next step naming full 40-char SHAs, or human acceptance/decision gate>`
```

---

## Light handback

Strictly for **Tier 0 (Routine)** tasks only. Exactly 4 fields:

```markdown
### Light handback (Tier 0) — <short task title>

1. **Exact objects:** Branch `<branch>`, checkout `<path>`, base `<40-char SHA>`, head `<40-char SHA>` (tree `<40-char SHA>`), paths `<list>`, working tree clean.
2. **Checks:** `<command(s) and pass/fail outcome at exact head SHA>`.
3. **Settings & telemetry:** Configured `<handle>: <provider instance ID> / <model> / <options>`; runtime telemetry `<matched | unverified (reason) | mismatch (stopped & escalated, Row G1)>`.
4. **Limits & next action:** `<what was not exercised; no independent agent review (Tier 0)>` | Next: `<ready for user review / acceptance>`.
```

---

## Worked examples

> **Illustrative examples only.** Repository names, paths, 40-char SHAs, and people below are synthetic placeholders demonstrating Tier 2 coupled-work coordination (2-agent roster: single implementation owner + independent verifier) and Tier 0 lightweight execution. They are not qualification evidence.

### Example A — Tier 2 coupled milestone (2-agent roster: 1 owner + 1 independent verifier)

- **Mandate excerpt:** Objective: add damped-spring contact solver step to `sim-core` (Tier 2). Stop after local verified handback to Maya. Roster: `owner-a` (`instA` / `modelA` / `effort=high`, roles: `lead, technical-owner`, `active`); `critic-b` (`instB` / `modelB` / `effort=high`, roles: `reviewer, verifier`, `active`); `instC` (`excluded`). Topology: **single implementation owner (`owner-a`) + peer verifier (`critic-b`)** because integrator state and contact impulse share energy-conservation invariants.
- **Contract `v1.0` (`C-01`–`C-05`):** Fixes SI units, outward-normal sign convention, precedence (`invalid-mass` before `non-penetrating` before `contact-impulse`), energy-dissipation invariant `Delta E <= 0`, and executable witness `tests/test_contact_energy.py`. `critic-b` runs the Tier 2 non-author contract review -> `Pass` (authorship: `non-author`, context: `brief-only fresh session (excludes author's conversation)`, model diversity: `cross-model`, evidence/oracle: analytical bounce check against `C-02`/`C-03`, prior endorsement: `none`).
- **Implementation, invalidation & review:** `owner-a` implements the vertical slice at commit `4444...4444` (tree `5555...5555`). `critic-b` derives an **independent oracle** (closed-form restitution bounce) from `C-02`/`C-03`, runs it against `4444...4444`, and files `F-01` (`blocking`: sign flip on tangential restitution). `owner-a` adds follow-on commit `6666...6666` (preserving `4444...4444`). Contract `v1.1` clarifies `C-03` tangential damping tolerance -> moves prior tangential witness to `stale: pending targeted re-review`. Fresh `critic-b` targeted re-review confirms `F-01` closed and re-runs the invalidated witness -> `Pass` (authorship: `non-author`, context: `brief-only fresh session (excludes author's conversation)`, model diversity: `cross-model`, oracle: `independent oracle`, prior-endorsement disclosure: `"reviewer previously endorsed contract v1.0 — verified via discriminating executable bounce witness"`). Combined acceptance runs on `6666...6666`, protected vendor pin verified intact, handed back to Maya.

### Example B — Tier 0 routine task (Light kickoff & Light handback)

- **Light kickoff:** (1) Objective: fix typo in `docs/CLI.md` help flag description. (2) Exact binding: `<local>/example-cli`, branch `docs/fix-flag-typo`, clean at `1111...1111` / tree `2222...2222`, `origin` read-only. (3) Owned scope: `docs/CLI.md` only. (4) Checks: `pytest tests/test_docs_links.py` and Light handback. (5) Settings & stop: `owner-a` (`instA` / `modelA` / `effort=high`); local commit only; escalate to Tier 1 if any interface or pin fails.
- **Light handback:** (1) Exact objects: `docs/fix-flag-typo`, head `3333...3333` (tree `3434...3434`), path `docs/CLI.md`, clean. (2) Checks: `pytest tests/test_docs_links.py` -> 8 passed, 0 failed at `3333...3333`. (3) Settings & telemetry: `instA / modelA / effort=high` configured; model matched, effort `unverified` (not exposed). (4) Limits & next action: no independent agent review (Tier 0); ready for Maya's review.
