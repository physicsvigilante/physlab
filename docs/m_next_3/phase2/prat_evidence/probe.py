import sys, re
from pathlib import Path
sys.path.insert(0, r"C:\Users\samee\Documents\physlab")
from physlab.omc import prepare_omc_env, msl_preamble, run_mos
W = Path(r"C:\Users\samee\Documents\physlab\.physlab_tmp\p2_prat\w"); W.mkdir(parents=True, exist_ok=True)
env = prepare_omc_env()
model = r'''
model Probe "free equations, function call in binding, nested start, nonlinear loop"
  parameter Real theta = 0.5;
  parameter Real F = 9.81*sin(theta);
  Real x(start=1, fixed=true); Real v(start=0, fixed=true); Real y;
  Modelica.Electrical.Analog.Basic.Resistor r(R=10);
  Modelica.Electrical.Analog.Basic.Capacitor c(C=1e-3, v(start=1, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground g;
equation
  der(x) = v; der(v) = -4*x - 0.1*v + F*0;
  y^3 + y = x;
  connect(r.p, c.p); connect(r.n, c.n); connect(c.n, g.p);
end Probe;
model Under
  Real a; Real b(start=0);
equation
  der(a) = -a; der(b) = -b;
end Under;
'''
(W/"Probe.mo").write_text(model)
mos = msl_preamble(env.msl_dir) + f'''
loadFile("{(W/'Probe.mo').as_posix()}"); getErrorString();
cd("{W.as_posix()}");
simulate(Probe, stopTime=2, numberOfIntervals=200, tolerance=1e-8, method="dassl", fileNamePrefix="P_dassl"); getErrorString();
simulate(Probe, stopTime=2, numberOfIntervals=200, tolerance=1e-8, method="ida", fileNamePrefix="P_ida"); getErrorString();
simulate(Probe, stopTime=2, numberOfIntervals=200, tolerance=1e-8, method="cvode", fileNamePrefix="P_cvode"); getErrorString();
simulate(Probe, stopTime=2, numberOfIntervals=200, tolerance=1e-8, method="gbode", fileNamePrefix="P_gbode"); getErrorString();
getErrorString();
linearize(Probe, stopTime=0.0); getErrorString();
simulate(Under, stopTime=1); getErrorString();
'''
p, dt = run_mos(env, mos, W)
out = p.stdout + p.stderr
print(out[-6000:])
print("linearized file:", list(W.glob("linearized_model*")))
