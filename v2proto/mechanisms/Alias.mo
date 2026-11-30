model Alias "y = sin^2(2 pi f t): true mean 0.5; a 100-interval grid samples only its zeros when f = 50 Hz"
  parameter Real f = 50;
  Real y;
  Real E(start=0, fixed=true) "native accumulator of y";
equation
  y = sin(2*Modelica.Constants.pi*f*time)^2;
  der(E) = y;
end Alias;
