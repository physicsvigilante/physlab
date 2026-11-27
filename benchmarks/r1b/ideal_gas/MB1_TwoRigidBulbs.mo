model MB1_TwoRigidBulbs
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0001;
  parameter Modelica.Units.SI.Volume V_max = 0.2;
  parameter Modelica.Units.SI.Temperature T_min = 250.0;
  parameter Modelica.Units.SI.Temperature T_max = 400.0;
  parameter Modelica.Units.SI.Temperature T_hot = 353.15;
  parameter Modelica.Units.SI.HeatCapacity C_hot = 500.0;
  parameter Modelica.Units.SI.Volume V_hot = 0.05;
  parameter Modelica.Units.SI.Position s_hot = 0.0;
  parameter Modelica.Units.SI.MolarHeatCapacity Cv_hot = 20.0;
  final parameter Modelica.Units.SI.AmountOfSubstance n_hot = C_hot/Cv_hot;
  parameter Modelica.Units.SI.Temperature T_cold = 293.15;
  parameter Modelica.Units.SI.HeatCapacity C_cold = 1500.0;
  parameter Modelica.Units.SI.Volume V_cold = 0.05;
  parameter Modelica.Units.SI.Position s_cold = 0.0;
  parameter Modelica.Units.SI.MolarHeatCapacity Cv_cold = 20.0;
  final parameter Modelica.Units.SI.AmountOfSubstance n_cold = C_cold/Cv_cold;
  parameter Modelica.Units.SI.ThermalConductance G = 0.2;

  PhysLab.Pack.IdealGasCylinder hot(n=n_hot, C_v=Cv_hot, R=R_g, A=A_p, V_0=V_hot, s_0=s_hot, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_hot, fixed=true));
  Modelica.Mechanics.Translational.Components.Fixed housing_hot(s0=0);
  PhysLab.Pack.IdealGasCylinder cold(n=n_cold, C_v=Cv_cold, R=R_g, A=A_p, V_0=V_cold, s_0=s_cold, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_cold, fixed=true));
  Modelica.Mechanics.Translational.Components.Fixed housing_cold(s0=0);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor bridge(G=G);
equation
  connect(housing_hot.flange, hot.flange_a);
  connect(housing_hot.flange, hot.flange_b);
  connect(housing_cold.flange, cold.flange_a);
  connect(housing_cold.flange, cold.flange_b);
  connect(hot.heatPort, bridge.port_a);
  connect(bridge.port_b, cold.heatPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md MB1_TwoRigidBulbs",
      assumptions={"Fixed gas volumes; two gas heat capacities match H1_D2"},
      params={Param(name="R_g", source="MB1_TwoRigidBulbs", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="A_p", source="MB1_TwoRigidBulbs", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="MB1_TwoRigidBulbs", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="MB1_TwoRigidBulbs", value=0.0001, unit="m3", kind="stipulated"),
        Param(name="V_max", source="MB1_TwoRigidBulbs", value=0.2, unit="m3", kind="stipulated"),
        Param(name="T_min", source="MB1_TwoRigidBulbs", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="MB1_TwoRigidBulbs", value=400.0, unit="K", kind="stipulated"),
        Param(name="T_hot", source="MB1_TwoRigidBulbs", value=353.15, unit="K", kind="stipulated"),
        Param(name="C_hot", source="MB1_TwoRigidBulbs", value=500.0, unit="J/K", kind="stipulated"),
        Param(name="V_hot", source="MB1_TwoRigidBulbs", value=0.05, unit="m3", kind="stipulated"),
        Param(name="s_hot", source="MB1_TwoRigidBulbs", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_hot", source="MB1_TwoRigidBulbs", value=20.0, unit="J/(mol.K)", kind="stipulated"),
        Param(name="n_hot", source="MB1_TwoRigidBulbs", expression="C_hot/Cv_hot", unit="mol", kind="derived"),
        Param(name="T_cold", source="MB1_TwoRigidBulbs", value=293.15, unit="K", kind="stipulated"),
        Param(name="C_cold", source="MB1_TwoRigidBulbs", value=1500.0, unit="J/K", kind="stipulated"),
        Param(name="V_cold", source="MB1_TwoRigidBulbs", value=0.05, unit="m3", kind="stipulated"),
        Param(name="s_cold", source="MB1_TwoRigidBulbs", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_cold", source="MB1_TwoRigidBulbs", value=20.0, unit="J/(mol.K)", kind="stipulated"),
        Param(name="n_cold", source="MB1_TwoRigidBulbs", expression="C_cold/Cv_cold", unit="mol", kind="derived"),
        Param(name="G", source="MB1_TwoRigidBulbs", value=0.2, unit="W/K", kind="stipulated")},
      observables={Observable(name="hot_T", expr="hot.T", unit="K"),
        Observable(name="hot_p", expr="hot.p", unit="Pa"),
        Observable(name="hot_V", expr="hot.V", unit="m3"),
        Observable(name="hot_F", expr="hot.F", unit="N"),
        Observable(name="cold_T", expr="cold.T", unit="K"),
        Observable(name="cold_p", expr="cold.p", unit="Pa"),
        Observable(name="cold_V", expr="cold.V", unit="m3"),
        Observable(name="cold_F", expr="cold.F", unit="N")},
      graph=Graph(components={"hot", "housing_hot", "cold", "housing_cold", "bridge"},
        edges={{"housing_hot.flange", "hot.flange_a"},
          {"housing_hot.flange", "hot.flange_b"},
          {"housing_cold.flange", "cold.flange_a"},
          {"housing_cold.flange", "cold.flange_b"},
          {"hot.heatPort", "bridge.port_a"},
          {"bridge.port_b", "cold.heatPort"}})),
    experiment(StartTime=0, StopTime=5000));
end MB1_TwoRigidBulbs;
