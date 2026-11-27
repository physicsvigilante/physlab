model Gas_FiniteWallForced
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
  parameter Modelica.Units.SI.Position b_amp = 0.0001;
  final parameter Modelica.Units.SI.Frequency f_drive = 1 / (2 * Modelica.Constants.pi);
  parameter Modelica.Units.SI.Volume V_gas = 0.001;
  parameter Modelica.Units.SI.Position s_gas = 0.05;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_gas = R_g * (cp_air / R_air - 1);
  final parameter Modelica.Units.SI.AmountOfSubstance n_gas = p_i * V_gas / (R_g * T_i);
  parameter Modelica.Units.SI.ThermalConductance G_gw = 1.0;
  parameter Modelica.Units.SI.HeatCapacity C_w = 2.0;
  parameter Modelica.Units.SI.ThermalConductance G_a = 0.8;

  PhysLab.Pack.IdealGasCylinder gas(n=n_gas, C_v=Cv_gas, R=R_g, A=A_p, V_0=V_gas, s_0=s_gas, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true));
  Modelica.Mechanics.Translational.Components.Fixed housing(s0=0);
  Modelica.Mechanics.Translational.Sources.Position piston(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Sine pistonRef(amplitude=b_amp, f=f_drive, phase=0, offset=s_gas, startTime=0, continuous=false);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor wall(C=C_w, T(start=T_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor film(G=G_gw);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature room(T=T_i);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor roomFilm(G=G_a);
equation
  connect(housing.flange, gas.flange_a);
  connect(pistonRef.y, piston.s_ref);
  connect(piston.flange, gas.flange_b);
  connect(gas.heatPort, film.port_a);
  connect(film.port_b, wall.port);
  connect(wall.port, roomFilm.port_a);
  connect(roomFilm.port_b, room.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md Gas_FiniteWallForced",
      assumptions={"Closed SimpleAir-equivalent charge; fixed housing and prescribed B2 stroke", "Finite wall and room film"},
      params={Param(name="R_g", source="Gas_FiniteWallForced", value=8.31446261815324, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="Gas_FiniteWallForced", value=120000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="Gas_FiniteWallForced", value=320.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="Gas_FiniteWallForced", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="Gas_FiniteWallForced", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="Gas_FiniteWallForced", value=0.0008, unit="m3", kind="stipulated"),
        Param(name="V_max", source="Gas_FiniteWallForced", value=0.0012, unit="m3", kind="stipulated"),
        Param(name="T_min", source="Gas_FiniteWallForced", value=273.15, unit="K", kind="stipulated"),
        Param(name="T_max", source="Gas_FiniteWallForced", value=373.15, unit="K", kind="stipulated"),
        Param(name="R_air", source="Gas_FiniteWallForced", value=287.0509010514002, unit="J/(kg.K)", kind="stipulated"),
        Param(name="cp_air", source="Gas_FiniteWallForced", value=1005.45, unit="J/(kg.K)", kind="stipulated"),
        Param(name="b_amp", source="Gas_FiniteWallForced", value=0.0001, unit="m", kind="stipulated"),
        Param(name="f_drive", source="Gas_FiniteWallForced", expression="1 / (2 * Modelica.Constants.pi)", unit="Hz", kind="derived"),
        Param(name="V_gas", source="Gas_FiniteWallForced", value=0.001, unit="m3", kind="stipulated"),
        Param(name="s_gas", source="Gas_FiniteWallForced", value=0.05, unit="m", kind="stipulated"),
        Param(name="Cv_gas", source="Gas_FiniteWallForced", expression="R_g * (cp_air / R_air - 1)", unit="J/(mol.K)", kind="derived"),
        Param(name="n_gas", source="Gas_FiniteWallForced", expression="p_i * V_gas / (R_g * T_i)", unit="mol", kind="derived"),
        Param(name="G_gw", source="Gas_FiniteWallForced", value=1.0, unit="W/K", kind="stipulated"),
        Param(name="C_w", source="Gas_FiniteWallForced", value=2.0, unit="J/K", kind="stipulated"),
        Param(name="G_a", source="Gas_FiniteWallForced", value=0.8, unit="W/K", kind="stipulated")},
      observables={Observable(name="gas_T", expr="gas.T", unit="K"),
        Observable(name="gas_p", expr="gas.p", unit="Pa"),
        Observable(name="gas_V", expr="gas.V", unit="m3"),
        Observable(name="gas_F", expr="gas.F", unit="N"),
        Observable(name="wall_T", expr="wall.T", unit="K")},
      graph=Graph(components={"gas", "housing", "piston", "pistonRef", "wall", "film", "room", "roomFilm"},
        edges={{"housing.flange", "gas.flange_a"},
          {"pistonRef.y", "piston.s_ref"},
          {"piston.flange", "gas.flange_b"},
          {"gas.heatPort", "film.port_a"},
          {"film.port_b", "wall.port"},
          {"wall.port", "roomFilm.port_a"},
          {"roomFilm.port_b", "room.port"}})),
    experiment(StartTime=0, StopTime=50.26548245743669));
end Gas_FiniteWallForced;
