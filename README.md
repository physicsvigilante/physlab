# physlab — Modelica-Native, MSL-First Multiphysics Engine

`physlab` is a **Modelica-native forward-simulation and steady-equilibrium engine** built directly on **OpenModelica** and the **Modelica Standard Library (MSL) 4.1.0**, supplemented only by a minimal, qualified custom teaching pack on unmodified MSL connectors.

## Wave-1 Scope

- **Core domains:** Coupled forward simulation and forward steady equilibrium across the physics of `sim_heat` (heat transfer & phase change), `new_therm` (ideal-gas thermodynamics), and `sim_fl` (lumped constant-property liquid networks), plus strictly the **1D translational MSL components** needed for thermodynamic and fluid-mechanical coupling.
- **Custom Modelica pack (`R1b`):** Only two teaching components on standard MSL connectors—`PhaseChangeBody` (`R1b-1`) and `IdealGasCylinder` (`R1b-2`)—qualified incrementally with demonstrated scientific necessity.
- **Outside Wave 1 (preserved via clean MSL seams for `R3`):** General mechanics (`Rotational`, `MultiBody`), electrical circuits, magnetism, spatial PDEs, symbolic analysis, specialized certification, and inverse parameter solving.

## Core Design Principles

1. **Runtime physics first:** Establish verified native OpenModelica simulation physics early before building elaborate supporting infrastructure.
2. **Express via existing Modelica first:** Whenever a new physics problem arises, first test whether it can be expressed cleanly using existing MSL components and Modelica equations before proposing changes to the engine, authoring restrictions, or verification layer. Extend only through reusable physical primitives.
3. **Provisional authoring restrictions:** Initial `G-lint` and allowlist restrictions are pragmatic Wave-1 safety rails, not permanent architectural ceilings.
4. **Simplicity & meaningful code budgets:** Product Python targets `≤ 1.5 kLOC` (hard cap `2.5 kLOC`, evaluator/harness tracked separately); custom Modelica targets `≤ 0.3 kLOC` in `R1b` (cap `0.8 kLOC`). Budgets guard against unnecessary complexity without ever compromising physical correctness.
5. **Reuse scientific knowledge, not legacy architectures:** Build directly on the verified research, benchmarks, reference solutions, and MSL findings archived in [docs/r0/](docs/r0/) and the read-only `pin-001` specialist snapshots without inheriting engine-specific Python solvers or IRs.

## Key Documents

- [docs/r0/development-plan.md](docs/r0/development-plan.md) — Approved Static `R0` development plan (`multiphysics@a75c2c8b`)
- [docs/r0/PROVENANCE.md](docs/r0/PROVENANCE.md) — Owner Gate R0 decisions (`OD-1`–`OD-6`), research provenance & scientific knowledge index
- [POLICY.md](POLICY.md) — Scientific, verification, workspace safety, and multiagent governance policy
- [packets/milestone-packet.md](packets/milestone-packet.md) — Active milestone packet, roster, toolchain pins, and stage gates
- [framework/README.md](framework/README.md) — Vendored Multiagent Framework v0.2 (`dd091fed`)
