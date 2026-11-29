"""M-next-1 (c) scratch prototype of governing-equation exposure (G-eq).

NOT product code.  For each archived R2 R-mo model it compiles once (instantiateModel ->
flat.mo, buildModel -> *_info.json + *_init.xml) in the isolated sandbox and renders:

  View 1 (declarative, from flat.mo): connection sets (equal-potential groups, flow sums)
         + per-component equations (statement-level if-blocks preserved, asserts dropped)
         + referenced parameter values.
  View 2 (causal, from *_info.json): states (unit, MSL comment), the regular-section causal
         assignment sequence, torn/residual algebraic loops named explicitly.
  View 3 (observable chains, from *_init.xml alias/negatedAlias + *_info.json defining eqs):
         each declared __multiphysics Observable expanded to physical variables with signs.

Writes Markdown per model plus metrics.json under probe_c/out/.
"""
from __future__ import annotations
import json, re, shutil, sys
from collections import Counter, defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from physlab.omc import prepare_omc_env, msl_preamble, run_mos  # noqa: E402

SUB = REPO / ".physlab_tmp" / "r2_runs" / "submissions" / "R-mo"
PACK = REPO / "physlab" / "pack" / "PhysLab" / "package.mo"
OUT = Path(__file__).resolve().parent / "out"
CASES = [  # label, rel path
    ("H1_base", "H1/base/rep1/att1"), ("T3_rev", "T3/rev/rep1/att1"), ("F3_rev_att1_correct", "F3/rev/rep1/att1"),
    ("F3_rev_att2_signflip", "F3/rev/rep1/att2"), ("F4_base", "F4/base/rep1/att1"), ("X1_rev", "X1/rev/rep1/att1"),
    ("X3_rev", "X3/rev/rep1/att1"), ("X4_rev", "X4/rev/rep1/att1"),
]
ID = r"[A-Za-z_]\w*(?:\[[^\]]*\])?(?:\.[A-Za-z_]\w*(?:\[[^\]]*\])?)*"


def compile_all(env, mo: Path, cls: str, folder: Path):
    if folder.exists():
        shutil.rmtree(folder)
    s = msl_preamble(env.msl_dir)
    for f in (PACK, mo):
        s += f"if not loadFile({json.dumps(f.as_posix())}, uses=false) then print(getErrorString()); exit(1); end if;\n"
    s += f'writeFile("flat.mo", instantiateModel({cls}));\nprint(getErrorString());\n'
    s += f'buildModel({cls}, stopTime=1.0, outputFormat="csv");\nprint(getErrorString());\n'
    proc, wall = run_mos(env, s, folder, timeout=300)
    return (folder / "flat.mo").read_text(encoding="utf-8"), json.loads((folder / f"{cls}_info.json").read_text(encoding="utf-8")), \
        ET.parse(folder / f"{cls}_init.xml"), wall


# ---------- View 1: declarative ----------
def split_statements(section: str):
    out, buf, depth = [], [], 0
    for tok in re.split(r"(;)", section):
        if tok == ";":
            stmt = "".join(buf).strip()
            buf = []
            if not stmt:
                continue
            depth += len(re.findall(r"^\s*(?:if|when)\b", stmt)) and 0
            out.append(stmt)
        else:
            buf.append(tok)
    # re-join if/when blocks split at inner semicolons
    joined, cur, nest = [], [], 0
    for st in out:
        opens = len(re.findall(r"(?:^|\n)\s*(?:if|when|for)\b(?!.*\bthen\s+[^\n]*\belse\b)", st)) if re.match(r"\s*(if|when|for)\b", st) or cur else 0
        if nest == 0 and re.match(r"\s*(if|when|for)\b", st) and not st.rstrip().endswith(("end if", "end when", "end for")):
            nest, cur = 1, [st]
            continue
        if nest:
            cur.append(st)
            if re.search(r"\bend\s+(if|when|for)\s*$", st.strip()):
                joined.append(";\n".join(cur)); cur, nest = [], 0
            continue
        joined.append(st)
    return joined


def view1(flat: str, params: dict):
    m = re.search(r"\nequation\n(.*)\nend [\w.]+;\s*$", flat, re.S)
    eqs = split_statements(m.group(1)) if m else []
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    flows, comp, dropped = [], defaultdict(list), Counter()
    for e in eqs:
        s = " ".join(e.split())
        if s.startswith("assert("):
            dropped["assert"] += 1; continue
        a = re.fullmatch(rf"({ID})\s*=\s*({ID})", s)
        if a and not re.search(r"\bder\(", s):
            parent[find(a[1])] = find(a[2]); dropped["alias"] += 1; continue
        if re.fullmatch(rf"(?:\(?-?{ID}\)?\s*[+-]\s*)*\(?-?{ID}\)?\s*=\s*0(?:\.0)?", s) and s.count(".") >= 2:
            flows.append(s); continue
        ids = [i for i in re.findall(ID, s) if "." in i and not i.startswith(("Modelica.", "time"))]
        owner = Counter(i.split(".")[0] for i in ids).most_common(1)
        comp[owner[0][0] if owner else "(top)"].append(e.strip())
    groups = defaultdict(list)
    for k in list(parent):
        groups[find(k)].append(k)
    lines = ["### View 1 — declarative component laws (from flat.mo)", "", "**Connection sets (equal potentials):**"]
    for root, mem in sorted(groups.items()):
        if len(mem) > 1:
            lines.append("- " + " = ".join(sorted(mem)))
    lines += ["", "**Flow balances (Σ flow = 0 at each node):**"] + [f"- `{f}`" for f in flows]
    lines += ["", "**Component equations:**"]
    for c in sorted(comp):
        lines.append(f"- `{c}`:")
        lines += [f"    - `{' '.join(e.split())}`" for e in comp[c]]
    used = sorted({i for e in eqs for i in re.findall(ID, e) if i in params})
    lines += ["", "**Parameters referenced:** " + ", ".join(f"{p}={params[p]}" for p in used[:60])]
    return lines, {"statements": len(eqs), "aliases_collapsed": dropped["alias"], "asserts_dropped": dropped["assert"],
                   "flow_balances": len(flows), "component_eqs": sum(len(v) for v in comp.values()),
                   "if_blocks": sum(1 for v in comp.values() for e in v if re.match(r"\s*if\b", e)), "components": len(comp)}


