model MovingHousing
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
  parameter Modelica.Units.SI.Temperature T_i = 320.0;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0001;
  parameter Modelica.Units.SI.Volume V_max = 0.2;
  parameter Modelica.Units.SI.Temperature T_min = 250.0;
  parameter Modelica.Units.SI.Temperature T_max = 400.0;
  parameter Modelica.Units.SI.Velocity b = 0.003;
  parameter Modelica.Units.SI.Velocity v = 0.001;
  parameter Modelica.Units.SI.Time duration = 10.0;
  parameter Modelica.Units.SI.Volume V_gas = 0.001;
  parameter Modelica.Units.SI.Position s_gas = 0.05;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_gas = 2.5 * R_g;
  final parameter Modelica.Units.SI.AmountOfSubstance n_gas = p_i * V_gas / (R_g * T_i);

  PhysLab.Pack.IdealGasCylinder gas(n=n_gas, C_v=Cv_gas, R=R_g, A=A_p, V_0=V_gas, s_0=s_gas, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max);
  Modelica.Mechanics.Translational.Sources.Position housing(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Ramp housingRef(height=b*duration, duration=duration, offset=0, startTime=0);
  Modelica.Mechanics.Translational.Sources.Position piston(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Ramp pistonRef(height=(b+v)*duration, duration=duration, offset=s_gas, startTime=0);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature bath(T=T_i);
equation
  connect(housingRef.y, housing.s_ref);
  connect(housing.flange, gas.flange_a);
  connect(pistonRef.y, piston.s_ref);
  connect(piston.flange, gas.flange_b);
  connect(bath.port, gas.heatPort);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md MovingHousing",
      assumptions={"Housing and piston have independent prescribed absolute coordinates", "Gas is clamped at 320 K"},
      params={Param(name="R_g", source="MovingHousing", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="MovingHousing", value=120000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="MovingHousing", value=320.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="MovingHousing", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="MovingHousing", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="MovingHousing", value=0.0001, unit="m3", kind="stipulated"),
        Param(name="V_max", source="MovingHousing", value=0.2, unit="m3", kind="stipulated"),
        Param(name="T_min", source="MovingHousing", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="MovingHousing", value=400.0, unit="K", kind="stipulated"),
        Param(name="b", source="MovingHousing", value=0.003, unit="m/s", kind="stipulated"),
        Param(name="v", source="MovingHousing", value=0.001, unit="m/s", kind="stipulated"),
        Param(name="duration", source="MovingHousing", value=10.0, unit="s", kind="stipulated"),
        Param(name="V_gas", source="MovingHousing", value=0.001, unit="m3", kind="stipulated"),
        Param(name="s_gas", source="MovingHousing", value=0.05, unit="m", kind="stipulated"),
        Param(name="Cv_gas", source="MovingHousing", expression="2.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_gas", source="MovingHousing", expression="p_i * V_gas / (R_g * T_i)", unit="mol", kind="derived")},
      observables={Observable(name="gas_T", expr="gas.T", unit="K"),
        Observable(name="gas_p", expr="gas.p", unit="Pa"),
        Observable(name="gas_V", expr="gas.V", unit="m3"),
        Observable(name="gas_F", expr="gas.F", unit="N")},
      graph=Graph(components={"gas", "housing", "housingRef", "piston", "pistonRef", "bath"},
        edges={{"housingRef.y", "housing.s_ref"},
          {"housing.flange", "gas.flange_a"},
          {"pistonRef.y", "piston.s_ref"},
          {"piston.flange", "gas.flange_b"},
          {"bath.port", "gas.heatPort"}})),
    experiment(StartTime=0, StopTime=5));
end MovingHousing;
