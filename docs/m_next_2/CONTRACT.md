# M-next-2 Contract: FREEZE CANDIDATE v1 (awaiting owner decision; NOT frozen)

> **v1 (final candidate) incorporates Neon's targeted re-review** (`neon_contract_rereview_v1.md`), which returned **APPROVE-WITH-REQUIRED-CHANGES** with three pinpoint fixes, RC-v1-1 to RC-v1-3. All three are folded in below, marked `[RC-v1-n]`. Neon states that once they are folded in, the candidate is ready for owner freeze with no further review round, and it preserves **no dissent**.

- **History:**
  - `v0`: Opus synthesis, blob `7554d33f…`.
  - Neon non-author review: `neon_contract_review_v0.md`. Verdict **APPROVE-WITH-REQUIRED-CHANGES**, with RC-1 to RC-8 and dissents on S1 and S4.
  - `v1` (this document) adopts **all** of RC-1 to RC-8 and **accepts both dissents** (S1 and S4). Changes from v0 are marked **Δv1**.
- **Freeze rule:** `v1` becomes the frozen contract **only on owner approval**, which also decides OD-10. No implementation begins before the freeze. Any later change is an additive revision (`v1.1`, …) that lists the changed clauses and marks affected reviewed heads `stale: pending targeted re-review`.
- **Authority and inputs:**
  - packet rev 10 (OD-8, OD-9, OD-12, OD-13 and OD-14, plus the G-eq requirement);
  - `docs/m_next_1/M-NEXT-1_REPORT.md` §2;
  - blind Round-0 proposals `opus_m2_r0_contract_proposal.md` (blob `f03c9624…`) and `neon_m2_r0_contract_proposal.md` (blob `f2dde412…`);
  - evidence in `evidence/`.
- **Incorporation by reference:** **[N§x]** adopts the named section of Neon's committed proposal verbatim, apart from the stated deltas.
- **Origin tags:** `[both]` means both participants proposed it independently; `[O]` Opus; `[N]` Neon; `[synth]` lead-resolved and accepted in review; `[RC-n]` a required change from Neon's review.

---

## C-01. Topology, ownership, roles

| Participant | Roles | Write scope |
| --- | --- | --- |
| `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`) | Lead; **implementation owner** for Slices A and B; integration and handback | `physlab/**`, `tests/**` (except Neon's oracle directories), `r2/mutants.py` (re-targeting per C-02.5 only), `benchmarks/**` (except `benchmarks/r3a/oracles/**`), including **[RC-8d]**: the R3a rows in `allowlist.toml`, `benchmarks/r3a/*.mo` and `tests/test_r3a_electrical.py` |
| `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`) | Non-author contract reviewer; **independent oracle and trap author for Slice B**; independent exact-commit reviewer for the Gate-A and Gate-B heads | **[RC-8d]**: `benchmarks/r3a/oracles/**` and `tests/r3a_oracles/**`. These hold the E0 and E1–E5 oracle data and specifications plus the trap fixtures and specifications, and they are delivered **before** Slice B implementation begins, from this contract and MSL source alone. |

- **Topology `[both]`:** a single implementation owner plus an independent verifier and oracle author. Slices are serialized: Slice B is pinned to the reviewed Gate-A head.
- **Review rule:**
  - Reviews are fresh, brief-only, cross-model and non-author.
  - Each review discloses prior endorsement of the contract.
  - Approval must rest on discriminating executable witnesses.
- **Off-limits:**
  - `.physlab_tmp/r2_escrow/`, `docs/r2_evaluation_report.md`, `docs/post_r2/`, `docs/m_next_1/`;
  - the protected repos and the `pin-001` snapshots.
- **[RC-8e]:** `r2/FREEZE_MANIFEST.json` stays untouched as the historical R2 baseline record. It is **not** a Gate A/B check, because `physlab/` and `r2/mutants.py` change intentionally.
- **Contingency `[O]`:** if C-02.3 cannot reach identical ledgers, it is frozen as a separately reviewed sub-slice before the rest of Slice A proceeds.

