model P2_TwoStoreLinks
  parameter Modelica.Units.SI.Mass m_pcm = 0.1;
  parameter Modelica.Units.SI.SpecificEnthalpy L_f = 334000.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_sol = 2100.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_liq = 4200.0;
  parameter Modelica.Units.SI.Temperature T_melt = 273.15;
  parameter Modelica.Units.SI.Temperature T_lo = 250.0;
  parameter Modelica.Units.SI.Temperature T_hi = 380.0;
  parameter Modelica.Units.SI.Energy H_1i = 16700.0;
  parameter Modelica.Units.SI.Energy H_2i = 11133.333333333334;
  parameter Modelica.Units.SI.Temperature T_hot = 303.15;
  parameter Modelica.Units.SI.Temperature T_cold = 263.15;
  parameter Modelica.Units.SI.ThermalConductance G_h = 4.0;
  parameter Modelica.Units.SI.ThermalConductance G_c = 2.0;
  parameter Modelica.Units.SI.ThermalConductance G_12 = 3.0;

  PhysLab.Pack.PhaseChangeBody pcm1(m=m_pcm, L=L_f, c_s=c_sol, c_l=c_liq,
    T_m=T_melt, T_min=T_lo, T_max=T_hi, H(start=H_1i, fixed=true));
  PhysLab.Pack.PhaseChangeBody pcm2(m=m_pcm, L=L_f, c_s=c_sol, c_l=c_liq,
    T_m=T_melt, T_min=T_lo, T_max=T_hi, H(start=H_2i, fixed=true));
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature hot(T=T_hot);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature cold(T=T_cold);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor link_h(G=G_h);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor link_c(G=G_c);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor link_12(G=G_12);
equation
  connect(hot.port, link_h.port_a);
  connect(link_h.port_b, pcm1.port);
  connect(pcm1.port, link_c.port_a);
  connect(link_c.port_b, cold.port);
  connect(pcm1.port, link_12.port_a);
  connect(link_12.port_b, pcm2.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md 2.1 topology 2",
      assumptions={"Two identical fixed-mass stores; reservoir hot; reservoir cold; finite links only"},
      instances={Instance(name="hot", tags={"reservoir"}),
                 Instance(name="cold", tags={"reservoir"})},
      params={Param(name="m_pcm", source="2.1", value=0.1, unit="kg", kind="stipulated"),
        Param(name="L_f", source="2.1", value=334000.0, unit="J/kg", kind="stipulated"),
        Param(name="c_sol", source="2.1", value=2100.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="c_liq", source="2.1", value=4200.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="T_melt", source="2.1", value=273.15, unit="K", kind="stipulated"),
        Param(name="T_lo", source="2.1", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_hi", source="2.1", value=380.0, unit="K", kind="stipulated"),
        Param(name="H_1i", source="2.1", value=16700.0, unit="J", kind="stipulated"),
        Param(name="H_2i", source="2.1", value=11133.333333333334, unit="J", kind="stipulated"),
        Param(name="T_hot", source="2.1", value=303.15, unit="K", kind="stipulated"),
        Param(name="T_cold", source="2.1", value=263.15, unit="K", kind="stipulated"),
        Param(name="G_h", source="2.1", value=4.0, unit="W/K", kind="stipulated"),
        Param(name="G_c", source="2.1", value=2.0, unit="W/K", kind="stipulated"),
        Param(name="G_12", source="2.1", value=3.0, unit="W/K", kind="stipulated")},
      observables={Observable(name="enthalpy_1", expr="pcm1.H", unit="J"),
        Observable(name="enthalpy_2", expr="pcm2.H", unit="J"),
        Observable(name="temperature_1", expr="pcm1.T", unit="K"),
        Observable(name="temperature_2", expr="pcm2.T", unit="K"),
        Observable(name="hot_flux", expr="link_h.Q_flow", unit="W"),
        Observable(name="cold_flux", expr="link_c.Q_flow", unit="W"),
        Observable(name="inter_store_flux", expr="link_12.Q_flow", unit="W")},
      graph=Graph(components={"pcm1", "pcm2", "hot", "cold", "link_h", "link_c", "link_12"},
        edges={{"hot.port", "link_h.port_a"},
          {"link_h.port_b", "pcm1.port"},
          {"pcm1.port", "link_c.port_a"},
          {"link_c.port_b", "cold.port"},
          {"pcm1.port", "link_12.port_a"},
          {"link_12.port_b", "pcm2.port"}})),
    experiment(StartTime=0, StopTime=267));
end P2_TwoStoreLinks;
