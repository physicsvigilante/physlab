# Gate A Targeted Re-Review — Neon (M-next-2 Slice A)

- **Reviewer:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as independent, cross-model, fresh-context, non-author reviewer under Contract C-07 item 9 and Multiagent Framework v0.2.
- **Exact commit reviewed:** `28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed` (verified via `git rev-parse HEAD` before starting; prior reviewed head `8a05a63465c113152ae5ea8a4ac65ba8f16baacd`; diff reviewed: `git diff bea8206c 28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`).
- **Frozen contract verified untouched:** `docs/m_next_2/CONTRACT.md` blob `a20640a2e169dfb831ca4a8b840b7b25b6b3bbb9` matches `baabf05`.
- **Owner decision recorded (A-4):** M-next-2 kernel ceiling is **3,200 LOC**; Slice B target remains strictly **0 Python LOC**.
- **Isolation compliance:** No Opus conversation/thread was read; no product code, tests, scripts, or other docs were modified; no off-limits paths (`r2/FREEZE_MANIFEST.json`, `.physlab_tmp/r2_escrow/`, `docs/r2_evaluation_report.md`, `docs/post_r2/`, `docs/m_next_1/`, `tests/test_r1b2_ideal_gas.py`) or protected repositories were touched; Slice B was not started; all scratch break-probes ran strictly under `.physlab_tmp/m_next_2/neon_gate_a_rereview/`.

> **Prior-Endorsement Disclosure (Framework v0.2 `REVIEW-RECOVERY.md §1`, Contract C-01):**
> Neon co-designed the frozen M-next-2 contract (`neon_m2_r0_contract_proposal.md`), reviewed `CONTRACT_v0.md`, endorsed `CONTRACT.md` v1 after targeted re-review (`neon_contract_rereview_v1.md`), and authored the first-round Gate-A review (`docs/m_next_2/handoff/GATE_A_REVIEW_NEON.md`, commit `bea8206c`). Because of these prior endorsements, every closure judgment below rests strictly on independent code inspection of the exact diff, independent re-execution of the Gate-A suites and Track-1 replay, and adversarial break-probes run directly against commit `28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`.

---

## Final Verdict: **PASS**

**Gate A item 9 is satisfied.** All five required findings (**F-1** through **F-5**), the required documentation amendment (**A-6**), all four accepted advisories (**F-7a/b/c/e**), and all three simplifications (**S-1** through **S-3**) are cleanly resolved and held up under adversarial break-probes. Opus's documented disagreement on **F-7d** (array ports on `reference_required` connectors) is mathematically and empirically verified to be strictly **fail-closed** (never fail-open), and is accepted as a recorded limitation in amended **A-6**. Addendum clarifications **A-8** and **A-9** are accepted. All Gate-A regressions remain green (**89/89** R1 + M-next-2 foundation tests, **6/6** mutant battery under `simheat-use`, **200/200** ledger identity at `max_rel = 0.0`, **95/95** Track-1 replay identical at `max_rel = 0.0` with `R2/T3/rev/rep2/att1` as the sole new refusal and **0** refusal-code changes against `8a05a63`). Kernel LOC is **3,193** (≤ 3,200 owner ceiling; 0 domain-specific class names in Python).

Only four minor, non-blocking `advisory` observations (**N-1** to **N-4**) are noted below; none blocks Gate A.

---

## 1. Commands Re-Run and Independent Results

All commands were executed directly in `C:\Users\samee\Documents\physlab` at `HEAD = 28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`:

