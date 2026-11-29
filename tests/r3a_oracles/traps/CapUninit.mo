model CapUninit
  parameter Modelica.Units.SI.Capacitance C_val = 0.5;
  parameter Modelica.Units.SI.Resistance R_val = 2.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 50.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_val);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
equation
  connect(cap.p, res.p);
  connect(cap.n, gnd.p);
  connect(res.n, gnd.p);
  connect(res.heatPort, hcap.port);
  annotation(
    __multiphysics(
      source="R3a negative trap CapUninit (C-05 / [N§4.3])",
      assumptions={"Single defect: free Capacitor omits v(start=..., fixed=true); B-07 must refuse RF-INIT"},
      observables={
        Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end CapUninit;
