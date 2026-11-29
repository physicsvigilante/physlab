model E0c_LCExchange
  parameter Modelica.Units.SI.Capacitance C_val = 0.01;
  parameter Modelica.Units.SI.Inductance L_val = 0.04;
  parameter Modelica.Units.SI.Voltage v_0 = 10.0;
  parameter Modelica.Units.SI.Current i_0 = 0.0;

  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_val, v(start=v_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Inductor ind(L=L_val, i(start=i_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(cap.p, ind.p);
  connect(cap.n, gnd.p);
  connect(ind.n, gnd.p);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E0c_LCExchange: Undamped parallel LC energy exchange",
      assumptions={"Ideal lossless capacitor and inductor"},
      params={Param(name="C_val", source="SPEC E0c_LCExchange", value=0.01, unit="F", kind="stipulated"),
        Param(name="L_val", source="SPEC E0c_LCExchange", value=0.04, unit="H", kind="stipulated"),
        Param(name="v_0", source="SPEC E0c_LCExchange", value=10.0, unit="V", kind="stipulated"),
        Param(name="i_0", source="SPEC E0c_LCExchange", value=0.0, unit="A", kind="stipulated")},
      observables={Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v, common top-node voltage above ground"),
        Observable(name="i_ind", expr="ind.i", unit="A", convention="ind.p.i, MSL flow positive from top node through inductor to ground (= -cap.i)"),
        Observable(name="E_elec", expr="0.5 * cap.C * cap.v^2 + 0.5 * ind.L * ind.i^2", unit="J", convention="total stored electromagnetic energy (constant invariant)")}),
    experiment(StartTime=0, StopTime=0.5),
    uses(Modelica(version="4.1.0")));
end E0c_LCExchange;
