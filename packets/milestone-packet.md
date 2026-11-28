# Milestone Packet — physlab (rev 5)

- **Packet metadata:** `rev 5` | Updated `2026-11-28 09:24 IST` | Location `packets/milestone-packet.md` | Storage: **Git-versioned** (`https://github.com/physicsvigilante/physlab`, branch `main`)
- **Framework adopted:** Multiagent Framework v0.2 (`framework/`, exact 5-file copy from `physicsvigilante/multiagent@dd091fed2c1efdc398ec1c8124283e374f029e55`, tree `5e2bcb45b5e62b9b7946ab6ac18f1cd0af1287e8`; see [framework/PROVENANCE.md](../framework/PROVENANCE.md)).
- **Research origin:** Approved Static `R0` baseline from `physicsvigilante/multiphysics@a75c2c8b816c8c1c841258f9f67bb59e6df37ced` (see [docs/r0/PROVENANCE.md](../docs/r0/PROVENANCE.md) and [docs/r0/development-plan.md](../docs/r0/development-plan.md)).

---

## 1. Current Mandate, Authorized Roster & Stop Point

- **Active Phase:** **Stage `R2` — Frozen, Blinded 16-Family Evaluation (`R-mo` vs `R-ode`)** *(Owner accepted `R1b` and authorized `R2` on `2026-11-28 09:22 IST`)*
- **Operating Tier:** **Tier 2 — Consequential scientific software development** (independent scientific review and multi-agent architectural discussion preserved across `Neon`, `Sol`, and `Opus`).
- **Authorized Scope:**
  - *In scope:* Pre-qualify & freeze `R2` 16-family slate + revisions (`OD-4: A`), 7-group seeded mutant battery, negative & uncommon-valid controls, and segregated evaluator/oracle escrow → execute blinded 2-arm (`R-mo` vs `R-ode`), 2-replicate `R2` trial → run deterministic oracle/ledger grading + independent `Opus` blind fidelity review (`OD-2: A`) → evaluate pre-committed `GO`/`NARROW`/`STRUCTURE`/`STOP` gate.
  - *Out of scope:* **`R3` expansion (requires separate owner authorization at Owner Gate `R2`)**; unrequested `R-struct` arm (`OD-3: A+1`); modifying `multiphysics`, `pin-001` snapshots, or any protected active checkout.
  - *Mandatory stop point:* **Owner Gate `R2`** — stop after `R2` evaluation, audit, and decision report before any `R3` promotion or retest.
- **Authorized Roster (exact owner-approved models & reasoning settings — never auto-failover or substitute under Row K):**

| Handle | Provider instance ID | Driver | Model | Explicit options | Roles | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `Neon` | `antigravity` (account `ag024`) | `antigravity` | `gemini-4-neon` | `thought_level=high` | `lead, coordinator, independent setter & evaluator harness` | `active` |
| `Sol` | `codex_codex_personal_cli` (`Codex Personal CLI`) | `codex` | `gpt-6.2-sol` | `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard` | `blinded R2 authoring (R-mo & R-ode fresh contexts), architect, reviewer` | `active` |
| `Opus` | `claudeAgent` | `claudeAgent` | `claude-opus-5-5` | `effort=high, ultracode=false, fastMode=false` | `independent blind fidelity reviewer (OD-2: A), harness/gate auditor` | `active` |
| *Excluded* | `codex` (regular Codex — replaced by `codex_codex_personal_cli`, **no auto-fallback**), `antigravity_aggnus`, `antigravity_2`, all other instances & models | — | — | — | `none` | `excluded` |

- **Telemetry rule (Row G1/G2):** Report host `executedModel` verbatim on every delegated run; treat unexposed host applied-effort fields as `configured, not verified at runtime`.

---

## 2. Project Binding, Live Issue & Toolchain Pins

