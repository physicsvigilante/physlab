model ThreeChambers_middle
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 100000.0;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Area A_p = 0.05;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0001;
  parameter Modelica.Units.SI.Volume V_max = 0.2;
  parameter Modelica.Units.SI.Temperature T_min = 200.0;
  parameter Modelica.Units.SI.Temperature T_max = 800.0;
  parameter Real ratio = 1.25;
  parameter Modelica.Units.SI.Time duration = 10.0;
  final parameter Modelica.Units.SI.Volume V_left = 1 * R_g * T_i / p_i;
  parameter Modelica.Units.SI.Position s_left = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_left = 1.5 * R_g;
  parameter Modelica.Units.SI.AmountOfSubstance n_left = 1.0;
  final parameter Modelica.Units.SI.Volume V_middle = 2 * R_g * T_i / p_i;
  parameter Modelica.Units.SI.Position s_middle = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_middle = 2.5 * R_g;
  parameter Modelica.Units.SI.AmountOfSubstance n_middle = 2.0;
  final parameter Modelica.Units.SI.Volume V_right = 3 * R_g * T_i / p_i;
  parameter Modelica.Units.SI.Position s_right = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_right = 3.0 * R_g;
  parameter Modelica.Units.SI.AmountOfSubstance n_right = 3.0;
  final parameter Modelica.Units.SI.HeatFlowRate heater_rate = p_i / duration * (Cv_left / R_g * (ratio * V_left / ratio^(1 / (1 + R_g/Cv_left)) - V_left) + Cv_middle / R_g * (ratio * (V_left + V_middle + V_right - V_left / ratio^(1 / (1 + R_g/Cv_left)) - V_right / ratio^(1 / (1 + R_g/Cv_right))) - V_middle) + Cv_right / R_g * (ratio * V_right / ratio^(1 / (1 + R_g/Cv_right)) - V_right));

  PhysLab.Pack.IdealGasCylinder left(n=n_left, C_v=Cv_left, R=R_g, A=A_p, V_0=V_left, s_0=s_left, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true), p(start=p_i), V(start=V_left));
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow ins_left(Q_flow=0, alpha=0);
  PhysLab.Pack.IdealGasCylinder middle(n=n_middle, C_v=Cv_middle, R=R_g, A=A_p, V_0=V_middle, s_0=s_middle, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true), p(start=p_i), V(start=V_middle));
  PhysLab.Pack.IdealGasCylinder right(n=n_right, C_v=Cv_right, R=R_g, A=A_p, V_0=V_right, s_0=s_right, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true), p(start=p_i), V(start=V_right));
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow ins_right(Q_flow=0, alpha=0);
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow heater(Q_flow=heater_rate, alpha=0);
  Modelica.Mechanics.Translational.Components.Fixed housingLeft(s0=0);
  Modelica.Mechanics.Translational.Components.Fixed housingRight(s0=0);
equation
  connect(ins_left.port, left.heatPort);
  connect(left.flange_b, middle.flange_a);
  connect(middle.flange_b, right.flange_a);
  connect(ins_right.port, right.heatPort);
  connect(heater.port, middle.heatPort);
  connect(housingLeft.flange, left.flange_a);
  connect(housingRight.flange, right.flange_b);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md ThreeChambers_middle",
      assumptions={"Fixed end housings; each internal node is an unloaded massless divider", "Only middle receives heat; other gases are insulated", "Common-pressure branch near initial equilibrium"},
      params={Param(name="R_g", source="ThreeChambers_middle", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="ThreeChambers_middle", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="ThreeChambers_middle", value=300.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="ThreeChambers_middle", value=0.05, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="ThreeChambers_middle", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="ThreeChambers_middle", value=0.0001, unit="m3", kind="stipulated"),
        Param(name="V_max", source="ThreeChambers_middle", value=0.2, unit="m3", kind="stipulated"),
        Param(name="T_min", source="ThreeChambers_middle", value=200.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="ThreeChambers_middle", value=800.0, unit="K", kind="stipulated"),
        Param(name="ratio", source="ThreeChambers_middle", value=1.25, unit="1", kind="stipulated"),
        Param(name="duration", source="ThreeChambers_middle", value=10.0, unit="s", kind="stipulated"),
        Param(name="V_left", source="ThreeChambers_middle", expression="1 * R_g * T_i / p_i", unit="m3", kind="derived"),
        Param(name="s_left", source="ThreeChambers_middle", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_left", source="ThreeChambers_middle", expression="1.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_left", source="ThreeChambers_middle", value=1.0, unit="mol", kind="stipulated"),
        Param(name="V_middle", source="ThreeChambers_middle", expression="2 * R_g * T_i / p_i", unit="m3", kind="derived"),
        Param(name="s_middle", source="ThreeChambers_middle", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_middle", source="ThreeChambers_middle", expression="2.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_middle", source="ThreeChambers_middle", value=2.0, unit="mol", kind="stipulated"),
        Param(name="V_right", source="ThreeChambers_middle", expression="3 * R_g * T_i / p_i", unit="m3", kind="derived"),
        Param(name="s_right", source="ThreeChambers_middle", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_right", source="ThreeChambers_middle", expression="3.0 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_right", source="ThreeChambers_middle", value=3.0, unit="mol", kind="stipulated"),
        Param(name="heater_rate", source="ThreeChambers_middle", expression="p_i / duration * (Cv_left / R_g * (ratio * V_left / ratio^(1 / (1 + R_g/Cv_left)) - V_left) + Cv_middle / R_g * (ratio * (V_left + V_middle + V_right - V_left / ratio^(1 / (1 + R_g/Cv_left)) - V_right / ratio^(1 / (1 + R_g/Cv_right))) - V_middle) + Cv_right / R_g * (ratio * V_right / ratio^(1 / (1 + R_g/Cv_right)) - V_right))", unit="W", kind="derived")},
      observables={Observable(name="left_T", expr="left.T", unit="K"),
        Observable(name="left_p", expr="left.p", unit="Pa"),
        Observable(name="left_V", expr="left.V", unit="m3"),
        Observable(name="left_F", expr="left.F", unit="N"),
        Observable(name="middle_T", expr="middle.T", unit="K"),
        Observable(name="middle_p", expr="middle.p", unit="Pa"),
        Observable(name="middle_V", expr="middle.V", unit="m3"),
        Observable(name="middle_F", expr="middle.F", unit="N"),
        Observable(name="right_T", expr="right.T", unit="K"),
        Observable(name="right_p", expr="right.p", unit="Pa"),
        Observable(name="right_V", expr="right.V", unit="m3"),
        Observable(name="right_F", expr="right.F", unit="N"),
        Observable(name="divider_left", expr="left.flange_b.s", unit="m"),
        Observable(name="divider_middle", expr="middle.flange_b.s", unit="m")},
      graph=Graph(components={"left", "ins_left", "middle", "right", "ins_right", "heater", "housingLeft", "housingRight"},
        edges={{"ins_left.port", "left.heatPort"},
          {"left.flange_b", "middle.flange_a"},
          {"middle.flange_b", "right.flange_a"},
          {"ins_right.port", "right.heatPort"},
          {"heater.port", "middle.heatPort"},
          {"housingLeft.flange", "left.flange_a"},
          {"housingRight.flange", "right.flange_b"}})),
    experiment(StartTime=0, StopTime=10));
end ThreeChambers_middle;
