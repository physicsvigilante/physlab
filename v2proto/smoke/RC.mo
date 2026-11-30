model RC "Sine-driven RC low-pass with a native energy accumulator"
  parameter Real R = 100;
  parameter Real C = 1e-3;
  parameter Real f = 5;
  Modelica.Electrical.Analog.Sources.SineVoltage src(V=10, f=f);
  Modelica.Electrical.Analog.Basic.Resistor r(R=R);
  Modelica.Electrical.Analog.Basic.Capacitor c(C=C, v(start=0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground g;
  Real E_heat(start=0, fixed=true) "Joule heat in r";
equation
  der(E_heat) = r.LossPower;
  connect(src.p, r.p); connect(r.n, c.p); connect(c.n, src.n); connect(src.n, g.p);
end RC;
