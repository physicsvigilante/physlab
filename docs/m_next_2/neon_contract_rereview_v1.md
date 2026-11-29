# M-next-2 Contract v1 — Neon Targeted Re-Review

- **Reviewer:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`) — non-author Tier-2 contract reviewer and full architectural participant (Multiagent Framework v0.2).
- **Object Reviewed:** [docs/m_next_2/CONTRACT.md](file:///C:/Users/samee/Documents/physlab/docs/m_next_2/CONTRACT.md) — FREEZE CANDIDATE `v1` (blob `d3545c70`), checked against [docs/m_next_2/neon_contract_review_v0.md](file:///C:/Users/samee/Documents/physlab/docs/m_next_2/neon_contract_review_v0.md), [docs/m_next_2/CONTRACT_v0.md](file:///C:/Users/samee/Documents/physlab/docs/m_next_2/CONTRACT_v0.md), [docs/m_next_2/neon_m2_r0_contract_proposal.md](file:///C:/Users/samee/Documents/physlab/docs/m_next_2/neon_m2_r0_contract_proposal.md), and live `physlab/` / `tests/` / `r2/mutants.py`.
- **Prior-Endorsement Disclosure:** `v1` incorporates Neon's Round-0 proposal (`[N§x]`) by reference and adopts all of Neon's `RC-1..RC-8` and both dissents (`S1`, `S4`). This targeted re-review verifies implementation completeness of `RC-1..RC-8`, confirms `S1`/`S4` disposition, and audits all `Δv1` edits for newly introduced contradictions against the live codebase and test suite.
- **Verdict:** **`APPROVE-WITH-REQUIRED-CHANGES`** — **3 minimal, pinpoint text fixes (`RC-v1-1`..`RC-v1-3`)** before owner freeze (2 verified contradictions introduced by `Δv1` text + 1 narrow boundary/schema clarification). **Open participant dissent: none.** Once these 3 edits are applied, `v1` is ready for owner freeze without another full review round.

---

## 1. Verification of RC-1..RC-8 (All Sub-Items)

| RC | Sub-items Checked | v1 Location | Status | Notes |
| --- | --- | --- | --- | --- |
| **RC-1** | Dedicated galvanic-island union-find; `port_groups` (`[["p1","n1"],["p2","n2"]]` on `Transformer`/`IdealTransformer`); `FloatingSecondary` → `RF-DATUM`; `DATUM-REF` at level 7; Gate A synthetic 4-port witness | `C-02.4`, `C-05`, `C-06`, `C-07` | **PASS** | Fully and accurately implemented. Wave-1 unaffected; `B-07` backstop preserved. |
| **RC-2** | **(a)** S1 downgraded to non-refusing warning `A-12c` fed to G-review; **(b)** `lint.py` checks `StopTime > StartTime` if present, `run_verified_simulation(mode="simulate")` & `physlab check --mode simulate` enforce presence, `equilibrium`/`lint_source` unaffected, `T3/rev/rep2/att1` carved out as 1 true-positive `A-13b` | `C-02.5`, `C-02.6`, `C-05`, `C-06`, `C-07` | **PASS** *(minor wording note)* | Fully implemented. Minor wording note in `C-07` item 3 (lines 238–239): clarify *"every passing archived R2 R-mo model (except `T3/rev/rep2/att1`)"* so line 238 does not literally conflict with line 239 (folded into `RC-v1-1`). |
| **RC-3** | Full sorted `*.mo` tree hashed beneath any loaded `package.mo` into `cache_key` & `receipt.toolchain.pack_sha256`; OMC loads only root `package.mo`; default `[PACK_PACKAGE_MO]` strictly when `extra_mo_files is None` (preserving `[]`) in `run_verified_simulation` and `lint_file`; `test_r1b1_phase_change.py:86` listed | `C-02.1(2)`, `C-02.2`, `C-07` | **PASS** | Complete, with Gate A nested-pack invalidation witness. |
| **RC-4** | **(a)** `eval_expr` wraps `SyntaxError` → `ValueError`; **(b)** `_PARAMETER` regex accepts optional `(...)` attrs + SI `unit=` guard; **(c)** `load_registry(path=None, *, profile="teach")` + comparator test updates; **(d)** `B-04` echo honors `bound_waivers` & multi-param bounds; **(e)** `_native_run` retained & `<run_dir>/{base,refined}/` keeps `_res.csv` + patched `_init.xml` | `C-02.1(1),(4)`, `C-02.2`, `C-02.6`, `C-07` | **PARTIAL → `RC-v1-1`, `RC-v1-2`** | **(a), (c), (d)** pass *(note: ensure `lint`/`receipt` default `load_registry(profile=profile)` when `registry is None`)*. Two concrete defects found in **(b)** and **(e)**: (1) `C-02.1(4)` applies `scale == 1.0, offset == 0.0` to both `unit=` and `displayUnit=`, which would wrongly reject valid `displayUnit="degC"` (`RC-v1-2`); (2) `test_r1a_qualification.py:314` monkeypatches `physlab.receipt._native_run`, so keeping `_native_run` only as a wrapper for direct callers (not invoked by `run_verified_simulation`) breaks that test under `C-07` item 1 (`RC-v1-1`). |
| **RC-5** | `cache_root = SANDBOX_ROOT/"cache"`; Windows-safe `os.rename` atomic publish + `FileExistsError`/`PermissionError` race recovery; manifest SHA validation on cache hit (corrupt → `RF-TOOLCHAIN`, no silent rebuild); lock-safe explicit eviction (`physlab cache prune`); verified OMC 1.27.1 XML/JSON element paths & schema guard | `C-02.2`, `C-03.2`, `C-07` | **PASS** | Complete and well-specified. |
| **RC-6** | **(a)** `physlab equations --override` init-only `.exe` echo vs cold rebuild, `--out` restored, `--mathml` in cache key; **(b)** exact `connections[]` schema + `flow_direction` (`physlab_registry` added to closed `origin` enum), `components[].origin = "authored_source"` + `tags` `authored_manifest`, `null` `initial_value`/`final_value` on non-sim/`RF-RUNTIME`, `<M>_dae_flat.xml` copied to `run_dir`; **(c)** `physlab-receipt/2`, `receipt.math` exact paths, `equations.py` in `code_sha256` | `C-03.1`, `C-03.2`, `C-03.3`, `C-07` | **PASS** *(minor note in `RC-v1-3`)* | Complete. Note: in current [physlab/receipt.py:210,239](file:///C:/Users/samee/Documents/physlab/physlab/receipt.py#L210-L239), `receipt.model.effective_sha256` is only set when `overrides` is non-empty; `C-03.3`/`C-04` should specify it is always populated (equal to `receipt.model.sha256` when no overrides are given) so `inputs_sha256.effective_sha256` always resolves (`RC-v1-3`). |
| **RC-7** | Dangling `receipt["math"]` fixed (`math.json` checked against `receipt.math.sha256`); unified `physlab-review/1` (`verdict: "verified"\|"failed"`, `inputs_sha256`); CLI `review-packet` & `bind-review`; `--require-review` compatibility; `<run_dir>` + archive retention | `C-04`, `C-07` | **PASS WITH CLARIFICATION → `RC-v1-3`** | Substantively complete; one literal import-boundary tension between `C-04` line 188 (*"The kernel never imports it"*) and `C-04` line 190 (`physlab review-packet` on kernel-resident `cli.py`), plus naming `verdict = "pending_review"` under `--require-review` before `bind-review` (`RC-v1-3`). |
| **RC-8** | **(a)** S4 `check-relation` dropped to owner-optional backlog with Neon §2.1 guardrails; **(b)** exact `M4-6` replacement (`L_rod = 25.0` vs `25 cm` → `A-12b RF-TRACE`); **(c)** Gate A observable-identity witness (`≤ 1e-12`); **(d)** Slice-B ownership & pre-implementation oracle handoff; **(e)** `r2/FREEZE_MANIFEST.json` historical-record note | `C-01`, `C-02.5`, `C-03.2`, `C-05`, `C-07`, `C-08`, `§9` | **PASS** | Every sub-item cleanly adopted (`cm = [1e-2, 0.0, "m"]` and `Length = "m"` verified in [physlab/allowlist.toml:73,122](file:///C:/Users/samee/Documents/physlab/physlab/allowlist.toml#L73-L122)). |

---

## 2. Confirmation of S1 and S4 Dispositions

- **S1 (`convention` on observables):** **CONFIRMED.** Adopted as non-refusing Layer-A warning `A-12c` fed to `G-review` (`C-02.5`, `C-04`, `C-06`, `C-07`, `§9`). Crucially, `C-05` line 218 was also updated from v0's *"its observables require `convention`"* to *"its observables are G-review-checked"*, matching `C-02.5` cleanly with zero contradiction.
- **S4 (`check-relation`):** **CONFIRMED.** Dropped from M-next-2 and recorded as an owner-optional backlog item with Neon's §2.1 guardrails (outside kernel, requires verified physical verdict, status `not-falsified-on-single-run`) (`C-03.2`, `C-07`, `C-08`, `§9`).
- **Open dissents:** **None.** Both of Neon's dissents are resolved; only **OD-10** remains for the owner, with joint recommendation **Q2-Hybrid** (`C-09`).

---

## 3. Cross-Clause & Codebase Consistency Audit of Δv1 Edits

Checked `C-01..C-09` and `§9` for newly introduced contradictions:
- **`C-05` vs `C-02.5` (EMF `convention`):** **Clean** (`C-05` line 218 updated to G-review-checked).
- **`C-06` (17-level precedence):** **Clean** (`RF-TOOLCHAIN` level 1, `A-13b RF-STRUCTURE` level 3, `DATUM-REF` → `RF-DATUM` level 7, `A-12c`/`A-06d` non-refusing warnings, Verdict-2 `RF-TRACE` level 17).
- **`C-08` (LOC budget):** **Clean** (`2,640–2,700` projected vs `2,850` ceiling; `review.py` outside cap; Slice B target `0` Python LOC).
- **`C-01` (roles & write scopes):** **Clean** and strictly disjoint between Opus and Neon.
- **`C-07` item 1 ("No other R1 test may change") vs `C-02.2`, `C-02.3`, `C-02.5`:** **CONTRADICTION FOUND (`RC-v1-1`).** Adding the strict sentence *"No other R1 test may change"* in `C-07` item 1 (line 235) omits **four verified existing R1 test sites** that are directly invalidated by Slice A's contract clauses:
  1. [tests/test_lint_and_registry.py:19,534-540](file:///C:/Users/samee/Documents/physlab/tests/test_lint_and_registry.py#L534-L540) (`verify_g_trace` import + `test_g_trace`) and [tests/test_r1a_qualification.py:460-461](file:///C:/Users/samee/Documents/physlab/tests/test_r1a_qualification.py#L460-L461) (`("G-trace", ...)` planted mutant) — directly conflict with `C-02.5` retiring `verify_g_trace` and authored `graph`.
  2. [tests/test_lint_and_registry.py:529](file:///C:/Users/samee/Documents/physlab/tests/test_lint_and_registry.py#L529) (untraced SI `Mass` parameter asserting `RF-TRACE`) — directly conflicts with `C-02.5` retiring mandatory SI `Param` entries (now emits non-refusing `A-06d` warning).
  3. [tests/test_lint_and_registry.py:789-791](file:///C:/Users/samee/Documents/physlab/tests/test_lint_and_registry.py#L789-L791) (`row_f05["id"] = "W1-F99"` asserting `ValueError`) — directly conflicts with `C-02.3` (`[N§1.3]`) replacing row-ID dispatch with role dispatch (must test unknown `ledger["role"] = "bogus"`).
  4. [tests/test_r1a_qualification.py:308-318](file:///C:/Users/samee/Documents/physlab/tests/test_r1a_qualification.py#L308-L318) (`patch("physlab.receipt._native_run", mismatch)`) — breaks unless `run_verified_simulation` continues to dispatch through `_native_run` (not just exposing `_native_run` as an uncalled compatibility wrapper for direct callers) OR line 314 is listed as an expected update.
- **`C-02.1(4)` (`unit=` vs `displayUnit=`):** **MIS-SPECIFICATION FOUND (`RC-v1-2`).** Requiring `scale == 1.0, offset == 0.0` on *"the value"* after naming both `unit=` and `displayUnit=` would reject legitimate Modelica `displayUnit="degC"`/`"kPa"` attributes on SI parameters; `scale == 1.0, offset == 0.0` belongs on `unit=` only.
- **`C-04` (kernel import rule vs `physlab review-packet`):** **TENSION FOUND (`RC-v1-3`).** `cli.py` is inside the kernel (`code_sha256` and kernel LOC cap), so `C-04` should clarify that core kernel modules (`omc.py`, `registry.py`, `lint.py`, `ledger.py`, `equations.py`, `receipt.py`) never import `review.py`, while `cli.py`'s `review-packet` subcommand lazily dispatches to `physlab.review` (or runs via `python -m physlab.review`).

---

## 4. Minimal Required Changes Before Freeze

1. **`RC-v1-1` (`C-02.2`, `C-07` items 1 & 3 — Complete the expected R1 test-update list & `_native_run` hook):**
   - In `C-07` item 1, add the four R1 test updates forced by `C-02.3` and `C-02.5` to the allowed list (keeping *"No other R1 test may change"*):
     - `test_lint_and_registry.py:19, 534-540` and `test_r1a_qualification.py:460-461` (`verify_g_trace` / `G-trace` retired under `C-02.5`);
     - `test_lint_and_registry.py:529` (untraced SI `Mass` param retired under `C-02.5`, updated to assert `A-06d` warning or non-SI `Param` refusal);
     - `test_lint_and_registry.py:789-791` (`W1-F99` row-ID check updated to unknown `ledger.role` under `C-02.3`).
   - In `C-02.2` (line 60) / `C-07` item 1, specify either that `run_verified_simulation` invokes `_native_run` (so `patch("physlab.receipt._native_run", ...)` in `test_r1a_qualification.py:314` stays untouched) OR add `test_r1a_qualification.py:314` to the allowed R1 test updates.
   - In `C-07` item 3 (line 238), write *"every passing archived R2 R-mo model (except `T3/rev/rep2/att1`)"* so lines 238 and 239 agree literally.
2. **`RC-v1-2` (`C-02.1(4)` — Scope SI `scale == 1.0, offset == 0.0` strictly to `unit=`, not `displayUnit=`):**
   - Specify that on top-level `parameter` declarations, **`unit=`** must be a string literal in `[units]` with `scale == 1.0` and `offset == 0.0` matching the declared `Modelica.Units.SI.*` dimension, whereas **`displayUnit=`** only needs to be a string literal in `[units]` matching that dimension (allowing e.g. `displayUnit="degC"` on `SI.Temperature`).
3. **`RC-v1-3` (`C-03.3`, `C-04` — Clarify `cli.py` dispatch to `review.py`, `--require-review` initial verdict, and `effective_sha256`):**
   - In `C-04`, clarify that deterministic kernel verification modules (`omc.py`, `registry.py`, `lint.py`, `ledger.py`, `equations.py`, `receipt.py`) never import `physlab/review.py`; only the `review-packet` CLI subcommand in `cli.py` lazily dispatches to `physlab.review` (or is invoked as `python -m physlab.review`).
   - State explicitly that with `--require-review` before `bind-review`, `receipt.verdict = "pending_review"` (not `"accepted"`), and in `C-03.3` that `receipt.model.effective_sha256` is always populated (equal to `receipt.model.sha256` when no overrides are present) so `inputs_sha256.effective_sha256` is always defined.

*(Non-blocking implementation note: in `C-02.6`, ensure `lint_source`/`lint_file`/`run_verified_simulation` call `load_registry(profile=profile)` when `registry is None`.)*

---

## 5. Preserved Dissents

**None.** All `RC-1..RC-8` and both `S1` and `S4` dissents were adopted cleanly in `v1`.
