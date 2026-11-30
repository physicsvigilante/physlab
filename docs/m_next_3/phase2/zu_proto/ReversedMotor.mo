model ReversedMotor
  import SI = Modelica.Units.SI;
  parameter SI.Voltage supplyV = 12;
  parameter SI.Resistance R = 2;
  parameter SI.Inductance L = 0.5;
  parameter SI.Inertia J = 0.2;
  parameter Real b(unit="N.m.s/rad") = 0.2;
  parameter Real k(unit="N.m/A") = 0.4;
  parameter Real polarity(unit="1") = -1;
  SI.Current i(start=0, fixed=true);
  SI.AngularVelocity w(start=0, fixed=true);
  SI.Voltage backEmf;
  SI.Torque torque;
  SI.Energy stored;
  SI.Power sourcePower;
  SI.Power copperLoss;
  SI.Power dragLoss;
equation
  // The stipulated wiring is polarity = +1 with positive shaft speed.
  backEmf = polarity*k*w;
  torque = polarity*k*i;
  L*der(i) = supplyV - R*i - backEmf;
  J*der(w) = torque - b*w;
  stored = 0.5*L*i^2 + 0.5*J*w^2;
  sourcePower = supplyV*i;
  copperLoss = R*i^2;
  dragLoss = b*w^2;
end ReversedMotor;
