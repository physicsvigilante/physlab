model I425_MasslessDivider
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 100000.0;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Area A_p = 0.05;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0001;
  parameter Modelica.Units.SI.Volume V_max = 0.2;
  parameter Modelica.Units.SI.Temperature T_min = 200.0;
  parameter Modelica.Units.SI.Temperature T_max = 20000.0;
  parameter Real ratio = 32.0;
  parameter Modelica.Units.SI.Time duration = 1.0;
  final parameter Modelica.Units.SI.Volume V_left = 1 * R_g * T_i / p_i;
  parameter Modelica.Units.SI.Position s_left = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_left = 2.5 * R_g;
  parameter Modelica.Units.SI.AmountOfSubstance n_left = 1.0;
  final parameter Modelica.Units.SI.Volume V_right = 1 * R_g * T_i / p_i;
  parameter Modelica.Units.SI.Position s_right = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_right = 1.5 * R_g;
  parameter Modelica.Units.SI.AmountOfSubstance n_right = 1.0;
  final parameter Modelica.Units.SI.HeatFlowRate heater_rate = p_i / duration * (Cv_left / R_g * (ratio * (V_left + V_right - V_right / ratio^(1 / (1 + R_g/Cv_right))) - V_left) + Cv_right / R_g * (ratio * V_right / ratio^(1 / (1 + R_g/Cv_right)) - V_right));

  PhysLab.Pack.IdealGasCylinder left(n=n_left, C_v=Cv_left, R=R_g, A=A_p, V_0=V_left, s_0=s_left, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true), p(start=p_i), V(start=V_left));
  PhysLab.Pack.IdealGasCylinder right(n=n_right, C_v=Cv_right, R=R_g, A=A_p, V_0=V_right, s_0=s_right, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true), p(start=p_i), V(start=V_right));
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow ins_right(Q_flow=0, alpha=0);
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow heater(Q_flow=heater_rate, alpha=0);
  Modelica.Mechanics.Translational.Components.Fixed housingLeft(s0=0);
  Modelica.Mechanics.Translational.Components.Fixed housingRight(s0=0);
equation
  connect(left.flange_b, right.flange_a);
  connect(ins_right.port, right.heatPort);
  connect(heater.port, left.heatPort);
  connect(housingLeft.flange, left.flange_a);
  connect(housingRight.flange, right.flange_b);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md I425_MasslessDivider",
      assumptions={"Fixed end housings; each internal node is an unloaded massless divider", "Only left receives heat; other gases are insulated", "Formal constant-caloric extrapolation in the textbook two-chamber endpoint"},
      params={Param(name="R_g", source="I425_MasslessDivider", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="I425_MasslessDivider", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="I425_MasslessDivider", value=300.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="I425_MasslessDivider", value=0.05, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="I425_MasslessDivider", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="I425_MasslessDivider", value=0.0001, unit="m3", kind="stipulated"),
        Param(name="V_max", source="I425_MasslessDivider", value=0.2, unit="m3", kind="stipulated"),
        Param(name="T_min", source="I425_MasslessDivider", value=200.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="I425_MasslessDivider", value=20000.0, unit="K", kind="stipulated"),
        Param(name="ratio", source="I425_MasslessDivider", value=32.0, unit="1", kind="stipulated"),
        Param(name="duration", source="I425_MasslessDivider", value=1.0, unit="s", kind="stipulated"),
        Param(name="V_left", source="I425_MasslessDivider", expression="1 * R_g * T_i / p_i", unit="m3", kind="derived"),
        Param(name="s_left", source="I425_MasslessDivider", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_left", source="I425_MasslessDivider", expression="2.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_left", source="I425_MasslessDivider", value=1.0, unit="mol", kind="stipulated"),
        Param(name="V_right", source="I425_MasslessDivider", expression="1 * R_g * T_i / p_i", unit="m3", kind="derived"),
        Param(name="s_right", source="I425_MasslessDivider", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_right", source="I425_MasslessDivider", expression="1.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_right", source="I425_MasslessDivider", value=1.0, unit="mol", kind="stipulated"),
        Param(name="heater_rate", source="I425_MasslessDivider", expression="p_i / duration * (Cv_left / R_g * (ratio * (V_left + V_right - V_right / ratio^(1 / (1 + R_g/Cv_right))) - V_left) + Cv_right / R_g * (ratio * V_right / ratio^(1 / (1 + R_g/Cv_right)) - V_right))", unit="W", kind="derived")},
      observables={Observable(name="left_T", expr="left.T", unit="K"),
        Observable(name="left_p", expr="left.p", unit="Pa"),
        Observable(name="left_V", expr="left.V", unit="m3"),
        Observable(name="left_F", expr="left.F", unit="N"),
        Observable(name="right_T", expr="right.T", unit="K"),
        Observable(name="right_p", expr="right.p", unit="Pa"),
        Observable(name="right_V", expr="right.V", unit="m3"),
        Observable(name="right_F", expr="right.F", unit="N"),
        Observable(name="divider_left", expr="left.flange_b.s", unit="m")},
      graph=Graph(components={"left", "right", "ins_right", "heater", "housingLeft", "housingRight"},
        edges={{"left.flange_b", "right.flange_a"},
          {"ins_right.port", "right.heatPort"},
          {"heater.port", "left.heatPort"},
          {"housingLeft.flange", "left.flange_a"},
          {"housingRight.flange", "right.flange_b"}})),
    experiment(StartTime=0, StopTime=1));
end I425_MasslessDivider;
