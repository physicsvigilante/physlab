# M-next-3 Phase 1: Guide, `scripts/m3`, and Zu Templates Review (Gunji)

- **Reviewer:** Gunji (`antigravity` / `gemini-4-neon` / `thought_level=high`)
- **Pinned commit checked:** `7d6adb8225f05639b710f83cada76ff651e778c5` (`HEAD`, verified)
- **Frozen engine checked against:** `d358de8` (`CONTRACT_v1.3_AMENDMENT_1.md`)
- **Blinding:** Contains zero investigation prompt text, parameters, or oracle values. `.physlab_tmp/m3_escrow/prat/` was not read.

---

## 1. `docs/AUTHORING_GUIDE.md` (edited directly)

### (a) Accuracy against `physlab/` at `d358de8`
Every claim in the guide was checked against `physlab/cli.py`, `lint.py`, `ledger.py`, `receipt.py`, `equations.py`, `registry.py`, `omc.py`, and `allowlist.toml` at `d358de8`. The following factual inaccuracies and omissions were found and fixed directly in `docs/AUTHORING_GUIDE.md` (137 lines, within the ~150-line C-2 target):

1. **Stale engine SHA (L1):** Updated `9e07d06` → `d358de8` per `CONTRACT_v1.3_AMENDMENT_1.md` (`AM1-1`).
2. **Invalid non-SI unit example `"°C"` (L63 — high impact):** `physlab/allowlist.toml [units]` uses ASCII unit strings (`degC`, `cm2`, `uF`, `Ohm`, etc.), not `°C`. Writing `Param(..., unit="°C", ...)` fails `A-12b` (`RF-TRACE: unknown unit '°C'`). Changed to `"cm"`, `"degC"`, `"mF"` and pointed users to `[units]` in `physlab/allowlist.toml`.
3. **`verdict` vs `verdict_physical` and missing `receipt_sha256` (L9, L20):** `physlab.cli` emits `verdict: "accepted"` and `verdict_physical: "verified"` on a passing run (not `verdict: "verified"`), plus `receipt_sha256` needed for `answer.json`. Updated both lines so user sweep scripts check the right fields.
4. **`check` runtime mischaracterised as "Lint only; fast" (L19):** `cli.py:87` calls `lint_file(..., run_layer_b=True)` by default, which runs OMC flattening and builds the cached compiled bundle on the first call (~30–40 s, confirmed in pilot P-2 `plog.jsonl` L14). Corrected and added `[--mode simulate|equilibrium]`.
5. **`equations` missing `--allow-pack` (L22):** `cli.py:32` requires `--allow-pack` for `equations` on models using `PhysLab.Pack.*`. Added `[--allow-pack]`.
6. **`plog.py` invocation clarity (L12–15, pilot finding 2):** Added an explicit note not to repeat `python -m physlab.cli` after `--`, plus a concrete `simulate` example line.
7. **`explain` description (L18):** Aligned with actual `cli.py:8–18` behaviour (accepts full path, row ID, short class name, or connector name; returns ports, mandatory/banned modifiers, bounds, `init` variables, and connector definitions).
8. **Dissipative `useHeatPort=true` scope (L60):** Broadened from electrical resistive elements only to dissipative elements generally (resistive, switching, or damping), matching `allowlist.toml` (`Damper`, `Resistor`, switches, diodes) while staying domain-neutral.
9. **Initial-condition parameters (L69):** Noted that some components take initial-condition parameters (`init.param_fixed`) instead of `.start`/`.fixed`, shown under `init` in `explain`.
10. **Observable expression operators/functions (L79):** Added `^` and standard `eval_expr` functions (`sqrt`, `abs`, `ln`, `exp`, `min`, `max`) supported by `registry.py:152–188`.
11. **Sweeps & N-16 wording (L87–90):** Renamed `Periodic forcing.` → `Periodic or fast dynamics.` (N-16 and `--min-period` apply equally to natural oscillations, as seen in P-2); noted that `--override` targets non-`final` top-level `Real`/SI parameters and rebuilds structural parameters automatically when needed (`receipt.py:63–69`); added `--min-period T` alongside `--intervals N` / `Interval` for clearing `RF-REFINEMENT`.
12. **Refusal table precision (L103, L108):** Clarified `RF-DATUM` includes shared gravity/ambient-pressure datums and `RF-LEDGER-ENERGY` covers mass and momentum ledgers (`ledger.py:383–385`). All 20 `REFUSAL_CODES` in `registry.py:19–23` are accounted for.

