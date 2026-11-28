# physlab Engineering & Scientific Policy

This policy pairs with Multiagent Framework v0.2 ([framework/README.md](framework/README.md)) and governs all `R1a`, `R1b`, and future authorized development in `physlab`.

## 1. Scientific & Physical First Principles

1. **Modelica-native first:** Whenever a new physical system or benchmark is encountered, first investigate whether it can be expressed through existing MSL 4.1.0 components and Modelica equations before proposing new custom components, engine changes, or authoring-rule modifications.
2. **Reusable physical primitives only:** Never add problem-specific hacks or bespoke per-case solvers. Every custom Modelica component must own a genuine, reusable physical law on unmodified MSL connectors and pass independent multi-topology qualification.
3. **Genuine conservation & physical soundness:** Sharing OpenModelica does not prove physical correctness. Every qualified model must satisfy local and global mass closure, per-family and combined energy conservation (including inter-family transfers and ambient work), signed force/momentum balance, Second-Law entropy production ($\sigma \ge 0$), and 10× numerical refinement invariance.
4. **Separate numerical verification from lesson fidelity:** Passing `G-lint`, `G-ledger`, and refinement proves a model is physically consistent (`Verdict 1`), NOT that it matches the intended physical apparatus (`Verdict 2`). Source-intent fidelity (`G-trace` manifest + independent review under `OD-2: A`) is explicitly tracked and never conflated with solver closure.
5. **Provisional authoring restrictions:** Wave-1 authoring guardrails (`Layer A0/A`, `allowlist.toml`) are provisional safety rails designed to prevent silent MSL defaults, datum errors, and singular initializations—not permanent architectural limits. Relaxations must be justified by runtime evidence and regression controls.
6. **Code budgets as anti-bloat discipline:** Product Python targets `1.5 kLOC` (`2.5 kLOC` hard cap; evaluator/harness tracked separately). Custom Modelica targets `≤ 0.3 kLOC` in `R1b` (`0.8 kLOC` cap). Never sacrifice physical correctness or safety checks to meet a line count; instead cut speculative abstractions and defer unverified features.

## 2. Evidence Separation (Framework v0.2 Alignment)

Never allow one evidence class to stand in for another:
- **Static inspection:** Exact citations to `physlab` source, pinned `MSL 4.1.0` paths/lines, or `pin-001` snapshots.
- **Analytical derivation:** Closed-form oracles, sign/datum derivations, and perturbation checks.
- **Executable runtime evidence:** Live isolated `omc.exe` execution citing exact binary SHA-256, MSL tree path, solver, tolerances, and refined-grid residuals.
- **Independent review / authoring trial evidence:** Unfiltered multi-agent cross-review (`Neon`, `Sol`, `Opus`) and (when separately authorized) blinded `R2` authoring runs.

## 3. Workspace, Toolchain & Protected-Repository Boundaries

1. **Isolated OpenModelica execution (mandatory):** Every `omc.exe` invocation must run inside a dedicated scratch directory under `C:\Users\samee\Documents\physlab\.physlab_tmp\` with `TEMP`, `TMP`, `APPDATA`, `LOCALAPPDATA`, and `OPENMODELICALIBRARY` explicitly pinned/redirected so **zero files are ever written** to `sim_fl`, `sim_therm`, or any external directory.
2. **Protected repositories (strictly off-limits for writes):** Never modify, fetch in, switch branches in, or install dependencies into:
   - `C:\Users\samee\Documents\multiphysics` (architectural research archive)
   - `C:\Users\samee\Documents\sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `C:\Users\samee\multiagent`
3. **Immutable `pin-001` reference snapshots (`C:\Users\samee\multiphysics-snapshots\`):** Read-only access preserved by absolute path only (zero NTFS junctions, symlinks, or Git submodules). Verify `HEAD`, `HEAD^{tree}`, `0` porcelain v2 entries, and `0` reparse points at every milestone boundary.
4. **Live status tracking:** Maintain the GitHub issue `"Live Project Status & Owner Decisions"` on `physicsvigilante/physlab` continuously at every stage boundary.

## 4. Multiagent Governance & Authority Gates

- **Authorized Roster (equal intellectual standing):** `Neon` (`antigravity` account `ag024` / `gemini-4-neon`, `thought_level=high`, lead + full participant), `Sol` (`codex_codex_personal_cli` / `gpt-6.2-sol`, `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard`), `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high, fastMode=false, ultracode=false`). Regular `codex`, `antigravity_aggnus`, `antigravity_2`, and all other provider instances and models are excluded. Never auto-failover across instances or change reasoning settings (Row K). Distinguish configured vs host `executedModel` telemetry (Row G1/G2).
- **Stage gates:** Verify bootstrap & isolated OMC before development → qualify `R1a` before `R1b` → qualify `R1b-1` (`PhaseChangeBody`) and `R1b-2` (`IdealGasCylinder`) sequentially → Owner Gate `R1b` (passed) → execute frozen, blinded `R2` (`R-mo` vs `R-ode`) → **STOP at Owner Gate `R2` before any `R3` authorization**.
