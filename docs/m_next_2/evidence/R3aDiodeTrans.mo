model R3aDiodeTrans
  parameter Modelica.Units.SI.Voltage V_amp = 10.0;
  parameter Modelica.Units.SI.Frequency freq = 2.0;
  parameter Modelica.Units.SI.Resistance R_load = 5.0;
  parameter Modelica.Units.SI.Resistance R_on = 1e-3;
  parameter Modelica.Units.SI.Conductance G_off = 1e-9;
  parameter Modelica.Units.SI.Voltage V_knee = 0.0;
  parameter Modelica.Units.SI.Inductance L1 = 0.2;
  parameter Modelica.Units.SI.Inductance L2 = 0.2;
  parameter Modelica.Units.SI.Inductance M12 = 0.1;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;

  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Sources.SineVoltage src(V=V_amp, f=freq, phase=0.0, offset=0.0, startTime=0.0);
  Modelica.Electrical.Analog.Basic.Transformer tr(L1=L1, L2=L2, M=M12, i1(start=0.0, fixed=true), i2(start=0.0, fixed=true));
  Modelica.Electrical.Analog.Ideal.IdealDiode diode(Ron=R_on, Goff=G_off, Vknee=V_knee, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor load(R=R_load, T_ref=T_amb, alpha=0.0, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(gnd.p, src.n);
  connect(gnd.p, tr.n1);
  connect(gnd.p, tr.n2);
  connect(src.p, tr.p1);
  connect(tr.p2, diode.p);
  connect(diode.n, load.p);
  connect(load.n, gnd.p);
  connect(diode.heatPort, amb.port);
  connect(load.heatPort, amb.port);
  annotation(experiment(StartTime=0, StopTime=0.5));
end R3aDiodeTrans;
