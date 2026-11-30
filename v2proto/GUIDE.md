# PhysLab v2 prototype: author guide

You answer a physics question with **ordinary native Modelica**, run by pinned OpenModelica 1.27 with MSL 4.1.0, plus a short Python analysis.
- Any valid Modelica is allowed: free equations, sub-models, `extends`, functions and literals.
- There is no allowlist or grammar.
- What PhysLab adds is an **evidence record**: it binds each reported number to the runs and the analysis that produced it, and to the same analysis repeated on numerical variants.

## Setup
- **Python:** `C:\Users\samee\miniconda3\envs\simheat-use\python.exe` (NumPy and SciPy available).
- **Working directory:** run your scripts from the checkout root, so `import v2proto` works, or put the root on `sys.path`.
- **Your files:** models, scripts and outputs go in your work folder (named in your brief), inside the checkout's `.physlab_tmp/`.

## Model → runs
```python
from v2proto.runner import Model
m = Model("<work>/models/Rig.mo")                       # builds once; m.diagnostics lists OMC warnings/errors
r = m.run(stop=10.0, intervals=2000, tol=1e-6)            # one run; also method="ida"|"cvode"|"gbode", params={...}
r.ok, r.meta["status"], r.meta["solver_log"], r.meta["warnings"], r.meta.get("log_tail")
r.t, r["c.v"], r.names()                                   # time and any variable as NumPy arrays
runs = m.variants(stop=10.0, intervals=2000, tol=1e-6)     # base, tol (÷100), grid (10x+7), method (gbode)
```

**Run behaviour:**
- **A failed run never raises.** `r.ok` is False and `r.meta["log_tail"]` holds the raw OMC output. Read it: it is usually specific.
- **`params={"name": value}`** changes a non-structural parameter without rebuilding.
- **Event instants appear twice in the output,** once before and once after the event, at the same time. Do not deduplicate them or interpolate across them.
- **The variable is the output.** Declare anything you need as a Modelica variable, for example an energy accumulator `Real E(start=0, fixed=true); equation der(E) = P;`.
- **Equations:** `m.math_xml` is OMC's flattened DAE: equations, variables and aliases.

## Claims: binding answers to evidence
```python
from v2proto.evidence import Evidence, verify_binding
ev = Evidence("<work>/evidence.json", "<investigation id>", prompt_path="<work>/prompt.md")
ev.model(m)

def p_avg(run):                       # your analysis: run -> float. Keep it a small, plain function.
    ...
value = ev.claim("s2.p_avg", "W", p_avg, runs, definition="time-mean of ... over [t0, t1]",
                 budget_abs=1e-6, budget_rel=1e-3)
ev.balance("energy", runs["tol"], storage=lambda r: ..., net_inflow=lambda r: ...,
           boundary="what is inside", provenance="where each term comes from", budget_abs=...)
ev.write()
ev.answer(["s2.p_avg", ...], "<work>/answer.json")
assert verify_binding("<work>/answer.json", "<work>/evidence.json") == []
```

**How `claim` works:**
- It applies **your analysis function** to every run in `runs`.
- It reports the value from the tight-tolerance run.
- It records the **observed spread** for each factor: tolerance and grid against base; method against tol.
- It names the dominant factor, records the source of your analysis, and sets the status:
  - `reproduced`: spread within the budget;
  - `not_reproduced`: spread over the budget, with a hint on which factor to change;
  - `inconclusive`: a run failed, or the analysis failed.
- Use the budgets your brief gives you; they are locked.
- **Observed spread is evidence, not an error bound.** If every run could miss the same feature (a pulse narrower than the grid, a slow tail, a peak between samples), say so in your notes and resolve it, for example with a finer grid in the variants, a longer run, or an analytical check.

## What to deliver
- **`answer.json`**, written by `ev.answer`, with exactly the slot IDs and units in your brief.
- **`evidence.json`.**
- **Your model(s) and analysis script(s).**
- **`notes.md`**, short:
  - the governing equations you relied on, with where they come from (your model, or `m.math_xml` IDs);
  - your assumptions and idealisations;
  - anything unresolved and why.

**Refusing a slot:** if the question cannot be answered as posed, leave the slot out of `answer.json` and give a specific reason in `notes.md`. Never invent a missing value.