## C-02. Slice A: Foundations (Gate A precedes Slice B)

### C-02.1 P0 false-refusal and friction fixes `[both]`, per [N§1.1], with Δv1
1. **Keyword-safe `eval_expr`.** Python-keyword identifiers (bare or dotted) are mangled before `ast.parse` and restored at lookup.
   - **Δv1 [RC-4a]:** any residual `SyntaxError` is converted to `ValueError`, so the existing rejection of `"(lambda: 1)()"` and `"G if G else 1"` (`test_lint_and_registry.py:305`) continues to hold.
2. **`--allow-pack` loads the pack in all CLI commands** (`check`, `simulate`, `equilibrium`, `equations`).
   - **Δv1 [RC-3]:** `run_verified_simulation` and `lint_file` default to `[PACK_PACKAGE_MO]` **only when `extra_mo_files is None`**. An explicit `[]` is preserved (`test_r1b2_ideal_gas.py:194-205`).
   - OMC loads only the root `package.mo`.
   - **The cache key and `receipt.toolchain.pack_sha256` hash the full sorted `*.mo` tree** beneath each loaded `package.mo`, keyed by relative POSIX path, so editing a nested pack file invalidates the cache.
   - Expected test update: `test_r1b1_phase_change.py:86`.
3. **UTF-8 BOM accepted.** Files are decoded as `utf-8-sig`, and hashes use the BOM-stripped bytes.
4. **`unit=` / `displayUnit=` admitted on top-level `parameter` declarations.**
   - **Δv1 [RC-4b], scoped by [RC-v1-2]:**
     - **`unit=`** must be a string literal in `[units]` with SI `scale == 1.0` and `offset == 0.0`, matching the declared `Modelica.Units.SI.*` type's dimension. This prevents a non-SI `unit="degC"`/`"kPa"` from being smuggled in.
     - **`displayUnit=`** need only be a string literal in `[units]` matching that dimension, so a valid `displayUnit="degC"` is not refused.
   - The `[units]`/`[si_types]` vocabulary is extended per [N§1.1.4].
   - The `_PARAMETER` regex (`receipt.py:19`) accepts an optional parenthesized attribute list, so `--override` works on such parameters. This needs a Gate-A witness.
5. **Signal-type safety:** each signal connector row carries a `signal_type` (Real/Boolean). A mismatched connection is refused as `A-04 RF-STRUCTURE`.

### C-02.2 Compile-once runner and content-addressed bundle `[both]`, per [N§1.2], with Δv1
- **One OMC launch per effective source** runs `checkModel`, `instantiateModel` (→ `flat.mo`), `dumpXMLDAE(translationLevel="flat", addMathMLCode=false, addSolvingInfo=false)` and `buildModel`.
- **The bundle** contains `.exe`, `_init.xml`, `_info.json`, `_dae_flat.xml`, `flat.mo`, all `*_Jac*.bin`, `omc_diagnostics.json` and `manifest.json`.
- **Cache key** per [N§1.2], plus the full pack-tree hash (RC-3) and a `mathml` flag (RC-6a). It excludes the horizon, grid, tolerance, mode and changeable override values.
- **Run path:**
  - Base, 10× refined, equilibrium and `--stop-time` runs each use a patched `_init.xml` copy (`DefaultExperiment`), passed via `-f` with `-maxStepSize`.
  - The exe runs with `cwd` set to the bundle directory.
  - **Δv1 [RC-4e]:** `<run_dir>/{base,refined}/` keeps `{M}_res.csv` and the patched `{M}_init.xml`. `_native_run` stays as a thin compatibility wrapper over the new runner, so the R1 tests that call it are unaffected.
    - **[RC-v1-1]:** `run_verified_simulation` **continues to invoke `_native_run`** once per grid, as the hook through which the new runner is called. The existing `patch("physlab.receipt._native_run", …)` test (`test_r1a_qualification.py:314`) therefore keeps working unchanged.
