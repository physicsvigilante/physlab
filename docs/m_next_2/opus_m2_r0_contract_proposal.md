# M-next-2 Contract: Opus Blind First Proposal (Round 0)

- **Participant:** `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`), lead and participant. This is a participant position, not a ruling.
- **Inputs:**
  - packet rev 10 (owner decisions OD-8/12/13/14, OD-10 deferred, and the new G-eq requirement);
  - `docs/m_next_1/M-NEXT-1_REPORT.md` §2;
  - shared pre-contract evidence `.physlab_tmp/m_next_2/probe_native/NATIVE_MATH_PROBE.md`.
- **Written before seeing Neon's proposal.**

---

## 0. Headline

1. **G-eq becomes a math bundle, not a renderer.** OMC 1.27.1 natively emits the authoritative declarative DAE via `dumpXMLDAE(translationLevel="flat", addMathMLCode=true)`. That output already carries alias-eliminated equations (text + MathML), variables with comments, units, quantities, min/max, start values, `fixed`, bindings, signed aliases and asserts.
   - PhysLab should ship that native file **verbatim** as the authority.
   - Alongside it goes a **thin, lossless JSON index** (`math.json`) that adds only what OMC lacks:
     - evaluated parameter values;
     - initial-condition summary;
     - declared observables resolved through the signed alias chain;
     - connection sets;
     - the verification facts already computed by the receipt.
   - Every item carries a **provenance tag**. **No presentation layer, no views, no LaTeX, no law cards** in the kernel. The LLM selects, reorganizes, explains and derives.
   - This replaces the M-next-1 "View 1/2/3 renderer" (≈ 240–280 LOC) with ≈ 90–130 LOC. It is the simplest design that meets the owner's requirement.
2. **Extracted versus derived is enforced by construction.**
   - PhysLab emits only `extracted` items (native OMC) and `verified` items (physlab-computed checks with stated tolerances). It never emits derived relationships.
   - A tiny optional tool lets an LLM *numerically test* a relationship it derived against the verified run: `physlab check-relation`, reusing `eval_expr` + CSV.
   - The result is labelled `llm-derived, numerically-consistent-on-run` or `…-inconsistent`, **never "proved"**.
3. **G-review is a record format plus a receipt binding, not an LLM client.**
   - PhysLab writes a review packet (prompt, math bundle, assumptions) and accepts a structured review record. The record's hash and verdict set `verdict_lesson`; the existing `lesson_fidelity` hook is reused.
   - The host (T3 delegation) runs the independent reviewer, so no provider API code goes into physlab.
4. **Two slices, one implementation owner each, gated by regression.**
   - **Slice A (foundations):** Opus implements. Neon reviews and writes independent witnesses.
   - **Slice B (R3a):** starts only after Gate A passes. Neon writes the independent analytic oracles and trap tests *before* Opus implements the rows and ledger support.

## 1. Slice A — Foundations (implementation owner: Opus)

