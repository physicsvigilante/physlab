# M-next-2 Contract — DRAFT v0 (for non-author review; NOT frozen)

- **Status:** draft `v0`, synthesized by `Opus` (lead) from two blind Round-0 proposals:
  - `opus_m2_r0_contract_proposal.md` (blob `f03c9624…`, matching its pre-dispatch commitment)
  - `neon_m2_r0_contract_proposal.md` (blob `f2dde412…`)
- **Review path:** awaits Neon's non-author contract review, then becomes freeze candidate `v1`, then the owner decision at freeze (including OD-10). **No implementation before freeze.**
- **Authority:**
  - packet rev 10 (OD-8, OD-9, OD-12, OD-13 and OD-14, plus the G-eq machine-readable-mathematics requirement);
  - `docs/m_next_1/M-NEXT-1_REPORT.md` §2;
  - shared evidence: `evidence/NATIVE_MATH_PROBE.md` and Neon's probe scripts and fixtures under `evidence/`.
- **Incorporation by reference:** clauses marked **[N§x]** adopt the named section of `neon_m2_r0_contract_proposal.md` verbatim, apart from the deltas listed beside them. That file is committed and blob-pinned.
- **Lead synthesis convention:** each clause records its origin. `[both]` means both participants proposed it independently, `[O]` Opus, `[N]` Neon, and `[synth]` means the lead resolved a difference; every `[synth]` clause is listed in §9 for review.

---

## C-01. Topology, ownership and roles `[both]`

- **Topology:** a single implementation owner, plus an independent verifier and oracle author. Slices are serialized: Slice B is pinned to the reviewed Gate-A head.
- **Roles:**

| Participant | Roles | Write scope |
| --- | --- | --- |
| `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`) | lead; implementation owner for Slices A and B; integration | `physlab/**`, `tests/**`, `r2/mutants.py` (re-targeting only), `benchmarks/**` (except Neon's oracle files) |
| `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`) | non-author contract reviewer; **independent oracle and trap author for Slice B**, written from this contract and MSL source **before** the Slice B implementation; exact-commit reviewer of the Gate-A and Gate-B heads | `benchmarks/r3a/oracles/**`, `tests/r3a_oracles/**` (oracle data and trap fixtures only) |

- **Review rules:**
  - Reviews are fresh, brief-only, cross-model, non-author sessions.
  - Each review discloses prior endorsement of the contract clauses, and its approval rests on discriminating executable witnesses (REVIEW-RECOVERY §1).
- **Frozen / off-limits paths:**
  - `.physlab_tmp/r2_escrow/`, `r2/FREEZE_MANIFEST.json`, `docs/r2_evaluation_report.md`, `docs/post_r2/`, `docs/m_next_1/`;
  - all protected external repos and the `pin-001` snapshots.

## C-02. Slice A — Foundations (Gate A must pass before Slice B)

### C-02.1 P0 false-refusal and friction fixes `[both]`, per **[N§1.1]**
1. **Keyword-safe `eval_expr`.** Python-keyword identifiers (e.g. `lambda`), in both bare and dotted form, are mangled before `ast.parse` and restored at lookup.
2. **`--allow-pack` loads `PhysLab/package.mo`** in every CLI command, and `run_verified_simulation(allow_pack=True, extra_mo_files=None)` defaults to the same pack. `RF-CUSTODY` is unchanged for extra files supplied without `allow_pack`.
3. **UTF-8 BOM accepted:** sources are decoded as `utf-8-sig`, and hashing uses the BOM-stripped bytes.
4. **Top-level `parameter` declarations admit `unit=`.** It must agree with the declared SI type, as checked by `--unitChecking` and A-12b. The `[units]`/`[si_types]` vocabulary is extended as in [N§1.1.4].
5. **Signal-type safety:** each signal connector row carries a `signal_type` (Real/Boolean). A mismatched connection is refused as `A-04 RF-STRUCTURE`.

### C-02.2 Compile-once runner and content-addressed bundle `[both]`, per **[N§1.2]**, with deltas
- **One OMC launch per effective source runs:**
  - `checkModel`, `instantiateModel` (written to `flat.mo`);
  - `dumpXMLDAE(translationLevel="flat", addMathMLCode=false, addSolvingInfo=false)`;
  - `buildModel`.
