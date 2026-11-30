# PhysLab authoring guide (current engine, `d358de8`)

PhysLab answers physics questions with **native Modelica models built from admitted library parts.** Every run is checked before you see a number:
- **lint:** structure, admitted classes and modifiers, initialisation;
- **compilation;**
- **conservation ledgers:** energy, entropy, mass, momentum;
- **a 10× refinement check.**

A run that passes returns `verdict: "accepted"` and `verdict_physical: "verified"`; otherwise both are `"refused"`, with a `refusal` code that says why. This guide is all you need to use it.

## 1. Commands
Run from the checkout root, with `C:\Users\samee\miniconda3\python.exe` (standard library only). **Send every physlab call through the logger,** passing only physlab's own subcommand and flags after `--` (do not repeat `python -m physlab.cli`):
```
python scripts/m3/plog.py <work>/plog.jsonl -- <command> [arguments]
python scripts/m3/plog.py <work>/plog.jsonl -- simulate <work>/models/m.mo --work-dir <work>/runs
```
| Command | What it does |
| --- | --- |
| `explain <Class or connector>` | Shows a registry row: ports, mandatory/banned modifiers, bounds, init variables and connector definitions. Accepts a full path, row ID, short class name or connector name. **Use it before using any class.** |
| `check <model.mo> [--allow-pack] [--mode simulate\|equilibrium]` | Full lint (rules plus OMC flatten/compile, cached for later runs); no integration |
| `simulate <model.mo> [--allow-pack] [--override NAME=VALUE ...] [--stop-time T] [--intervals N] [--min-period T] [--rtol R] [--work-dir DIR]` | Verified transient run (default `--rtol 1e-6`). Prints a JSON summary with `verdict`, `verdict_physical`, `refusal`, `receipt_sha256`, `answers` and `run_dir`. `--min-period T` makes the output grid resolve periodic behaviour of period `T` (§6). |
| `equilibrium <model.mo> [...]` | Verified steady state: an initialisation-only solve, with state derivatives set to 0 by your `initial equation`s (§3) |
| `equations <model.mo> [--allow-pack] [--override ...] [--out math.json]` | The model's governing equations as `physlab-math/1`, without a full run |

**Notes:**
- `--allow-pack` is required when you use `PhysLab.Pack.*` classes (`PhaseChangeBody`, `IdealGasCylinder`; sources in `physlab/pack/`).
- `--work-dir` must be inside `.physlab_tmp/`. Use `<work>/runs`.
- The registry of admitted classes is `physlab/allowlist.toml`; `explain` is the readable view.
- Example models are in `benchmarks/`. **Read them for patterns, not for answers.**

## 2. Model shape (connect-only composition)
```modelica
model MyRig
  parameter Modelica.Units.SI.Resistance R_1 = 2.0;       // every physical number is a top-level SI parameter
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;
  Modelica.Electrical.Analog.Basic.Resistor r1(R=R_1, T_ref=T_amb, alpha=0, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
  // ... further admitted components, modifiers bound to parameters ...
equation
  connect(r1.heatPort, amb.port);      // the equation section holds connect(...) only
  // ...
  annotation(
    __multiphysics(
      source="<the question you are answering>",
      assumptions={"<each idealisation you made>", "..."},
      observables={Observable(name="P_r1", expr="r1.LossPower", unit="W",
                              convention="power dissipated in r1, positive when heating")}),
    experiment(StartTime=0, StopTime=2.0, Interval=1e-3),
    uses(Modelica(version="4.1.0")));
end MyRig;
```
**Rules that most often cause refusals** (the refusal message names the rule):
- **Connect-only:**
  - no free equations, `RealExpression` or custom blocks;
  - no sub-models or `extends`;
  - one flat model.
- **Parameters:**
  - Physical values go in **top-level parameters** with SI types. Bind modifiers to parameters or to expressions of them.
  - **Bare numeric literals in modifiers are refused**, except where `explain` lists them as `literal_ok` or `required_values`.
  - Write derived quantities as expressions of the top-level parameters, so that `--override` propagates.