- **Repository:** `C:\Users\samee\Documents\physlab` | Remote: `origin` = `https://github.com/physicsvigilante/physlab.git` (private) | Branch: `main`
- **T3 Project:** `physlab` (`id: mcp:321bedde-d020-44cb-9744-b804fb6e772a`, verified via `t3_project_read`: `workspaceRoot = C:\Users\samee\Documents\physlab`, `repositoryIdentity = github.com/physicsvigilante/physlab`)
- **Live Status Issue:** [Live Project Status & Owner Decisions (#1)](https://github.com/physicsvigilante/physlab/issues/1) (linked to coordination thread)
- **Pinned Toolchain & Read-Only Dependencies (zero writes outside `C:\Users\samee\Documents\physlab`):**

| Resource | Path | Pin / Integrity | Access Mode |
| --- | --- | --- | --- |
| **OpenModelica (`omc.exe`)** | `C:\Users\samee\Documents\sim_therm\.tools\OpenModelica\bin\omc.exe` | SHA-256 `461af7f3a8ea20252fa1659902206598739c49f5f5114617a6d8751173bf1da5` | Read-only binary; all temp/APPDATA redirected to `physlab\.physlab_tmp\` |
| **MSL 4.1.0** | `C:\Users\samee\Documents\sim_fl\.omc\roam\.openmodelica\libraries\MSL-4.1.0` | `Modelica/package.mo` present; read-only via `OPENMODELICALIBRARY` | Read-only (`sim_fl` verified `55` porcelain before/after) |
| **Python runtime** | `C:\Users\samee\miniconda3\python.exe` (3.14.9 stdlib) / `Python >= 3.11` | Zero third-party deps for product Python (`tomllib`, `csv`, `json`, `math`, `subprocess`) | Read-only interpreter; optional evaluator uses `numpy`/`scipy` |
| **`pin-001` `sim_heat`** | `C:\Users\samee\multiphysics-snapshots\sim_heat\ac5f643cbd` | `ac5f643cbda87e53e0e675d2ff7c392b73c62659` / tree `aedc996a...` | Immutable read-only reference |
| **`pin-001` `new_therm`** | `C:\Users\samee\multiphysics-snapshots\new_therm\4bba3ad0cd` | `4bba3ad0cd13216ea87a5ccb373139edf9a85bac` / tree `29e0023b...` | Immutable read-only reference |
| **`pin-001` `sim_fl`** | `C:\Users\samee\multiphysics-snapshots\sim_fl\b07f4768eb` | `b07f4768eb56194b086c213ea1940ff851c485d0` / tree `35080d50...` | Immutable read-only reference |

- **Protected active checkouts (zero edits):** `multiphysics`, `sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `multiagent`.

---

## 3. Approved Budgets & Stage Plan

- **Code budgets (`OD-6`):**
  - Product Python (`registry`, `lint_*`, `omc`, `run`, `ledger`, `receipt`, `cli`): **1.5 kLOC soft target / 2.5 kLOC hard cap** (meaningful constraint against bloat, never an incentive to compromise correctness).
  - Evaluator / Harness Python: **~1.5 kLOC soft budget**, tracked separately.
  - Custom Modelica (`R1b` pack): **`≤ 0.3 kLOC` (`R1b`) / `0.8 kLOC` cap**.
- **Stage Work Table:**
  | Stage | Deliverable & Exit Gate | Status |
  | --- | --- | --- |
  | `0. Bootstrap` | Private repo `physicsvigilante/physlab`, T3 project `physlab`, Framework v0.2, transferred `docs/r0/`, live GitHub issue, verified isolated OMC smoke run & roster | `passed` (`d6327495`, issue `#1`, OMC 1.27.1 offline verified) |
  | `R1a-1` | Isolated OMC runner (`physlab/omc.py`) + all 3 pure-MSL benchmarks (11 runs) + OMC 1.27.1 probes (`--unitChecking`, `SimpleAir.setState_psX` bug confirmed, `Trap T23` `final tapT=1` caught, warning baseline verified) | `passed` (committed in `rev 1`) |
  | `R1a-2` | Provisional `allowlist.toml`, `registry.py`, `lint.py` (`Opus`) + `ledger.py`, `receipt.py`, `cli.py`, `R1a` qualification & trap battery (`Sol`) + finalized `S2`/`S6`/`B-01`/`B-05` hardening + independent re-review sign-offs (`Opus` APPROVE, `Sol` APPROVE at `b90c58d`, `45/45` live OMC tests green, `2,490 / 2,500` Product Python LOC) | `passed` (**R1a FORMALLY CLOSED**) |
  | `R1b-1` | `PhaseChangeBody` (`31 LOC` Modelica) + multi-topology & threshold-chatter qualification + `N1`/`RF-NODE` negatives + 201-interior-point two-grid oracles (`9/9` live OMC tests green) + independent `Sol` **`APPROVE`** (`4bcaec7`) | `passed` (**R1b-1 CLOSED**) |
  | `R1b-2` | `IdealGasCylinder` (`40 LOC` Modelica) + `SweptVolume` overlap, moving housing, stepped-area annulus, `I4.16` variations, `I4.25`/3-chamber, `MB-1`, coupled `MB-2` (exhaustion + triple-mass + load/ambient split), `MB-4` (U-tube + clamped-wall contrast + loss peak), bidirectional `X3`, 3-regime `X4` (`12/12` live OMC tests green) + independent `Opus` **`APPROVE`** (`3fac14e`) | `passed` (**R1b-2 CLOSED**) |
  | `Owner Gate R1b` | **Owner accepted `R1b` and authorized `R2` (`2026-11-28 09:22 IST`); switched `Sol` to `codex_codex_personal_cli` (no auto-fallback to `codex`)** | `passed` |
  | `R2` | Frozen, blinded 16-family × 2-phase × 2-replicate `R-mo` vs `R-ode` evaluation + 5 negatives + uncommon valid probes + 7-group seeded mutants + independent `Opus` blind fidelity review (`OD-2: A`, `OD-3: A+1`, `OD-4: A`) | `in_progress` |
  | `Owner Gate R2` | **HARD STOP — present `R2` scorecard, cost ratio, blind fidelity audit, and pre-committed `GO`/`NARROW`/`STRUCTURE`/`STOP` outcome before any `R3` work** | `pending` |

---

## 4. Revision Log

- **rev 0 (2026-11-27 23:46 IST):** Initialized `physlab` repository, private GitHub remote `physicsvigilante/physlab`, exact 5-file Multiagent Framework v0.2 (`dd091fed`), transferred approved `R0` specs and Stage B reviews from `multiphysics@a75c2c8b`, and documented Owner Gate R0 decisions (`OD-1`–`OD-6`). Preparing T3 project registration, live GitHub issue creation, and isolated OpenModelica verification.
- **rev 1 (2026-11-28 00:08 IST):** Verified T3 project binding (`mcp:321bedde-d020-44cb-9744-b804fb6e772a`), created & linked live GitHub issue `#1`, and established live offline OpenModelica 1.27.1 + MSL 4.1.0 runtime physics (`physlab/omc.py`, `benchmarks/r1a/*.mo`, `scripts/r1a_runtime_probes.py`, `docs/r1a_runtime_findings.md`). All 11 pure-MSL `R1a` benchmark simulations passed at `10⁻⁸`–`10⁻¹⁶` accuracy with zero side effects on protected repos; caught real OMC 1.27.1 tearing bug `Trap T23` (`Pipe(m=0)` requires `final tapT=1`), confirmed `SimpleAir.setState_psX` bug (`4.86e-26 K` at `p/p_ref=0.8`), confirmed `--unitChecking`, and verified the exact single benign MSL `aliasConflicts` warning baseline. Stopping cleanly at safe checkpoint (`docs/HANDOFF_TO_PHYSLAB_THREAD.md`) before any `Sol` or `Opus` dispatch so all subsequent development, delegation, and reviews run from the dedicated `physlab` T3 project thread.
- **rev 3 (2026-11-28 02:47 IST):** **Stage `R1a` FORMALLY CLOSED & INDEPENDENTLY SIGNED OFF (`b90c58d`).** Switched coordinator thread `Neon` to authorized `antigravity` (`ag024` / `gemini-4-neon`, `thought_level=high`). Finalized `R1a` foundation (`e046eb2` → `a70ac3d` → `f183164` → `b90c58d`): wired `S2` registry-driven ledger laws including `W1-F05` (`Ambient`) and fail-closed `W_amb`/Tier-F guards; enforced strict `1.0×` `S6` non-growing ledger refinement across all energy families, entropy closure, and mass; pinned `B-01` OMC + MSL archive + `package.mo` + 2,554-file `.mo` tree SHA-256 with clean re-extraction; hardened `B-05` scalarized/token-exact flattened checks, closed grammar (`experiment`, `__multiphysics`), unforgeable `A-12b` trace validation, driven-`Force` face-compensation check, per-element array port checks, `A-14` `n_max` DoS cap, `G-trace` `eval_expr` subscript resolution, `P-04` `dp_small=1`, and shared moving-support/flange `A-11a` ownership. Independent peer re-reviews: **`Opus` APPROVE** (`e046eb2`) and **`Sol` APPROVE** (`b90c58d`, after closing all 6 blockers + 4 edge cases). Verified **45/45** tests green (`32/32` lint/registry + `13/13` live OMC qualification/traps) and **2,490 / 2,500** Product Python LOC. Proceeding to staged `R1b-1` (`PhaseChangeBody`) integration and independent `Sol` review.
- **rev 4 (2026-11-28 03:40 IST):** **Stage `R1b` (`R1b-1` + `R1b-2`) COMPLETE & INDEPENDENTLY APPROVED — HARD STOP AT OWNER GATE `R1b`.**
  - **`R1b-1` (`PhaseChangeBody`, 31 LOC Modelica):** Merged `Opus`'s `20468eb` (`ec31f12`), remediated `Sol`'s review (`98e2787` → `4bcaec7`: explicit `start=` required with `fixed=true`, singular `der(H)=0` banned via `no_der`, exact 201-interior-point protocol §1 grid enforced across all P1/P2/P3/X1 observables on both `base` and `refined` solver grids, updated pack `source.file` paths). Verified **9/9** live OMC tests green; **`Sol` APPROVE** (`4bcaec7`).
  - **`R1b-2` (`IdealGasCylinder`, 40 LOC Modelica):** Merged `Sol`'s `f94003fe` (`1fb81af`), resolved OMC 1.27.1 `+1 stepSize` overshoot on coupled `MB-2` isobaric (`4dc4d03`), remediated `Opus`'s review (`3fac14e`: `MB-2` triple-mass incomplete melt + explicit isobaric `p dV` load/ambient split, `I4.16` `T_i` + `heater_rate` variations, `X4` zero-net-flow window, `X3` bidirectional perturbations, direct ledger `W_amb` checks on `SteppedPiston` outbound half-cycle & `B2` throughput ratio, `MB-4` clamped-wall 3×3 vs finite-wall 4×4 contrast, live `I4.16`/`I4.25` vs `SimpleAir` `T_max` witness, tightened `V_min < V_0 < V_max` assert). Verified **12/12** live OMC tests green (including coupled `MB-2` rigid & isobaric); **`Opus` APPROVE** (`3fac14e`).
  - **Final `OD-6` Budgets:** Product Python = **2,493 / 2,500 LOC** hard cap; Custom Modelica (`physlab/pack`) = **79 / 300 LOC** R1b cap (`PhaseChangeBody.mo` 31, `IdealGasCylinder.mo` 40, two `package.mo` files 8); Qualification Tests & Probe Scripts = **3,041 LOC** (tracked separately: `tests/` 2,666, `scripts/` 375). Total test battery = **66/66** passing (`32` lint/registry + `13` R1a live OMC + `9` R1b-1 live OMC + `12` R1b-2 live OMC). All 6 protected active git checkouts + all 3 `pin-001` snapshots verified untouched. **STOPPING HERE pending separate Owner Gate `R1b` review and `R2` authorization.**
- **rev 5 (2026-11-28 09:24 IST):** **Owner Gate `R1b` PASSED; Stage `R2` AUTHORIZED.** Recorded authorized provider change: `Sol` (`gpt-6.2-sol`, `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard`) switched from `codex` to **`codex_codex_personal_cli`** (`Codex Personal CLI`), verified available via `orchestrator_capabilities` (`canRunChildTask=true`, zero constraints); regular `codex` moved to `excluded` with **zero auto-fallback** (Row K). `Neon` (`antigravity` / `ag024`) and `Opus` (`claudeAgent`) unchanged. Beginning `R2-0` pre-freeze topology qualification, seeded mutant verification, evaluator harness & escrow freeze.
