"""Exact-sample checks of Prat's R0–R3 grid design, without OMC."""
import json
import math
from pathlib import Path

# This host has Python 3.10 only. Execute the unchanged refinement routines
# from the source AST and use the three applicable checked-in unit floors.
import ast
from bisect import bisect_left

source = Path("physlab/ledger.py")
tree = ast.parse(source.read_text(encoding="utf-8"))
names = {"_at", "event_split_indices", "evaluate_refinement"}
constants = {"Series", "REFINEMENT_RTOL", "RESOLUTION_RTOL"}
tree.body = [
    node for node in tree.body
    if (isinstance(node, ast.FunctionDef) and node.name in names)
    or (isinstance(node, ast.Assign) and node.targets[0].id in constants)
]
FLOORS = {"s": 1e-6, "W": 1e-5, "1": 1e-7}
exec(compile(tree, str(source), "exec"))

FREQUENCY = 200

def power(t):
    return 1 - math.cos(math.tau * math.remainder(FREQUENCY * t, 1))

def energy(t):
    return t - math.sin(math.tau * math.remainder(FREQUENCY * t, 1)) / (
        math.tau * FREQUENCY
    )

def frame(intervals):
    times = [i / intervals for i in range(intervals + 1)]
    return {"time": times, "P": [power(t) for t in times]}

def reduction(frame):
    y = frame["P"]
    return {
        "peak_W": max(y),
        "trapezoid_J": math.fsum(y[1:-1] + [y[0] / 2, y[-1] / 2]) / (len(y) - 1),
        "exact_accumulator_J": energy(1) - energy(0),
    }

base = frame(20)
nested = frame(200)
offset = frame(201)
checks = {
    "scope": "Analytic samples and existing refinement routine only, no OMC or receipt verdict",
    "exact": {"peak_W": 2, "integral_J": 1},
    "R0_R1_R3_if_exact_at_shared_times": reduction(base),
    "R2_nested_grid": reduction(nested),
    "incommensurate_control": reduction(offset),
    "existing_refinement_on_nested_grid_passes": evaluate_refinement(
        base, nested, {"P": "W"}
    )["ok"],
    "existing_refinement_on_incommensurate_grid_passes": evaluate_refinement(
        base, offset, {"P": "W"}
    )["ok"],
}
assert checks["existing_refinement_on_nested_grid_passes"]
assert not checks["existing_refinement_on_incommensurate_grid_passes"]
print(json.dumps(checks, indent=2))