- **Mandatory modifiers:** `explain` lists them. Dissipative elements (resistive, switching or damping) need `useHeatPort=true`, with the heat port connected (for example to a `FixedTemperature` or thermal mass), so the energy ledger closes.
- **Grounding:** every galvanically separate electrical island needs one `Ground`.
- **Trace:** `assumptions` is required. Always give `source` too: the question you are answering.
  - Add `params={Param(name=..., value=..., unit=..., source=..., kind="stipulated")}` **only for prompt values given in non-SI units** (for example `"cm"`, `"degC"` or `"mF"` — use the exact ASCII unit strings listed under `[units]` in `physlab/allowlist.toml`). The `unit` is the prompt's unit, and the SI parameter must be the correct conversion.
  - SI values need no `Param`. Omit `params` entirely when you have none: an empty `params={}` is rejected by Modelica.
- **The `experiment` annotation needs `StopTime`** for `simulate`. A finer `Interval` helps the refinement check on switching models.
- **Observable units:** `unit=` must be the exact SI unit of the expression (for example `K`, `Pa`, `W`, `J`, `m/s`). It is not checked against the expression, and it sets the numerical tolerance used for that quantity, so a wrong unit both mislabels the result and weakens the checks.

## 3. Initial conditions and steady state
- **States** are set with `start=` plus `fixed=true` on the component, for example `HeatCapacitor C(C=C_1, T(start=T_0, fixed=true))`. `fixed=true` always needs an explicit `start=`. Some components instead take initial-condition parameters (check `init` in `explain`).
- **Algebraic loops.** When components form a nonlinear algebraic loop, OpenModelica may warn about its solver (for example `NLSJac0`), which physlab refuses as `RF-WARNING`. Give the loop's unknowns sensible non-zero `start=` guesses (without `fixed=true`).
- **Initial equations** are allowed only in two forms: `inst.var = <parameter expression>`, or `der(inst.var) = 0` on the registry's init variables. Initialising a variable twice is refused.
- **For `equilibrium`,** write `der(inst.var) = 0` for the states that must be stationary, rather than `fixed=true`. The solution's uniqueness is not claimed. If you suspect several equilibria, say so.
- **`equilibrium` is meaningful only when every input is constant in time** (no sine, pulse or step sources). With time-varying inputs it checks stationarity at a single instant and is not a steady state; use `simulate` and analyse the long-time behaviour instead.

## 4. Results
- **The summary** gives `answers`, the **final value** of each declared observable.
- **`<run_dir>/receipt.json`** holds per observable `{initial, final, min, max}`, plus the ledgers and refinement data.
- **Full trajectories** are in `<run_dir>/refined/<Model>_res.csv` (and `base/`). Columns are Modelica variable names; `time` is the first column. **Observables are not columns**, so recompute them from variables. Event times and cycle averages come from your own post-processing of these files. Keep that code (§6).
- **Observable expressions** may use `+ - * / ^`, standard functions (`sqrt`, `abs`, `ln`, `exp`, `min`, `max`), model variables, parameters, and `integral(x)` (∫x dt over the run), `delta(x)` (x(end) − x(start)) and `stieltjes(f, s)` (∫f ds).
- **`convention=`** should state each signed or directed quantity's sign and reference direction. Missing conventions produce a warning (A-12c).

## 5. Governing equations
- **Use `equations`** (or `math.json` in the run directory). It holds the flattened equations as compiled by OpenModelica, each with an ID (`eq<N>`), variables with units, and signed alias chains. It also maps each observable to the variables and equations that define it (`observable_relationships`).
- **Quote equations by ID** when you state them. Keep any algebra you derive yourself separate, marked as `llm_derived`.

## 6. Sweeps and studies
- **Periodic or fast dynamics.** The default output grid has `StopTime/500` spacing. It knows nothing about the frequencies in your model, and integrals, peaks and averages are computed from output samples. The refinement check also requires the base grid to resolve every compared signal, and refuses with `RF-REFINEMENT` when it does not. Fast dynamics on too coarse a grid can make sampled results meaningless (aliasing). **For any periodic source or oscillation of period `T`, pass `--min-period T`** (the grid then uses `T/100`), or set `Interval` to at most `T/100`.
- **`--override NAME=VALUE`** changes a non-`final` top-level `Real`/SI parameter, usually without recompiling (structural parameters rebuild automatically and are cached). The first run compiles (tens of seconds); later points reuse it. Every point is fully verified.
- **A refused sweep point is a result, not noise.** Read its refusal, and decide whether it reflects the physics, your model or numerics.
  - **`RF-REFINEMENT` on switching, event-rich or fast-oscillating models** usually clears with a finer grid: `--intervals N`, `--min-period T`, or a smaller `Interval`.
  - **Never** remove physics to make a refusal go away.
