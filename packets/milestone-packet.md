# Milestone Packet — physlab (rev 6)

- **Packet metadata:** `rev 6` | Updated `2026-11-29 11:25 IST` | Location `packets/milestone-packet.md` | Storage: **Git-versioned** (`https://github.com/physicsvigilante/physlab`, branch `main`)
- **Framework adopted:** Multiagent Framework v0.2 (`framework/`, exact 5-file copy from `physicsvigilante/multiagent@dd091fed2c1efdc398ec1c8124283e374f029e55`, tree `5e2bcb45b5e62b9b7946ab6ac18f1cd0af1287e8`; see [framework/PROVENANCE.md](../framework/PROVENANCE.md)).
- **Research origin:** Approved Static `R0` baseline from `physicsvigilante/multiphysics@a75c2c8b816c8c1c841258f9f67bb59e6df37ced` (see [docs/r0/PROVENANCE.md](../docs/r0/PROVENANCE.md) and [docs/r0/development-plan.md](../docs/r0/development-plan.md)).

---

## 1. Current Mandate, Authorized Roster & Stop Point

- **Active Phase:** **Owner Gate `R2` — HARD STOP** *(Stage `R2` Frozen, Blinded 16-Family Evaluation COMPLETE; Binding Pre-Committed Decision: **`STOP`** — see [docs/r2_evaluation_report.md](../docs/r2_evaluation_report.md))*
- **Operating Tier:** **Tier 2 — Consequential scientific software development** (independent scientific review and multi-agent architectural discussion preserved across `Neon`, `Sol`, and `Opus`).
- **Authorized Scope:**
  - *Completed:* Frozen, blinded 16-family × 2-phase × 2-replicate `R-mo` vs `R-ode` evaluation (`128` family cells, `16` controls, `157` logged attempts) + `6/6` `tests/test_r2_mutants.py` verification (`100%` catch across 7 mutant groups) + independent blind `Opus` source-intent fidelity review (`128/128` opaque artifacts, `OD-2: A`) + deterministic §5.4–5.5 scorecard & gate decision (`STOP`).
  - *Out of scope (blocked pending Owner Gate `R2`):* **`R3` expansion, `R2.1` product/pack/escrow edits, or retests**; unrequested `R-struct` arm (`OD-3: A+1`); modifying `multiphysics`, `pin-001` snapshots, or any protected active checkout.
  - *Mandatory stop point:* **Owner Gate `R2` REACHED — STOPPING HERE pending owner decision.**
- **Executed Roster & Row G1/G2 Telemetry (zero unapproved auto-failovers under Row K):**

| Handle | Provider instance ID | Driver | Model | Explicit options | Roles | Status / Usage |
| --- | --- | --- | --- | --- | --- | --- |
| `Neon` | `antigravity` (`ag024`) → `antigravity_2` (`agilawid`) | `antigravity` | `gemini-4-neon` | `thought_level=high` | `lead, coordinator, independent setter & evaluator harness` | Owner-switched to `agilawid` after `ag024` quota limit |
| `Sol` | `codex_codex_personal_cli` (`Codex Personal CLI`) | `codex` | `gpt-6.2-sol` | `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard` | `blinded R2 authoring (R-mo & R-ode fresh worktrees)` | Primary (`119` attempts) |
| `Sol` *(temp)* | `codex` (regular Codex Pro) | `codex` | `gpt-6.2-sol` | `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard` | `blinded R2 authoring (mid-rep1 only)` | Used strictly on explicit owner instruction (`38` attempts), then disabled |
| `Opus` | `claudeAgent` | `claudeAgent` | `claude-opus-5-5` | `effort=high, ultracode=false, fastMode=false` | `independent blind fidelity reviewer (OD-2: A), pre-freeze harness auditor` | `4` blind batches (`128` opaque artifacts) + `6` pre-freeze audits (`APPROVE`) |
| *Excluded* | `antigravity_aggnus`, `cursor`, `grok`, `opencode`, `fx`, `kiro`, `muse`, `pi`, all other models | — | — | — | `none` | `excluded` |

- **Telemetry rule (Row G1/G2):** Host `executedModel` recorded on `141/157` attempts (`gpt-6.2-sol`; first `16` `batch_1–2` attempts logged `configured_model="gpt-6.2-sol"` before `executed_model` capture was added); host applied-effort fields remain `configured, not verified at runtime`.

---

## 2. Project Binding, Live Issue & Toolchain Pins

