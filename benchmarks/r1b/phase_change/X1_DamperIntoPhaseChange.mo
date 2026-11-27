model X1_DamperIntoPhaseChange
  parameter Modelica.Units.SI.Position s_ground = 0.0;
  parameter Modelica.Units.SI.Position s_natural = 0.0;
  parameter Modelica.Units.SI.Length body_length = 0.0;
  parameter Modelica.Units.SI.Mass m_body = 2.0;
  parameter Modelica.Units.SI.TranslationalSpringConstant k_spring = 8.0;
  parameter Modelica.Units.SI.TranslationalDampingConstant d_damp = 2.0;
  parameter Modelica.Units.SI.Position x_i = 1.0;
  parameter Modelica.Units.SI.Velocity v_i = 0.0;
  parameter Modelica.Units.SI.Mass m_pcm = 0.1;
  parameter Modelica.Units.SI.SpecificEnthalpy L_f = 334000.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_sol = 2100.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_liq = 4200.0;
  parameter Modelica.Units.SI.Temperature T_melt = 273.15;
  parameter Modelica.Units.SI.Temperature T_lo = 250.0;
  parameter Modelica.Units.SI.Temperature T_hi = 380.0;
  parameter Modelica.Units.SI.Energy H_i = 16700.0;
  parameter Modelica.Units.SI.Temperature T_amb = 273.15;
  parameter Modelica.Units.SI.ThermalConductance G_leak = 0.2;

  Modelica.Mechanics.Translational.Components.Fixed ground(s0=s_ground);
  Modelica.Mechanics.Translational.Components.Spring spring(c=k_spring, s_rel0=s_natural);
  Modelica.Mechanics.Translational.Components.Damper damper(d=d_damp, useHeatPort=true);
  Modelica.Mechanics.Translational.Components.Mass body(
    m=m_body, L=body_length, s(start=x_i, fixed=true), v(start=v_i, fixed=true));
  PhysLab.Pack.PhaseChangeBody pcm(m=m_pcm, L=L_f, c_s=c_sol, c_l=c_liq,
    T_m=T_melt, T_min=T_lo, T_max=T_hi, H(start=H_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor leak(G=G_leak);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(ground.flange, spring.flange_a);
  connect(ground.flange, damper.flange_a);
  connect(spring.flange_b, body.flange_a);
  connect(damper.flange_b, body.flange_a);
  connect(damper.heatPort, pcm.port);
  connect(pcm.port, leak.port_a);
  connect(leak.port_b, amb.port);
  annotation(
    __multiphysics(source="docs/r0/development-plan.md R1b X1 thermomechanical damper into PhaseChangeBody",
      assumptions={"Zero-length body; body.flange_b free_end; all damper loss enters the phase store; reservoir amb"},
      instances={Instance(name="amb", tags={"reservoir"})},
      params={Param(name="s_ground", source="B1", value=0.0, unit="m", kind="stipulated"),
        Param(name="s_natural", source="B1", value=0.0, unit="m", kind="stipulated"),
        Param(name="body_length", source="B1", value=0.0, unit="m", kind="stipulated"),
        Param(name="m_body", source="B1", value=2.0, unit="kg", kind="stipulated"),
        Param(name="k_spring", source="B1", value=8.0, unit="N/m", kind="stipulated"),
        Param(name="d_damp", source="B1", value=2.0, unit="N.s/m", kind="stipulated"),
        Param(name="x_i", source="B1", value=1.0, unit="m", kind="stipulated"),
        Param(name="v_i", source="B1", value=0.0, unit="m/s", kind="stipulated"),
        Param(name="m_pcm", source="2.1", value=0.1, unit="kg", kind="stipulated"),
        Param(name="L_f", source="2.1", value=334000.0, unit="J/kg", kind="stipulated"),
        Param(name="c_sol", source="2.1", value=2100.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="c_liq", source="2.1", value=4200.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="T_melt", source="2.1", value=273.15, unit="K", kind="stipulated"),
        Param(name="T_lo", source="2.1", value=250.0, unit="K", kind="stipulated"),
        Param(name="T_hi", source="2.1", value=380.0, unit="K", kind="stipulated"),
        Param(name="H_i", source="2.1", value=16700.0, unit="J", kind="stipulated"),
        Param(name="T_amb", source="X1", value=273.15, unit="K", kind="stipulated"),
        Param(name="G_leak", source="X1", value=0.2, unit="W/K", kind="stipulated")},
      observables={Observable(name="position", expr="body.s", unit="m"),
        Observable(name="velocity", expr="body.v", unit="m/s"),
        Observable(name="enthalpy", expr="pcm.H", unit="J"),
        Observable(name="temperature", expr="pcm.T", unit="K"),
        Observable(name="loss_power", expr="damper.lossPower", unit="W"),
        Observable(name="leak_flux", expr="leak.Q_flow", unit="W")},
      graph=Graph(components={"ground", "spring", "damper", "body", "pcm", "leak", "amb"},
        edges={{"ground.flange", "spring.flange_a"},
          {"ground.flange", "damper.flange_a"},
          {"spring.flange_b", "body.flange_a"},
          {"damper.flange_b", "body.flange_a"},
          {"damper.heatPort", "pcm.port"},
          {"pcm.port", "leak.port_a"},
          {"leak.port_b", "amb.port"}})),
    experiment(StartTime=0, StopTime=20));
end X1_DamperIntoPhaseChange;
