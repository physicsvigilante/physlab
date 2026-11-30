model TwoChamber "I-5: electrically heated two-chamber ideal gas with massless, frictionless, insulated sliding divider"
  // Geometry and initial state
  parameter Real A = 200.0e-4 "divider area [m2]";
  parameter Real V10 = 5.0e-3 "initial Chamber 1 volume [m3]";
  parameter Real V20 = 5.0e-3 "initial Chamber 2 volume [m3]";
  parameter Real p0 = 100.0e3 "initial pressure [Pa]";
  parameter Real T0 = 300.0 "initial temperature [K]";
  parameter Real Tamb = 300.0 "ambient temperature [K]";
  parameter Real Rgas = 8.314462618 "universal gas constant [J/(mol K)]";
  parameter Real n1 = p0*V10/(Rgas*T0) "moles in Chamber 1";
  parameter Real n2 = p0*V20/(Rgas*T0) "moles in Chamber 2";
  // Gas pairing (Case A: diatomic | monatomic)
  parameter Real cv1 = 2.5 "Cv1/R";
  parameter Real cv2 = 1.5 "Cv2/R";
  // Heater and leaks
  parameter Real Vh = 30.0 "heater voltage [V]";
  parameter Real Rref = 10.0 "heater resistance at Tref [Ohm]";
  parameter Real Tref = 300.0 "[K]";
  parameter Real alphaR = 0.004 "[1/K]";
  parameter Real G1 = 0.40 "Chamber 1 -> ambient conductance [W/K]";
  parameter Real G2 = 0.20 "Chamber 2 -> ambient conductance [W/K]";

  Real T1(start = T0, fixed = true) "Chamber 1 temperature [K]";
  Real T2(start = T0, fixed = true) "Chamber 2 temperature [K]";
  Real x(start = 0.0) "divider displacement, positive toward Chamber 2 [m]";
  Real V1(start = 5.0e-3) "Chamber 1 volume [m3]";
  Real V2(start = 5.0e-3) "Chamber 2 volume [m3]";
  Real p(start = 100.0e3) "common pressure p1 = p2 (massless frictionless divider) [Pa]";
  Real Rh "heater resistance [Ohm]";
  Real Ph "Joule power into Chamber 1 [W]";
  Real Q1 "heat from Chamber 1 to ambient [W]";
  Real Q2 "heat from Chamber 2 to ambient [W]";
  Real W "rate of work done by Chamber 1 gas on the divider = p dV1/dt [W]";
  Real dT2 "T2 - Tamb [K]";
  Real U "total internal energy relative to the initial state [J]";
  Real Ein(start = 0, fixed = true) "accumulated net heat input Ph - Q1 - Q2 [J]";
equation
  V1 = V10 + A*x;
  V2 = V20 - A*x;
  p*V1 = n1*Rgas*T1;
  p*V2 = n2*Rgas*T2;
  Rh = Rref*(1 + alphaR*(T1 - Tref));
  Ph = Vh^2/Rh;
  Q1 = G1*(T1 - Tamb);
  Q2 = G2*(T2 - Tamb);
  W = p*A*der(x);
  n1*cv1*Rgas*der(T1) = Ph - Q1 - W;
  n2*cv2*Rgas*der(T2) = -Q2 + W;
  dT2 = T2 - Tamb;
  U = n1*cv1*Rgas*(T1 - T0) + n2*cv2*Rgas*(T2 - T0);
  der(Ein) = Ph - Q1 - Q2;
  annotation(experiment(StopTime = 200, Interval = 0.01, Tolerance = 1e-8));
end TwoChamber;
