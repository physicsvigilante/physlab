model IndUninit
  parameter Modelica.Units.SI.Inductance L_val = 0.5;
  parameter Modelica.Units.SI.Resistance R_val = 2.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 50.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Electrical.Analog.Basic.Inductor ind(L=L_val);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
equation
  connect(ind.p, gnd.p);
  connect(ind.n, res.p);
  connect(res.n, gnd.p);
  connect(res.heatPort, hcap.port);
  annotation(
    __multiphysics(
      source="R3a negative trap IndUninit (C-05 / [N§4.3])",
      assumptions={"Single defect: free Inductor omits i(start=..., fixed=true); B-07 must refuse RF-INIT"},
      observables={
        Observable(name="i_ind", expr="ind.i", unit="A", convention="ind.p.i, positive from ind.p to ind.n")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end IndUninit;
