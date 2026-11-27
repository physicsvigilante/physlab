# Continuation Handoff — `physlab` T3 Project Thread

- **Handoff Date:** `2026-11-28 00:08 IST`
- **Source Thread:** `multiphysics` architectural research & `physlab` bootstrap thread (all Phase 0 + `R1a-1` runtime physics completed; **zero** `Sol` or `Opus` dispatches executed from `multiphysics` for `physlab`)
- **Target Project:** Separate T3 project **`physlab`** (`id: mcp:321bedde-d020-44cb-9744-b804fb6e772a`, workspace `C:\Users\samee\Documents\physlab`, private remote `https://github.com/physicsvigilante/physlab.git`)
- **Live Status Issue:** [Live Project Status & Owner Decisions (#1)](https://github.com/physicsvigilante/physlab/issues/1)

---

## 1. Completed & Verified Work (DO NOT REPEAT)

1. **Repository & Governance Bootstrap (`d6327495`):**
   - Private repo `physicsvigilante/physlab` initialized on `main` and linked to T3 project `physlab`.
   - Exact 5-file Multiagent Framework v0.2 vendored in `framework/` (`dd091fed`, blob- and SHA-256-verified).
   - Approved `R0` development plan, Stage A specs, Stage B independent cross-reviews, and provenance index transferred verbatim into `docs/r0/` from `multiphysics@a75c2c8b`.
   - `multiphysics` archived at `6e613f5d` (`rev 19`) and strictly untouched hereafter.
2. **Isolated OpenModelica 1.27.1 + Offline MSL 4.1.0 Environment (`physlab/omc.py`):**
   - Pinned `omc.exe` (`C:\Users\samee\Documents\sim_therm\.tools\OpenModelica\bin\omc.exe`, SHA-256 `461af7f3a8ea20252fa1659902206598739c49f5f5114617a6d8751173bf1da5`).
   - Bundled MSL 4.1.0 archive (`7a4bf7de...zip`, SHA-256 `e1c9f6da...`) extracted offline once into `physlab\.physlab_tmp\omc_env\roam\.openmodelica\libraries\MSL-4.1.0` with explicit `loadFile(..., uses=false)` — **zero network calls, zero writes outside `.physlab_tmp/`**.
   - Zero third-party Python dependencies in `physlab/omc.py` (pure Python 3.11+ stdlib: `C:\Users\samee\miniconda3\python.exe` 3.14.9).
3. **Pure-MSL `R1a-1` Runtime Qualification & Empirical OMC Probes (`benchmarks/r1a/*.mo`, `scripts/r1a_runtime_probes.py`, `docs/r1a_runtime_findings.md`):**
   - All **11 pure-MSL benchmark simulations** (`B1_DampedThermal` adiabatic/conduction/radiation; `B2_SweptGas` adiabatic/isothermal/finite-wall forced & free; `B3_FluidNetworks` FHF drain, `Modelica.Fluid` hydraulic comparator, `+100/0` & `+80/0 kPa` heated pipe) passed at **`10⁻⁸`–`10⁻¹⁶`** accuracy.
   - **Empirical findings already closed (see `docs/r1a_runtime_findings.md`):**
     - `Trap T23`: `FluidHeatFlow.Components.Pipe(m=0, useHeatPort=true)` requires **`final tapT=1.0`** to avoid OMC 1.27.1 division by `1.0 - pipe.tapT = 0.0` during nonlinear tearing.
     - Exact MSL 4.1.0 parameter spellings: `OpenTank.hTank`, `Medium.lambda`, `Medium.nu`.
     - OMC constant-parameter folding into `*_init.xml` (`read_init_xml_values` implemented).
     - Live confirmation of MSL 4.1.0 `SimpleAir.setState_psX` bug (`T = 4.86e-26 K` at `p/p_ref=0.8`; `setState_phX` exact `0.0 K`).
     - Live confirmation of `--unitChecking` catching `p = T` (`Pa` vs `K`).
     - Exact warning baseline: `B1` has `0` warnings; `B2` and all `B3` models emit **only 1 identical benign MSL-origin `aliasConflicts` warning**.

---

## 2. Unchanged Owner Authorizations & Rules

- **Authorized Scope:** `R1a` + staged `R1b` (`R1b-1` `PhaseChangeBody`, `R1b-2` `IdealGasCylinder`) + isolated OpenModelica execution. **Qualify `R1a` before `R1b`; STOP after `R1b` and present results before `R2` (`R2` requires separate authorization).**
- **Owner Decisions (`OD-1`–`OD-6`):** `OD-1: B`, `OD-2: A` (`G-trace` + blind fidelity review), `OD-3: A+1` (correctness-gated `R-ode`, defer `R-struct`), `OD-4: A` (blind topology revisions), `OD-5: Approved` (`Tier C` evaluator-only, no `fixed=false` inverse, non-MSL pins gated), `OD-6: Approved` (Product Python 1.5 kLOC target / 2.5 kLOC hard cap; Evaluator Python ~1.5 kLOC separate; Custom Modelica ≤ 0.3 kLOC R1b / 0.8 kLOC cap).
- **Authorized Roster (exact settings, Row G1/G2/K, zero failover/substitution):**
  - `Neon`: `antigravity_aggnus` / `gemini-4-neon`, `thought_level=high` (lead + equal participant)
  - `Sol`: `codex` / `gpt-6.2-sol`, `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard`
  - `Opus`: `claudeAgent` / `claude-opus-5-5`, `effort=high, fastMode=false, ultracode=false`
- **Guiding Principles:** Runtime physics first; keep initial authoring restrictions provisional; express new physics via existing MSL/Modelica components before adding custom primitives or changing rules; reuse scientific knowledge/benchmarks/oracles from read-only `pin-001` snapshots without inheriting legacy architectures; keep `multiphysics`, `pin-001`, and all 6 active engine checkouts untouched; maintain GitHub issue `#1`.

---

## 3. Exact Next Steps in the New `physlab` Thread (`R1a-2` → `R1b`)

1. **Confirm binding:** Verify current thread is in T3 project `physlab` (`C:\Users\samee\Documents\physlab`), link issue `#1` (`https://github.com/physicsvigilante/physlab/issues/1`), and check `git status` & `HEAD`.
2. **Execute `R1a-2` in parallel isolated `physlab` worktrees (`Opus` + `Sol`):**
   - **`Opus` slice:** `physlab/allowlist.toml` (all 36 reconciled Wave-1 rows + `Trap T23` `final tapT=1` + `R1b` pack stubs), `physlab/registry.py`, and `physlab/lint.py` (provisional closed-grammar `Layer A0/A`, `DATUM-P-FHF`/`DATUM-P-GAS`, `A-11a/b`, `A-12b` traced units, `node_policy`/`RF-NODE`, `G-trace` manifest check, `Layer B` OMC introspection & warning filter admitting only the verified benign MSL `aliasConflicts` warning) + tests.
   - **`Sol` slice:** `physlab/ledger.py`, `physlab/receipt.py`, `physlab/cli.py`, and `tests/test_r1a_qualification.py` (10× refined-grid local/global mass, per-family & combined energy, force/momentum, 2nd-law entropy, post-hoc observables, dual-verdict `receipt.json`, `R1a` 3-benchmark full qualification & `K1`–`K11`/`T21`/`T22`/`T23` planted-trap battery).
3. **Integrate & Independently Cross-Review `R1a`:** Merge intact, run full `R1a` suite on live isolated OMC, perform independent peer cross-review (`Sol` reviews `Opus` + `Opus` reviews `Sol` + `Neon` audits LOC budget & end-to-end integration), update issue `#1` and `packets/milestone-packet.md`, and close **`R1a`** before starting **`R1b`**.
4. **Execute Staged `R1b` (`R1b-1` `PhaseChangeBody`, `R1b-2` `IdealGasCylinder`):** Implement in parallel (`≤ 0.3 kLOC` custom Modelica total), qualify and independently review sequentially (`R1b-1` → `R1b-2` + public `X3`/`X4`), demonstrate scientific necessity against MSL-only routes, update issue `#1`, verify all protected repos/snapshots, and **STOP at Owner Gate R1b**.
