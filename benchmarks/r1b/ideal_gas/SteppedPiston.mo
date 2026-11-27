model SteppedPiston
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0005;
  parameter Modelica.Units.SI.Volume V_max = 0.0012;
  parameter Modelica.Units.SI.Temperature T_min = 280.0;
  parameter Modelica.Units.SI.Temperature T_max = 360.0;
  parameter Modelica.Units.SI.Area A_right = 0.006;
  parameter Modelica.Units.SI.Position amp = 0.0025;
  parameter Modelica.Units.SI.Frequency f_drive = 0.1;
  parameter Modelica.Units.SI.Volume V_left = 0.001;
  parameter Modelica.Units.SI.Position s_left = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_left = 2.5 * R_g;
  final parameter Modelica.Units.SI.AmountOfSubstance n_left = p_i * V_left / (R_g * T_i);
  parameter Modelica.Units.SI.Volume V_right = 0.0008;
  parameter Modelica.Units.SI.Position s_right = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_right = 2.5 * R_g;
  final parameter Modelica.Units.SI.AmountOfSubstance n_right = p_i * V_right / (R_g * T_i);

  PhysLab.Pack.IdealGasCylinder left(n=n_left, C_v=Cv_left, R=R_g, A=A_p, V_0=V_left, s_0=s_left, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max);
  PhysLab.Pack.IdealGasCylinder right(n=n_right, C_v=Cv_right, R=R_g, A=A_right, V_0=V_right, s_0=s_right, e=-1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max);
  Modelica.Mechanics.Translational.Components.Fixed housing(s0=0);
  Modelica.Mechanics.Translational.Sources.Position piston(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Sine pistonRef(amplitude=amp, f=f_drive, phase=-Modelica.Constants.pi/2, offset=amp, startTime=0, continuous=false);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature bath(T=T_i);
equation
  connect(housing.flange, left.flange_a);
  connect(housing.flange, right.flange_a);
  connect(pistonRef.y, piston.s_ref);
  connect(piston.flange, left.flange_b);
  connect(left.flange_b, right.flange_b);
  connect(bath.port, left.heatPort);
  connect(bath.port, right.heatPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md SteppedPiston",
      assumptions={"Both outer housings fixed and both gases isothermal", "Common absolute datum includes the exposed annulus through the signed swept areas"},
      params={Param(name="R_g", source="SteppedPiston", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="SteppedPiston", value=120000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="SteppedPiston", value=300.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="SteppedPiston", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="SteppedPiston", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="SteppedPiston", value=0.0005, unit="m3", kind="stipulated"),
        Param(name="V_max", source="SteppedPiston", value=0.0012, unit="m3", kind="stipulated"),
        Param(name="T_min", source="SteppedPiston", value=280.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="SteppedPiston", value=360.0, unit="K", kind="stipulated"),
        Param(name="A_right", source="SteppedPiston", value=0.006, unit="m2", kind="stipulated"),
        Param(name="amp", source="SteppedPiston", value=0.0025, unit="m", kind="stipulated"),
        Param(name="f_drive", source="SteppedPiston", value=0.1, unit="Hz", kind="stipulated"),
        Param(name="V_left", source="SteppedPiston", value=0.001, unit="m3", kind="stipulated"),
        Param(name="s_left", source="SteppedPiston", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_left", source="SteppedPiston", expression="2.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_left", source="SteppedPiston", expression="p_i * V_left / (R_g * T_i)", unit="mol", kind="derived"),
        Param(name="V_right", source="SteppedPiston", value=0.0008, unit="m3", kind="stipulated"),
        Param(name="s_right", source="SteppedPiston", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_right", source="SteppedPiston", expression="2.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_right", source="SteppedPiston", expression="p_i * V_right / (R_g * T_i)", unit="mol", kind="derived")},
      observables={Observable(name="left_T", expr="left.T", unit="K"),
        Observable(name="left_p", expr="left.p", unit="Pa"),
        Observable(name="left_V", expr="left.V", unit="m3"),
        Observable(name="left_F", expr="left.F", unit="N"),
        Observable(name="right_T", expr="right.T", unit="K"),
        Observable(name="right_p", expr="right.p", unit="Pa"),
        Observable(name="right_V", expr="right.V", unit="m3"),
        Observable(name="right_F", expr="right.F", unit="N")},
      graph=Graph(components={"left", "right", "housing", "piston", "pistonRef", "bath"},
        edges={{"housing.flange", "left.flange_a"},
          {"housing.flange", "right.flange_a"},
          {"pistonRef.y", "piston.s_ref"},
          {"piston.flange", "left.flange_b"},
          {"left.flange_b", "right.flange_b"},
          {"bath.port", "left.heatPort"},
          {"bath.port", "right.heatPort"}})),
    experiment(StartTime=0, StopTime=10));
end SteppedPiston;
