"""D1 witness probe: which legacy physics-rule cases does native OMC 1.27 flag by itself?"""
import sys, re, json
from pathlib import Path
sys.path.insert(0, r"C:\Users\samee\Documents\physlab")
from physlab.omc import prepare_omc_env, msl_preamble, run_mos
W = Path(r"C:\Users\samee\Documents\physlab\.physlab_tmp\p2_prat\w2"); W.mkdir(parents=True, exist_ok=True)
env = prepare_omc_env()
E = "Modelica.Electrical.Analog"
cases = {
 "NoGround": f"model NoGround {E}.Sources.ConstantVoltage s(V=10); {E}.Basic.Resistor r(R=5); equation connect(s.p,r.p); connect(r.n,s.n); end NoGround;",
 "SelfShort": f"model SelfShort {E}.Sources.ConstantVoltage s(V=10); {E}.Basic.Resistor r(R=5); {E}.Basic.Ground g; equation connect(s.p,s.n); connect(s.p,r.p); connect(r.n,g.p); end SelfShort;",
 "OpenPort": f"model OpenPort {E}.Sources.ConstantVoltage s(V=10); {E}.Basic.Resistor r(R=5); {E}.Basic.Capacitor c(C=1e-3); {E}.Basic.Ground g; equation connect(s.p,r.p); connect(r.n,s.n); connect(s.n,g.p); connect(c.p,r.p); end OpenPort;",
 "NegR": f"model NegR {E}.Sources.ConstantVoltage s(V=10); {E}.Basic.Resistor r(R=-5); {E}.Basic.Ground g; equation connect(s.p,r.p); connect(r.n,s.n); connect(s.n,g.p); end NegR;",
 "UnderInit": "model UnderInit Modelica.Thermal.HeatTransfer.Components.HeatCapacitor C(C=10); Modelica.Thermal.HeatTransfer.Components.ThermalConductor G(G=1); Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=300); equation connect(C.port,G.port_a); connect(G.port_b,amb.port); end UnderInit;",
 "TwoGroundsLoop": f"model TwoGroundsLoop {E}.Sources.ConstantVoltage s(V=10); {E}.Basic.Resistor r(R=5); {E}.Basic.Ground g1; {E}.Basic.Ground g2; equation connect(s.p,r.p); connect(r.n,g2.p); connect(s.n,g1.p); end TwoGroundsLoop;",
 "UnitMismatch": "model UnitMismatch parameter Modelica.Units.SI.Length L = 2; parameter Modelica.Units.SI.Time t = 3; Modelica.Units.SI.Velocity v; equation v = L*t; end UnitMismatch;",
}
res = {}
for name, src in cases.items():
    (W/f"{name}.mo").write_text(src)
    mos = msl_preamble(env.msl_dir) + f'''
loadFile("{(W/f'{name}.mo').as_posix()}"); getErrorString();
cd("{W.as_posix()}");
checkModel({name}); getErrorString();
simulate({name}, stopTime=1); getErrorString();
'''
    p, _ = run_mos(env, mos, W)
    out = (p.stdout + p.stderr)
    keep = [l.strip() for l in out.splitlines() if re.search(r"(?i)error|warning|singular|not fully|assert|fail|underdetermined|overdetermined|imbalanced|equations", l)]
    res[name] = keep[:8]
    print("==", name); [print("   ", k[:220]) for k in keep[:8]]
json.dump(res, open(W/"probe2.json","w"), indent=1)