| ID | Change | Contract clauses |
| --- | --- | --- |
| A0 | **P0 false-refusal fixes** | `eval_expr` is keyword-safe for any `keyword.iskeyword` identifier (e.g. `lambda`). `--allow-pack` loads the admitted pack in `check`, `simulate` and `equilibrium`. A UTF-8 BOM is accepted, then stripped before tokenizing. The unit vocabulary covers composite SI strings (e.g. `W/(m2.K)`). The `unit=`/`displayUnit=` attribute is admitted on top-level `parameter` declarations; its value must equal the SI-type unit, or A-12b checks it. |
| A1 | **Compile-once runner** (`omc.py`) | One OMC launch per effective source: `checkModel` + `instantiateModel` + **`dumpXMLDAE(flat)`** + `buildModel`. The cache bundle contains `.exe`, `_init.xml`, `_info.json`, `flat.mo`, `dae_flat.xml` and `*_Jac*.bin`. The cache key covers effective-source SHA, class, ordered pack SHAs, OMC SHA, MSL tree SHA, compile-flag signature and cache-schema version. Publish is atomic. Refinement uses a patched `_init.xml` copy (`DefaultExperiment` stepSize/tolerance/start/stop) passed with `-f`, plus `-maxStepSize`. Perturbations use `-override` only when `isValueChangeable="true"`. **Fail closed:** `isValueChangeable="false"`, or a log matching `It is not possible to override` / `not found` / `ignored`, is `RF-TOOLCHAIN` unless the cold-rebuild fallback runs. Per-parameter read-back assertions are kept. Zero-value overrides go to cold rebuild. No Layer-B relaunch for changeable-only perturbations; `B-04` resolved bounds are checked from the `-output` echo. |
| A2 | **Ledger role/connector dispatch** (`ledger.py`) | Replace the 17 `rid` branches with generic dispatch driven by declarative `[class.ledger]` role/fields plus per-connector power definitions in `allowlist.toml`. **Witness:** identical ledger numbers (≤ 1e-12 relative) on all R1 benchmarks and the 64 passing R2 R-mo models before vs after. An unknown role refuses (`RF-LEDGER-*`). |
| A3 | **OD-8 manifest slimming** | `graph` and SI `Param` entries are auto-derived into the receipt. Kept and author-written: `source`, `assumptions`, `observables` (each with a mandatory `convention` string), `instances` tags, and `Param` entries **only** for values converted from non-SI prompt units (A-12b applies to those). New hard rules: `A-10b` self-shorted two-port (`RF-PORT`) and observable-instance existence (`RF-TRACE`). New warning: `A-06d` unused parameter, counting experiment annotation references. `T ≥ 150 K` bound rows on temperature starts. Mutant expectations are updated: M3-5 becomes `{RF-INIT, RF-PORT}`; M6-2 becomes `RF-PORT`; M6-4 becomes `RF-TRACE`; M4-6 is waived; M6-1 is moved to the Verdict-2 battery. |
| A4 | Pack bound defaults; Tier C → `comparator.toml` (option E1); StopTime lint (`experiment(StopTime=…)` required in simulate mode and consistent with the requested horizon) | as M-NEXT-1 §2 |
| A5 | **Math bundle (G-eq)** (`physlab/math.py`, ≈ 90–130 LOC) | See §2. |
| A6 | **G-review binding** (≈ 30–50 LOC in the receipt/CLI; the reviewer runs outside physlab) | See §3. |
| A7 | `physlab explain <Class>` → **JSON** of the allowlist row: mandatory/optional parameters, port connectors, flow-sign convention, ledger role, traps | Machine-readable, no prose rendering. About 20 LOC. |

**Gate A (regression before Slice B).** All of the following must pass:
- (i) every R1 test, updated only where a contract clause changes an expectation, each such change listed;
- (ii) the mutant battery: 41/42 deterministic plus the 3 new rules; M6-1 is caught by the Verdict-2 witness (a G-review record over the math bundle flags it, or it is human-verified);
- (iii) compile-once bit-identity witnesses on at least 6 models: max |Δ| = 0.0 for base, refined, perturbation, event-shift, equilibrium and stop-time cases;
- (iv) R2 archive replay, Track 1 and non-qualifying: all 64 passing R2 R-mo models remain accepted with identical observables (≤ 1e-12 relative), and the F3/rev att2 model's math bundle shows `drive.flange.f = −donor.f`;
- (v) the false-positive corpus: 0 hard refusals on the 66 archived models plus the 10 valid controls;
- (vi) the LOC report;
- (vii) Neon's exact-commit review: APPROVE.

## 2. Math bundle contract (`physlab-math/1`)

**Files.** These are written next to `receipt.json` for every accepted *and* refused-after-compile run:
1. `dae_flat.xml`: the native OMC `dumpXMLDAE(translationLevel="flat", addMathMLCode=true, addSolvingInfo=false)` output, **byte-for-byte**. **Authoritative.**
2. `math.json`: a lossless index. On any disagreement, `dae_flat.xml` wins, and a disagreement is a physlab bug.

**`math.json` top-level keys**, each item tagged `"prov": <tag>`:

| Key | Content | `prov` |
| --- | --- | --- |
| `model` | class, effective-source SHA, toolchain pins, `dae_flat.xml` SHA | `physlab.receipt` |
| `equations[]` | `{id, text, kind: "equation"/"assert"/"algorithm", vars[]}`. The text is OMC's Modelica-syntax string verbatim; `vars` is parsed from the MathML `ci` elements. | `omc.dae.flat` |
| `initial[]` | initial equations; `fixed=true` starts as `{var, value, unit}` | `omc.info.initial` / `omc.dae.flat` |
| `variables[]` | `{name, role: "unknown"/"state"/"parameter"/"constant"/"alias", type, unit, quantity, comment, min, max, nominal, start, fixed, binding (symbolic), value (evaluated, from `_init.xml` or the base-run `-output` echo), alias_of, alias_sign}` | `omc.dae.flat`; `value` is tagged `omc.init` |
| `states[]` | names selected as states by the backend | `omc.info` |
| `constraints[]` | asserts (verbatim condition and message) plus `min`/`max` attributes | `omc.dae.flat` |
| `connections[]` | connection sets (potential groups) and flow-sum memberships, from the physlab parser that already exists | `physlab.parse` |
| `conventions[]` | per connector type: flow variable, positive direction ("into component"), and potential, from registry data | `physlab.registry` |
| `observables[]` | `{name, unit, convention (author text), expr, resolved: [{ref, alias_chain with signs, defining equation ids}]}` | `physlab.observable` (author-declared) over `omc.dae.flat` |
| `verified[]` | receipt facts: ledger closures per family with residual and tolerance, refinement result, mode (simulate/equilibrium), uniqueness disclaimer | `physlab.verified` |
| `notes` | fixed text: "Items tagged omc.* are extracted from OpenModelica 1.27.1; physlab.verified are numerical checks with stated tolerances; nothing here is LLM-derived. Any LLM-derived relation must be labelled as such and cite equation/variable ids." | — |

**Derived-relation check (optional; Opus recommends including it, ≈ 35–45 LOC).** The command is `physlab check-relation <run_dir> "<lhs> = <rhs>" [--rtol]`. It evaluates the relation over the verified base and refined trajectories plus parameters, using the existing restricted `eval_expr`. It returns `{max_abs_residual, scale, consistent: bool, prov: "llm-derived", status: "numerically-consistent-on-run" | "inconsistent"}`.
- It never returns "proved".
- It cannot change a verdict.
- Rationale: it gives LLM derivations, such as an effective spring constant, a terminal velocity or an energy partition, a cheap grounding step, and it makes the extracted/derived boundary operational.

**Explicitly out of scope:** symbolic manipulation (SymPy), presentation views, LaTeX, textbook law cards, View 2 as a product feature (the causal `*_info.json` stays in the bundle directory for whoever wants it).

## 3. G-review contract (OD-9)

- `physlab review-packet <run_dir>` writes `review_packet.json` containing the prompt or source text (supplied by the caller), `math.json`, the `dae_flat.xml` SHA, the author `assumptions`, and the receipt verdict.
- The reviewer, an **independent** host session that is a different model or a brief-only fresh session, returns `review.json`: `{packet_sha, reviewer: {provider, model, options}, verdict: "pass"/"fail", findings[{item_ids, issue}], elapsed_s}`.
- `physlab bind-review <run_dir> review.json` validates the `packet_sha`, sets `verdict_lesson`, and records the review hash in the receipt. `verdict = "accepted"` requires Verdict 1 **and** a bound `pass` review when the profile demands it (`--require-review`).
- False refusals are tracked by the qualification harness, not the kernel. The kernel stays deterministic, because the review record is an input.

## 4. Slice B — R3a (starts after Gate A; independent-witness structure)

- **Order:**
  1. **Neon first**, without seeing implementation: writes `benchmarks/r3a/*.mo` analytic-oracle fixtures and trap tests from MSL source and physics.
  2. **Then Opus** implements the allowlist rows, the `Pin` connector power definition (`v·i`), and EMF cross-domain power, through Slice A's role dispatch. **Witness target: zero ledger Python edits.** Any edit needed is reported as a finding against the R0 "zero Python for scalar domains" hypothesis.