- **Repository:** `C:\Users\samee\Documents\physlab` | Remote: `origin` = `https://github.com/physicsvigilante/physlab.git` (private) | Branch: `main`
- **T3 Project:** `physlab` (`id: mcp:321bedde-d020-44cb-9744-b804fb6e772a`, verified via `t3_project_read`: `workspaceRoot = C:\Users\samee\Documents\physlab`, `repositoryIdentity = github.com/physicsvigilante/physlab`)
- **Live Status Issue:** [Live Project Status & Owner Decisions (#1)](https://github.com/physicsvigilante/physlab/issues/1) (linked to coordination thread)
- **Frozen `R2` Baseline Commit:** `b32b5c2` (`FREEZE_OK: True []` verified against `r2/FREEZE_MANIFEST.json` and `.physlab_tmp/r2_escrow`)
- **Pinned Toolchain & Read-Only Dependencies (zero writes outside `C:\Users\samee\Documents\physlab`):**

| Resource | Path | Pin / Integrity | Access Mode |
| --- | --- | --- | --- |
| **OpenModelica (`omc.exe`)** | `C:\Users\samee\Documents\sim_therm\.tools\OpenModelica\bin\omc.exe` | SHA-256 `461af7f3a8ea20252fa1659902206598739c49f5f5114617a6d8751173bf1da5` | Read-only binary; all temp/APPDATA redirected to `physlab\.physlab_tmp\` |
| **MSL 4.1.0** | `C:\Users\samee\Documents\sim_fl\.omc\roam\.openmodelica\libraries\MSL-4.1.0` | `Modelica/package.mo` present; read-only via `OPENMODELICALIBRARY` | Read-only (`sim_fl` verified `55` porcelain unchanged) |
| **Python runtime (`R-ode` / Evaluator)** | `C:\Users\samee\miniconda3\envs\simheat-use\python.exe` (Python 3.13 + pinned NumPy/SciPy) | Pinned in `r2/FREEZE_MANIFEST.json` (`r2-freeze/2`) | Read-only interpreter; isolated `-I` audit-hooked sandbox |
| **`pin-001` `sim_heat`** | `C:\Users\samee\multiphysics-snapshots\sim_heat\ac5f643cbd` | `ac5f643cbda87e53e0e675d2ff7c392b73c62659` / tree `aedc996a...` | Immutable read-only reference (verified untouched) |
| **`pin-001` `new_therm`** | `C:\Users\samee\multiphysics-snapshots\new_therm\4bba3ad0cd` | `4bba3ad0cd13216ea87a5ccb373139edf9a85bac` / tree `29e0023b...` | Immutable read-only reference (verified untouched) |
| **`pin-001` `sim_fl`** | `C:\Users\samee\multiphysics-snapshots\sim_fl\b07f4768eb` | `b07f4768eb56194b086c213ea1940ff851c485d0` / tree `35080d50...` | Immutable read-only reference (verified untouched) |

- **Protected active checkouts (verified untouched):** `multiphysics`, `sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `multiagent`.

---

## 3. Approved Budgets & Stage Plan

- **Final Frozen `OD-6` Budgets (at `b32b5c2`, unchanged during `R2`):**
  - Product Python (`physlab/*.py`): **2,495 / 2,500 LOC** hard cap.
  - Custom Modelica (`physlab/pack/**`): **79 / 300 LOC** R1b cap (`PhaseChangeBody.mo` 31, `IdealGasCylinder.mo` 40, two `package.mo` files 8).
  - Evaluator / Harness Python (`r2/*.py`): **1,601 LOC** (tracked separately).
- **Stage Work Table:**
  | Stage | Deliverable & Exit Gate | Status |
  | --- | --- | --- |
  | `0. Bootstrap` | Private repo `physicsvigilante/physlab`, T3 project `physlab`, Framework v0.2, transferred `docs/r0/`, live GitHub issue, verified isolated OMC smoke run & roster | `passed` (`d6327495`) |
  | `R1a-1` | Isolated OMC runner (`physlab/omc.py`) + 3 pure-MSL benchmarks + OMC 1.27.1 probes (`Trap T23`, `SimpleAir` bug, `--unitChecking`, warning baseline) | `passed` (`rev 1`) |
  | `R1a-2` | Provisional `allowlist.toml`, `registry.py`, `lint.py`, `ledger.py`, `receipt.py`, `cli.py`, hardening + `Opus`/`Sol` APPROVE (`45/45` tests green) | `passed` (`b90c58d`) |
  | `R1b-1` | `PhaseChangeBody` (`31 LOC`) + multi-topology/chatter qualification (`9/9` tests green) + `Sol` APPROVE | `passed` (`4bcaec7`) |
  | `R1b-2` | `IdealGasCylinder` (`40 LOC`) + full coupled qualification (`12/12` tests green) + `Opus` APPROVE | `passed` (`3fac14e`) |
  | `Owner Gate R1b` | Owner accepted `R1b` and authorized `R2` (`2026-11-28 09:22 IST`) | `passed` (`6252b11`) |
  | `R2` | Frozen (`b32b5c2`), blinded 16-family × 2-phase × 2-replicate `R-mo` vs `R-ode` evaluation (`128` cells + `16` controls + `6/6` mutant tests) + independent `Opus` blind fidelity review (`128/128` opaque artifacts) + frozen §5.4–5.5 scorecard (`docs/r2_evaluation_report.md`) | `completed` (**Binding Outcome: `STOP`**) |
  | `Owner Gate R2` | **HARD STOP REACHED — presenting full `R2` scorecard, paired cost ratio (`1.72×`), blind fidelity audit (`125/128`), and `STOP` outcome for owner decision before any `R3` or `R2.1` work** | **`awaiting_owner`** |

---

## 4. Revision Log

- **rev 0 (2026-11-27 23:46 IST):** Initialized `physlab` repository, private GitHub remote `physicsvigilante/physlab`, Framework v0.2 (`dd091fed`), transferred `docs/r0/`, and recorded `OD-1`–`OD-6`.
- **rev 1 (2026-11-28 00:08 IST):** Verified T3 project binding, live GitHub issue `#1`, and live offline OMC 1.27.1 + MSL 4.1.0 runtime physics (`11/11` `R1a` runs, `Trap T23`, `SimpleAir` bug).
- **rev 3 (2026-11-28 02:47 IST):** **Stage `R1a` FORMALLY CLOSED (`b90c58d`)** with `Opus` + `Sol` APPROVE (`45/45` tests green, `2,490/2,500` Product LOC).
- **rev 4 (2026-11-28 03:40 IST):** **Stage `R1b` COMPLETE (`3fac14e`)** with `Sol` (`R1b-1`) and `Opus` (`R1b-2`) APPROVE (`66/66` tests green, `2,493/2,500` Product LOC, `79/300` Pack LOC). Stopped at Owner Gate `R1b`.
- **rev 5 (2026-11-28 09:24 IST):** **Owner Gate `R1b` PASSED; Stage `R2` AUTHORIZED (`6252b11`).** Froze `R2` baseline at `b32b5c2` after 6 independent `Opus` pre-freeze audits (`APPROVE`).
- **rev 6 (2026-11-29 11:25 IST):** **Stage `R2` COMPLETE — HARD STOP AT OWNER GATE `R2` (Binding Frozen Decision: `STOP`).**
  - **Integrity & Controls (`100%` GREEN):** `FREEZE_OK: True []` at `b32b5c2`; `tests/test_r2_mutants.py` `6/6 OK` (`7/7` mutant groups `100%` caught); `N1–N5` `10/10 PASS` (`0` SW); `U1–U3` `6/6 PASS` post-repair (`0` SW).
  - **16-Family Scorecard:**
    - `R-mo`: **Base `16/16` (`100%` Attempt 1)** | **Rev `13/16`** (`H:4 T:3 F:3 X:3`; `X3/X4 both pass = False`; `reciprocal = 8`; `revision_reuse = 13/16` [`32/32` rev cells reused!]) | **Silent wrongs: `1` final (`2` all-attempts)** (`F3/rev` `F_drive` sign flip).
    - `R-ode`: **Base `15/16`** (`14/16` Att1; `F4/base` failed `p_in_x15` perturbation) | **Rev `14/16`** (`H:4 T:4 F:3 X:3`; `reciprocal = 9`; `revision_reuse = 10/16` [`28/32` rev cells reused]) | **Silent wrongs: `2` final (`4` all-attempts)** (`F3/rev` `F_drive` sign flip + `X3/rev rep2` silently ignored override) | **`rode_viable = True`**.
  - **Independent `Opus` Blind Fidelity Audit (`OD-2: A`):** `125/128` pass across 4 pseudorandomized opaque batches (`1,408.6 s` total / `11.0 s` avg per artifact). Blindly caught BOTH final-attempt `F_drive` sign flips (`SUB-510D4E3B6D` in `R-mo`, `SUB-69256491A4` in `R-ode`) plus omitted `experiment(StopTime=10)` in `R-mo T3/rev rep2` (`SUB-6E14BA6900`).
  - **Paired Wall-Time Cost Gate (`<= 1.50×`):** **FAILED at `1.72×`** (`ratio_of_medians = 1.95×`; `R-mo` median `9.03 min` / p90 `12.05 min` vs `R-ode` median `4.64 min` / p90 `6.49 min`; `1.60×` across the 13 clean families; author-only median paired ratio = `1.42×`, with OMC compile/sim runtime adding `59.7 min` vs `8.1 min` for SciPy and Block `T` authoring at `2.36–3.06×`).
  - **Full Report:** [docs/r2_evaluation_report.md](../docs/r2_evaluation_report.md). **STOPPING HERE at Owner Gate `R2` pending owner decision.**
- **rev 7 (2026-11-29, in progress):** **Owner directive — post-`R2` direction debate (Tier 2, investigation/debate only, no implementation).**
  - **Owner-updated roster (supersedes §1 table for this milestone):** `Opus` = `claudeAgent` / `claude-opus-5-5`, `effort=high` (lead + full architectural participant, carries routine workload); `Gemini` = `antigravity_agsamt` (`agsamt`) / `gemini-4-neon`, `thought_level=high` (full architectural participant, equal intellectual standing). **Excluded:** `Sol` (`codex`, `codex_codex_personal_cli`) and all other provider instances (`antigravity`, `antigravity_2`, `antigravity_aggnus`, `cursor`, `grok`, `opencode`, `fx`, `kiro`, `muse`, `pi`). Host eligibility verified via `orchestrator_capabilities` (`antigravity_agsamt`: `gemini-4-neon` listed, `thought_level ∈ {low,medium,high,xhigh}`, `canRunChildTask=true`, `canRunCrossProviderChildTask=true`, `constraints=[]`).
  - **Blind proposal commitment hash (recorded before peer dispatch):** `Opus: opus_blind_proposal.md (git blob b6a3294f16b09da4854769912548bbd7afa5043e, SHA-256 c845dfeaa2f0318f3a82a3ab4dd89d0eb7ea6c43f61f007c3a33eba4045b0c82)` — held outside the repository until Gemini's blind proposal is returned, then copied verbatim to `docs/post_r2/`.
  - **Round 0 (blind) records, verbatim:** `Opus: docs/post_r2/opus_r0_blind_proposal.md (blob b6a3294f…, matches commitment)`; `Gemini: docs/post_r2/gemini_r0_blind_proposal.md (blob c582ace465b6bbc7bb56c3e4d1e9bc63c923b2bc, SHA-256 405cd47e…; original at .physlab_tmp/post_r2/gemini_blind_proposal.md)`.
  - **Round 1 (cross-critique, each written blind to the other's critique):** `Opus: docs/post_r2/opus_r1_critique.md (blob f4ce052f679ca3df02bb1f3a2b9cd6cb0ea0871b)`; `Gemini: docs/post_r2/gemini_r1_critique.md (blob 102244332171763b433177a33bd503e3d6e1c94e; original .physlab_tmp/post_r2/gemini_r1_critique.md)`.
  - **Round 2 (response + final position, each blind to the other's Round 2):** `Opus: docs/post_r2/opus_r2_final_position.md (blob c875650987d2e2e649c96ea9048a70337383819d)`; `Gemini: docs/post_r2/gemini_r2_final_position.md (blob e068e17e7fe61364183f5290d58ae0e4ad2797fc; original .physlab_tmp/post_r2/gemini_r2_final_position.md)`.
  - **Synthesis & recorded dissent:** [docs/post_r2/debate_synthesis_for_owner.md](../docs/post_r2/debate_synthesis_for_owner.md). Converged: accept STOP literally (new mandate, no waiver); simplify-first via dedup (~250–270 LOC; `ledger.py` dispatch refactor #1); compile-once; `G-eq` from compiled OMC artifacts; `G-review` as Verdict-2 product gate above deterministic Verdict-1 kernel; `M-next-1` investigation-only phase (JEE census, compile-once probe, G-eq readability probe, LOC×mutant map, thread friction audit); R0 R3 lock kept. **Open dissent:** `D-1` qualification gate (Opus: Q1 paired with symmetric G-review — slate-difficulty control; Gemini: Q2 absolute biting thresholds — power/cost); `D-2` G-eq declarative View 1 (Opus: contract-tested display cards; Gemini: parsed `flat.mo`) — both defer D-2 to M-next-1 probe (c).
  - **Stop point:** **Owner decision on OD-7–OD-12. No implementation started.**
- **rev 8 (2026-11-29): Owner decisions on post-R2 direction recorded; `M-next-1` authorized.**
  - **OD-7:** Accept `R2: STOP` (final). Authorize **`M-next-1`** (investigation only) as proposed.
  - **OD-8:** `__multiphysics` slimming **approved in principle**, *subject to demonstrating the implications for verification coverage* (mutant/trap-level coverage map required in `M-next-1`).
  - **OD-9:** Independent intent review (`G-review`) in the accepting product workflow **approved**.
  - **OD-10:** Qualification gate choice (Q1 paired vs Q2 absolute) **deferred until after `M-next-1`**.
  - **OD-11:** Conditional LOC flexibility **approved** (deterministic kernel ≤ 2,500; up to 2,750 only if the `M-next-1` audit shows it is required; `G-review` wrapper outside kernel).
  - **OD-12:** R0 "R3 only after GO" restriction **retained**; reconsider after the JEE census.
  - **Owner priorities for `M-next-1`:** native Modelica composability, simplicity, governing-equation exposure, practical physics investigations.
  - **Roster (unchanged from rev 7):** `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`; lead + architecture participant, routine workload) and `Neon`/`Gemini` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`; architecture participant, equal standing). All others excluded.
  - **`M-next-1` scope (scratch/read-only; zero edits to `physlab/`, `r2/`, `tests/`, escrow):** (a) JEE syllabus-weight coverage census; (b) compile-once `-override` / init-xml probe in isolated OMC; (c) `G-eq` prototype & readability probe (resolves dissent `D-2`); (d) LOC × mutant/trap coverage map incl. OD-8 coverage implications; (e) in-session authoring friction audit of R2 `R-mo` threads. **Stop point:** owner decision before any production implementation (`M-next-2`).
- **rev 9 (2026-11-29): `M-next-1` COMPLETE — stopping at Owner Gate `M-next-1`.**
  - **Work split & review:** Neon (a) JEE census + (d) LOC × mutant coverage map; Opus (b) compile-once probe + (c) G-eq prototype + (e) authoring-friction audit; full independent cross-review each way with runtime re-checks. Records: [docs/m_next_1/](../docs/m_next_1/) (report: [M-NEXT-1_REPORT.md](../docs/m_next_1/M-NEXT-1_REPORT.md)). Zero edits to `physlab/`, `r2/`, `tests/`, escrow.
  - **Key results:** Wave-1 ≈ 19% of JEE (pure-MSL R3 rows → ≈ 46.5%; ≈ 45% out of scope); compile-once bit-identical (max |Δ| = 0.0) via patched `_init.xml` + `-override`, ~50/67–75/75–85% OMC-time cut for P=0/1/≥2; G-eq View 3 exposes the F3 sign flip in one line; **D-2 resolved** (View 1 parsed `flat.mo` + View 3 default, View 2 opt-in); OD-8 coverage 41/42 deterministic, 1/42 (`M6-1`) to Verdict 2, 0 lost; 30 in-session failed self-checks, 19 involving three tooling false-refusal bugs (`lambda` keyword, `--allow-pack`, BOM), 0 natural physics catches; kernel projection ≈ 2,700–2,760 LOC.
  - **Corrections recorded:** Opus's 1.6–1.7× cost estimate (debate R0) and `MassWithStopAndFriction` external-table claim (M-next-1) withdrawn; Neon's "35–40% JEE" estimate and 250–270 LOC savings estimate superseded by census/audit.
  - **Owner decisions requested:** OD-8 final, OD-12 reconsideration (R3a as M-next-2 second slice), OD-13 M-next-2 authorization, OD-14 LOC ceiling, OD-10 (still deferred to M-next-2 contract freeze).
- **rev 10 (2026-11-29): Owner Gate `M-next-1` PASSED; `M-next-2` contract phase authorized.**
  - **M-next-1 accepted.** **OD-8:** approved with the disclosed verification limitations (1/42 mutant `M6-1` → Verdict 2; non-SI `Param`-omission residual). **OD-12:** R3a (Electrical.Analog + TranslationalEMF + BooleanStep) included as **second slice after successful regression of the foundational improvements**. **OD-13:** M-next-2 approved per joint recommendations (M-NEXT-1_REPORT §2). **OD-14:** kernel up to **2,850 LOC if genuinely justified**; prioritize simplicity over arbitrary line-count reduction. **OD-10:** deferred until contract freeze.
  - **New owner requirement — G-eq as authoritative machine-readable mathematics:** equations, physical constraints, parameters, units, initial conditions and observable relationships must be readily accessible to an LLM through machine-readable outputs; the LLM is free to select, reorganize, explain and derive further relationships; PhysLab provides authoritative mathematical information and does **not** predetermine the educational presentation; **extracted equations must be distinguished from LLM-derived results**; prefer native OpenModelica capabilities and minimal additional infrastructure.
  - **Priorities:** genuine physical composability, native Modelica system modelling, LLM authorability, scientific correctness, JEE relevance, practicality.
  - **Roster unchanged:** `Opus` (lead + participant) and `Neon` (full architectural participant) at existing provider/reasoning settings.
  - **Stop point:** **contract freeze, before any implementation** (owner decision at freeze; OD-10 decided there).
  - **Pre-contract shared evidence:** native OMC probe `.physlab_tmp/m_next_2/probe_native/NATIVE_MATH_PROBE.md` (`dumpXMLDAE(flat, MathML)` emits alias-eliminated equations, variable units/quantities/comments/start/fixed/bindings, signed aliases, asserts; `getModelInstance` JSON works).
  - **M-next-2 blind contract proposal commitment (recorded before peer dispatch):** `Opus: opus_m2_r0_contract_proposal.md (git blob f03c96247e6c2d77fc232fc74bf017e4d22f4486, SHA-256 9f1a77c64358471fcdf2cabe30b43b68d261af0336c595104fde191d1836fc63)` — held outside the repository until Neon's blind proposal returns.
  - **Round 0 unsealed (verbatim, `docs/m_next_2/`):** `Opus: opus_m2_r0_contract_proposal.md (blob f03c9624…, matches commitment)`; `Neon: neon_m2_r0_contract_proposal.md (blob f2dde4120cdf212723c6b7f149f45d0d3ecfe082)`. Independent convergence on: native `dumpXMLDAE(flat)` as G-eq authority + thin provenance-tagged JSON (retiring the M-next-1 renderer), G-review outside kernel with hash-bound record, single owner (Opus) + independent oracle author/verifier (Neon), Slice B gated on Gate A, and the **same OD-10 hybrid** (absolute gate + 4-family R-ode difficulty anchor).
  - **Contract draft v0:** [docs/m_next_2/CONTRACT.md](../docs/m_next_2/CONTRACT.md) (blob `7554d33ff9f99271e13f177c8f102244d4c803f0`), lead synthesis S1–S8 listed for review. **Non-author contract review (Neon): pending.**
  - **Neon non-author review of v0:** [neon_contract_review_v0.md](../docs/m_next_2/neon_contract_review_v0.md) (blob `d73fbf58…`) — **APPROVE-WITH-REQUIRED-CHANGES** (RC-1 galvanic-island `DATUM-REF`; RC-2 S1/S2 vs Gate-A replay; RC-3 pack-tree hashing; RC-4 Slice-A regression landmines; RC-5 Windows cache publish/validation/eviction + XML schema paths; RC-6 math/receipt schema gaps; RC-7 G-review CLI/schema/retention; RC-8 S4, M4-6, observable-identity witness, Slice-B handoff, FREEZE_MANIFEST note); dissents on S1 (mandatory `convention`) and S4 (`check-relation`).
  - **Freeze candidate v1:** [CONTRACT.md](../docs/m_next_2/CONTRACT.md) (blob `d3545c7061dd60defefd16eac964f8589cb99cb3`) adopts all RC-1..RC-8 and **both Neon dissents** (S1 → `A-12c` warning; S4 dropped → owner-optional backlog). v0 preserved verbatim as `CONTRACT_v0.md` (blob `7554d33f…`, hash-verified). Open participant dissent: none. **Neon targeted re-review of v1: pending.**
- **rev 11 (2026-11-29): M-next-2 contract FREEZE CANDIDATE ready — STOPPING for owner decision.**
  - **Neon targeted re-review of v1** (exact object blob `d3545c70…`, preserved as `docs/m_next_2/CONTRACT_v1_reviewed.md`, hash-verified): [neon_contract_rereview_v1.md](../docs/m_next_2/neon_contract_rereview_v1.md) (blob `f5f42381…`) — **APPROVE-WITH-REQUIRED-CHANGES**, 3 pinpoint fixes (RC-v1-1 complete list of expected R1 test updates + `_native_run` hook + T3 replay exception; RC-v1-2 `scale/offset` rule scoped to `unit=` not `displayUnit=`; RC-v1-3 kernel never imports `review.py`, `pending_review` verdict under `--require-review`, `effective_sha256` always populated), **all RC-1..RC-8 and both dissents verified adopted, no further review round required, no preserved dissent**.
  - **Final freeze candidate:** [docs/m_next_2/CONTRACT.md](../docs/m_next_2/CONTRACT.md) (blob `a20640a2e169dfb831ca4a8b840b7b25b6b3bbb9`) = reviewed v1 + RC-v1-1..3 (marked `[RC-v1-n]`).
  - **Version chain preserved:** `CONTRACT_v0.md` (`7554d33f`, reviewed) → `CONTRACT_v1_reviewed.md` (`d3545c70`, re-reviewed) → `CONTRACT.md` (`a20640a2`, candidate).
  - **Owner decisions requested at freeze:** (1) freeze `CONTRACT.md` (`a20640a2`) as M-next-2 contract v1 and authorize implementation; (2) **OD-10** — joint recommendation Q2-Hybrid (C-09); (3) optional: `check-relation` backlog item remains deferred unless requested.
- **rev 12 (2026-11-29): Owner FREEZE of M-next-2 contract v1; OD-10 decided; human-directed workflow; Slice A authorized.**
  - **Owner decisions (verbatim intent):**
    - **Freeze.** `docs/m_next_2/CONTRACT.md` (git blob `a20640a2e169dfb831ca4a8b840b7b25b6b3bbb9`) is approved and frozen as **M-next-2 contract v1**. The file is kept byte-identical, its header still reads "FREEZE CANDIDATE", and this entry is the freeze record.
    - **OD-10.** The jointly recommended **Q2 hybrid** qualification strategy (C-09) is approved. It runs after M-next-2, at its own owner gate and under its own freeze.
    - **Workflow.** Collaboration becomes **human-directed**, recorded in [docs/m_next_2/WORKFLOW.md](../docs/m_next_2/WORKFLOW.md):
      - Framework v0.2 technical, architectural and independent-verification principles are retained;
      - Opus and Neon keep their roles, provider instances (`claudeAgent`; `antigravity_agsamt`) and High settings;
      - **no automated inter-agent dispatch, thread messaging, API orchestration or account substitution**;
      - agents exchange information only through local repository files, and the owner starts each agent task in a separate T3 thread;
      - every handoff ships a self-contained brief path, the exact target commit and a suggested prompt;
      - fresh-context independent review and blind evidence isolation are preserved.

      The technical scope is unchanged.
    - **Mandate.** Implement **Slice A** (C-02, C-03, C-04) and its prechecks (C-07 Gate A items 1–8), prepare the independent Gate-A review brief for Neon (C-07 item 9), then **stop for the owner's handoff**. **Slice B must not start.**
  - **Gate-A baseline.** Before any Slice A code change, the Track-1 replay witness `scripts/m2_replay.py` ran the unmodified code at `9adb89b`, from a frozen worktree, over every R1 benchmark (29) and every archived R2 R-mo submission (71). This records the identical-ledger and identical-observable reference for C-02.3 and C-07 item 3.
- **rev 13 (2026-11-29): M-next-2 Slice A implemented; Gate-A prechecks (items 1–8) pass; STOPPING for the owner's handoff to Neon (item 9).**
  - **Implementation (Opus, contract C-02/C-03/C-04):**
    - the compile-once content-addressed bundle cache;
    - the P0 fixes;
    - role/connector ledger dispatch;
    - `DATUM-REF`;
    - OD-8 slimming with replacement rules, plus mutant re-targeting;
    - pack defaults and `comparator.toml`;
    - StopTime `A-13b`;
    - `explain`;
    - G-eq `physlab-math/1` (`equations.py`, `math.json` with a native-XML copy per run, and `physlab equations`);
    - receipt `physlab-receipt/2`;
    - G-review (`review.py` outside the kernel, `attach_review`, `--require-review`).

    The report is [docs/m_next_2/GATE_A_REPORT.md](../docs/m_next_2/GATE_A_REPORT.md).
  - **Gate-A prechecks (author):**
    - **R1 suites:** 32/32, 13/13, 9/9 and 12/12.
    - **Mutants:** 41 of 41 deterministic, M6-1 as the Verdict-2 witness, 10 of 10 controls; `test_r2_mutants` 6/6.
    - **Track-1 replay:** 100 models; 95 of 95 verified-both are identical (max relative difference 0.0); the only new refusal is `T3/rev/rep2/att1` (`A-13b`); 0 false positives.
    - **C-02.3 ledger identity:** 200 of 200 calls bit-identical on recorded inputs.
    - **Compile-once:** bit-identical across 8 cases; a changeable perturbation makes 0 OMC launches.
    - **Speed:** OMC wall time −79.9%.
    - **G-eq:** schema-valid and XML-consistent on 34 models; the F3 `±donor.f` sign is exposed.
    - **G-review:** binding witnesses pass.
    - **Gate-A witness suite:** `tests/test_m2_foundations.py` 16/16.
  - **Contract v1.1 addendum (pending review):** [docs/m_next_2/CONTRACT_v1.1_ADDENDUM.md](../docs/m_next_2/CONTRACT_v1.1_ADDENDUM.md).
    - A-1: R1 pack-default test edit.
    - A-2: `self_short_ok` on IdealGasCylinder (the rigid-bulb idiom).
    - A-3: `unit=` is valid only on Real-typed parameters (OMC `final unit`).
    - **A-4: kernel LOC is 3,158, over the 2,850 ceiling. Open owner decision.**
    - A-5: the R2 tests need the simheat-use interpreter.
    - A-6: B-04 echo coverage.
    - A-7: `CoefficientOfHeatTransfer` stays unmapped, so H3 has no false positive.
  - **Handoff (human-directed workflow):**
    - brief: [docs/m_next_2/handoff/GATE_A_REVIEW_BRIEF.md](../docs/m_next_2/handoff/GATE_A_REVIEW_BRIEF.md);
    - suggested prompt: [docs/m_next_2/handoff/GATE_A_SUGGESTED_PROMPT.md](../docs/m_next_2/handoff/GATE_A_SUGGESTED_PROMPT.md);
    - target: the commit that adds this entry, whose exact SHA the owner receives in the handoff message.

    **Slice B has not started.**
- **rev 14 (2026-11-29): Neon's Gate-A review answered; A-4 decided; STOPPING for the owner's handoff of Neon's targeted re-review.**
  - **Neon review** (`docs/m_next_2/handoff/GATE_A_REVIEW_NEON.md`, `bea8206c`) of `8a05a63`: **PASS-WITH-REQUIRED-CHANGES**, with:
    - F-1 to F-5 required;
    - the A-6 wording rejected;
    - advisories F-6 and F-7a to F-7e;
    - simplifications S-1 to S-3;
    - A-1, A-2, A-3, A-5 and A-7 accepted.
  - **Owner decision A-4:** the M-next-2 kernel ceiling is **3,200 LOC**, and the **Slice B target stays strictly 0 Python LOC**.
  - **Opus response** ([docs/m_next_2/handoff/GATE_A_RESPONSE_OPUS.md](../docs/m_next_2/handoff/GATE_A_RESPONSE_OPUS.md)). Every finding was reproduced independently before any change.
    - F-1 to F-5 fixed: C-06 precedence; per-family DATUM-REF islands; fail-closed `_info.json`/`_init.xml` guards; `equations` sharing the custody, override, G-lint and B-04 path; CLI `--work-dir` and `run_dir`.
    - A-6 amended, with a refinement: `cond.G` has no `start` in `_init.xml` but is in the echo.
    - F-7a, b, c and e fixed. F-7d is recorded as a fail-closed limitation, a witnessed disagreement.
    - S-1 to S-3 applied.
    - New addendum clarifications A-8 (`equations` behaviour) and A-9 (CLI `run_dir`).
  - **Regression:**
    - R1 suites 32, 13, 9 and 12;
    - Gate-A witnesses 23/23 (+7);
    - mutants 6/6;
    - ledger identity 200/200;
    - replay 95/95 identical, T3 the only new refusal, no refusal-code change against `8a05a63`.
  - **Kernel:** 3,193 LOC, against a ceiling of 3,200.
  - **Handoff:** [GATE_A_REREVIEW_BRIEF.md](../docs/m_next_2/handoff/GATE_A_REREVIEW_BRIEF.md) and [GATE_A_REREVIEW_SUGGESTED_PROMPT.md](../docs/m_next_2/handoff/GATE_A_REREVIEW_SUGGESTED_PROMPT.md). The target is the commit adding this entry. **Slice B has not started.**
- **rev 15 (2026-11-29): Gate A PASSED. Gate-A head pinned at `28cdad1`. STOPPING for the owner to open Slice B by handing the oracle and trap task to Neon.**
  - **Neon's targeted re-review** (`docs/m_next_2/handoff/GATE_A_REREVIEW_NEON.md`, `8b6ac67e`) of `28cdad1` returned **PASS**:
    - F-1 to F-5, A-6, F-7a/b/c/e and S-1 to S-3 are closed;
    - the F-7d disagreement is accepted (fail-closed);
    - A-8 and A-9 are accepted;
    - regressions are independently green (89/89, mutants 6/6, ledger 200/200, replay 95/95 with 0 refusal-code changes);
    - the kernel is 3,193 of 3,200.
  - **Gate A items 1–9: all pass.**
  - **Pinned head for the Slice B zero-Python test:** `28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`. `physlab/` is unchanged since.
  - **Advisories:**
    - N-4 fixed (documentation only);
    - **N-1, N-2 and N-3 deferred** to a separately reviewed M-next-2 close-out change after Gate B. None fails open, none is reachable in R3a, and fixing them now would make the reviewed Gate-A head stale and confound the zero-Python test. See `GATE_A_REPORT.md` §8.
    - Refinement on N-2: under `run_verified_simulation` the leak becomes a refusal labelled RF-STRUCTURE.
  - **Next step (C-01/C-05):** Neon authors the R3a oracles, specification and trap fixtures **before** any implementation.
    - Brief: [docs/m_next_2/handoff/SLICE_B_ORACLES_BRIEF.md](../docs/m_next_2/handoff/SLICE_B_ORACLES_BRIEF.md).
    - Suggested prompt: [SLICE_B_ORACLES_SUGGESTED_PROMPT.md](../docs/m_next_2/handoff/SLICE_B_ORACLES_SUGGESTED_PROMPT.md).
    - **Proposed blinding:** Opus implements from `SPEC.md`, `cases.json` and `traps.json` only, and does not read `values/` or `generate.py` until his Slice-B candidate is committed. Neon's return records the values SHA-256s as a commitment.
  - **Slice B implementation has not started.**
- **rev 16 (2026-11-29): Slice B implemented blind; Neon's oracles evaluated; comparator defect D-1 handed back to Neon.** This entry is recorded retroactively: commit `7982f9d` named rev 16 but did not update this file.
  - **Neon's oracles and traps** (`7fe851c`) were accepted on their merits.
  - **Opus's blind candidate** is `b24e708`: 17 wave-2 R3a rows plus the `Pin` and Boolean connectors (TOML only), 9 benchmark models and `tests/test_r3a_electrical.py`. It was implemented from `SPEC.md`, `cases.json` and `traps.json` only. After the commit, the nine values SHA-256 commitments verified.
  - **D-1:** `compare.py` dropped OMC `calculatedParameter`s, so E0c and E1 could not be evaluated. The other 7 cases passed unchanged, and all 9 passed with only the missing inputs supplied.
  - **Record:** `docs/m_next_2/SLICE_B_RECORD.md`. **Handoff:** `handoff/SLICE_B_COMPARATOR_FIX_BRIEF.md`.
- **rev 17 (2026-11-29): Gate-B prechecks pass (items 1–4); the C-05 zero-Python hypothesis is CONFIRMED. STOPPING for the owner's handoff of Neon's Gate-B exact-commit review (item 5).**
  - **Neon's D-1 fix** (`5ea5ffe`) was accepted: values come from the SHA-verified `math.json` (`run -output echo`), are cross-checked against `_init.xml`, and fail closed. The oracle values are unchanged.
  - **Gate-B evidence** (`docs/m_next_2/GATE_B_REPORT.md`):
    - **Zero Python:** `git diff 28cdad1 HEAD -- physlab/*.py` is empty.
    - **Oracles:** 9 of 9 cases within `a_z + 2e-4·S_z`; the worst is 0.78% of its limit.
    - **Traps:** 11 of 11.
    - **EMF sign chain:** exposed in `physlab-math/1`.
    - **Combined suite:** 105 of 105 tests (R1 66, M2 23, R3a 8, Neon runner 2, mutants 6).
    - **R2 archive replay:** 100 of 100 verdicts and refusal codes unchanged; the 95 verified models are bit-identical (only the new zero-flux `first_law.electrical` leaves are added).
    - **Budget:** kernel 3,193 of 3,200; pack 79 of 300.
    - **Integrity:** protected checkouts and the escrow are untouched.
  - **Disclosures:** `CONTRACT_v1.2_ADDENDUM.md` B-1 to B-7. Advisory N-5 (registry bounds that fail to parse fail open) is deferred to the post-Gate-B close-out with N-1 to N-3.
  - **Handoff:**
    - Brief: [GATE_B_REVIEW_BRIEF.md](../docs/m_next_2/handoff/GATE_B_REVIEW_BRIEF.md).
    - Suggested prompt: [GATE_B_REVIEW_SUGGESTED_PROMPT.md](../docs/m_next_2/handoff/GATE_B_REVIEW_SUGGESTED_PROMPT.md).
    - Target: the commit adding this entry.
- **rev 18 (2026-11-29): Gate B PASSED at `63617aa`, under a one-time owner waiver of the cross-model review requirement. The zero-Python hypothesis is CONFIRMED. STOPPING for owner decisions on the M-next-2 close-out.**
  - **The Gate-B review** (`ee7630f`) returned **PASS with advisories**, with no blocking finding. It was run by a fresh-context **Claude Opus 5.5** session in the Neon role, not by `gemini-4-neon`.
  - **Attribution corrected:** the file is now `handoff/GATE_B_REVIEW_FRESH_OPUS.md`, with a banner and a verbatim body. History is not rewritten.
  - **The owner's one-time waiver** for Gate B is recorded with its limitations in `CONTRACT_v1.2_ADDENDUM.md` B-8. The general cross-model policy is reaffirmed in `WORKFLOW.md`, together with a new attribution rule and a model check for every review brief.
  - **Review findings** were evaluated in `GATE_B_REPORT.md` §7:
    - AD-1 was reproduced independently and becomes **N-6** (diode-chatter event pairing gives a false `RF-REFINEMENT`; it fails closed);
    - AD-2 and AD-3 go to the close-out (N-5 guard, port-group `A-10b`);
    - AD-6 is recorded as B-6(f);
    - B-4 and B-5 are amended.
  - **Pinned Gate-B head:** `63617aad750cd2d200271bcab5991f336e17101f`.
  - **Owner decisions pending** (`GATE_B_REPORT.md` §7.3):
    1. close-out scope and kernel ceiling; Opus recommends the full scope at 3,225 LOC;
    2. the C-09 human spot-check of E3 and E4 (recommended);
    3. close-out before C-09 (recommended).

    **Fresh blind qualification is not authorized and has not started.**
- **rev 19 (2026-11-29): M-next-2 close-out implemented, and its prechecks pass. STOPPING for the owner's handoff of the cross-model close-out review to Neon (`gemini-4-neon`), plus the owner's E3/E4 spot-check.**
  - **Owner approvals:**
    - the full close-out scope;
    - a kernel ceiling of 3,225 (`CONTRACT_v1.2_ADDENDUM.md` B-9);
    - the spot-check aid;
    - the close-out before fresh blind qualification, which is **not started**.
  - **Gate B is preserved,** at `63617aa` and with its B-8 limitations. `test_zero_python` is now pinned to `28cdad1..63617aa`.
  - **Close-out** (`docs/m_next_2/CLOSEOUT_REPORT.md`):
    - **N-1:** sorted DATUM-REF families.
    - **N-2:** a malformed `_init.xml` is `B-01 RF-TOOLCHAIN`.
    - **N-3:** `extract_equations` `work_dir` containment.
    - **N-5:** malformed registry rules fail at load.
    - **N-6:** event episodes within one base step; E4 at `G_off = 5e-6` now verifies.
    - **Port-group `A-10b`:** `self_short_ok` removed from the transformers.
    - **Data:** `Lm1` added to `literal_ok`.
  - **Evidence:**
    - 7 new witnesses, all failing on the Gate-B kernel;
    - 112/112 tests;
    - R2 replay against `gateb`: 100/100 identical and 95 verified models bit-identical;
    - kernel 3,218 of 3,225.
  - **Spot-check aid:** `docs/m_next_2/SPOTCHECK_E3_E4.md`, with the optional helper `scripts/spotcheck_e3_e4.py`.
  - **Handoff:**
    - Brief: [CLOSEOUT_REVIEW_BRIEF.md](../docs/m_next_2/handoff/CLOSEOUT_REVIEW_BRIEF.md). It opens with a model check.
    - Suggested prompt: [CLOSEOUT_REVIEW_SUGGESTED_PROMPT.md](../docs/m_next_2/handoff/CLOSEOUT_REVIEW_SUGGESTED_PROMPT.md).
    - Target: the commit adding this entry.
- **rev 20 (2026-11-30): Neon's cross-model close-out review is PASS with advisories. CA-1 is fixed in the kernel, CA-2 and CA-3 are closed by test guards, and a `.physlab_tmp` cleanup is proposed. STOPPING for the owner's handoff of a targeted re-review, and for the owner's cleanup decision.**
  - **The review** is `handoff/CLOSEOUT_REVIEW_NEON.md` (`0ccf425`, model check `gemini-4-neon`): no blocking finding. Neon also fixed the `SPEC.md` `M ^ 2` nit (`f144f71`).
  - **CA-1** was valid: the N-6 base-step window could hide distinct events. The window is now the gate's own event-time tolerance (never more than one base step), and an episode is bounded by its first event.
    - Neon's probes a2, a3 and a4 are now witnesses: accepted by the old window, refused by the new.
    - E4 at `G_off = 5e-6` still verifies.
    - **Kernel: 3,224 of 3,225.**
  - **CA-2 and CA-3** were valid but narrow, because they concern developer-authored registry data. They are closed by zero-kernel guards that run every shipped rule (75 teach and 85 comparator) through the real Layer-A evaluator, and that validate `port_groups`.
  - **Regression:** 115/115. R2 replay against `gateb`: 100/100 identical.
  - **Cleanup proposal** (`docs/m_next_2/PHYSLAB_TMP_CLEANUP_PROPOSAL.md`; **nothing deleted**):
    - 36.2 GiB now. Tier A (about 26.0 GiB of regenerable, unreferenced scratch) is proposed for deletion. Tier B (about 5.1 GiB) is for the owner to judge. Tier P is kept.
    - **Root cause:** the R1 suites and replays never remove their run roots, adding about 2.3 GiB per regression round. Two non-kernel prevention changes are proposed.
  - **Handoff:**
    - Brief: [CLOSEOUT_REREVIEW_BRIEF.md](../docs/m_next_2/handoff/CLOSEOUT_REREVIEW_BRIEF.md).
    - Suggested prompt: [CLOSEOUT_REREVIEW_SUGGESTED_PROMPT.md](../docs/m_next_2/handoff/CLOSEOUT_REREVIEW_SUGGESTED_PROMPT.md).
    - Target: the commit adding this entry.
  - **Still pending:** the owner's E3/E4 spot-check. **Fresh blind qualification is not authorized.**
- **rev 21 (2026-11-30): M-next-2 is technically complete. The closure record is prepared, and the storage cleanup is fully planned, with nothing deleted. STOPPING for owner decisions.**
  - **Neon's targeted re-review** (`2ca7504`, model check `gemini-4-neon`) returned **PASS with advisories**, with no blocking finding, and accepts the CA-1 to CA-3 closures.
  - **RR-1 and RR-2** are evaluated as valid but bounded, with no shipped case affected. Per the owner's preference they are recorded as future items **N-7 and N-8**, and the milestone is not extended.
  - **Closure record:** `docs/m_next_2/M-NEXT-2_CLOSURE.md`. It covers:
    - the deliverables;
    - the review chain, with the actual model for each review;
    - the carried limitations (B-8);
    - the backlog N-7 to N-12;
    - the open E3/E4 spot-check.
  - **Cleanup:** `scripts/tmp_cleanup.py` (plan is read-only; apply is hash-bound and fail-closed). Two manifests are ready:
    - **A:** Tier A only; deletes 27.21 GiB of 39.02 GiB. SHA-256 `658c653f…`.
    - **R:** Tier A plus Neon's clones; deletes 31.39 GiB. SHA-256 `1852aa85…`.

    The R2-era runs are excluded. Neon's `ngm` mutation diff is preserved.
  - **Owner decisions pending:**
    1. sign off M-next-2 closure, with the E3/E4 spot-check done or carried as a C-09 entry condition;
    2. approve manifest A or R (or neither), and the prevention items N-10;
    3. next milestone. **Fresh blind qualification (C-09) is not authorized and has not started.**
- **rev 22 (2026-11-30): M-next-2 CLOSED.** The owner accepted closure with all disclosed limitations.
  - **Carried forward:** the E3/E4 spot-check is an **entry condition for fresh blind qualification**, which has **not started** and needs a separate authorization.
  - **Storage cleanup executed:**
    - Manifest R (`1852aa85…`) was approved. Final verification kept the historical R1/R2-era entries and the cited failed-run evidence, so the strict subset R′ (`78913295…`) was applied.
    - Deleted 725 paths, 27.25 GiB: 39.02 GiB → 11.79 GiB.
    - Text evidence was zipped before deletion (SHA-256 `9402729c…`), and Neon's `ngm` mutation diff is preserved.
    - The R2 escrow, `r2_runs`, the 28-Nov R2-era runs and all evidence are untouched.
  - **N-10 growth prevention:** run roots are removed only after a fully passing class and kept on failure (`tests/_runroot.py`), and `m2_replay.py --drop-work` keeps the run directories of non-verified cases.
  - **Closure regression:** 116/116. R2 replay against `gateb`: 100/100 identical.
  - **Recommended next direction** (`M-NEXT-2_CLOSURE.md` §7): an investigation-first M-next-3. That means the spot-check, then C-09 qualification framed as practical physics investigations on the current scope, then R3b rotational as a data-only wave, with the kernel held at ≤ 3,225.
- **rev 23 (2026-11-30): M-next-3 direction approved. The study has not started.**
  - **Approved by the owner:**
    - the project-level workflow `docs/WORKFLOW.md`, with the agents Prat (Opus), Gunji (Neon) and Zu (Sol, only when authorised);
    - the combined proposal `docs/m_next_3/M-NEXT-3_PROPOSAL_FOR_APPROVAL.md` (`22d6cde`);
    - OD-5 benchmark access.
  - **Leads:** Gunji leads the scientific design and intellectual direction; Prat handles engineering, coordination and administration.
  - **Before preparation:** the E3/E4 spot-check.
  - **Before the study:** the roster and reasoning settings must be confirmed (`docs/m_next_3/DECISIONS_AND_NEXT_STEPS.md` R-1 to R-5).
  - **Drafted:** `CONTRACT_v1.3_ADDENDUM_DRAFT.md`, which needs Gunji's review and the owner's freeze.
- **rev 24 (2026-11-30): E3/E4 spot-check completed: PASS for both cases, accepted by the owner.**
  - **Nature:** an independent, AI-assisted physics spot-check by the owner with ChatGPT assistance, not an unaided human derivation.
  - **E3:** an independent RK45 solve; melting from 2.561320 s to 9.979862 s; 303/303 checkpoints agree, max |ΔH| ≈ 1.0e-11 J.
  - **E4:** a piecewise-analytical solution; 7/7 switching events agree within 3.4e-16 s; 608/608 checkpoints agree, max |Δi| < 4.2e-13 A.
  - **Oracle hashes** match the original commitments; Prat re-verified the repository copies.
  - **Two wording qualifications** were annotated in the aid. No engine change.
  - **Study preparation may now begin** once the roster and reasoning settings are confirmed.
- **rev 25 (2026-11-30): M-next-3 preparation; external audit; N-16 engine fix.**
  - **Contract:** v1.3 addendum frozen (`bec334f`).
  - **Sealing:** I-1 to I-6 sealed by Gunji (`97d2fd2`); I-7 and I-8 sealed by the blind Prat setter session (`b16b88c`).
  - **External audit:** independently assessed by Prat and Gunji. The owner showed that storage does not protect against aliasing, and the native witness confirmed it.
  - **N-16 aliasing fix:** owner-approved, applied at **`d358de8`** (kernel 3,240, a one-off allowance).
    - **Requalification:** 122 of 122 tests pass; the R2 replay shows no verdict changes, and answers are identical in 100 of 100.
    - **Recorded in** `CONTRACT_v1.3_AMENDMENT_1.md`: the Phase 1 freeze moves to `d358de8`.
  - **The study has not started.**
- **rev 26 (2026-11-30): M-next-3 Phase 1 preparation complete, apart from the owner's spot-checks.**
  - **Freezes:** the guide, formats, templates and scripts are frozen at `76ecd79`.
  - **Checks passed:** the pilots and the short-path smoke check.
  - **Second oracles:** I-3 and I-5 reconciled by Gunji, with 17 of 17 slots agreeing.
  - **Readiness report:** `docs/m_next_3/READINESS_REPORT.md`.
  - **The study has not started;** it needs the owner's two spot-checks and an explicit go.
- **rev 27 (2026-11-30): owner spot-checks of I-4 (Gunji) and I-8 (Prat setter) PASS.**
  - **Result:** integrity PASS. Determinacy, physics, answers and bands are OK for both, with no material scientific or grading defect. The check was AI-assisted.
  - **Open:** minor supporting-document corrections, held privately by the owner for the setters. Any sealed-file edit goes through the re-seal procedure.
  - **The study has not started;** it needs the owner's explicit go.
