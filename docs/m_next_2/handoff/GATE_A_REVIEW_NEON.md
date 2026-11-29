# Gate A Independent Exact-Commit Review — Neon (M-next-2 Slice A)

- **Reviewer:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as independent, cross-model, fresh-context, non-author reviewer under Contract C-07 item 9 and Multiagent Framework v0.2.
- **Exact commit reviewed:** `8a05a63465c113152ae5ea8a4ac65ba8f16baacd` (verified via `git rev-parse HEAD` before starting; diff base `baabf05`).
- **Frozen contract verified untouched:** `docs/m_next_2/CONTRACT.md` blob `a20640a2e169dfb831ca4a8b840b7b25b6b3bbb9` matches `baabf05`.
- **Isolation compliance:** No Opus conversation/thread was read; no product code, tests, scripts, or other docs were modified; no off-limits paths (`r2/FREEZE_MANIFEST.json`, `.physlab_tmp/r2_escrow/`, `docs/r2_evaluation_report.md`, `docs/post_r2/`, `docs/m_next_1/`) or protected repositories were touched; Slice B was not started; all scratch probes ran strictly under `.physlab_tmp/m_next_2/neon_gate_a/`.

> **Prior-Endorsement Disclosure (Framework v0.2 `REVIEW-RECOVERY.md §1`, Contract C-01):**
> Neon co-designed the frozen M-next-2 contract (`neon_m2_r0_contract_proposal.md`), reviewed `CONTRACT_v0.md` (`neon_contract_review_v0.md`), and endorsed `CONTRACT.md` v1 after targeted re-review (`neon_contract_rereview_v1.md`). Because of this prior endorsement, every acceptance judgment below rests strictly on independent re-execution of the Gate-A witnesses, discriminating scratch-copy mutations, and direct live edge-case probes against commit `8a05a63465c113152ae5ea8a4ac65ba8f16baacd`.

---

## Overall Verdict: **PASS-WITH-REQUIRED-CHANGES**

The Slice A architecture and core implementation are strong: all 82 R1 + M-next-2 foundation tests pass, 41/41 deterministic mutants + 10/10 controls pass (with `M6-1` as Verdict-2 witness), the independent Track-1 replay reproduces 95/95 verified models at `max_rel = 0.0` with `R2/T3/rev/rep2/att1` (`A-13b`) as the sole new refusal and 0 false positives, the role/connector ledger reproduces 200/200 recorded R1 calls bit-for-bit (`max_rel = 0.0`) with zero domain class names in Python, compile-once cuts OMC wall time by **78.2%** uncontended at `P = 1`, and all 8 witness areas pass discriminating mutation tests.

However, live edge-case probes uncovered **five small, concrete `required` contract/fail-closed gaps (F-1 to F-5)** and **one factually inaccurate addendum note (A-6)**, alongside the **open owner decision on A-4 (kernel LOC ceiling: 3,158 vs 2,850)**. None of these indicates architectural or numerical failure, and all five code fixes are surgical (~30–40 LOC total, more than offset by clean deduplication candidates listed under A-4). Gate A should pass once F-1..F-5 and A-6 are resolved (with targeted re-verification) and the owner decides A-4.

---

## 1. Commands Re-Run and Independent Results

All commands were executed directly in `C:\Users\samee\Documents\physlab` at `HEAD = 8a05a63465c113152ae5ea8a4ac65ba8f16baacd`:

