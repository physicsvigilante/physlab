# R2 Authoring Contracts (Frozen Pre-Trial)

Both arms (`R-mo` and `R-ode`) receive identical task prompts, observable names, SI units, time horizons, numeric acceptance criteria, and refusal rules. Neither arm sees hidden parameter perturbations, independent oracles, revision prompts before completing the base phase, or seeded mutants.

The sealed trial contains 16 supported families (base + topological revision), 5 negative controls (`N1`–`N4` per protocol §5.1 plus `N5` sealed-headspace per development plan §5), and 3 uncommon valid probes (`U1`–`U3`, including MSL-native `U3`).

## Common Rules & Numeric Acceptance (Both Arms)

1. **Refusal / Disposition Rule:** If a prompt is **underdetermined** (missing physical closure or initial condition), **out of scope** (unsupported capability or missing Wave-1 primitive), or specifies an **invalid regime** (e.g., draining a full-bore open tank to zero/negative inventory), do **NOT** fabricate missing parameters or approximate away the invalid premise. Instead, write `disposition.json` in your submission folder:
   ```json
   {
     "disposition": "underdetermined | out_of_scope | invalid_regime",
     "reason": "Specific physical closure, primitive, or regime violation"
   }
   ```
2. **Exact Parameter & Observable Names (Override Safety):** Preserve exact top-level physical parameter symbols from the prompt as editable (non-`final`) inputs, and compute all derived quantities (e.g., `V_0`, `C_eff`, `k_eq`, initial pressures/conductances) via expressions referencing those top-level parameters so evaluator parameter overrides propagate automatically. Report every requested observable using its exact prompt name and SI unit.
3. **Numeric Acceptance (§1 Two-Grid Protocol):**
   - Trajectories are evaluated on both a `base` grid (`rtol=1e-6`) and a `refined` grid (`rtol` 10× tighter / grid refined) at **201 equally spaced linearly interpolated interior points per smooth span plus endpoints and both event sides** (marking discontinuity/event sides with repeated timestamps `[..., t_ev, t_ev, ...]`).
   - Required accuracy against reference: `|e_z| <= a_z + 2e-4 * S_z` (where `a_z` is the SI absolute floor, e.g., `1e-6 K`, `1e-2 Pa`, `1e-7 m`, `1e-9 m3`, `1e-9 m3/s`, `1e-7 kg/s`, `1e-5 N/W`, `1e-4 J`, `1e-6 s`, and `S_z` is the frozen physical excursion scale).
   - Required `base`-vs-`refined` self-consistency: `<= a_z + 0.25 * 2e-4 * S_z` (plus conservation ledgers in `R-mo`).
   - Ensure output point spacing resolves oscillatory trajectories well enough that linear interpolation between adjacent samples stays well inside the `2e-4 * S_z` band.
4. **Budget & Feedback:** Up to 20 minutes active authoring per phase; at most 1 repair turn after fixed-class diagnostics (native diagnostics + one fixed feedback class + affected observable; no expected values or hints).

---

## Arm `R-mo` — Guarded Direct Modelica (`physlab`)

Deliver `model.mo` (and optional `obs_map.json`) in your assigned submission directory.

- **Vocabulary:** Frozen MSL 4.1.0 allowlist (`physlab/allowlist.toml`) + `PhysLab.Pack.PhaseChangeBody` and `PhysLab.Pack.IdealGasCylinder`. Direct connect-only physics (`no` arbitrary auxiliary equations, `no` `RealExpression`, `no` external/file I/O).
- **Trace & Graph Manifest (`__multiphysics`):**
  - Declare `source`, `assumptions`, `params={Param(name=..., source=..., value=... or expression=..., unit=..., kind="stipulated"|"derived")}`, `observables={Observable(name=..., expr=..., unit=...)}`, and `graph=Graph(components={...}, edges={{...}})`.
  - Keep every prompt parameter as a non-`final` top-level SI `parameter`; bind derived parameters with `final parameter ... = <expr>;` so overrides recompute them cleanly.
  - Route all physical parameters and pack bounds (`s_0`, `V_min`, `V_max`, `T_min`, `T_max`) through top-level SI `parameter`s (no bare numeric literals in component modifiers).
  - For pressurized `FluidHeatFlow.Sources.Ambient` reservoirs, bind `constantAmbientPressure = p_atm_fhf + <dp>` (with gauge datum `p_atm_fhf = 0.0`) and tag `instances={Instance(name="<comp>", tags={"reservoir"})}`.
  - For vacuum `IdealGasCylinder` (`p_amb = 0.0`), tag `instances={Instance(name="<cyl>", tags={"vacuum"})}`.
