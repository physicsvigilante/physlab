model P3_ThresholdApproach
  parameter Modelica.Units.SI.Mass m_pcm = 0.1;
  parameter Modelica.Units.SI.SpecificEnthalpy L_f = 334000.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_sol = 2100.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_liq = 4200.0;
  parameter Modelica.Units.SI.Temperature T_melt = 273.15;
  parameter Modelica.Units.SI.Temperature T_lo = 250.0;
  parameter Modelica.Units.SI.Temperature T_hi = 380.0;
  parameter Modelica.Units.SI.Energy H_i = -210.0;
  parameter Modelica.Units.SI.ThermalConductance G_link = 2.0;

  PhysLab.Pack.PhaseChangeBody pcm(m=m_pcm, L=L_f, c_s=c_sol, c_l=c_liq,
    T_m=T_melt, T_min=T_lo, T_max=T_hi, H(start=H_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor link(G=G_link);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature bath(T=T_melt);
equation
  connect(pcm.port, link.port_a);
  connect(link.port_b, bath.port);
  annotation(
    __multiphysics(source="docs/r0/development-plan.md P-10 threshold-equilibrium chatter test",
      assumptions={"Fixed-mass store; reservoir bath held at the transition temperature; finite link"},
      instances={Instance(name="bath", tags={"reservoir"})},
      params={Param(name="m_pcm", source="2.1", value=0.1, unit="kg", kind="stipulated"),
        Param(name="L_f", source="2.1", value=334000.0, unit="J/kg", kind="stipulated"),
        Param(name="c_sol", source="2.1", value=2100.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="c_liq", source="2.1", value=4200.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="T_melt", source="2.1", value=273.15, unit="K", kind="stipulated"),
        Param(name="T_lo", source="2.1", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_hi", source="2.1", value=380.0, unit="K", kind="stipulated"),
        Param(name="H_i", source="P-10", value=-210.0, unit="J", kind="stipulated"),
        Param(name="G_link", source="P-10", value=2.0, unit="W/K", kind="stipulated")},
      observables={Observable(name="enthalpy", expr="pcm.H", unit="J"),
        Observable(name="temperature", expr="pcm.T", unit="K"),
        Observable(name="liquid_fraction", expr="pcm.f_liq", unit="1"),
        Observable(name="heat_rate", expr="pcm.port.Q_flow", unit="W")},
      graph=Graph(components={"pcm", "link", "bath"},
        edges={{"pcm.port", "link.port_a"},
          {"link.port_b", "bath.port"}})),
    experiment(StartTime=0, StopTime=600));
end P3_ThresholdApproach;