| Check | Exact Command | Independent Result |
| --- | --- | --- |
| Commit & custody check | `git rev-parse HEAD; git status --short; git rev-parse HEAD:docs/m_next_2/CONTRACT.md; git diff --name-only baabf05 HEAD -- r2/FREEZE_MANIFEST.json docs/r2_evaluation_report.md docs/post_r2 docs/m_next_1 tests/test_r1b2_ideal_gas.py` | `HEAD = 8a05a63465c113152ae5ea8a4ac65ba8f16baacd`; clean tree; contract blob `a20640a2e169dfb831ca4a8b840b7b25b6b3bbb9` unchanged; all off-limits paths and `test_r1b2_ideal_gas.py` have empty diff. |
| Domain-name scan (C-02.3) | `Select-String -Path physlab/*.py -Pattern "Modelica\.|PhysLab\.Pack|HeatCapacitor|..."` | **0 domain-specific class names or row IDs** in `physlab/*.py` (only generic `Modelica.`, `Modelica.Units.SI.`, and `Modelica.Constants.g_n` error text). |
| Kernel LOC count (C-08) | PowerShell line count across `physlab/*.py` | **3,158 kernel LOC** (`__init__.py` 3, `cli.py` 119, `equations.py` 221, `ledger.py` 467, `lint.py` 1,250, `omc.py` 398, `receipt.py` 436, `registry.py` 264) + `review.py` 104 (outside cap). Matches `GATE_A_REPORT.md` §4 exactly. |
| R1 + M-next-2 suites | `C:\Users\samee\miniconda3\python.exe -m unittest tests.test_lint_and_registry tests.test_r1a_qualification tests.test_r1b1_phase_change tests.test_r1b2_ideal_gas tests.test_m2_foundations -v` | **82/82 OK** in `311.436s` (exit 0). |
| Mutant battery (`simheat-use`) | `C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m unittest tests.test_r2_mutants -v` + `run_mutant_battery()` summary | **6/6 OK** in `15.047s` (exit 0); `controls=10 (True)`, `deterministic_mutants=41 (True)`, `verdict2=[{'id':'M6-1','lint_ok':True,'codes':[]}]`. |
| C-02.3 ledger identity | `C:\Users\samee\miniconda3\python.exe scripts/m2_ledger_identity.py check` | **`cases=100 calls=200 max_rel=0.000e+00 nonidentical=0`** (exit 0). |
| Compile-once speed witness | `C:\Users\samee\miniconda3\python.exe scripts/m2_speed.py run neon_new` && `compare old neon_new` | **OMC wall −78.2%** (`94.43 s → 20.61 s`, `36 → 6` launches, `0` launches on all 6 perturbed runs); **total wall −71.9%** (`125.76 s → 35.38 s`); `verdicts_equal: true`. |
| Track-1 R2 archive replay | `C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py run neon_head` && `diff base neon_head` | **100 models** (29 R1 + 71 archived R2 R-mo); **95/95 verified-both identical (`max_rel = 0.0`)**; `new_refusals = ['R2/T3/rev/rep2/att1']` (`RF-STRUCTURE`, `A-13b`); `new_accepts = []`; `nonidentical = []`; `wall_base_s = 2057.8 s → wall_head_s = 320.9 s`; warnings = `425 A-12c` + `2 A-06d` (`MB4_ClampedWallForced.mo: m_eff`, `R2/X2/rev/rep1/att1: t_stop`). |
| Discriminating mutations & edge-case probes | `.physlab_tmp/m_next_2/neon_gate_a/probe_mutations.py`, `probe_mutations_v2.py`, `mut_158.py` | **8/8 discriminating mutations caught** by their corresponding witnesses; 5 required gaps (F-1..F-5) and A-6 factual error reproduced live. |

---

## 2. Discriminating Mutations Tried (All 8 Areas)

To verify that the witnesses actually discriminate rather than pass vacuously, each area was mutated minimally in an isolated scratch copy (`.physlab_tmp/m_next_2/neon_gate_a/`) without altering the repository:

| Area | Minimal Scratch Mutation | Witness Run | Observed Failure (Proves Discrimination) |
| --- | --- | --- | --- |
| Item 1 (R1 / comparator isolation) | `registry.load_registry` forced to merge `comparator.toml` under `profile="teach"` | `tests.test_lint_and_registry.RegistryTests` | `rc=1`, `FAILED (failures=1)` (`teach` registry rejects Tier-C presence). |
| Item 2a (Mutants — `A-10b`) | Disable `if len(set(roots)) < len(roots):` → `if False:` in `lint.py:710` | `r2.mutants.run_mutant_battery()` (`simheat-use`) | `rc=1`; `M6-2` escaped (`caught: False, refusal: None`). |
| Item 2b (Mutants — `A-12b` M4-6) | Disable `if abs(si_val - have) > ...:` → `if False:` in `lint.py:1085` | `r2.mutants.run_mutant_battery()` (`simheat-use`) | `rc=1`; `M4-6` escaped (`caught: False, refusal: None`). |
| Item 2c (Mutants — `rule_outputs` M6-4) | Disable observable-instance check in `lint.py:816` | `r2.mutants.run_mutant_battery()` (`simheat-use`) | `rc=1`; `M6-4` escaped (`caught: False, refusal: None`). |
| Item 3 (Ledger identity) | Perturb `friction` multiplier `1.0 → 0.99` in `ledger.py:278` | `scripts/m2_ledger_identity.py check` | `rc=1`; multiple FHF cases flagged `nonidentical` (e.g. `R2/F1/rev/rep2/att1` thermal residual `5.44e-4 → 11.27`). |
| Item 4 (P0 — `unit=` SI guard) | Disable `(attr == "unit" and (scale != 1.0 or offset != 0.0))` in `lint.py:579` | `StaticWitnesses.test_unit_attributes_on_parameters` | `rc=1`, `AssertionError: None != 'RF-BINDING' : ('(unit="degC")', [])`. |
| Item 5 (Cache integrity) | Bypass SHA-256 verification in `omc._load_bundle` | `CompileOnceWitnesses.test_cache_integrity_and_publish_race` | `rc=1`, `FAILED (failures=1)` (corrupt `.exe` no longer raised `CacheError`). |
| Item 6 (`DATUM-REF`) | Replace `row.get("port_groups") or [ports]` with `[ports]` in `lint.py:932` | `StaticWitnesses.test_datum_ref_galvanic_islands` | `rc=1`, `AssertionError: None != 'RF-DATUM' : []`. |
| Item 7 (`G-eq` schema guard) | Disable empty-equation guard in `equations.py:57` | `GeqAndReviewWitnesses.test_schema_guard_and_override_values` | `rc=1`, `AssertionError: CacheError not raised`. |
| Item 8 (`G-review` hash binding) | Skip `inputs_sha256` verification in `receipt.attach_review` | `GeqAndReviewWitnesses.test_g_review_binding` | `rc=1`, `FAILED (failures=1)` (tampered `math_sha256` no longer refused `RF-TOOLCHAIN`). |

---

## 3. Per-Item Review Findings (Gate A Items 1–8 & C-02/C-03/C-04/C-06)

### Item 1 — R1 regression & listed R1 test edits: **PASS**
- Inspected every hunk of `git diff baabf05 8a05a63 -- tests/test_lint_and_registry.py tests/test_r1a_qualification.py tests/test_r1b1_phase_change.py tests/test_r1b2_ideal_gas.py`.
- Every hunk corresponds strictly to a listed contract update (`RC-4c` comparator `profile=`, `RC-3` `test_r1b1:86`, `RC-v1-1` `test_lint_and_registry:19,534-540` & `test_r1a:460-461`, `C-02.5` `test_lint_and_registry:529`, `C-02.3` `test_lint_and_registry:789-791`) or Addendum **A-1** (`test_r1b1:186-190`). `test_r1b2_ideal_gas.py` has 0 diff. All 66 R1 tests pass.
- No findings on Item 1.

### Item 2 — Mutant battery: **PASS**
- Re-ran `tests/test_r2_mutants.py` under `simheat-use`: 6/6 OK; 41/41 deterministic mutants caught (including re-targeted `M4-6`), 10/10 valid controls pass, `M6-1` cleanly separated as `verdict=2`.
- `tests/test_m2_foundations.py::test_od8_replacement_rules_and_warnings` verifies exact rule attributions (`M3-5: A-10b`, `M6-2: A-10b`, `M6-4: A-12`, `M4-6: A-12b`) and non-refusing advisories (`A-06d`, `A-12c`).
- No findings on Item 2.