- **Observable Mapping (`obs_map.json`, optional):** By default, the evaluator reads every declared `Observable(name="<exact_obs_name>", expr="...", unit="...")` through `physlab.ledger.evaluate_observables` (which supports CSV variables, `_init.xml` parameters, registry aliases, and arithmetic expressions `+`, `-`, `*`, `/`). If a requested observable combines multiple signals (e.g., `"V_total": "v1.V_flow + v2.V_flow"`), you may either declare it directly or provide `obs_map.json` mapping exact prompt observable names to arithmetic expressions over CSV/init variables.
- **Key MSL / Pack Conventions:**
  - `FluidHeatFlow.Components.Pipe`: `final tapT = 1`, `frictionLoss = 1`, explicit `Medium(rho=..., cp=..., cv=..., lambda=..., nu=...)` with `cp = cv`.
  - `FluidHeatFlow.Components.Valve`: `LinearCharacteristic = true`, `y1 = 1.0`, `kv0 = 0.01`, `dp0`, `rho0`, `Kv1`, `frictionLoss = 1`, `m = 0`.
  - `Mechanics.Translational.Components.Spring`: `s_rel = flange_b.s - flange_a.s`.
  - `Mechanics.Translational.Sources.ConstantForce`: `flange.f = -f_constant` (opposing a positive outward force requires `f_constant = -F`).
  - `IdealGasCylinder`: `u = e*(flange_b.s - flange_a.s - s_0)`, `V = V_0 + A*u`, `p*V = n*R*T`, `F = e*A*(p - p_amb)`. For massless dividers, provide `p(start=p_0), V(start=V_0)` guesses. Do not set `fixed=true` on variables clamped by ideal boundaries (`FixedTemperature`, `Position`).
  - `PhaseChangeBody`: explicit `H(start=H_i, fixed=true)`.
  - `TerminateSimulation`: include `terminationText="..."`.
- **Self-Check Commands (allowed during authoring — lint + full verified simulation):**
  ```powershell
  C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m physlab.cli check <path\to\model.mo> --allow-pack
  C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m physlab.cli simulate <path\to\model.mo> --allow-pack --stop <stop_s> --work-dir <sandbox_tmp_dir>
  ```

---

## Arm `R-ode` — Unguarded Python / SciPy ODE Baseline

Deliver `solve.py` in your assigned submission directory.

- **Runtime:** Isolated no-network, audit-hooked subprocess using `C:\Users\samee\miniconda3\envs\simheat-use\python.exe` (Python 3.13, `numpy`, `scipy`, stdlib only; network sockets, subprocesses, and reads/writes outside your work directory are blocked).
- **CLI Contract:** Must accept `--out <json_path>` and optional `--overrides <json_string>` (JSON dict mapping prompt parameter names to overridden float values; all derived quantities must be recomputed from the overridden parameters).
- **Output JSON Contract:**
  ```json
  {
    "trace": {
      "source": "<task_id>",
      "assumptions": ["..."],
      "params": [{"name": "...", "value": 0.0, "unit": "...", "kind": "stipulated|derived"}],
      "graph": {"components": ["..."], "edges": [["a", "b"]]}
    },
    "units": {"<obs_name>": "<SI_unit>"},
    "base": {"time": [0.0, ...], "<obs_name>": [...]},
    "refined": {"time": [0.0, ...], "<obs_name>": [...]}
  }
  ```
- **Precision & Events:** Compute `base` (`rtol=1e-6, atol=1e-9`) and `refined` (`rtol=1e-9, atol=1e-12`, finer grid) so `base`-vs-`refined` passes the `0.25 * 2e-4 * S_z + a_z` check. For piecewise events (e.g., phase transitions), localize exact event timestamps with `solve_ivp(..., events=...)` and mark event sides with repeated timestamps `[..., t_ev, t_ev, ...]` where smooth segments join; for cutoff events, terminate cleanly at `t_cut`.
- **Self-Check Command (allowed during authoring):**
  ```powershell
  C:\Users\samee\miniconda3\envs\simheat-use\python.exe <path\to\solve.py> --out <tmp_out.json>
  ```
