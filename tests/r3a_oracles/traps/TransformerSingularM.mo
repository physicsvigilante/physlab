model TransformerSingularM
  parameter Modelica.Units.SI.Voltage V_amp = 10.0;
  parameter Modelica.Units.SI.Frequency f_ac = 5.0;
  parameter Modelica.Units.SI.Angle phi_0 = 0.0;
  parameter Modelica.Units.SI.Voltage V_off = 0.0;
  parameter Modelica.Units.SI.Time t_0 = 0.0;
  parameter Modelica.Units.SI.Inductance L_1 = 0.4;
  parameter Modelica.Units.SI.Inductance L_2 = 0.1;
  parameter Modelica.Units.SI.Inductance M_12 = 0.2;
  parameter Modelica.Units.SI.Current i1_0 = 0.0;
  parameter Modelica.Units.SI.Current i2_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_load = 10.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;

  Modelica.Electrical.Analog.Sources.SineVoltage src(V=V_amp, f=f_ac, phase=phi_0, offset=V_off, startTime=t_0);
  Modelica.Electrical.Analog.Basic.Transformer xf(
    L1=L_1, L2=L_2, M=M_12, i1(start=i1_0, fixed=true), i2(start=i2_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Resistor r_load(R=R_load, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd1;
  Modelica.Electrical.Analog.Basic.Ground gnd2;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, xf.p1);
  connect(src.n, gnd1.p);
  connect(xf.n1, gnd1.p);
  connect(xf.p2, r_load.p);
  connect(xf.n2, gnd2.p);
  connect(r_load.n, gnd2.p);
  connect(r_load.heatPort, amb.port);
  annotation(
    __multiphysics(
      source="R3a negative trap TransformerSingularM (C-05 / [N§4.3])",
      assumptions={"Single defect: Transformer has L_1*L_2 = 0.04 = M_12^2 violating L1*L2 > M**2; A-08 must refuse RF-BOUND"},
      observables={
        Observable(name="v_load", expr="r_load.v", unit="V", convention="r_load.p.v - r_load.n.v")
      }),
    experiment(StartTime=0, StopTime=0.5),
    uses(Modelica(version="4.1.0")));
end TransformerSingularM;