| Check | Exact Command | Independent Result |
| --- | --- | --- |
| Commit, custody & off-limits | `git rev-parse HEAD; git status --short; git rev-parse HEAD:docs/m_next_2/CONTRACT.md; git diff --name-only baabf05 HEAD -- r2/FREEZE_MANIFEST.json docs/r2_evaluation_report.md docs/post_r2 docs/m_next_1 tests/test_r1b2_ideal_gas.py` | `HEAD = 28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`; clean tree; contract blob `a20640a2e169dfb831ca4a8b840b7b25b6b3bbb9` unchanged; empty diff on all off-limits paths. |
| Kernel LOC count (A-4) | Python raw line count across `physlab/*.py` | **3,193 kernel LOC** (`__init__.py` 3, `cli.py` 129, `equations.py` 214, `ledger.py` 467, `lint.py` 1,247, `omc.py` 403, `receipt.py` 460, `registry.py` 270) + `review.py` 104 (outside cap). Within **3,200** owner ceiling (7 LOC headroom). |
| Domain-name scan (C-02.3) | `Select-String -Path physlab\*.py -Pattern "Modelica\.|PhysLab\.Pack|HeatCapacitor|..."` | **0 domain-specific class names** in `physlab/*.py` (only generic `Modelica.`, `Modelica.Units.SI.`, and `Modelica.Constants.g_n` error text). |
| R1 + M-next-2 suites | `C:\Users\samee\miniconda3\python.exe -m unittest tests.test_lint_and_registry tests.test_r1a_qualification tests.test_r1b1_phase_change tests.test_r1b2_ideal_gas tests.test_m2_foundations -v` | **89/89 OK** in `308.683s` (66 R1 + 23 M-next-2 foundation tests, including all 7 `ReviewFollowUp*` witnesses; exit 0). |
| Mutant battery (`simheat-use`) | `C:\Users\samee\miniconda3\envs\simheat-use\python.exe -m unittest tests.test_r2_mutants -v` | **6/6 OK** in `12.962s` (41/41 deterministic mutants, 10/10 valid controls, M6-1 Verdict-2 witness; exit 0). |
| C-02.3 ledger identity | `C:\Users\samee\miniconda3\python.exe scripts/m2_ledger_identity.py check` | **`cases=100 calls=200 max_rel=0.000e+00 nonidentical=0`** (exit 0). |
| Track-1 R2 archive replay | `C:\Users\samee\miniconda3\python.exe scripts/m2_replay.py run neon_rr` + `diff base neon_rr` + `diff head neon_rr` | **100 models**; **95/95 verified-both identical (`max_rel = 0.0`)**; `new_refusals = ['R2/T3/rev/rep2/att1']` (`RF-STRUCTURE`); `new_accepts = []`; `nonidentical = []`; **0 refusal-code changes vs `8a05a63`** (`ref_diffs_vs_head = []`); warnings unchanged (**425 `A-12c`**, **2 `A-06d`**); `wall_base_s = 2057.8 s → wall_head_s = 231.6 s`. |
| Opus reproduction probe | `C:\Users\samee\miniconda3\python.exe .physlab_tmp\m_next_2\opus_rereview\probe_neon_claims.py` | Confirmed live: `F-1: RF-MODIFIER-MISSING`, `F-2: RF-DATUM`, `F-3a/b: CacheError`, `F-4a: RF-BOUND`, `F-4b: RF-CUSTODY`, `F-4c: true`, `A-6: cond.G_in_init_starts=false, cond.G_in_echo=true (0.4), cond.G_in_values=true`. |
| Neon adversarial break-probes | `C:\Users\samee\miniconda3\python.exe .physlab_tmp\m_next_2\neon_gate_a_rereview\probe_break_fixes.py` | Exercised Layer-A/Layer-B mixed precedence + ties, explicit cross-family `port_groups`, 6 malformed `_info.json`/`_init.xml` shapes + 3 end-to-end `extract_equations` corrupt-cache/forged-manifest runs, structural/NaN/mathml overrides in `extract_equations`, CLI `simulate`/`equilibrium` `--work-dir` + `receipt_sha256` invariance + failed `bind-review` + outside-sandbox refusal, loop-body subscripts, 4 parenthesized alias forms, and `F-7d` fail-closed behavior. Every fix held. |

---

## 2. Closure Status by Finding, Addendum Item, and Simplification