### (b) Investigation-specific hints (`I-1`–`I-6`) and known-issues blinding (`C-2`)
- **Clean.** No phrasing in `docs/AUTHORING_GUIDE.md` hints at any specific investigation in `I-1`–`I-6`, discloses which steps are negative probes, or goes beyond standard user documentation.
- Specifically checked potentially sensitive items:
  - `Ground` per galvanically separate island (L61): textbook Modelica/SPICE electrical requirement (`DATUM-REF`), already demonstrated in `benchmarks/r3a/` (OD-5).
  - `NLSJac0` non-zero `start=` guidance (L70): generic OpenModelica nonlinear algebraic-loop rule, also seen in `benchmarks/r1b/`; names no component or topology.
  - `--min-period T`, `equilibrium` constant-input scope, and exact SI `unit=` on observables: previously converged audit mitigations (`AUDIT_RESPONSE_PRAT.md` §3), completely investigation-neutral.
  - Withheld known issues (`N-7`, `N-13`, `N-14`, `N-15`, `N-19`, `N-20`, `N-22`) are **not** disclosed.

### (c) Remaining gaps
None blocking. Pilot P-1/P-2 friction (Modelica reserved keyword `block` triggering `A0-03`, and post-processing CSVs for threshold crossings) is already well-handled by actionable refusal messages and §4/§6.

---

## 2. `scripts/m3/*.py` (reported for Prat; not edited)

Current LOC by `splitlines()` across `scripts/m3/*.py`: **276 / 300 LOC** (`plog.py` 75, `grade.py` 87, `harvest.py` 53, `check_review.py` 61; 24 LOC headroom).

### Required fixes before freeze

1. **`scripts/m3/check_review.py` — fails to enforce `schema`, `origin`, non-empty packet hashes, finite non-bool `wall_s`, and non-placeholder findings (~+4 LOC):**
   - **High (`schema` / `origin` gap):** `physlab/receipt.py:180` (`attach_review`) rejects any review without `schema == "physlab-review/1"` and `origin == "llm_review"`, yet `check_review.py` checks neither. It can report `"bindable": true` (exit 0) for a record that `bind-review` will refuse with `RF-TOOLCHAIN`. Add checks for both fields.
   - **Medium (missing packet hash `None == None`):** At L24, `if got.get(key) != want.get(key)` passes if both sides are `None`/empty. Change to `if not want.get(key) or got.get(key) != want.get(key)`.
   - **Medium (`wall_s` edge cases):** At L45, `isinstance(True, int)` is `True`, and `NaN` / `-1.0` pass `isinstance(..., (int, float))`. Check `isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w) or w < 0`.
   - **Medium (whitespace / untouched template placeholders & non-dict `reviewer`):** At L38–39, check `isinstance(f.get(k), str) and f[k].strip() and not f[k].strip().startswith("<")` for `evidence_anchor` and `description` (and ensure `isinstance(reviewer, dict)` at L41). Do **not** restrict `category` to the 6 strings in `review.py`'s template, since C-10 trap classes 6 and 7 (`horizon`, `convention`) extend beyond those 6.