- **Rows:** `Electrical.Analog.Basic.{Ground, Resistor, Capacitor, Inductor, TranslationalEMF}`, `Sources.{ConstantVoltage, ConstantCurrent, StepVoltage, SineVoltage, PulseVoltage}`, `Ideal.{IdealClosingSwitch, IdealOpeningSwitch, IdealDiode}`, `Blocks.Sources.BooleanStep`; `Transformer` is optional.
- **Excluded:** `VariableCapacitor`, `VariableInductor`, external-table classes.
- **Contract clauses:**
  - mandatory `Ground` datum (a new `DATUM-EL` rule, by analogy to the existing datum rules);
  - switches and diodes need explicit `Ron > 0`, `Goff ≥ 0` and `useHeatPort = true`, or an explicit ledger dissipation entry;
  - `Resistor(useHeatPort=true)` is required whenever the R(T) coefficient `alpha ≠ 0`;
  - capacitor/inductor initial values follow the existing `A-05`/`A-11` init policy, e.g. `v(start, fixed)`;
  - `TranslationalEMF` uses `useSupport = false` with an explicit flange sign convention in `conventions[]`.
- **Gate B oracles (Neon-authored)** include:
  - RC charging with Joule-heat closure;
  - capacitor charge sharing through R, where heat = ½·C_eq·ΔV², independent of R;
  - LC energy exchange;
  - RL decay;
  - R(T) self-heating into a `HeatCapacitor`;
  - a motional-EMF rod with R (terminal velocity and energy partition);
  - the flagship composition: motional EMF + R(T) heating a `PhaseChangeBody`.
- **Traps:** default `Ron`, `useHeatPort=false`, a missing ground, `VariableCapacitor`, and a sign flip on the EMF force observable caught by the math bundle + G-review witness.

## 5. Ownership, topology, review

- **Topology:** a single implementation owner for coupled kernel work (Opus, Slice A + B implementation), with Neon as **independent verifier**. Neon owns: the Slice A witness review; the Slice B oracles and traps, written first; exact-commit reviews of every head; and the contract review before freeze.
- **Serialized dependent slices:** B is pinned to the reviewed Gate-A head.
- **Status precedence:** the existing refusal codes are unchanged. New conditions map as follows: structural override → `RF-TOOLCHAIN`, `A-10b` → `RF-PORT`, observable existence → `RF-TRACE`, `DATUM-EL` → `RF-DATUM`.

## 6. Budget (OD-14)

**Projection:**
- Baseline: 2,495 LOC.
- Simplification: −100 to −135.
- A0 fixes: +15.
- A1 net: +20 to +40 (init-xml patching, cache, fail-closed path).
- OD-8 rules: +16.
- StopTime: +10.
- Math bundle: +90 to +130.
- `check-relation`: +40.
- Review binding: +30 to +50.
- `explain`: +20.

**Total ≈ 2,630–2,710 LOC**, under 2,850 with margin. R3a should add near-zero Python if A2 is done right.

## 7. OD-10 (qualification gate), decided at freeze. Opus position, revised.

**Hybrid.** Absolute, biting gates are primary:
- 0 silent wrong acceptances under Verdict 1 + bound G-review;
- 100% mutants and negatives;
- ≥ 87.5% base and revision pass;
- median ≤ 6 min per family, p90 ≤ 10 min, median `run_s` ≤ 15 s/phase;
- G-review false refusals ≤ 10%;
- 100% math-bundle extraction.

A **small paired R-ode control** (4 families) is run **only as slate-difficulty calibration**, not as a pass gate. This keeps the difficulty control I argued for at a fraction of the cost Neon objected to.

The slate is JEE-sampled across H/T/F/X **and R3a electrical/EMF**. The trial runs counterbalanced in two halves (Opus ↔ Neon) with a human spot-check, and is scheduled after M-next-2 at a separate owner gate.

## 8. What would change my mind

- **If `dumpXMLDAE` output proves unstable across models**, e.g. unsupported constructs, missing initial equations, or MathML failures on `if`/`semiLinear`/`noEvent`: fall back to `_info.json` + `flat.mo` extraction for the affected items, tagged accordingly.
- **If Neon shows `check-relation` invites over-trust:** drop it and rely on labelling only.
- **If A2 cannot reach bit-identical ledgers:** freeze A2 as a separate reviewed sub-slice before A3–A7.
