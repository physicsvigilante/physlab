model E0a_RCCharging
  parameter Modelica.Units.SI.Voltage V_src = 10.0;
  parameter Modelica.Units.SI.Resistance R_val = 2.0;
  parameter Modelica.Units.SI.Capacitance C_val = 0.5;
  parameter Modelica.Units.SI.Voltage v_0 = 0.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 100.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_src);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_val, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_val, v(start=v_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
equation
  connect(src.p, res.p);
  connect(res.n, cap.p);
  connect(cap.n, gnd.p);
  connect(src.n, gnd.p);
  connect(res.heatPort, hcap.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E0a_RCCharging: Series DC RC charging with Joule calorimetry",
      assumptions={"Ideal lumped elements; temperature-independent resistor (alpha = 0)", "Adiabatic calorimeter receives all Joule heat"},
      params={Param(name="V_src", source="SPEC E0a_RCCharging", value=10.0, unit="V", kind="stipulated"),
        Param(name="R_val", source="SPEC E0a_RCCharging", value=2.0, unit="Ohm", kind="stipulated"),
        Param(name="C_val", source="SPEC E0a_RCCharging", value=0.5, unit="F", kind="stipulated"),
        Param(name="v_0", source="SPEC E0a_RCCharging", value=0.0, unit="V", kind="stipulated"),
        Param(name="T_ref", source="SPEC E0a_RCCharging", value=300.0, unit="K", kind="stipulated"),
        Param(name="alpha_R", source="SPEC E0a_RCCharging", value=0.0, unit="1/K", kind="stipulated"),
        Param(name="C_th", source="SPEC E0a_RCCharging", value=100.0, unit="J/K", kind="stipulated"),
        Param(name="T_0", source="SPEC E0a_RCCharging", value=300.0, unit="K", kind="stipulated")},
      observables={Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v, positive when capacitor top plate is above ground"),
        Observable(name="i_res", expr="res.i", unit="A", convention="res.p.i, MSL flow positive into res.p (charging current from src.p toward cap.p)"),
        Observable(name="P_loss", expr="res.LossPower", unit="W", convention="res.v * res.i >= 0, Joule heating power leaving res.heatPort into hcap"),
        Observable(name="T_cal", expr="hcap.T", unit="K", convention="calorimeter temperature")}),
    experiment(StartTime=0, StopTime=10),
    uses(Modelica(version="4.1.0")));
end E0a_RCCharging;
