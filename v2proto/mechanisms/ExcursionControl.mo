model ExcursionControl
  parameter Real gain(unit="1") = 1.02;
  parameter Modelica.Units.SI.Time horizon = 20;
  Real f_liq(unit="1", min=0, max=1);
equation
  f_liq = gain*time/horizon;
end ExcursionControl;