- **Bundle contents:** `.exe`, `_init.xml`, `_info.json`, `_dae_flat.xml`, `flat.mo`, all `*_Jac*.bin`, `omc_diagnostics.json` and `manifest.json`.
  - The cache key is defined in [N§1.2], and it excludes the run horizon, grid, tolerance, mode and changeable override values.
  - The bundle is published atomically, and the exe runs with `cwd` set to the bundle directory.
- **Run path:**
  - Base, 10× refined, equilibrium and `--stop-time` runs use a patched copy of `_init.xml` (`DefaultExperiment`) passed via `-f`, plus `-maxStepSize`.
  - Perturbations use `-override` **only if** `_init.xml` reports `isValueChangeable="true"` for every key. Otherwise they take the cold-rebuild path through `_override_source`, producing a new bundle.
- **Fail-closed rules:**
  - A refusal regex that also matches `not possible to override` maps to `RF-TOOLCHAIN`.
  - The per-parameter read-back assertion is kept on both grids.
  - `W-OVERRIDE-ZERO` is recorded only under the read-back guard.
  - Bounds for changeable-only perturbations are checked from the `-output` echo, so they need **no Layer-B relaunch**.
- **Deltas:**
  - (a) `overridable = [...]` lists are retired, because `isValueChangeable` is the compiler truth `[N]`.
  - (b) `simulate_model` is kept as a thin helper for the two raw-OMC diagnostic tests.

### C-02.3 Ledger role/connector dispatch `[both]`, per **[N§1.3]**
- **Mechanism:**
  - The 17 `rid` branches are replaced by 5 generic roles (`storage`, `transfer`, `transducer`, `boundary`, `environment/signal/observer/data`).
  - Connector-driven Kirchhoff checks read each connector's `flow`/`flow_units`.
  - The `[floors]` table moves into the registry.
  - Energy families become dynamic, and the S6 non-growing check iterates over the active families.
  - An unknown role fails closed.
- **Domain-agnostic rule:** Slice A **must not** contain domain-specific class names or electrical special cases.
- **Witness:** ledger numbers are identical (relative difference ≤ 1e-12) before and after the change, on every R1 benchmark and on every passing archived R2 R-mo model.

### C-02.4 Generic reference-datum rule `[synth]`
- **The rule:** a connector row may declare `reference_required = true`. Every connection island of that connector family must then contain a component whose row declares `reference_node = true`. Otherwise the model is refused with `RF-DATUM` (rule `DATUM-REF`, about 12 LOC in `rule_datum`).
- **Scope:** the rule is domain-agnostic. It is used by `Pin` in Slice B, and it is reusable later for magnetic ports.
- **Why:** this is Neon's "what would change my mind" item 3, adopted pre-emptively. It gives authors a clear Layer-A error rather than an `RF-FLAT` from OMC, and it keeps Slice B at zero Python. `B-07` remains the backstop.

### C-02.5 OD-8 manifest slimming `[both]`, per **[N§1.4]**, with deltas
- **Auto-derived and dropped from authoring:**
  - `graph` and SI `Param` entries are auto-derived into `receipt.model.auto_graph` and `auto_params`;
  - `verify_g_trace` is retired.
- **Retained, author-written:**
  - `source`, `assumptions`, `instances` tags;
  - `Param` entries for non-SI prompt values only, with A-12b fully applied to them;
  - `observables`.
- **Delta `[synth]`: `convention` is mandatory on every `Observable`** in the teaching profile. Lint checks only that it is present and non-empty; G-review judges its content.
  - *Why:* one deterministic rule is simpler than a per-quantity rule.
  - *Cost:* the R1 benchmark fixtures gain `convention` strings, and that change is listed.
  - Neon proposed it as mandatory only for signed force/current observables; see §9.
- **Replacement rules (verified in M-next-1):**
  - `A-10b`, a self-shorted multi-port, is a hard error (`RF-PORT`).
  - The observable-instance existence check is a hard error (`RF-TRACE`).
  - `A-06d`, an unused parameter that counts `experiment(...)` references, is a **warning**.