| Item | Closure Status | Verification & Adversarial Break-Tests |
| --- | --- | --- |
| **F-1** (C-06 precedence) | **CLOSED** | Verified `registry.PRECEDENCE` (`physlab/registry.py:25-29`) is an exact bijection onto `REFUSAL_CODES` (20 codes) matching Contract C-06 / `[N§5.3]` levels 1–16 verbatim, and `lint.py:1203` uses stable `min(errs, key=lambda f: PRECEDENCE.get(f.refusal, 99))` (ties keep rule order). Verified live: `PrecA1` (`RF-PORT` before `RF-MODIFIER-MISSING` → `RF-MODIFIER-MISSING`), `PrecA2` (`RF-INIT`/`RF-TRACE` before `RF-STRUCTURE` → `RF-STRUCTURE`), level-5 tie (`RF-BINDING` before `RF-MODIFIER-MISSING` → `RF-BINDING`), and **two Layer-B mixed cases** (`B-02 RF-FLAT` appended before `B-03 RF-CUSTODY` → `RF-CUSTODY`; `B-02 RF-FLAT` appended before `B-04 RF-BOUND` → `RF-BOUND`). Confirmed 0 refusal-code regressions across the 100-model corpus. |
| **F-2** (`DATUM-REF` per family) | **CLOSED** | Verified `lint.py:920-941` builds `ports = {port_name: family}` and splits both the default group (`[list(ports)]`) and every explicit `port_groups` entry per connector family (`for fam in set(ports.values())`). Verified live on `MultiFam` default group (`RF-DATUM`, passes when `famb` grounded) **and** on an adversarial explicit `port_groups = [["a1", "b1"], ["a2", "b2"]]` intentionally mixing families (`RF-DATUM` on `['r.n', 'r.p', 'x.b1', 'x.b2']`). Empty family intersections do not raise `IndexError`. |
| **F-3** (`_info.json`/`_init.xml` fail-closed) | **CLOSED** | Verified `equations.py:73-80` validates `isinstance(info_eqs, list) and all(isinstance(e, dict) for e in info_eqs)` catching `(OSError, ValueError, KeyError, TypeError)` → `CacheError`, and routes `_init.xml` through `omc.init_variables` (`omc.py:387-392`) catching `(OSError, ET.ParseError, KeyError)` → `CacheError`. Broke-tested 6 shapes (`equations: null`, `equations: [1, 2]`, top-level `[]`, invalid JSON, truncated `_init.xml`, `<ScalarVariable>` missing `name`): all 6 raise `CacheError`. Verified end-to-end via `extract_equations` on both SHA-mismatched cache **and** forged-manifest caches (`equations: null` and truncated `_init.xml`): all 3 return `{"ok": False, "refusal": "RF-TOOLCHAIN"}` cleanly without unhandled exceptions. |
| **F-4** (`equations` shared path) | **CLOSED** | Verified `extract_equations` (`receipt.py:253-292`) shares `_extras`, `_author`, `_read_back`, and `_echo_bounds` with `run_verified_simulation`. Verified live: out-of-bound override `G_cond=-1.0` → `RF-BOUND`; `extra_mo_files=[PACK_PACKAGE_MO], allow_pack=False` → `RF-CUSTODY`; `provenance.effective_sha256` always present (equals `model_sha256` without overrides, differs with overrides); `resolved_bounds` echo violation → `RF-BOUND`; bad/NaN overrides → `RF-TOOLCHAIN`; `mathml=True` with changeable override works; **structural override** on `F3/rev/rep1/att1` (`m=0.0`) takes cold rebuild (`rebuild=True`, `read_back=0.0`, `effective_sha256 != model_sha256`). |
| **F-5** (CLI `--work-dir` & `run_dir`) | **CLOSED** | Verified `cli.py:40,108-123` and `receipt.py:298,313-318`. Verified end-to-end via subprocess CLI: `simulate --require-review --work-dir <sandbox>` returns `pending_review` (exit 1) and prints `run_dir` under `<sandbox>`; `run_dir` is absent from `receipt.json`; **`receipt_sha256` is bit-identical across two distinct `--work-dir` directories** (`af70ff294170...`); `review-packet` → `bind-review` works for both `verified` (`accepted`, exit 0) and `failed` (`refused`, `RF-TRACE`, exit 1); `equilibrium --work-dir <sandbox>` on `B3_HeatedPipeFHF.mo` returns `accepted` (exit 0) with `run_dir` inside `<sandbox>`; `--work-dir` outside `SANDBOX_ROOT` refuses `RF-TOOLCHAIN` with `run_dir: null` and creates no outside directory. |
| **F-6** (`T.start` & multi-param B-04 keys) | **CLOSED** | Documented accurately in amended Addendum **A-6** items (ii) and (iii) (`T.start` bounds are A-08-only; multi-parameter bounds must be keyed on a scalar parameter present in `cenv`, binding Slice B `Transformer` to key `L1*L2 > M**2` on `M`). |
| **F-7a** (`A-06d` connect subscripts) | **CLOSED** | Verified `lint.py:591,614` records `self.raw_connections` before canonicalization and scans both `self.raw_connections` and `pm.loops` connection bodies. Verified live for both top-level `connect(cond[k_tap]...)` and a parameter used solely inside a `for`-loop body `connect(...)` subscript (0 `A-06d` advisories). |
| **F-7b** (`mathml=True` required artifact) | **CLOSED** | Verified `omc.py:334` appends `f"{model}_dae_flat_mathml.xml"` to `required` when `mathml=True`, and `test_f7b_f7c_mathml_bundle_and_manifestless_entry` passes. |
| **F-7c** (manifest-less cache entry) | **CLOSED** | Verified `omc.py:304` checks `if final.exists(): return _load_bundle(final)` before spawning OMC, failing closed with `CacheError` and **0** OMC launches (`test_f7b_f7c_mathml_bundle_and_manifestless_entry` passes). |
| **F-7d** (array ports on `reference_required`) | **CLOSED (accepted disagreement)** | Verified both mathematically and live: omitting index-matched edges in `rule_reference` is strictly monotone toward *more* connected components (can split islands, never merge a floating node with a `reference_node`), and every `reference_required` port inserts its base key into `reference` and `pairs`. Live probe `ArrGrounded` (array port `bus.ports[1..2]` grounded at `bus.ports[1]`) produced `DATUM-REF: island ['bus.ports'] has no reference node` — **fail-closed**, never fail-open. Neither Wave 1 nor Slice B R3a uses array ports on `reference_required` connectors. Accepting as a recorded limitation in amended **A-6(iv)** is sound under OD-14. |
| **F-7e** (parenthesized negated alias) | **CLOSED** | Verified `equations.py:103-106` strips outer parens/spaces before checking leading `-`. Live break-probe verified all four forms `(-x)`, `-(x)`, `(-(x))`, and ` ( -x ) ` resolve to `sign=-1, target="damper.lossPower"`. |
| **A-6** (amended wording) | **ACCEPTED** | Verified Opus's refinement live via `probe_neon_claims.py`: `B1` `cond.G` is a calculated parameter bound to `G_cond` and carries **no `start` attribute** in `_init.xml` (`cond.G_in_init_starts: false`), so Layer-B B-04 cannot evaluate it, whereas it **is** present in the run `-output` echo (`cond.G_in_echo: true`, `0.4`) where echo-based B-04 evaluates it. Items (i)–(iv) of amended A-6 are factually accurate and witnessed. |
| **A-8** (`physlab equations` parity) | **ACCEPTED** | Accurately clarifies C-03.1: `equations` enforces the same custody, G-lint, override, B-04 echo, and `provenance.effective_sha256` contract as verified runs. No scope creep. |
| **A-9** (CLI `--work-dir` / `run_dir`) | **ACCEPTED** | Additive CLI clarification enabling the C-04 `simulate --require-review` → `review-packet <run_dir>` → `bind-review <run_dir>` workflow without touching `receipt.json` or `receipt_sha256`. |
| **S-1** (shared `_groups` union-find) | **CLOSED** | `ledger._groups` is shared by `lint.rule_reference` and `equations._connection_sets`. Clean, readable, 0 regressions (`equations.py` −7 LOC, `lint.py` −3 LOC). |
| **S-2** (shared receipt authoring/echo helpers) | **CLOSED** | `receipt._extras`, `_author`, and `_echo_bounds` cleanly unify `extract_equations` and `run_verified_simulation` with zero duplicated custody/override/B-04 logic. |
| **S-3** (shared `omc.init_variables`) | **CLOSED** | `omc.init_variables` consolidates all four `_init.xml` parses (`omc.read_init_xml_values`, `equations.build_math`, `receipt._changeable`, `receipt._native_run`) behind one fail-closed `CacheError` guard. |

