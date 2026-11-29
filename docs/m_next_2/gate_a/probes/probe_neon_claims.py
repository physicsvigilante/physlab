"""Opus independent reproduction of Neon's Gate-A findings (F-1..F-7, A-6) at 8a05a63. Scratch only."""
import copy, json, shutil, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]  # docs/m_next_2/gate_a/probes/ (archival copy; Neon N-4)
sys.path.insert(0, str(REPO))
from physlab import omc
from physlab.lint import lint_source
from physlab.registry import load_registry
from physlab.receipt import extract_equations, _native_run
from physlab.equations import build_math
from physlab.omc import compile_model, prepare_omc_env, read_init_xml_values

REG = load_registry()
out = {}
W1 = REPO / "benchmarks/r1a/w1_compose"

# F-1: precedence -- RF-PORT (level 8) reported over RF-MODIFIER-MISSING (level 5)?
b1 = (W1 / "B1_DampedThermal.mo").read_text(encoding="utf-8")
src = b1.replace("cond(G=G_cond)", "cond()").replace("  connect(cap.port, rad.port_a);\n", "")
r = lint_source(src, run_layer_b=False)
out["F-1"] = {"refusal": r.refusal, "codes": [f.refusal for f in r.findings]}

# F-2: two reference_required families on one component, default group, one family floating
reg = copy.deepcopy(REG)
ledger = {"role": "transfer", **{k: "0" for k in ("E", "S", "W_in", "S_in", "W_amb", "W_exp", "D", "U_unacc", "sigma")}}
for name, fam in (("TPinA", "fama"), ("TPinB", "famb")):
    c = {"name": name, "path": f"Test.{name}", "family": fam, "status": "active", "potential": ["v"], "flow": ["i"],
         "reference_required": True, "energy_families": []}
    reg.connectors[c["path"]] = reg.connectors_by_short[name] = c
rows = [("Test.Coupler", "T-C1", [("a1", "TPinA"), ("a2", "TPinA"), ("b1", "TPinB"), ("b2", "TPinB")], {}),
        ("Test.RefA", "T-C2", [("p", "TPinA")], {"reference_node": True}),
        ("Test.LoadB", "T-C3", [("p", "TPinB"), ("n", "TPinB")], {})]
for path, rid, ports, extra in rows:
    row = {"path": path, "id": rid, "tier": "E", "wave": 1, "status": "active", "ledger": dict(ledger),
           "ports": [{"name": n, "connector": k, "must_connect": True} for n, k in ports], **extra}
    reg.classes[path] = reg.classes_by_id[rid] = row
model = """model MultiFam
  Test.Coupler x;
  Test.RefA g;
  Test.LoadB r;
equation
  connect(x.a1, g.p);
  connect(x.a2, g.p);
  connect(x.b1, r.p);
  connect(x.b2, r.n);
end MultiFam;
"""
r = lint_source(model, registry=reg, run_layer_b=False, strict_trace=False)
out["F-2"] = {"ok": r.ok, "refusal": r.refusal}

env = prepare_omc_env()
bundle = compile_model(env, "B1_DampedThermal", b1)
pm = lint_source(b1, run_layer_b=False).parsed
# F-3a: _info.json "equations": null
for label, mutate in (("info_null", lambda d: d.update(equations=None)),):
    fake = Path(tempfile.mkdtemp(dir=omc.SANDBOX_ROOT))
    for f in bundle.dir.iterdir():
        shutil.copy(f, fake / f.name)
    info = fake / "B1_DampedThermal_info.json"
    d = json.loads(info.read_text()); mutate(d); info.write_text(json.dumps(d))
    stub = omc.Bundle(fake, bundle.key, bundle.model, True, bundle.manifest, bundle.diagnostics)
    try:
        build_math(stub, pm, REG); out["F-3a"] = "no error"
    except Exception as e:
        out["F-3a"] = type(e).__name__
    init = fake / "B1_DampedThermal_init.xml"
    init.write_text(init.read_text()[:2000])
    d = json.loads(info.read_text()); d["equations"] = []; info.write_text(json.dumps(d))
    try:
        build_math(stub, pm, REG); out["F-3b"] = "no error"
    except Exception as e:
        out["F-3b"] = type(e).__name__

# F-4: equations with an out-of-bound override, custody, effective sha
r = extract_equations(W1 / "B1_DampedThermal.mo", overrides={"G_cond": -1.0})
out["F-4a"] = {"ok": r["ok"], "refusal": r.get("refusal")}
r = extract_equations(W1 / "B1_DampedThermal.mo", extra_mo_files=[omc.PACK_PACKAGE_MO], allow_pack=False)
out["F-4b"] = {"ok": r["ok"], "refusal": r.get("refusal")}
r = extract_equations(W1 / "B1_DampedThermal.mo")
out["F-4c"] = "effective_sha256" in r["math"]["provenance"]

# A-6 / F-6: is cond.G in the _init.xml start values and in the run echo?
starts = read_init_xml_values(bundle.file("_init.xml"))
work = Path(tempfile.mkdtemp(dir=omc.SANDBOX_ROOT))
mo = work / "B1_DampedThermal.mo"; mo.write_text(b1, encoding="utf-8")
cols, values, echoed, _, _ = _native_run(env, REG, [mo], "B1_DampedThermal", work / "r", 0.0, 1.0, 100, 1e-6, 0.01,
                                         {"G_cond": 0.4}, [])
out["A-6"] = {"cond.G_in_init_starts": "cond.G" in starts, "cond.G_in_echo": "cond.G" in echoed,
              "cond.G_echo": echoed.get("cond.G"), "cond.G_in_values": "cond.G" in values}
print(json.dumps(out, indent=1))
