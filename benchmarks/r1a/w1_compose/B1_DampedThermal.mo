model B1_DampedThermal
  parameter Modelica.Units.SI.Position s_ground = 0.0;
  parameter Modelica.Units.SI.Position s_natural = 0.0;
  parameter Modelica.Units.SI.Length body_length = 0.0;
  parameter Modelica.Units.SI.Mass m_body = 2.0;
  parameter Modelica.Units.SI.TranslationalSpringConstant k_spring = 8.0;
  parameter Modelica.Units.SI.TranslationalDampingConstant d_damp = 2.0;
  parameter Modelica.Units.SI.Position x_i = 1.0;
  parameter Modelica.Units.SI.Velocity v_i = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_body = 2.0;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;
  parameter Modelica.Units.SI.ThermalConductance G_cond = 0.2;
  parameter Modelica.Units.SI.Area Gr_rad = 0.15;

  Modelica.Mechanics.Translational.Components.Fixed ground(s0=s_ground);
  Modelica.Mechanics.Translational.Components.Spring spring(c=k_spring, s_rel0=s_natural);
  Modelica.Mechanics.Translational.Components.Damper damper(d=d_damp, useHeatPort=true);
  Modelica.Mechanics.Translational.Components.Mass body(
    m=m_body, L=body_length, s(start=x_i, fixed=true), v(start=v_i, fixed=true));

  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor cap(
    C=C_body, T(start=T_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond(G=G_cond);
  Modelica.Thermal.HeatTransfer.Components.BodyRadiation rad(Gr=Gr_rad);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(ground.flange, spring.flange_a);
  connect(ground.flange, damper.flange_a);
  connect(spring.flange_b, body.flange_a);
  connect(damper.flange_b, body.flange_a);
  connect(damper.heatPort, cap.port);
  connect(cap.port, cond.port_a);
  connect(cond.port_b, amb.port);
  connect(cap.port, rad.port_a);
  connect(rad.port_b, amb.port);
  annotation(
    __multiphysics(source="docs/r0/custom-pack-and-r2-protocol.md B1",
      assumptions={"Lumped heat capacity; zero-length body; body.flange_b free_end"},
      params={Param(name="s_ground", source="B1", value=0.0, unit="m", kind="stipulated"),
        Param(name="s_natural", source="B1", value=0.0, unit="m", kind="stipulated"),
        Param(name="body_length", source="B1", value=0.0, unit="m", kind="stipulated"),
        Param(name="m_body", source="B1", value=2.0, unit="kg", kind="stipulated"),
        Param(name="k_spring", source="B1", value=8.0, unit="N/m", kind="stipulated"),
        Param(name="d_damp", source="B1", value=2.0, unit="N.s/m", kind="stipulated"),
        Param(name="x_i", source="B1", value=1.0, unit="m", kind="stipulated"),
        Param(name="v_i", source="B1", value=0.0, unit="m/s", kind="stipulated"),
        Param(name="C_body", source="B1", value=2.0, unit="J/K", kind="stipulated"),
        Param(name="T_i", source="B1", value=300.0, unit="K", kind="stipulated"),
        Param(name="T_amb", source="B1", value=300.0, unit="K", kind="stipulated"),
        Param(name="G_cond", source="B1", value=0.2, unit="W/K", kind="stipulated"),
        Param(name="Gr_rad", source="B1", value=0.15, unit="m2", kind="stipulated")},
      observables={Observable(name="position", expr="body.s", unit="m"),
        Observable(name="velocity", expr="body.v", unit="m/s"),
        Observable(name="temperature", expr="cap.T", unit="K")},
      graph=Graph(components={"ground", "spring", "damper", "body", "cap", "cond", "rad", "amb"},
        edges={{"ground.flange", "spring.flange_a"},
          {"ground.flange", "damper.flange_a"},
          {"spring.flange_b", "body.flange_a"},
          {"damper.flange_b", "body.flange_a"},
          {"damper.heatPort", "cap.port"},
          {"cap.port", "cond.port_a"},
          {"cond.port_b", "amb.port"},
          {"cap.port", "rad.port_a"},
          {"rad.port_b", "amb.port"}})),
    experiment(StartTime=0, StopTime=20));
end B1_DampedThermal;