---

## 3. New Findings (Advisory Only — Zero `required` Findings)

No `required` or blocking findings were discovered. Four minor, non-blocking observations are recorded for awareness:

1. **N-1 [`advisory`] — Non-deterministic `set` iteration order for multi-family floating islands in `rule_reference`**
   - **File & line:** `physlab/lint.py:933`.
   - **Scenario:** `for fam in set(ports.values()):` iterates an unsorted `set`. If a single component simultaneously has two floating islands from two *different* `reference_required` families, the order of the two `A-09` messages in `report.findings` can vary with `PYTHONHASHSEED` (`report.refusal` remains deterministically `"RF-DATUM"`). Not reachable in Wave 1 or Slice B R3a (only one `reference_required` family, `electrical`). Trivial future polish: `sorted(set(ports.values()))`.

2. **N-2 [`advisory`] — `read_init_xml_values` outside `try/except CacheError` in `_layer_b`**
   - **File & line:** `physlab/lint.py:1156`.
   - **Scenario:** `read_init_xml_values(xml)` now raises `CacheError` (via `omc.init_variables`) on malformed XML. On any cache hit, `_load_bundle` already verifies SHA-256 inside `lint.py:1134-1138` (`→ B-01 RF-TOOLCHAIN`), and both `run_verified_simulation` and `extract_equations` catch `CacheError` as `RF-TOOLCHAIN`. Only a direct `lint_source()` call on a freshly compiled bundle whose `_init.xml` was malformed at build time (or whose manifest was externally forged) would leak `CacheError` rather than `B-01 RF-TOOLCHAIN`.

