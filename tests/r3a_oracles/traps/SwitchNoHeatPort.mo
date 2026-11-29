model SwitchNoHeatPort
  parameter Modelica.Units.SI.Voltage V_src = 10.0;
  parameter Modelica.Units.SI.Capacitance C_val = 0.5;
  parameter Modelica.Units.SI.Voltage v_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_on = 0.1;
  parameter Modelica.Units.SI.Conductance G_off = 0.0;
  parameter Modelica.Units.SI.Time t_sw = 0.1;

  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_src);
  Modelica.Electrical.Analog.Ideal.IdealClosingSwitch sw(Ron=R_on, Goff=G_off, useHeatPort=false);
  Modelica.Blocks.Sources.BooleanStep ctrl(startTime=t_sw, startValue=false);
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_val, v(start=v_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(src.p, sw.p);
  connect(sw.n, cap.p);
  connect(cap.n, gnd.p);
  connect(src.n, gnd.p);
  connect(ctrl.y, sw.control);
  annotation(
    __multiphysics(
      source="R3a negative trap SwitchNoHeatPort (C-05 / [N§4.3])",
      assumptions={"Single defect: IdealClosingSwitch sets useHeatPort=false; A-07 must refuse RF-MODIFIER-BANNED"},
      observables={
        Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end SwitchNoHeatPort;