### Item 3 — Track-1 R2 replay & C-02.3 ledger dispatch: **PASS**
- Re-ran full 100-model replay (`neon_head`) and `m2_ledger_identity.py check`: 95/95 verified-both models have `max_rel = 0.0`, 200/200 ledger calls match bit-for-bit, `R2/T3/rev/rep2/att1` is the sole new refusal (`A-13b RF-STRUCTURE`), 0 false positives, and `F3/rev` `att1`/`att2` expose `+donor.f` and `−donor.f`.
- Verified `physlab/ledger.py` dispatches strictly by `ledger.role` (`storage`, `transfer`, `transducer`, `boundary`, inert roles) and connector metadata, loads `[floors]` from TOML, iterates energy families dynamically (including S6 at `receipt.py:408-409`), fails closed with `ValueError` on unknown roles (`ledger.py:334-335`), and contains zero domain class names. Manual trace of all Slice-B R3a roles (`Capacitor`, `Inductor`, `Transformer`, `Resistor`, switches/diodes, `IdealTransformer`, `TranslationalEMF`, `Ground`, `ConstantVoltage`) confirms readiness for the zero-Python Slice-B test.
- Note: Removing unused `mass = "$.m"` from `PhysLab.Pack.PhaseChangeBody` in `physlab/allowlist.toml` is sound (a closed solid/liquid block has no mass-flow ports; the old R1 `rid` branch ignored that key).
- No findings on Item 3.

### Item 4 — P0 fixes & C-06 Error Precedence: **PASS-WITH-REQUIRED-CHANGES (F-1)**

- **F-1 [`required`] — C-06 17-level refusal precedence is not enforced in `LintReport.refusal`**
  - **File & line:** `physlab/lint.py:1206-1208` (and rule ordering across `physlab/lint.py:518-568`, `physlab/lint.py:1148-1185`).
  - **Failure scenario (reproduced live):** `report()` returns `errs[0].refusal` (first finding appended) instead of the highest-priority refusal code per Contract C-06 / `[N§5.3]`:
    1. Model `PrecA1` had both a dangling port (`A-10 RF-PORT`, level 8) and a missing mandatory modifier (`A-07 RF-MODIFIER-MISSING`, level 5). `lint_source` returned `refusal = "RF-PORT"` instead of `"RF-MODIFIER-MISSING"` because `rule_ports` runs before `rule_component`.
    2. Model `PrecA2` (missing `experiment(StopTime=...)` in `simulate` mode, missing `__multiphysics`, and an init error) had findings `[('A-11a', 'RF-INIT'), ('A-12', 'RF-TRACE'), ('A-13b', 'RF-STRUCTURE')]` and returned `refusal = "RF-INIT"` (level 9) instead of `"RF-STRUCTURE"` (level 3) because `A-13b` runs last at `lint.py:563-568`.
    3. In `_layer_b`, `B-02 RF-FLAT` (level 11, lines 1149/1153) is appended before `B-03 RF-CUSTODY` (level 2, line 1159), `B-04 RF-BOUND` (level 6, line 1161), `B-05 RF-PORT` (level 8, line 1170), and `B-07 RF-INIT` (level 9, line 1182).
  - **Required fix:** Define the C-06 priority rank table (levels 1–16; level 17 Verdict-2 `RF-TRACE` is already handled last in `receipt.py:190-192,424-425`) and select `min(errs, key=lambda f: rank[f.refusal]).refusal` in `lint.py:1207` (verifying all R1 + mutant tests remain green).

- **F-7a [`advisory`] — `A-06d` unused-parameter scan misses connection array subscripts**
  - **File & line:** `physlab/lint.py:586-590` and `physlab/lint.py:691`.
  - **Failure scenario:** Because `rule_ports` overwrites `self.pm.connections` with integer-expanded `canon_conns` before `rule_unused` runs, and `rule_unused` does not scan connection endpoints or loop bodies, an integer parameter used solely as an array index in `connect(a[k].port, b.port)` would trigger a false `A-06d` warning (non-refusing).

