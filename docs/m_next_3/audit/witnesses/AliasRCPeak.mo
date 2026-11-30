model AliasRCPeak
  parameter Modelica.Units.SI.Voltage V_amp = 1.0;
  parameter Modelica.Units.SI.Frequency f_ac = 2500.0;
  parameter Modelica.Units.SI.Angle phi_0 = 2.356194490192345;
  parameter Modelica.Units.SI.Voltage V_off = 0.0;
  parameter Modelica.Units.SI.Time t_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_s = 1.0;
  parameter Modelica.Units.SI.Capacitance C_s = 6.366197723675814e-5;
  parameter Modelica.Units.SI.Voltage v_C0 = 0.7071067811865476;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  Modelica.Electrical.Analog.Sources.SineVoltage src(V=V_amp, f=f_ac, phase=phi_0, offset=V_off, startTime=t_0);
  Modelica.Electrical.Analog.Basic.Resistor r(R=R_s, T_ref=T_amb, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Capacitor c(C=C_s, v(start=v_C0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, r.p);
  connect(r.n, c.p);
  connect(c.n, gnd.p);
  connect(src.n, gnd.p);
  connect(r.heatPort, amb.port);
  annotation(
    __multiphysics(source="storage-containing aliasing witness (Prat): series RC in periodic steady state, sampled where dE/dt = 0",
      assumptions={"ideal sine source", "isothermal resistor", "omega R C = 1, source phase pi/4 so v_C(0) = V/sqrt2 (its peak) is the steady state"},
      observables={Observable(name="E_heat", expr="integral(r.LossPower)", unit="J", convention="Joule heat in r since t=0"),
        Observable(name="v_c", expr="c.v", unit="V", convention="c.p.v - c.n.v")}),
    experiment(StartTime=0, StopTime=1.0),
    uses(Modelica(version="4.1.0")));
end AliasRCPeak;
