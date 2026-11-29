model E5b_EmfCapCoupled
  parameter Modelica.Units.SI.Mass m_rod = 1.0;
  parameter Modelica.Units.SI.Position s_0 = 0.0;
  parameter Modelica.Units.SI.Velocity v_0 = 4.0;
  parameter Modelica.Units.SI.ElectricalForceConstant k_emf = 2.0;
  parameter Modelica.Units.SI.Capacitance C_val = 0.25;
  parameter Modelica.Units.SI.Resistance R_val = 2.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 80.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Mechanics.Translational.Components.Mass rod(m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_0, fixed=true));
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=k_emf, useSupport=false);
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_val);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(emf.flange, rod.flange_a);
  connect(emf.p, cap.p);
  connect(emf.p, res.p);
  connect(emf.n, gnd.p);
  connect(cap.n, gnd.p);
  connect(res.n, gnd.p);
  connect(res.heatPort, hcap.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E5b_EmfCapCoupled: Parallel capacitor and translational EMF index-2 coupling",
      assumptions={"cap.v is deliberately not fixed: cap.v = k_emf * rod.v is an index-2 algebraic coupling (init.required = [])", "Frictionless mass; all Joule heat into an adiabatic calorimeter"},
      params={Param(name="m_rod", source="SPEC E5b_EmfCapCoupled", value=1.0, unit="kg", kind="stipulated"),
        Param(name="s_0", source="SPEC E5b_EmfCapCoupled", value=0.0, unit="m", kind="stipulated"),
        Param(name="v_0", source="SPEC E5b_EmfCapCoupled", value=4.0, unit="m/s", kind="stipulated"),
        Param(name="k_emf", source="SPEC E5b_EmfCapCoupled", value=2.0, unit="N/A", kind="stipulated"),
        Param(name="C_val", source="SPEC E5b_EmfCapCoupled", value=0.25, unit="F", kind="stipulated"),
        Param(name="R_val", source="SPEC E5b_EmfCapCoupled", value=2.0, unit="Ohm", kind="stipulated"),
        Param(name="T_ref", source="SPEC E5b_EmfCapCoupled", value=300.0, unit="K", kind="stipulated"),
        Param(name="alpha_R", source="SPEC E5b_EmfCapCoupled", value=0.0, unit="1/K", kind="stipulated"),
        Param(name="C_th", source="SPEC E5b_EmfCapCoupled", value=80.0, unit="J/K", kind="stipulated"),
        Param(name="T_0", source="SPEC E5b_EmfCapCoupled", value=300.0, unit="K", kind="stipulated")},
      observables={Observable(name="v_rod", expr="rod.v", unit="m/s", convention="rod velocity in +s direction"),
        Observable(name="s_rod", expr="rod.s", unit="m", convention="rod displacement in +s direction"),
        Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v = k_emf * rod.v, bus voltage above ground"),
        Observable(name="i_res", expr="res.i", unit="A", convention="res.p.i, MSL flow positive from bus through resistor to ground"),
        Observable(name="T_cal", expr="hcap.T", unit="K", convention="calorimeter temperature")}),
    experiment(StartTime=0, StopTime=6),
    uses(Modelica(version="4.1.0")));
end E5b_EmfCapCoupled;
