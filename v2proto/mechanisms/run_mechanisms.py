"""Developmental mechanism tests of the v2 prototype (Pro round 2, five families; family 5 is the review pass).
Each family has a hard case and a valid control, with locked budgets. Run from the checkout root:
    python v2proto/mechanisms/run_mechanisms.py
Prints one line per case and writes v2proto/mechanisms/results.json. Not a blind test: Prat built and ran it."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from v2proto import helpers as h  # noqa: E402
from v2proto.evidence import Evidence  # noqa: E402
from v2proto.runner import Model  # noqa: E402

OUT = HERE.parents[1] / ".physlab_tmp" / "v2proto_mechanisms"
OUT.mkdir(parents=True, exist_ok=True)
ev = Evidence(OUT / "evidence.json", "mechanism tests")
rows = []


def case(family, name, slot, unit, fn, runs, truth, definition, budget_abs, budget_rel=0.0, expect=""):
    value = ev.claim(slot, unit, fn, runs, definition, budget_abs, budget_rel)
    c = ev.doc["claims"][slot]["reproduced"]
    err = None if value is None else abs(value - truth)
    ok = err is not None and err <= budget_abs + budget_rel * abs(truth)
    rows.append({"family": family, "case": name, "slot": slot, "value": value, "truth": truth,
                 "status": c["status"], "dominant": c["dominant_factor"], "spread": c["spread"],
                 "problems": c["problems"], "within_budget_of_truth": ok, "expect": expect})
    print(f"{family:10s} {name:34s} value={value!s:22.22s} truth={truth:<10.6g} status={c['status']:15s} "
          f"true-error-ok={ok}  dominant={c['dominant_factor']}")


# 1a. Observation aliasing: commensurate base grid samples only zeros of sin^2(2 pi 50 t)
m = Model(HERE / "Alias.mo")
runs = m.variants(stop=1.0, intervals=100, tol=1e-8)
case("aliasing", "sampled mean, 100-interval base", "alias.sampled", "1",
     lambda r: h.mean(r, "y", 0.0, 1.0), runs, 0.5, "time mean of y on [0,1] from samples", 1e-6, 1e-4,
     "grid variant (incommensurate) should expose it: not_reproduced")
case("aliasing", "control: native accumulator E(1)", "alias.accum", "1",
     lambda r: float(r["E"][-1]), runs, 0.5, "E(1) from der(E)=y", 1e-6, 1e-4, "reproduced, correct")

# 1b. Narrow forcing the solver may step over
m = Model(HERE / "Pulse.mo")
runs = m.variants(stop=1.0, intervals=100, tol=1e-6)
case("narrow", "x(1), default steps, 100 intervals", "pulse.default", "1",
     lambda r: float(r["x"][-1]), runs, 1.0, "x at t=1", 1e-6, 1e-4,
     "risk: all variants miss the pulse together (shared blind spot)")
runs = m.variants(stop=1.0, intervals=100, tol=1e-6, max_step=2.5e-4)
case("narrow", "control: max_step = w/4", "pulse.maxstep", "1",
     lambda r: float(r["x"][-1]), runs, 1.0, "x at t=1 with max_step 2.5e-4", 1e-6, 1e-4, "reproduced, correct")

# 2. Window ending at a recorded jump (native event rows)
m = Model(HERE / "Jump.mo")
runs = m.variants(stop=1.0, intervals=100, tol=1e-8)
case("jump", "mean on [0, 0.5] (window ends at jump)", "jump.left", "1",
     lambda r: h.mean(r, "y", 0.0, 0.5), runs, 0.0, "time mean of y on [0, 0.5]", 1e-9, 0.0, "0, not 0.25")
case("jump", "control: mean on [0.5, 1]", "jump.right", "1",
     lambda r: h.mean(r, "y", 0.5, 1.0), runs, 1.0, "time mean of y on [0.5, 1]", 1e-9, 0.0, "1")

# 3. Slow tail: the finite-cycle statistic is correct; an asymptotic claim would not be
m = Model(HERE / "TwoMode.mo")
runs = m.variants(stop=8.0, intervals=8000, tol=1e-9)
truth8 = math.exp(-7) - math.exp(-8) + 1e6 * (math.exp(-7e-6) - math.exp(-8e-6))
case("slow-tail", "finite 8th-cycle mean (what is asked)", "tail.finite8", "1",
     lambda r: h.mean(r, "y", 7.0, 8.0), runs, truth8, "mean of y over cycle 8", 1e-6, 1e-6, "reproduced, correct")
screen = h.cycles(runs["tol"], "y", 1.0, 0.0, 8)
rows.append({"family": "slow-tail", "case": "cycles() screen on the same run", "screen": screen,
             "asymptotic_truth": 0.0, "expect": "screen_only; small tail_single_mode must not be read as settling"})
print(f"{'slow-tail':10s} {'cycles screen':34s} rho={screen['rho']:.4f} tail_single_mode={screen['tail_single_mode']:.3g} "
      f"(asymptotic mean is 0; last-cycle mean {screen['means'][-1]:.6f})")
m = Model(HERE / "TwoMode.mo")
runs = m.variants(stop=8.0, intervals=8000, tol=1e-9, params={"tau_slow": 1e-3})
truth8c = math.exp(-7) - math.exp(-8)
case("slow-tail", "control: slow mode removed (tau 1e-3)", "tail.control", "1",
     lambda r: h.mean(r, "y", 7.0, 8.0), runs, truth8c, "mean of y over cycle 8", 1e-6, 1e-6, "reproduced, correct")

# 4. Assertions: a genuine sustained bound excursion vs a valid control
m = Model(HERE / "ExcursionControl.mo")
for g, exp_ in ((1.02, "inconclusive (status assertion)"), (0.98, "reproduced")):
    runs = m.variants(stop=20.0, intervals=200, tol=1e-6, params={"gain": g})
    case("assertion", f"gain {g}", f"exc.{g}", "1", lambda r: float(r["f_liq"][-1]), runs, g,
         "f_liq at t=20", 1e-6, 1e-4, exp_)

ev.write()
(HERE / "results.json").write_text(json.dumps(rows, indent=1, default=float), encoding="utf-8")
