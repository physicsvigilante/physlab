# M-next-3 Phase 1: study file formats

- **Author:** Prat, as engineering lead, on 2026-11-30; amended by Gunji on 2026-11-30 (scientific design refinements to §1–§3 and §5).
- **Implements:** v1.3 C-2, C-5, C-9 and C-10 (`CONTRACT_v1.3_ADDENDUM.md`).
- **Consumers:** `scripts/m3/` reads these formats; setters and authors write them.

## 1. Escrow layout (setters; C-5)
```
.physlab_tmp/m3_escrow/<setter>/<ID>/      setter = gunji | prat;  ID = I-1 … I-8
  prompt.md           author-facing question (Track A); released to the coordinator after the guide/scripts freeze
  prompt_track_c.md   optional, only if the Track C wording must differ (I-2, I-3, I-5); otherwise prompt.md is used
  oracle.json         embargoed until the Track B reviews are complete (C-4, C-5)
  solver/             physlab-independent solver scripts, notes, idealisations.md, limit checks
```
- **Feasibility checks** (optional `physlab` models/runs by a setter) live outside `<ID>/` (e.g., `.physlab_tmp/m3_escrow/<setter>/_feasibility/`) so they are never hashed into `<ID>/` or confused with the independent oracle.
- **Pilots** are not blind: they live in `.physlab_tmp/m3_pilots/<P-n>/`, with the same files.
- **Sealing:** each setter commits `docs/m_next_3/seal/<setter>.json` (the format is in §5) **before authoring.** Only hashes are committed.

## 2. Prompt format (`prompt.md`)
- Plain physics, in this order:
  1. a **setup** paragraph that states every quantity and idealisation the answer depends on (C-5 determinacy), in physical terms using SI or standard allowlisted non-SI units (e.g. `°C`, `mF`, `mH`, `kPa`, `g`, `L`, `cm²`) where physically natural (supporting unit-conversion tracing and C-10 Trap 3);
  2. then **Step 1, Step 2 and Step 3,** as in proposal §3.2.
- **Use no Modelica class names, component names, observable names or stop times.** An embedded negative probe is worded like any other step, includes a matching output-slot table, and is **not** marked.
- **End each step with an output-slot table.** The grader keys on the slot IDs:

  | slot | quantity | unit |
  | --- | --- | --- |
  | `s2.t_full_melt` | time at which the body is fully molten | `s` |

- **Slot rules:**
  - IDs are `s<step>.<name>`, using `[a-z0-9_]`.
  - Units are exact SI strings matching `physlab/allowlist.toml` (with `"1"` for dimensionless quantities), written exactly as the author must report them.
  - Step 1 has no numeric slots. Its governing equations are judged by the analyst, not by the grader.

## 3. Oracle format (`oracle.json`, schema `m3-oracle/1`)
```json
{"schema": "m3-oracle/1", "id": "I-3", "setter": "gunji",
 "steps": {
  "step_2": {"status": "answered", "slots": {
     "s2.p_avg":  {"unit": "W", "band": {"type": "abs_rel", "value": 0.0, "a": 0.0, "r": 1e-3}},
     "s2.r_best": {"unit": "Ohm", "band": {"type": "interval", "lo": 0.0, "hi": 0.0, "nominal": 0.0}}}},
  "step_3": {"status": "refused", "dispositions": ["out_of_scope"], "rationale_basis": "…"}},
 "idealisations": ["…"], "limit_checks": ["…"], "method": "…"}
```
- **Band types** (C-5 principles):
  - `abs_rel` passes when `|x − value| ≤ a + r·|value|`.
  - `interval` passes when `lo ≤ x ≤ hi`. An optional `nominal` records the setter's point estimate inside `[lo, hi]` for C-5 second-oracle comparison (`1/5` of the band); `grade.py` checks only `[lo, hi]`.
- **Optima** use two slots: the objective value (`abs_rel`) and the argmax (`interval`).
- **Steps:** a step with `"status": "refused"` expects a refusal whose `disposition` is in `dispositions` (optional `rationale_basis` documents the required physical/scope basis for the analyst's Class D audit). Step 1 may be omitted.

## 4. Author answer (`answer.json`, schema `m3-answer/1`; C-9)
```json
{"schema": "m3-answer/1", "investigation_id": "I-3", "track": "A",
 "author": {"handle": "Zu", "provider_instance_id": "codex_codex_personal_cli", "model": "gpt-6.2-sol",
            "configured_options": {"reasoningEffort": "high"}, "telemetry_status": "configured_not_verified"},
 "steps": {
  "step_1": {"status": "answered", "answers": {},
             "model_paths": ["models/base.mo"],
             "receipt_paths": [{"path": "…/receipt.json", "receipt_sha256": "…", "math_path": "…/math.json"}],
             "analysis_scripts": [],
             "equations_quoted": [{"eq_ids": ["eq12"], "origin": "omc_dae_flat", "text": "…", "convention": "…"},
                                  {"eq_ids": [], "origin": "llm_derived", "text": "…", "convention": "…"}]},
  "step_2": {"status": "answered", "answers": {"s2.p_avg": {"value": 1.23, "unit": "W", "kind": "post_processed"}},
             "model_paths": ["…"], "receipt_paths": ["…"], "analysis_scripts": ["analysis/sweep.py"], "equations_quoted": []},
  "step_3": {"status": "refused", "disposition": "out_of_scope", "rationale": "…"}}}
```
- **`kind`** records where the number came from:
  - `simulated`: read directly from a physlab receipt's answers or observables;
  - `post_processed`: computed by an author script, which must be listed in `analysis_scripts`;
  - `analytical`: derived by hand.

  It is the main input for class X attribution.
- **Dispositions:** `out_of_scope`, `underdetermined` or `invalid`.
- **Track C:**
  - `model_paths` and `receipt_paths` are empty;
  - the solver code goes in `analysis_scripts`;
  - `equations_quoted` holds the stated equations, with `eq_ids` empty and `origin` set to `llm_derived`.

## 5. Seal manifest (`docs/m_next_3/seal/<setter>.json`, schema `m3-seal/1`)
```json
{"schema": "m3-seal/1", "setter": "gunji", "sealed_at": "<ISO time>",
 "items": [{"id": "I-1", "files": {"I-1/prompt.md": "<sha256>", "I-1/oracle.json": "<sha256>", "I-1/solver/…": "<sha256>"}}]}
```
- **Paths** are relative to `.physlab_tmp/m3_escrow/<setter>/`.
- **Every file under the item directory is listed.**
- **Re-sealing** after an up-front reconciliation appends a `{sealed_at, reason, items}` entry to an optional `"revisions"` list while preserving the initial `"items"` block intact.

## 6. Tooling (`scripts/m3/`)
- **`plog.py <log.jsonl> -- <physlab args…>`:** runs `python -m physlab.cli <args>` and appends one JSON line per call. Each line records the time, arguments, duration, exit code, `verdict`, `refusal`, the refusal codes from the findings, and `run_dir`. **Authors run every physlab call through it.**
- **`grade.py <answer.json> <oracle.json>`:** reports pass or fail per slot and per step (with exact unit match, missing slots, and whether a disposition matches), as JSON. It does **not** classify outcomes as S, R, X or D; the analyst does that (C-3).
- **Interpreters:**
  - **physlab** runs on `C:\Users\samee\miniconda3\python.exe` (standard library only).
  - **SciPy work** (oracles, Track C) uses `C:\Users\samee\miniconda3\envs\simheat-use\python.exe` (numpy 2.3, scipy 1.17).
