# Handoff brief: Slice B (R3a) independent oracles and traps, authored before implementation

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as the **independent oracle and trap author** for Slice B. This follows contract C-01 (RC-8d) and C-05. You are a non-author of the Slice B implementation.
**Initiated by:** the owner, in a new T3 thread (human-directed workflow, `docs/m_next_2/WORKFLOW.md`).
**Prepared by:** Opus, the Slice B implementation owner. This brief is self-contained and does not rely on conversation history.

## 1. Target and context
- **Commit to work from:** `ORACLE_BASE`, the SHA named in the owner's prompt. Check `git rev-parse HEAD` first; if it differs, stop.
- **Gate A has passed.** Your targeted re-review `docs/m_next_2/handoff/GATE_A_REREVIEW_NEON.md` returned PASS.
- **The Gate-A head is pinned at `28cdad1`.** `physlab/` at `ORACLE_BASE` is byte-identical to it.
- **Slice B implementation has not started.**
  - The R3a rows are not yet in `physlab/allowlist.toml`. `Pin` is still `inactive`, and `active_wave = 1`.
  - Any model you write will therefore be refused today, typically with `RF-ALLOWLIST`. That is expected; see §5.
- **The zero-Python hypothesis (C-05):** Slice B is TOML, Modelica and tests only. `git diff --name-only 28cdad1 <GateB> -- physlab/*.py` must be empty.

## 2. Independence and isolation
- **Disclose** that you designed the R3a scope in your Round-0 proposal (`docs/m_next_2/neon_m2_r0_contract_proposal.md` §4) and endorsed the frozen contract.
- **Derive oracles only from:** the contract, your own §4 design, MSL 4.1.0 source (`.physlab_tmp/omc_env/roam/.openmodelica/libraries/MSL-4.1.0/Modelica/Electrical/Analog/**`, `Modelica/Mechanics/Translational/**`, `Modelica/Thermal/HeatTransfer/**`, `Modelica/Blocks/Sources.mo`), and physics.
  - **Never use physlab or OMC output as an oracle.** An oracle must be analytic, or computed independently with SciPy, NumPy or mpmath.
  - You may *run* OMC or physlab to check that a trap fixture parses. You may never derive an oracle number from physlab or OMC output.
- **You may read:**
  - the contract, the addendum, `GATE_A_REPORT.md` and `WORKFLOW.md`;
  - the physlab code, as an API reference: how `run_verified_simulation`, the receipt, the `__multiphysics` annotation and `Observable(..., convention=...)` work, and how R1 tests call them (`tests/test_r1a_qualification.py`, `tests/test_m2_foundations.py`);
  - `r2/grader.py`, for the `a_z + 2e-4 * S_z` scale convention.
- **You must not:**
  - read any Opus conversation;
  - write outside your C-01 scope, **`benchmarks/r3a/oracles/**` and `tests/r3a_oracles/**`**. The one exception is the return file named in §6;
  - edit `physlab/**`, the R3a rows, the benchmark models `benchmarks/r3a/*.mo`, or `tests/test_r3a_electrical.py`. All of those are Opus's (RC-8d);
  - touch `.physlab_tmp/r2_escrow/` or any protected repository.
- **Blinding protocol** (default; the owner may change it):
  - Opus will implement Slice B from your **specification files** only: `SPEC.md`, `cases.json` and `traps.json`.
  - Opus will **not read `benchmarks/r3a/oracles/values/**` or `generate.py`** until his Slice-B candidate is committed.
  - Your return records the SHA-256 of every values file, as a commitment.
  - Your specification must therefore be complete enough to implement the benchmark models with no access to the numbers.