- **Overrides and fail-closed rules:**
  - `-override` is used only when `_init.xml` says `isValueChangeable="true"` for every key. Otherwise the cold-rebuild path (`_override_source`) runs.
  - The refusal regex also matches `not possible to override`, mapping to `RF-TOOLCHAIN`.
  - The per-parameter read-back assertion is kept on both grids.
  - Zero-value overrides follow `W-OVERRIDE-ZERO` (recorded) under the read-back guard. *(Lead note `[synth]`: this replaces Opus Round 0's "zero-value overrides go to cold rebuild", following M-next-1's bit-identity evidence; per RC review §1.1.)*
  - The `overridable` lists are retired `[N]`.
  - Changeable-only perturbations get **no Layer-B relaunch**. `B-04` is checked against the `-output` echo.
    - **Δv1 [RC-4d]:** `B-04` honors `bound_waivers` and evaluates multi-parameter bounds (e.g. `L1*L2 > M**2`).
  - `simulate_model` is kept as a helper.
- **Δv1 [RC-5]: cache operations.**
  - **Location:** `cache_root = SANDBOX_ROOT/"cache"`, a short path for `MAX_PATH` safety.
  - **Build and publish:** the build goes into `cache_root/.tmp-<key>-<pid>-<rand>/`. Every required artifact is verified, and `manifest.json` is written last, holding per-file SHA-256 values. The directory is then published with `os.rename` to `cache_root/<key>/`.
  - **Losing a publish race:** on `FileExistsError`/`PermissionError`, if `<key>/manifest.json` exists and validates, the temp directory is discarded and the published bundle is reused.
  - **Validation on a cache hit:** manifest checksums are verified. A corrupt or missing file is `RF-TOOLCHAIN`, and the run never silently rebuilds over a corrupt entry.
  - **Eviction:** the kernel never deletes bundles during runs. Eviction is an explicit command (`physlab cache prune [--older-than D]`), which skips any entry modified recently or locked. Failure to delete is reported, not fatal.

### C-02.3 Ledger role/connector dispatch `[both]`, per [N§1.3]
- The 17 `rid` branches become 5 generic roles.
- Kirchhoff checks are connector-driven (`flow`/`flow_units`).
- The `[floors]` table moves into the registry.
- Energy families become dynamic, and the S6 check iterates over the active families.
- An unknown role fails closed.
- Slice A contains **no** domain-specific class names.
- **Witness:** ledger numbers are identical (≤ 1e-12 relative) before and after the change, on every R1 benchmark and on every passing archived R2 R-mo model.

### C-02.4 Generic reference-datum rule `DATUM-REF` `[synth]`, Δv1 [RC-1]
- **Declarations:**
  - A connector row may declare `reference_required = true`.
  - A component row may declare `reference_node = true`.
  - A component row may declare `port_groups` (a list of port-name lists). The default is a single group containing all of the component's active ports of that connector family. For example, `Transformer` and `IdealTransformer` declare `[["p1","n1"],["p2","n2"]]`.
- **Island construction:** **galvanic islands** are built by a dedicated union-find. It unions the `pm.connections` endpoints, then unions the ports *within* each port group of each component.
- **The rule:** every island of a `reference_required` family must contain a `reference_node` port; otherwise the model is refused with `RF-DATUM` (`DATUM-REF`).
- **Scope:** the rule is domain-agnostic, and Wave-1 connectors do not set `reference_required`.
- **Backstop:** `B-07` (`translateModel` failure) remains.
- **Witnesses (Gate A):**
  - Wave-1 behaviour is unchanged.
  - A synthetic test connector family, with a 4-port component declaring two port groups and an isolated secondary, is refused with `RF-DATUM`, and passes once each island is grounded.

### C-02.5 OD-8 manifest slimming `[both]`, per [N§1.4], with Δv1
- **Removed from authoring:**
  - `graph` and SI `Param` entries are auto-derived into `receipt.model.auto_graph` and `auto_params`;
  - `verify_g_trace` is retired.
- **Retained, author-written:**
  - `source` and `assumptions` (missing either is `A-12 RF-TRACE`);
  - `instances` tags;
  - `Param` entries for **non-SI prompt values**, with A-12b in full;
  - `observables`.
