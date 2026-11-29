"""Opus cross-check: scratch versions of Neon's proposed deterministic G-trace replacements
(A-10b self-shorted two-port; observable-instance existence; A-06d unused parameter), run over
all 42 mutants AND all valid controls + archived R2 R-mo final models (false-positive check)."""
import re, sys, glob
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(REPO))
import physlab.lint as L
from physlab.registry import load_registry
from r2.mutants import build_mutant_battery, build_valid_controls
reg = load_registry()

def checks(src, allow_pack):
    rep = L.lint_source(src, registry=reg, run_layer_b=False, allow_pack=allow_pack)
    pm = rep.parsed
    if pm is None:
        return ["PARSE"]
    out, parent = [], {}
    def f(x):
        parent.setdefault(x, x)
        while parent[x] != x: x = parent[x]
        return x
    for a, b in pm.connections:
        parent[f(a)] = f(b)
    for name, c in pm.components.items():          # A-10b: both ports of a two-port in one set
        try: row = reg.get_class(c.type_path)
        except Exception: continue
        ports = [p["name"] for p in row.get("ports", []) if p.get("connector") not in ("RealInput", "RealOutput")]
        if len(ports) == 2 and all(f"{name}.{p}" in parent for p in ports) and f(f"{name}.{ports[0]}") == f(f"{name}.{ports[1]}") \
                and not row.get("ideal_boundary"):
            out.append(f"A-10b {name}")
    for o in (pm.trace or {}).get("observables", []) or []:     # observable instance existence
        for ref in re.findall(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+", str(o.get("expr", ""))):
            if ref.split(".")[0] not in pm.components:
                out.append(f"OBS {ref}")
    used = " ".join([*(str(v) for c in pm.components.values() for v in c.modifiers.values()),
                     *(str(p.get("binding") or "") for p in pm.parameters.values()), *pm.initial_equations,
                     *(str(o.get("expr", "")) for o in (pm.trace or {}).get("observables", []) or [])])
    for p in pm.parameters:                          # A-06d unused parameter
        if not re.search(rf"\b{re.escape(p)}\b", used):
            out.append(f"A-06d {p}")
    return out

print("== mutants M3-5/M6-x:")
for m in build_mutant_battery():
    if m["id"] in ("M3-5", "M6-1", "M6-2", "M6-4"):
        print(m["id"], checks(m["source"], m["allow_pack"]))
print("== valid controls (false positives):")
for c in build_valid_controls():
    r = checks(c["source"], c["allow_pack"]); print(c["name"], r or "clean")
print("== archived R2 R-mo final models (false positives):")
fp = 0; n = 0
for mo in sorted(glob.glob(str(REPO / ".physlab_tmp/r2_runs/submissions/R-mo/*/*/rep*/att1/model.mo"))):
    n += 1; r = checks(Path(mo).read_text(encoding="utf-8"), True)
    if r: fp += 1; print(Path(mo).parts[-5:-1], r[:4])
print("models", n, "with findings", fp)
