model BridgeRect
  "I-3: sine source + R_pri -> linear mutual-inductance transformer -> isolated 4-diode PWL bridge -> R_load"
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
  parameter Real Tamb = 300.0 "ambient temperature [K] (alpha = 0, so no electrical effect)";
  parameter Real t0 = 1.40 "start of evaluated cycle [s]";
  parameter Real t1 = 1.60 "end of evaluated cycle [s]";
  parameter Real tp = 1.20 "start of previous (7th) cycle [s], for convergence check";

  Analog.Sources.SineVoltage src(V = Vamp, f = f, phase = 0, offset = 0, startTime = 0);
  Analog.Basic.Resistor rPri(R = Rpri, T_ref = Tamb, alpha = 0, T = Tamb);
  Analog.Basic.Transformer xfmr(L1 = L1, L2 = L2, M = Mm, i1(start = 0, fixed = true), i2(start = 0, fixed = true));
  Analog.Basic.Ground gndPri;
  Analog.Basic.Ground gndSec "separate reference for the galvanically isolated secondary (carries zero current)";
  // bridge: D1 a->p, D2 b->p, D3 n->a, D4 n->b ; load between p (+) and n (-)
  Analog.Ideal.IdealDiode d1(Ron = Ron, Goff = Goff, Vknee = Vknee);
  Analog.Ideal.IdealDiode d2(Ron = Ron, Goff = Goff, Vknee = Vknee);
  Analog.Ideal.IdealDiode d3(Ron = Ron, Goff = Goff, Vknee = Vknee);
  Analog.Ideal.IdealDiode d4(Ron = Ron, Goff = Goff, Vknee = Vknee);
  Analog.Basic.Resistor rLoad(R = Rload, T_ref = Tamb, alpha = 0, T = Tamb);

  Real P_src "electrical power supplied by the source [W]";
  Real P_load "power dissipated in the load [W]";
  Real P_pri "power dissipated in R_pri [W]";
  Real P_diodes "power dissipated in the four diodes [W]";
  Real E_mag "magnetic energy stored in the transformer [J]";
  Real Esrc(start = 0, fixed = true) "source energy since t=0 [J]";
  Real Eload(start = 0, fixed = true) "load energy since t=0 [J]";
  Real Epri(start = 0, fixed = true);
  Real Ediode(start = 0, fixed = true);
  Real Wsrc(start = 0, fixed = true) "source energy over [t0, t1] [J]";
  Real Wload(start = 0, fixed = true) "load energy over [t0, t1] [J]";
  Real WsrcP(start = 0, fixed = true) "source energy over [tp, t0] [J]";
  Real WloadP(start = 0, fixed = true) "load energy over [tp, t0] [J]";
equation
  connect(src.p, rPri.p);
  connect(rPri.n, xfmr.p1);
  connect(xfmr.n1, src.n);
  connect(src.n, gndPri.p);
  connect(xfmr.p2, d1.p);
  connect(xfmr.n2, d2.p);
  connect(d1.n, rLoad.p);
  connect(d2.n, rLoad.p);
  connect(rLoad.n, d3.p);
  connect(rLoad.n, d4.p);
  connect(d3.n, xfmr.p2);
  connect(d4.n, xfmr.n2);
  connect(xfmr.n2, gndSec.p);

  P_src = -src.v * src.i;
  P_load = rLoad.v * rLoad.i;
  P_pri = rPri.v * rPri.i;
  P_diodes = d1.v * d1.i + d2.v * d2.i + d3.v * d3.i + d4.v * d4.i;
  E_mag = 0.5 * L1 * xfmr.i1 ^ 2 + Mm * xfmr.i1 * xfmr.i2 + 0.5 * L2 * xfmr.i2 ^ 2;
  der(Esrc) = P_src;
  der(Eload) = P_load;
  der(Epri) = P_pri;
  der(Ediode) = P_diodes;
  der(Wsrc) = if time >= t0 and time < t1 then P_src else 0;
  der(Wload) = if time >= t0 and time < t1 then P_load else 0;
  der(WsrcP) = if time >= tp and time < t0 then P_src else 0;
  der(WloadP) = if time >= tp and time < t0 then P_load else 0;
  annotation(experiment(StartTime = 0, StopTime = 1.6, Tolerance = 1e-8, Interval = 1e-4));
end BridgeRect;
