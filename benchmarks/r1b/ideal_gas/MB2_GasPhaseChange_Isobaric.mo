model MB2_GasPhaseChange_Isobaric
  parameter Modelica.Units.SI.MolarHeatCapacity R_g = 8.314;
  parameter Modelica.Units.SI.AbsolutePressure p_i = 200000.0;
  parameter Modelica.Units.SI.Temperature T_i = 373.15;
  parameter Modelica.Units.SI.Area A_p = 0.01;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  parameter Modelica.Units.SI.Volume V_min = 0.05;
  parameter Modelica.Units.SI.Volume V_max = 0.6;
  parameter Modelica.Units.SI.Temperature T_min = 250.0;
  parameter Modelica.Units.SI.Temperature T_max = 400.0;
  final parameter Modelica.Units.SI.Volume V_gas = 25 * R_g * T_i / p_i;
  parameter Modelica.Units.SI.Position s_gas = 0.0;
  parameter Modelica.Units.SI.MolarHeatCapacity Cv_gas = 20.0;
  parameter Modelica.Units.SI.AmountOfSubstance n_gas = 25.0;
  final parameter Modelica.Units.SI.Force load = -(p_i-p_amb)*A_p;
  parameter Modelica.Units.SI.Mass m_pcm = 0.1;
  parameter Modelica.Units.SI.SpecificEnergy L_pcm = 334000.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_s = 2100.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_l = 4200.0;
  parameter Modelica.Units.SI.Temperature T_m = 273.15;
  parameter Modelica.Units.SI.Energy H_i = 0.0;
  parameter Modelica.Units.SI.ThermalConductance G = 4.0;

  PhysLab.Pack.IdealGasCylinder gas(n=n_gas, C_v=Cv_gas, R=R_g, A=A_p, V_0=V_gas, s_0=s_gas, e=1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true));
  Modelica.Mechanics.Translational.Components.Fixed housing(s0=0);
  Modelica.Mechanics.Translational.Sources.ConstantForce pistonLoad(f_constant=load, useSupport=false);
  PhysLab.Pack.PhaseChangeBody pcm(m=m_pcm, L=L_pcm, c_s=c_s, c_l=c_l, T_m=T_m, T_min=T_min, T_max=T_max, H(start=H_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor film(G=G);
equation
  connect(housing.flange, gas.flange_a);
  connect(pistonLoad.flange, gas.flange_b);
  connect(gas.heatPort, film.port_a);
  connect(film.port_b, pcm.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md MB2_GasPhaseChange_Isobaric",
      assumptions={"Finite thermal link to phase store initially at solid-side melting threshold", "Quasistatic constant load"},
      params={Param(name="R_g", source="MB2_GasPhaseChange_Isobaric", value=8.314, unit="J/(mol.K)", kind="stipulated"),
        Param(name="p_i", source="MB2_GasPhaseChange_Isobaric", value=200000.0, unit="Pa", kind="stipulated"),
        Param(name="T_i", source="MB2_GasPhaseChange_Isobaric", value=373.15, unit="K", kind="stipulated"),
        Param(name="A_p", source="MB2_GasPhaseChange_Isobaric", value=0.01, unit="m2", kind="stipulated"),
        Param(name="p_amb", source="MB2_GasPhaseChange_Isobaric", value=100000.0, unit="Pa", kind="stipulated"),
        Param(name="V_min", source="MB2_GasPhaseChange_Isobaric", value=0.05, unit="m3", kind="stipulated"),
        Param(name="V_max", source="MB2_GasPhaseChange_Isobaric", value=0.6, unit="m3", kind="stipulated"),
        Param(name="T_min", source="MB2_GasPhaseChange_Isobaric", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_max", source="MB2_GasPhaseChange_Isobaric", value=400.0, unit="K", kind="stipulated"),
        Param(name="V_gas", source="MB2_GasPhaseChange_Isobaric", expression="25 * R_g * T_i / p_i", unit="m3", kind="derived"),
        Param(name="s_gas", source="MB2_GasPhaseChange_Isobaric", value=0.0, unit="m", kind="stipulated"),
        Param(name="Cv_gas", source="MB2_GasPhaseChange_Isobaric", value=20.0, unit="J/(mol.K)", kind="stipulated"),
        Param(name="n_gas", source="MB2_GasPhaseChange_Isobaric", value=25.0, unit="mol", kind="stipulated"),
        Param(name="load", source="MB2_GasPhaseChange_Isobaric", expression="-(p_i-p_amb)*A_p", unit="N", kind="derived"),
        Param(name="m_pcm", source="MB2_GasPhaseChange_Isobaric", value=0.1, unit="kg", kind="stipulated"),
        Param(name="L_pcm", source="MB2_GasPhaseChange_Isobaric", value=334000.0, unit="J/kg", kind="stipulated"),
        Param(name="c_s", source="MB2_GasPhaseChange_Isobaric", value=2100.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="c_l", source="MB2_GasPhaseChange_Isobaric", value=4200.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="T_m", source="MB2_GasPhaseChange_Isobaric", value=273.15, unit="K", kind="stipulated"),
        Param(name="H_i", source="MB2_GasPhaseChange_Isobaric", value=0.0, unit="J", kind="stipulated"),
        Param(name="G", source="MB2_GasPhaseChange_Isobaric", value=4.0, unit="W/K", kind="stipulated")},
      observables={Observable(name="gas_T", expr="gas.T", unit="K"),
        Observable(name="gas_p", expr="gas.p", unit="Pa"),
        Observable(name="gas_V", expr="gas.V", unit="m3"),
        Observable(name="gas_F", expr="gas.F", unit="N"),
        Observable(name="phase_enthalpy", expr="pcm.H", unit="J"),
        Observable(name="phase_temperature", expr="pcm.T", unit="K")},
      graph=Graph(components={"gas", "housing", "pistonLoad", "pcm", "film"},
        edges={{"housing.flange", "gas.flange_a"},
          {"pistonLoad.flange", "gas.flange_b"},
          {"gas.heatPort", "film.port_a"},
          {"film.port_b", "pcm.port"}})),
    experiment(StartTime=0, StopTime=700));
end MB2_GasPhaseChange_Isobaric;