- **Δv1 [RC-2a], S1 dissent accepted.** `Observable(..., convention="...")` is supported and echoed into `math.json`. **A missing `convention` produces the non-refusing warning `A-12c`**, which is surfaced to G-review. G-review judges conventions substantively, especially for signed or directed quantities (flow variables).
  - *Rationale:* 0/71 archived R2 models and 0/29 R1 fixtures carry `convention`. In R2 F3, the author's convention text was consistent with its *wrong* sign; what exposed the error was the signed alias chain, which is now native.
- **Replacement rules:**
  - `A-10b`, a self-shorted multi-port, is a hard error (`RF-PORT`).
  - The observable-instance existence check is a hard error (`RF-TRACE`).
  - `A-06d`, an unused parameter (which counts `experiment(...)` references), is a warning.
  - `T ≥ 150 K` bound rows are added for temperature start values (waivable as `cryogenic`).
- **Mutant re-targeting:**
  - M3-5 expects `{RF-INIT, RF-PORT}`.
  - M6-2 expects `RF-PORT`.
  - M6-4 expects `RF-TRACE`.
  - M6-1 becomes a Verdict-2 witness.
  - **Δv1 [RC-8b]: M4-6 is replaced** by a non-SI length-prefix conversion omission: `Param(name="L_rod", value=25, unit="cm")` with the model declaring `parameter SI.Length L_rod = 25.0;` (the missing `/100`). It expects `A-12b RF-TRACE`, a unit-scale class distinct from M4-1 to M4-5.
- **Disclosed limitations (owner-accepted):**
  - M6-1 is caught only by Verdict 2.
  - When the author omits a non-SI `Param`, only the °C-as-K case is caught deterministically.

### C-02.6 Pack defaults, comparator isolation, StopTime, explain
- **Pack bound defaults** `[both]`, per [N§1.5]: the envelope bounds become optional, with defaults. Physical parameters stay mandatory, and the asserts and `B-04` checks are unchanged.
- **`comparator.toml` (E1)** `[both]`.
  - **Δv1 [RC-4c]:** the signature becomes `load_registry(path=None, *, profile="teach")`. Under the `comparator` profile, `comparator.toml` is merged in, and both files are hashed deterministically into `registry.sha256`. The R1 comparator tests are updated to pass `profile="comparator"`, and that change is listed in the Gate-A report.
- **StopTime `[synth]` (S2, accepted with clarifications) — Δv1 [RC-2b]:**
  - `lint.py` enforces `StopTime > StartTime` whenever `StopTime` is present (`A-13b RF-STRUCTURE`).
  - `run_verified_simulation(mode="simulate")` and `physlab check --mode simulate` **require** `experiment(StopTime=…)` to be present, *even when `--stop-time` is supplied*. When it differs, it is recorded as `receipt.run.horizon_override`.
  - `equilibrium` mode and plain `lint_source` callers do not require it (`test_r1a_qualification.py:410`).
  - In the Gate-A R2 replay, `T3/rev/rep2/att1` is the **one expected true-positive** refusal (`A-13b`). It is exactly the R2 blind-review catch.
- **`physlab explain <class | row-id>`** `[both]`: deterministic JSON, per [N§1.5].

## C-03. G-eq: authoritative machine-readable mathematics `[both]`, per [N§2], with Δv1

**Principle (owner requirement).** PhysLab supplies authoritative **extracted** mathematics and does not shape its presentation. The LLM selects, reorganizes, explains and derives. **PhysLab never emits derived algebra.**

### C-03.1 Artifacts and command
- **Authority.**
  - `<M>_dae_flat.xml` is produced natively by OMC and kept byte-for-byte in the bundle.
  - **Δv1 [RC-6b]:** it is also **copied into each `run_dir`**, so run directories stay self-contained after cache pruning.
  - If the XML and `math.json` ever disagree, the XML wins, and the disagreement is a physlab bug.
