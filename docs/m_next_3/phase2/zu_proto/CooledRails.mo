model CooledRails
  parameter Modelica.Units.SI.Mass m_rod = 1.6;
  parameter Modelica.Units.SI.Acceleration g = 9.81;
  parameter Real incline_sine(unit="1") = 0.5;
  parameter Modelica.Units.SI.Force F_g = m_rod*g*incline_sine;
  parameter Modelica.Units.SI.Position s_0 = 0;
  parameter Modelica.Units.SI.Velocity v_0 = 0;
  parameter Modelica.Units.SI.ElectricalForceConstant k_emf = 1.8;
  parameter Modelica.Units.SI.Resistance R_ref = 0.80;
  parameter Modelica.Units.SI.Temperature T_ref = 293.15;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.004;
  parameter Modelica.Units.SI.Mass m_pcm = 0.0015;
  parameter Modelica.Units.SI.SpecificEnthalpy L_f = 120000;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_s = 2000;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_l = 2400;
  parameter Modelica.Units.SI.Temperature T_m = 318.15;
  parameter Modelica.Units.SI.Temperature T_0 = 298.15;
  parameter Modelica.Units.SI.Energy H_0 = m_pcm*c_s*(T_0-T_m);

  parameter Modelica.Units.SI.Temperature T_amb = 298.15;
  parameter Modelica.Units.SI.ThermalConductance G_c = 0.35;

  Modelica.Mechanics.Translational.Sources.ConstantForce gravity(f_constant=F_g, useSupport=false);
  Modelica.Mechanics.Translational.Components.Mass rod(
    m=m_rod, L=0, s(start=s_0, fixed=true), v(start=v_0, fixed=true));
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=k_emf, useSupport=false);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_ref, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  PhysLab.Pack.PhaseChangeBody pcm(m=m_pcm, L=L_f, c_s=c_s, c_l=c_l,
    T_m=T_m, H(start=H_0, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor cooling(G=G_c);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature ambient(T=T_amb);
equation
  connect(gravity.flange, rod.flange_a);
  connect(emf.flange, rod.flange_b);
  connect(emf.p, res.p);
  connect(emf.n, res.n);
  connect(emf.n, gnd.p);
  connect(res.heatPort, pcm.port);
  connect(pcm.port, cooling.port_a);
  connect(cooling.port_b, ambient.port);
  annotation(
    __multiphysics(
      source="Investigation I-2, Step 3",
      assumptions={"Positive displacement is downslope and incline_sine is sin(theta), equal to 0.5 at 30 degrees", "Frictionless rails and constant transduction coefficient",
        "Zero loop inductance, Joule heating feeds the PCM node, with linear heat loss to isothermal ambient air, zero phase-volume work"},
      instances={Instance(name="ambient", tags={"reservoir"})},
      params={Param(name="T_amb", value=25, unit="degC", source="I-2", kind="stipulated"),
        Param(name="m_pcm", value=1.5, unit="g", source="I-2", kind="stipulated"),
        Param(name="L_f", value=120, unit="kJ/kg", source="I-2", kind="stipulated"),
        Param(name="T_ref", value=20, unit="degC", source="I-2", kind="stipulated"),
        Param(name="T_m", value=45, unit="degC", source="I-2", kind="stipulated"),
        Param(name="T_0", value=25, unit="degC", source="I-2", kind="stipulated")},
      observables={Observable(name="position", expr="rod.s", unit="m", convention="positive downslope"),
        Observable(name="velocity", expr="rod.v", unit="m/s", convention="positive downslope"),
        Observable(name="enthalpy", expr="pcm.H", unit="J", convention="relative to pure solid at melting temperature"),
        Observable(name="liquid_fraction", expr="pcm.f_liq", unit="1", convention="liquid mass divided by total PCM mass"),
        Observable(name="temperature", expr="pcm.T", unit="K", convention="absolute temperature"),
        Observable(name="loop_current", expr="res.i", unit="A", convention="positive into resistor p pin"),
        Observable(name="joule_power", expr="res.LossPower", unit="W", convention="positive heat flow out of the resistor"),
        Observable(name="gravity_work", expr="F_g*delta(rod.s)", unit="J", convention="positive work by gravity on rod"),
        Observable(name="kinetic_energy_gain", expr="delta(0.5*m_rod*rod.v^2)", unit="J", convention="gain from initial kinetic energy"),
        Observable(name="enthalpy_gain", expr="delta(pcm.H)", unit="J", convention="gain from initial PCM enthalpy"),
        Observable(name="ambient_heat", expr="integral(cooling.Q_flow)", unit="J", convention="positive heat transferred from PCM node to ambient")}),
    experiment(StartTime=0, StopTime=40),
    uses(Modelica(version="4.1.0")));
end CooledRails;