# ---------- View 2: causal ----------
def clean(x: str):
    return re.sub(r"\$DER\.(" + ID + ")", r"der(\1)", x).replace("/*Real*/", "")


def view2(info: dict):
    states = [(n, v) for n, v in info["variables"].items() if v.get("kind") == "state"]
    reg = [e for e in info["equations"] if e.get("section") == "regular" and e.get("tag") in {"assign", "torn", "residual"}]
    lines = ["### View 2 — causal system the solver integrates (from *_info.json)", "", "**States:**"]
    lines += [f"- `{n}` [{v.get('unit') or '1'}] — {v.get('comment','')}" for n, v in states]
    lines += ["", "**Causal sequence (regular section):**"]
    loops = 0
    for e in reg:
        eq = clean(" ".join(e.get("equation", [])))
        d = ", ".join(e.get("defines", []))
        if e["tag"] == "assign":
            lines.append(f"- `{d} := {eq}`")
        else:
            loops += 1
            lines.append(f"- **[coupled algebraic loop, {e['tag']}]** `{d}`: `{eq}`")
    der_terms = sum(1 for e in reg for q in e.get("equation", []) if "$DER." in q and not any(x.startswith("der(") for x in e.get("defines", [])))
    return lines, {"states": len(states), "causal_eqs": len(reg), "loop_eqs": loops, "index_reduced_der_uses": der_terms}


# ---------- View 3: observable chains ----------
def view3(mo_src: str, info: dict, init: ET.ElementTree):
    sv = {v.attrib["name"]: v.attrib for v in init.findall(".//ScalarVariable")}
    defs = {}
    for e in info["equations"]:
        if e.get("section") == "regular" and e.get("tag") == "assign":
            for d in e.get("defines", []):
                defs[d] = clean(" ".join(e.get("equation", [])))

    def resolve(name):
        chain, sign, cur, seen = [name], 1, name, set()
        while cur in sv and sv[cur].get("aliasVariable") and cur not in seen:
            seen.add(cur)
            neg = sv[cur].get("alias") == "negatedAlias"
            sign *= -1 if neg else 1
            cur = sv[cur]["aliasVariable"]
            chain.append(("−" if sign < 0 else "+") + cur)
        rhs = defs.get(cur)
        if rhs:
            chain.append(("−(" if sign < 0 else "(") + rhs + ")")
        return " = ".join(chain)
    obs = re.findall(r'Observable\(\s*name\s*=\s*"([^"]+)"\s*,\s*expr\s*=\s*"([^"]+)"\s*,\s*unit\s*=\s*"([^"]*)"', mo_src)
    lines = ["### View 3 — observable sign & alias chains (from *_init.xml + *_info.json)", ""]
    for name, expr, unit in obs:
        lines.append(f"- **{name}** [{unit}] := `{expr}`")
        for ref in sorted(set(re.findall(ID, expr))):
            if "." in ref or ref in sv:
                lines.append(f"    - `{resolve(ref)}`")
    return lines, {"observables": len(obs)}


def main():
    env = prepare_omc_env()
    OUT.mkdir(parents=True, exist_ok=True)
    metrics = {}
    for label, rel in CASES:
        mo = SUB / rel / "model.mo"
        src = mo.read_text(encoding="utf-8")
        cls = re.search(r"^\s*model\s+(\w+)", src, re.M)[1]
        flat, info, init, wall = compile_all(env, mo, cls, OUT / "build" / label)
        params = {v.attrib["name"]: v.find("Real").attrib.get("start") for v in init.findall(".//ScalarVariable")
                  if v.attrib.get("variability") == "parameter" and v.find("Real") is not None}
        pdefs = {d: clean(" ".join(e.get("equation", []))) for e in info["equations"]
                 if e.get("section") == "parameter" and e.get("tag") == "assign" for d in e.get("defines", [])}
        for k, v in list(params.items()):
            if v is None and k in pdefs:
                rhs, seen = pdefs[k], 0
                while rhs in pdefs and seen < 8:
                    rhs, seen = pdefs[rhs], seen + 1
                params[k] = f"{pdefs[k]}" + (f" (={params[rhs]})" if params.get(rhs) not in (None,) and rhs in params else "")
        v1, m1 = view1(flat, params)
        v2, m2 = view2(info)
        v3, m3 = view3(src, info, init)
        doc = [f"# G-eq prototype — {label} (`{cls}`)", "", f"Source: `{rel}/model.mo`", ""] + v3 + [""] + v1 + [""] + v2
        (OUT / f"{label}.md").write_text("\n".join(doc) + "\n", encoding="utf-8")
        metrics[label] = {"class": cls, "compile_s": round(wall, 2), "flat_lines": flat.count("\n"), "view1": m1, "view2": m2,
                          "view3": m3, "md_lines": {"v1": len(v1), "v2": len(v2), "v3": len(v3)}}
        print(label, json.dumps(metrics[label]), flush=True)
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