- **`math.json` (`physlab-math/1`) `[synth]` (S3, accepted).** It is a separate file in `run_dir`, written for every run that compiles. Its SHA-256 goes into the receipt (C-03.3).
- **Command.** `physlab equations <model.mo> [--allow-pack] [--override K=V] [--solver] [--mathml] [--out <path>]`. **Δv1 [RC-6a]:**
  - `--out` is restored.
  - `--mathml` (S7, accepted) produces an additional MathML dump and is part of the cache key. The default is off.
  - **Evaluated values under `--override`:**
    - For changeable keys, an **init-only run** of the cached exe (`start = stop`, `-override`, `-output` of all parameters) supplies the evaluated values of the overridden parameters and of every dependent parameter.
    - Structural keys take the cold-rebuild path.
    - No full simulation is performed.

### C-03.2 Schema `physlab-math/1`, per [N§2.3], with Δv1
- **Top-level keys:** `provenance`, `components`, `connections`, `parameters`, `variables`, `aliases`, `equations`, `initial_conditions`, `constraints`, `observable_relationships`, `solver_causal` (null unless `--solver` is passed).
- **Closed `origin` enum:** `omc_dae_flat`, `omc_init_eval`, `omc_info_json`, `authored_source`, `authored_manifest`, `physlab_resolved`, `physlab_registry`.
- **Invariants on every PhysLab output, each contract-tested:**
  - `provenance.authoritative_extracted_only = true`;
  - `provenance.contains_llm_derivations = false`;
  - **no PhysLab output ever contains `origin = "llm_derived"`**.
- **Δv1 [RC-6b]: exact shapes and rules.**
  - **`components[]`:** `{name, type_path, row_id, tags, origin: "authored_source"}`. The tags themselves carry `authored_manifest`.
  - **`connections[]` (S6, accepted):** built from the post-loop-expansion, canonicalized `pm.connections`. Each entry is `{set_id, connector, members: [port paths], flow_vars: [...], flow_direction: "positive into component", origin: "authored_source"}`. `flow_direction` and the connector's flow/potential variable names are tagged `physlab_registry`; this restores the connector sign metadata that Opus Round 0 had placed in `conventions[]`.
  - **`observable_relationships[*].initial_value` / `final_value`** are `null` for `physlab equations` and for runs refused with `RF-RUNTIME`.
  - **Completeness:** every Real, Integer and Boolean parameter appears, with no truncation, carrying its symbolic binding (`omc_dae_flat`) and its evaluated value (`omc_init_eval`). Equation text is verbatim. Termination `when` events come from `*_info.json`. Composite observables are resolved through the signed alias chain to their defining equation ids.
- **Δv1 [RC-5]: fail-closed schema guard on verified OMC 1.27.1 element paths.**
  - The required elements are:
    - root `<dae>`, with `variables/orderedVariables`, `variables/knownVariables` and `variables/aliasVariables`;
    - `variable` elements with a `name` attribute, an optional `bindExpression@string`, and `attributesValues/{unit, quantity, initialValue, fixed, minValue, maxValue}@string`;
    - a non-empty `equations/equation`;
    - optional `initialEquations`, `simpleEquations` and `zeroCrossingList`;
    - an `"equations"` list in `*_info.json`, whose `tag == "when"` entries are used.
  - A missing required element or a parse failure is `RF-TOOLCHAIN`, and an empty equation list is never emitted.
- **Out of scope:**
  - presentation views, Markdown or LaTeX templates, law cards;
  - the `flat.mo` parser and FHF collapsing;
  - CAS / SymPy;
  - `getModelInstance` ingestion;
  - **Δv1 [RC-8a]: the `check-relation` tool is dropped** (S4 dissent accepted). It is recorded as an owner-optional backlog item, per Neon's specification in review §2.1, should it ever be requested: outside the kernel, requires a verified physical verdict, status `not-falsified-on-single-run`.

