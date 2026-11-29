# M-next-2 Contract — Neon Blind First Proposal (Round 0)

- **Author:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`) — full architectural participant (equal intellectual standing alongside `Opus`, Tier 2, Multiagent Framework v0.2).
- **Status:** Blind Round 0 Contract Proposal (written independently without viewing Opus's committed proposal `f03c9624…`, `docs/m_next_2/`, or any Temp directory).
- **Base & Authority:** `main @ 38be9c1` | Packet `rev 10` (`packets/milestone-packet.md`: OD-8 approved with disclosed limits, OD-12 R3a as Slice B after foundations regression, OD-13 M-next-2 authorized per `M-NEXT-1_REPORT.md §2`, OD-14 kernel up to 2,850 LOC if genuinely justified, OD-10 deferred to contract freeze, plus the new owner requirement for machine-readable `G-eq`).
- **Custody:** Zero tracked files modified; zero edits to `physlab/`, `r2/`, `tests/`, `.physlab_tmp/r2_escrow/`, or any protected repo. All independent pre-contract OMC probes live strictly under `.physlab_tmp/m_next_2/neon_probe/`.
- **Evidence Tags:** `[RT]` = live pinned OMC 1.27.1 + MSL 4.1.0 execution; `[SI]` = static inspection of `physlab/` or MSL 4.1.0 source; `[LOG]` = M-next-1 mined R2 logs; `[EST]` = engineering estimate.

---

## Executive Summary of Neon's Positions

1. **Slice A Foundations (`1a`–`1e` + P0 fixes + OD-8 + StopTime + `explain`):** Fix all three reproduced false-refusal bugs (`lambda`/Python-keyword `eval_expr`, `--allow-pack` across all CLI commands, UTF-8 BOM), consolidate Layer B + `buildModel` + `dumpXMLDAE` into one content-addressed compile-once bundle (preserving `*_Jac*.bin` sparsity files and eliminating `receipt.py:231`'s per-perturbation OMC launch), replace `ledger.py:198-316`'s 17 hardcoded row-ID branches with connector/role dispatch (including connector-driven Kirchhoff flow checks and registry-driven `[floors]`), slim `__multiphysics` per OD-8 with `+16 LOC` of deterministic Layer-A replacements (`A-10b` self-short hard error, `rule_outputs` observable-instance existence hard error, `A-06d` unused-parameter warning; 0/66 R2 false positives), add pack bound defaults (`1d`), split Tier C into `comparator.toml` (`1e` E1), ban silent default `StopTime=10` in `simulate`, and ship `physlab explain`.
2. **G-eq Transformed by the New Owner Requirement + Native OMC Evidence:** Retire M-next-1's custom `flat.mo` parser, FHF-collapsing heuristics, and fixed "View 1 / View 2 / View 3" pedagogical templates. Instead, emit a **single lossless, machine-readable JSON schema (`physlab-math/1`)** normalized thinly (`~120–145 LOC` in `physlab/equations.py`) from native OMC 1.27.1 `dumpXMLDAE(translationLevel="flat", addMathMLCode=false)` + `_init.xml` + `-output` echo + minimal `_info.json` (`when` triggers and opt-in `--solver`). Every item carries a closed `origin` tag (`omc_dae_flat`, `omc_init_eval`, `omc_info_json`, `authored_manifest`, `physlab_resolved`), explicitly prohibiting and separating downstream `"llm_derived"` results. Verified `[RT]` across 6 models (`X1_rev`, `F3_rev_att2`, `X4_rev`, `F4_base`, `R3aProbe`, `R3aDiodeTrans`).
3. **G-review (`OD-9`):** Lives strictly **outside** the deterministic kernel (`physlab/review.py`, excluded from kernel LOC cap), producing a hashed `physlab-review/1` record bound to `receipt.json` via `inputs_sha256` (exact prompt + `model_sha256` + `math_sha256`). Deterministic Verdict 1 remains 100% offline; Verdict 2 governs final `verdict = "accepted"`.
4. **Slice B (`R3a`: `Electrical.Analog` + `TranslationalEMF` + `BooleanStep`):** 17 pure-MSL 4.1.0 rows (zero `external "C"`), explicitly gated behind Gate A regression, with live-verified `[RT]` contract clauses for `Ground` datum, `useHeatPort=true` + `Ron > 0` + `Goff >= 0` switches/diodes, native `Resistor` $R(T)$, `TranslationalEMF` sign conventions, and `B-07`-enforced KVL/EMF-coupled initialization. The **"zero Python for scalar domains"** claim is tested as a strict falsifiable hypothesis (`git diff <GateA> <GateB> -- physlab/*.py` empty).
5. **LOC Projection:** Dropping the custom `flat.mo` parser + presentation renderer shrinks the projected deterministic kernel to **`~2,610–2,650 LOC`** (`~2,680 LOC` worst-case contingency) — comfortably below OD-14's `2,850 LOC` ceiling (and below the old `2,750` ceiling) without code-golfing.
6. **OD-10 Position:** Recommend **`Q2-Hybrid`** — a biting **absolute product gate** across 12–16 fresh multi-domain families (Wave-1 + R3a + cross-domain R3a×Wave-1) paired with a **bounded 4-family `R-ode` difficulty-calibration anchor** (1 per major block) to neutralize setter-difficulty confounding without halving family breadth or forcing an artificial `G-review` arm onto `R-ode`.

---

## 0. Independent Pre-Contract Runtime Evidence (`neon_probe`)

Before drafting this contract, Neon verified Opus's pre-contract probe (`probe_native/NATIVE_MATH_PROBE.md`) and ran two additional isolated OMC 1.27.1 + MSL 4.1.0 probes under `.physlab_tmp/m_next_2/neon_probe/` (`probe_neon.py`, `probe_r3a_traps.py`) `[RT]`:

| Probe / Model | Key Verified Fact `[RT]` | Contract Consequence |
| --- | --- | --- |
| `dumpXMLDAE(flat, addMathMLCode=false)` on `X1_rev`, `F3_rev_att2`, `X4_rev`, `F4_base`, `R3aProbe`, `R3aDiodeTrans` | Succeeds in the same OMC launch as `checkModel` + `buildModel` (**3.14–3.50 s** total). Drops XML size by **~53%** (`102→47 KB` on `X1`, `152→75 KB` on `F3`) while preserving **100%** of verbatim equations, signed `<bindExpression string="-donor.f"/>` aliases, variable units/quantities/comments/min/max/start/fixed, `<initialEquations>`, `<simpleEquations>` (`assert`s), and `<zeroCrossingList>`. | Primary authoritative G-eq source. No MathML bloat; no custom `flat.mo` parser needed. |
| `X4_rev` (`TerminateSimulation`) | `dae_flat` emits `cutoff.condition = tank.level <= h_cut`, `$whenCondition1 = cutoff.condition`, and zero-crossing `tank.level <= h_cut`, while `*_info.json` `tag=="when"` holds `cutoff.terminationText` (`Logical.mo:976`). | `equations.py` joins `dae_flat` with `*_info.json` `tag=="when"` for complete termination semantics. |
| `R3aProbe` (`Capacitor` ∥ `TranslationalEMF` + `Mass`) | Initializing BOTH `cap.v(fixed=true)` AND `bar.v(fixed=true)` triggers `W-INIT-OVER` (`RF-INIT`) because `emf.k * emf.vel = cap.v` couples them algebraically. Removing `cap.v(fixed=true)` (`EmfFixed`) compiles & simulates cleanly in **3.02 s** with **0 warnings**. | `Capacitor.v` / `Inductor.i` / `Transformer.{i1,i2}` must set `init.required = []` in Layer A so `A-11b` does not false-refuse KVL/EMF-coupled states; `B-07` (`W-INIT-UNDER`/`W-INIT-OVER`) is authoritative. |
| `CapUninit`, `IndUninit` | Omitting `fixed=true` on a free `Capacitor` or `Inductor` triggers `W-INIT-UNDER` (**fatal / `RF-INIT`**) in OMC 1.27.1 (`1.06–1.09 s`). | Confirms `B-07` deterministically catches uninitialized electrical energy-storage states. |
| `FloatingSecondary` (`Transformer` without secondary `Ground`) | `translateModel` returns `false` (`1.10 s`), caught deterministically by `B-07` (`RF-FLAT`). | Confirms floating galvanically isolated islands cannot pass Layer B silently. |
| `CapShareGoff0` (`IdealClosingSwitch(Ron=0.1, Goff=0.0, useHeatPort=true)`) | Compiles & simulates with **0 warnings** (`2.92 s`); $v_{1,f}=v_{2,f}=5.000000\text{ V}$, $\Delta T = 0.250000\text{ K}$, total energy closure $|\Delta E| = 3.71\times 10^{-7}\text{ J}$. | Confirms `Goff = 0.0` is numerically clean with `Ron > 0` and closes First Law exactly. |
| MSL 4.1.0 disk audit (`msl_r3a_inspection.json`) | Verified all 17 candidate R3a classes exist on disk with **0 `external "..."` calls** (`IdealTwoWaySwitch.mo` exists; `IdealCommutingSwitch.mo` does not). | Exact MSL class paths, port names, and parameters locked below. |

---

## 1. Slice A Foundations (`C-02a`, `C-03a`, `C-04a`)

### 1.1 P0 False-Refusal & Authoring-Friction Fixes
All five fixes are mandatory in Slice A and verified against M-next-1's friction audit `[LOG]` / `[RT]`:

1. **Keyword-safe `registry.eval_expr` ([physlab/registry.py:183-198](file:///C:/Users/samee/Documents/physlab/physlab/registry.py#L183-L198)):**
   - Before `ast.parse`, tokenize identifier segments and mangle any identifier `tok` satisfying `keyword.iskeyword(tok)` and `tok not in {"and", "or", "not", "True", "False"}` to a collision-free sentinel (e.g., `__kw_{tok}__`), restoring the original name inside `_path(node)` prior to `_lookup()`.
   - Handles both bare identifiers (`lambda`) and dotted attributes (`medium.lambda`, `$.lambda`), eliminating all 12 R2 `lambda` false refusals and generalizing to `from`, `global`, `pass`, `as`, `is`, `in`, `class`, `def`, `yield`, `del`.
2. **CLI `--allow-pack` auto-loading ([physlab/cli.py:31-48](file:///C:/Users/samee/Documents/physlab/physlab/cli.py#L31-L48)):**
   - Define `PACK_PACKAGE_MO = Path(__file__).with_name("pack") / "PhysLab" / "package.mo"`.
   - Whenever `--allow-pack` is set (and `extra_mo_files` is not explicitly overridden by API callers), **all** CLI commands (`check`, `simulate`, `equilibrium`, `equations`) MUST pass `extra_mo_files=[PACK_PACKAGE_MO]`.
   - `run_verified_simulation(..., allow_pack=True, extra_mo_files=None)` also defaults to `[PACK_PACKAGE_MO]` if `extra_mo_files is None` (while still refusing `RF-CUSTODY` if `extra_mo_files` is passed with `allow_pack=False`).
3. **UTF-8 BOM acceptance ([physlab/lint.py:54-63,1185-1193](file:///C:/Users/samee/Documents/physlab/physlab/lint.py#L1185-L1193), [physlab/receipt.py:208-239](file:///C:/Users/samee/Documents/physlab/physlab/receipt.py#L208-L239)):**
   - Decode `.mo` files with `utf-8-sig` in `lint_file` and `receipt.py`; strip leading `"\ufeff"` in `lint_source`. Hash the BOM-stripped UTF-8 bytes consistently for `model.sha256` and cache keys.
4. **Parameter `unit=` attribute & expanded `[units]` / `[si_types]` ([physlab/allowlist.toml:51,63-151](file:///C:/Users/samee/Documents/physlab/physlab/allowlist.toml#L51)):**
   - Add `"unit"` to `meta.lex.var_attributes` ONLY for top-level `parameter` declarations (so `parameter Real h(unit="W/(m2.K)") = 25.0;` passes `A-06` and gets checked by OMC `--unitChecking`, while component variable modifiers still allow only `start`, `fixed`, `nominal`, `displayUnit`).
   - Add `W/(m2.K)` (plus `rad`, `deg`, `K/s`, `1/K`, and SI prefixes/units needed by Wave-1 & R3a: `V`, `mV`, `kV`, `A`, `mA`, `Ohm`, `kOhm`, `MOhm`, `S`, `F`, `mF`, `uF`, `nF`, `H`, `mH`, `uH`, `C`, `mC`, `uC`, `Wb`, `N/A`, `N.m`) to `[units]`, and matching `Modelica.Units.SI.*` types (`CoefficientOfHeatTransfer`, `Voltage`, `ElectricPotential`, `Current`, `Resistance`, `Conductance`, `Capacitance`, `Inductance`, `ElectricCharge`, `MagneticFlux`, `ElectricalForceConstant`, `LinearTemperatureCoefficient`, `Angle`) to `[si_types]`.
5. **Signal-type safety in `rule_ports` ([physlab/lint.py:627-636](file:///C:/Users/samee/Documents/physlab/physlab/lint.py#L627-L636)):**
   - Add `signal_type = "Real"` to `RealInput`/`RealOutput` and `signal_type = "Boolean"` to `BooleanInput`/`BooleanOutput` in `allowlist.toml` (all keeping `family = "signal"`).
   - Inside `if ca["family"] == "signal":`, verify `ca.get("signal_type") == cb.get("signal_type")` — refusing `RealOutput -> BooleanInput` (or vice versa) as `A-04 RF-STRUCTURE`.

### 1.2 Compile-Once Runner & Content-Addressed Bundle Cache (`1a`)
- **Single merged OMC launch (`compile_model` in `physlab/omc.py`):**
  - Replaces separate `lint.py:_layer_b` (`translateModel`) and `receipt.py:_native_run` (`buildModel`) invocations with ONE cached `compile_model(omc_env, mo_files, model_name, cache_root, ...)` call executing in a single `.mos` script:
    1. `msl_preamble(msl_dir, unit_checking=True)` + `getVersion()` pin check (`B-01`).
    2. `loadFile(..., uses=false)` for each extra pack `.mo` and effective model `.mo`.
    3. `checkModel(M)` (`B-02` balanced equations == variables).
    4. `writeFile("flat.mo", instantiateModel(M))` (`B-03` external C check, `B-05` conditional ports & component presence).
    5. `dumpXMLDAE(M, translationLevel="flat", addOriginalAdjacencyMatrix=false, addSolvingInfo=false, addMathMLCode=false, dumpResiduals=false, fileNamePrefix=M + "_dae_flat")` (authoritative `G-eq` source).
    6. `buildModel(M, startTime=0.0, stopTime=1.0, numberOfIntervals=1, tolerance=1e-6, method="dassl", outputFormat="csv")` (produces `<M>.exe`, `<M>_init.xml`, `<M>_info.json`, and all `<M>_Jac*.bin` sparsity files).
  - Note: `physlab.cli check` can optionally pass `build_exe=False` (running `translateModel` + `dumpXMLDAE` instead of C compilation if desired for speed, or sharing the same cache when `build_exe=True`). Default for `simulate` / `equilibrium` / `equations` populates the full cache bundle. Keep `simulate_model` as a thin compatibility helper for the two existing raw-OMC diagnostic tests (`test_r1a:390`, `test_r1b2:789`).
- **Cache key & atomic publish:**
  - `cache_key = sha256(canonical_json({effective_source_sha256, model_name, extra_mo_sha256s: [(name, sha)...], omc_sha256, msl_tree_sha256, compile_flags: ["--unitChecking", "dassl", "csv", "dae_flat_v1"], cache_schema: "physlab-bundle/1"}))[:24]`.
  - **Explicitly excluded from `cache_key`:** `startTime`, `stopTime`, `intervals`, `rtol`, `max_step`, `mode`, and changeable `-override` values (proven bit-identical `[RT]` in M-next-1 `B1`–`B6`).
  - **Bundle contents (all mandatory for cache validity):** `<M>.exe`, `<M>_init.xml`, `<M>_info.json`, `<M>_dae_flat.xml`, `flat.mo`, `omc_diagnostics.json`, AND **all `<M>_Jac*.bin` files** (proven mandatory `[RT]` in M-next-1 `B0`).
  - **Atomic publish:** Build into `<cache_root>/.tmp-<key>-<pid>-<rand>/`, verify every required artifact exists, write `manifest.json` last, then atomically rename to `<cache_root>/<key>/` (if another parallel worker won the race and `<cache_root>/<key>/manifest.json` already exists, discard temp dir and reuse the published bundle).
- **Runtime execution (`_run_exe` in `physlab/receipt.py` / `omc.py`):**
  - Runs `<cache_dir>/<M>.exe` with `cwd=cache_dir` (so `<M>_Jac*.bin` resolve without copying!), passing:
    - `-f=<run_dir>/<M>_init.xml` (a copy of cached `<M>_init.xml` with `DefaultExperiment` attributes `startTime`, `stopTime`, `stepSize`, `tolerance` patched for `base`, `10x refined`, `equilibrium` (`start=stop=stepSize=0`), or `--stop-time`).
    - `-r=<run_dir>/<M>_res.csv`, `-emit_protected`, `-maxStepSize=...`, `-override=...`, `-output=...`.
- **Fail-closed override policy (eliminating `receipt.py:231` OMC relaunch & `overridable` lists):**
  1. **Pre-run classification:** On `overrides`, validate each key is a finite, non-`final`, non-`Boolean`, non-`Integer` top-level `parameter` (else `RF-TOOLCHAIN`). Run Layer A on the overridden `penv` (zero OMC launch!). Inspect cached `<M>_init.xml` for every overridden key:
     - If `isValueChangeable == "true"` for all keys → **runtime `-override` path** (zero OMC launch; check `B-04` resolved bounds directly against the exe's `-output` parameter echo!).
     - If any key has `isValueChangeable != "true"` (structural parameter, e.g., FHF `m`) → **cold-rebuild path** via `_override_source` (full Layer B + new cache entry for rewritten effective source).
  2. **Post-run fail-closed guards:**
     - Match refusal regex `(?im)^.*(?:override.*(?:not found|ignored|not changeable)|not found.*override|not possible to override).*$` → `RF-TOOLCHAIN` (closes the M-next-1 regex gap).
     - Keep per-parameter read-back assertion (`math.isclose(back, requested, rel_tol=1e-12, abs_tol=1e-14)` → `RF-TOOLCHAIN`) on BOTH `base` and `refined`.
     - **Zero-value override policy:** Add `[[warning]]` `W-OVERRIDE-ZERO` (`mode="regex"`, `match="You are overriding .* with a small value or zero\\."`, `disposition="record"`) in `allowlist.toml`, strictly guarded by the exact read-back assertion (proven bit-identical `[RT]` on `T1 Q_in: 450 → 0` in M-next-1 `B3`).
  3. **Retire `overridable = [...]`** from `allowlist.toml` (OMC's `_init.xml` `isValueChangeable` is the authoritative compiler truth).

### 1.3 Ledger Role & Connector Dispatch (`1c`)
Goal: replace ALL 17 hardcoded `rid` branches ([physlab/ledger.py:198-316](file:///C:/Users/samee/Documents/physlab/physlab/ledger.py#L198-L316)) AND hardcoded Kirchhoff/family/floor assumptions so any scalar-connector domain (`Electrical.Analog`, `Mechanics.Rotational`, `Magnetic.FluxTubes`) works via TOML data alone:

1. **Connector schema (`[[connector]]` in `allowlist.toml`):**
   - Each physical connector declares: `name`, `path`, `family`, `energy_family` (e.g. `HeatPort → "thermal"`, `Flange → "mechanical"`, `FlowPort → ["hydraulic", "thermal"]`, `Pin → "electrical"`), `potential`, `flow`, `flow_units` (e.g. `{Q_flow = "W"}`, `{f = "N"}`, `{i = "A"}`, `{m_flow = "kg/s", H_flow = "W"}`), `power_in` (string or `{family = expr}`), optional `entropy_in`, optional `mass_flow` (e.g. `"$.m_flow"` for `FlowPort`/`FluidPort`), optional `stream_entropy = true` (for `FlowPort` FHF enthalpy-stream entropy & multi-way junction mixing!).
   - Connection-set Kirchhoff loop ([physlab/ledger.py:318-330](file:///C:/Users/samee/Documents/physlab/physlab/ledger.py#L318-L330)) becomes **100% connector-driven**: reads every `flow` variable and its `flow_units[flow]` from the connection set's connector row (routing force-type `f` into `forces`, all other flows into `local` — zero hardcoded `"Q_flow"`, `"m_flow"`, `"H_flow"`, `".f"`!).
2. **Registry-driven `FLOORS` & dynamic energy families:**
   - Add `[floors]` table in `allowlist.toml` (migrating `ledger.py:12-17` + adding electrical units `"V": 1e-6`, `"A": 1e-6`, `"Ohm": 1e-6`, `"S": 1e-6`, `"F": 1e-9`, `"H": 1e-9`, `"C": 1e-7`, `"Wb": 1e-7`, `"N/A": 1e-6`, `"N.m": 1e-5`, `"N.s": 1e-5`). `ledger.py` uses `registry.meta.get("floors", DEFAULT_FLOORS)`.
   - `families` in `ledger.py:341` and `S6` non-growing ledger check in `receipt.py:309-310` iterate dynamically over active energy families present in `energy` (preserving Wave-1 `("thermal", "mechanical", "hydraulic")` keys when present, and automatically adding `"electrical"` whenever electrical components exist).
3. **Generic 5-role component dispatch (`ledger.role`):**
   - **`storage`:** Computes port inputs automatically from connected physical ports via each port's `connector.power_in` (and `connector.entropy_in` / `connector.mass_flow`), handles optional `W_amb` (ambient work booked once + optional cross-family `exchange = {from, to, expr}` for gas pistons `W1-P02`/`W1-C02`), optional `momentum = {p, ma}` (for `Mass`), optional `temp_invariance = "$.medium.T"` (for comparator `Fluid.OpenTank`), and checks per-family `E`, `mass`, and `S`/`sigma`.
   - **`transfer`:** Checks local power balance across connected physical ports + optional `D` (dissipation: routed to `heatPort` via `exchange(from_family, "thermal", delivered)` when `heatPort` exists, or to `thermal` via `friction_factor` e.g. `$.frictionLoss` for FHF `Valve`/`Pipe`), optional `U_unacc` (flags `sink_devices` when nonzero outside `comparator`), optional `W_exp` (booked once as `W_exp_elev`), optional internal `E`/`S`/`mass` (for `Pipe` with `m > 0`), and `sigma` Second Law.
   - **`transducer`:** Reads declarative `ledger.exchange = {from = "...", to = "...", expr = "..."}` (for `FHF.Cylinder`: `hydraulic → mechanical`; for `TranslationalEMF`: `electrical → mechanical` with `expr = "integral($.v * $.i)"`), verifies local balance on BOTH source-family and target-family ports (including optional `support` port when `useSupport=true`), plus optional internal `E`/`S`/`mass`/`sigma` (for `FHF.Cylinder`).
   - **`boundary`:** Books `W_in` (single-family or `{family = expr}`), `S_in`, optional `mass`, optional `support` reaction work (`neg(port_power("support"))` when `useSupport=true` and `support_work = true`), and optional `potential_lock = {var, target, unit}` (for `Fixed`: `$.flange.s == $.s0`, and for `Ground`: `$.p.v == 0`).
   - **`environment` | `signal` | `observer` | `data`:** Zero energy/mass/entropy storage or flux.
   - **Fail-closed:** Any unknown `role` raises `ValueError` (replaces the old `W1-F99` test in `test_lint_and_registry.py:789-791` with unknown `role="bogus"`).

### 1.4 OD-8 Manifest Slimming, Replacement Checks & Mutant Re-Targeting
- **Slimmed `__multiphysics` contract (`strict_trace=True`):**
  - **Retired from mandatory authoring:** `graph = Graph(...)` (and `verify_g_trace` deleted from `lint.py`); mandatory `Param(...)` entries for SI-typed parameters. Both are **auto-derived** deterministically into `receipt["model"]["auto_graph"]` (`{components, edges}`) and `receipt["model"]["auto_params"]` (`{name: {type, unit, value, final, binding}}`).
  - **Retained as mandatory/active:**
    - `source` (string) and `assumptions` (non-empty list of strings) — missing either refuses `A-12 RF-TRACE`.
    - `observables` (`Observable(name=..., expr=..., unit=..., convention=...)`) — `convention` is optional in Wave-1 legacy models, **echoed into `receipt["observables"]` and `physlab-math/1`**, and **required by contract on signed force/current observables** (checked by `G-review`).
    - `instances` (`Instance(name=..., tags={...})`) for `vacuum`, `reservoir`, `cryogenic`.
    - **`A-12b` strictly retained on every authored `Param(...)` entry** (finite numeric value, known unit, SI-type dimension match, SI conversion equality within `1e-9`). Author docs instruct authors to write `Param(...)` for every non-SI prompt input (`°C`, `kPa`, `cm`, `L`, `mA`, `uF`, etc.).
- **Three deterministic replacement rules in Layer A (all verified `[RT]` in M-next-1 with 0/66 R2 archive false positives):**
  1. **`A-10b` (hard error, `RF-PORT`, ~6 LOC in `rule_ports`):** For every component whose `ports` include ≥ 2 physical (non-signal) ports of the same connector family and is NOT marked `rigid` (or `self_short_ok = true`, e.g., `CurrentSensor`), if any two distinct connected physical ports of the same family share the same union-find root (`find(ep_i) == find(ep_j)`), refuse `A-10b RF-PORT`. Catches `M3-5`, `M6-2`, and electrical short-circuits (`Resistor`/`Capacitor`/`Inductor`/`Switch`/`Diode` shorted across itself).
  2. **`rule_outputs` observable-instance check (hard error, `RF-TRACE`, ~4 LOC in `rule_outputs`):** Every dotted reference `inst.var` inside `__multiphysics.observables[*].expr` (excluding function calls and declared parameters/constants) MUST name a declared component `inst in pm.components`. Catches `M6-4` deterministically in Layer A with 0/66 R2 false positives.
  3. **`A-06d` unused top-level parameter (warning, `severity="warning"`, non-refusing, ~6 LOC in `run`):** Flags any top-level parameter not referenced by any component modifier, derived parameter binding, `initial equation`, `output`, `observable`, or `experiment(...)`. Surfaced in `receipt["lint"]["findings"]` and fed to `G-review` (0/66 R2 false refusals, catches `X2/rev`'s dead `t_stop` as a helpful warning).
- **Zero-Python non-SI temperature mitigation (`allowlist.toml`):** Extend `T >= 150` (`bound_waivers = { ... = "cryogenic" }`) to `T0` / `T_start` / `T_ref` on `OpenTank`, `Pipe`, `Cylinder`, `Ambient`, `Resistor` (catching raw Celsius-as-Kelvin even if `Param` is omitted; subtle `273.0` / `kPa` omission remains honestly disclosed as Verdict 2 `G-review`).
- **Mutant re-targeting (`r2/mutants.py`, 41/42 deterministic, 1/42 Verdict 2, 0 lost):**
  - `M3-5`: update `expect_refusals` from `{"RF-TRACE"}` → `{"RF-INIT", "RF-PORT"}` (already caught by `A-11a` + now `A-10b`).
  - `M6-2`: update `expect_refusals` from `{"RF-TRACE"}` → `{"RF-PORT"}` (caught by `A-10b`).
  - `M6-4`: keeps `expect_refusals = {"RF-TRACE"}` (now caught by `rule_outputs` observable-instance check).
  - `M4-6`: re-target from "missing SI `Param`" (waived by OD-8) to a deterministic **non-SI `Param` unit/conversion test** (or keep in `MUTANT_APPLICABILITY_WAIVERS` per OD-8 while preserving `M4-1`–`M4-5` 100% deterministic).
  - `M6-1` (chamber-heating swap): moved to `MUTANT_APPLICABILITY_WAIVERS` as a **Verdict-2 witness** verified via `G-eq` (`physlab-math/1` shows `heater` connected to `right.heatPort` and `left` adiabatic) + `G-review`.

### 1.5 Pack Bound Defaults (`1d`), `comparator.toml` (`1e`), StopTime Lint, `physlab explain`
- **`1d` (Pack defaults):** In `PhaseChangeBody.mo`, set `T_min = 1.0`, `T_max = 1e4`; in `IdealGasCylinder.mo`, set `V_min = 1e-9`, `V_max = 1e6`, `T_min = 1.0`, `T_max = 1e4`. Move those 6 envelope bounds from `mandatory` → `optional` in `allowlist.toml`. Keep all physical parameters mandatory and keep every runtime `assert` and `B-04` resolved bound check untouched.
- **`1e` (Option E1 — `comparator.toml`):** Move the 7 Tier-C `Modelica.Fluid`/`Media` class rows + `FluidPort` connector into `physlab/comparator.toml` (reducing `allowlist.toml` by ~190 lines). `load_registry(profile="comparator")` merges `comparator.toml` and hashes both files deterministically into `registry.sha256`. Teaching profile (`default`) loads `allowlist.toml` only.
- **StopTime lint (`A-13b`):**
  - In `lint.py`: if `experiment` specifies `StopTime`, require `StopTime > StartTime` (default `StartTime=0`) and finite; else `A-13b RF-STRUCTURE`.
  - In `receipt.py` (`run_verified_simulation`): when `mode == "simulate"`, **ban silent default `StopTime=10`** — if `stop_time is None` AND `"StopTime"` not in `parsed.experiment`, refuse **`RF-STRUCTURE`** (`"simulate mode requires explicit experiment(StopTime=...) or --stop-time"`). When `mode == "equilibrium"`, missing `StopTime` is valid (`start = stop = 0.0`). Eliminates the `R2 T3/rev` omission class cleanly.
- **`physlab explain <target>` (`physlab/cli.py`):**
  - Accepts an exact MSL/pack class path, short class name (unambiguous match), or row ID (e.g., `W1-F03`, `TranslationalEMF`), plus `--profile` and `--allow-pack`.
  - Prints deterministic JSON (`path`, `id`, `tier`, `status`, `ports`, `mandatory`, `optional`, `required_values`, `literal_ok`, `bounds`, `datum`, `init`, `ledger`, `traps`, `notes`) directly from `allowlist.toml` — zero external deps, zero drift, ~25 LOC.

---

## 2. G-eq Design Meeting the New Owner Requirement (`C-02b`, `C-03b`)

### 2.1 Core Architectural Shift (Why Native `dumpXMLDAE` Supersedes M-next-1's `flat.mo` Parser)
The new owner requirement states:
> Equations, physical constraints, parameters, units, initial conditions, and observable relationships must be readily accessible to an LLM through machine-readable outputs. The LLM is free to select, reorganize, explain, and derive additional mathematical relationships depending on the user's needs; PhysLab provides authoritative mathematical information and does **not** predetermine the final educational presentation. Distinguish extracted equations from LLM-derived results. Prefer native OpenModelica capabilities and minimal additional infrastructure.

Our `[RT]` verification across 6 diverse models proves that OMC 1.27.1's native **`dumpXMLDAE(..., translationLevel="flat", addMathMLCode=false)`** ALREADY performs exact alias elimination and emits structured XML containing:
- declarative equations (including Kirchhoff flow balances and declaration bindings like `cutoff.condition = tank.level <= h_cut`),
- variables grouped into `orderedVariables` (states + algebraic unknowns), `knownVariables` (parameters/constants), and `aliasVariables` (with exact signed `<bindExpression string="-donor.f"/>`),
- units, quantities, display units, MSL comments, `minValue`/`maxValue`, `fixed`, `initialValue`,
- `<initialEquations>` (equations + init algorithms), `<simpleEquations>` (every `assert(...)` physical-validity constraint), and `<zeroCrossingList>`.

**Therefore, M-next-1's custom `flat.mo` parser, FHF-collapsing heuristics, and predetermined View 1 / View 2 / View 3 Markdown renderer are NOT justified and are RETIRED from this contract.**

### 2.2 What Thin PhysLab-Side Normalization IS Justified (`physlab/equations.py`, ~120–145 LOC)
Raw OMC artifacts alone have four exact gaps that an LLM cannot reliably reconcile without a thin deterministic normalizer:
1. `dae_flat.xml` holds symbolic parameter bindings (`Kv1 = C_d1*a1*sqrt(...)`) rather than **evaluated numeric values** (especially under `-override`); those live in `_init.xml` and the executable's `-output` echo.
2. `dae_flat.xml` has `$whenCondition1 = cutoff.condition` + zero-crossing, while the `TerminateSimulation` `when` statement + `terminationText` live in `*_info.json` (`tag=="when"`).
3. Authored observable definitions (`__multiphysics.observables`, `convention=`, registry observable remaps like `ConstantForce.f → f_constant`) live in `ParsedModel` + `allowlist.toml`, not in OMC's XML; joining them mechanically through OMC's signed alias chain to the defining `dae_flat` equation(s) is what exposed the `F3/rev` silent wrong in one line.
4. Downstream LLMs need an explicit, tamper-evident **provenance boundary** distinguishing compiler-extracted truth from authored metadata and forbidding attribution of LLM-derived algebra to PhysLab.

`physlab/equations.py` (~120–145 LOC, stdlib `xml.etree.ElementTree` + `json` only) performs **purely lossless, deterministic normalization** — **zero regex `flat.mo` parsing, zero algebraic rewriting, zero educational prose formatting**.

### 2.3 Machine-Readable Schema (`physlab-math/1`) & Provenance Contract
Emitted by `python -m physlab.cli equations <model.mo> [--allow-pack] [--override K=V] [--solver] [--raw-xml] [--out math.json]` AND embedded/hashed inside `receipt["math"]` (for `simulate`/`equilibrium`, reflecting active overrides and evaluated numbers):

```json
{
  "schema": "physlab-math/1",
  "provenance": {
    "authoritative_extracted_only": true,
    "contains_llm_derivations": false,
    "provenance_rule": "All mathematical entries are deterministically extracted from pinned OMC 1.27.1 artifacts or authored manifest metadata. Any rearrangement, elimination, closed-form derivation, or explanation produced by a downstream LLM MUST be tagged separately as origin='llm_derived' and never attributed to physlab.",
    "omc_version": "1.27.1",
    "omc_sha256": "<64-hex>",
    "msl_version": "4.1.0",
    "model_class": "<ClassName>",
    "model_sha256": "<64-hex>",
    "effective_sha256": "<64-hex>",
    "dae_flat_xml_sha256": "<64-hex>",
    "info_json_sha256": "<64-hex>"
  },
  "components": [
    {"name": "gas", "type_path": "PhysLab.Pack.IdealGasCylinder", "row_id": "W1-P02", "tags": [], "origin": "authored_manifest"}
  ],
  "parameters": [
    {
      "name": "Kv1", "type": "Real", "unit": "m3/s", "quantity": "VolumeFlowRate", "comment": "...",
      "symbolic_binding": "C_d1 * a1 * sqrt(2.0 * dp0 / rho_w)", "evaluated_value": 0.0042,
      "changeable": false, "overridden": false,
      "origin": {"symbolic": "omc_dae_flat", "evaluated": "omc_init_eval"}
    }
  ],
  "variables": [
    {
      "name": "pcm.H", "kind": "state", "type": "Real", "unit": "J", "quantity": "Energy",
      "display_unit": null, "min": null, "max": null, "comment": "Enthalpy relative to pure solid at T_m",
      "fixed": true, "initial_expr": "H_i", "initial_value": -1200.0, "origin": "omc_dae_flat"
    }
  ],
  "aliases": [
    {
      "name": "drive.flange.f", "target": "donor.f", "sign": -1,
      "unit": "N", "quantity": "Force", "flow": "Flow",
      "comment": "Cut force directed into flange", "origin": "omc_dae_flat"
    }
  ],
  "equations": [
    {"id": "1", "text": "donor.flowPort.p * donor.A = -donor.f", "origin": "omc_dae_flat"}
  ],
  "initial_conditions": {
    "fixed_starts": [{"var": "pcm.H", "expr": "H_i", "evaluated": -1200.0, "unit": "J", "origin": "omc_dae_flat"}],
    "initial_equations": [{"id": "2", "text": "recv.s = s2_i", "origin": "omc_dae_flat"}],
    "initial_algorithms": [{"id": "1", "text": "algorithm ...", "origin": "omc_dae_flat"}]
  },
  "constraints": {
    "asserts": [{"id": "1", "text": "algorithm\n  assert(pcm.T >= pcm.T_min ...)", "origin": "omc_dae_flat"}],
    "variable_bounds": [{"var": "pcm.f_liq", "min": "0.0", "max": "1.0", "unit": "1", "origin": "omc_dae_flat"}],
    "zero_crossings": [{"expr": "pcm.H < 0.0", "origin": "omc_dae_flat"}],
    "termination_events": [{"condition_var": "cutoff.condition", "condition_expr": "tank.level <= h_cut", "text": "...", "origin": "omc_info_json"}]
  },
  "observable_relationships": [
    {
      "name": "F_drive",
      "authored_expr": "drive.flange.f",
      "registry_mapped_expr": "drive.flange.f",
      "unit": "N",
      "convention": "positive driving force exerted by actuator on donor piston",
      "alias_chain": [{"var": "drive.flange.f", "sign": -1, "target": "donor.f", "comment": "Cut force directed into flange"}],
      "defining_equation_ids": ["1"],
      "defining_equations": ["donor.flowPort.p * donor.A = -donor.f"],
      "initial_value": -120.0, "final_value": -180.0,
      "origin": "physlab_resolved"
    }
  ],
  "solver_causal": null
}
```

- **Closed `origin` enum (strict extracted vs LLM-derived distinction):**
  - Permitted inside PhysLab outputs: `"omc_dae_flat"`, `"omc_init_eval"`, `"omc_info_json"`, `"authored_manifest"`, `"physlab_resolved"`.
  - **Forbidden inside PhysLab outputs:** `"llm_derived"` (contract test asserts no PhysLab output ever contains `origin == "llm_derived"` and `provenance.contains_llm_derivations is False`). Any downstream LLM prompt/consumer contract requires LLM-rearranged/derived equations to be explicitly labeled as LLM-derived and kept outside `receipt.json`.
- **Completeness & no-truncation guarantees:**
  - Includes **ALL** parameters (`Real`, `Integer`, `Boolean`) — fixing M-next-1's dropped `gas.e`/`LinearCharacteristic` and 60-param truncation bugs.
  - Preserves equation text **verbatim** from `dae_flat.xml` (no lossy regex stripping that could corrupt compiler truth).
  - Resolves composite observable expressions (e.g., `valve.V_flow + valve2.V_flow` in `X4`) by resolving every variable token in `registry_mapped_expr` through `aliases` and collecting all `defining_equation_ids` referencing the resolved target(s).
  - `--solver` opt-in populates `solver_causal` from `*_info.json` (`states`, `blt_blocks`, `torn_loops`, `system`/`tornsystem` blocks, MSL `source.info` file/line).
  - `--raw-xml` prints/copies the exact cached `<Model>_dae_flat.xml` path if an LLM or tool wants raw XML directly.
- **Fail-closed schema guard:**
  - `equations.py` verifies `<dae>` root, presence of `<variables>` and `<equations>`, non-empty equation list, and (when `*_info.json` is read) `"equations"` list key. Any schema drift or parse failure raises **`RF-TOOLCHAIN`** — never silently emits empty `equations: []`.
- **Explicitly OUT OF SCOPE for G-eq:**
  - Predetermined educational Markdown/LaTeX presentation templates or "View 1/2/3" fixed narratives.
  - Custom `flat.mo` parsing or heuristic hiding/collapsing of FHF internal equations (LLMs can filter `pipe.*` bookkeeping trivially using `components` + `variables` metadata without PhysLab hiding physics).
  - Symbolic algebra / CAS simplification (SymPy), closed-form solving, or `getModelInstance` JSON ingestion (0.5–0.8 MB of diagram/icon noise).

---

## 3. G-review (`OD-9`) Placement, Determinism Boundary & Record Format (`C-03c`)

- **Strict kernel boundary:** `G-review` is an LLM workflow and MUST live **strictly outside the deterministic kernel** (e.g., `physlab/review.py` or `r2/review.py`, excluded from the kernel LOC cap and never imported by `omc.py`, `registry.py`, `lint.py`, `ledger.py`, `equations.py`, or default `receipt.py`). The deterministic kernel (`Verdict 1`) remains **100% offline, zero-network, and bit-deterministic**.
- **Blind independent review inputs:** The `G-review` session receives ONLY:
  1. The original physical task prompt / problem statement;
  2. `physlab-math/1` JSON (`receipt["math"]`: equations, constraints, parameters, units, initial conditions, observable alias/sign chains with `convention=`);
  3. `receipt["model"]["assumptions"]`, `auto_graph`, `auto_params`, `lint` warnings (including `A-06d` unused parameters), and `receipt["answers"]`.
  - It MUST NOT receive the author's conversation history or hidden evaluation oracles.
- **Record format (`physlab-review/1`):**
  ```json
  {
    "schema": "physlab-review/1",
    "origin": "llm_review",
    "reviewer": {
      "handle": "<handle>",
      "provider_instance_id": "<instance>",
      "model": "<executed_or_configured_model>",
      "configured_options": {},
      "telemetry_status": "matched | configured_not_verified"
    },
    "inputs_sha256": {
      "prompt_sha256": "<64-hex>",
      "model_sha256": "<64-hex>",
      "effective_sha256": "<64-hex>",
      "math_sha256": "<64-hex>"
    },
    "verdict": "verified | failed",
    "findings": [
      {"category": "sign | topology | unit_omission | assumption | boundary | observable", "severity": "blocking | major | minor", "evidence_anchor": "<eq_id or observable>", "description": "..."}
    ],
    "wall_s": 12.4
  }
  ```
- **Deterministic binding to `receipt.json`:**
  - `receipt.py` exposes `attach_review(receipt, review_record) -> receipt` (~15 LOC, deterministic): verifies `review_record["schema"] == "physlab-review/1"`, verifies `inputs_sha256.{model_sha256, math_sha256}` match the receipt's exact hashes (mismatch → `RF-TOOLCHAIN`, preventing stale review reuse!), stores `receipt["review"] = review_record`, sets `verdict_lesson = review_record["verdict"]`, recomputes `receipt_sha256` over the bound record, and enforces:
    - `verdict_physical == "verified"` AND `verdict_lesson == "verified"` → `verdict = "accepted"` (when review is attached; without review, `verdict_lesson = "pending_review"` as in Wave 1, preserving R1 API compatibility, while the accepting product/qualification workflow requires `verdict_lesson == "verified"`).
    - `verdict_lesson == "failed"` → `verdict = "refused"`, `refusal = "RF-TRACE"`.
- **Evaluation accounting:** `G-review` wall time is charged in full; any pre-acceptance catch counts as a correctness miss (not waived); false-refusal rate on oracle-valid models is measured and gated (`≤ 10%`).

---

## 4. Slice B (`R3a`: `Electrical.Analog` + `TranslationalEMF` + `BooleanStep`) (`C-02c`, `C-04b`)

**Sequencing lock (`OD-12`):** Slice B MUST NOT begin until **Slice A passes Gate A** (all Wave-1 regressions + independent review `Pass`) at a pinned commit `<GateA_SHA>`.

### 4.1 Admitted R3a Pure-MSL 4.1.0 Rows (17 Core Rows + 2 Optional Sensors)
All 17+2 classes verified on disk in pinned MSL 4.1.0 with **zero `external "C"`** `[SI/RT]`. Connector activation: activate `Pin` (`family="electrical"`, `energy_family="electrical"`, `potential=["v"]`, `flow=["i"]`, `flow_units={i="A"}`, `power_in="integral($.v * $.i)"`) and add `BooleanInput` / `BooleanOutput` (`family="signal"`, `signal_type="Boolean"`). Set `[meta] active_wave = 3` (or `wave = 2` for R3a so future R3b stays `wave = 3` inactive — **Neon prefers keeping `active_wave = 1` in Slice A and raising to `wave = 2` / `active_wave = 2` in Slice B** so R3a is cleanly versioned ahead of R3b!).

| Row ID | MSL 4.1.0 Class | Ledger Role | Key Ports | Mandatory Modifiers & Bounds / Required Values | Ledger Law (`allowlist.toml`) |
| --- | --- | --- | --- | --- | --- |
| `E01` | `Electrical.Analog.Basic.Ground` | `boundary` | `p` (`Pin`) | none (`reference_node = true`) | `W_in="0"`, `potential_lock={var="$.p.v", target="0", unit="V"}` |
| `E02` | `Electrical.Analog.Basic.Resistor` | `transfer` | `p, n` (`Pin`), `heatPort` (`HeatPort`, `exists_if="useHeatPort"`) | `R, T_ref, alpha, useHeatPort`; `useHeatPort=true`; `literal_ok=["alpha"]`; `R > 0`, `T_ref >= 150` (`cryogenic`-waivable); `finite_resistance_ok=true` | `D="$.LossPower"`, `sigma="$.LossPower / $.heatPort.T"` |
| `E03` | `Electrical.Analog.Basic.Capacitor` | `storage` | `p, n` (`Pin`) | `C`; `C > 0`; `init={vars=["v"], required=[]}` | `E="0.5 * $.C * $.v ** 2"` |
| `E04` | `Electrical.Analog.Basic.Inductor` | `storage` | `p, n` (`Pin`) | `L`; `L > 0`; `init={vars=["i"], required=[]}` | `E="0.5 * $.L * $.i ** 2"` |
| `E05` | `Electrical.Analog.Basic.Transformer` | `storage` | `p1, n1, p2, n2` (`Pin`) | `L1, L2, M`; `L1 > 0`, `L2 > 0`, `L1 * L2 > M ** 2`; `init={vars=["i1","i2"], required=[]}` | `E="0.5*$.L1*$.i1**2 + $.M*$.i1*$.i2 + 0.5*$.L2*$.i2**2"` |
| `E06` | `Electrical.Analog.Ideal.IdealTransformer` | `transfer` | `p1, n1, p2, n2` (`Pin`) | `n, considerMagnetization`; `considerMagnetization=false`; `n > 0` | `D="0"` (lossless 4-pin power balance) |
| `E07` | `Electrical.Analog.Basic.TranslationalEMF` | `transducer` | `p, n` (`Pin`), `flange` (`Flange`), `support` (`Flange`, `exists_if="useSupport"`) | `k, useSupport`; `k > 0`; `support_work=true` | `exchange={from="electrical", to="mechanical", expr="integral($.v * $.i)"}` |
| `E08` | `Electrical.Analog.Sources.ConstantVoltage` | `boundary` | `p, n` (`Pin`) | `V` | `W_in="integral(-$.v * $.i)"` |
| `E09` | `Electrical.Analog.Sources.ConstantCurrent` | `boundary` | `p, n` (`Pin`) | `I` | `W_in="integral(-$.v * $.i)"` |
| `E10` | `Electrical.Analog.Sources.SineVoltage` | `boundary` | `p, n` (`Pin`) | `V, f, phase, offset, startTime`; `literal_ok=["phase","offset","startTime"]`; `f > 0` | `W_in="integral(-$.v * $.i)"` |
| `E11` | `Electrical.Analog.Sources.StepVoltage` | `boundary` | `p, n` (`Pin`) | `V, offset, startTime`; `literal_ok=["offset","startTime"]` | `W_in="integral(-$.v * $.i)"` |
| `E12` | `Electrical.Analog.Sources.PulseVoltage` | `boundary` | `p, n` (`Pin`) | `V, width, period, offset, startTime`; `literal_ok=["width","offset","startTime"]`; `period > 0`, `width > 0 and width <= 100` | `W_in="integral(-$.v * $.i)"` |
| `E13` | `Electrical.Analog.Ideal.IdealClosingSwitch` | `transfer` | `p, n` (`Pin`), `control` (`BooleanInput`, Tier `B`), `heatPort` (`HeatPort`, `exists_if="useHeatPort"`) | `Ron, Goff, useHeatPort`; `useHeatPort=true`; `literal_ok=["Goff"]`; `Ron > 0`, `Goff >= 0 and Goff <= 1e-5`; `finite_resistance_ok=true` | `D="$.LossPower"`, `sigma="$.LossPower / $.heatPort.T"` |
| `E14` | `Electrical.Analog.Ideal.IdealOpeningSwitch` | `transfer` | `p, n` (`Pin`), `control` (`BooleanInput`, Tier `B`), `heatPort` (`HeatPort`, `exists_if="useHeatPort"`) | Same as `E13` | Same as `E13` |
| `E15` | `Electrical.Analog.Ideal.IdealTwoWaySwitch` | `transfer` | `p, n1, n2` (`Pin`), `control` (`BooleanInput`, Tier `B`), `heatPort` (`HeatPort`, `exists_if="useHeatPort"`) | Same as `E13` | Same as `E13` |
| `E16` | `Electrical.Analog.Ideal.IdealDiode` | `transfer` | `p, n` (`Pin`), `heatPort` (`HeatPort`, `exists_if="useHeatPort"`) | `Ron, Goff, Vknee, useHeatPort`; `useHeatPort=true`; `literal_ok=["Goff","Vknee"]`; `Ron > 0`, `Goff >= 0 and Goff <= 1e-5`, `Vknee >= 0`; `finite_resistance_ok=true` | `D="$.LossPower"`, `sigma="$.LossPower / $.heatPort.T"` |
| `B08` | `Blocks.Sources.BooleanStep` | `signal` | `y` (`BooleanOutput`) | `startTime, startValue`; `literal_ok=["startTime","startValue"]` | `0` |

*(Optional rows `E17 CurrentSensor` [`rigid=[["p","n"]]`, `i` observer-only] and `E18 VoltageSensor` [`v` observer-only] may be included only if desired; not required since branch currents/voltages are directly observable on every `OnePort`.)*

### 4.2 R3a Contract Clauses (Domain Conventions, Traps & Exclusions)
1. **Datum (`DATUM-GND`):** Every galvanically connected electrical circuit island MUST include a `Ground` (`p.v = 0`). Verified `[RT]` that floating circuits (including a floating `Transformer` secondary) fail closed deterministically at `B-07` (`translateModel=false` → `RF-FLAT`).
2. **Switches & Diodes (`K2`/`K3`/`K7` closure):**
   - `useHeatPort = true` is mandatory on `IdealClosingSwitch`, `IdealOpeningSwitch`, `IdealTwoWaySwitch`, and `IdealDiode` — guaranteeing every Joule loss (`LossPower = v * i`, including capacitor charge-sharing $\frac{1}{2}C_{\text{eq}}\Delta V^2$ and diode forward/leakage power) enters the thermal ledger and Second Law (`sigma = LossPower / heatPort.T >= 0`).
   - `Ron > 0` is mandatory (prevents zero-resistance impulsive charge-sharing index jumps); `Goff >= 0 and Goff <= 1e-5` (verified `[RT]` that `Goff = 0.0` works cleanly with 0 warnings in `CapShareGoff0`).
   - `finite_resistance_ok = true` on `heatPort` (like `Damper`), since `heatPort.Q_flow = -LossPower` is a heat-flow injection, not a temperature clamp — permitting direct Joule heating of `PhaseChangeBody` (`J33 + J22`).
3. **Temperature-Dependent Resistance $R(T)$:** `Resistor` natively computes `R_actual = R * (1 + alpha * (T_heatPort - T_ref))` (`Resistor.mo:17`) with `useHeatPort = true`, `R > 0`, `T_ref >= 150` (`cryogenic`-waivable), `literal_ok = ["alpha"]`. MSL's built-in `assert(1 + alpha*(T_heatPort - T_ref) >= eps)` propagates automatically into `physlab-math/1` constraints and fails closed as `RF-RUNTIME` if resistance goes non-positive.
4. **Electromechanical Sign Convention (`TranslationalEMF`, `K5`):** Verified in `TranslationalEMF.mo:46-49`:
   $$v = p.v - n.v = k \cdot \text{vel}, \qquad \text{flange.f} = f = -k \cdot i, \qquad f_{\text{Electrical}} = +k \cdot i.$$
   Because `flange.f` is the cut force directed *into* the EMF flange, the force exerted *on* an attached `Mass` at `flange_a` is $+k \cdot i$ when $i > 0$ flows `p → n`. Contract rule: `physlab-math/1` exposes `emf.k * emf.vel = v`, `emf.f = (-emf.k) * emf.i`, and the full signed alias chain; authors MUST supply `convention="..."` on EMF force/current observables for `G-review`.
5. **Initialization & Index-2 Cross-Domain Coupling:** `Capacitor.v`, `Inductor.i`, and `Transformer.{i1,i2}` have `init.required = []` in Layer A (preventing Layer-A false refusals when `Capacitor` is in parallel with `ConstantVoltage` or `TranslationalEMF + Mass`, as proven `[RT]` in `EmfFixed`), while `B-07` (`W-INIT-UNDER` / `W-INIT-OVER` → `RF-INIT`) deterministically catches both under-specified (`CapUninit`, `IndUninit`) and over-specified (`R3aProbe`) initial conditions.
6. **Strict Exclusions from R3a:** `VariableCapacitor`, `VariableInductor` (lack mechanical flange → violate First Law), `IdealTransformer(considerMagnetization=true)`, `IdealOpAmp*`, `Gyrator`, `SaturatingInductor`, active semiconductors (`BJT`/`MOSFET`/`Thyristor`/`Triac`), `Controlled*` real-threshold switches, `Electrical.QuasiStatic`, `Electrical.Polyphase`, `Magnetic.FluxTubes`, and `Mechanics.Rotational` (deferred to `R3b`).

### 4.3 Independent R3a Oracles, Benchmarks & Negative Traps
All 5 numerical benchmarks (`E1`–`E5`) MUST be verified against **independent analytical or SciPy oracles authored by `Neon`** (non-author of Slice B) within `a_z + 2e-4 * S_z`:
- **`E1` (Unbalanced DC Wheatstone Bridge — `equilibrium` mode):** Closed-form exact Kirchhoff node-voltage analytical oracle + electrical-thermal power balance + `physlab-math/1` check.
- **`E2` (Switched Capacitor Bank Charge Sharing + Joule Heat — `J29`):** `c1(10 V)` switched via `IdealClosingSwitch(Ron=0.1, Goff=0, useHeatPort=true)` + `BooleanStep(t_sw=0.1)` onto `c2(0 V)` heating `HeatCapacitor` → exact closed-form $v_{1,2}(t) = 5(1 \pm e^{-2(t-t_{\text{sw}})/(R_{\text{on}}C)})$, $\Delta E_{\text{th}} = 25\text{ J}$, First & Second Law closure + 10× event-side refinement.
- **`E3` (Flagship 4-Domain: Motional-EMF Sliding Rod on Inclined Rails + $R(T)$ + `PhaseChangeBody` — `J38 + J33 + J22`):** `TranslationalEMF(k=B*L)` + `Mass` + `ConstantForce(mg sin θ)` + `Resistor(alpha > 0, useHeatPort=true)` + `PhaseChangeBody` → independent SciPy Radau/event oracle + EMF sign-flip negative witness in `physlab-math/1` + 4-family combined energy/entropy closure!
- **`E4` (AC Mutual-Inductance `Transformer` + `IdealDiode` Half-Wave Rectifier — `J40 + J41`):** `SineVoltage` + `Transformer(L1, L2, M)` + `IdealDiode(useHeatPort=true)` + `Resistor(useHeatPort=true)` + `FixedTemperature` → independent SciPy piecewise-event oracle + combined electrical-thermal closure.
- **`E5` (Switched Capacitor Rail-Gun Launcher — `J29 + J38`):** Pre-charged `Capacitor` + `IdealClosingSwitch` + `Resistor(useHeatPort=true)` + `TranslationalEMF` + `Mass` (plus parallel-`Capacitor` + `TranslationalEMF` index-2 coupled variant `EmfFixed`) → independent analytical/SciPy oracle verifying exact kinetic / residual-capacitor / Joule-heat partition.
- **R3a Negative Trap Battery (10 deterministic traps):** (1) `CapUninit` (`RF-INIT`), (2) `IndUninit` (`RF-INIT`), (3) `EmfCapDoubleInit` (`RF-INIT`), (4) `FloatingSecondary` (`RF-FLAT`), (5) `SwitchNoHeatPort` (`RF-MODIFIER-BANNED`), (6) `SwitchZeroRon` (`RF-BOUND`), (7) `TransformerSingularM` (`L1*L2 <= M^2` → `RF-BOUND`), (8) `SelfShortedResistor` (`A-10b` → `RF-PORT`), (9) `RealToBooleanSignal` (`A-04` → `RF-STRUCTURE`), (10) `VariableCapacitorBanned` (`A-02` → `RF-ALLOWLIST`).

### 4.4 Falsifiable Test of the "Zero Python for Scalar Domains" Hypothesis
- **Protocol:**
  1. Slice A (`physlab/*.py`, Wave-1 `allowlist.toml`, `comparator.toml`, `pack/`) is frozen, reviewed (`Pass`), and passes **Gate A** at commit `<GateA_SHA>` BEFORE Slice B starts. Slice A MUST NOT contain R3a-specific class names or electrical-only special cases (all Slice A generalizations must be domain-agnostic connector/role machinery).
  2. Slice B commits on top of `<GateA_SHA>`.
  3. **Executable Hypothesis Check:** Run `git diff --name-only <GateA_SHA> <GateB_SHA> -- physlab/*.py`.
     - **Hypothesis CONFIRMED** iff that output is **empty (`0` Python LOC modified)** while all 5 benchmarks (`E1`–`E5`) + 10 traps + full combined regressions pass Gate B.
     - **Hypothesis FALSIFIED (partially or fully)** if any R3a benchmark/trap forces a Python edit in `physlab/*.py`. In that case, the exact failure motivating the edit MUST be documented, classified as a missing generic primitive vs domain-specific gap, recorded in an additive contract revision `v1.1` (triggering targeted re-review of affected clauses), and reported transparently at Gate B.

---

## 5. Ownership / Topology, Gates A & B, and Status / Error Precedence (`C-01`, `C-03d`, `C-05`)

### 5.1 Execution Topology & Ownership (`C-01`)
Per Framework v0.2 (`REVIEW-RECOVERY.md §1`) and packet rev 10, the optimal Tier-2 topology for tightly coupled kernel invariants is **Single Implementation Owner + Independent Peer Critic / Verifier / Oracle Author**:

| Participant | Roles in M-next-2 | Owned Deliverables / Write Boundaries |
| --- | --- | --- |
| **`Opus`** (`claudeAgent` / `claude-opus-5-5`, `effort=high`) | Lead, Technical / Implementation Owner (carries routine workload) | Contract synthesis & freeze commit; Slice A implementation (`physlab/*.py`, `physlab/pack/**`, `physlab/allowlist.toml`, `physlab/comparator.toml`, Wave-1 tests & re-targeted `r2/mutants.py`); Slice B implementation (`physlab/allowlist.toml` R3a rows, `tests/test_r3a_electrical.py` integration); isolated integration & handback. |
| **`Neon`** (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`) | Full architectural participant, Non-author Contract Reviewer, Independent Oracle Author, Independent Exact-Commit Reviewer | Blind R0 contract proposal & debate; non-author review of final frozen contract; **independent analytical/SciPy reference oracles for R3a `E1`–`E5`** (delivered cleanly from spec before/independent of Slice B code); independent exact-commit reviews (`brief-only fresh session`, `cross-model`, `non-author`) of `<GateA_SHA>` and `<GateB_SHA>` + Track-1 R2 archive replay verification. |

- **Prior-endorsement disclosure rule:** Because both `Opus` and `Neon` co-design the frozen contract, every implementation review MUST disclose prior endorsement of the contract clauses and rest strictly on **discriminating executable witnesses** (`REVIEW-RECOVERY.md §1`).
- **Frozen / off-limits paths:** `.physlab_tmp/r2_escrow/`, `r2/FREEZE_MANIFEST.json`, `docs/r2_evaluation_report.md`, `docs/m_next_1/`, and all protected external repos (`multiphysics`, `sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `multiagent`, `multiphysics-snapshots`).

### 5.2 Gate A and Gate B Executable Witnesses (`C-05`)

**Gate A (Foundations Regression Gate — mandatory stop/pass before Slice B):**
1. **R1 full regression:** `pytest tests/test_lint_and_registry.py tests/test_r1a_qualification.py tests/test_r1b1_phase_change.py tests/test_r1b2_ideal_gas.py` — 100% pass (`≥ 66` tests).
2. **OD-8 mutant & false-positive witness:** `pytest tests/test_r2_mutants.py` — 41/42 deterministic mutants caught, 10/10 valid controls pass, AND **0/66 false positives** across archived R2 `R-mo` final models in `.physlab_tmp/r2_runs/submissions/R-mo/**/model.mo`.
3. **P0 false-refusal witnesses (`tests/test_m2_foundations.py`):**
   - Model with `parameter ... lambda = 0.6;` passes `lint` + `simulate`;
   - `python -m physlab.cli {check,simulate,equilibrium,equations} --allow-pack` succeeds on `IdealGasCylinder` & `PhaseChangeBody` models;
   - UTF-8 BOM-prefixed `.mo` passes `lint_file` + `run_verified_simulation`;
   - `parameter Real h(unit="W/(m2.K)") = 25.0;` passes `A-06` and `A-12b`;
   - `StopTime` missing in `simulate` without `--stop-time` refuses `RF-STRUCTURE`; `equilibrium` without `StopTime` passes;
   - `physlab explain W1-F03` and `physlab explain IdealGasCylinder` emit valid contract JSON.
4. **Compile-once exactness & fail-closed witnesses:**
   - Bit-identity (`max |Δ| == 0.0`) across base, 10× refined (`-f`), changeable `-override`, nonzero→zero `-override`, `equilibrium`, `--stop-time`, `TerminateSimulation`, and `PhaseChangeBody` event shifts;
   - Structural override (`m` on `Valve`/`Pipe`) routes to cold rebuild or refuses `RF-TOOLCHAIN` if forced at runtime; read-back mismatch refuses `RF-TOOLCHAIN`;
   - Cache-hit speedup verified: uncontended OMC wall cut `≥ 60%` for `P = 1` perturbation (`0` extra OMC launches on changeable overrides).
5. **`G-eq` (`physlab-math/1`) witnesses:**
   - Valid `physlab-math/1` JSON on `X1_rev`, `F3_rev att1 & att2`, `X4_rev`, `F4_base`;
   - **F3/rev witness:** `att1` vs `att2` `observable_relationships["F_drive"]` exposes exact sign flip (`+donor.f` vs `-donor.f`) alongside `donor.flowPort.p * donor.A = -donor.f`;
   - **Completeness witness (`X4_rev`):** includes `cutoff.condition`, `when` termination event, `initial_equations`, `asserts`, `Integer`/`Boolean` params (`gas.e`, `LinearCharacteristic`), and zero truncation;
   - **Provenance witness:** `provenance.authoritative_extracted_only is True`, `contains_llm_derivations is False`, every `origin` in closed enum (never `"llm_derived"`);
   - **Fail-closed schema guard witness:** mutated/truncated `dae_flat.xml` or `*_info.json` raises `RF-TOOLCHAIN`;
   - **`M6-1` Verdict-2 witness:** `M6-1` `physlab-math/1` exposes `heater` on `right.heatPort` and `attach_review(..., failed)` refuses with `RF-TRACE` + hash-bound `receipt_sha256` (tampered `math_sha256` in `review_record` refuses `RF-TOOLCHAIN`).
6. **Track-1 R2 Archive Replay (non-qualifying witness):** Re-run archived R2 `R-mo` final models through Slice A compile-once pipeline — 0 new refusals, verified wall-time reduction.
7. **Gate A Independence Sign-Off:** Fresh `Neon` exact-commit review of `<GateA_SHA>` → `Pass`, plus protected-repo integrity verification.

**Gate B (Slice B `R3a` Qualification Gate):**
1. **Zero-Python diff check:** `git diff --name-only <GateA_SHA> <GateB_SHA> -- physlab/*.py` recorded (0 Python LOC target; falsification protocol per §4.4).
2. **Independent Oracle Accuracy (`tests/test_r3a_electrical.py`):** All 5 benchmarks (`E1`–`E5`) pass full `run_verified_simulation` (G-lint + 10× refinement + electrical/thermal/mechanical/combined First & Second Law closure + `physlab-math/1` extraction) AND match Neon's independent oracles within `a_z + 2e-4 * S_z`.
3. **R3a Negative Traps & EMF Sign Witness:** All 10 traps refuse with exact expected refusal codes; `TranslationalEMF` sign-flip witness exposed cleanly in `physlab-math/1`.
4. **Combined Acceptance & Budget Gate:** Full combined suite (Gate A + Gate B) green in clean isolated checkout; kernel LOC verified `≤ 2,850` (target `≤ 2,700`); pack LOC `≤ 300`; protected checkouts & `r2_escrow` verified untouched; fresh `Neon` exact-commit review of `<GateB_SHA>` → `Pass`.

### 5.3 Status & Error Precedence Table (`C-03d`)
When multiple conditions co-occur, the returned primary `refusal` follows strict pipeline order (highest priority first):

| Priority | Refusal Code | Triggering Stage / Conditions |
| :---: | --- | --- |
| 1 | `RF-TOOLCHAIN` | Invalid sandbox path, OMC/MSL SHA pin mismatch, corrupted cache, OMC XML/JSON schema drift (`equations.py`), invalid/structural/read-back-mismatch override, tampered `review_record` `inputs_sha256` |
| 2 | `RF-CUSTODY` | `A0-02` banned custody tokens/strings/vendor annotations, `extra_mo_files` without `allow_pack`, `B-03` non-builtin `external` |
| 3 | `RF-STRUCTURE` | `A0-01` invalid UTF-8 / oversized / ≠1 model, `A0-03` closed grammar / banned keywords, `A-03` equation grammar, `A-04` port / family / signal-type mismatch, `A-13` annotation / `experiment` / missing `StopTime` in `simulate`, `A-14` arrays |
| 4 | `RF-ALLOWLIST` | `A-02` unadmitted class / profile / wave / parameter type |
| 5 | `RF-MODIFIER-MISSING` / `RF-MODIFIER-BANNED` / `RF-BINDING` | `A-06` invalid binding/attribute, `A-07` missing mandatory / banned modifier / bare literal / `final_required` / `required_if` |
| 6 | `RF-BOUND` | `A-08` static bound violation, `B-04` resolved bound violation (from `_init.xml` or `-output` echo) |
| 7 | `RF-DATUM` | `A-09` (`DATUM-GN`, `DATUM-P-FHF`, `DATUM-P-GAS`, `DATUM-MED`, `DATUM-SYS`, face compensation) |
| 8 | `RF-PORT` / `RF-NODE` | `A-10` dangling/disabled port, `A-10b` self-shorted physical multi-port, `B-05` flattened port mismatch, `node_policy` violation |
| 9 | `RF-INIT` | `A-05` init equation / `fixed=true` without `start=`, `A-11a` double/clamped init, `A-11b` unowned init, `B-07` `W-INIT-UNDER` / `W-INIT-OVER` |
| 10 | `RF-TRACE` | `A-12` missing `source`/`assumptions`, `A-12b` authored `Param` unit/value/dimension mismatch, `rule_outputs` missing observable component |
| 11 | `RF-FLAT` / `RF-WARNING` | `B-02` `checkModel`/`translateModel`/build fail (incl. floating electrical island), `B-06` unmatched OMC warning, `B-08` `--unitChecking` error |
| 12 | `RF-SCOPE` | Invalid mode / horizon / `rtol` / `intervals` / `min_period` |
| 13 | `RF-RUNTIME` | Executable crash, `LOG_ASSERT`, nonfinite CSV, time-range mismatch, non-stationary `equilibrium` (`|der(x)| > 1e-7`) |
| 14 | `RF-LEDGER-ENERGY` | Refined-grid First Law (per-family or combined), mass, momentum, or `sink_devices` failure |
| 15 | `RF-LEDGER-ENTROPY` | Refined-grid Second Law ($\sigma < 0$ or entropy closure) failure |
| 16 | `RF-REFINEMENT` | 10× grid deviation, event-time/termination mismatch, or `S6` growing ledger residual |
| 17 | `RF-TRACE` *(Verdict 2)* | `verdict_physical == "verified"` AND attached `G-review` returns `verdict == "failed"` |

---

## 6. Kernel LOC Projection vs 2,500 / 2,850 (`OD-14`)

Baseline counts are **`[VERIFIED]`** exact line counts on `main @ 38be9c1`. Projections are **`[EST]`** non-double-counted deltas reflecting the new native `dumpXMLDAE` `G-eq` architecture:

| File (Deterministic Kernel Python) | Current `[VERIFIED]` | Projected M-next-2 `[EST]` | Delta `[EST]` | Itemized Justification |
| --- | ---: | ---: | ---: | --- |
| `physlab/__init__.py` | `3` | `3` | `0` | Unchanged |
| `physlab/omc.py` | `226` | `275` | `+49` | Shared cached `compile_model()` (Layer B + `dumpXMLDAE` + `buildModel`), atomic bundle publish incl. `*_Jac*.bin`, patched `_init.xml` helper |
| `physlab/registry.py` | `239` | `252` | `+13` | Keyword-safe `eval_expr` (`+8`), `comparator.toml` merge (`+3`), `[floors]` load (`+2`) |
| `physlab/lint.py` | `1,193` | `1,148` | `-45` | `1a` `_layer_b` dedup (`-35`), `1b` retire `verify_g_trace` + mandatory SI trace (`-46`), `1b` replacements `A-10b`/`rule_outputs`/`A-06d` (`+16`), BOM + `unit=` + signal-type + `StopTime` (`+20`) |
| `physlab/ledger.py` | `441` | `405` | `-36` | `1c` role/connector dispatch (`-40`), connector-driven Kirchhoff & dynamic families (`+4`) |
| `physlab/receipt.py` | `335` | `340` | `+5` | `1a` `_native_run` → `_run_exe` (`-35`), pre-run `isValueChangeable` + `B-04` echo + fail-closed regex (`+15`), `auto_graph`/`auto_params` + `convention=` + `StopTime` + `attach_review` + `math` embed (`+25`) |
| `physlab/cli.py` | `58` | `98` | `+40` | `--allow-pack` fix (`+5`), `physlab explain` (`+23`), `physlab equations` (`+12`) |
| **`physlab/equations.py` (NEW)** | `0` | **`130`** (`120–145`) | **`+130`** | Thin lossless `physlab-math/1` normalizer over native `dae_flat.xml` + `_init.xml` + `-output` + `_info.json` (`when` + opt-in `--solver`) + fail-closed schema guard (**~110–140 LOC smaller than M-next-1's `flat.mo` parser!**) |
| **TOTAL DETERMINISTIC KERNEL** | **`2,495`** | **`2,651`** (`2,610–2,690`) | **`+156`** | **+151 over 2,500; −199 under OD-14 ceiling (2,850)!** |

- **Accounting boundaries:**
  - **Inside kernel LOC cap (`≤ 2,850`, OD-14):** All deterministic product Python under `physlab/*.py` excluding `physlab/review.py`.
  - **Outside kernel LOC cap (tracked separately):** `physlab/review.py` (`G-review` LLM wrapper, per OD-11), `physlab/allowlist.toml` + `physlab/comparator.toml` (data), `physlab/pack/**` (`79 / 300 LOC` unchanged), `r2/*.py`, `tests/*.py`.
  - **Slice B Python contingency:** Target `0 LOC` (§4.4). Even a worst-case `30 LOC` generic contingency lands at `~2,681 LOC` (`169 LOC` below `2,850`). Simplicity and readability take priority over line-count compression per OD-14.

---

## 7. Neon's Position on OD-10 (Post-M-next-2 Qualification Gate)

Re-evaluating D-1 (`Q1` paired vs `Q2` absolute) in light of M-next-1's JEE census (`~19% → ~38%` with R3a), OD-12 (R3a inclusion), OD-9 (`G-review`), and the new machine-readable `G-eq`:

- **Recommended Option: `Q2-Hybrid` (Absolute Biting Gate + 4-Family Paired `R-ode` Difficulty-Calibration Anchor).**
  1. **Primary binding gate (Absolute `Q2` across 12–16 fresh blinded families spanning Wave-1 + R3a + cross-domain R3a×Wave-1, counterbalanced Opus/Neon setter-author halves, `R-mo` + `G-eq` + `G-review`):**
     - Integrity: `100%` mutant catch (re-targeted battery), `0` custody violations, `100%` negative controls refused (`0` SW), `100%` uncommon valid pass.
     - Reliability: `≥ 90%` base pass, `≥ 85%` revision pass, `≥ 80%` revision reuse, **0 silent wrong acceptances** (Verdict 1 + Verdict 2 combined).
     - `G-review` calibration: **≤ 10% false-refusal rate** on oracle-valid models; full review time charged.
     - Practical speed (biting): **median total phase wall time ≤ 6.0 min**, **p90 ≤ 10.0 min**, **median kernel verify time ≤ 15 s/phase** (including perturbations).
  2. **Bounded 4-family paired `R-ode` calibration anchor (1 per major domain: `H/T`, `F`, `R3a-circuit`, `R3a×Wave-1 cross-domain`):**
     - **Why this resolves D-1 constructively:** Pure `Q2` risked Opus's valid objection that a setter-chosen slate could be artificially easy. Pure `Q1` (full paired `R-ode` across every family) halves statistical power on `0 silent wrongs` (`0/8` → 37.5% rule-of-three bound vs `0/16` → 18.8%), duplicates Wave-1 `R-ode` evidence we already paid for in R2, AND breaks apples-to-apples symmetry because `R-ode` cannot emit compiler-extracted `physlab-math/1` for `G-review`!
     - A 4-family paired anchor keeps full 12–16 family statistical power for `R-mo` while empirically bounding slate difficulty AND testing `R-ode` on the genuinely new R3a switched-diode/EMF-thermal coupling regime (`paired ratio ≤ 1.50×` reported as a diagnostic calibration check; if `R-ode` solves the anchor effortlessly in <1.5 min while `R-mo` takes 5.5 min, the anchor flags an easy-slate confound transparently to the owner!).
- **Fallback preference (if owner wants strictly binary Q1 vs Q2):** Neon still prefers **Q2 (absolute biting gate on 12–16 families)** over full paired Q1 for statistical power on the zero-silent-wrong gate and honest recognition that `physlab` with authoritative `G-eq` is no longer just an ODE solver.

---

## 8. What Would Change My Mind

1. **On G-eq native XML vs `flat.mo`:** If live testing across all 66 archived R2 models + R3a models uncovers a class of models where `dumpXMLDAE(flat, addMathMLCode=false)` crashes, drops an authored equation/event, or omits a required alias chain that `flat.mo` preserves, I would reinstate `flat.mo` fallback (or hybrid extraction) for that exact gap.
2. **On `Goff = 0` in R3a switches/diodes:** If `IdealTwoWaySwitch` or `IdealDiode` exhibits DASSL chattering or non-convergence at `Goff = 0.0` on any of `E2`–`E5` (especially `E4` AC rectifier), I would tighten the bound to `Goff > 0 and Goff <= 1e-5` (still with `useHeatPort = true` so leakage closes the ledger).
3. **On Layer-A `DATUM-GND` vs `B-07`:** I currently rely on `B-07` (`translateModel=false`, verified `[RT]` on `FloatingSecondary`) to keep Slice B at `0 Python LOC`. If a floating circuit ever produces an ambiguous `RF-FLAT` message that confuses LLM authors, or if we want a faster Layer-A `RF-DATUM` error before invoking OMC, adding a generic `requires_reference_per_island` connector rule (~12 LOC in Slice A `rule_datum`, reusable for `MagneticPort`) would be well justified.
4. **On `A-06d` (unused parameter) as warning vs error:** If `M6-4`-like mutations in future tests escape `rule_outputs` (e.g., author deletes the observable too, leaving only an unused physical parameter), or if counting `experiment(...)` references eliminates the `X2/rev t_stop` false positive cleanly across all 66 archived R2 models, I would accept upgrading `A-06d` to a hard error.
5. **On OD-10 (`Q2-Hybrid` vs `Q1`):** If the owner explicitly wants a rigorous head-to-head paired benchmark proving `R-mo + G-review` beats `R-ode + G-review` on R3a authoring speed (and accepts either higher evaluation budget or narrower 8–10 family breadth), I would switch to `Q1` paired on the R3a+cross-domain slate.
6. **On Topology (Single Owner vs Split Slices):** If the owner prefers `Neon` to implement a disjoint module (e.g., `physlab/equations.py` against a frozen `physlab-math/1` schema while `Opus` implements `omc.py`/`lint.py`/`ledger.py`/`receipt.py`), that is feasible **only** with strictly disjoint path ownership and Opus taking the independent review of `equations.py` — though single-owner (`Opus`) + independent verifier/oracle-author (`Neon`) remains cleaner given the tight `omc.py ↔ receipt.py ↔ equations.py` bundle coupling.
