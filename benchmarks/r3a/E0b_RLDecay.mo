model E0b_RLDecay
  parameter Modelica.Units.SI.Inductance L_val = 0.5;
  parameter Modelica.Units.SI.Resistance R_val = 2.0;
  parameter Modelica.Units.SI.Current i_0 = 4.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 40.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Electrical.Analog.Basic.Inductor ind(L=L_val, i(start=i_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
equation
  connect(ind.p, gnd.p);
  connect(ind.n, res.p);
  connect(res.n, gnd.p);
  connect(res.heatPort, hcap.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E0b_RLDecay: Free RL current decay with Joule calorimetry",
      assumptions={"Ideal lumped elements; temperature-independent resistor (alpha = 0)", "Adiabatic calorimeter receives all Joule heat"},
      params={Param(name="L_val", source="SPEC E0b_RLDecay", value=0.5, unit="H", kind="stipulated"),
        Param(name="R_val", source="SPEC E0b_RLDecay", value=2.0, unit="Ohm", kind="stipulated"),
        Param(name="i_0", source="SPEC E0b_RLDecay", value=4.0, unit="A", kind="stipulated"),
        Param(name="T_ref", source="SPEC E0b_RLDecay", value=300.0, unit="K", kind="stipulated"),
        Param(name="alpha_R", source="SPEC E0b_RLDecay", value=0.0, unit="1/K", kind="stipulated"),
        Param(name="C_th", source="SPEC E0b_RLDecay", value=40.0, unit="J/K", kind="stipulated"),
        Param(name="T_0", source="SPEC E0b_RLDecay", value=300.0, unit="K", kind="stipulated")},
      observables={Observable(name="i_ind", expr="ind.i", unit="A", convention="ind.p.i, MSL flow positive from ind.p (ground) to ind.n (entering res.p)"),
        Observable(name="v_res", expr="res.v", unit="V", convention="res.p.v - res.n.v, positive voltage drop across resistor in direction of i_ind"),
        Observable(name="P_loss", expr="res.LossPower", unit="W", convention="res.v * res.i >= 0, Joule power delivered to hcap"),
        Observable(name="T_cal", expr="hcap.T", unit="K", convention="calorimeter temperature")}),
    experiment(StartTime=0, StopTime=2.5),
    uses(Modelica(version="4.1.0")));
end E0b_RLDecay;