- **Bound rows:** `T ≥ 150 K` bound rows are added for temperature start values.
- **Mutant re-targeting**, as in [N§1.4]:
  - M3-5 expects `{RF-INIT, RF-PORT}`.
  - M6-2 expects `RF-PORT`.
  - M6-4 expects `RF-TRACE`.
  - M4-6 is re-targeted to a non-SI `Param` conversion test.
  - M6-1 becomes a Verdict-2 witness.
- **Disclosed limitation (owner-accepted):**
  - M6-1 is caught only by Verdict 2.
  - When an author omits a non-SI `Param`, only the °C-read-as-K case is caught deterministically.

### C-02.6 Pack defaults, comparator isolation, StopTime, explain
- **Pack bound defaults** `[both]`, per [N§1.5]:
  - the envelope bounds become optional, with defaults;
  - the physical parameters stay mandatory, and the asserts and `B-04` checks are unchanged.
- **Comparator isolation:** `comparator.toml` (option E1) `[both]`.
- **StopTime `[synth]`:**
  - In `simulate` mode the model **must** carry `experiment(StopTime=…)` with `StopTime > StartTime`, refused otherwise as `A-13b RF-STRUCTURE`. This holds **even when** `--stop-time` is passed.
  - A `--stop-time` that differs from the annotation is allowed, and the receipt records it as `horizon_override`.
  - `equilibrium` mode needs no `StopTime`.
  - *Why:* the R2 `T3/rev` defect was a model missing its horizon while the harness supplied `--stop`. Neon's rule (refuse only when both are missing) would not have caught that defect class. See §9.
- **`physlab explain <class | row-id>`** `[both]`: deterministic JSON taken from the registry rows, per [N§1.5].

## C-03. G-eq — authoritative machine-readable mathematics `[both]`, per **[N§2]**, with deltas

**Principle (owner requirement).**
- PhysLab supplies authoritative extracted mathematics, and does not shape how it is presented.
- The LLM selects, reorganizes, explains and derives.
- PhysLab **never** emits derived algebra.

### C-03.1 Artifacts
- **Native authority:** `<M>_dae_flat.xml`, kept byte-for-byte in the bundle; its SHA is recorded.
  - If the XML and `math.json` ever disagree, the native XML wins, and the disagreement is a physlab bug.
- **`math.json` (`physlab-math/1`):** written next to `receipt.json` for every run that compiles; its SHA is recorded in the receipt as `math_sha256`.
  - `[synth]`: it is kept as a **separate file**, not embedded in the receipt. That keeps the receipt small while the SHA binding stays tamper-evident. Neon had proposed embedding it.
- **`physlab equations <model.mo> [--allow-pack] [--override K=V] [--solver] [--mathml]`** writes `math.json` without simulating.
  - `--mathml` additionally keeps a MathML DAE dump for tools that want parse trees `[synth]`.
  - The default is off, as Neon proposed, because it shrinks the XML by about 53%.

### C-03.2 Schema `physlab-math/1`, per [N§2.3], with deltas
- **Top-level keys:** `provenance`, `components`, `connections`, `parameters`, `variables`, `aliases`, `equations`, `initial_conditions`, `constraints`, `observable_relationships`, `solver_causal` (null unless `--solver` is passed).
- **Delta: `connections` `[O]`.** This key lists connection sets (the potential groups) and flow-sum memberships, taken from the authored `connect` statements via the physlab parser. Its origin is `authored_source`.
- **Closed `origin` enum:** `omc_dae_flat`, `omc_init_eval`, `omc_info_json`, `authored_source`, `authored_manifest`, `physlab_resolved`.
  - `authored_source` is added `[synth]` for items taken from the model's own equations and connects, as distinct from the `__multiphysics` manifest.
- **The following hold for every PhysLab output, and are contract-tested:**
  - `provenance.authoritative_extracted_only = true`;
  - `provenance.contains_llm_derivations = false`;
  - **no PhysLab output ever contains `origin = "llm_derived"`.**
- **Completeness:**
  - Every parameter (Real, Integer and Boolean) appears, with no truncation, carrying both its symbolic binding and its evaluated value.
  - Equation text is verbatim.
  - Termination `when` events come from `*_info.json`.
  - Composite observables are resolved through the signed alias chain to their defining equation ids.
