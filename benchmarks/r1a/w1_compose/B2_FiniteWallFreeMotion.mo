model B2_FiniteWallFreeMotion
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Modelica.Units.SI.Position s_ground = 0.0;
  parameter Modelica.Units.SI.Length piston_length = 0.0;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.Volume V_c = 0.0005;
  parameter Modelica.Units.SI.Position s_i = 0.05;
  parameter Modelica.Units.SI.Length x_0 = 1e-4;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
  parameter Modelica.Units.SI.Temperature T_i = 320.0;
  parameter Modelica.Units.SI.Mass m_p = 100.0;
  parameter Modelica.Units.SI.TranslationalSpringConstant k_s = 100.0;
  parameter Modelica.Units.SI.ThermalConductance G_gw = 1.0;
  parameter Modelica.Units.SI.HeatCapacity C_w = 2.0;
  parameter Modelica.Units.SI.ThermalConductance G_a = 0.8;
  final parameter Modelica.Units.SI.Volume V_i = V_c + A_p * s_i;
  final parameter Modelica.Units.SI.AbsolutePressure p_start_fixed_charge = p_i * V_i / (V_i + A_p * x_0);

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
    p_start=p_start_fixed_charge,
    use_T_start=true,
    T_start=T_i);
  Modelica.Mechanics.Translational.Components.Fixed ground(s0=s_ground);
  Modelica.Mechanics.Translational.Components.Spring spring(c=k_s, s_rel0=s_i);
  Modelica.Mechanics.Translational.Components.Mass piston(
    m=m_p, L=piston_length, s(start=s_i + x_0, fixed=true), v(start=0.0, fixed=true));
  Modelica.Mechanics.Translational.Sources.ConstantForce preload(
    f_constant=-A_p * (p_i - p_amb), useSupport=false);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_gw(G=G_gw);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor wall(C=C_w, T(start=T_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_wa(G=G_a);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_i);
equation
  connect(ground.flange, spring.flange_a);
  connect(spring.flange_b, piston.flange_a);
  connect(preload.flange, piston.flange_a);
  connect(gas.flange, piston.flange_a);
  connect(gas.heatPort, cond_gw.port_a);
  connect(cond_gw.port_b, wall.port);
  connect(wall.port, cond_wa.port_a);
  connect(cond_wa.port_b, amb.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md B2",
      assumptions={"Closed SimpleAir charge; finite wall heat capacity; piston.flange_b free_end"},
      params={Param(name="g_acc", source="B2", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="s_ground", source="B2", value=0.0, unit="m", kind="stipulated"),
        Param(name="piston_length", source="B2", value=0.0, unit="m", kind="stipulated"),
        Param(name="A_p", source="B2", value=0.01, unit="m2", kind="stipulated"),
        Param(name="V_c", source="B2", value=0.0005, unit="m3", kind="stipulated"),
        Param(name="s_i", source="B2", value=0.05, unit="m", kind="stipulated"),
        Param(name="x_0", source="B2", value=1e-4, unit="m", kind="stipulated"),
        Param(name="p_amb", source="B2", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="p_i", source="B2", value=120000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="B2", value=320.0, unit="K", kind="stipulated"),
        Param(name="m_p", source="B2", value=100.0, unit="kg", kind="stipulated"),
        Param(name="k_s", source="B2", value=100.0, unit="N/m", kind="stipulated"),
        Param(name="G_gw", source="B2", value=1.0, unit="W/K", kind="stipulated"),
        Param(name="C_w", source="B2", value=2.0, unit="J/K", kind="stipulated"),
        Param(name="G_a", source="B2", value=0.8, unit="W/K", kind="stipulated"),
        Param(name="V_i", source="B2", expression="V_c + A_p * s_i", unit="m3", kind="derived"),
        Param(name="p_start_fixed_charge", source="B2", expression="p_i * V_i / (V_i + A_p * x_0)", unit="Pa", kind="derived")},
      observables={Observable(name="position", expr="piston.s", unit="m"),
        Observable(name="velocity", expr="piston.v", unit="m/s"),
        Observable(name="pressure", expr="gas.medium.p", unit="Pa"),
        Observable(name="temperature", expr="gas.medium.T", unit="K"),
        Observable(name="wall_temperature", expr="wall.T", unit="K"),
        Observable(name="force", expr="preload.applied_force", unit="N")},
      graph=Graph(components={"system", "gas", "ground", "spring", "piston", "preload", "cond_gw", "wall", "cond_wa", "amb"},
        edges={{"ground.flange", "spring.flange_a"},
          {"spring.flange_b", "piston.flange_a"},
          {"preload.flange", "piston.flange_a"},
          {"gas.flange", "piston.flange_a"},
          {"gas.heatPort", "cond_gw.port_a"},
          {"cond_gw.port_b", "wall.port"},
          {"wall.port", "cond_wa.port_a"},
          {"cond_wa.port_b", "amb.port"}})),
    experiment(StartTime=0, StopTime=30));
end B2_FiniteWallFreeMotion;