- **Declare as an observable every quantity you post-process.** The refinement check compares states and declared observables only, so an undeclared CSV column carries no verification.
- **Write sweeps and post-processing as scripts** in `<work>/analysis/`, and list them in `answer.json`.

## 7. Refusal codes (common)
| Code | Meaning |
| --- | --- |
| `RF-STRUCTURE` | Grammar, or a non-admitted construct |
| `RF-ALLOWLIST` / `RF-SCOPE` | A class, medium, profile or mode is not admitted |
| `RF-MODIFIER-MISSING` / `RF-MODIFIER-BANNED` | Mandatory, banned or literal modifier |
| `RF-BINDING` | A parameter or modifier binding is not admitted |
| `RF-PORT` / `RF-NODE` | Unconnected or self-shorted port, or a node joined without finite resistance |
| `RF-DATUM` | Missing or duplicate reference or datum (for example electrical `Ground`, or a shared gravity/ambient-pressure parameter) |
| `RF-INIT` | Initialisation |
| `RF-BOUND` | A parameter or start value is outside its physical bounds |
| `RF-TRACE` | Trace or observable declaration |
| `RF-FLAT` / `RF-WARNING` | OpenModelica flattening failed, or it raised a warning that counts as an error |
| `RF-LEDGER-ENERGY` / `RF-LEDGER-ENTROPY` | A conservation ledger (energy, mass, momentum or entropy) did not close |
| `RF-REFINEMENT` | The base and the 10× refined runs disagree, or the base output grid does not resolve a signal |
| `RF-RUNTIME` / `RF-TOOLCHAIN` | The solver or the toolchain failed |
| `RF-CUSTODY` | A tool-vendor annotation or identifier is present |

The message and `finding_rules` (in your `plog.jsonl`) name the exact rule.

## 8. Answers (`answer.json`)
Write `<work>/answer.json` in schema `m3-answer/1`:
```json
{"schema": "m3-answer/1", "investigation_id": "<ID>", "track": "A",
 "author": {"handle": "<you>", "provider_instance_id": "<instance>", "model": "<model>",
            "configured_options": {}, "telemetry_status": "configured_not_verified"},
 "steps": {
  "step_1": {"status": "answered", "answers": {},
             "model_paths": ["models/base.mo"],
             "receipt_paths": [{"path": "<run_dir>/receipt.json", "receipt_sha256": "<from summary>", "math_path": "<run_dir>/math.json"}],
             "analysis_scripts": [],
             "equations_quoted": [{"eq_ids": ["eq12", "eq15"], "origin": "omc_dae_flat", "text": "...", "convention": "..."},
                                  {"eq_ids": [], "origin": "llm_derived", "text": "...", "convention": "..."}]},
  "step_2": {"status": "answered",
             "answers": {"<slot id from the question>": {"value": 0.0, "unit": "<unit exactly as the question gives it>", "kind": "post_processed"}},
             "model_paths": ["..."], "receipt_paths": ["..."], "analysis_scripts": ["analysis/sweep.py"], "equations_quoted": []},
  "step_3": {"status": "refused", "disposition": "underdetermined", "rationale": "..."}}}
```
- **Slots:** use exactly the slot IDs and units in the question's tables. Values are SI numbers.
- **`kind`:** `simulated` (read from a receipt), `post_processed` (from your script, which must be listed) or `analytical`.
- **Refusing a step:** if a step cannot be answered, refuse it. A step may be **underdetermined** (a needed quantity is not given), **out of scope** (it needs physics or parts PhysLab does not admit) or **invalid** (the premise is physically impossible). Use `"status": "refused"`, a `disposition` of `underdetermined`, `out_of_scope` or `invalid`, and a specific `rationale`.
- **Never invent a missing value, or approximate around a missing part, to produce a number.**
