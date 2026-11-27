# R0 Provenance, Owner Decisions & Scientific Knowledge Index

This document transfers the verified architectural baseline, owner decisions, and scientific knowledge index from the architectural research repository (`physicsvigilante/multiphysics`) into `physlab` so development builds directly on completed research without repetition.

---

## 1. Exact Research Provenance (`multiphysics`)

- **Source repository:** `https://github.com/physicsvigilante/multiphysics` (branch `main`, retained untouched as the research archive)
- **Transferred commit:** `a75c2c8b816c8c1c841258f9f67bb59e6df37ced` (tree `1c3939f8ff728f8ed5d3e51d2aaec0899a55dfd7`, `milestone-packet.md rev 18`)
- **Transferred files (exact byte-identical copies in `docs/r0/`):**

| File | Verified Git Blob SHA-1 | Role |
| --- | --- | --- |
| `docs/r0/development-plan.md` | `2f2f506899037e17b9487b4e413a89b7ccbf2078` | **Approved reconciled R0 development plan** |
| `docs/r0/capability-map-and-roadmap.md` | `5e5d85d67bba4590b5652e0a3c27314ff6fa8001` | Stage A capability map & roadmap (`Neon`) |
| `docs/r0/msl-allowlist-and-guardrails.md` | `d63581ed395c5013de299841b32df603234720a0` | Stage A 35-row allowlist, K1–K11 census & guardrails (`Opus`) |
| `docs/r0/custom-pack-and-r2-protocol.md` | `eaa930a755e6f4849e8a4607d14694a0fa39b743` | Stage A custom pack, closed-form oracles & R2 protocol (`Sol`) |
| `docs/r0/reviews/neon-review.md` | `e082197c7d3d4ab0dc689e5761cc129170a90afb` | Stage B independent cross-review (`Neon`) |
| `docs/r0/reviews/sol-review.md` | `90fa265a84228e22649866b7db513d7239949cc4` | Stage B independent cross-review (`Sol`) |
| `docs/r0/reviews/opus-review.md` | `7ea000e0df1e6ad1b45759a5a41285bd5c30fc87` | Stage B independent cross-review (`Opus`) |

---

## 2. Approved Owner Gate R0 Decisions (2026-11-27)

| ID | Owner Decision | Implementation Consequence |
| --- | --- | --- |
| **`OD-1`** | **B** | Created private repo `physicsvigilante/physlab`, local workspace `C:\Users\samee\Documents\physlab`, and separate T3 project `physlab`. |
| **`OD-2`** | **A** | Include independent source-intent fidelity verification (`G-trace` graph manifest + independent blind fidelity check) alongside numerical/ledger verification. |
| **`OD-3`** | **A + 1** | Retain capable Python comparator (`R-ode` viability gated on correctness only; silent wrongs reported; absolute cost fallback) and defer `R-struct`. |
| **`OD-4`** | **A** | Preserve genuinely blind topology revisions in `R2` (≥ 8/16 sealed-qualified revision topologies; revise `T3` away from public 3-chamber control). |
| **`OD-5`** | **Approved (all 3)** | `Modelica.Fluid` (`Tier C`) strictly evaluator-only in Wave 1; `fixed=false` parameter inverse excluded from Wave 1; non-MSL libraries (`PlanarMechanics`) require separate owner gate. |
| **`OD-6`** | **Approved** | Product Python `1.5 kLOC` target / `2.5 kLOC` hard cap (Evaluator Python tracked separately ~`1.5 kLOC` soft); Custom Modelica `≤ 0.3 kLOC` `R1b` / `0.8 kLOC` cap; plan for full 16-family `R2` (**`R2` execution requires separate owner authorization after `R1b`**). |

**Additional Owner Directives:**
- Establish actual runtime physics early before elaborate infrastructure.
- Qualify `R1a` before `R1b`; qualify `PhaseChangeBody` and `IdealGasCylinder` incrementally and demonstrate their scientific necessity; **stop after `R1b` and present results before `R2`**.
- Keep initial authoring restrictions provisional rather than permanent architectural ceilings.
- Reuse scientific knowledge, benchmarks, reference solutions, proven components, and useful infrastructure from `sim_heat`, `new_therm`, and `sim_fl` without unnecessarily inheriting their architectures.
- Whenever encountering a new physics problem, first test whether existing MSL/Modelica components and equations express it before modifying the engine, restrictions, or verification layer.