### C-03.3 Receipt schema `[RC-6c]`
- `receipt.schema = "physlab-receipt/2"`. R1 tests that assert `/1` are updated, and the update is listed.
- **New keys:** `receipt.math = {"path": "math.json", "sha256": …, "dae_flat_xml_sha256": …, "schema": "physlab-math/1"}`, plus `receipt.model.auto_graph`, `auto_params`, `receipt.run.horizon_override` and `receipt.review` (C-04).
- `receipt.toolchain.code_sha256` now includes `equations.py`.
- **[RC-v1-3]:** `receipt.model.effective_sha256` is **always** populated; with no overrides it equals `receipt.model.sha256`. This guarantees `inputs_sha256.effective_sha256` is always defined.
- Receipts are canonical JSON with the `receipt_sha256` rules unchanged.

## C-04. G-review (OD-9) `[both]`, per [N§3], with Δv1 [RC-7]
- **Placement.** G-review lives in `physlab/review.py`, outside the kernel and the kernel cap.
  - **[RC-v1-3]:** the core kernel modules (`omc.py`, `registry.py`, `lint.py`, `ledger.py`, `equations.py`, `receipt.py`) **never import** `physlab.review`.
  - `cli.py`'s `review-packet` subcommand dispatches to `physlab.review` lazily, importing it inside the subcommand only. It is equivalently invocable as `python -m physlab.review`.
- **CLI surface:**
  - `physlab review-packet <run_dir> --prompt <file>` writes `<run_dir>/review_packet.json`. The packet contains the prompt, `math.json` (read from the file and checked against `receipt.math.sha256`), `assumptions`, `auto_graph`, `auto_params`, lint warnings (`A-06d`, `A-12c`) and answers.
  - `physlab bind-review <run_dir> <review.json>` calls the kernel's `receipt.attach_review()`.
- **Record schema `physlab-review/1` (unified):**
  - `schema`, `origin: "llm_review"`;
  - `reviewer {handle, provider_instance_id, model, configured_options, telemetry_status}`;
  - `inputs_sha256 {prompt_sha256, model_sha256, effective_sha256, math_sha256}`;
  - `verdict: "verified" | "failed"`;
  - `findings[{category, severity, evidence_anchor, description}]`;
  - `wall_s`.
- **`attach_review` (kernel, deterministic, about 15 LOC):**
  - It verifies `inputs_sha256` against the receipt; a mismatch or stale record is `RF-TOOLCHAIN`.
  - It stores `receipt.review`, sets `verdict_lesson`, and recomputes `receipt_sha256`.
  - `verified` together with a verified physical verdict gives `accepted`.
  - `failed` gives `refused` with `RF-TRACE` (precedence level 17).
- **Compatibility.** Without a bound review, behaviour is unchanged from R1: `verdict_lesson = "pending_review"`, and the physical verdict governs. `--require-review` (used by the accepting product and qualification workflows) makes `accepted` conditional on a bound `verified` review.
  - **[RC-v1-3]:** under `--require-review`, a physically verified run has **`receipt.verdict = "pending_review"`** until `bind-review` completes. It then becomes `accepted` (review `verified`) or `refused` with `RF-TRACE` (review `failed`).
- **Retention.** `review_packet.json` and `review.json` stay in `run_dir`. The qualification harness archives them with the receipt, and they are never deleted by `cache prune`.
- **Reviewer.** The review is run by the host: an independent session (a different model, or a brief-only fresh session) with no access to the author's conversation or the oracles. Time and repairs are charged in full, and false refusals are measured.

## C-05. Slice B: R3a (starts only after Gate A) `[both]`, per [N§4], with Δv1
- **Rows:** E01–E16 plus `B08 BooleanStep`, per [N§4.1], with wave numbering `wave = 2` / `active_wave = 2`.
- **Connector and row properties:**
  - `Pin` has `reference_required = true`.
  - `Ground` has `reference_node = true`.
  - `Transformer` and `IdealTransformer` declare `port_groups` (C-02.4).
  - `BooleanInput`/`BooleanOutput` have `signal_type = "Boolean"`.
- **Clauses**, per [N§4.2]:
  - switches and diodes require `useHeatPort = true`, `Ron > 0` and `0 ≤ Goff ≤ 1e-5`;
  - `Resistor` R(T) requires `useHeatPort = true` and `T_ref ≥ 150`;
  - the `TranslationalEMF` sign convention is exposed through the `math.json` alias chain, and its observables are G-review-checked;
  - capacitor/inductor/transformer initialization follows `init.required = []`, with `B-07` as authority;
  - the exclusions per [N§4.2.6] apply.
