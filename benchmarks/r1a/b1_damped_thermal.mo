within ;
package B1_DampedThermal
  "R1a Benchmark 1: Mechanical dissipation into a thermal body with conduction and radiation."

  model DampedThermal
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

    Modelica.Mechanics.Translational.Components.Fixed ground(s0=0.0);
    Modelica.Mechanics.Translational.Components.Spring spring(c=k_spring, s_rel0=0.0);
    Modelica.Mechanics.Translational.Components.Damper damper(d=d_damp, useHeatPort=true);
    Modelica.Mechanics.Translational.Components.Mass body(
      m=m_body, L=0.0, s(start=x_i, fixed=true), v(start=v_i, fixed=true));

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
  end DampedThermal;

end B1_DampedThermal;
