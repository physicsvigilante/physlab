model E2_SwitchedCapShare
  parameter Modelica.Units.SI.Capacitance C1 = 1.0;
  parameter Modelica.Units.SI.Capacitance C2 = 1.0;
  parameter Modelica.Units.SI.Voltage v1_0 = 10.0;
  parameter Modelica.Units.SI.Voltage v2_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_on = 0.1;
  parameter Modelica.Units.SI.Conductance G_off = 0.0;
  parameter Modelica.Units.SI.Time t_sw = 0.1;
  parameter Modelica.Units.SI.HeatCapacity C_th = 100.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Electrical.Analog.Basic.Capacitor c1(C=C1, v(start=v1_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Capacitor c2(C=C2, v(start=v2_0, fixed=true));
  Modelica.Electrical.Analog.Ideal.IdealClosingSwitch sw(Ron=R_on, Goff=G_off, useHeatPort=true);
  Modelica.Blocks.Sources.BooleanStep ctrl(startTime=t_sw, startValue=false);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(c1.p, sw.p);
  connect(sw.n, c2.p);
  connect(c1.n, gnd.p);
  connect(c2.n, gnd.p);
  connect(ctrl.y, sw.control);
  connect(sw.heatPort, hcap.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E2_SwitchedCapShare: Switched capacitor charge sharing with Joule heat",
      assumptions={"Ideal switch with finite on-resistance closes at t_sw", "Adiabatic calorimeter receives all switch Joule heat"},
      params={Param(name="C1", source="SPEC E2_SwitchedCapShare", value=1.0, unit="F", kind="stipulated"),
        Param(name="C2", source="SPEC E2_SwitchedCapShare", value=1.0, unit="F", kind="stipulated"),
        Param(name="v1_0", source="SPEC E2_SwitchedCapShare", value=10.0, unit="V", kind="stipulated"),
        Param(name="v2_0", source="SPEC E2_SwitchedCapShare", value=0.0, unit="V", kind="stipulated"),
        Param(name="R_on", source="SPEC E2_SwitchedCapShare", value=0.1, unit="Ohm", kind="stipulated"),
        Param(name="G_off", source="SPEC E2_SwitchedCapShare", value=0.0, unit="S", kind="stipulated"),
        Param(name="t_sw", source="SPEC E2_SwitchedCapShare", value=0.1, unit="s", kind="stipulated"),
        Param(name="C_th", source="SPEC E2_SwitchedCapShare", value=100.0, unit="J/K", kind="stipulated"),
        Param(name="T_0", source="SPEC E2_SwitchedCapShare", value=300.0, unit="K", kind="stipulated")},
      observables={Observable(name="v_c1", expr="c1.v", unit="V", convention="c1.p.v - c1.n.v, voltage of initially charged capacitor c1"),
        Observable(name="v_c2", expr="c2.v", unit="V", convention="c2.p.v - c2.n.v, voltage of initially uncharged capacitor c2"),
        Observable(name="i_sw", expr="sw.i", unit="A", convention="sw.p.i, MSL flow positive from c1.p through sw into c2.p (jumps at t_sw)"),
        Observable(name="T_cal", expr="hcap.T", unit="K", convention="calorimeter temperature")}),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end E2_SwitchedCapShare;
