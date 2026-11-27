model X4_HeatedSupplyDrain
  parameter Modelica.Units.SI.Density rho_w = 995.586;
  parameter Modelica.Units.SI.SpecificHeatCapacity cp_w = 4184.0;
  parameter Modelica.Units.SI.ThermalConductivity lambda_w = 0.6;
  parameter Modelica.Units.SI.KinematicViscosity nu_w = 1e-06;
  parameter Modelica.Units.SI.Pressure p_atm_fhf = 0.0;
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Modelica.Units.SI.Area A_t = 0.05;
  parameter Modelica.Units.SI.Height h_i = 1.0;
  parameter Modelica.Units.SI.Height h_max = 2.0;
  parameter Modelica.Units.SI.Length L_donor = 0.2;
  parameter Modelica.Units.SI.Position s_i = 0.05;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.Temperature T_i = 293.15;
  parameter Modelica.Units.SI.Temperature T_supply = 323.15;
  parameter Modelica.Units.SI.Velocity travel_rate = 0.002;
  parameter Modelica.Units.SI.Time drive_time = 10.0;
  parameter Modelica.Units.SI.ThermalConductance G_jacket = 50.0;
  parameter Modelica.Units.SI.VolumeFlowRate Kv = 3e-05;
  parameter Real kv_min = 0.01;
  final parameter Modelica.Units.SI.Pressure dp0 = rho_w*g_acc*h_i;
  parameter Real fully_open = 1.0;

  Modelica.Thermal.FluidHeatFlow.Components.Cylinder donor(medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w), A=A_p, L=L_donor, useSupport=false, T0=T_supply, T0fixed=true);
  Modelica.Thermal.FluidHeatFlow.Components.OpenTank tank(medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w), ATank=A_t, hTank=h_max, g=g_acc, pAmbient=p_atm_fhf, T0=T_i, T0fixed=true, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature jacketBath(T=T_supply);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor jacket(G=G_jacket);
  Modelica.Mechanics.Translational.Sources.Position drive(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Ramp driveRef(height=-travel_rate*drive_time, duration=drive_time, offset=s_i, startTime=0);
  Modelica.Thermal.FluidHeatFlow.Sources.Ambient atm(medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_i, usePressureInput=false, useTemperatureInput=false);
  Modelica.Thermal.FluidHeatFlow.Components.Valve valve(medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w), m=0, T0=T_i, T0fixed=false, frictionLoss=1, LinearCharacteristic=true, y1=1, Kv1=Kv, kv0=kv_min, dp0=dp0, rho0=rho_w);
  Modelica.Blocks.Sources.Constant opening(k=fully_open);
initial equation
  tank.level = h_i;
equation
  connect(jacketBath.port, jacket.port_a);
  connect(jacket.port_b, tank.heatPort);
  connect(driveRef.y, drive.s_ref);
  connect(drive.flange, donor.flange);
  connect(opening.y, valve.y);
  connect(valve.flowPort_a, tank.flowPort);
  connect(valve.flowPort_b, atm.flowPort);
  connect(donor.flowPort, tank.flowPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md X4_HeatedSupplyDrain",
      assumptions={"Donor support is internally grounded; the fixed tank vessel receives at the bottom gauge port", "Prescribed heated donor feeds a single mass-and-enthalpy node shared by tank bottom and drain; net tank flow sets stream direction", "Tank jacket held at supply temperature; all valve head loss heats effluent"},
      params={Param(name="rho_w", source="X4_HeatedSupplyDrain", value=995.586, unit="kg/m3", kind="stipulated"),
        Param(name="cp_w", source="X4_HeatedSupplyDrain", value=4184.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="lambda_w", source="X4_HeatedSupplyDrain", value=0.6, unit="W/(m.K)", kind="stipulated"),
        Param(name="nu_w", source="X4_HeatedSupplyDrain", value=1e-06, unit="m2/s", kind="stipulated"),
        Param(name="p_atm_fhf", source="X4_HeatedSupplyDrain", value=0.0, unit="Pa", kind="stipulated"),
        Param(name="g_acc", source="X4_HeatedSupplyDrain", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="A_t", source="X4_HeatedSupplyDrain", value=0.05, unit="m2", kind="stipulated"),
        Param(name="h_i", source="X4_HeatedSupplyDrain", value=1.0, unit="m", kind="stipulated"),
        Param(name="h_max", source="X4_HeatedSupplyDrain", value=2.0, unit="m", kind="stipulated"),
        Param(name="L_donor", source="X4_HeatedSupplyDrain", value=0.2, unit="m", kind="stipulated"),
        Param(name="s_i", source="X4_HeatedSupplyDrain", value=0.05, unit="m", kind="stipulated"),
        Param(name="A_p", source="X4_HeatedSupplyDrain", value=0.01, unit="m2", kind="stipulated"),
        Param(name="T_i", source="X4_HeatedSupplyDrain", value=293.15, unit="K", kind="stipulated"),
        Param(name="T_supply", source="X4_HeatedSupplyDrain", value=323.15, unit="K", kind="stipulated"),
        Param(name="travel_rate", source="X4_HeatedSupplyDrain", value=0.002, unit="m/s", kind="stipulated"),
        Param(name="drive_time", source="X4_HeatedSupplyDrain", value=10.0, unit="s", kind="stipulated"),
        Param(name="G_jacket", source="X4_HeatedSupplyDrain", value=50.0, unit="W/K", kind="stipulated"),
        Param(name="Kv", source="X4_HeatedSupplyDrain", value=3e-05, unit="m3/s", kind="stipulated"),
        Param(name="kv_min", source="X4_HeatedSupplyDrain", value=0.01, unit="1", kind="stipulated"),
        Param(name="dp0", source="X4_HeatedSupplyDrain", expression="rho_w*g_acc*h_i", unit="Pa", kind="derived"),
        Param(name="fully_open", source="X4_HeatedSupplyDrain", value=1.0, unit="1", kind="stipulated")},
      observables={Observable(name="drain", expr="valve.V_flow", unit="m3/s"),
        Observable(name="effluent", expr="valve.T", unit="K"),
        Observable(name="level", expr="tank.level", unit="m"),
        Observable(name="tank_T", expr="tank.T", unit="K"),
        Observable(name="donor_s", expr="donor.s", unit="m"),
        Observable(name="gauge_pressure", expr="tank.flowPort.p", unit="Pa"),
        Observable(name="net_in", expr="tank.flowPort.m_flow", unit="kg/s")},
      graph=Graph(components={"donor", "tank", "jacketBath", "jacket", "drive", "driveRef", "atm", "valve", "opening"},
        edges={{"jacketBath.port", "jacket.port_a"},
          {"jacket.port_b", "tank.heatPort"},
          {"driveRef.y", "drive.s_ref"},
          {"drive.flange", "donor.flange"},
          {"opening.y", "valve.y"},
          {"valve.flowPort_a", "tank.flowPort"},
          {"valve.flowPort_b", "atm.flowPort"},
          {"donor.flowPort", "tank.flowPort"}})),
    experiment(StartTime=0, StopTime=5));
end X4_HeatedSupplyDrain;
