Model check: `antigravity_agsamt` / `gemini-4-neon` (verified via `t3_thread_configure`: `instanceId="antigravity_agsamt"`, `model="gemini-4-neon"`, `thought_level=high`).

# M-next-2 Close-Out Exact-Commit Review (Neon, `gemini-4-neon`)

- **Exact commit under review:** `fb2fdbe0e9578b33bf638e6dd9bc85a0dbb9a597` (`git rev-parse HEAD` verified before any action; working tree clean).
- **Diff base:** pinned Gate-B head `63617aad750cd2d200271bcab5991f336e17101f` (Gate B is preserved and not reopened).
- **Brief:** `docs/m_next_2/handoff/CLOSEOUT_REVIEW_BRIEF.md`, followed as written.
- **Overall verdict:** **PASS with advisories** (zero blocking findings; three scoped advisories CA-1 to CA-3, each with a minimal reproducer).

---

## 0. Independence, Disclosures, and Scope Limits

### 0.1 Required disclosures
- **Prior role:** Neon designed the R3a scope, endorsed the frozen contract, and authored the R3a oracles (`benchmarks/r3a/oracles/**`), the traps, and `tests/r3a_oracles/compare.py` (including D-1). Neon also proposed the deferral of N-1 to N-3 at Gate A and endorsed N-5.
- **Non-author, cross-model, fresh-context standing:** This session (`antigravity_agsamt` / `gemini-4-neon`) is **not** the author of the M-next-2 close-out (authored by Opus / `claude-opus-5-5`). I read no Opus conversation or thread, touched no protected repository, and did not write to `.physlab_tmp/r2_escrow/` or any frozen path.
- **Basis of verdict:** Every item below rests on independently re-run executable witnesses and minimal-mutation discrimination experiments in a clean short-path clone (`.physlab_tmp/ncr` at `fb2fdbe0e9578b33bf638e6dd9bc85a0dbb9a597`), with scratch probes under `.physlab_tmp/m_next_2/neon_closeout/`.

### 0.2 Separate item: remaining cross-model gap from B-8 (iii)
Under `CONTRACT_v1.2_ADDENDUM.md` B-8 (iii), Neon authored the R3a oracles, traps, and `tests/r3a_oracles/compare.py` (including D-1). **Neon cannot independently review its own comparator or oracle files.** That cross-model gap remains open and is not discharged by this review (Opus's non-author review in `GATE_B_REPORT.md` §2 and the fresh-Opus closed forms for 5 of 9 cases remain on record, and the owner's independent E3/E4 spot-check via `SPOTCHECK_E3_E4.md` remains pending for B-8 (ii)).

---

## 1. Per-Item Verdicts (§3 Items 1–8)