2. **`scripts/m3/harvest.py` — relative `receipt_paths` resolve against CWD instead of `author_dir` (~+4 LOC):**
   - **High:** At L24–26 and L33, `Path(path).parent` resolves relative paths against `Path.cwd()`. In both pilots P-1 and P-2, Zu wrote `"path": "runs/verified-.../receipt.json"` (relative to `author_dir`). Those runs were harvested only because `plog.jsonl` happened to carry absolute `run_dir` paths. If `answer.json` lists a relative path (either relative to `author_dir` or relative to the worktree root `.physlab_tmp/...`), `harvest.py` should resolve candidates against `author` and the worktree root (`author.parents[2]` when under `.physlab_tmp/m3_author/<ID>`) in addition to `Path(path)`.

3. **`scripts/m3/grade.py` — refusal rationale, status/oracle edge cases, and non-dict `answers` (~+6 LOC):**
   - **Verified working:** `interval` with optional `nominal` (L23–24 ignores `nominal` cleanly and checks `lo <= value <= hi` per `STUDY_FORMATS.md` §3); exact SI `unit` string match (L47–50); non-finite / `bool` rejection (L17–18); missing slots fail step (L44–46); `extra_slots` recorded without silently hiding failures (L54–56); `step_1` omitted in oracle cleanly ignored (L67–68).
   - **Medium (refused step missing `rationale` & missing-step message):** Per v1.3 C-3/C-9, a refusal requires both a valid `disposition` and a non-empty `rationale`. At L32, `grade.py` passes an empty/missing `rationale`. Require `bool(str(got.get("rationale") or "").strip())` (or fail with `"missing rationale"`), and surface `"got_disposition": got.get("disposition")`. Also at L33–35, if `status is None`, report `"step missing"` rather than `"disposition None not in [...]"`.
   - **Medium (unexpected `status` & malformed oracle fail-closed):** At L37–40, an unexpected non-None status (e.g. `"partial"`) reports `"step missing"`; report `f"unexpected status {status!r}"`. Fail closed if `expected.get("status") not in ("answered", "refused")` or if `not steps` (currently an empty oracle `steps: {}` yields `pass: True`).
   - **Low/Medium (defensive schema checks):** Guard `answers = got.get("answers")` with `isinstance(..., dict)` (a non-empty list would raise `AttributeError`), check `answer.get("track") in ("A", "C")` in `problems`, and optionally check `lo <= hi` / `limit >= 0` in `check_band`.

4. **`scripts/m3/plog.py` — missing diagnostic text on `check`, `equations`, and G-lint failures (~+4 LOC):**
   - **Medium (P3 friction-classification telemetry gap):** Currently `messages` is populated only from `receipt["messages"]` when `receipt.json` exists (L45–51). As seen in P-1 `plog.jsonl` L7–8, `check` failures log `finding_rules` (`["A0-03"]`) with **no message text**, and `simulate` G-lint failures log only the generic `"Authored model failed G-lint"` from `receipt["messages"]` rather than the actual `lint["findings"]` messages. Capturing up to 5 finding messages from `out.get("findings")` (for `check`/`equations`) and from `lint.get("findings")` / `effective_findings` (for `simulate`/`equilibrium`) makes `plog.jsonl` self-sufficient for P3 friction classification and `actionable` auditing.

### LOC cap check
All four improvements above add ~18 LOC → **~294 / 300 LOC** (or ~288 LOC if 1–2 verbose docstring lines are trimmed), staying cleanly within the C-2 **≤ 300 LOC** cap.

---

## 3. `docs/m_next_3/handoff/ZU_BRIEF_TEMPLATES.md`

### Findings

1. **Duplicate, contradictory `Checkout:` blocks in Track C (L52–56 — must fix):**
   - L52 says `Checkout: your current working directory (a fresh worktree at commit <SHA>); use it only as a place to work.`
   - L56 immediately contradicts it with `Checkout: C:\z\<ID>-C, a fresh short-path worktree prepared for you; cd into it first.`
   - Fix: remove the stale L52 sentence and keep one coherent `Checkout:` paragraph. (Note: Track C does not run OMC/MSL, so it does not actually hit the Windows MSL path limit; if Prat keeps `C:\z\<ID>-C` for uniform harvesting, also update `After each session (Prat)` steps 0 and 2 so they cover `<ID>-C` as well as `<ID>`.)

