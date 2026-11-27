model P1_PrescribedCycle
  parameter Modelica.Units.SI.Mass m_pcm = 0.1;
  parameter Modelica.Units.SI.SpecificEnthalpy L_f = 334000.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_sol = 2100.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_liq = 4200.0;
  parameter Modelica.Units.SI.Temperature T_melt = 273.15;
  parameter Modelica.Units.SI.Temperature T_lo = 250.0;
  parameter Modelica.Units.SI.Temperature T_hi = 380.0;
  parameter Modelica.Units.SI.Energy H_i = -2100.0;
  parameter Modelica.Units.SI.HeatFlowRate q_rev = -200.0;
  parameter Modelica.Units.SI.Time t_rev = 380.0;

  Modelica.Blocks.Sources.Step rate(offset=100.0, height=q_rev, startTime=t_rev);
  Modelica.Thermal.HeatTransfer.Sources.PrescribedHeatFlow heater(alpha=0.0);
  PhysLab.Pack.PhaseChangeBody pcm(m=m_pcm, L=L_f, c_s=c_sol, c_l=c_liq,
    T_m=T_melt, T_min=T_lo, T_max=T_hi, H(start=H_i, fixed=true));
equation
  connect(rate.y, heater.Q_flow);
  connect(heater.port, pcm.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md 2.1 topology 1",
      assumptions={"Fixed mass; negligible phase-volume effects; ideal prescribed heat rate +100 W then -100 W"},
      params={Param(name="m_pcm", source="2.1", value=0.1, unit="kg", kind="stipulated"),
        Param(name="L_f", source="2.1", value=334000.0, unit="J/kg", kind="stipulated"),
        Param(name="c_sol", source="2.1", value=2100.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="c_liq", source="2.1", value=4200.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="T_melt", source="2.1", value=273.15, unit="K", kind="stipulated"),
        Param(name="T_lo", source="2.1", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_hi", source="2.1", value=380.0, unit="K", kind="stipulated"),
        Param(name="H_i", source="2.1", value=-2100.0, unit="J", kind="stipulated"),
        Param(name="q_rev", source="2.1", value=-200.0, unit="W", kind="stipulated"),
        Param(name="t_rev", source="2.1", value=380.0, unit="s", kind="stipulated")},
      observables={Observable(name="enthalpy", expr="pcm.H", unit="J"),
        Observable(name="temperature", expr="pcm.T", unit="K"),
        Observable(name="liquid_fraction", expr="pcm.f_liq", unit="1"),
        Observable(name="heat_rate", expr="pcm.port.Q_flow", unit="W")},
      graph=Graph(components={"rate", "heater", "pcm"},
        edges={{"rate.y", "heater.Q_flow"},
          {"heater.port", "pcm.port"}})),
    experiment(StartTime=0, StopTime=760));
end P1_PrescribedCycle;