### Item 5 — Compile-once, cache semantics, and B-04 echo: **PASS (advisories F-6, F-7b/c)**
- All 8 bit-identity cases (`max |Δ| = 0.0`), structural override cold rebuild, read-back mismatch (`RF-TOOLCHAIN`), corrupt bundle (`RF-TOOLCHAIN`), publish-race recovery, `prune_cache` behavior, and speed cut (**−78.2%** OMC wall, 0 launches on perturbed runs) verified independently.
- **F-6 [`advisory`, coupled with Addendum A-6]** — See A-6 below: `cond.G` and `pipe.dpNominal` *are* present in `_init.xml` and `-output` echo; the actual `resolved_bounds` (`physlab/lint.py:1116-1124`) limitations are (i) `"T.start"` bounds are static-A-08-only because `_init.xml`/echo stores state `T`, not key `"T.start"`, and (ii) `if k in cenv:` requires every multi-parameter bound key `k` in TOML to match a scalar parameter name in `cenv` (relevant for Slice B `Transformer`: key `L1*L2 > M**2` on `M`).
- **F-7b [`advisory`] — `mathml=True` missing from `required` artifact check**
  - **File & line:** `physlab/omc.py:333-334`.
  - **Failure scenario:** If `compile_model(..., mathml=True)` produces `_dae_flat.xml` and `.exe` but `dumpXMLDAE(..., addMathMLCode=true)` silently fails to write `<M>_dae_flat_mathml.xml`, `built` is still recorded as `True` and cached. Include `f"{model}_dae_flat_mathml.xml"` in `required` when `mathml=True`.
- **F-7c [`advisory`] — Corrupt cache directory missing `manifest.json` triggers a wasted OMC compile before failing closed**
  - **File & line:** `physlab/omc.py:304,339-343`.
  - **Failure scenario (reproduced live):** When `cache/<key>/` exists without `manifest.json`, `compile_model` misses the `(final / "manifest.json").is_file()` check, runs a full OMC build in `.tmp-*`, fails `os.rename`, cleans up `.tmp-*`, and then raises `CacheError`. It *does* fail closed (no silent overwrite), but checking `if final.exists(): return _load_bundle(final)` fails closed immediately.

### Item 6 — `DATUM-REF` galvanic islands: **PASS-WITH-REQUIRED-CHANGES (F-2)**

- **F-2 [`required`] — `rule_reference` merges distinct `reference_required` connector families into a single default group**
  - **File & line:** `physlab/lint.py:919-935`.
  - **Failure scenario (reproduced live):** Contract C-02.4 specifies: *"The default is a single group containing all of the component's active ports **of that connector family**... every island **of a `reference_required` family** must contain a `reference_node` port."* In `lint.py:928-935`, `need` collects every `reference_required` connector across all families, and `row.get("port_groups") or [ports]` places all of a component's `need` ports into one union-find group regardless of family. In our live probe `MultiFamDatum` (a 4-port coupler with `TPinA` of family `fama` and `TPinB` of family `famb`, no `port_groups`, grounded only on `fama` while `famb` floats), `lint_source` returned `ok=True, refusal=None` instead of `RF-DATUM`.
  - **Required fix:** Group `ports` by connector `family` when building the default port group (and intersect each explicit `port_groups` entry per family), ~3 LOC.
- **F-7d [`advisory`] — `rule_reference` does not handle `array = true` ports on `reference_required` connectors**
  - **File & line:** `physlab/lint.py:930-938`.
  - **Failure scenario:** If a future component declares an array port (`array = true`) on a `reference_required` connector, `self.pm.connections` stores `comp.ports[1]` while `reference` keys `comp.ports`, so `a in reference` is `False` and connections would not union. (Not triggered by Wave-1 or R3a `Pin`.)

### Item 7 — `G-eq` (`physlab-math/1` and `physlab equations`): **PASS-WITH-REQUIRED-CHANGES (F-3, F-4)**

