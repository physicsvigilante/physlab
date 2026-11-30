model TwoMode "periodic forcing + a fast and a very slow decaying mode; asymptotic cycle mean is 0"
  parameter Real tau_slow = 1e6;
  Real a(start=1, fixed=true);
  Real b(start=1, fixed=true);
  Real y;
equation
  der(a) = -a;
  der(b) = -b/tau_slow;
  y = sin(2*Modelica.Constants.pi*time) + a + b;
end TwoMode;
