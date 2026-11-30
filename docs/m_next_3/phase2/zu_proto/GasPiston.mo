model GasPiston
  import SI = Modelica.Units.SI;
  parameter SI.Pressure pAmbient = 100000;
  parameter SI.Volume V0 = 0.001;
  parameter SI.Area area = 0.01;
  parameter SI.Velocity v0 = 0.005;
  parameter SI.Time ramp = 4;
  parameter Real gamma(unit="1") = 1.4;
  parameter SI.HeatCapacity Cv = 0.9;
  parameter SI.Power heatBase = 15;
  SI.Temperature T(start=300, fixed=true);
  SI.Power heatIn;
  SI.Velocity v;
  SI.VolumeFlowRate volumeRate;
  SI.Volume V(start=V0, fixed=true);
  SI.Pressure p;
  SI.Energy U;
  SI.Energy Eprime;
  SI.Force flangeForceIn;
  SI.Power flangePowerIn;
  SI.Power ambientPowerIn;
  SI.Energy circular(start=0, fixed=true);
equation
  heatIn = heatBase*(1 + time/ramp);
  v = v0*(1 + time/ramp);
  volumeRate = area*v;
  der(V) = volumeRate;
  U = Cv*T;
  p = (gamma - 1)*U/V;
  Cv*der(T) = heatIn - p*volumeRate;
  flangeForceIn = -(p - pAmbient)*area;
  flangePowerIn = flangeForceIn*v;
  ambientPowerIn = -pAmbient*volumeRate;
  Eprime = U + pAmbient*V;
  der(circular) = heatIn + flangePowerIn;
end GasPiston;

