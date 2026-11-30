# Independent examination of the external PhysLab audit (Gunji)

- **Reviewer:** Gunji (`antigravity` / `gemini-4-neon` / `thought_level=high`), scientific lead.
- **Date:** 2026-11-30.
- **Brief:** `docs/m_next_3/handoff/AUDIT_EXAMINATION_BRIEF.md` (commit `6a2c6717603409d3538dfa520cbb8a65d37a8f6b`).
- **Audited engine:** `physlab/**` frozen at `9e07d060d54be0a7d30ea739d33bb67f275a71e6` (`git diff 9e07d06 HEAD -- physlab benchmarks tests` empty).
- **Evidence examined:** `.physlab_tmp/m3_audit/PhysLab_Audit_Evidence/` (all 8 scripts, all 8 original results, provenance manifests, and synthetic fixtures).
- **Independence:** Written and committed before opening `AUDIT_ASSESSMENT_PRAT.md`. Zero access to `.physlab_tmp/m3_escrow/**`.
- **Verification scope:** All 8 audit probes were read first and independently reproduced under `python -I -B` (with the audit scripts' directory off `sys.path`, scratch output in `.physlab_tmp/m3_audit_work/gunji/`). Because the external audit executed **no native OpenModelica simulations**, I additionally ran **5 targeted live native OMC 1.27.1 + MSL 4.1.0 tests** through `physlab.receipt.run_verified_simulation` on `9e07d06` to establish whether the audit's mocked/synthetic scientific probes reproduce end-to-end.

---

## 1. Executive verdict

**Headline answer:** **None of the 12 findings blocks M-next-3 Phase 1 or requires unfreezing `9e07d06`**, provided **six narrowly scoped pre-freeze mitigations outside `physlab/**`** are applied before freezing `docs/AUTHORING_GUIDE.md`, `scripts/m3/`, and the Track B briefs. However, the audit is **high-signal and technically solid**: **all 12 defect claims and both positive confirmations reproduced verbatim**, and my live native OMC runs **upgraded three mocked/synthetic findings (F-04 aliasing, F-05 equilibrium semantics, and F-07 unvalidated observable units) into confirmed end-to-end `verdict_physical="verified"` acceptances on `9e07d06`**.

- **Blocks:** `0` findings.
- **Correct first (before freezing guide/scripts/briefs):** `6` findings — `F-04` (aliasing: document existing `--min-period` flag), `F-05` (equilibrium semantics: constrain guide + reviewer brief), `F-07` (unvalidated observable units: constrain guide + reviewer brief), and `F-09` / `F-10` / `F-11` (review-binding stale-prompt, contradictory-verdict, and missing-schema gaps: enforce mechanically in a ~25-LOC `scripts/m3/` wrapper before calling `physlab.cli bind-review`, keeping `scripts/m3/` at ~240 ≤ 300 LOC).
- **Disclose (pre-tag for Phase 1 analyst, withhold from authors):** `4` findings — `F-01` (`N-15`, array union-find collapse), `F-03` (`N-16` / Class 5 expressivity, missing trig in parameter expressions), `F-06` (already recorded `N-7`), `F-08` (`N-19`, array remap divergence in `math.json`).
- **Later (Phase 2 / backlog):** `2` findings — `F-02` (`source=` not enforced by `strict_trace`), `F-12` (`tests/r3a_oracles/compare.py` raw-CSV vs receipt coverage — not used by M-next-3's `scripts/m3/grade.py`).
- **Positive confirmations:** `C-01` (47/47 selected offline unit tests pass), `C-02` (independent E3/E4 calculations agree with released R3a oracles to ≤ 8.4e-11 and ≤ 7.1e-13 s).
- **Architectural timing:** **Do not simplify the verification layer or authoring restrictions before Phase 1.** Real simplification opportunities exist (especially eliminating Layer A's duplicate expression/init/graph machinery in favor of Layer B / OMC), but Phase 1's frozen-engine evidence is precisely what should pick the Phase 2A scope.

### Summary matrix

| ID | Audit probe | Claim (short) | Verdict | M-next-3 severity | Immediate action (no engine edit) | Phase 2 engine/test fix |
| --- | --- | --- | --- | --- | --- | --- |
| **F-01** | `probe_architecture` | Component array bridged by 2-port element falsely fails `A-10b` self-short | **confirmed** | **disclose** | Pre-tag `N-15` for analyst (withhold from authors) | Key `lint.py` connection sets on indexed endpoints (drop unindexed `self.parent`) |
| **F-02** | `probe_architecture` | `strict_trace=True` does not require `__multiphysics(source=...)` | **confirmed** | **later** | None (harmless; `review_packet.json` carries full external prompt) | Either enforce `not tr["source"]` or drop `source=` as redundant ceremony |
| **F-03** | `probe_architecture` | Trig calls (e.g. `sin`) rejected in parameter expressions (`A-02`) | **confirmed** | **disclose** | Measure as Class 5 expressivity friction in Phase 1 (withhold workaround) | Add trig/`log10` to `allowlist.toml [meta.expr]` + `registry.py _FUNCS` |
| **F-04** | `probe_aliasing` | High-frequency sinusoidal aliasing passes ledger & 10× refinement (98% heat error) — **reproduced live on OMC** | **confirmed** | **correct first** | Document existing `--min-period` in `docs/AUTHORING_GUIDE.md` §1 & §6; pre-tag `N-16` | Auto-derive `min_period` from periodic sources + bidirectional refinement check |
| **F-05** | `probe_equilibrium_n7` | `equilibrium` mode accepts time-varying driven RC circuit with `der(v)(0)=0, v''(0)≠0` — **reproduced live on OMC** | **confirmed** | **correct first** | Clarify constant-forcing + `der(state)=0` in `docs/AUTHORING_GUIDE.md` §3 & Track B brief; pre-tag `N-17` | Refuse time-varying sources in `equilibrium` mode + short post-init stationarity probe |
| **F-06** | `probe_equilibrium_n7` | 1 ms N-6 episode merge window on 100 s run misses refined-only 500 J pulse | **confirmed** (known `N-7`) | **disclose** | Already pre-tagged `N-7` (v1.3 C-2; withheld from authors) | Per-span merge window + jump guard (`N-7`) |
| **F-07** | `probe_math_surface` | Observable `unit=` unvalidated (Layer A/B) & mislabeling `K`→`Pa` weakens refinement floor 10,000× — **reproduced live on OMC** | **confirmed** | **correct first** | Add SI unit rule to `docs/AUTHORING_GUIDE.md` §4 + Track B brief; pre-tag `N-18` (`grade.py` already enforces exact slot units) | Validate `obs.unit` against SI `[units]` + OMC variable unit; decouple refinement floor from author label |
| **F-08** | `probe_math_surface` | Arrayed `ConstantForce` remap applied by `ledger.py` (`+1`) but missed by `equations.py` (`sign=-1`) | **confirmed** | **disclose** | Pre-tag `N-19` for analyst; avoid arrayed `ConstantForce` in Track B Trap 1 | Expand `remaps` over `_instances()` in `equations.py`, or remove silent `f→f_constant` rewrite |
| **F-09** | `probe_review_binding` | `bind-review` / `attach_review` accepts a review for a different `prompt_sha256` | **confirmed** | **correct first** | Enforce `prompt_sha256` match against `review_packet.json` in `scripts/m3/` bind guard (~25 LOC total for F-09/10/11) | Check `review_packet.json` / `--prompt` hash in `review.py` & `receipt.attach_review` |
| **F-10** | `probe_review_binding` | `attach_review` accepts `verdict="verified"` together with `severity="blocking"` findings | **confirmed** | **correct first** | Enforce verdict/findings consistency in `scripts/m3/` bind guard | Enforce in `receipt.attach_review` (~4 LOC) |
| **F-11** | `probe_review_binding` | `attach_review` accepts review records missing `reviewer` provenance and `findings` | **confirmed** | **correct first** | Enforce full `physlab-review/1` + `evidence_anchor` schema in `scripts/m3/` bind guard | Enforce full schema in `receipt.attach_review` (~6 LOC) |
| **F-12** | `probe_oracle_receipt_coverage` | `tests/r3a_oracles/compare.py` evaluates `case.expr` on raw CSV, missing opposite-sign authored observable in `receipt.answers` | **confirmed** | **later** | None for M-next-3 (`scripts/m3/grade.py` grades `answer.json` directly against `oracle.json`) | Assert `receipt.observables[name]` matches `sim_y` in `tests/r3a_oracles/compare.py` before 2C |
| **C-01** | `run_offline_tests` | 47 selected Python-only tests pass (0 failures/errors/skips) | **confirmed** | — | — | Optionally move `test_load_sha_and_counts` fixture out of repo tree |
| **C-02** | `independent_e3_e4` | Independent E3 (energy-eliminated DOP853) & E4 (5×5 matrix exponential) match released R3a oracles | **confirmed** | — | Strengthens closed M-next-2 E3/E4 spot-check | None |

---

## 2. Finding-by-finding verification

### F-01 — Component-array union-find collapse causes false `A-10b` self-short
- **Claim:** Replacing scalar `HeatCapacitor cap1, cap2` with an equivalent array `HeatCapacitor cap[2]` bridged by `ThermalConductor link` (`cap[1].port`–`link.port_a`, `cap[2].port`–`link.port_b`) is falsely refused by Layer A with `A-10b` (`RF-PORT`: self-short).
- **Verification (`9e07d06`):** **Confirmed.** Reproduced identically via `python -I -B` (`repro_offline.py`: `scalar_control` `ok=True`; `array_equivalent` `refusal="RF-PORT"`, `rule="A-10b"`). In `physlab/lint.py:629, 692`, `rule_ports` strips array indices into `ends = [f"{m.group(1)}.{m.group(3)}"]` and unions `ends[0]` with `ends[1]` in `self.parent`. Consequently `cap[1].port` and `cap[2].port` collapse into one node `cap.port`, falsely placing `link.port_a` and `link.port_b` in the same connection set. (Canonical indexed endpoints `f_eps` are stored in `pm.connections` at `lint.py:694-695`, so `DATUM-REF` at `lint.py:938` and `ledger.py:_groups` are unaffected.) Beyond `A-10b`, the same unindexed `self.parent` also affects `rule_init` (`_alias_key`, `_ideal`), `rule_graph_policies`, `rule_datum` (`no_face_compensation`), and `connected_value_rule` whenever component arrays are used.
- **Severity for M-next-3:** **`disclose`**. Strictly fail-closed (`RF-PORT`); cannot produce Class S. Do **not** add an array-avoidance workaround to `docs/AUTHORING_GUIDE.md` — pre-tag as **`N-15`** for the analyst (withheld from authors, per v1.3 C-2) so Phase 1 cleanly measures whether authors hit array friction.
- **Smallest fix & where:** Engine (`physlab/lint.py`, Phase 2 / owner approval): eliminate the unindexed `self.parent` union-find and key connection-set membership on component-indexed endpoints `c_eps` (`comp[k].port`), iterating `insts(name)` in `A-10b` and downstream rules (~20 LOC).

### F-02 — `strict_trace=True` does not enforce `source=` in `__multiphysics(...)`
- **Claim:** Removing `source="..."` from `__multiphysics(...)` still passes `lint_source(..., strict_trace=True)` (`ok=True`, `source_note=None`), contradicting `lint.py:1049` and `docs/AUTHORING_GUIDE.md:62`.
- **Verification (`9e07d06`):** **Confirmed.** Reproduced identically via `python -I -B`. `physlab/lint.py:1048` checks only `if self.strict and (not tr["present"] or not tr["assumptions"]):`, omitting `not tr["source"]`.
- **Severity for M-next-3:** **`later`**. Zero impact on Verdict 1 or Verdict 2 (`review_packet.json` already hashes and embeds the full external prompt file at `review.py:49`).
- **Smallest fix & where:** Engine (Phase 2 / owner approval): either add `or not tr["source"]` to `physlab/lint.py:1048` (1 line) or remove `source=` from the required trace schema altogether as redundant ceremony (recommended in §4).

### F-03 — Trigonometric functions rejected in parameter expressions
- **Claim:** `parameter Real Q = sin(Modelica.Constants.pi/2);` is rejected by Layer A (`A-02`, `RF-BINDING`: `call 'sin' is not admitted`).
- **Verification (`9e07d06`):** **Confirmed.** Reproduced identically via `python -I -B`. `physlab/allowlist.toml:59` admits only `sqrt`, `exp`, `log`, `abs`, `min`, `max`, `Modelica.Math.log`, `Modelica.Math.exp`. Crucially, `physlab/registry.py:183-188` (`_FUNCS`) also omits trig functions, so admitting them requires both a TOML edit and a Python edit.
- **Severity for M-next-3:** **`disclose`**. Strictly fail-closed; this is a textbook Class 5 expressivity/ergonomics friction item that Phase 1 is explicitly designed to measure rather than pre-patch.
- **Smallest fix & where:** Engine (`physlab/allowlist.toml:59` + `physlab/registry.py:183-188`, Phase 2 / owner approval): add pure-math `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `atan2`, `log10` (and `Modelica.Math.*` aliases) to both tables (~4 LOC).

### F-04 — High-frequency sinusoidal aliasing silently accepted by G-ledger and 10× refinement
- **Claim:** On an admitted sinusoidal resistive load (`SineVoltage + Resistor + Ground + FixedTemperature`, `StopTime=1`), default 500-interval (`base`) vs 5000-interval (`refined`) sampling allows severe aliasing:
  - At `f = 500 Hz`, both ledgers and pointwise refinement (`res.v`, `res.LossPower`) pass with `0.0` deviation even though `base` aliases to a constant; adding `integral(res.LossPower)` / `max(res.v)` observables catches it (`RF-REFINEMENT`).
  - At `f = 2500 Hz` (`base dt = 5T`, `refined dt = 0.5T`), **both** ledgers, pointwise refinement, **and** integral/peak observable refinement pass (`ok=True`), while `integral(res.LossPower) = 0.009967 J` vs exact `0.5 J` (**98.0% error**) and `max(res.v) = 0.09983 V` vs `1.0 V` (**90.0% error**).
- **Verification (`9e07d06`):** **Confirmed — and proven end-to-end under live native OMC 1.27.1.**
  - Offline analytic reproduction matched the audit verbatim.
  - **Live native OMC runs (`repro_native_omc.py` + `check_rc.py` on `9e07d06`):**
    1. `AliasAudit2500` (default grid, all 4 observables including `integral(res.LossPower)` and `max(res.v)`): **`verdict="accepted"`, `verdict_physical="verified"`, `refusal=None`**, emitting `heat = 0.0099667 J` (98.0% error) and `peak_voltage = 0.099833 V` (90.0% error).
    2. `AliasAudit500PW` (`f = 500 Hz`, pointwise observables `voltage` and `power` only): **`verdict="accepted"`, `verdict_physical="verified"`**, even though `base` is flat at `0.00997 W` while `refined` peaks at `0.9548 W`.
    3. `AliasAudit2500` with existing CLI option `min_period = 1/2500`: `heat` immediately becomes exact (`0.5000000000000012 J`), `peak_voltage` becomes `0.99999986 V`, and `RF-REFINEMENT` catches grid-peak quantization on `max(res.v)` (100 vs 1000 samples/cycle).
    4. **Discriminating stateful control (`AliasRC2500` — adding `Capacitor C=1 mF` in series):** **`verdict="refused"`, `refusal="RF-LEDGER-ENERGY"`, `ledger_ok=False`, `ref_ok=False` (`combined_err = 0.0102 J`)**. Because DASSL integrates the capacitor state adaptively while the aliased CSV grid mis-integrates the power fluxes, **G-ledger catches aliasing automatically whenever a non-negligible energy store is present**.
  - **Root causes in frozen code:** (a) `receipt.py:381-386` supports `min_period` (`min_period / 100`) but never inspects periodic source parameters (`f`, `period`) to auto-bound the grid; (b) `ledger.py:465-470` evaluates `refined` only at `base` timestamps `t[i]`, never checking `refined` samples against interpolated `base`; (c) `docs/AUTHORING_GUIDE.md:20` omits `--min-period` completely from the CLI table.
- **Severity for M-next-3:** **`correct first`** (genuine Verdict-1 silent-wrong mechanism on purely algebraic / storage-free periodic circuits, which could trip the v1.3 C-4 Class S stop rule if an author omits `--min-period` on a high-frequency resistive load; mitigated cleanly without unfreezing `9e07d06` because `--min-period` already exists in the frozen CLI).
- **Smallest fix & where:**
  - *Immediate (`correct first`, preserves freeze):* Document `--min-period <T>` in `docs/AUTHORING_GUIDE.md` §1 and §6 (general rule: for any periodic forcing with period $T$, pass `--min-period T` or set `Interval <= T/100`), and pre-tag the missing auto-period + unidirectional refinement check as **`N-16`** for the analyst.
  - *Engine (Phase 2 / owner approval):* Auto-derive `min_period` in `receipt.py` from periodic sources' resolved `f`/`period` via a registry field (~12 LOC) and make `evaluate_refinement` in `ledger.py:463-471` bidirectional (also compare `refined` samples against linearly interpolated `base`, ~8 LOC).

### F-05 — `mode="equilibrium"` accepts a time-varying driven state with instantaneous `der(x)(0) = 0`
- **Claim:** A driven RC circuit (`SineVoltage(f=1, phase=0) + Resistor + Capacitor(v(start=0, fixed=true))`) with no `der(cap.v) = 0` initial equation passes Layer A (`mode="equilibrium"`), `receipt._native_run`'s stationarity check (`|der(cap.v)(0)| <= 1e-7`), G-ledger, and refinement — even though $d^2 v/dt^2(0) = 2\pi \neq 0$ and $v(0.25\text{ s}) = 0.1456\text{ V} \neq 0$.
- **Verification (`9e07d06`):** **Confirmed — and proven end-to-end under live native OMC 1.27.1.**
  - Offline mocked reproduction matched the audit verbatim.
  - **Live native OMC run (`EquilibriumAuditLive` via `run_verified_simulation(..., mode="equilibrium")`):** returned **`verdict="accepted"`, `verdict_physical="verified"`, `refusal=None`, `messages=[]`** with `cap.v(0) = 0.0 V`.
  - **Root causes in frozen code:** (a) `lint.py` in `mode="equilibrium"` does not forbid time-varying sources (`SineVoltage`, `PulseVoltage`, `StepVoltage`, `Sine`, `Pulse`, `Ramp`, `Step`, `TimeTable`) or require `der(state) = 0` in `initial equation`; (b) `receipt.py:153-157` checks only `|der(state)(0)| <= 1e-7` at $t = 0$; (c) both `base` and `refined` run `start = stop = 0.0`, so G-ledger and refinement are tautologically zero.
- **Severity for M-next-3:** **`correct first`**. At least one Phase 1 investigation uses `equilibrium` mode (v1.3 C-5 / proposal §3.2). Without clear guide & review boundaries, misuse of `equilibrium` on a non-autonomous model or with `fixed=true` instead of `der(state)=0` could produce a silent-wrong equilibrium acceptance.
- **Smallest fix & where:**
  - *Immediate (`correct first`, preserves freeze):* Tighten `docs/AUTHORING_GUIDE.md` §3 (`equilibrium` is valid only for constant-forcing / autonomous models — never time-varying sources — and requires `der(state) = 0`, not `fixed=true`), add the same check to the Track B reviewer brief, and pre-tag **`N-17`** for the analyst.
  - *Engine (Phase 2 / owner approval):* Mark time-varying source rows (`time_varying = true`) in `allowlist.toml` and refuse them in `lint.py` when `mode == "equilibrium"` (`RF-SCOPE`); in `receipt.py`, add a short post-init probe interval `[0, dt]` verifying `|x(dt) - x(0)| <= floor` (~15 LOC).

### F-06 — `N-7` refinement event-episode merge window misses a refined-only 500 J pulse on a 100 s run
- **Claim:** On a 100 s run (`rtol=1e-6`), `ledger.py:436` sets `window = min(0.1, max(1e-6, 10*1e-6*100)) = 1 ms`, collapsing a synthetic refined-only 0.5 ms, 1000 V (500 J) pulse near `t=50 s` into the existing `t=50 s` episode so pointwise refinement and both ledgers pass while transferred heat differs by 500 J.
- **Verification (`9e07d06`):** **Confirmed — already recorded as backlog item `N-7`** (`docs/m_next_2/M-NEXT-2_CLOSURE.md` §2 RR-1 & §5; `CONTRACT_v1.2_ADDENDUM.md` N-7; `CONTRACT_v1.3_ADDENDUM.md` C-2). Reproduced identically via `python -I -B`. As the audit itself notes, this supplies two different synthetic trajectories rather than OMC output from one fixed `PulseVoltage` model, and declaring an `integral(res.LossPower)` observable catches the 500 J mismatch via `RF-REFINEMENT`.
- **Severity for M-next-3:** **`disclose`** (already pre-tagged as `N-7` and withheld from authors per v1.3 C-2).
- **Smallest fix & where:** Engine (`physlab/ledger.py:436`, Phase 2 / owner approval): already scoped as `N-7` (per-span merge window + reject merging across non-chatter signal excursions, ~10 LOC).

### F-07 — Observable `unit=` is unvalidated and silently relaxes the `RF-REFINEMENT` floor up to 10,000×
- **Claim:** `Observable(name="T_cap", expr="cap.T", unit="Pa")` and `unit="made_up_unit"` pass Layer A lint without error and emit temperature values labeled `"Pa"` or `"made_up_unit"`. Because `receipt.py:422` feeds author-supplied `unit` strings directly into `evaluate_refinement`'s `[floors]` lookup (`K = 1e-6`, `Pa = 1e-2`), mislabeling a `K` observable as `"Pa"` turns a failing refinement check (`ok=False`) into a passing one (`ok=True`).
- **Verification (`9e07d06`):** **Confirmed — and proven end-to-end under live native OMC 1.27.1.**
  - Offline reproduction matched the audit verbatim (`K` → `ok=False`, `Pa` → `ok=True` on identical data).
  - **Live native OMC run (`AuditUnitLive`):** returned **`verdict="accepted"`, `verdict_physical="verified"`** with `T_cap = 302.48935 Pa`, confirming OMC `--unitChecking` never sees `__multiphysics` annotations.
  - **Scope nuance:** State variables (`rSta`, like `cap.T`) are still independently checked by `evaluate_refinement` under their true `_init.xml` unit (`receipt.py:150-152`), so mislabeling `cap.T` only weakens `observable:T_cap`. However, for **algebraic or derived observables** (`integral(...)`, `max(...)`, voltages, forces), `observable:<name>` is the *only* refinement check on that quantity, so a wrong `unit=` directly weakens its floor by up to 10,000×.
- **Severity for M-next-3:** **`correct first`**. In M-next-3, `scripts/m3/grade.py:47` already rejects any unit mismatch in `answer.json`, so wrong-unit answers cannot pass grading; adding an explicit SI-unit instruction in the guide and an observable-unit check in the Track B reviewer brief prevents refinement-floor weakening without touching `physlab/**`.
- **Smallest fix & where:**
  - *Immediate (`correct first`, preserves freeze):* Note in `docs/AUTHORING_GUIDE.md` §4 that observable `unit=` must be an exact SI unit matching the expression's physical dimension; add observable `unit` vs `math.json` variable-unit verification to the Track B reviewer brief; pre-tag **`N-18`** for the analyst.
  - *Engine (Phase 2 / owner approval):* Require `obs["unit"]` to be an SI entry in `[units]` in `lint.py:rule_outputs` (~4 LOC) and cross-check single-variable observables against `_init.xml` units (or cap author-labeled observable floors) in `receipt.py:422` (~8 LOC).

### F-08 — Array-indexed observable remap divergence between `ledger.py` and `equations.py`
- **Claim:** For `ConstantForce drive[2]` and `Observable(name="F_applied", expr="drive[1].f", unit="N")`, `ledger.evaluate_observables` applies the registry remap `drive[1].f → drive[1].f_constant` (returning `+1.0`), whereas `equations.build_math` keys remaps only on `c.name` (`drive.f`), missing `drive[1].f` and emitting `registry_mapped_expr="drive[1].f"`, `alias_chain` sign `-1`, and `defining_equations=["drive[1].f = -drive[1].f_constant"]` alongside `final_value = 1.0` — an internal sign contradiction in `math.json`.
- **Verification (`9e07d06`):** **Confirmed.** Reproduced identically via `python -I -B`. Verified across `physlab/allowlist.toml` and `physlab/comparator.toml`: `ConstantForce` (`allowlist.toml:661`) is currently the **only** class in the registry with an `observables = {...}` remap. `ledger.py:415-418` iterates `_instances(parsed, env)` while `equations.py:110-111` iterates bare `c.name`.
- **Severity for M-next-3:** **`disclose`**. Very narrow trigger (requires an arrayed `ConstantForce` referencing `.f`). Pre-tag **`N-19`** for the analyst, and do not construct Track B Trap 1 using an arrayed `ConstantForce`.
- **Smallest fix & where:** Engine (`physlab/equations.py:110-111`, Phase 2 / owner approval): either expand `remaps` via `_instances()` (~3 LOC) or — preferably — remove the silent `f → f_constant` rewrite from `allowlist.toml:661` so `ledger.py` and `math.json` always reflect native OMC sign semantics transparently.

### F-09 — `bind-review` / `attach_review` accepts a review bound to a stale/different `prompt_sha256`
- **Claim:** After regenerating `review_packet.json` for `prompt_b` (opposite sign to `prompt_a`), running `python -m physlab.cli bind-review <run_dir> old_review_a.json` exits `0` and marks the receipt `verdict="accepted"`, `verdict_lesson="verified"`.
- **Verification (`9e07d06`):** **Confirmed.** Reproduced via `python -I -B` CLI invocation (`exit=0`, `verdict="accepted"`). `physlab/receipt.py:175-192` checks `model_sha256`, `effective_sha256`, `math_sha256`, and only `bool(got.get("prompt_sha256"))`. `physlab/review.py:70-80` never reads `run_dir/review_packet.json` to verify `prompt_sha256`.
- **Severity for M-next-3:** **`correct first`**. Track B binds reviews across multiple packets and variants; accepting a stale/mismatched `prompt_sha256` silently undermines Verdict 2's hash-binding guarantee.
- **Smallest fix & where:**
  - *Immediate (`correct first`, preserves freeze):* Add a ~25-LOC Track B review-binding wrapper/validator in `scripts/m3/` (e.g., `scripts/m3/bind_check.py`, bringing `scripts/m3/` from 215 to ~240 ≤ 300 LOC) that verifies `review["inputs_sha256"]["prompt_sha256"] == packet["inputs_sha256"]["prompt_sha256"]` (plus F-10 and F-11 below) before calling `physlab.cli bind-review`.
  - *Engine (Phase 2 / owner approval):* Verify `prompt_sha256` against `review_packet.json` (or `--prompt`) in `physlab/review.py:bind_review` and pass `expected_prompt_sha256` into `receipt.attach_review` (~8 LOC).

### F-10 — `attach_review` accepts `verdict="verified"` alongside `severity="blocking"` findings
- **Claim:** A `physlab-review/1` record with `verdict: "verified"` and a `findings` item of `severity: "blocking"` is bound as `verdict="accepted"`, `verdict_lesson="verified"`, violating `review.py:26-27`.
- **Verification (`9e07d06`):** **Confirmed.** Reproduced identically via `python -I -B`. `physlab/receipt.py:175-192` never reads `record.get("findings")`.
- **Severity for M-next-3:** **`correct first`**. In Track B, a malformed reviewer JSON that records a blocking finding while leaving `verdict="verified"` would silently misclassify a caught defect as a miss (distorting catch rate or falsely passing a defective Track A model).
- **Smallest fix & where:**
  - *Immediate (`correct first`, preserves freeze):* Enforce in the same `scripts/m3/` bind validator: `verdict == "verified"` requires zero `blocking`/`major` findings; `verdict == "failed"` requires ≥ 1 `blocking`/`major` finding.
  - *Engine (Phase 2 / owner approval):* Enforce the same invariant in `physlab/receipt.py:attach_review` (~4 LOC).

### F-11 — `attach_review` accepts review records missing `reviewer` provenance and `findings`
- **Claim:** A minimal dict with only `schema`, `origin`, `inputs_sha256`, `verdict` (omitting `reviewer`, `findings`, `wall_s`) binds cleanly as `verdict="accepted"`.
- **Verification (`9e07d06`):** **Confirmed.** Reproduced identically via `python -I -B` (and confirmed control: wrong `model_sha256` properly returns `RF-TOOLCHAIN`). `physlab/receipt.py:180-182` checks only those four keys.
- **Severity for M-next-3:** **`correct first`**. Track B requires reviewer model provenance (v1.3 C-7 / `WORKFLOW.md`) and non-empty `evidence_anchor` on every finding (v1.3 C-10).
- **Smallest fix & where:**
  - *Immediate (`correct first`, preserves freeze):* Enforce required `reviewer` keys (`handle`, `provider_instance_id`, `model`, `configured_options`, `telemetry_status`), `findings` list schema (including non-empty `evidence_anchor`), and numeric `wall_s` in the same `scripts/m3/` bind validator.
  - *Engine (Phase 2 / owner approval):* Enforce full `physlab-review/1` schema in `physlab/receipt.py:attach_review` (~6 LOC).

### F-12 — `tests/r3a_oracles/compare.py` checks raw CSV `case.expr`, not authored `receipt.observables` / `receipt.answers`
- **Claim:** `compare(case, receipt, run_dir)` returns `ok=True, observables_ok=True` when raw CSV `x = +1` matches oracle `+1`, even if the model authored `expr="-x"` and emitted `receipt.answers[0].value = -1.0`.
- **Verification (`9e07d06`):** **Confirmed.** Reproduced identically via `python -I -B`. `tests/r3a_oracles/compare.py:430-452` checks only observable presence and unit string, then evaluates `case["observables"][*]["expr"]` on raw CSV `cols`, never checking `receipt["observables"][name]` (`initial`/`final`/`min`/`max`) or `receipt["answers"]`.
- **Severity for M-next-3:** **`later`**. M-next-3 does **not** use `tests/r3a_oracles/compare.py`; it grades the author's actual reported answers in `answer.json` against sealed `oracle.json` via `scripts/m3/grade.py`, where a sign-flipped answer fails immediately. (For Class X attribution, the analyst inspects `receipt.json` alongside `answer.json` and `analysis_scripts`.)
- **Smallest fix & where:** Test suite (`tests/r3a_oracles/compare.py:493`, Phase 2 / before any Option 2C qualification): verify `receipt["observables"][name]` `{initial, final, min, max}` match `sim_y` within `limit` (~8 LOC).

### Positive audit confirmations (`C-01`, `C-02`)
- **C-01 (`run_offline_tests.py`):** **Confirmed** — 47/47 selected Python-only tests pass (`repro_offline.py` via `python -I -B`). The audit's note that `test_load_sha_and_counts` writes a fixture inside the repo tree is valid hygiene for Phase 2 (`later`).
- **C-02 (`independent_e3_e4.py`):** **Confirmed** — reproduced via `simheat-use\python.exe -I -B` (`repro_e3_e4.py`): E3 (energy-eliminated 2-state DOP853) agrees with `benchmarks/r3a/oracles/values/E3_SlidingRodPCM.json` to ≤ `3.0e-11` across all 8 series and ≤ `7.1e-13 s` on both melting events; E4 (piecewise exact 5×5 matrix exponential, no ODE integrator) agrees with `E4_TransformerRectifier.json` to ≤ `8.4e-11` across all 6 series and ≤ `1.6e-14 s` on all 7 diode switching events. This is a strong third independent confirmation of E3/E4.

---

## 3. Architectural question: simplifying verification and authoring restrictions — what, and when?

### 3.1 What must stay intact (non-negotiable core)
Nothing in the audit weakens the scientific case for PhysLab's core split:
1. **Verdict 1 (physical soundness):** Layer A0 lexical custody + Layer B pinned OMC (`--unitChecking`, closed-world warnings) + data-driven G-ledger (1st/2nd law, mass, momentum, Kirchhoff flows) + 10× numerical refinement. Notably, my live `AliasRC2500` control showed G-ledger catching severe high-frequency aliasing automatically on a stateful circuit.
2. **Verdict 2 (source-intent fidelity):** `physlab-math/1` (extracted-only equations and alias chains, zero LLM algebra attributed to the tool) + independent hash-bound G-review.
3. **Connect-only composition (`A-03`):** Do not relax connect-only casually — it is what makes automatic, whole-model, domain-generic conservation closure possible without symbolic PDE/ODE inference. Any controlled relaxation of `A-03` belongs in Phase 2D (*safe expressivity study*) only if Phase 1 proves expressivity walls dominate.

### 3.2 Where simplification genuinely improves both reliability and ergonomics
Reading the entire 3,224-LOC kernel alongside these 12 findings reveals a clear structural diagnosis: **Layer A (`lint.py`, 1,253 LOC — 39% of the kernel) duplicates parsing, expression evaluation, graph connectivity, and initialization analysis that OpenModelica already performs accurately in Layer B — and that duplication is the direct source of F-01, F-03, F-08, N-8, and N-13.** Five targeted simplifications stand out without weakening what PhysLab verifies:

| Area | Current complexity / friction | Simplification (without weakening verification) | Risk / prerequisite |
| --- | --- | --- | --- |
| **1. Expression & bound evaluation** | Three divergent partial Modelica translators (`lint._py`, `lint.resolved_bounds`, `equations.py` regex) + missing trig (`F-03`, `N-8`, `N-13`) | Unify into one pure-math translator (adding trig/`log10`); make OMC's resolved `_init.xml` / `-output` echo (`B-04`) the single authority for evaluated parameter values and bounds | Low risk; needs Phase 2 regression against mutant battery |
| **2. Layer-A init & connection-set duplication** | `lint.py:rule_init` (~83 LOC of hand-rolled alias/ideal-boundary tracking) + unindexed `self.parent` union-find (`F-01`) | Wave 2 (`allowlist.toml:1232`) already relies on OMC Layer B `W-INIT-UNDER`/`W-INIT-OVER` (`B-07`) as the sole init authority. Extend that to Wave 1 (keeping only `A-05` grammar + `no_der` on singular states like `PhaseChangeBody.H`), and replace `self.parent` everywhere with canonical indexed `_groups(pm.connections)` | Medium; verify every Wave-1 init trap still refuses via `B-07` |
| **3. Silent observable remapping** | `ConstantForce` (`allowlist.toml:661`) silently rewrites `$.f → $.f_constant`, causing `ledger.py` vs `equations.py` divergence (`F-08`) | Delete silent variable-name rewrites; let `math.json` alias chains expose native MSL signs honestly (as R3a already does for `TranslationalEMF`) | Low; update only R1/R2 fixtures that relied on `f` rewrite |
| **4. Authoring ceremony (literals, defaults, `source=`)** | Bare-literal ban (`A-07`), mandatory safe-default modifiers (e.g. `alpha=0`, `offset=0`, `startTime=0`, inert `Lm1` [`N-12`]), and unenforced `source=` (`F-02`) | Distinguish *dangerous MSL defaults* (keep mandatory, e.g. `useHeatPort=true`, `Medium()`, `T0fixed`) from *safe zero/identity defaults* (allow default since `math.json` echoes all resolved values); drop `source=` (redundant with external prompt hash); evaluate relaxing bare-literal ban on non-swept modifiers **only if Phase 1 telemetry shows ceremony dominates** | **Must be evidence-led** — top-level parameters aid `--override` sweeps and G-review visibility |
| **5. Tighten, don't cut, the real Verdict-1/2 gaps** | `F-04` (aliasing), `F-05` (equilibrium), `F-07` (observable units), `F-09`–`F-11` (review binding) | Reinvest LOC saved from (1)–(3) into closing these exact ~55 LOC of genuine safety gaps while holding or **shrinking** the kernel below 3,224 LOC | Zero conflict with simplicity — deleting duplicate Layer-A logic *pays for* real safety fixes |

### 3.3 Should ANY simplification happen before Phase 1?
**No — keep the engine strictly frozen at `9e07d06` for Phase 1.**

1. **Preserves the scientific experiment:** M-next-3 Phase 1 (`M-NEXT-3_PROPOSAL_FOR_APPROVAL.md` §1, v1.3 C-2) exists to *measure* how `9e07d06` performs in genuine investigations — specifically how often authors hit *physics caught* vs *ceremony* vs *expressivity wall* — so Gate M-next-3a decides Phase 2A/2B/2C/2D on evidence. Simplifying authoring restrictions or Layer A *before* Phase 1 destroys that measurement and guesses at friction before running a single scored session.
2. **Pre-freeze mitigations outside `physlab/**` suffice cleanly (Option A — Recommended):**
   - `F-09`, `F-10`, and `F-11` are **100% closed mechanically** for Phase 1 by a ~25-LOC `scripts/m3/` review-binding validator (well inside the 300-LOC cap: 215 + 25 = 240 LOC).
   - `F-04`, `F-05`, and `F-07` are **strongly mitigated** by concise, investigation-neutral guidance in `docs/AUTHORING_GUIDE.md` (documenting `--min-period`, constant-forcing + `der(state)=0` for `equilibrium`, and exact SI `unit=` on observables) plus two checklist items in the Track B reviewer brief — while `scripts/m3/grade.py` and the v1.3 C-4 Class S stop rule remain active hard backstops.
   - `F-01`, `F-03`, `F-06`, and `F-08` are fail-closed or already tagged (`N-7`), so pre-tagging them (`N-15`–`N-19`) for the analyst preserves clean Phase 1 measurement.
3. **Fallback only if the owner wants zero kernel-level F-04/F-05 exposure (Option B — Not recommended by default):** If the owner prefers not to rely on guide discipline against the live-confirmed `F-04`/`F-05` Verdict-1 gaps during Phase 1, the alternative is a **safety-only micro-patch** (~55 LOC closing `F-04`, `F-05`, `F-07`, `F-09`–`F-11` with **zero** authoring-restriction changes), followed by a full 116-test + R2 replay re-qualification and a new frozen engine SHA before pilots. Even under Option B, **no architectural simplification should precede Phase 1**.

---

## 4. Proposed pre-freeze action list (Option A, for debate with Prat)

1. **`docs/AUTHORING_GUIDE.md` (before freeze, ~8 lines added, investigation-neutral):**
   - §1 & §6: Add `--min-period T` to the `simulate` CLI reference and note that any periodic forcing of period $T$ should pass `--min-period T` (or set `Interval <= T/100`) to prevent grid aliasing (`F-04`).
   - §3: Clarify that `equilibrium` mode is valid only for autonomous / constant-forcing models (never time-varying sources) and requires `der(inst.var) = 0` rather than `fixed=true` (`F-05`).
   - §4: State that every observable's `unit=` must be an exact SI unit string matching the expression's physical dimension (`F-07`).
2. **`scripts/m3/` (before freeze, ~25 LOC new validator, total ~240 ≤ 300 LOC):**
   - Add a pre-bind validator invoked for every Track B `bind-review` call enforcing: (a) `review.inputs_sha256.prompt_sha256 == review_packet.inputs_sha256.prompt_sha256` (`F-09`); (b) `verdict == "verified"` has zero `blocking`/`major` findings and `verdict == "failed"` has ≥ 1 (`F-10`); (c) complete `reviewer` provenance, non-empty `evidence_anchor` per finding, and numeric `wall_s` (`F-11`).
3. **Track B reviewer brief (before freeze, 2 checklist bullets):**
   - Check that every observable's declared `unit` matches the OMC variable/equation units in `math.json` (`F-07`).
   - Check that any `equilibrium` run has constant forcing and `der(state) = 0` initialization (`F-05`).
4. **Analyst known-issues table (withheld from authors, per v1.3 C-2):**
   - Add pre-tags `N-15` (`F-01` array `self.parent`), `N-16` (`F-04` auto `min_period` / bidirectional refinement), `N-17` (`F-05` equilibrium time-varying check), `N-18` (`F-07` observable unit validation/floor), `N-19` (`F-08` array remap in `equations.py`), alongside existing `N-7` (`F-06`)–`N-14`.
5. **Phase 2A candidate roadmap (decided at Gate M-next-3a on Phase 1 evidence):**
   - Fund the ~55 LOC of genuine safety closures (`F-04`, `F-05`, `F-07`, `F-09`–`F-11`, `N-7`) by deleting duplicate Layer-A machinery (unified expression/bound translation `N-8` + `F-03`, canonical indexed connection sets `F-01`, OMC-authoritative init `B-07`, dropping silent `ConstantForce` remap `F-08` and redundant `source=` `F-02`), aiming for a **smaller and stronger** kernel.

---

## 5. Debate with Prat on F-04 (owner challenge)

- **Date:** 2026-11-30 (post-`db3e5a0`).
- **Verification run:** Reproduced `.physlab_tmp/m3_audit_work/prat/AliasRCPeak.mo` live on frozen `9e07d06` and tested Prat's `(10*N + 1)` + two-way check offline against `AliasRCPeak` and all 8 transient R3a benchmarks (`E0a`–`E5`, `E5b`) in `.physlab_tmp/m3_audit_work/gunji/debate_f04/prat_proposal_probe.json` (zero edits to `physlab/**`).

### 5.1 Retraction of the `AliasRC2500` storage-protection claim

Both the owner and Prat are right on the physics, and I **retract my §2 claim that storage protects against aliasing**.

- Live reproduction of `AliasRCPeak.mo` on `9e07d06` confirmed Prat's result verbatim: **`verdict="accepted"`, `refusal=None`, `refinement_ok=True`, `E_heat = 1.705e-13 J` vs exact `0.25 J`**, `v_c = 0.7071066 V`.
- Why my `AliasRC2500` control failed to warn me: it started from $v_C(0) = 0$ (not periodic steady state), so its transient + non-stationary sample phase exposed a ledger residual. In `AliasRCPeak` ($\omega RC = 1$, $v_C(t) = \frac{1}{\sqrt{2}}\cos(\omega t)$), every grid sample lands where $\dot{E}_C = 0$ ($i(t_k) = 0$, $v_C(u_m) = \frac{(-1)^m}{\sqrt{2}}$), making $\Delta E_C \equiv 0$ and $P(t_k) \equiv 0$. G-ledger is satisfied identically on both grids, while one-way refinement only samples `refined` at even indices $m = 10k$ where $v_C = +\frac{1}{\sqrt{2}}$ (even though odd refined samples jump to $-\frac{1}{\sqrt{2}}$, giving a `100%` two-way deviation!). And at $f = 5000\text{ Hz}$, `10*N` collapses *all* refined samples to $+\frac{1}{\sqrt{2}}$ too — proving that **both** incommensurability (`10*N + 1`) and a two-way check are necessary.

### 5.2 Critique of Prat's proposal (the 5 questions)

#### Q1. Tolerance (`1%` of range) and range vs local scale — plus one hidden `10*N + 1` bug

1. **Exact resolution math (minor correction to Prat's $n \ge 11$):**
   For a sinusoid $A\sin(\omega t)$ with peak-to-peak **range** $R = 2A$, the midpoint linear-interpolation error on $n$ base samples/period is $A(1 - \cos(\pi/n)) \approx \frac{\pi^2}{4 n^2} R$. Setting this $\le 0.01\,R$ requires **$n \ge 15.7$ ($\ge 16$) base samples/period** (not 11; $n \approx 11$ corresponds to `1%` of *amplitude* $A$, i.e. **`2%` of range**). For a smooth exponential $e^{-t/\tau}$, $\frac{1}{8}(h/\tau)^2 \le 0.01$ requires $\tau \ge 3.5\,\Delta t_{\text{base}}$ ($T/\tau \le 140$ at default $N = 500$).
   - Across all 8 transient R3a benchmarks (`E0a`–`E5`, `E5b`), measured worst-case two-way error is **`0.007%`–`0.077%` of range** (`E2_SwitchedCapShare` worst at `7.68e-4`), over **13× below `1%`**.
   - **Tolerance choice:** Use `floor + tol_2way * range` (keeping the `[floors]` absolute floor so constant/near-zero signals cannot trip on solver noise). `1%` of range (`0.01`) is well-positioned; relax to `2%` (`0.02`) only if the 95-model R2 replay shows a legitimately resolved stiff model sitting in `[1%, 2%]` (genuine aliasing gives $O(10\%\text{–}100\%)$ disagreement, so either `1%` or `2%` catches it with huge margin).
2. **Global range vs local scale:**
   - **Use global signal range `max(range_x, range_y)` (plus unit floor), NOT pointwise local scale `|y(t)|`.** Pointwise scale blows up near zero crossings and fails catastrophically on offset signals like temperature ($300 \pm 0.1\text{ K}$, where $|T| = 300\text{ K}$ would be $3000\times$ too loose and hide $100\%$ aliasing).
   - Disclosed limitation of global range: a large DC transient (e.g., $0 \to 10\text{ V}$) can mask an unresolved high-frequency ripple of amplitude $< 0.5\%$ of the DC step ($< 0.05\text{ V}$) on that state. (Per-span range helps after an event separates transient from steady state, though not inside one smooth span.)
3. **CRITICAL CATCH — `10*N + 1` silently breaks the EXISTING `5e-5` one-way check under linear interpolation!**
   - Under `10*N`, every base sample $t_i$ coincided with $u_{10i}$ (`u[j] == t[i]` in `ledger.py:469`), so the one-way `5e-5` check had **zero** linear-interpolation error from `refined`.
   - Under `10*N + 1`, **no interior base point lands on a refined point**. Linear interpolation of `refined` ($\Delta u \approx \Delta t / 10$) injects error $\frac{1}{8}|y''|(\Delta u)^2 \approx \frac{1}{100} \cdot e_{\text{2way}}$. Forcing that $\le 5\times 10^{-5}\,R$ **secretly tightens the base grid requirement to $e_{\text{2way}} \le 0.5\%\,R$ ($n \ge 22.2$ samples/period, $\tau \ge 5\,\Delta t_{\text{base}}$)** — *twice as tight as Prat's `1%` two-way check*!
   - Indeed, in my R3a `10*N + 1` test, `E0b_RLDecay` jumped to **66.1% of its `5e-5` one-way limit** (`3.37e-5`) purely from linear interpolation off-grid, and any valid 25 Hz sine wave on `[0, 1]` ($n = 20$ samples/cycle) will pass the `1%` two-way check (`0.62%`) yet **falsely fail the `5e-5` one-way check** (`6.2e-5 > 5e-5`)!
   - **Small fix (~4 LOC inside `ledger.py`):** In the **one-way (`5e-5`)** refined-at-base lookup only, use **3-point quadratic (or 4-point cubic) Lagrange interpolation** within the same smooth span `[left, right)` (falling back to linear when span length $< 3$). Even quadratic cuts refined interpolation error at $n = 16$ from $9.6\times 10^{-5}$ to $\sim 4\times 10^{-6} \ll 5\times 10^{-5}$, cleanly decoupling solver convergence (`5e-5`) from base resolution adequacy (`1%`).

#### Q2. Spans around events and chattering (N-6 and N-7)

1. **Strict per-span overlap:** Mirror `ledger.py:466` symmetrically — evaluate `base` at `u[j]` only for `left < j < right - 1` satisfying `t[lo] <= u[j] <= t[hi - 1]`. Never extrapolate across a shifted event boundary.
2. **Duplicate-timestamp guard:** Because N-6 can leave merged duplicate times inside `[lo, hi)`, guard `dt = t[i] - t[i - 1]` against `dt <= 0` (returning `x[i]`) so `bisect_left` can never divide by zero.
3. **N-6 chatter tails and bonus N-7 catch:** Do **not** blindly exempt N-6 merged chatter intervals `[first_i, last_i]` unless empirically forced to! Test `test_n6_e4_in_bound_goff_verifies` first with **no** chatter-tail exclusion: real diode chatter hovers near `V_knee` with tiny voltage/current excursion (`<< 1%` of range). If E4 at `G_off = 5e-6` passes cleanly without exclusion, then the two-way check **automatically closes the audit's N-7 refined-only 500 J pulse witness as a free side benefit**! Only if a legitimate chatter witness trips `1%` inside a merged episode should refined points in `[x[first_i], x[last_i]]` be exempted (and even then, only for multi-event merged episodes, never single events).

#### Q3. Undersampling modes this still misses

Four narrow modes remain mathematically possible (the first is the most practically relevant for M-next-3):
1. **Unchecked algebraic signals in `refined/*_res.csv`:** `receipt.py:150-152, 419-424` passes only **`rSta` states + declared `observable:<name>`** into `evaluate_refinement`. If a model has zero states (or slow thermal inertia) and declares only a slow/cumulative observable — e.g. `AliasAudit` at `f = 500 Hz, phase = pi/4` with *only* `E_heat = integral(res.LossPower)` (where $\sin^2(\pi/4) = 0.5$ matches the true average, so `E_heat_base` and `E_heat_ref` agree to `0.016%`!) — or if an author reads an undeclared algebraic column (`res.LossPower`, `src.i`) directly from `refined/*_res.csv` when `f = 2500.5 Hz` aliases `10*N + 1`, `evaluate_refinement` never inspects that column. (Worth checking in Phase 2 whether connector flow / `LossPower` columns should also enter the two-way check.)
2. **Exact simultaneous stroboscopy at $f T \in \frac{1}{2} N(10N+1)\mathbb{Z}$:** Since $\gcd(N, 10N+1) = 1$, for $N = 500$ this requires $f T = 1{,}250{,}250 \cdot k$ (e.g., $1.25\text{ MHz}$ on $1\text{ s}$, or $1250.25\text{ Hz}$ on $1000\text{ s}$). Measure-zero in practice compared to `10*N`.
3. **DC-step / transient masking of small HF ripple ($< 0.5\%$ of global range):** As noted in Q1; caught by G-ledger if the ripple carries non-negligible dissipation, or by two-way if the AC quantity is declared as an observable.
4. **Event-free smooth features narrower than $\Delta u = T / (10N+1)$:** Invisible to any uniform grid comparison (admitted MSL `Pulse`/`Step` sources emit OMC time events, so this requires an extreme high-Q smooth resonance).

#### Q4. Is per-span $\int x^2 dt$ cheaper or more principled?

**No — per-span $\int x^2 dt$ is strictly weaker and fails a trivial counterexample.**
- Consider `AliasRCPeak` shifted to sample at $v_C(t_k) \equiv v_{C,\text{rms}} = \frac{1}{2}$ ($\theta = \pi/4$), or `AliasAudit` at `f = 500 Hz, phase = pi/4` ($v(t_k) \equiv 1/\sqrt{2}$): on `base`, $\int_0^1 v_{\text{base}}^2 dt = 0.500000$, which equals $\int_0^1 v_{\text{ref}}^2 dt = 0.500000$ **identically**! An $L_2$-norm comparison cannot tell a constant signal sitting at its RMS value from a completely aliased oscillation, whereas Prat's pointwise two-way $L_\infty$ check catches it by **100% of range**.
- Registry-driven auto-`min_period` is complementary for *forced* periodic sources (good Phase 2A convenience), but misses **natural/autonomous oscillations** (high-frequency LC ringdown, stiff oscillators). Prat's `(10*N + 1) + two-way` is the right generic, domain-independent numerical safeguard.

#### Q5. Pre-Phase-1 response: agree on the narrow engine micro-patch?

**Yes — I change my recommendation from docs-only to endorsing Prat's narrowly scoped F-04 engine micro-patch before Phase 1, subject to owner approval and prototype requalification.**

- **Why:** With storage-containing aliasing (`AliasRCPeak`) proven live, `--min-period` is an opt-in user hint rather than a Verdict-1 safeguard, and under v1.3 C-4 any Class S acceptance halts Phase 1. Crucially, fixing F-04 via `(10*N + 1) + two-way` + higher-order one-way interpolation (~12–15 LOC in `receipt.py` and `ledger.py`, zero changes to `allowlist.toml` or Layer-A authoring restrictions) **preserves the Phase 1 frozen-engine measurement of authorability, friction, and expressivity**, while closing a real numerical soundness hole the owner wants closed.
- **Keep scope tight:** Do **not** bundle any Layer-A simplification or authoring-rule changes into this pre-Phase-1 patch. Leave `F-05` (`equilibrium` time-varying source) mitigated by the guide + Track B review unless the owner explicitly wants it bundled too (unlike F-04, F-05 cannot happen accidentally on a normal transient model).
- **Required prototype requalification before owner approval:**
  1. **116/116 unit tests** pass (specifically checking `test_n6_e4_in_bound_goff_verifies` with no chatter-tail exclusion first).
  2. **100/100 R2 archive replay** matches (`95/95` verified models remain `verified`), reporting the empirical max two-way error across all 95 models to confirm `1%` vs `2%` headroom.
  3. **Aliasing witnesses:** `AliasAudit2500`, `AliasAudit500PW`, `AliasAudit` at `f = 5000 Hz`, `AliasRCPeak` (at `2500 Hz` and `5000 Hz`), and `AliasRCStrobe` all refuse with `RF-REFINEMENT` at default grid and pass with exact `E_heat` under `--min-period`.
  4. **Resolution-margin control:** a valid `25 Hz` sine over `1 s` ($n = 20$ base samples/cycle) passes **both** the `1%` two-way check and the `5e-5` one-way check (verifying that `10*N + 1` with quadratic/cubic one-way interpolation does not falsely refuse well-resolved signals in $n \in [16, 22]$).
  5. Record the new frozen engine SHA and kernel LOC delta in an additive note once owner-approved.

---

## 6. Code review of N-16 v2

- **Reviewer:** Gunji (`antigravity` / `gemini-4-neon` / `thought_level=high`), non-author cross-model review.
- **Reviewed artifacts:** `docs/m_next_3/audit/N16_ENGINE_FIX_PROPOSAL.md` and `docs/m_next_3/audit/witnesses/n16_v2.diff` (commit `7d15cdea50b9a34dc8246757b319e13071fe41d2`), plus live prototype worktree `C:\Users\samee\pw` (unmodified by reviewer; independent verification output saved in `.physlab_tmp/m3_audit_work/gunji/review_n16_v2/review_n16_v2_results.json`).
- **Verdict: `APPROVE with changes`** (2 small required bug fixes in `physlab/ledger.py`, 2 optional cleanups in `physlab/receipt.py`, plus main-checkout full-suite & R2-replay gate before re-freeze; net kernel impact stays **≤ +15 LOC**, `3,239` LOC).

### 6.1 Verdict on Prat's two design changes

1. **Incommensurate base (`N + 1`) with refined kept at `10·N`:** **Approved.** Keeping `refined = 10·N` preserves round sample times in `refined/*_res.csv` (preventing breakage of `test_b2_closed_gas` and M-next-3 authors' CSV post-processing). Number-theoretically, $\gcd(N + 1, 10N) = \gcd(N + 1, 10) \in \{1, 2, 5, 10\}$, so $\operatorname{lcm}(N + 1, 10N) \ge N(N + 1) \ge 250{,}500$ for all $N \ge 500$ (and $\gcd(501, 5000) = 1$, $\operatorname{lcm} = 2{,}505{,}000$ at default $N = 500$). Independently verified live in `C:\Users\samee\pw`: `AliasRig` (`5000 Hz`), `AliasRCPeak` (`2500 Hz`), `AliasRCPeak` (`5000 Hz` override), and `AliasRCStrobe` are all refused (`RF-REFINEMENT` / `RF-LEDGER-ENERGY`), while `Ctrl25Hz` (`n = 20`) and `AliasRCPeak --stop-time 0.02 --min-period 4e-4` both pass with exact `E_heat` (`0.5000000000000001 J` and `0.00499999999418 J`).
2. **`RESOLUTION_RTOL = 2e-2` (2% of range):** **Approved.** `SmokeTwoWaySources` hitting `1.4%` on fast pulse-edge transients in `xf.i2` justifies moving from `1%` to `2%`. `2%` of range corresponds to $n \ge 11.1$ base samples/period for a sinusoid (`Ctrl25Hz` at $n = 20$ sits at `0.61%`, `>3×` margin), while genuine aliasing produces `50%`–`100%` disagreement.

### 6.2 Required changes (must apply before landing in `physlab/`)

1. **Bug — per-signal `results[name]["ok"]` ignores `coarse <= coarse_limit` (`physlab/ledger.py:486-489`):**
   - Currently line 487 sets `ok=error <= limit` inside `results[name]` while line 489 gates overall `ok &= error <= limit and coarse <= coarse_limit`.
   - **Reproduced directly:** on the audit's N-7 500 J refined-only pulse witness (`n7_pulse_check`), `evaluate_refinement` returns top-level `ok=False, refusal="RF-REFINEMENT"` (`resolution_dev=1000.0 > 20.01`), **yet `signals["res.v"]["ok"]` is `True`**! Any diagnostic inspecting `signals[*]["ok"]` to identify which signal failed an `RF-REFINEMENT` refusal is misled.
   - **Exact fix (`physlab/ledger.py:486-489`):**
     ```python
     limit, coarse_limit = floor + REFINEMENT_RTOL * scale, floor + RESOLUTION_RTOL * scale
     sig_ok = error <= limit and coarse <= coarse_limit
     results[name] = dict(max_abs_dev=error, rel_dev=error / max(scale, floor), limit=limit, ok=sig_ok,
                          resolution_dev=coarse, resolution_limit=coarse_limit)
     ok &= sig_ok
     ```

2. **Bug — `_at` `ZeroDivisionError` fallback returns zero-order hold `ys[j]` instead of linear bracket (`physlab/ledger.py:441-442`):**
   - When an N-6 merged span contains repeated timestamps (e.g. `ts = [0.0, 0.0, 0.25, 0.50]` or a merged interior chatter pair `[..., t_e, t_e, t_next]`), an `order=2` 3-point stencil can include both duplicate timestamps even though `ts[j - 1] < x < ts[j]` strictly. The Lagrange denominator then raises `ZeroDivisionError`, and `return ys[j]` snaps to the right endpoint — injecting $O(\Delta u)$ error (`~100×` larger than `REFINEMENT_RTOL = 5e-5`)!
   - **Reproduced directly:** on the linear ramp `ts = [0.0, 0.0, 0.25, 0.50]`, `ys = [0.0, 0.0, 25.0, 50.0]`, `_at(ts, ys, 0.125, 0, 4, order=2)` returns **`25.0`** instead of exact **`12.5`** (a `100%` error on a straight line!).
   - **Exact fix (`physlab/ledger.py:441-442`):** fall back to exact linear interpolation on the strictly positive bracket `(j - 1, j)` before falling back to `ys[j]`:
     ```python
     except ZeroDivisionError:  # repeated sample times inside a span: fall back to linear bracket
         return ys[j - 1] + (ys[j] - ys[j - 1]) * (x - ts[j - 1]) / (ts[j] - ts[j - 1]) if j > lo and ts[j] > ts[j - 1] else ys[j]
     ```

### 6.3 Other review checks & optional cleanups

- **Short spans and `order=2` point selection (`_at`, `ledger.py:432-440`):** Verified on spans of length 1, 2, and 3 (`short_len1 = 42.0`, `short_len2 = 3.0`, `short_len3 = 0.5625` exact on $x^2$). Because callers guarantee `ts[lo] <= x <= ts[hi - 1]` and exact hits return early at line 435–436, `lo < j < hi` holds whenever line 437 runs; for `hi - lo > 2`, `k = min(max(j - 2, lo), hi - 3)` always produces a valid in-bounds 3-point bracketing stencil `(k, k+1, k+2)` inside `[lo, hi)` with no extrapolation.
- **Quadratic convergence check:** Verified live on `Ctrl25Hz`: `observable:v_r` achieves `rel_dev = 9.92e-7` (`50×` below `5e-5`), confirming quadratic interpolation cleanly eliminates the `10*N` off-grid linear interpolation artifact.
- **Bonus N-7 closure:** Independently confirmed that `n16_v2` catches the external audit's N-7 500 J refined-only pulse witness (`res.v`: `resolution_dev = 1000.0 > 20.01`, `RF-REFINEMENT`).
- **Equilibrium path (`receipt.py:394`) and dead variable (`receipt.py:387`) — optional cleanups (0 net LOC, recovers -1 LOC to `3,239`):**
  - Verified live on `E1_WheatstoneBridge` in `mode="equilibrium"`: passes with exact answers, `base.intervals = 2`, `refined.intervals = 10`, `interval = 0.0`, `max_step = 0.0` (safe because `start == stop == 0.0` sets `stepSize = 0.0`).
  - *Optional cleanup 1:* Delete now-unused `step = duration / count` at `physlab/receipt.py:387` (`-1` LOC).
  - *Optional cleanup 2:* Use `count + bool(duration)` at `physlab/receipt.py:394` so `equilibrium` (`duration == 0`) stays bit-identical (`base.intervals = 1`, `refined.intervals = 10`) to `9e07d06`.
- **Section 4 residual blind spots (`N16_ENGINE_FIX_PROPOSAL.md` §4):** Accurate and complete. One minor wording clarification: bullet 2's *"below 2% of a signal's range"* corresponds to peak-to-peak ripple `< 2%` (i.e. sinusoid *amplitude* `< 1%` of range).
- **Sufficiency of prototype replay & suite evidence:** Verified `tests/test_m2_foundations.py:42` (`R2 = ROOT / ".physlab_tmp/r2_runs/submissions/R-mo"`), confirming the 7 worktree failures are strictly an absent-corpus environment issue. The prototype evidence is **sufficient to seek owner approval to apply the revised diff to `main`**, subject to completing the **main-checkout freeze gate** before recording the new frozen SHA:
  1. Full test suite in main (**all 116+ tests including `test_m2_foundations` passing**), plus regression tests for `AliasRig`, `AliasRCPeak`, `Ctrl25Hz`, `_at` duplicate-time linear fallback, and `signals[name]["ok"] == False` on pure resolution failure.
  2. Full 100-model R2 replay in main **on the final committed code at `2%`** (0 verdict changes, 100/100 identical answers).