- Verified schema validity, XML consistency, `F3/rev` `+donor.f` / `−donor.f` sign resolution, `X4/rev` completeness, closed `origin` enum (`llm_derived` never emitted), `--mathml` output, and dependent-parameter evaluation under `--override` (`G_base = 2.0 → G_eff = 6.0, wall.G = 6.0`).

- **F-3 [`required`] — Fail-closed schema guard leaks unhandled `TypeError` and `ET.ParseError` in `build_math` / `extract_equations`**
  - **File & line:** `physlab/equations.py:72-77`, `physlab/receipt.py:237`.
  - **Failure scenario (reproduced live):** Contract C-03.2 RC-5 requires *"an `"equations"` list in `*_info.json`... A missing required element or a parse failure is `RF-TOOLCHAIN`."*
    1. Mutating `_info.json` so `"equations": null` passes `equations.py:74` and crashes at line 132 with `TypeError: 'NoneType' object is not iterable`.
    2. Truncating `_init.xml` crashes at `equations.py:77` with `xml.etree.ElementTree.ParseError`.
    3. Because `extract_equations` (`receipt.py:237`) catches only `(_Refused, CacheError)`, both crash `physlab equations` unhandled instead of returning `RF-TOOLCHAIN`.
  - **Required fix:** Check `isinstance(info, dict) and isinstance(info_eqs, list)` (raising `CacheError`) and wrap `ET.parse(bundle.file("_init.xml"))` in `try/except (OSError, ET.ParseError)` raising `CacheError`.

- **F-4 [`required`] — `extract_equations` (`physlab equations`) omits `provenance.effective_sha256`, skips override lint/bound validation, and skips `allow_pack` custody check**
  - **File & line:** `physlab/receipt.py:218-236`.
  - **Failure scenarios (reproduced live):**
    1. `extract_equations(B1_DampedThermal.mo, overrides={"G_cond": -1.0})` returned `{"ok": True, "refusal": None}` with `G_cond = -1.0`, violating `G >= 0` (`A-08` / `B-04`), because `extract_equations` never runs Layer A on `revised` or `resolved_bounds` on the echo.
    2. `extract_equations` omits `effective_sha256` from `math["provenance"]` (only sets `model_sha256`), inconsistent with `run_verified_simulation` (`receipt.py:270`) and `[N§2.3]` / `[RC-v1-3]`.
    3. `extract_equations(B1_DampedThermal.mo, extra_mo_files=[PACK_PACKAGE_MO], allow_pack=False)` returned `{"ok": True}` instead of `RF-CUSTODY`, bypassing the custody guard enforced in `run_verified_simulation` (`receipt.py:296-297`).
  - **Required fix:** Enforce `if extras and not allow_pack: raise _Refused("RF-CUSTODY", ...)`, always populate `effective_sha256` in `provenance` (from `revised` when overridden, else `source`), and run Layer-A + `resolved_bounds` validation on overrides (ideally sharing a single helper with `run_verified_simulation` to also reduce kernel LOC).

- **F-7e [`advisory`] — Parenthesized negated alias binding in `equations.py`**
  - **File & line:** `physlab/equations.py:101-102`.
  - **Failure scenario (reproduced live via synthetic XML):** Checking `(v["binding"] or "").startswith("-")` before stripping outer parentheses parses a hypothetical `(-cap.T)` as `sign: 1, target: "-cap.T"`. A scan across all cached `*_dae_flat.xml` files confirmed OMC 1.27.1 emits `-var` without outer parentheses, so this does not fire today, but stripping outer whitespace/parens before checking the leading `-` is a 1-line hardening win.

### Item 8 — `G-review` & Receipt `physlab-receipt/2`: **PASS-WITH-REQUIRED-CHANGES (F-5)**
- Verified `physlab-receipt/2` keys (`math`, `auto_graph`, `auto_params`, `horizon_override`, `review`, `effective_sha256` always populated, `code_sha256` includes `equations.py` and excludes `review.py`), `M6-1` `failed → RF-TRACE`, tampered `math_sha256 → RF-TOOLCHAIN`, unchanged R1 behavior without review, `--require-review → pending_review`, and AST-verified that core kernel modules never import `physlab.review` while `cli.py` imports it lazily inside the subcommand.