2. **Short-path worktree `C:\z\<ID>` vs `delegate_task(..., isolation: "worktree")` (C-7 operational check):**
   - Keeping `isolation: "worktree"` on `delegate_task` is **good for blinding**, because the child's initial working directory is an escrow-free worktree rather than the main repo root (where `.physlab_tmp/m3_escrow/` lives).
   - **Action needed before scored runs:** `PILOT_RECORD.md` tested `C:\z\t0` with `physlab`, but has not yet confirmed that a **Codex `delegate_task` child** (`isolation: "worktree"`) is permitted by its sandbox to `cd` into and write inside an external short-path worktree `C:\z\<ID>` (and that the unused T3 worktree is left clean/unmodified). Run a 1-turn throwaway smoke check before Track A begins, and record the short-path `C:\z\<ID>` workaround against literal C-7 in the Phase 1 run log (blinding and zero-escrow isolation are strictly preserved).

3. **Allowed/forbidden inputs vs v1.3 C-7 (Track A L17–21 — minor tightening):**
   - Matches C-7 well, including the new **no-patching rule** (L34–36), which cleanly closes pilot finding 1 (`sitecustomize`, `PYTHONPATH`, drive aliases/monkeypatching). Suggest adding "no symlinks/junctions" alongside drive aliases.
   - Tighten L17–21 to a strict whitelist for Track A: read **only** `docs/AUTHORING_GUIDE.md`, `physlab/`, `benchmarks/`, and `.physlab_tmp/m3_author/<ID>/`; do not read anything else in the repo (explicitly covering top-level `README.md` — which still states stale Wave-1 exclusions — and `POLICY.md`, and clarifying "run `scripts/m3/plog.py`, do not read `scripts/`").

4. **Track C wording parity with Track A:**
   - **Verified identical:** Both Track A (L42–43) and Track C (L80–81) paste the exact same `=== QUESTION <ID> ===\n<PROMPT>` block (`prompt.md` is plain physics for I-2, I-3, I-5 with zero Modelica references).
   - **Minor parity addition (L69–73):** Explicitly state in Track C's `answer.json` note that values are SI numbers and `kind` is `"post_processed"` (from a listed analysis script) or `"analytical"` (matching guide §8 for Track A).

5. **Leakage check:**
   - **Clean.** Zero prompt text, parameters, oracle values, negative-probe hints, or withheld known issues (`N-7`–`N-22`) appear anywhere in the templates.

---

## 4. Readiness Verdict for Freezing Guide and Scripts

**Verdict: CONDITIONAL GO (nearly ready; small pre-freeze patch required).**

- **`docs/AUTHORING_GUIDE.md`:** **READY TO FREEZE** as edited in this commit (pending Prat's quick diff check).
- **`scripts/m3/*.py`:** **HOLD FOR SMALL PATCH** — apply the four targeted fixes in §2 (~18 LOC, staying ≤ 300 LOC), especially `check_review.py` (`schema`/`origin` + non-empty packet hashes + `wall_s`), `harvest.py` (relative `receipt_paths`), `grade.py` (refusal rationale + fail-closed checks), and `plog.py` (lint/check messages). Re-run `grade.py` and `harvest.py` sanity checks against the pilot fixtures and `check_review.py` against a review-record fixture.
- **`docs/m_next_3/handoff/ZU_BRIEF_TEMPLATES.md`:** **HOLD FOR SMALL PATCH** — remove the duplicate Track C `Checkout:` block, align `After each session` for `<ID>-C`, apply the Track A whitelist/Track C `kind` tweaks, and run one brief smoke check confirming a Codex `delegate_task` (`isolation: "worktree"`) child can execute `plog.py` inside a pre-created `C:\z\<tmp>` worktree without sandbox errors.

Once Prat applies those patches and confirms the `C:\z\<tmp>` Codex smoke test, **the guide and scripts are ready to freeze** and Phase 1 oracle sealing / up-front second oracles / Track A authoring can proceed.
