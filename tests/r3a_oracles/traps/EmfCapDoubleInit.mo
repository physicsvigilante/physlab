model EmfCapDoubleInit
  parameter Modelica.Units.SI.Mass m_rod = 1.0;
  parameter Modelica.Units.SI.Position s_0 = 0.0;
  parameter Modelica.Units.SI.Velocity v_0 = 4.0;
  parameter Modelica.Units.SI.ElectricalForceConstant k_emf = 2.0;
  parameter Modelica.Units.SI.Capacitance C_val = 0.25;
  parameter Modelica.Units.SI.Voltage v_c0 = k_emf * v_0;
  parameter Modelica.Units.SI.Resistance R_val = 2.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 80.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Mechanics.Translational.Components.Mass rod(
    m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_0, fixed=true));
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=k_emf, useSupport=false);
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_val, v(start=v_c0, fixed=true));
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(emf.flange, rod.flange_a);
  connect(emf.p, cap.p);
  connect(emf.p, res.p);
  connect(emf.n, gnd.p);
  connect(cap.n, gnd.p);
  connect(res.n, gnd.p);
  connect(res.heatPort, hcap.port);
  annotation(
    __multiphysics(
      source="R3a negative trap EmfCapDoubleInit (C-05 / [N§4.3])",
      assumptions={"Single defect: both rod.v and algebraically coupled cap.v have fixed=true; B-07 must refuse RF-INIT"},
      observables={
        Observable(name="v_rod", expr="rod.v", unit="m/s", convention="rod velocity in +s direction"),
        Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end EmfCapDoubleInit;