- **F-5 [`required`] — CLI `simulate` / `equilibrium` omits `run_dir` from stdout JSON (and lacks `--work-dir`), breaking CLI `review-packet` / `bind-review` invocation**
  - **File & line:** `physlab/cli.py:101-115`.
  - **Failure scenario (reproduced live):** Running `python -m physlab.cli simulate B1_DampedThermal.mo --stop-time 1.0 --require-review` writes `<run_dir>/receipt.json`, `math.json`, and `<M>_dae_flat.xml` inside a random `.physlab_tmp/verified-<rand>/` directory, then prints only `['answers', 'math', 'receipt_sha256', 'refusal', 'verdict', 'verdict_lesson', 'verdict_physical']` (exit code 1). A host workflow using the C-04 CLI (`physlab simulate --require-review` → `physlab review-packet <run_dir> --prompt <file>` → `physlab bind-review <run_dir> <review.json>`) has no deterministic way to discover `<run_dir>`, and `--out` only copies `receipt.json` (not `math.json`).
  - **Required fix:** Surface `"run_dir"` in the `cli.py` stdout summary (keeping `run_dir` strictly *outside* `receipt.json` so `receipt_sha256` determinism is preserved) and/or accept `--work-dir` on `simulate`/`equilibrium`.

---

## 4. Positions on Contract v1.1 Addendum (A-1 to A-7)

| Item | Position | Severity | Reasoning & Evidence |
| --- | --- | --- | --- |
| **A-1** (`test_r1b1:186-190`) | **ACCEPT** | `advisory` | Genuine omission from `[RC-v1-1]`. C-02.6 explicitly makes pack envelope bounds (`T_min`/`T_max`/`V_min`/`V_max`) optional with defaults, contradicting the old test's assertion that every declared SI parameter has no default. The updated test (`mandatory ∪ optional`, physical params without defaults, envelope bounds with defaults) is faithful and stricter. |
| **A-2** (`self_short_ok` on `W1-P02`) | **ACCEPT** | `advisory` | Already specified as an allowed TOML exemption in `[N§1.4]`. Zero Python; preserves 100% mutant catch (`M3-5`, `M6-2`, and electrical short-circuits) while admitting the legitimate constant-volume rigid-bulb idiom (`I416_RigidBulb`, `MB1`, `MB2`). |
| **A-3** (`unit=` on `SI.*` vs `Real`) | **ACCEPT** | `advisory` | Verified OMC 1.27.1 / MSL 4.1.0 constraint (`Modelica.Units.SI.*` declares `final unit`). Layer-A rules match C-02.1 item 4 verbatim; `--override` on a `unit=`-annotated `Real` parameter passes live. |
| **A-4** (**C-08 LOC ceiling — OWNER DECISION**) | **OPEN (Owner Decision); technical view below** | `required` (gate-open until owner decides) | Kernel is **3,158 LOC** vs **2,850 ceiling** (+308). See detailed technical analysis and concrete simplification candidates below. |
| **A-5** (`simheat-use` interpreter for `test_r2_mutants`) | **ACCEPT** | `advisory` | Verified live: `test_r2_mutants` imports the R2 escrow/evaluator requiring `numpy`, pinned to `simheat-use` in `r2/FREEZE_MANIFEST.json`. |
| **A-6** (`B-04` on the echo) | **REJECT / AMEND wording** | `required` (doc accuracy) | **Factually inaccurate on `B1` `cond.G`.** Live probes (`probe_mutations.py` & `probe_mutations_v2.py`) prove that in `B1_DampedThermal` `cond.G` is `noAlias` in `_init.xml` and **is** present in both `-output` echo and `init` (`vals["cond.G"] == 0.4`), and in `B3_HeatedPipeFHF` all four `pipe.{dpNominal,dpLaminar,V_flowNominal,V_flowLaminar}` keys are present in `init`. Amend A-6 to state the actual nuances: static A-08 runs first on authored overrides; B-04 on the echo backstops `<inst>.<param>` keys present in `init`; `"T.start"` bounds remain static-A-08-only; multi-parameter B-04 bounds must be keyed on a parameter present in `cenv`. |
| **A-7** (`CoefficientOfHeatTransfer` unmapped in `[si_types]`) | **ACCEPT** | `advisory` | Verified necessary to keep 0/71 false positives on archived R2 `H3/{base,rev}/rep1/att1` (which traced `h_c` in `"1"` before `"W/(m2.K)"` existed). Keeping `"W/(m2.K)"` in `[units]` allows exact traces in new models. Advisory: map `CoefficientOfHeatTransfer = "W/(m2.K)"` once legacy R2 replay compatibility is no longer required. |

