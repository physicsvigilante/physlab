"""Opus cross-check of Neon (d): rerun the 42-mutant Layer-A battery with G-trace stubbed out."""
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(REPO))
import physlab.lint as L
from r2.mutants import build_mutant_battery
from physlab.registry import load_registry
reg = load_registry()
def run(label):
    caught, miss = 0, []
    for m in build_mutant_battery():
        kw = {k: m[k] for k in ("profile", "allow_pack") if k in m}
        rep = L.lint_source(m["source"], registry=reg, run_layer_b=False, strict_trace=True, **kw)
        exp = set(m.get("expect_refusals") or [])
        got = {f.refusal for f in rep.findings}
        if rep.ok or not (got & exp if exp else got):
            miss.append((m["id"], sorted(got)))
        else:
            caught += 1
    print(label, "caught", caught, "missed", miss)
run("with G-trace")
L.verify_g_trace = lambda *a, **k: []          # stub: G-trace retired
run("G-trace stubbed")
