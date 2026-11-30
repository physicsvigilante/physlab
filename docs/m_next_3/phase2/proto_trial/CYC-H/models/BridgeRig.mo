model BridgeRig
  "I-3: galvanically isolated linear transformer feeding a four-diode PWL full-wave bridge and a resistive load"
  import Modelica.Electrical.Analog;
  parameter Real Vamp = 36.0 "source amplitude [V]";
  parameter Real f = 5.0 "source frequency [Hz]";
  parameter Real Rpri = 4.0 "primary winding resistance [Ohm]";
  parameter Real L1 = 0.400 "primary self-inductance [H]";
  parameter Real L2 = 0.250 "secondary self-inductance [H]";
  parameter Real Mm = 0.280 "mutual inductance [H]";
  parameter Real Rload = 12.0 "load resistance [Ohm]";
  parameter Real Ron = 0.20 "diode forward on-resistance [Ohm]";
  parameter Real Goff = 1.0e-5 "diode reverse off-conductance [S]";
  parameter Real Vknee = 0.70 "diode knee voltage [V]";
  parameter Real t0 = 1.40 "start of the evaluation window (8th cycle) [s]";
  parameter Real t1 = 1.60 "end of the evaluation window [s]";

  // ---- primary circuit (own ground) ----
  Analog.Sources.SineVoltage src(V = Vamp, f = f, phase = 0, offset = 0, startTime = 0);
  Analog.Basic.Resistor rPri(R = Rpri, alpha = 0);
  Analog.Basic.Ground gndPri;
  // ---- transformer: v1 = L1 di1/dt + M di2/dt ; v2 = M di1/dt + L2 di2/dt (port currents into p1, p2) ----
  Analog.Basic.Transformer xfmr(L1 = L1, L2 = L2, M = Mm, i1(start = 0, fixed = true), i2(start = 0, fixed = true));
  // ---- secondary circuit (own ground reference only; no conductive path to the primary) ----
  Analog.Ideal.IdealDiode d1(Ron = Ron, Goff = Goff, Vknee = Vknee) "secondary a -> DC+";
  Analog.Ideal.IdealDiode d2(Ron = Ron, Goff = Goff, Vknee = Vknee) "secondary b -> DC+";
  Analog.Ideal.IdealDiode d3(Ron = Ron, Goff = Goff, Vknee = Vknee) "DC- -> secondary a";
  Analog.Ideal.IdealDiode d4(Ron = Ron, Goff = Goff, Vknee = Vknee) "DC- -> secondary b";
  Analog.Basic.Resistor rLoad(R = Rload, alpha = 0);
  Analog.Basic.Ground gndSec;

  // ---- powers [W] and energy accumulators [J] ----
  Real P_src "electrical power delivered by the source = -v*i (i enters src.p)";
  Real P_pri "Joule power in primary resistor";
  Real P_load "Joule power in load";
  Real P_diodes "Joule power in the four diodes";
  Real W_mag "magnetic co-energy stored in the coupled inductors";
  Real E_src(start = 0, fixed = true);
  Real E_pri(start = 0, fixed = true);
  Real E_load(start = 0, fixed = true);
  Real E_diodes(start = 0, fixed = true);
  // energy snapshots at the window ends (event-exact, independent of output grid)
  discrete Real E_src_t0(start = 0, fixed = true);
  discrete Real E_load_t0(start = 0, fixed = true);
  discrete Real E_src_t1(start = 0, fixed = true);
  discrete Real E_load_t1(start = 0, fixed = true);
  Real i_d1 = d1.i;
  Real v_load = rLoad.v;
equation
  connect(src.p, rPri.p);
  connect(rPri.n, xfmr.p1);
  connect(xfmr.n1, src.n);
  connect(src.n, gndPri.p);
  // bridge: a = xfmr.p2, b = xfmr.n2, DC+ = rLoad.p, DC- = rLoad.n
  connect(xfmr.p2, d1.p);
  connect(d1.n, rLoad.p);
  connect(xfmr.n2, d2.p);
  connect(d2.n, rLoad.p);
  connect(rLoad.n, d3.p);
  connect(d3.n, xfmr.p2);
  connect(rLoad.n, d4.p);
  connect(d4.n, xfmr.n2);
  connect(rLoad.n, gndSec.p);

  P_src = -src.v * src.i;
  P_pri = rPri.v * rPri.i;
  P_load = rLoad.v * rLoad.i;
  P_diodes = d1.v * d1.i + d2.v * d2.i + d3.v * d3.i + d4.v * d4.i;
  W_mag = 0.5 * L1 * xfmr.i1 ^ 2 + Mm * xfmr.i1 * xfmr.i2 + 0.5 * L2 * xfmr.i2 ^ 2;
  der(E_src) = P_src;
  der(E_pri) = P_pri;
  der(E_load) = P_load;
  der(E_diodes) = P_diodes;
  when time >= t0 then
    E_src_t0 = E_src;
    E_load_t0 = E_load;
  end when;
  when time >= t1 then
    E_src_t1 = E_src;
    E_load_t1 = E_load;
  end when;
  annotation(experiment(StopTime = 2.0, Interval = 5e-4, Tolerance = 1e-6));
end BridgeRig;
