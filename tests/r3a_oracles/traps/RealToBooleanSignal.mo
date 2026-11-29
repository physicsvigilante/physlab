model RealToBooleanSignal
  parameter Modelica.Units.SI.Voltage V_src = 10.0;
  parameter Modelica.Units.SI.Capacitance C_val = 0.5;
  parameter Modelica.Units.SI.Voltage v_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_on = 0.1;
  parameter Modelica.Units.SI.Conductance G_off = 0.0;
  parameter Modelica.Units.SI.Time t_sw = 0.1;
  parameter Real h_step = 1.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 50.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_src);
  Modelica.Electrical.Analog.Ideal.IdealClosingSwitch sw(Ron=R_on, Goff=G_off, useHeatPort=true);
  Modelica.Blocks.Sources.Step ctrl(height=h_step, offset=0.0, startTime=t_sw);
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_val, v(start=v_0, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(src.p, sw.p);
  connect(sw.n, cap.p);
  connect(cap.n, gnd.p);
  connect(src.n, gnd.p);
  connect(ctrl.y, sw.control);
  connect(sw.heatPort, hcap.port);
  annotation(
    __multiphysics(
      source="R3a negative trap RealToBooleanSignal (C-05 / [N§4.3])",
      assumptions={"Single defect: RealOutput ctrl.y connected to BooleanInput sw.control; A-04 must refuse RF-STRUCTURE"},
      observables={
        Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end RealToBooleanSignal;