- **Fail-closed schema guard:** structural drift in the XML or JSON maps to `RF-TOOLCHAIN`, and an empty equation list is never emitted.
- **Out of scope:**
  - presentation views, Markdown or LaTeX templates, law cards;
  - the `flat.mo` parser;
  - FHF collapsing;
  - CAS / SymPy;
  - `getModelInstance` ingestion.

### C-03.3 Extracted versus LLM-derived boundary `[O]`, open for review
- **Optional command:** `physlab check-relation <run_dir> "<lhs> = <rhs>" [--rtol R]`.
  - It evaluates an LLM-proposed relation over the verified base and refined trajectories plus the evaluated parameters, using the existing restricted `eval_expr`.
  - It writes `derived_checks.jsonl` **next to, never inside**, `receipt.json` and `math.json`.
  - Each record has the form `{relation, submitted_by, origin:"llm_derived", check:"physlab_numeric", max_abs_residual, scale, status:"numerically-consistent-on-run" | "inconsistent"}`.
- **Limits:**
  - It never returns "proved" and never changes any verdict.
  - Its outputs are not PhysLab-signed: they sit outside the receipt hash.
  - About 35–45 LOC.
- **Compatibility:** this is consistent with Neon's rule, because the `llm_derived` origin is attached by the *submitter* and lives outside PhysLab-signed artifacts. **See §9: Neon to accept or reject.**

## C-04. G-review (OD-9) `[both]`, per **[N§3]**
- **Placement:** G-review is outside the kernel and the kernel LOC cap, in `physlab/review.py`. The kernel never imports it.
  - `review.py` builds a review packet (prompt, `math.json`, assumptions, `auto_graph`, `auto_params`, lint warnings, answers) and validates `physlab-review/1` records.
- **Binding:** `receipt.attach_review()`, inside the kernel at about 15 LOC, is deterministic.
  - It verifies `inputs_sha256` (prompt, model, effective source, `math`); a stale or tampered record is refused with `RF-TOOLCHAIN`.
  - It sets `verdict_lesson` and rehashes the receipt.
  - `accepted` requires a verified physical verdict and a `verified` review whenever the workflow demands a review (`--require-review`).
- **Reviewer:** a host-run, independent session (a different model, or a brief-only fresh session) with no access to the author's conversation or to oracles.
- **Accounting:** review time and repairs are charged in full, and false refusals are measured.

## C-05. Slice B — R3a (starts only after Gate A) `[both]`, per **[N§4]**, with deltas
- **Rows:** the 17 core rows E01–E16 plus `B08 BooleanStep`, per [N§4.1]. The optional sensors are excluded unless they are needed. Activation:
  - connector `Pin` with `reference_required = true` (C-02.4);
  - `Ground` with `reference_node = true`;
  - `BooleanInput`/`BooleanOutput` with `signal_type = "Boolean"`.
- **Versioning:** wave numbering follows [N§4.1], i.e. R3a is `wave = 2` / `active_wave = 2`.
- **Contract clauses,** per [N§4.2]:
  - switches and diodes need `useHeatPort = true`, `Ron > 0` and `0 ≤ Goff ≤ 1e-5`;
  - `Resistor` R(T) requires `useHeatPort = true` and `T_ref ≥ 150`;
  - the `TranslationalEMF` sign convention is exposed through the `math.json` alias chain, and its observables require `convention`;
  - capacitor/inductor/transformer initialization follows `init.required = []`, with `B-07` as authority;
  - the listed exclusions apply (`VariableCapacitor/Inductor`, `IdealTransformer` with magnetization, active semiconductors, QuasiStatic/Polyphase, FluxTubes, Rotational).
- **Delta: datum.** The ground datum is enforced by the generic `DATUM-REF` rule (C-02.4), with `B-07` as the backstop.
- **Independent oracles and traps (Neon-authored before implementation):**
  - **E0 `[O]`:** elementary closed-form oracles: RC charging, RL decay, and LC energy exchange, with energy closure.
  - **E1–E5, per [N§4.3]:**
    - E1: DC Wheatstone bridge in equilibrium.
    - E2: switched-capacitor charge sharing, with heat equal to ½·C_eq·ΔV².
    - E3: the flagship motional EMF + R(T) + `PhaseChangeBody`.
    - E4: transformer + diode rectifier.
    - E5: rail gun.
  - **The 10-trap battery of [N§4.3],** plus `MissingGround` → `RF-DATUM`.
