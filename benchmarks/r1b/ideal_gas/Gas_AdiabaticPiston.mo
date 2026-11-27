model Gas_AdiabaticPiston
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.31446261815324;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
  parameter Modelica.Units.SI.Temperature T_i = 320.0;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0008;
  parameter Modelica.Units.SI.Volume V_max = 0.0012;
  parameter Modelica.Units.SI.Temperature T_min = 273.15;
  parameter Modelica.Units.SI.Temperature T_max = 373.15;
  parameter Modelica.Units.SI.SpecificHeatCapacity R_air = 287.0509010514002;
  parameter Modelica.Units.SI.SpecificHeatCapacity cp_air = 1005.45;
  parameter Modelica.Units.SI.Position b_amp = 0.005;
  final parameter Modelica.Units.SI.Frequency f_drive = 1 / (2 * Modelica.Constants.pi);
  parameter Modelica.Units.SI.Volume V_gas = 0.001;
  parameter Modelica.Units.SI.Position s_gas = 0.05;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_gas = R_g * (cp_air / R_air - 1);
  final parameter Modelica.Units.SI.AmountOfSubstance n_gas = p_i * V_gas / (R_g * T_i);

  PhysLab.Pack.IdealGasCylinder gas(n=n_gas, C_v=Cv_gas, R=R_g, A=A_p, V_0=V_gas, s_0=s_gas, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true));
  Modelica.Mechanics.Translational.Components.Fixed housing(s0=0);
  Modelica.Mechanics.Translational.Sources.Position piston(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Sine pistonRef(amplitude=b_amp, f=f_drive, phase=0, offset=s_gas, startTime=0, continuous=false);
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow insulation(Q_flow=0, alpha=0);
equation
  connect(housing.flange, gas.flange_a);
  connect(pistonRef.y, piston.s_ref);
  connect(piston.flange, gas.flange_b);
  connect(insulation.port, gas.heatPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md Gas_AdiabaticPiston",
      assumptions={"Closed SimpleAir-equivalent charge; fixed housing and prescribed B2 stroke", "Explicit adiabatic closure"},
      params={Param(name="R_g", source="Gas_AdiabaticPiston", value=8.31446261815324, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="Gas_AdiabaticPiston", value=120000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="Gas_AdiabaticPiston", value=320.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="Gas_AdiabaticPiston", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="Gas_AdiabaticPiston", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="Gas_AdiabaticPiston", value=0.0008, unit="m3", kind="stipulated"),
        Param(name="V_max", source="Gas_AdiabaticPiston", value=0.0012, unit="m3", kind="stipulated"),
        Param(name="T_min", source="Gas_AdiabaticPiston", value=273.15, unit="K", kind="stipulated"),
        Param(name="T_max", source="Gas_AdiabaticPiston", value=373.15, unit="K", kind="stipulated"),
        Param(name="R_air", source="Gas_AdiabaticPiston", value=287.0509010514002, unit="J/(kg.K)", kind="stipulated"),
        Param(name="cp_air", source="Gas_AdiabaticPiston", value=1005.45, unit="J/(kg.K)", kind="stipulated"),
        Param(name="b_amp", source="Gas_AdiabaticPiston", value=0.005, unit="m", kind="stipulated"),
        Param(name="f_drive", source="Gas_AdiabaticPiston", expression="1 / (2 * Modelica.Constants.pi)", unit="Hz", kind="derived"),
        Param(name="V_gas", source="Gas_AdiabaticPiston", value=0.001, unit="m3", kind="stipulated"),
        Param(name="s_gas", source="Gas_AdiabaticPiston", value=0.05, unit="m", kind="stipulated"),
        Param(name="Cv_gas", source="Gas_AdiabaticPiston", expression="R_g * (cp_air / R_air - 1)", unit="J/(mol.K)", kind="derived"),
        Param(name="n_gas", source="Gas_AdiabaticPiston", expression="p_i * V_gas / (R_g * T_i)", unit="mol", kind="derived")},
      observables={Observable(name="gas_T", expr="gas.T", unit="K"),
        Observable(name="gas_p", expr="gas.p", unit="Pa"),
        Observable(name="gas_V", expr="gas.V", unit="m3"),
        Observable(name="gas_F", expr="gas.F", unit="N")},
      graph=Graph(components={"gas", "housing", "piston", "pistonRef", "insulation"},
        edges={{"housing.flange", "gas.flange_a"},
          {"pistonRef.y", "piston.s_ref"},
          {"piston.flange", "gas.flange_b"},
          {"insulation.port", "gas.heatPort"}})),
    experiment(StartTime=0, StopTime=12.566370614359172));
end Gas_AdiabaticPiston;