3. **N-3 [`advisory`] — `extract_equations(..., work_dir=...)` does not validate `SANDBOX_ROOT` containment or create missing `work_dir`**
   - **File & line:** `physlab/receipt.py:263`.
   - **Scenario:** Unlike `run_verified_simulation` (`receipt.py:313-317`), `extract_equations` passes `work_dir` directly to `tempfile.mkdtemp`. Not reachable via CLI (`physlab equations` has no `--work-dir` flag); applies only to direct Python API callers.

4. **N-4 [`advisory`] — Archival copy path depth in `docs/m_next_2/gate_a/probes/probe_neon_claims.py`**
   - **File & line:** `docs/m_next_2/gate_a/probes/probe_neon_claims.py:4`.
   - **Scenario:** The committed copy retained `REPO = Path(__file__).resolve().parents[3]` from `.physlab_tmp/m_next_2/opus_rereview/probe_neon_claims.py` (depth 3), whereas `docs/m_next_2/gate_a/probes/` is at depth 4 (`parents[4]`). The original scratch script ran cleanly; this is documentation-only and affects no product code or tests. *(Housekeeping note: `CONTRACT_v1.1_ADDENDUM.md:6` still carries the pre-review line "Neon has not yet reviewed this addendum", which can be updated when the owner records Gate-A closure.)*

---

## 4. Gate A Sign-Off Summary

- **Gate A items 1–8:** Independently re-verified at `28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`; no regressions.
- **Gate A item 9 (Neon independent exact-commit review):** **PASS**.
- **Kernel budget (Owner A-4):** **3,193 LOC ≤ 3,200 LOC**; Slice B target remains strictly **0 Python LOC**.
- **Handback:** Ready for owner sign-off to open Slice B (starting with Neon's independent R3a oracles and traps per C-01 / C-05).