---

## 3. Preserved Read-Only Specialist Snapshots (`pin-001`) & Scientific Knowledge Index

Access strictly by absolute read-only path (never copy bulk source code or create junctions/symlinks):

| Snapshot | Path & Pinned Revision | Key Scientific Knowledge & Reference Benchmarks to Reuse |
| --- | --- | --- |
| **`sim_heat`** | `C:\Users\samee\multiphysics-snapshots\sim_heat\ac5f643cbd` (`ac5f643cbda87e53e0e675d2ff7c392b73c62659`) | `docs/CAPABILITIES.md:17-67`; lumped RC thermal benchmarks `H1_D1`, `H1_D2` (mean 308.15 K), `DEV_BRIDGE` (`C_1=676, C_2=1224 J/K`, `G=0.52/0.48 W/K`), radial cylindrical/spherical shell resistances, radiation shield network formulas, and energy-balance verification patterns. |
| **`new_therm`** | `C:\Users\samee\multiphysics-snapshots\new_therm\4bba3ad0cd` (`4bba3ad0cd13216ea87a5ccb373139edf9a85bac`) | `THERMO_REQUIREMENTS_AND_CAPABILITY_MAP.md:7,27-47,79,121-133`; 88 problem records, `F01`–`F14`, `I4.16` (675 K, 3.6 MPa), `I4.25` (`p_f=32 p_0, T_R=4 T_0, T_L=60 T_0, Q=152 n R T_0`), 3-chamber blind transfer test, and ambient-work / entropy-balance invariants. |
| **`sim_fl`** | `C:\Users\samee\multiphysics-snapshots\sim_fl\b07f4768eb` (`b07f4768eb56194b086c213ea1940ff851c485d0`) | `CURRENT_CAPABILITIES.md:11-104`, `experiments/simfl_core/SimFL.mo:977-1004`; piezometric head & Poiseuille laminar calibration, draining-tank/orifice benchmarks, hydraulic press & connected-piston checks, and OpenModelica isolated invocation conventions. |

### Key Verified Mathematical & MSL 4.1.0 Facts (Do Not Re-Derive)
- **`ValveIncompressible` Torricelli sizing (`MSL:Fluid/Valves.mo:45-47`):** $m_{\text{flow}} = A_v\sqrt{\rho}\,\text{regRoot}(\Delta p) \implies A_v = \sqrt{2}\,C_d a$ (hydraulic-only cross-check; valve is isenthalpic).
- **`FluidHeatFlow` datum & dissipation:** Gauge datum `p_atm_fhf = 0` on atmosphere-role boundaries; `reservoir`-tagged driven `Ambient` at `p_atm_fhf + Δp_j`; `Valve.frictionLoss = 1, m = 0, T0fixed = false` (final `tapT = 1`); `Pipe.tapT = 1` (required for $\sigma \ge 0$); `cp == cv` constant-property liquid; single-port `OpenTank` bypass semantics (`Trap T22`).
- **`SimpleAir.setState_psX` MSL 4.1.0 bug (`Media/package.mo:6280-6281`):** Missing `/cp` on `R_gas*ln(p/p_ref)`; probe and isolate in `R1a`, never use in sealed routes.
- **`Blocks` & `Translational` traps:** `CombiTimeTable` always calls external C even when `tableOnFile=false` (use literal `TimeTable` + `Sine`); `Position(exact=true)` sets dummy `v = 0, a = 0` (`Trap T21`) and requires C² drive (`Sine`/`Constant`) when sharing a flange with `Mass`; `ConstantForce.f = -f_constant` (`Trap T08`).
- **`PhaseChangeBody` & `IdealGasCylinder` closure:** `PhaseChangeBody` requires `init.vars = ["H"]` and `node_policy = "finite_resistance_only"` (`RF-NODE`); `IdealGasCylinder` requires shared `p_amb` (`DATUM-P-GAS`) and supports massless dividers (`I4.25`) under per-DOF `A-11a/b` initialization.
- **Coupled benchmarks (`MB-1`–`MB-9`):** Full closed-form oracles live in [docs/r0/custom-pack-and-r2-protocol.md](custom-pack-and-r2-protocol.md) §§2–4 (independently verified in [docs/r0/reviews/opus-review.md](reviews/opus-review.md) §4.1 and [docs/r0/reviews/sol-review.md](reviews/sol-review.md) §2).