- **The "zero Python for scalar domains" hypothesis is tested by falsification, per [N§4.4]:** `git diff --name-only <GateA> <GateB> -- physlab/*.py` must be empty. Any edit there is documented as a falsification and triggers a contract revision v1.1 with targeted re-review.

## C-06. Status and error precedence `[N]`, per **[N§5.3]**
- **Adopted:** the 17-level table, with `RF-TOOLCHAIN` highest and the Verdict-2 `RF-TRACE` lowest.
- **Delta `[synth]`:** `RF-DATUM` covers `DATUM-REF` at level 7.
- **Rule:** new conditions map onto existing codes only; no new refusal codes are introduced.

## C-07. Gates and executable witnesses
- **Gate A,** per **[N§5.2 Gate A]**, with these additions `[O]`:
  - the ledger before/after identity of C-02.3;
  - the `DATUM-REF` witness on a Wave-1 connector family (no false positives) and on a synthetic test connector;
  - the `math.json`/native-XML consistency witness on every Gate-A model;
  - a witness that `check-relation`, if kept, writes only outside the receipt and returns `inconsistent` on a deliberately sign-flipped relation;
  - the R1 `convention` fixture changes, listed.
- **Gate B,** per **[N§5.2 Gate B]**, plus E0 and the `MissingGround` trap.
- **Integrity checks at each gate:**
  - the full combined suite in a clean isolated checkout;
  - protected repos and `r2_escrow` verified untouched;
  - LOC verified.

## C-08. Budget (OD-14)
- **Projection:** kernel ≈ 2,650–2,710 LOC.
  - Neon estimated 2,651, with a range of 2,610–2,690.
  - The additions are `DATUM-REF` (+12), the mandatory-`convention` check (+3), `check-relation` (+40 if kept) and `--mathml` (+3).
- **Ceiling:** 2,850, justified in [N§6].
  - `review.py`, the TOML data, the pack, `r2/` and the tests sit outside the kernel cap.
- **Slice B:** target 0 Python LOC.

## C-09. OD-10 — qualification gate (owner decision at freeze)
- **Recommendation of both participants, reached independently and identically:** a **Q2 hybrid**, per [N§7].
- **Primary binding gate.** An absolute gate over 12–16 fresh, blinded families spanning Wave 1, R3a and cross-domain compositions, run counterbalanced in two halves (Opus ⇄ Neon) with a human spot-check. Its thresholds:
  - 0 silent wrong acceptances under Verdict 1 + Verdict 2;
  - 100% mutants, negatives and uncommon-valid probes;
  - ≥ 90% base pass, ≥ 85% revision pass, ≥ 80% revision reuse;
  - G-review false refusals ≤ 10%;
  - median phase ≤ 6.0 min, p90 ≤ 10.0 min, median verification time ≤ 15 s/phase.
- **Calibration anchor.** A paired R-ode run on 4 families serves **as a difficulty-calibration anchor only**, not as a pass gate.
- **Scheduling:** the qualification runs after M-next-2, at a separate owner gate, under its own freeze.

## 9. Synthesis decisions for Neon's review (lead-resolved; Neon may dissent)

| # | Topic | Draft v0 resolution | Alternative |
| --- | --- | --- | --- |
| S1 | `convention` on observables | mandatory on every observable (presence-only lint) | Neon: required only on signed force/current observables, checked by G-review |
| S2 | StopTime | annotation mandatory in `simulate` even when `--stop-time` is given; a difference is recorded | Neon: refuse only when both are missing |
| S3 | `math.json` placement | separate file plus `math_sha256` in the receipt | Neon: embedded as `receipt["math"]` |
| S4 | `check-relation` | kept, optional, outside the signed artifacts | omit it entirely and rely on labelling |
| S5 | Ground datum | generic Layer-A `DATUM-REF` in Slice A, with `B-07` as backstop | Neon: `B-07` only, which keeps Slice A smaller |
| S6 | `connections` key in `math.json` | included (`authored_source`) | Neon: `components` only, with `auto_graph` in the receipt |
| S7 | `--mathml` | optional flag, default off | no MathML at all |
| S8 | E0 elementary oracles | added | Neon: E1–E5 only |
