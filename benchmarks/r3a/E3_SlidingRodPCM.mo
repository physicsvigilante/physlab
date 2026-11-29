model E3_SlidingRodPCM
  parameter Modelica.Units.SI.Mass m_rod = 2.0;
  parameter Modelica.Units.SI.Acceleration g_acc = 9.8;
  parameter Real sin_theta = 0.5;
  parameter Modelica.Units.SI.Force F_grav = m_rod * g_acc * sin_theta;
  parameter Modelica.Units.SI.Position s_0 = 0.0;
  parameter Modelica.Units.SI.Velocity v_0 = 0.0;
  parameter Modelica.Units.SI.ElectricalForceConstant k_emf = 1.5;
  parameter Modelica.Units.SI.Resistance R_ref = 0.5;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.004;
  parameter Modelica.Units.SI.Mass m_pcm = 0.002;
  parameter Modelica.Units.SI.SpecificEnthalpy L_fus = 80000.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_sol = 2000.0;
  parameter Modelica.Units.SI.SpecificHeatCapacity c_liq = 2500.0;
  parameter Modelica.Units.SI.Temperature T_melt = 303.0;
  parameter Modelica.Units.SI.Energy H_0 = -40.0;

  Modelica.Mechanics.Translational.Components.Mass rod(m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_0, fixed=true));
  Modelica.Mechanics.Translational.Sources.ConstantForce grav(f_constant=F_grav, useSupport=false);
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=k_emf, useSupport=false);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_ref, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Ground gnd;
  PhysLab.Pack.PhaseChangeBody pcm(m=m_pcm, L=L_fus, c_s=c_sol, c_l=c_liq, T_m=T_melt, H(start=H_0, fixed=true));
equation
  connect(grav.flange, rod.flange_a);
  connect(rod.flange_b, emf.flange);
  connect(emf.p, res.p);
  connect(res.n, gnd.p);
  connect(emf.n, gnd.p);
  connect(res.heatPort, pcm.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E3_SlidingRodPCM: Motional-EMF sliding rod on inclined rails heating a phase-change body",
      assumptions={"Frictionless rails inclined at 30 deg (sin_theta = 0.5); gravity component as a constant force", "Uniform field: k_emf = B * L_rail; rail and rod resistance lumped in res with linear R(T)", "All Joule heat enters the phase-change body (no ambient loss)"},
      params={Param(name="m_rod", source="SPEC E3_SlidingRodPCM", value=2.0, unit="kg", kind="stipulated"),
        Param(name="g_acc", source="SPEC E3_SlidingRodPCM", value=9.8, unit="m/s2", kind="stipulated"),
        Param(name="sin_theta", source="SPEC E3_SlidingRodPCM", value=0.5, unit="1", kind="stipulated"),
        Param(name="F_grav", source="SPEC E3_SlidingRodPCM", kind="derived"),
        Param(name="s_0", source="SPEC E3_SlidingRodPCM", value=0.0, unit="m", kind="stipulated"),
        Param(name="v_0", source="SPEC E3_SlidingRodPCM", value=0.0, unit="m/s", kind="stipulated"),
        Param(name="k_emf", source="SPEC E3_SlidingRodPCM", value=1.5, unit="N/A", kind="stipulated"),
        Param(name="R_ref", source="SPEC E3_SlidingRodPCM", value=0.5, unit="Ohm", kind="stipulated"),
        Param(name="T_ref", source="SPEC E3_SlidingRodPCM", value=300.0, unit="K", kind="stipulated"),
        Param(name="alpha_R", source="SPEC E3_SlidingRodPCM", value=0.004, unit="1/K", kind="stipulated"),
        Param(name="m_pcm", source="SPEC E3_SlidingRodPCM", value=0.002, unit="kg", kind="stipulated"),
        Param(name="L_fus", source="SPEC E3_SlidingRodPCM", value=80000.0, unit="J/kg", kind="stipulated"),
        Param(name="c_sol", source="SPEC E3_SlidingRodPCM", value=2000.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="c_liq", source="SPEC E3_SlidingRodPCM", value=2500.0, unit="J/(kg.K)", kind="stipulated"),
        Param(name="T_melt", source="SPEC E3_SlidingRodPCM", value=303.0, unit="K", kind="stipulated"),
        Param(name="H_0", source="SPEC E3_SlidingRodPCM", value=-40.0, unit="J", kind="stipulated")},
      observables={Observable(name="s_rod", expr="rod.s", unit="m", convention="rod position down the inclined rails (+s downslope)"),
        Observable(name="v_rod", expr="rod.v", unit="m/s", convention="rod velocity down the inclined rails (+v downslope)"),
        Observable(name="i_res", expr="res.i", unit="A", convention="res.p.i, MSL flow positive from emf.p through res to ground (= -emf.i > 0 during braking)"),
        Observable(name="f_elec", expr="emf.fElectrical", unit="N", convention="-emf.flange.f = +k_emf * emf.i = rod.flange_b.f, electromagnetic force exerted ON rod in +s direction (negative = magnetic braking)"),
        Observable(name="R_actual", expr="res.R_actual", unit="Ohm", convention="temperature-dependent resistance R_ref * (1 + alpha_R * (pcm.T - T_ref))"),
        Observable(name="H_pcm", expr="pcm.H", unit="J", convention="PCM enthalpy relative to pure solid at T_melt"),
        Observable(name="T_pcm", expr="pcm.T", unit="K", convention="PCM temperature (= res.heatPort.T)"),
        Observable(name="f_liq", expr="pcm.f_liq", unit="1", convention="PCM liquid mass fraction in [0, 1]")}),
    experiment(StartTime=0, StopTime=15),
    uses(Modelica(version="4.1.0")));
end E3_SlidingRodPCM;
