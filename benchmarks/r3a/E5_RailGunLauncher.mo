model E5_RailGunLauncher
  parameter Modelica.Units.SI.Capacitance C_bank = 0.25;
  parameter Modelica.Units.SI.Voltage v_0 = 20.0;
  parameter Modelica.Units.SI.Resistance R_on = 0.05;
  parameter Modelica.Units.SI.Conductance G_off = 0.0;
  parameter Modelica.Units.SI.Time t_sw = 0.1;
  parameter Modelica.Units.SI.Resistance R_rail = 0.45;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.ElectricalForceConstant k_emf = 2.0;
  parameter Modelica.Units.SI.Mass m_rod = 1.0;
  parameter Modelica.Units.SI.Position s_0 = 0.0;
  parameter Modelica.Units.SI.Velocity v_rod0 = 0.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 100.0;
  parameter Modelica.Units.SI.Temperature T_0 = 300.0;

  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_bank, v(start=v_0, fixed=true));
  Modelica.Electrical.Analog.Ideal.IdealClosingSwitch sw(Ron=R_on, Goff=G_off, useHeatPort=true);
  Modelica.Blocks.Sources.BooleanStep ctrl(startTime=t_sw, startValue=false);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R_rail, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=k_emf, useSupport=false);
  Modelica.Mechanics.Translational.Components.Mass rod(m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_rod0, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor hcap(C=C_th, T(start=T_0, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(cap.p, sw.p);
  connect(sw.n, res.p);
  connect(res.n, emf.p);
  connect(emf.n, gnd.p);
  connect(cap.n, gnd.p);
  connect(ctrl.y, sw.control);
  connect(emf.flange, rod.flange_a);
  connect(sw.heatPort, hcap.port);
  connect(res.heatPort, hcap.port);
  annotation(
    __multiphysics(source="benchmarks/r3a/oracles/SPEC.md E5_RailGunLauncher: Switched capacitor rail-gun launcher",
      assumptions={"Frictionless projectile; uniform field k_emf = B * L_rail", "Switch and rail Joule heat into one adiabatic calorimeter"},
      params={Param(name="C_bank", source="SPEC E5_RailGunLauncher", value=0.25, unit="F", kind="stipulated"),
        Param(name="v_0", source="SPEC E5_RailGunLauncher", value=20.0, unit="V", kind="stipulated"),
        Param(name="R_on", source="SPEC E5_RailGunLauncher", value=0.05, unit="Ohm", kind="stipulated"),
        Param(name="G_off", source="SPEC E5_RailGunLauncher", value=0.0, unit="S", kind="stipulated"),
        Param(name="t_sw", source="SPEC E5_RailGunLauncher", value=0.1, unit="s", kind="stipulated"),
        Param(name="R_rail", source="SPEC E5_RailGunLauncher", value=0.45, unit="Ohm", kind="stipulated"),
        Param(name="T_ref", source="SPEC E5_RailGunLauncher", value=300.0, unit="K", kind="stipulated"),
        Param(name="alpha_R", source="SPEC E5_RailGunLauncher", value=0.0, unit="1/K", kind="stipulated"),
        Param(name="k_emf", source="SPEC E5_RailGunLauncher", value=2.0, unit="N/A", kind="stipulated"),
        Param(name="m_rod", source="SPEC E5_RailGunLauncher", value=1.0, unit="kg", kind="stipulated"),
        Param(name="s_0", source="SPEC E5_RailGunLauncher", value=0.0, unit="m", kind="stipulated"),
        Param(name="v_rod0", source="SPEC E5_RailGunLauncher", value=0.0, unit="m/s", kind="stipulated"),
        Param(name="C_th", source="SPEC E5_RailGunLauncher", value=100.0, unit="J/K", kind="stipulated"),
        Param(name="T_0", source="SPEC E5_RailGunLauncher", value=300.0, unit="K", kind="stipulated")},
      observables={Observable(name="v_cap", expr="cap.v", unit="V", convention="cap.p.v - cap.n.v, capacitor bank voltage above ground"),
        Observable(name="i_loop", expr="emf.i", unit="A", convention="emf.p.i, MSL flow positive from cap.p through sw, res, emf to ground (jumps at t_sw)"),
        Observable(name="v_rod", expr="rod.v", unit="m/s", convention="projectile velocity in +s launch direction"),
        Observable(name="s_rod", expr="rod.s", unit="m", convention="projectile displacement in +s launch direction"),
        Observable(name="f_elec", expr="emf.fElectrical", unit="N", convention="-emf.flange.f = +k_emf * emf.i = rod.flange_a.f, electromagnetic launch force exerted ON rod (> 0 during launch)"),
        Observable(name="T_cal", expr="hcap.T", unit="K", convention="calorimeter temperature (absorbs both sw.LossPower and res.LossPower)")}),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end E5_RailGunLauncher;
