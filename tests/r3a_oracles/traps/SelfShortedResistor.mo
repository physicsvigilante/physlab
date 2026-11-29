model SelfShortedResistor
  parameter Modelica.Units.SI.Voltage V_src = 10.0;
  parameter Modelica.Units.SI.Resistance R_1 = 5.0;
  parameter Modelica.Units.SI.Resistance R_2 = 10.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;

  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_src);
  Modelica.Electrical.Analog.Basic.Resistor r1(R=R_1, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor r2(R=R_2, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, r1.p);
  connect(r1.n, r2.p);
  connect(r2.p, r2.n);
  connect(r2.n, gnd.p);
  connect(src.n, gnd.p);
  connect(r1.heatPort, amb.port);
  connect(r2.heatPort, amb.port);
  annotation(
    __multiphysics(
      source="R3a negative trap SelfShortedResistor (C-05 / [N§4.3])",
      assumptions={"Single defect: r2.p and r2.n share one electrical connection set; A-10b must refuse RF-PORT"},
      observables={
        Observable(name="i_r1", expr="r1.i", unit="A", convention="r1.p.i, positive from r1.p to r1.n")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end SelfShortedResistor;
