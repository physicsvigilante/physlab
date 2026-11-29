model MissingGround
  parameter Modelica.Units.SI.Voltage V_src = 10.0;
  parameter Modelica.Units.SI.Resistance R_val = 5.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;

  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_src);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, res.p);
  connect(src.n, res.n);
  connect(res.heatPort, amb.port);
  annotation(
    __multiphysics(
      source="R3a negative trap MissingGround (C-05 / RC-1)",
      assumptions={"Single defect: electrical circuit has no Ground reference node; DATUM-REF must refuse RF-DATUM"},
      observables={
        Observable(name="i_res", expr="res.i", unit="A", convention="res.p.i, positive from res.p to res.n")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end MissingGround;