### Technical View on Addendum A-4 (Kernel LOC Ceiling — Owner Decision)

1. **Why the kernel reached 3,158 LOC (vs 2,640–2,700 projection / 2,850 ceiling):**
   - Verified exact raw line counts: `lint.py` 1,250 (+57), `ledger.py` 467 (+26), `receipt.py` 436 (+101), `omc.py` 398 (+172), `registry.py` 264 (+25), `equations.py` 221 (+221), `cli.py` 119 (+61), `__init__.py` 3 (0) = **3,158 LOC** (+663 vs 2,495 baseline). `review.py` is 104 LOC (outside cap); `physlab/pack/**` is 79 / 300 LOC.
   - The overrun is **structural, not bloat**: our pre-implementation projections underestimated `equations.py` (221 vs 130, due to RC-6b `connections[]`, signed alias chains, `termination_events`, `--solver`, RC-5 fail-closed guard, and `check_invariants`), `omc.py` (398 vs 275, due to full RC-5 cache manifest/SHA/race/prune + retained R1 `simulate_model`), `receipt.py` (436 vs 340, due to retained `_native_run` hook, `extract_equations`, `attach_review`, `_auto`, `_read_back`, `horizon_override`), and `lint.py` (1,250 vs 1,148, due to `DATUM-REF`, `rule_unit_attr`, `rule_unused`, `resolved_bounds`, `A-10b`, `A-13b`).
   - Code quality is genuinely high and readable; no lines look artificially padded, and forcing a 308-LOC cut would either require readability-destroying compression (contrary to OD-14) or dropping contract-mandated guarantees.

2. **Concrete, readability-preserving simplification candidates (zero scope cuts, ~65–85 LOC net savings):**
   - **S-1 (~25–35 LOC):** Deduplicate `_connection_sets` (`equations.py:170-193`) and `_groups` (`ledger.py:62-86`) via one shared union-find helper.
   - **S-2 (~20–30 LOC):** Deduplicate effective-source / pack-custody / override-linting setup between `extract_equations` (`receipt.py:207-240`) and `run_verified_simulation` (`receipt.py:290-335`) into one helper — this **simultaneously fixes Finding F-4** and reduces LOC.
   - **S-3 (~15–20 LOC):** Consolidate the four separate `_init.xml` `ET.parse` loops (`omc.py:386-398`, `receipt.py:53-56`, `receipt.py:105-107`, `equations.py:77-84`) into one `read_init_xml(path)` helper in `omc.py` (also helps fix Finding F-3 cleanly).
   - *(Accounting note, if the owner prefers option (c) boundary refinement without cutting features: `cli.py` (119 LOC) is CLI/UI dispatch rather than verification kernel logic; excluding `cli.py` would put the pure verification kernel at 3,039 LOC — still above 2,850, confirming the ceiling itself needs adjustment.)*

3. **Neon's technical recommendation to the owner:**
   - Apply **light simplification (S-1, S-2, S-3)** alongside fixes **F-1..F-5** (net result ≈ **3,110–3,140 LOC**), and **raise the M-next-2 kernel ceiling to `3,200 LOC`** while keeping the **Slice B = `0 Python LOC`** falsifiable target strictly enforced.