| # | Item | Verdict | Evidence (independently re-run) & Mutation Discrimination (in `.physlab_tmp/ncr`) |
| --- | --- | --- | --- |
| 1 | **N-1** (`lint.py:935` sorted family order in `rule_reference`) | **PASS** | `DatumOrder` passes across `PYTHONHASHSEED` `0..7` (1 unique output, 3 `DATUM-REF` findings). **Mutation M1** (`sorted(set(ports.values()))` → `set(ports.values())`): **FAILS** with 5 distinct message orders across seeds `0..7`. |
| 2 | **N-2** (`lint.py:1157-1161` `CacheError` → `B-01 RF-TOOLCHAIN`) | **PASS** | `ToolchainContainment.test_n2_malformed_init_xml_is_a_layer_b_toolchain_refusal` passes (`refusal == "RF-TOOLCHAIN"`, rule `B-01`). **Mutation M2** (remove `try/except CacheError` in `_layer_b`): **FAILS** (`errors=1`, uncaught `CacheError`). |
| 3 | **N-3** (`receipt.py:263-267` `extract_equations` `work_dir` containment) | **PASS** | `ToolchainContainment.test_n3_extract_equations_work_dir_is_contained` passes (`(False, "RF-TOOLCHAIN")`, external dir remains empty). **Mutation M3** (bypass `is_relative_to(SANDBOX_ROOT.resolve())`): **FAILS** (returns `(True, None)` and creates `equations-*` outside sandbox). |
| 4 | **N-5** (`registry.py:40-45, 132-135` `_relation` check at `load_registry`) | **PASS with advisory (CA-2)** | `RuleExpressions` passes: shipped `M ^ 2` loads; `M ** 2`, `L1 * L2 >`, `M`, and `T0fixed =` each raise `ValueError("... malformed rule expression ...")`. All 71 shipped `bounds` and 2 `required_if` expressions (0 `banned`) pass `_relation`. **Mutation M4** (disable `_relation` check in `load_registry`): **FAILS** (`failures=4`). See **CA-2** for residual AST-vs-Layer-A gap. |
| 5 | **N-6** (`ledger.py:435-438` episode collapsing in `evaluate_refinement`) | **PASS with advisory (CA-1)** | `RefinementEventPairing` passes: synthetic chatter passes (`event_time_dev < 1e-6`), `late` and `shifted` controls refuse, and live E4 with `overrides={"G_off": 5e-6}` is `verified` (`event_time_dev < 1e-6`). Jump-at-first-event confirmed fail-closed (`ok=False, max_rel_dev=1.0`). **Mutation M5a** (revert lines 436–437): **FAILS** both tests (`failures=2`; E4 `G_off=5e-6` refused `RF-REFINEMENT`, `event_time_dev = 0.20079 s`, `max_rel_dev = 0.7674`). See **CA-1** for window-scale and chaining advisories. |
| 6 | **Port-group `A-10b`** (`lint.py:712-714`, `allowlist.toml`) | **PASS with advisory (CA-3)** | `PortGroupSelfShort` passes: `self_short_ok` absent from both `Transformer` and `IdealTransformer`; shared ground `n1`/`n2` passes; `p1`–`n1` short refused `RF-PORT/A-10b` for both. Extra check confirms `p2`–`n2` secondary self-short is also refused `RF-PORT/A-10b` for both. **Mutation M6a** (revert `lint.py` grouping only): **FAILS** (`failures=2`, shared ground falsely refused `A-10b`). **Mutation M6b** (restore `self_short_ok = true`): **FAILS** assertion and directly flips `p1`–`n1` short to `ok=True` on both rows. See **CA-3** for ungrouped/overlapping `port_groups` on future rows. |
| 7 | **Data** (`IdealTransformer` `literal_ok = ["Lm1"]`) | **PASS** | `allowlist.toml:1311` adds `literal_ok = ["Lm1"]` while keeping `mandatory = ["n", "considerMagnetization", "Lm1"]`, `required_values = { considerMagnetization = false }`, and `bounds = { n = "n > 0", Lm1 = "Lm1 > 0" }`. `SmokeIdealTransformer` and `PortGroupSelfShort` pass. **Mutation M7** (remove `literal_ok = ["Lm1"]`): **FAILS** `PortGroupSelfShort` with `RF-MODIFIER-BANNED/A-07` (`xf.Lm1: bare literal 1.0`). |
| 8 | **Regression, R3a, R2 replay, budget & integrity** | **PASS** | Combined suite **112/112 OK** (re-run by me): `test_lint_and_registry` 32, `test_r1a_qualification` 13, `test_r1b1_phase_change` 9, `test_r1b2_ideal_gas` 12, `test_m2_foundations` 23, `test_r3a_electrical` 8 (9/9 R3a oracles, 11/11 traps, EMF chain, smoke controls, `test_zero_python` pinned to `28cdad1..63617aa`), `test_m2_closeout` 7, `tests.r3a_oracles.test_r3a_oracles` 2, `test_r2_mutants` (`simheat-use`) 6. Independent R2 replay (`neon_co`, 100/100 cases: 95 verified, 5 refused) vs both `gateb` and Opus's `closeout`: `new_refusals=[]`, `new_accepts=[]`, `nonidentical=[]`, 0 verdict diffs, 0 nonzero `max_rel_diff` (all 95 bit-identical at `0.0`), 0 missing/extra leaves, 0 warning diffs. Kernel **3,218 LOC** (3,322 raw minus `review.py` 104) ≤ **3,225** ceiling (B-9); pack **79** ≤ 300. `git diff 63617aa HEAD` is empty on oracle paths, frozen R2/R1/M-next-1 paths, and Gate-B evidence files. `scripts/spotcheck_e3_e4.py` reproduces every figure in `SPOTCHECK_E3_E4.md`. |

---

## 2. Findings Ranked by Severity

### Blocking findings
None.

### Advisory findings

#### CA-1 (Advisory — N-6): Base-step collapse window and adjacent-gap chaining can hide sub-step pulses, shifted earlier events, or chained bursts
- **Code:** `physlab/ledger.py:436-437`:
  ```python
  step = (t[-1] - t[0]) / max(len(t) - 1, 1)
  a, b = ([i for k, i in enumerate(s) if k + 1 == len(s) or x[s[k + 1]] - x[i] > step] for s, x in ((a, t), (b, u)))
  ```
