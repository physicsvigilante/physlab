model I416_RigidBulb
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.3;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0001;
  parameter Modelica.Units.SI.Volume V_max = 0.2;
  parameter Modelica.Units.SI.Temperature T_min = 250.0;
  parameter Modelica.Units.SI.Temperature T_max = 750.0;
  parameter Modelica.Units.SI.Volume V_gas = 0.0083;
  parameter Modelica.Units.SI.Position s_gas = 0.0;
  parameter Modelica.Units.SI.MolarHeatCapacity Cv_gas = 12.45;
  final parameter Modelica.Units.SI.AmountOfSubstance n_gas = 16 / 3;
  parameter Modelica.Units.SI.HeatFlowRate heater_rate = 24900.0;

  PhysLab.Pack.IdealGasCylinder gas(n=n_gas, C_v=Cv_gas, R=R_g, A=A_p, V_0=V_gas, s_0=s_gas, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true));
  Modelica.Mechanics.Translational.Components.Fixed housing(s0=0);
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow heater(Q_flow=heater_rate, alpha=0);
equation
  connect(housing.flange, gas.flange_a);
  connect(housing.flange, gas.flange_b);
  connect(heater.port, gas.heatPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md I416_RigidBulb",
      assumptions={"Rigid sealed monatomic gas; constant heat rate"},
      params={Param(name="R_g", source="I416_RigidBulb", value=8.3, unit="J/(mol.K)", kind="stipulated"),
        Param(name="T_i", source="I416_RigidBulb", value=300.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="I416_RigidBulb", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="I416_RigidBulb", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="I416_RigidBulb", value=0.0001, unit="m3", kind="stipulated"),
        Param(name="V_max", source="I416_RigidBulb", value=0.2, unit="m3", kind="stipulated"),
        Param(name="T_min", source="I416_RigidBulb", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="I416_RigidBulb", value=750.0, unit="K", kind="stipulated"),
        Param(name="V_gas", source="I416_RigidBulb", value=0.0083, unit="m3", kind="stipulated"),
        Param(name="s_gas", source="I416_RigidBulb", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_gas", source="I416_RigidBulb", value=12.45, unit="J/(mol.K)", kind="stipulated"),
        Param(name="n_gas", source="I416_RigidBulb", expression="16 / 3", unit="mol", kind="derived"),
        Param(name="heater_rate", source="I416_RigidBulb", value=24900.0, unit="W", kind="stipulated")},
      observables={Observable(name="gas_T", expr="gas.T", unit="K"),
        Observable(name="gas_p", expr="gas.p", unit="Pa"),
        Observable(name="gas_V", expr="gas.V", unit="m3"),
        Observable(name="gas_F", expr="gas.F", unit="N")},
      graph=Graph(components={"gas", "housing", "heater"},
        edges={{"housing.flange", "gas.flange_a"},
          {"housing.flange", "gas.flange_b"},
          {"heater.port", "gas.heatPort"}})),
    experiment(StartTime=0, StopTime=1));
end I416_RigidBulb;
