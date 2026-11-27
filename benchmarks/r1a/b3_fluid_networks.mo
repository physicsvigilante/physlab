within ;
package B3_FluidNetworks
  "R1a Benchmark 3: Positive-head draining tank (FHF + Fluid comparator) and heated gauge pipe."

  model DrainingTankFHF
    parameter Modelica.Thermal.FluidHeatFlow.Media.Medium water =
      Modelica.Thermal.FluidHeatFlow.Media.Medium(
        rho=995.586, cp=4184.0, cv=4184.0, lambda=0.6, nu=1e-6);
    parameter Modelica.Units.SI.Area A_t = 0.5;
    parameter Modelica.Units.SI.Height h_i = 1.0;
    parameter Modelica.Units.SI.Height h_max = 2.0;
    parameter Modelica.Units.SI.Height h_cut = 0.25;
    parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
    parameter Modelica.Units.SI.Pressure p_atm_fhf = 0.0;
    parameter Modelica.Units.SI.Temperature T_i = 293.15;
    parameter Real C_d = 0.6;
    parameter Modelica.Units.SI.Area a_orf = 0.002;
    parameter Modelica.Units.SI.HeatFlowRate P_h = 2000.0;
    final parameter Modelica.Units.SI.Pressure dp_0 = water.rho * g_acc * h_i;
    final parameter Modelica.Units.SI.VolumeFlowRate Kv_1 = C_d * a_orf * sqrt(2.0 * dp_0 / water.rho);

    Modelica.Thermal.FluidHeatFlow.Components.OpenTank tank(
      medium=water,
      ATank=A_t,
      hTank=h_max,
      g=g_acc,
      pAmbient=p_atm_fhf,
      T0=T_i,
      T0fixed=true,
      useHeatPort=true);
    Modelica.Thermal.FluidHeatFlow.Components.Valve valve(
      medium=water,
      m=0.0,
      T0=T_i,
      T0fixed=false,
      frictionLoss=1.0,
      LinearCharacteristic=true,
      y1=1.0,
      Kv1=Kv_1,
      kv0=0.01,
      dp0=dp_0,
      rho0=water.rho);
    Modelica.Thermal.FluidHeatFlow.Sources.Ambient atm(
      medium=water,
      constantAmbientPressure=p_atm_fhf,
      constantAmbientTemperature=T_i,
      usePressureInput=false,
      useTemperatureInput=false);
    Modelica.Blocks.Sources.Constant opening(k=1.0);
    Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow heater(Q_flow=P_h, alpha=0.0, T_ref=T_i);
    Modelica.Blocks.Logical.TerminateSimulation cutoff(
      condition=tank.level <= h_cut,
      terminationText="Positive inventory cutoff reached");
  initial equation
    tank.level = h_i;
  equation
    connect(opening.y, valve.y);
    connect(tank.flowPort, valve.flowPort_a);
    connect(valve.flowPort_b, atm.flowPort);
    connect(heater.port, tank.heatPort);
  end DrainingTankFHF;

  model DrainingTankFluidComparator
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
      g=g_acc, p_ambient=p_amb, T_ambient=T_i, use_eps_Re=false, dp_small=1.0);
    Modelica.Fluid.Vessels.OpenTank tank(
      redeclare package Medium = Modelica.Media.Water.ConstantPropertyLiquidWater,
      nPorts=1,
      use_portsData=false,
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
    Modelica.Blocks.Sources.Constant opening(k=1.0);
    Modelica.Blocks.Logical.TerminateSimulation cutoff(
      condition=tank.level <= h_cut,
      terminationText="Positive inventory cutoff reached");
  equation
    connect(opening.y, valve.opening);
    connect(tank.ports[1], valve.port_a);
    connect(valve.port_b, atm.ports[1]);
  end DrainingTankFluidComparator;

  model HeatedPipeFHF
    parameter Modelica.Thermal.FluidHeatFlow.Media.Medium water =
      Modelica.Thermal.FluidHeatFlow.Media.Medium(
        rho=995.586, cp=4184.0, cv=4184.0, lambda=0.6, nu=1e-6);
    parameter Modelica.Units.SI.Pressure p_atm_fhf = 0.0;
    parameter Modelica.Units.SI.Pressure dp_drive = 100000.0;
    parameter Modelica.Units.SI.Temperature T_i = 293.15;
    parameter Modelica.Units.SI.HeatFlowRate P_h = 500.0;
    parameter Modelica.Units.SI.ThermalConductance G_w = 20.0;

    Modelica.Thermal.FluidHeatFlow.Sources.Ambient res_in(
      medium=water,
      constantAmbientPressure=p_atm_fhf + dp_drive,
      constantAmbientTemperature=T_i,
      usePressureInput=false,
      useTemperatureInput=false);
    Modelica.Thermal.FluidHeatFlow.Components.Pipe pipe(
      medium=water,
      m=0.0,
      T0=T_i,
      T0fixed=false,
      useHeatPort=true,
      frictionLoss=1.0,
      final tapT=1.0,
      h_g=0.0,
      g=9.8,
      V_flowLaminar=0.002,
      dpLaminar=2e5,
      V_flowNominal=0.004,
      dpNominal=4e5);
    Modelica.Thermal.FluidHeatFlow.Sources.Ambient atm_out(
      medium=water,
      constantAmbientPressure=p_atm_fhf,
      constantAmbientTemperature=T_i,
      usePressureInput=false,
      useTemperatureInput=false);
    Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow heater(Q_flow=P_h, alpha=0.0, T_ref=T_i);
    Modelica.Thermal.HeatTransfer.Components.ThermalConductor wall_loss(G=G_w);
    Modelica.Thermal.HeatTransfer.Sources.FixedTemperature wall_amb(T=T_i);
  equation
    connect(res_in.flowPort, pipe.flowPort_a);
    connect(pipe.flowPort_b, atm_out.flowPort);
    connect(heater.port, pipe.heatPort);
    connect(pipe.heatPort, wall_loss.port_a);
    connect(wall_loss.port_b, wall_amb.port);
  end HeatedPipeFHF;

end B3_FluidNetworks;
