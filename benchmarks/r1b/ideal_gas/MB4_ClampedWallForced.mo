model MB4_ClampedWallForced
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 100000.0;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.0001;
  parameter Modelica.Units.SI.Volume V_max = 0.2;
  parameter Modelica.Units.SI.Temperature T_min = 250.0;
  parameter Modelica.Units.SI.Temperature T_max = 400.0;
  parameter Modelica.Units.SI.Volume V_gas = 0.001;
  parameter Modelica.Units.SI.Position s_gas = 0.0;
  final parameter Modelica.Units.SI.MolarHeatCapacity Cv_gas = 2.5 * R_g;
  final parameter Modelica.Units.SI.AmountOfSubstance n_gas = p_i * V_gas / (R_g * T_i);
  parameter Modelica.Units.SI.Density rho = 1000.0;
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Modelica.Units.SI.Length L_column = 2.0;
  final parameter Modelica.Units.SI.Mass m_eff = rho * L_column * A_p;
  final parameter Modelica.Units.SI.TranslationalSpringConstant k_eff = 2 * rho * g_acc * A_p;
  parameter Modelica.Units.SI.Volume y_amp = 1e-06;
  final parameter Modelica.Units.SI.Position positionStart = y_amp / A_p;
  parameter Modelica.Units.SI.Frequency f_drive = 0.162;
  parameter Modelica.Units.SI.ThermalConductance G_gw = 1.0;

  PhysLab.Pack.IdealGasCylinder gas(n=n_gas, C_v=Cv_gas, R=R_g, A=A_p, V_0=V_gas, s_0=s_gas, e=-1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true));
  Modelica.Mechanics.Translational.Components.Fixed housing(s0=0);
  Modelica.Mechanics.Translational.Components.Spring headSpring(c=k_eff, s_rel0=0);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature room(T=T_i);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor film(G=G_gw);
  Modelica.Mechanics.Translational.Sources.Position piston(exact=true, useSupport=false);
  Modelica.Blocks.Sources.Sine pistonRef(amplitude=positionStart, f=f_drive, phase=0, offset=s_gas, startTime=0, continuous=false);
equation
  connect(housing.flange, gas.flange_a);
  connect(housing.flange, headSpring.flange_a);
  connect(gas.heatPort, film.port_a);
  connect(film.port_b, room.port);
  connect(pistonRef.y, piston.s_ref);
  connect(piston.flange, gas.flange_b);
  connect(gas.flange_b, headSpring.flange_b);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md MB4_ClampedWallForced",
      assumptions={"Equal-area liquid columns reduced to native translational mass and hydrostatic spring", "Admitted small oscillations; sealed gas contributes dynamic stiffness through its actual energy equation", "Prescribed stroke identifies dynamic stiffness with clamped wall"},
      params={Param(name="R_g", source="MB4_ClampedWallForced", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="MB4_ClampedWallForced", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="MB4_ClampedWallForced", value=300.0, unit="K", kind="stipulated"),
        Param(name="A_p", source="MB4_ClampedWallForced", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="MB4_ClampedWallForced", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="MB4_ClampedWallForced", value=0.0001, unit="m3", kind="stipulated"),
        Param(name="V_max", source="MB4_ClampedWallForced", value=0.2, unit="m3", kind="stipulated"),
        Param(name="T_min", source="MB4_ClampedWallForced", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="MB4_ClampedWallForced", value=400.0, unit="K", kind="stipulated"),
        Param(name="V_gas", source="MB4_ClampedWallForced", value=0.001, unit="m3", kind="stipulated"),
        Param(name="s_gas", source="MB4_ClampedWallForced", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_gas", source="MB4_ClampedWallForced", expression="2.5 * R_g", unit="J/(mol.K)", kind="derived"),
        Param(name="n_gas", source="MB4_ClampedWallForced", expression="p_i * V_gas / (R_g * T_i)", unit="mol", kind="derived"),
        Param(name="rho", source="MB4_ClampedWallForced", value=1000.0, unit="kg/m3", kind="stipulated"),
        Param(name="g_acc", source="MB4_ClampedWallForced", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="L_column", source="MB4_ClampedWallForced", value=2.0, unit="m", kind="stipulated"),
        Param(name="m_eff", source="MB4_ClampedWallForced", expression="rho * L_column * A_p", unit="kg", kind="derived"),
        Param(name="k_eff", source="MB4_ClampedWallForced", expression="2 * rho * g_acc * A_p", unit="N/m", kind="derived"),
        Param(name="y_amp", source="MB4_ClampedWallForced", value=1e-06, unit="m3", kind="stipulated"),
        Param(name="positionStart", source="MB4_ClampedWallForced", expression="y_amp / A_p", unit="m", kind="derived"),
        Param(name="f_drive", source="MB4_ClampedWallForced", value=0.162, unit="Hz", kind="stipulated"),
        Param(name="G_gw", source="MB4_ClampedWallForced", value=1.0, unit="W/K", kind="stipulated")},
      observables={Observable(name="gas_T", expr="gas.T", unit="K"),
        Observable(name="gas_p", expr="gas.p", unit="Pa"),
        Observable(name="gas_V", expr="gas.V", unit="m3"),
        Observable(name="gas_F", expr="gas.F", unit="N"),
        Observable(name="drive_force", expr="piston.flange.f", unit="N")},
      graph=Graph(components={"gas", "housing", "headSpring", "room", "film", "piston", "pistonRef"},
        edges={{"housing.flange", "gas.flange_a"},
          {"housing.flange", "headSpring.flange_a"},
          {"gas.heatPort", "film.port_a"},
          {"film.port_b", "room.port"},
          {"pistonRef.y", "piston.s_ref"},
          {"piston.flange", "gas.flange_b"},
          {"gas.flange_b", "headSpring.flange_b"}})),
    experiment(StartTime=0, StopTime=40));
end MB4_ClampedWallForced;
