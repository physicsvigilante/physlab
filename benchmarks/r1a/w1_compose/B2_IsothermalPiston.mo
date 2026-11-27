model B2_IsothermalPiston
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.Volume V_c = 0.0005;
  parameter Modelica.Units.SI.Position s_i = 0.05;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
  parameter Modelica.Units.SI.Temperature T_i = 320.0;
  parameter Modelica.Units.SI.Length b_amp = 0.005;
  parameter Modelica.Units.SI.Frequency f_drive = 1.0 / (2.0 * Modelica.Constants.pi);

  inner Modelica.Fluid.System system(g=g_acc, p_ambient=p_amb, T_ambient=T_i,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial, massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial, allowFlowReversal=false);
  Modelica.Fluid.Machines.SweptVolume gas(
    redeclare package Medium = Modelica.Media.Air.SimpleAir,
    nPorts=0,
    use_portsData=false,
    use_HeatTransfer=true,
    pistonCrossArea=A_p,
    clearance=V_c,
    massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    energyDynamics=Modelica.Fluid.Types.Dynamics.DynamicFreeInitial,
    p_start=p_i,
    use_T_start=true,
    T_start=T_i);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature clamp(T=T_i);
  Modelica.Mechanics.Translational.Sources.Position drive(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Sine wave(
    amplitude=b_amp, f=f_drive, phase=0.0, offset=s_i, startTime=0.0, continuous=false);
equation
  connect(wave.y, drive.s_ref);
  connect(drive.flange, gas.flange);
  connect(clamp.port, gas.heatPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md B2",
      assumptions={"Closed SimpleAir charge; ideal temperature clamp; prescribed stroke"},
      params={Param(name="g_acc", source="B2", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="A_p", source="B2", value=0.01, unit="m2", kind="stipulated"),
        Param(name="V_c", source="B2", value=0.0005, unit="m3", kind="stipulated"),
        Param(name="s_i", source="B2", value=0.05, unit="m", kind="stipulated"),
        Param(name="p_amb", source="B2", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="p_i", source="B2", value=120000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="B2", value=320.0, unit="K", kind="stipulated"),
        Param(name="b_amp", source="B2", value=0.005, unit="m", kind="stipulated"),
        Param(name="f_drive", source="B2", expression="1.0 / (2.0 * Modelica.Constants.pi)", unit="Hz", kind="derived")},
      observables={Observable(name="position", expr="gas.flange.s", unit="m"),
        Observable(name="pressure", expr="gas.medium.p", unit="Pa"),
        Observable(name="temperature", expr="gas.medium.T", unit="K")},
      graph=Graph(components={"system", "gas", "clamp", "drive", "wave"},
        edges={{"wave.y", "drive.s_ref"},
          {"drive.flange", "gas.flange"},
          {"clamp.port", "gas.heatPort"}})),
    experiment(StartTime=0, StopTime=12.566370614359172));
end B2_IsothermalPiston;