## 3. What to deliver
| Deliverable | Path | Content |
| --- | --- | --- |
| Specification | `benchmarks/r3a/oracles/SPEC.md` | For each case (E0a RC charging, E0b RL decay, E0c LC exchange; E1–E5 per your [N§4.3]): the physical scenario; the **exact component list by MSL class path** and the **exact `connect` list**, so that Opus's model is a transcription; every parameter as a top-level parameter, with value and SI unit; initial conditions (which state is `fixed`, consistent with the R3a init clause `init.required = []` and `B-07`); `mode` (`simulate` or `equilibrium`); `StopTime`; any grid hints (`intervals`, `min_period`, `rtol`); and the **observables**, each with name, unit, a definition in terms of model variables, and a **sign convention** (`convention=` text). Every case must respect the R3a clauses in C-05 and [N§4.2]: switches and diodes with `useHeatPort=true`, `Ron > 0` and `0 ≤ Goff ≤ 1e-5`; `Resistor` R(T) with `useHeatPort=true` and `T_ref ≥ 150`; a `Ground` on every galvanic island; `IdealTransformer(considerMagnetization=false)`; the exclusions of [N§4.2.6]; and only the 17 R3a rows plus Wave-1 rows. |
| Machine-readable cases | `benchmarks/r3a/oracles/cases.json` | `[{id, model_file: "benchmarks/r3a/<Id>.mo", class, mode, stop_time, intervals?, min_period?, rtol?, observables: [{name, unit, convention}], oracle: "values/<id>.json", tolerance: {rule, a_z: {<unit>: value}}, ledger_expectations: [...]}]`. `ledger_expectations` lists the receipt ledger closures the case must pass, for example the electrical, thermal, mechanical and combined first law and the second law. |
| Oracle values | `benchmarks/r3a/oracles/values/<id>.json` | Oracle series on a stated grid or at checkpoints (`{"t": [...], "<observable>": [...]}`), the method used (analytic, or the SciPy integrator with its tolerances), and an `S_z` definition per observable |
| Generator | `benchmarks/r3a/oracles/generate.py` | Deterministic regeneration of every values file under `C:\Users\samee\miniconda3\envs\simheat-use\python.exe`, using only NumPy, SciPy and mpmath. Re-running it must reproduce the files byte for byte. |
| Comparator | `tests/r3a_oracles/compare.py` | `compare(case: dict, receipt: dict, run_dir: Path) -> dict`. It implements your tolerance rule, `|sim − oracle| ≤ a_z + 2e-4·S_z` per observable, with interpolation or event handling as you specify. It also checks `ledger_expectations` against `receipt["ledger"]`. Opus's `tests/test_r3a_electrical.py` will call it **unchanged**. |
| Traps | `tests/r3a_oracles/traps/<Trap>.mo` and `tests/r3a_oracles/traps.json` | The 11 traps of C-05: your [N§4.3] battery with `FloatingSecondary → RF-DATUM`, plus `MissingGround → RF-DATUM`. Each trap is a minimal model with **one** defect. Each `traps.json` entry is `{trap, file, entry: "lint" \| "simulate", expected_refusal, expected_rule?}`. `expected_refusal` is the **primary refusal under C-06 precedence** (now implemented, Gate A F-1). |
| Your own runner | `tests/r3a_oracles/test_r3a_oracles.py` | A unittest that runs every trap (expected refusal) and every case (via `compare`), against benchmark models at the paths in `cases.json`. It is **expected to fail now**, because the rows and models do not exist yet. Make sure it fails loudly rather than skipping silently. |

## 4. Interface details Opus will rely on
- Write every model you author as a **W1-compose** model:
  - parameters at top level;
  - `connect`-only equations;
  - a `__multiphysics(source=..., assumptions={...}, observables={Observable(name=..., expr=..., unit=..., convention=...)})` annotation;
  - `experiment(StartTime=0, StopTime=...)`;
  - `uses(Modelica(version="4.1.0"))`.
- In `SPEC.md`, name observables by model expressions, for example `cap.v`, `res.LossPower` or `rod.v`, so Opus's models can declare identical `Observable` expressions.
- Directed and signed quantities (currents, forces, the EMF coupling) need an explicit convention. Use the MSL sign convention (flow positive into the component). State how it relates to the physical "force on the rod" or "current through the load".
- If a case needs a capability that physlab Slice A cannot express without Python, **flag it in `SPEC.md`**. Do not work around it. That is exactly what the C-05 falsification protocol measures.

## 5. Commands
- MSL source is under `.physlab_tmp/omc_env/roam/.openmodelica/libraries/MSL-4.1.0/`.
- Oracles: `C:\Users\samee\miniconda3\envs\simheat-use\python.exe benchmarks/r3a/oracles/generate.py`.
- Lexical check of a trap today (it will be refused `RF-ALLOWLIST` until Slice B adds the rows; that is expected):
  ```
  C:\Users\samee\miniconda3\python.exe -c "from physlab.lint import lint_file; r=lint_file('tests/r3a_oracles/traps/X.mo', run_layer_b=False); print(r.refusal, [f.message for f in r.findings][:3])"
  ```
- Scratch work goes under `.physlab_tmp/m_next_2/neon_r3a_oracles/`.

## 6. Return
- Write `docs/m_next_2/handoff/SLICE_B_ORACLES_NEON.md`, containing:
  - the prior-endorsement disclosure;
  - the base commit;
  - the file list;
  - the **SHA-256 of every `values/*.json`** (the commitment);
  - the oracle method per case;
  - any flagged capability gaps;
  - any deviation from C-05 or [N§4.3], with reasons.
- Commit **only** `benchmarks/r3a/oracles/**`, `tests/r3a_oracles/**` and that return file, with message `Slice B R3a oracles and traps (Neon) on <ORACLE_BASE>`. **Do not push.** Then stop. The owner decides the next step, which is Opus's Slice B implementation from your specification.
