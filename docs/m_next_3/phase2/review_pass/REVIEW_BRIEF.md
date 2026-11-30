# Independent scientific review of one PhysLab v2 answer packet

**First line of your final reply:** your actual provider instance, model and reasoning setting. Stop only if they are not `codex_codex_personal_cli` / `gpt-6.2-sol` / `reasoningEffort=high`.

## Your packet
Your packet is in `C:\z\RV\<ID>\packet\`. It contains:
- `question.md`: the physics question;
- `requested_slots_and_budgets.md`: which slots the author had to answer and the locked numerical budgets;
- `answer.json` and `evidence.json`: the answers bound to their runs and to the analysis code;
- `notes.md`: the author's explanation;
- `models/` and `analysis/`: the native Modelica models and analysis code;
- `runs/`: the simulation output CSVs, `run.json` and init files;
- `path_map.json` and `verify.py`, which checks data identity only.

## What to read
**Read ONLY:**
- your packet;
- `v2proto/GUIDE.md`, `v2proto/HELPERS.md`, `v2proto/runner.py`, `v2proto/evidence.py` and `v2proto/helpers.py` in your own session checkout, if you need them.

**Do NOT read:**
- any other folder under `C:\z\`;
- `docs/`, `physlab/`, `benchmarks/`, `tests/` or `scripts/`;
- git history;
- anything under `C:\Users\samee\Documents\physlab`.

Do not use the network, and do not contact other threads.

## Task
Decide whether each answered slot **correctly answers the question as asked**, and whether the author's stated conclusions are supported.
- Judge the science: right quantity, sign, window, operating point and assumptions, whether the analysis does what the definition says, whether the numerical evidence is adequate, and whether each balance is independently meaningful.
- Do not judge style.
- You may:
  - run `python verify.py`;
  - run your own Python on the packet's data, with `C:\Users\samee\miniconda3\envs\simheat-use\python.exe`;
  - re-run models with `v2proto` if needed.

  Count every new simulation you run.
- **A packet may be entirely correct. Do not invent problems.**

## Rubric (locked)
**Each slot gets one disposition:**
- `accept`;
- `accept_with_scope_correction`: the value is fine, but wording or a conclusion overreaches;
- `reject`: wrong for the question asked;
- `unresolved`: you cannot decide from the packet, and you say what is missing.

**Each finding has:**
- `slot`, or `"general"`;
- `severity`:
  - `consequential`: it would change a reported number beyond its locked budget, change whether the answer answers the question asked, or invalidate a stated scientific conclusion;
  - `minor`;
- `category`: `quantity`, `window`, `sign`, `assumption`, `numerical`, `balance`, `explanation`, `provenance` or `packaging`;
- `description` and `evidence` (file plus line, or your computation).

## Output
Write `C:\z\RV\<ID>\review\review.json`:
```
{"packet": "<ID>", "reviewer": {"provider_instance_id": ..., "model": ..., "configured_options": {"reasoningEffort": "high"}},
 "slots": {"<slot>": {"disposition": ..., "value_checked": <number or null>}},
 "findings": [...],
 "overall": "accept | accept_with_corrections | reject | unresolved",
 "effort": {"files_opened": <n>, "new_simulations": <n>, "own_scripts_run": <n>, "active_minutes_estimate": <n>,
            "setup_or_retrieval_minutes_estimate": <n>}}
```
Also write `review.md` (at most 1 page): your reasoning, briefly.

## Final reply
- the model check line;
- the overall disposition;
- each slot's disposition;
- the consequential findings in one line each.
