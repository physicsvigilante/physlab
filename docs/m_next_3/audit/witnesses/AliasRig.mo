model AliasRig
  parameter Modelica.Units.SI.Voltage V_amp = 1.0;
  parameter Modelica.Units.SI.Frequency f_ac = 5000.0;
  parameter Modelica.Units.SI.Angle phi_0 = 0.0;
  parameter Modelica.Units.SI.Voltage V_off = 0.0;
  parameter Modelica.Units.SI.Time t_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_load = 1.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  Modelica.Electrical.Analog.Sources.SineVoltage src(V=V_amp, f=f_ac, phase=phi_0, offset=V_off, startTime=t_0);
  Modelica.Electrical.Analog.Basic.Resistor r(R=R_load, T_ref=T_amb, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, r.p);
  connect(r.n, gnd.p);
  connect(src.n, gnd.p);
  connect(r.heatPort, amb.port);
  annotation(
    __multiphysics(source="audit aliasing reproduction (Prat)", assumptions={"ideal sine source", "isothermal resistor"},
      observables={Observable(name="E_heat", expr="integral(r.LossPower)", unit="J", convention="Joule heat delivered by r since t=0"),
        Observable(name="v_r", expr="r.v", unit="V", convention="r.p.v - r.n.v")}),
    experiment(StartTime=0, StopTime=1.0),
    uses(Modelica(version="4.1.0")));
end AliasRig;
