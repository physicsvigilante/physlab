model B3_DrainingTankFluidComparator
  parameter Modelica.Units.SI.Pressure dp_small = 1.0;
  parameter Real y_open = 1.0;
  parameter Modelica.Units.SI.Area A_t = 0.5;
  parameter Modelica.Units.SI.Height h_i = 1.0;
  parameter Modelica.Units.SI.Height h_max = 2.0;
  parameter Modelica.Units.SI.Height h_cut = 0.25;
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Temperature T_i = 293.15;
  parameter Real C_d = 0.6;
  parameter Modelica.Units.SI.Area a_orf = 0.002;
  final parameter Modelica.Units.SI.Density rho_w = 995.586;
  final parameter Modelica.Units.SI.Pressure dp_nom = rho_w * g_acc * h_i;
  final parameter Modelica.Units.SI.MassFlowRate m_flow_nom = rho_w * C_d * a_orf * sqrt(2.0 * g_acc * h_i);
  final parameter Modelica.Units.SI.Area Av_orf = sqrt(2.0) * C_d * a_orf;

  inner Modelica.Fluid.System system(
    g=g_acc, p_ambient=p_amb, T_ambient=T_i, use_eps_Re=false, dp_small=dp_small,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial, massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial, allowFlowReversal=false);
  Modelica.Fluid.Vessels.OpenTank tank(
    redeclare package Medium = Modelica.Media.Water.ConstantPropertyLiquidWater,
    nPorts=1,
    use_portsData=false,
    use_HeatTransfer=false,
    crossArea=A_t,
    height=h_max,
    level_start=h_i,
    p_ambient=p_amb,
    massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    use_T_start=true,
    T_start=T_i);
  Modelica.Fluid.Valves.ValveIncompressible valve(
    redeclare package Medium = Modelica.Media.Water.ConstantPropertyLiquidWater,
    CvData=Modelica.Fluid.Types.CvTypes.Av,
    Av=Av_orf,
    dp_nominal=dp_nom,
    m_flow_nominal=m_flow_nom,
    rho_nominal=rho_w,
    checkValve=false,
    allowFlowReversal=false,
    filteredOpening=false,
    use_Re=false);
  Modelica.Fluid.Sources.Boundary_pT atm(
    redeclare package Medium = Modelica.Media.Water.ConstantPropertyLiquidWater,
    nPorts=1,
    use_p_in=false,
    use_T_in=false,
    p=p_amb,
    T=T_i);
  Modelica.Blocks.Sources.Constant opening(k=y_open);
  Modelica.Blocks.Logical.TerminateSimulation cutoff(
    condition=tank.level <= h_cut,
    terminationText="Positive inventory cutoff reached");
equation
  connect(opening.y, valve.opening);
  connect(tank.ports[1], valve.port_a);
  connect(valve.port_b, atm.ports[1]);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md B3",
      assumptions={"Absolute pressure; hydraulic comparator; isenthalpic valve exports dissipated work"},
      params={Param(name="dp_small", source="B3", value=1.0, unit="Pa", kind="stipulated"),
        Param(name="y_open", source="B3", value=1.0, unit="1", kind="stipulated"),
        Param(name="A_t", source="B3", value=0.5, unit="m2", kind="stipulated"),
        Param(name="h_i", source="B3", value=1.0, unit="m", kind="stipulated"),
        Param(name="h_max", source="B3", value=2.0, unit="m", kind="stipulated"),
        Param(name="h_cut", source="B3", value=0.25, unit="m", kind="stipulated"),
        Param(name="g_acc", source="B3", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="p_amb", source="B3", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="B3", value=293.15, unit="K", kind="stipulated"),
        Param(name="C_d", source="B3", value=0.6, unit="1", kind="stipulated"),
        Param(name="a_orf", source="B3", value=0.002, unit="m2", kind="stipulated"),
        Param(name="rho_w", source="B3", value=995.586, unit="kg/m3", kind="stipulated"),
        Param(name="dp_nom", source="B3", expression="rho_w * g_acc * h_i", unit="Pa", kind="derived"),
        Param(name="m_flow_nom", source="B3", expression="rho_w * C_d * a_orf * sqrt(2.0 * g_acc * h_i)", unit="kg/s", kind="derived"),
        Param(name="Av_orf", source="B3", expression="sqrt(2.0) * C_d * a_orf", unit="m2", kind="derived")},
      observables={Observable(name="level", expr="tank.level", unit="m"),
        Observable(name="temperature", expr="tank.medium.T", unit="K"),
        Observable(name="flow", expr="valve.V_flow", unit="m3/s")},
      graph=Graph(components={"system", "tank", "valve", "atm", "opening", "cutoff"},
        edges={{"opening.y", "valve.opening"},
          {"tank.ports[1]", "valve.port_a"},
          {"valve.port_b", "atm.ports[1]"}})),
    experiment(StartTime=0, StopTime=200));
end B3_DrainingTankFluidComparator;