- **What passes as intended (confirmed fail-closed):** A real jump at the *first* event of a chatter episode `{0.5, 0.5000004, 0.5000009}` (base `{0.5}`, `step = 0.1`) **fails closed** (`ok = False`, `max_rel_dev = 1.0`, `event_time_dev = 9.0e-7`), because span 0 ends at the left limit of `0.5000009` (`y = 1.0`) vs base's left limit of `0.5` (`x = 0.0`).
- **Residual failure modes (reproduced in `.physlab_tmp/m_next_2/neon_closeout/audit_probes.py`):**
  1. **Window scale:** `step` is the full base output interval (e.g., `1e-4 s` on E4, `0.02 s` on a default 500-interval 10 s run, `2.0 s` on a 1,000 s thermal run), which is 100×–20,000× larger than the event-time tolerance (`floors["s"] = 1e-6 s`, `10 * rtol * scale`) and diode chatter (`~1.3 µs`).
  2. **Spurious sub-step pulse in `refined` (probe `a2`):** Base has grid `0.0, 0.1, ..., 1.0` (`step = 0.1`) and 1 event at `0.50` (`0 → 1`). Refined has `{0.45, 0.48, 0.50}` where `y` pulses `0 → 1` at `0.45`, returns `1 → 0` at `0.48`, and jumps `0 → 1` at `0.50`. All three collapse to `[0.50]`. Because no base sample lies in `(0.45, 0.48)` and `evaluate_refinement` iterates only over base grid points, `evaluate_refinement` returns **`ok = True, max_rel_dev = 0.0, event_time_dev = 0.0`**.
  3. **Two real, distinct events within one base step with a large timing error on the first (probe `a3`):** Base has `{0.45, 0.50}` (continuous slope kink `1e-4·(t - t1)` at `0.45`, jump at `0.50`); refined shifts the first event by `20 ms` (2,000× tolerance) to `{0.47, 0.50}`. Both collapse to `[0.50]`; `evaluate_refinement` returns **`ok = True, max_rel_dev = 2.0e-6, event_time_dev = 0.0`**.
  4. **Unbounded adjacent-gap chaining (probe `a4`):** Because collapsing tests adjacent gaps `x[s[k+1]] - x[i] <= step` rather than total episode span, refined events `{0.15, 0.24, 0.33, 0.42, 0.50}` spanning `0.35 s` (3.5 base steps) all collapse to `[0.50]`, giving **`ok = True, max_rel_dev = 0.0, event_time_dev = 0.0`**.
  5. **Test-control note (mutation `M5b`):** Setting `step = 1e9` still passes `test_n6_chatter_within_one_base_step_is_one_episode` because `late = {0.5, 0.75}` collapses to `[0.75]` and fails via `event_time_dev = 0.25` rather than event-count mismatch. Adding an earlier extra-event control (`{0.25, 0.5}`) would directly witness the count-mismatch boundary.
- **Why advisory, not blocking:** In full `run_verified_simulation`, a physically significant pulse that transfers or dissipates net energy still perturbs integral observables and G-ledger balances; 0/100 R2 replay cases and 0/9 R3a oracle cases change; and the real-jump-at-first-event case fails closed.
- **Recommendation (for future kernel maintenance):** Collapse episodes using a window tied to the event-time tolerance (e.g. `min(step, max(floors["s"], 10.0 * rtol * (t[-1] - t[0])))`) and bound total episode width (`x[end] - x[start]`), not only adjacent gaps.

#### CA-2 (Advisory — N-5): `_relation` accepts Python AST forms that Layer A (and/or `eval_expr`) cannot evaluate, leaving a residual fail-open class
- **Code:** `physlab/registry.py:40-45`, `physlab/lint.py:52, 420-434, 1117-1119`.
- **Reproducers (run in `audit_probes.py` against a mutated `Resistor` row with `R = 0` or `R = 2`):**
  - **`R != 0` in `bounds`, or `R != 1` in `banned` / `required_if`:** `_relation("R != 0")` returns `True`, so `load_registry` succeeds. In Layer A, `_tokenize` rejects `!` (`ValueError: unexpected character '!'`), so `_Lint.val` returns `_NA` and silently skips the rule (`ok = True, refusal = None`). For `bounds`, Layer B (`resolved_bounds`) still evaluates `!=` via `eval_expr`; for `banned` and `required_if` (evaluated in Layer A only), `!=` **fails open completely** (`banned = { R = "R != 1" }` at `R = 2.0` → `ok = True`). Conversely, valid Modelica `R <> 0` (which Layer A `_py` maps to `!=`) is rejected by `_relation` (`SyntaxError`).
  - **Disallowed Python operators / unknown calls:** `R % 2 == 0`, `R // 2 > 0`, `R in (1, 2)`, `sin(R) > 0`, and `L1 * L2 > pow(M, 2)` all pass `_relation` (`ast.Compare`) yet raise inside `eval_expr` (`_BIN`, `_CMP`, `_FUNCS` do not admit them) and fail open silently in **both** Layer A (`_NA`) and Layer B (`resolved_bounds` catches `ValueError` and `continue`s).
  - **Non-relational `BoolOp` operand:** `L1 > 0 and M` passes `_relation` (`ast.BoolOp`).
