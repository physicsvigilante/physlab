model TwoChamber
  "I-5: electrically heated two-chamber ideal gas, massless frictionless adiabatic divider (Case A defaults)"
  // geometry and initial state
  parameter Real A = 200.0e-4 "divider area [m2]";
  parameter Real V10 = 5.0e-3 "initial V1 [m3]";
  parameter Real V20 = 5.0e-3 "initial V2 [m3]";
  parameter Real p0 = 100.0e3 "initial pressure [Pa]";
  parameter Real T0 = 300.0 "initial temperature [K]";
  parameter Real Tamb = 300.0 "ambient [K]";
  parameter Real R = 8.314462618 "gas constant [J/(mol K)]";
  parameter Real n1 = p0*V10/(R*T0) "moles in chamber 1";
  parameter Real n2 = p0*V20/(R*T0) "moles in chamber 2";
  // gases (Case A: diatomic | monatomic)
  parameter Real cv1 = 2.5 "Cv1/R";
  parameter Real cv2 = 1.5 "Cv2/R";
  // heater and leaks
  parameter Real Vh = 30.0 "heater voltage [V]";
  parameter Real Rref = 10.0 "[Ohm]";
  parameter Real Tref = 300.0 "[K]";
  parameter Real alphaR = 0.004 "[1/K]";
  parameter Real G1 = 0.40 "[W/K]";
  parameter Real G2 = 0.20 "[W/K]";
  // hand-derived steady state (T2 = Tamb; G1*u*Rref*(1+alphaR*u) = Vh^2 with u = T1 - Tref, Tref = Tamb)
  parameter Real u_eq = (-1 + sqrt(1 + 4*alphaR*Vh^2/(G1*Rref)))/(2*alphaR) "T1_eq - Tamb [K]";
  parameter Real T1_eq = Tamb + u_eq "[K]";
  parameter Real x_eq = ((V10 + V20)*T1_eq/(T1_eq + Tamb) - V10)/A "steady displacement [m]";

  Real T1(start = T0, fixed = true, stateSelect = StateSelect.prefer) "[K]";
  Real T2(start = T0, fixed = true, stateSelect = StateSelect.prefer) "[K]";
  Real x(start = 0) "divider displacement, + toward chamber 2 [m]";
  Real V1(start = V10) "[m3]";
  Real V2(start = V20) "[m3]";
  Real p(start = p0) "common pressure [Pa]";
  Real Rh "heater resistance [Ohm]";
  Real P_h "Joule power into chamber 1 [W]";
  Real Q1 "leak chamber 1 -> ambient [W]";
  Real Q2 "leak chamber 2 -> ambient [W]";
  Real W1 "p dV1/dt, work done by gas 1 on divider [W]";
  Real dT2 "der(T2) [K/s]";
  Real U "internal energy of both gases relative to 0 K [J]";
  Real E_in(start = 0, fixed = true) "integral of net heat inflow [J]";
  discrete Real dT2_peak(start = 0, fixed = true) "T2 - Tamb at first zero crossing of der(T2) [K]";
  discrete Real t_peak(start = -1, fixed = true) "[s]";
  discrete Real t90(start = -1, fixed = true) "first time x >= 0.9 x_eq [s]";
equation
  V1 = V10 + A*x;
  V2 = V20 - A*x;
  p*V1 = n1*R*T1;
  p*V2 = n2*R*T2;
  Rh = Rref*(1 + alphaR*(T1 - Tref));
  P_h = Vh^2/Rh;
  Q1 = G1*(T1 - Tamb);
  Q2 = G2*(T2 - Tamb);
  W1 = p*A*der(x);
  n1*cv1*R*der(T1) = P_h - Q1 - W1;
  n2*cv2*R*der(T2) = -Q2 + W1;
  dT2 = der(T2);
  U = n1*cv1*R*T1 + n2*cv2*R*T2;
  der(E_in) = P_h - Q1 - Q2;
  when dT2 < 0 then
    dT2_peak = T2 - Tamb;
    t_peak = time;
  end when;
  when x >= 0.9*x_eq then
    t90 = time;
  end when;
  annotation(experiment(StopTime = 200, Interval = 0.01, Tolerance = 1e-8));
end TwoChamber;