- **Δv1 [RC-1]: datum.** It is enforced by `DATUM-REF`. The trap **`FloatingSecondary` → `RF-DATUM`** (it was `RF-FLAT` in [N§4.3]), and `MissingGround` → `RF-DATUM`.
- **Oracles (Neon, written before implementation):**
  - **E0 `[O]`:** RC charging, RL decay and LC exchange, with energy closure.
  - **E1–E5**, per [N§4.3].
  - **Traps:** the 10-trap battery of [N§4.3], with the change above, plus `MissingGround`.
- **Zero-Python hypothesis.** It is tested by falsification, per [N§4.4]: `git diff --name-only <GateA> <GateB> -- physlab/*.py` must be empty. Any edit is documented as a falsification, followed by a revision `v1.1` and targeted re-review.

## C-06. Status and error precedence, per [N§5.3]
- The 17-level table is adopted, with `RF-TOOLCHAIN` highest and the Verdict-2 `RF-TRACE` lowest.
- `DATUM-REF` maps to `RF-DATUM` at level 7. `A-12c` and `A-06d` are warnings and never set a refusal.
- No new refusal codes are introduced.

## C-07. Gates and executable witnesses
**Gate A** combines [N§5.2 Gate A] with these Δv1 items:
1. **R1 regression.** The listed expected updates are:
   - comparator `profile=` (RC-4c);
   - receipt schema `/2` (RC-6c);
   - `test_r1b1_phase_change.py:86` (RC-3);
   - **[RC-v1-1]:** `test_lint_and_registry.py:534-540` plus its line-19 import, and `test_r1a_qualification.py:460-461` (`verify_g_trace`/G-trace retired by C-02.5);
   - `test_lint_and_registry.py:529` (the untraced SI `Mass` parameter is no longer refused, per C-02.5);
   - `test_lint_and_registry.py:789-791` (the `W1-F99` row-ID check is replaced by an unknown `ledger.role`, per C-02.3).

   No other R1 test may change.
2. **Mutant battery.** 41/42 are caught deterministically, including the new M4-6 of C-02.5. M6-1 is caught by the Verdict-2 witness. All 10 valid controls pass.
3. **R2 archive replay (Track 1, non-qualifying):**
   - every passing archived R2 R-mo model **(except `T3/rev/rep2/att1`)** stays accepted with **identical ledgers and identical observables (≤ 1e-12 relative)** [RC-8c, RC-v1-1];
   - **the only new refusal is `T3/rev/rep2/att1` (`A-13b`)**, which is the expected true positive;
   - false positives across the 66-model corpus are 0, and warnings (`A-12c`, `A-06d`) are counted but are not refusals;
   - the F3/rev att1 and att2 `math.json` files expose `+donor.f` and `−donor.f` respectively.
4. **P0 witnesses:**
   - `lambda` passes, while `"(lambda: 1)()"` still raises `ValueError`;
   - `--allow-pack` works in all commands;
   - nested-pack edits invalidate the cache;
   - a BOM is accepted;
   - `unit=` passes, while `unit="degC"` on an SI-typed parameter is refused;
   - `--override` works on a `unit=`-annotated parameter;
   - the StopTime cases behave as specified;
   - `explain` emits JSON.
5. **Compile-once witnesses.**
   - **Bit-identical results** (max |Δ| = 0.0) for: base, refined, changeable override, nonzero-to-zero override, equilibrium, `--stop-time`, `TerminateSimulation`, and phase-change event shifts.
   - **Structural override** takes the cold rebuild path, and a read-back mismatch is `RF-TOOLCHAIN`.
   - **Cache integrity:** a corrupted bundle is `RF-TOOLCHAIN`. A simulated concurrent-publish race recovers.
   - **`B-04` on the echo** honors waivers and multi-parameter bounds.
   - **Speed:** OMC wall time is cut by ≥ 60% uncontended at P = 1.
