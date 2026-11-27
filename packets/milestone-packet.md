# Milestone Packet — physlab (rev 0)

- **Packet metadata:** `rev 0` | Updated `2026-11-27 23:46 IST` | Location `packets/milestone-packet.md` | Storage: **Git-versioned** (`https://github.com/physicsvigilante/physlab`, branch `main`)
- **Framework adopted:** Multiagent Framework v0.2 (`framework/`, exact 5-file copy from `physicsvigilante/multiagent@dd091fed2c1efdc398ec1c8124283e374f029e55`, tree `5e2bcb45b5e62b9b7946ab6ac18f1cd0af1287e8`; see [framework/PROVENANCE.md](../framework/PROVENANCE.md)).
- **Research origin:** Approved Static `R0` baseline from `physicsvigilante/multiphysics@a75c2c8b816c8c1c841258f9f67bb59e6df37ced` (see [docs/r0/PROVENANCE.md](../docs/r0/PROVENANCE.md) and [docs/r0/development-plan.md](../docs/r0/development-plan.md)).

---

## 1. Current Mandate, Authorized Roster & Stop Point

- **Active Phase:** **Bootstrap Verification → Stage `R1a` (Pure-MSL Runtime & Guardrail Qualification) → Staged `R1b` (`R1b-1` `PhaseChangeBody`, `R1b-2` `IdealGasCylinder`)**.
- **Operating Tier:** **Tier 2 — Consequential scientific software development** (independent scientific review and multi-agent architectural discussion preserved across `Neon`, `Sol`, and `Opus`).
- **Authorized Scope:**
  - *In scope:* Verify repo, T3 project binding, live GitHub issue (`"Live Project Status & Owner Decisions"`), agent roster, and isolated OpenModelica execution environment → establish & qualify `R1a` pure-MSL runtime physics and guardrails/ledger → qualify `R1b-1` (`PhaseChangeBody`) and `R1b-2` (`IdealGasCylinder`) sequentially with demonstrated scientific necessity and public `X3`/`X4` pre-qualification.
  - *Out of scope:* **`R2` execution (requires separate owner authorization after `R1b`)**; general mechanics/electrical/magnetism (`R3`); modifying `multiphysics`, `pin-001` snapshots, or any active engine checkout.
  - *Mandatory stop point:* **Owner Gate R1b** — stop after `R1b` qualification and present runtime results, code budgets, and `R2` readiness before starting `R2`.
- **Authorized Roster (exact owner-approved models & reasoning settings — never auto-failover or substitute under Row K):**

| Handle | Provider instance ID | Driver | Model | Explicit options | Roles | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `Neon` | `antigravity_aggnus` | `antigravity` | `gemini-4-neon` | `thought_level=high` | `lead, coordinator, architect, implementer, reviewer` | `active` |
| `Sol` | `codex` | `codex` | `gpt-6.2-sol` | `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard` | `architect, implementer, independent reviewer` | `active` |
| `Opus` | `claudeAgent` | `claudeAgent` | `claude-opus-5-5` | `effort=high, ultracode=false, fastMode=false` | `architect, implementer, independent reviewer` | `active` |
| *Excluded* | `codex_codex_personal_cli`, `antigravity_2`, all other instances & models | — | — | — | `none` | `excluded` |

- **Telemetry rule (Row G1/G2):** Report host `executedModel` verbatim on every delegated run; treat unexposed host applied-effort fields as `configured, not verified at runtime`.

---

## 2. Project Binding, Live Issue & Toolchain Pins

- **Repository:** `C:\Users\samee\Documents\physlab` | Remote: `origin` = `https://github.com/physicsvigilante/physlab.git` (private) | Branch: `main`
- **T3 Project:** `physlab` (ID recorded upon `t3_project_create` in `rev 1`)
- **Live Status Issue:** `"Live Project Status & Owner Decisions"` (URL recorded upon creation in `rev 1`)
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
  | `0. Bootstrap` | Private repo `physicsvigilante/physlab`, T3 project `physlab`, Framework v0.2, transferred `docs/r0/`, live GitHub issue, verified isolated OMC smoke run & roster | `in_progress` |
  | `R1a` | Isolated OMC runner + 3 pure-MSL benchmarks qualified early (`thermomechanical+radiation`, `SweptVolume` + `setState_psX` probe, `FluidHeatFlow` drain/pipe + `Fluid` hydraulic comparator) + provisional `G-lint`/`G-ledger`/`G-receipt` + planted-trap battery + independent peer review | `pending` |
  | `R1b-1` | `PhaseChangeBody` (`≤ 60 LOC` Modelica) + multi-topology & threshold-chatter qualification + `N1`/`RF-NODE` negatives + independent review | `pending` |
  | `R1b-2` | `IdealGasCylinder` (`≤ 80 LOC` Modelica) + `SweptVolume` overlap, `I4.25`/3-chamber, stepped-area, moving-housing, `MB-1`/`MB-2`/`MB-4`, public `X3`/`X4` pre-qualification + independent review | `pending` |
  | `Owner Gate R1b` | **STOP & present `R1a` + `R1b` runtime evidence, budgets, and `R2` readiness for separate `R2` authorization** | `pending` |

---

## 4. Revision Log

- **rev 0 (2026-11-27 23:46 IST):** Initialized `physlab` repository, private GitHub remote `physicsvigilante/physlab`, exact 5-file Multiagent Framework v0.2 (`dd091fed`), transferred approved `R0` specs and Stage B reviews from `multiphysics@a75c2c8b`, and documented Owner Gate R0 decisions (`OD-1`–`OD-6`). Preparing T3 project registration, live GitHub issue creation, and isolated OpenModelica verification.
