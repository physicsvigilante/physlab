model B3_DrainingTankFHF
  parameter Modelica.Units.SI.Density rho_w = 995.586;
  parameter Modelica.Units.SI.SpecificHeatCapacity cp_w = 4184.0;
  parameter Modelica.Units.SI.ThermalConductivity lambda_w = 0.6;
  parameter Modelica.Units.SI.KinematicViscosity nu_w = 1e-6;
  parameter Real kv_min = 0.01;
  parameter Real y_open = 1.0;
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
  final parameter Modelica.Units.SI.Pressure dp_0 = rho_w * g_acc * h_i;
  final parameter Modelica.Units.SI.VolumeFlowRate Kv_1 = C_d * a_orf * sqrt(2.0 * dp_0 / rho_w);

  Modelica.Thermal.FluidHeatFlow.Components.OpenTank tank(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(
      rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    ATank=A_t,
    hTank=h_max,
    g=g_acc,
    pAmbient=p_atm_fhf,
    T0=T_i,
    T0fixed=true,
    useHeatPort=true);
  Modelica.Thermal.FluidHeatFlow.Components.Valve valve(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(
      rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    m=0.0,
    T0=T_i,
    T0fixed=false,
    frictionLoss=1.0,
    LinearCharacteristic=true,
    y1=1.0,
    Kv1=Kv_1,
    kv0=kv_min,
    dp0=dp_0,
    rho0=rho_w);
  Modelica.Thermal.FluidHeatFlow.Sources.Ambient atm(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(
      rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    constantAmbientPressure=p_atm_fhf,
    constantAmbientTemperature=T_i,
    usePressureInput=false,
    useTemperatureInput=false);
  Modelica.Blocks.Sources.Constant opening(k=y_open);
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
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md B3",
      assumptions={"Gauge pressure; well-mixed liquid; all head loss heats effluent; positive cutoff"},
      params={Param(name="rho_w", source="B3", value=995.586, unit="kg/m3", kind="stipulated"),
        Param(name="cp_w", source="B3", value=4184.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="lambda_w", source="B3", value=0.6, unit="W/(m.K)", kind="stipulated"),
        Param(name="nu_w", source="B3", value=1e-6, unit="m2/s", kind="stipulated"),
        Param(name="kv_min", source="B3", value=0.01, unit="1", kind="stipulated"),
        Param(name="y_open", source="B3", value=1.0, unit="1", kind="stipulated"),
        Param(name="A_t", source="B3", value=0.5, unit="m2", kind="stipulated"),
        Param(name="h_i", source="B3", value=1.0, unit="m", kind="stipulated"),
        Param(name="h_max", source="B3", value=2.0, unit="m", kind="stipulated"),
        Param(name="h_cut", source="B3", value=0.25, unit="m", kind="stipulated"),
        Param(name="g_acc", source="B3", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="p_atm_fhf", source="B3", value=0.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="B3", value=293.15, unit="K", kind="stipulated"),
        Param(name="C_d", source="B3", value=0.6, unit="1", kind="stipulated"),
        Param(name="a_orf", source="B3", value=0.002, unit="m2", kind="stipulated"),
        Param(name="P_h", source="B3", value=2000.0, unit="W", kind="stipulated"),
        Param(name="dp_0", source="B3", expression="rho_w * g_acc * h_i", unit="Pa", kind="derived"),
        Param(name="Kv_1", source="B3", expression="C_d * a_orf * sqrt(2.0 * dp_0 / rho_w)", unit="m3/s", kind="derived")},
      observables={Observable(name="level", expr="tank.level", unit="m"),
        Observable(name="temperature", expr="tank.T", unit="K"),
        Observable(name="flow", expr="valve.V_flow", unit="m3/s")},
      graph=Graph(components={"tank", "valve", "atm", "opening", "heater", "cutoff"},
        edges={{"opening.y", "valve.y"},
          {"tank.flowPort", "valve.flowPort_a"},
          {"valve.flowPort_b", "atm.flowPort"},
          {"heater.port", "tank.heatPort"}})),
    experiment(StartTime=0, StopTime=200));
end B3_DrainingTankFHF;
