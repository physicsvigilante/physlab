model E4_TransformerRectifier
  parameter Modelica.Units.SI.Voltage V_amp = 24.0;
  parameter Modelica.Units.SI.Frequency f_ac = 5.0;
  parameter Modelica.Units.SI.Angle phi_0 = 0.0;
  parameter Modelica.Units.SI.Voltage V_off = 0.0;
  parameter Modelica.Units.SI.Time t_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_pri = 2.0;
  parameter Modelica.Units.SI.Inductance L_1 = 0.4;
  parameter Modelica.Units.SI.Inductance L_2 = 0.1;
  parameter Modelica.Units.SI.Inductance M_12 = 0.16;
  parameter Modelica.Units.SI.Current i1_0 = 0.0;
  parameter Modelica.Units.SI.Current i2_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_on = 0.1;
  parameter Modelica.Units.SI.Conductance G_off = 1e-5;
  parameter Modelica.Units.SI.Voltage V_knee = 0.7;
  parameter Modelica.Units.SI.Resistance R_load = 10.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;

  Modelica.Electrical.Analog.Sources.SineVoltage src(V=V_amp, f=f_ac, phase=phi_0, offset=V_off, startTime=t_0);
  Modelica.Electrical.Analog.Basic.Resistor r_pri(R=R_pri, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Transformer xf(L1=L_1, L2=L_2, M=M_12, i1(start=i1_0, fixed=true), i2(start=i2_0, fixed=true));
  Modelica.Electrical.Analog.Ideal.IdealDiode diode(Ron=R_on, Goff=G_off, Vknee=V_knee, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor r_load(R=R_load, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd1;
  Modelica.Electrical.Analog.Basic.Ground gnd2;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, r_pri.p);
  connect(r_pri.n, xf.p1);
  connect(xf.n1, gnd1.p);
  connect(src.n, gnd1.p);
  connect(xf.p2, diode.p);
  connect(diode.n, r_load.p);
  connect(r_load.n, gnd2.p);
  connect(xf.n2, gnd2.p);
  connect(r_pri.heatPort, amb.port);
  connect(diode.heatPort, amb.port);
  connect(r_load.heatPort, amb.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E4_TransformerRectifier: Mutual-inductance transformer with half-wave diode rectifier",
      assumptions={"Linear coupled inductors (k = 0.8), no core loss", "Galvanically isolated secondary with its own ground", "All dissipative elements reject heat to an isothermal ambient"},
      params={Param(name="V_amp", source="SPEC E4_TransformerRectifier", value=24.0, unit="V", kind="stipulated"),
        Param(name="f_ac", source="SPEC E4_TransformerRectifier", value=5.0, unit="Hz", kind="stipulated"),
        Param(name="phi_0", source="SPEC E4_TransformerRectifier", value=0.0, unit="rad", kind="stipulated"),
        Param(name="V_off", source="SPEC E4_TransformerRectifier", value=0.0, unit="V", kind="stipulated"),
        Param(name="t_0", source="SPEC E4_TransformerRectifier", value=0.0, unit="s", kind="stipulated"),
        Param(name="R_pri", source="SPEC E4_TransformerRectifier", value=2.0, unit="Ohm", kind="stipulated"),
        Param(name="L_1", source="SPEC E4_TransformerRectifier", value=0.4, unit="H", kind="stipulated"),
        Param(name="L_2", source="SPEC E4_TransformerRectifier", value=0.1, unit="H", kind="stipulated"),
        Param(name="M_12", source="SPEC E4_TransformerRectifier", value=0.16, unit="H", kind="stipulated"),
        Param(name="i1_0", source="SPEC E4_TransformerRectifier", value=0.0, unit="A", kind="stipulated"),
        Param(name="i2_0", source="SPEC E4_TransformerRectifier", value=0.0, unit="A", kind="stipulated"),
        Param(name="R_on", source="SPEC E4_TransformerRectifier", value=0.1, unit="Ohm", kind="stipulated"),
        Param(name="G_off", source="SPEC E4_TransformerRectifier", value=1e-5, unit="S", kind="stipulated"),
        Param(name="V_knee", source="SPEC E4_TransformerRectifier", value=0.7, unit="V", kind="stipulated"),
        Param(name="R_load", source="SPEC E4_TransformerRectifier", value=10.0, unit="Ohm", kind="stipulated"),
        Param(name="T_ref", source="SPEC E4_TransformerRectifier", value=300.0, unit="K", kind="stipulated"),
        Param(name="alpha_R", source="SPEC E4_TransformerRectifier", value=0.0, unit="1/K", kind="stipulated"),
        Param(name="T_amb", source="SPEC E4_TransformerRectifier", value=300.0, unit="K", kind="stipulated")},
      observables={Observable(name="i_pri", expr="xf.i1", unit="A", convention="xf.p1.i, MSL flow positive into primary winding pin xf.p1"),
        Observable(name="i_sec", expr="xf.i2", unit="A", convention="xf.p2.i, MSL flow positive into secondary winding pin xf.p2 (= -diode.i, negative during forward conduction)"),
        Observable(name="i_load", expr="r_load.i", unit="A", convention="r_load.p.i, MSL flow positive through diode and load toward gnd2 (= diode.i = -xf.i2)"),
        Observable(name="v_load", expr="r_load.v", unit="V", convention="r_load.p.v - r_load.n.v, rectified load voltage above gnd2"),
        Observable(name="P_load", expr="r_load.LossPower", unit="W", convention="instantaneous Joule power dissipated in r_load"),
        Observable(name="P_diode", expr="diode.LossPower", unit="W", convention="instantaneous conduction/leakage loss power in diode")}),
    experiment(StartTime=0, StopTime=0.6, Interval=1e-4),
    uses(Modelica(version="4.1.0")));
end E4_TransformerRectifier;