6. **`DATUM-REF` witnesses** (C-02.4).
7. **G-eq witnesses:**
   - schema-valid `math.json` for X1/rev, F3/rev att1/att2, X4/rev, F4/base and all R1 benchmarks;
   - `math.json` ⇔ native XML consistency on every Gate-A model;
   - X4 completeness (`when` events, initial conditions, asserts, Integer/Boolean parameters, no truncation);
   - provenance invariants;
   - the schema guard refuses mutated or truncated XML and JSON;
   - `physlab equations --override` evaluated values equal those of a cold rebuild.
8. **G-review witnesses:**
   - an M6-1 review marked `failed` gives `RF-TRACE`;
   - a tampered `math_sha256` gives `RF-TOOLCHAIN`;
   - with no review, R1 behaviour is unchanged;
   - `--require-review` gates acceptance.
9. **Neon's fresh exact-commit review of the Gate-A head:** **Pass**.

**Gate B** combines [N§5.2 Gate B] with these additions:
- E0 and the `MissingGround` and `FloatingSecondary` → `RF-DATUM` traps;
- the zero-Python diff recorded;
- the combined suite in a clean isolated checkout;
- kernel LOC verified;
- protected repos and the escrow verified untouched;
- Neon's fresh exact-commit review: **Pass**.

## C-08. Budget (OD-14)
- **Projection:** kernel ≈ 2,640–2,700 LOC. This is Neon's 2,651 (range 2,610–2,690), plus about 12 for `DATUM-REF` and port groups, about 15 for cache operations and pruning, and about 10 for receipt schema v2 and init-only evaluation. Dropping `check-relation` saves about 40.
- **Ceiling:** 2,850.
- **Outside the cap:** `review.py`, the TOML data, the pack, `r2/` and the tests.
- **Slice B target:** 0 Python LOC.
- **Priority:** simplicity takes precedence over line count.

## C-09. OD-10: qualification gate (owner decides at freeze)
**Recommendation of both participants**, reached independently and identically, is the **Q2 hybrid** of [N§7]:
- **Primary binding gate:** an absolute gate over 12–16 fresh, blinded families spanning Wave 1, R3a and cross-domain compositions. The families run counterbalanced in two halves (Opus ⇄ Neon), with a human spot-check. Thresholds:
  - 0 silent wrong acceptances under Verdict 1 + Verdict 2;
  - 100% of mutants, negatives and uncommon-valid probes;
  - base pass ≥ 90%, revision pass ≥ 85%, revision reuse ≥ 80%;
  - G-review false refusals ≤ 10%;
  - median phase ≤ 6.0 min, p90 ≤ 10.0 min, median verification ≤ 15 s/phase.
- **Calibration anchor:** a 4-family paired R-ode run, used **as a slate-difficulty calibration anchor only**.
- **Timing:** it runs after M-next-2, at a separate owner gate, under its own freeze.

## 9. Synthesis-decision outcomes and dissent record

| # | Topic | v1 outcome |
| --- | --- | --- |
| S1 | `convention` on observables | **Neon's dissent accepted:** `A-12c` warning, judged substantively by G-review. Opus withdraws the hard error. |
| S2 | StopTime | Opus's rule (annotation required in `simulate`), with RC-2b scoping. Accepted by Neon. |
| S3 | `math.json` placement | Separate file plus hash. Accepted by Neon, with RC-7 reconciliation. |
| S4 | `check-relation` | **Neon's dissent accepted: dropped.** Recorded as an owner-optional backlog item. |
| S5 | `DATUM-REF` | Adopted, with RC-1 galvanic islands. Accepted by Neon. |
| S6 | `connections` | Adopted, with an exact schema and `flow_direction`. Accepted by Neon. |
| S7 | `--mathml` | Optional, default off, part of the cache key. Accepted by Neon. |
| S8 | E0 oracles | Adopted. Accepted by Neon. |

**Open participant dissent: none.** Both of Neon's preserved dissents were adopted in v1, and Opus records no dissent of its own. **The decision remaining for the owner is OD-10**, with a joint recommendation of the hybrid in C-09.
