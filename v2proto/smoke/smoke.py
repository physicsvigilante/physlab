import sys, json, math
sys.path.insert(0, r"C:\Users\samee\Documents\physlab")
from pathlib import Path
from v2proto.runner import Model
from v2proto.evidence import Evidence, verify_binding
from v2proto import helpers as h
W = Path(r"C:\Users\samee\Documents\physlab\.physlab_tmp\p2_prat\smoke")
m = Model(W/"RC.mo")
print("params:", {k: m.parameters[k] for k in ("R","C","f")}, "diag:", m.diagnostics[:3])
runs = m.variants(stop=2.0, intervals=400, tol=1e-6)
for k, r in runs.items(): print(k, r.ok, r.meta["solver_log"][-1:], len(r.t))
ev = Evidence(W/"evidence.json", "smoke")
ev.model(m)
amp = lambda r: h.harmonic(r, "c.v", 5.0, 1.0, 2.0)
v = ev.claim("amp_vc", "V", amp, runs, "fundamental amplitude of c.v over [1,2] s at 5 Hz", 1e-6, 1e-5)
w = 2*math.pi*5; exact = 10/math.sqrt(1+(w*100*1e-3)**2)
print("amp", v, "exact", exact, "rel", abs(v-exact)/exact, ev.doc["claims"]["amp_vc"]["reproduced"]["status"], ev.doc["claims"]["amp_vc"]["reproduced"]["spread"])
pm = lambda r: h.mean(r, "r.LossPower", 1.0, 2.0)
ev.claim("p_mean", "W", pm, runs, "time-mean Joule power on [1,2] s", 1e-7, 1e-5)
ev.balance("joule_heat", runs["tol"], lambda r: r["E_heat"], lambda r: r["r.LossPower"], "resistor r", "E_heat: native accumulator der(E_heat)=r.LossPower (circular by construction: demonstrates provenance review)", 1e-6)
ev.write(); ev.answer(["amp_vc","p_mean"], W/"answer.json")
print("binding ok:", verify_binding(W/"answer.json", W/"evidence.json"))
a = json.loads((W/"answer.json").read_text()); a["slots"]["p_mean"]["value"] *= 1.01; (W/"answer_tampered.json").write_text(json.dumps(a))
print("tampered:", verify_binding(W/"answer_tampered.json", W/"evidence.json"))
