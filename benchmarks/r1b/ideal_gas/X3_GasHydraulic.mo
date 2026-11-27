model X3_GasHydraulic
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
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  final parameter Modelica.Units.SI.AbsolutePressure p_i = p_amb + rho_w * g_acc * h_i;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0001;
  parameter Modelica.Units.SI.Volume V_max = 0.2;
  parameter Modelica.Units.SI.Temperature T_min = 250.0;
  parameter Modelica.Units.SI.Temperature T_max = 400.0;
  parameter Modelica.Units.SI.Volume V_gas = 0.001;
  final parameter Modelica.Units.SI.Position s_gas = s_i;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_gas = 2.5 * R_g;
  final parameter Modelica.Units.SI.AmountOfSubstance n_gas = p_i * V_gas / (R_g * T_i);
  parameter Modelica.Units.SI.HeatFlowRate heater_rate = 2.0;

  PhysLab.Pack.IdealGasCylinder gas(n=n_gas, C_v=Cv_gas, R=R_g, A=A_p, V_0=V_gas, s_0=s_gas, e=-1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true));
  Modelica.Thermal.FluidHeatFlow.Components.Cylinder donor(medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w), A=A_p, L=L_donor, useSupport=false, T0=T_i, T0fixed=true, s(start=s_i));
  Modelica.Thermal.FluidHeatFlow.Components.OpenTank tank(medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w), ATank=A_t, hTank=h_max, g=g_acc, pAmbient=p_atm_fhf, T0=T_i, T0fixed=true, useHeatPort=false);
  Modelica.Mechanics.Translational.Components.Fixed housing(s0=0);
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow heater(Q_flow=heater_rate, alpha=0);
initial equation
  tank.level = h_i;
equation
  connect(housing.flange, gas.flange_a);
  connect(gas.flange_b, donor.flange);
  connect(heater.port, gas.heatPort);
  connect(donor.flowPort, tank.flowPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md X3_GasHydraulic",
      assumptions={"Donor support is internally grounded; the fixed tank vessel receives at the bottom gauge port", "Gas housing grounded; negative orientation expands gas as donor stroke decreases", "Closed donor and receiver liquid inventory"},
      params={Param(name="rho_w", source="X3_GasHydraulic", value=995.586, unit="kg/m3", kind="stipulated"),
        Param(name="cp_w", source="X3_GasHydraulic", value=4184.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="lambda_w", source="X3_GasHydraulic", value=0.6, unit="W/(m.K)", kind="stipulated"),
        Param(name="nu_w", source="X3_GasHydraulic", value=1e-06, unit="m2/s", kind="stipulated"),
        Param(name="p_atm_fhf", source="X3_GasHydraulic", value=0.0, unit="Pa", kind="stipulated"),
        Param(name="g_acc", source="X3_GasHydraulic", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="A_t", source="X3_GasHydraulic", value=0.05, unit="m2", kind="stipulated"),
        Param(name="h_i", source="X3_GasHydraulic", value=1.0, unit="m", kind="stipulated"),
        Param(name="h_max", source="X3_GasHydraulic", value=2.0, unit="m", kind="stipulated"),
        Param(name="L_donor", source="X3_GasHydraulic", value=0.2, unit="m", kind="stipulated"),
        Param(name="s_i", source="X3_GasHydraulic", value=0.05, unit="m", kind="stipulated"),
        Param(name="R_g", source="X3_GasHydraulic", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="X3_GasHydraulic", expression="p_amb + rho_w * g_acc * h_i", unit="Pa", kind="derived"),
        Param(name="T_i", source="X3_GasHydraulic", value=300.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="X3_GasHydraulic", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="X3_GasHydraulic", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="X3_GasHydraulic", value=0.0001, unit="m3", kind="stipulated"),
        Param(name="V_max", source="X3_GasHydraulic", value=0.2, unit="m3", kind="stipulated"),
        Param(name="T_min", source="X3_GasHydraulic", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="X3_GasHydraulic", value=400.0, unit="K", kind="stipulated"),
        Param(name="V_gas", source="X3_GasHydraulic", value=0.001, unit="m3", kind="stipulated"),
        Param(name="s_gas", source="X3_GasHydraulic", expression="s_i", unit="m", kind="derived"),
        Param(name="Cv_gas", source="X3_GasHydraulic", expression="2.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_gas", source="X3_GasHydraulic", expression="p_i * V_gas / (R_g * T_i)", unit="mol", kind="derived"),
        Param(name="heater_rate", source="X3_GasHydraulic", value=2.0, unit="W", kind="stipulated")},
      observables={Observable(name="gas_T", expr="gas.T", unit="K"),
        Observable(name="gas_p", expr="gas.p", unit="Pa"),
        Observable(name="gas_V", expr="gas.V", unit="m3"),
        Observable(name="gas_F", expr="gas.F", unit="N"),
        Observable(name="level", expr="tank.level", unit="m"),
        Observable(name="tank_T", expr="tank.T", unit="K"),
        Observable(name="donor_s", expr="donor.s", unit="m"),
        Observable(name="gauge_pressure", expr="tank.flowPort.p", unit="Pa"),
        Observable(name="net_in", expr="tank.flowPort.m_flow", unit="kg/s")},
      graph=Graph(components={"gas", "donor", "tank", "housing", "heater"},
        edges={{"housing.flange", "gas.flange_a"},
          {"gas.flange_b", "donor.flange"},
          {"heater.port", "gas.heatPort"},
          {"donor.flowPort", "tank.flowPort"}})),
    experiment(StartTime=0, StopTime=5));
end X3_GasHydraulic;
