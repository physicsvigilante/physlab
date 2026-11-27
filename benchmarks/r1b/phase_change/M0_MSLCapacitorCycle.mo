model M0_MSLCapacitorCycle
  parameter Modelica.Units.SI.HeatCapacity C_body = 210.0;
  parameter Modelica.Units.SI.Temperature T_i = 263.15;
  parameter Modelica.Units.SI.HeatFlowRate q_rev = -200.0;
  parameter Modelica.Units.SI.Time t_rev = 380.0;

  Modelica.Blocks.Sources.Step rate(offset=100.0, height=q_rev, startTime=t_rev);
  Modelica.Thermal.HeatTransfer.Sources.PrescribedHeatFlow heater(alpha=0.0);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor cap(C=C_body, T(start=T_i, fixed=true));
equation
  connect(rate.y, heater.Q_flow);
  connect(heater.port, cap.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md 2.1 topology 1 (pure-MSL comparator)",
      assumptions={"Pure-MSL HeatCapacitor with the solid capacity m*c_s; same prescribed heat rate as P1"},
      params={Param(name="C_body", source="2.1", value=210.0, unit="J/K", kind="stipulated"),
        Param(name="T_i", source="2.1", value=263.15, unit="K", kind="stipulated"),
        Param(name="q_rev", source="2.1", value=-200.0, unit="W", kind="stipulated"),
        Param(name="t_rev", source="2.1", value=380.0, unit="s", kind="stipulated")},
      observables={Observable(name="temperature", expr="cap.T", unit="K")},
      graph=Graph(components={"rate", "heater", "cap"},
        edges={{"rate.y", "heater.Q_flow"},
          {"heater.port", "cap.port"}})),
    experiment(StartTime=0, StopTime=760));
end M0_MSLCapacitorCycle;