- **Why advisory, not blocking:** The Gate-B `**` defect is closed; all 71 `bounds` and 2 `required_if` expressions in the shipped `allowlist.toml` are clean; and `CLOSEOUT_REPORT.md` §1 already discloses that `_relation` does not re-implement Layer A's tokenizer.
- **Recommendation:** Either validate rule expressions against Layer A `_tokenize` + the `eval_expr` AST whitelist at load time, or add the zero-Python test guard from Gate-B AD-2 (evaluate every active row's `bounds`/`banned`/`required_if` through `_Lint.val` under nominal row values and assert `isinstance(res, bool)`).

#### CA-3 (Advisory — A-10b): On a hypothetical row with partial or overlapping `port_groups`, an ungrouped or shared port can escape cross-group `A-10b`
- **Code:** `physlab/lint.py:712-714`:
  ```python
  group = next((k for k, g in enumerate(row.get("port_groups", [])) if p["name"] in g), -1)
  by_family[(family, group)].append(self.find(f"{name}.{p['name']}"))
  ```
- **Shipped registry coverage:** Only `W2-E05` (`Transformer`) and `W2-E06` (`IdealTransformer`) declare `port_groups`, and both list all four `Pin` ports (`[["p1", "n1"], ["p2", "n2"]]`). **No port escapes on the shipped registry.**
- **Reproducers (on synthetic rows in `audit_probes.py`):**
  1. **Port outside every group:** On a row with 5 `Pin` ports (`p1, n1, p2, n2, p_out`) and `port_groups = [["p1", "n1"], ["p2", "n2"]]`, `p_out` receives sentinel group `-1`. Two ungrouped ports shorted together (`p_out`–`p_out2`) ARE caught (`RF-PORT/A-10b`), but `p_out` shorted to `p1` (group `0`) lands in different buckets (`-1` vs `0`) and passes (`ok = True`).
  2. **Overlapping groups:** On a row with `port_groups = [["p1", "c"], ["p2", "c"]]`, `next(...)` assigns `c` only to group `0`, so shorting `c` to `p2` (group `1`) passes (`ok = True`).
- **Recommendation:** If future waves add `port_groups` rows, validate at `load_registry` that `port_groups` entries are disjoint and cover all ports of the grouped connector family (or clarify that ungrouped ports form a separate galvanic island `-1`).

#### Nit (informational)
- `physlab/ledger.py:438`: `spans =list(...)` is missing a space after `=`.
- `benchmarks/r3a/oracles/SPEC.md:568` (`M ** 2` → `M ^ 2`, Gate-B AD-5): corrected in a separate commit following this review (`SPEC.md M ^ 2 nit (Neon)`), per brief §5.

---

## 3. Reproduce
All scratch probes, logs, and clean clone live under gitignored paths (`.physlab_tmp/m_next_2/neon_closeout/` and `.physlab_tmp/ncr`):
- `git rev-parse HEAD` → `fb2fdbe0e9578b33bf638e6dd9bc85a0dbb9a597`
- Deep audit probes (N-6 `a1`–`a4`, N-5 residual AST/tokenizer probes, A-10b partial/overlapping `port_groups`): `.physlab_tmp/m_next_2/neon_closeout/audit_probes.py`
- Mutation discrimination suite (baseline + M1–M7 + `p2`–`n2` secondary self-short): `.physlab_tmp/m_next_2/neon_closeout/mutate_witnesses.py` → `mutations.log`
- Combined test suite (112/112): `suite.log` (104/104 across 7 modules) + `tests.r3a_oracles.test_r3a_oracles` (2/2) + `tests.test_r2_mutants` under `simheat-use` (6/6)
- Independent Track-1 R2 replay: `scripts/m2_replay.py run neon_co 4`, diffed against `gateb` and `closeout` (100/100 bit-identical).
