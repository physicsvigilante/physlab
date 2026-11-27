model B3_HeatedPipeFHF
  parameter Modelica.Units.SI.Density rho_w = 995.586;
  parameter Modelica.Units.SI.SpecificHeatCapacity cp_w = 4184.0;
  parameter Modelica.Units.SI.ThermalConductivity lambda_w = 0.6;
  parameter Modelica.Units.SI.KinematicViscosity nu_w = 1e-6;
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Modelica.Units.SI.VolumeFlowRate q_lam = 0.002;
  parameter Modelica.Units.SI.Pressure dp_lam = 2e5;
  parameter Modelica.Units.SI.VolumeFlowRate q_nom = 0.004;
  parameter Modelica.Units.SI.Pressure dp_nom = 4e5;
  parameter Modelica.Units.SI.Height h_pipe = 0.0;
  parameter Modelica.Units.SI.Pressure p_atm_fhf = 0.0;
  parameter Modelica.Units.SI.Pressure dp_out = 0.0;
  parameter Modelica.Units.SI.Pressure dp_drive = 100000.0;
  parameter Modelica.Units.SI.Temperature T_i = 293.15;
  parameter Modelica.Units.SI.HeatFlowRate P_h = 500.0;
  parameter Modelica.Units.SI.ThermalConductance G_w = 20.0;

  Modelica.Thermal.FluidHeatFlow.Sources.Ambient res_in(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(
      rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    constantAmbientPressure=p_atm_fhf + dp_drive,
    constantAmbientTemperature=T_i,
    usePressureInput=false,
    useTemperatureInput=false);
  Modelica.Thermal.FluidHeatFlow.Components.Pipe pipe(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(
      rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    m=0.0,
    T0=T_i,
    T0fixed=false,
    useHeatPort=true,
    frictionLoss=1.0,
    final tapT=1.0,
    h_g=h_pipe,
    g=g_acc,
    V_flowLaminar=q_lam,
    dpLaminar=dp_lam,
    V_flowNominal=q_nom,
    dpNominal=dp_nom);
  Modelica.Thermal.FluidHeatFlow.Sources.Ambient atm_out(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(
      rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    constantAmbientPressure=p_atm_fhf + dp_out,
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
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md B3",
      assumptions={"Gauge pressure; reservoir res_in; reservoir atm_out; zero fluid inventory; all friction heats liquid"},
      instances={Instance(name="res_in", tags={"reservoir"}),
                 Instance(name="atm_out", tags={"reservoir"})},
      params={Param(name="rho_w", source="B3", value=995.586, unit="kg/m3", kind="stipulated"),
        Param(name="cp_w", source="B3", value=4184.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="lambda_w", source="B3", value=0.6, unit="W/(m.K)", kind="stipulated"),
        Param(name="nu_w", source="B3", value=1e-6, unit="m2/s", kind="stipulated"),
        Param(name="g_acc", source="B3", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="q_lam", source="B3", value=0.002, unit="m3/s", kind="stipulated"),
        Param(name="dp_lam", source="B3", value=2e5, unit="Pa", kind="stipulated"),
        Param(name="q_nom", source="B3", value=0.004, unit="m3/s", kind="stipulated"),
        Param(name="dp_nom", source="B3", value=4e5, unit="Pa", kind="stipulated"),
        Param(name="h_pipe", source="B3", value=0.0, unit="m", kind="stipulated"),
        Param(name="p_atm_fhf", source="B3", value=0.0, unit="Pa", kind="stipulated"),
        Param(name="dp_out", source="B3", value=0.0, unit="Pa", kind="stipulated"),
        Param(name="dp_drive", source="B3", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="B3", value=293.15, unit="K", kind="stipulated"),
        Param(name="P_h", source="B3", value=500.0, unit="W", kind="stipulated"),
        Param(name="G_w", source="B3", value=20.0, unit="W/K", kind="stipulated")},
      observables={Observable(name="flow", expr="pipe.V_flow", unit="m3/s"),
        Observable(name="outlet_temperature", expr="pipe.T", unit="K")},
      graph=Graph(components={"res_in", "pipe", "atm_out", "heater", "wall_loss", "wall_amb"},
        edges={{"res_in.flowPort", "pipe.flowPort_a"},
          {"pipe.flowPort_b", "atm_out.flowPort"},
          {"heater.port", "pipe.heatPort"},
          {"pipe.heatPort", "wall_loss.port_a"},
          {"wall_loss.port_b", "wall_amb.port"}})),
    experiment(StartTime=0, StopTime=10));
end B3_HeatedPipeFHF;
