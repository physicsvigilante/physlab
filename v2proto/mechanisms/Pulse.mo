model Pulse "unit-area Gaussian pulse of width 1 ms at t = 0.54321 s; x(1) should be 1"
  parameter Real w = 0.001;
  parameter Real t0 = 0.54321;
  Real x(start=0, fixed=true);
equation
  der(x) = exp(-((time - t0)/w)^2)/(w*sqrt(Modelica.Constants.pi));
end Pulse;
