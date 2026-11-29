model E1_WheatstoneBridge
  parameter Modelica.Units.SI.Voltage V_src = 12.0;
  parameter Modelica.Units.SI.Resistance R1 = 10.0;
  parameter Modelica.Units.SI.Resistance R2 = 20.0;
  parameter Modelica.Units.SI.Resistance R3 = 30.0;
  parameter Modelica.Units.SI.Resistance R4 = 15.0;
  parameter Modelica.Units.SI.Resistance R5 = 25.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;

  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_src);
  Modelica.Electrical.Analog.Basic.Resistor r1(R=R1, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor r2(R=R2, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor r3(R=R3, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor r4(R=R4, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor r5(R=R5, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, r1.p);
  connect(src.p, r3.p);
  connect(r1.n, r2.p);
  connect(r1.n, r5.p);
  connect(r3.n, r4.p);
  connect(r3.n, r5.n);
  connect(r2.n, gnd.p);
  connect(r4.n, gnd.p);
  connect(src.n, gnd.p);
  connect(r1.heatPort, amb.port);
  connect(r2.heatPort, amb.port);
  connect(r3.heatPort, amb.port);
  connect(r4.heatPort, amb.port);
  connect(r5.heatPort, amb.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E1_WheatstoneBridge: Unbalanced DC Wheatstone bridge (equilibrium)",
      assumptions={"Steady-state resistive network; all resistor heat ports sunk to an isothermal ambient"},
      params={Param(name="V_src", source="SPEC E1_WheatstoneBridge", value=12.0, unit="V", kind="stipulated"),
        Param(name="R1", source="SPEC E1_WheatstoneBridge", value=10.0, unit="Ohm", kind="stipulated"),
        Param(name="R2", source="SPEC E1_WheatstoneBridge", value=20.0, unit="Ohm", kind="stipulated"),
        Param(name="R3", source="SPEC E1_WheatstoneBridge", value=30.0, unit="Ohm", kind="stipulated"),
        Param(name="R4", source="SPEC E1_WheatstoneBridge", value=15.0, unit="Ohm", kind="stipulated"),
        Param(name="R5", source="SPEC E1_WheatstoneBridge", value=25.0, unit="Ohm", kind="stipulated"),
        Param(name="T_ref", source="SPEC E1_WheatstoneBridge", value=300.0, unit="K", kind="stipulated"),
        Param(name="alpha_R", source="SPEC E1_WheatstoneBridge", value=0.0, unit="1/K", kind="stipulated"),
        Param(name="T_amb", source="SPEC E1_WheatstoneBridge", value=300.0, unit="K", kind="stipulated")},
      observables={Observable(name="v_node_A", expr="r2.v", unit="V", convention="potential of left bridge node A (r1.n/r2.p/r5.p) above ground"),
        Observable(name="v_node_B", expr="r4.v", unit="V", convention="potential of right bridge node B (r3.n/r4.p/r5.n) above ground"),
        Observable(name="v_bridge", expr="r5.v", unit="V", convention="v_node_A - v_node_B, bridge voltage drop from node A to node B"),
        Observable(name="i_bridge", expr="r5.i", unit="A", convention="r5.p.i, MSL flow positive from node A (r5.p) to node B (r5.n)"),
        Observable(name="i_source", expr="src.i", unit="A", convention="src.p.i, MSL flow positive into src.p (negative when source delivers power)"),
        Observable(name="Q_sink", expr="amb.port.Q_flow", unit="W", convention="MSL heat flow positive into amb.port (equals total resistor Joule power)"),
        Observable(name="P_source", expr="-src.v * src.i", unit="W", convention="electrical power delivered by src into the bridge (> 0)")}),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end E1_WheatstoneBridge;
