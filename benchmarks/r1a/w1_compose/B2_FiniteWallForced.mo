model B2_FiniteWallForced
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.Volume V_c = 0.0005;
  parameter Modelica.Units.SI.Position s_i = 0.05;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
  parameter Modelica.Units.SI.Temperature T_i = 320.0;
  parameter Modelica.Units.SI.Length b_amp = 1e-4;
  parameter Modelica.Units.SI.Frequency f_drive = 1.0 / (2.0 * Modelica.Constants.pi);
  parameter Modelica.Units.SI.ThermalConductance G_gw = 1.0;
  parameter Modelica.Units.SI.HeatCapacity C_w = 2.0;
  parameter Modelica.Units.SI.ThermalConductance G_a = 0.8;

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
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    p_start=p_i,
    use_T_start=true,
    T_start=T_i);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_gw(G=G_gw);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor wall(C=C_w, T(start=T_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_wa(G=G_a);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_i);
  Modelica.Mechanics.Translational.Sources.Position drive(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Sine wave(
    amplitude=b_amp, f=f_drive, phase=0.0, offset=s_i, startTime=0.0, continuous=false);
equation
  connect(wave.y, drive.s_ref);
  connect(drive.flange, gas.flange);
  connect(gas.heatPort, cond_gw.port_a);
  connect(cond_gw.port_b, wall.port);
  connect(wall.port, cond_wa.port_a);
  connect(cond_wa.port_b, amb.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md B2",
      assumptions={"Closed SimpleAir charge; finite wall heat capacity; small-amplitude prescribed stroke"},
      params={Param(name="g_acc", source="B2", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="A_p", source="B2", value=0.01, unit="m2", kind="stipulated"),
        Param(name="V_c", source="B2", value=0.0005, unit="m3", kind="stipulated"),
        Param(name="s_i", source="B2", value=0.05, unit="m", kind="stipulated"),
        Param(name="p_amb", source="B2", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="p_i", source="B2", value=120000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="B2", value=320.0, unit="K", kind="stipulated"),
        Param(name="b_amp", source="B2", value=1e-4, unit="m", kind="stipulated"),
        Param(name="f_drive", source="B2", expression="1.0 / (2.0 * Modelica.Constants.pi)", unit="Hz", kind="derived"),
        Param(name="G_gw", source="B2", value=1.0, unit="W/K", kind="stipulated"),
        Param(name="C_w", source="B2", value=2.0, unit="J/K", kind="stipulated"),
        Param(name="G_a", source="B2", value=0.8, unit="W/K", kind="stipulated")},
      observables={Observable(name="position", expr="gas.flange.s", unit="m"),
        Observable(name="pressure", expr="gas.medium.p", unit="Pa"),
        Observable(name="temperature", expr="gas.medium.T", unit="K"),
        Observable(name="wall_temperature", expr="wall.T", unit="K")},
      graph=Graph(components={"system", "gas", "cond_gw", "wall", "cond_wa", "amb", "drive", "wave"},
        edges={{"wave.y", "drive.s_ref"},
          {"drive.flange", "gas.flange"},
          {"gas.heatPort", "cond_gw.port_a"},
          {"cond_gw.port_b", "wall.port"},
          {"wall.port", "cond_wa.port_a"},
          {"cond_wa.port_b", "amb.port"}})),
    experiment(StartTime=0, StopTime=50.26548245743669));
end B2_FiniteWallForced;
