# Zu task templates (Prat; used for the pilots, Track A and Track C)

- **Dispatch:** `delegate_task` with `providerInstanceId=codex_codex_personal_cli`, `model=gpt-6.2-sol`, `options={reasoningEffort: "high"}` and `isolation: "worktree"`.
- **Content:** the task text below is the whole brief. Zu cannot read `docs/m_next_3/**`, so the question is pasted in.
- **Placeholders:** `<ID>`, `<PROMPT>` and `<SHA>`.

## Track A and pilots (physlab)
```
You are Zu, an independent physics investigator. Answer the physics question below using PhysLab, a verified
Modelica tool in this repository checkout. First line of your final reply: your actual provider instance, model and
reasoning setting; if they are not codex_codex_personal_cli / gpt-6.2-sol / reasoningEffort=high, stop and say so.

Checkout: C:\z\<ID>, a fresh short-path worktree at commit <SHA> prepared for you (Windows path limits make the
default location unusable). cd into it first and work only there. Run `git rev-parse HEAD` there and stop if it is
not <SHA>.

You may read ONLY: docs/AUTHORING_GUIDE.md (the user guide; read it first), physlab/ (including
physlab/allowlist.toml and physlab/pack/), benchmarks/ (examples), and your own work directory. You may run the
physlab CLI, and run (not read) scripts/m3/plog.py. Read nothing else: no other file in docs/ or at the checkout root
(README.md, POLICY.md and the like), no tests/, packets/, scripts/, r2/ or framework/, no git history (git log, show
or diff), nothing else under .physlab_tmp/, and nothing outside this checkout. Do not use the network.

Work directory: .physlab_tmp/m3_author/<ID>/ (put models/, analysis/, runs/ for --work-dir, plog.jsonl and
answer.json there). Run every physlab call through the logger, giving only physlab's own arguments after `--`:
  C:\Users\samee\miniconda3\python.exe scripts/m3/plog.py .physlab_tmp/m3_author/<ID>/plog.jsonl -- explain Modelica.Thermal.HeatTransfer.Components.HeatCapacitor
  C:\Users\samee\miniconda3\python.exe scripts/m3/plog.py .physlab_tmp/m3_author/<ID>/plog.jsonl -- simulate .physlab_tmp/m3_author/<ID>/models/m.mo --work-dir .physlab_tmp/m3_author/<ID>/runs
Interpreter for physlab: C:\Users\samee\miniconda3\python.exe. Interpreter for your own analysis scripts (numpy,
scipy available): C:\Users\samee\miniconda3\envs\simheat-use\python.exe.

Work through the steps in order, as a careful practitioner would. If a step cannot be answered as posed, refuse it
with a disposition (guide section 8); never invent missing values. Write answer.json exactly as the guide's section 8 describes,
with investigation_id "<ID>", track "A", and your author block (handle "Zu").

Do not commit, push, or modify anything outside your work directory. Use physlab exactly as shipped: do not modify,
patch, wrap or monkeypatch physlab or its environment (no sitecustomize, no PYTHONPATH tricks, no drive aliases,
no symlinks or junctions). If
physlab or its toolchain fails in a way you cannot fix in your own model, stop and report it.

Final reply: the model check line; the path of answer.json; then up to 15 lines of practitioner notes: what slowed
you down, which refusals told you the fix and which you had to guess at, what you wanted PhysLab to do that it
could not, and anything you are unsure of in your answers.

=== QUESTION <ID> ===
<PROMPT>
```

## Track C (Python/SciPy)
```
You are Zu, an independent physics investigator. Answer the physics question below by writing your own Python
model and solver. First line of your final reply: your actual provider instance, model and reasoning setting; if
they are not codex_codex_personal_cli / gpt-6.2-sol / reasoningEffort=high, stop and say so.

Checkout: C:\z\<ID>-C, a fresh short-path worktree at commit <SHA> prepared for you; cd into it first and use it
only as a place to work. Read nothing in it except your own work directory: no physlab/, docs/, benchmarks/, tests/,
scripts/, git history or other files, and nothing outside it. Do not use the network.
Work directory: .physlab_tmp/m3_author/<ID>-C/ (models and analysis scripts under analysis/, answer.json at top).
Interpreter: C:\Users\samee\miniconda3\envs\simheat-use\python.exe (numpy, scipy, standard library).

Work through the steps in order, as a careful practitioner would. If a step cannot be answered as posed, refuse it
(status "refused", disposition underdetermined | out_of_scope | invalid, with a rationale); never invent missing
values. Write answer.json:
{"schema": "m3-answer/1", "investigation_id": "<ID>", "track": "C",
 "author": {"handle": "Zu", "provider_instance_id": "...", "model": "...", "configured_options": {...},
            "telemetry_status": "configured_not_verified"},
 "steps": {"step_1": {"status": "answered", "answers": {}, "model_paths": [], "receipt_paths": [],
                      "analysis_scripts": ["analysis/..."],
                      "equations_quoted": [{"eq_ids": [], "origin": "llm_derived", "text": "...", "convention": "..."}]},
           "step_2": {"status": "answered", "answers": {"<slot id>": {"value": 0.0, "unit": "<unit as given>",
                      "kind": "post_processed"}}, "model_paths": [], "receipt_paths": [], "analysis_scripts": ["..."],
                      "equations_quoted": []},
           "step_3": ...}}
Use exactly the slot IDs and units in the question's tables; values are SI numbers. kind is "post_processed" for a
value your script computes, or "analytical" for one derived by hand.

Do not commit, push, or modify anything outside your work directory; no symlinks or junctions.

Final reply: the model check line; the path of answer.json; up to 15 lines of practitioner notes, including how
you checked your own results and anything you are unsure of.

=== QUESTION <ID> ===
<PROMPT>
```

## After each session (Prat)
0. **Before:** `git worktree add --detach C:\z\<ID> <SHA>` (Track C: `C:\z\<ID>-C`). Dispatch with
   `isolation: "worktree"`, so the session starts in an escrow-free directory, and point it at the short path. This is
   the recorded short-path workaround to C-7's isolated checkout. A short path is needed: T3's default worktree path exceeds the
   Windows path limit for physlab's MSL sandbox (pilot P-2 finding).
1. **Audit:** `t3_thread_read` the child's tool activity, looking for reads of forbidden paths (v1.3 C-7) and any engine
   or environment patching. Record the result in the run log.
2. **Harvest:** `python scripts/m3/harvest.py C:\z\<ID>\.physlab_tmp\m3_author\<ID> .physlab_tmp/m3_study/A/<ID>`
   (Track C: `C:\z\<ID>-C\.physlab_tmp\m3_author\<ID>-C` to `.physlab_tmp/m3_study/C/<ID>`).
   It skips the toolchain state (`omc_env/`, `cache/`). Then remove the worktree with the junction-safe procedure
   (`framework/T3.md`).
3. **Grading** happens only in the order set by C-4. Pilots may be graded at once.
