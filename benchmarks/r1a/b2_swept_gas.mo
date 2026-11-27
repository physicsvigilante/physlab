within ;
package B2_SweptGas
  "R1a Benchmark 2: Heated closed gas piston using Modelica.Fluid.Machines.SweptVolume + SimpleAir."

  model AdiabaticPiston
    parameter Modelica.Units.SI.Area A_p = 0.01;
    parameter Modelica.Units.SI.Volume V_c = 0.0005;
    parameter Modelica.Units.SI.Position s_i = 0.05;
    parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
    parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
    parameter Modelica.Units.SI.Temperature T_i = 320.0;
    parameter Modelica.Units.SI.Length b_amp = 0.005;
    parameter Modelica.Units.SI.Frequency f_drive = 1.0 / (2.0 * Modelica.Constants.pi);

    inner Modelica.Fluid.System system(g=9.8, p_ambient=p_amb, T_ambient=T_i);
    Modelica.Fluid.Machines.SweptVolume gas(
      redeclare package Medium = Modelica.Media.Air.SimpleAir,
      nPorts=0,
      use_portsData=false,
      use_HeatTransfer=false,
      pistonCrossArea=A_p,
      clearance=V_c,
      massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
      energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
      p_start=p_i,
      use_T_start=true,
      T_start=T_i);
    Modelica.Mechanics.Translational.Sources.Position drive(exact=true, useSupport=false);
    Modelica.Blocks.Sources.Sine wave(
      amplitude=b_amp, f=f_drive, phase=0.0, offset=s_i, startTime=0.0, continuous=false);
  equation
    connect(wave.y, drive.s_ref);
    connect(drive.flange, gas.flange);
  end AdiabaticPiston;

  model IsothermalPiston
    parameter Modelica.Units.SI.Area A_p = 0.01;
    parameter Modelica.Units.SI.Volume V_c = 0.0005;
    parameter Modelica.Units.SI.Position s_i = 0.05;
    parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
    parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
    parameter Modelica.Units.SI.Temperature T_i = 320.0;
    parameter Modelica.Units.SI.Length b_amp = 0.005;
    parameter Modelica.Units.SI.Frequency f_drive = 1.0 / (2.0 * Modelica.Constants.pi);

    inner Modelica.Fluid.System system(g=9.8, p_ambient=p_amb, T_ambient=T_i);
    Modelica.Fluid.Machines.SweptVolume gas(
      redeclare package Medium = Modelica.Media.Air.SimpleAir,
      nPorts=0,
      use_portsData=false,
      use_HeatTransfer=true,
      pistonCrossArea=A_p,
      clearance=V_c,
      massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
      energyDynamics=Modelica.Fluid.Types.Dynamics.DynamicFreeInitial,
      p_start=p_i,
      use_T_start=true,
      T_start=T_i);
    Modelica.Thermal.HeatTransfer.Sources.FixedTemperature clamp(T=T_i);
    Modelica.Mechanics.Translational.Sources.Position drive(exact=true, useSupport=false);
    Modelica.Blocks.Sources.Sine wave(
      amplitude=b_amp, f=f_drive, phase=0.0, offset=s_i, startTime=0.0, continuous=false);
  equation
    connect(wave.y, drive.s_ref);
    connect(drive.flange, gas.flange);
    connect(clamp.port, gas.heatPort);
  end IsothermalPiston;

  model FiniteWallForced
    parameter Modelica.Units.SI.Area A_p = 0.01;
    parameter Modelica.Units.SI.Volume V_c = 0.0005;
    parameter Modelica.Units.SI.Position s_i = 0.05;
    parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
    parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
    parameter Modelica.Units.SI.Temperature T_i = 320.0;
    parameter Modelica.Units.SI.Length b_amp = 1e-4;
    parameter Modelica.Units.SI.Frequency f_drive = 1.0 / (2.0 * Modelica.Constants.pi);
    parameter Modelica.Units.SI.ThermalConductance G_gw = 1.0;
    parameter Modelica.Units.SI.HeatCapacity C_w = 2.0;
    parameter Modelica.Units.SI.ThermalConductance G_a = 0.8;

    inner Modelica.Fluid.System system(g=9.8, p_ambient=p_amb, T_ambient=T_i);
    Modelica.Fluid.Machines.SweptVolume gas(
      redeclare package Medium = Modelica.Media.Air.SimpleAir,
      nPorts=0,
      use_portsData=false,
      use_HeatTransfer=true,
      pistonCrossArea=A_p,
      clearance=V_c,
      massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
      energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
      p_start=p_i,
      use_T_start=true,
      T_start=T_i);
    Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_gw(G=G_gw);
    Modelica.Thermal.HeatTransfer.Components.HeatCapacitor wall(C=C_w, T(start=T_i, fixed=true));
    Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_wa(G=G_a);
    Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_i);
    Modelica.Mechanics.Translational.Sources.Position drive(exact=true, useSupport=false);
    Modelica.Blocks.Sources.Sine wave(
      amplitude=b_amp, f=f_drive, phase=0.0, offset=s_i, startTime=0.0, continuous=false);
  equation
    connect(wave.y, drive.s_ref);
    connect(drive.flange, gas.flange);
    connect(gas.heatPort, cond_gw.port_a);
    connect(cond_gw.port_b, wall.port);
    connect(wall.port, cond_wa.port_a);
    connect(cond_wa.port_b, amb.port);
  end FiniteWallForced;

  model FiniteWallFreeMotion
    parameter Modelica.Units.SI.Area A_p = 0.01;
    parameter Modelica.Units.SI.Volume V_c = 0.0005;
    parameter Modelica.Units.SI.Position s_i = 0.05;
    parameter Modelica.Units.SI.Length x_0 = 1e-4;
    parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
    parameter Modelica.Units.SI.AbsolutePressure p_i = 120000.0;
    parameter Modelica.Units.SI.Temperature T_i = 320.0;
    parameter Modelica.Units.SI.Mass m_p = 100.0;
    parameter Modelica.Units.SI.TranslationalSpringConstant k_s = 100.0;
    parameter Modelica.Units.SI.ThermalConductance G_gw = 1.0;
    parameter Modelica.Units.SI.HeatCapacity C_w = 2.0;
    parameter Modelica.Units.SI.ThermalConductance G_a = 0.8;
    final parameter Modelica.Units.SI.Volume V_i = V_c + A_p * s_i;
    final parameter Modelica.Units.SI.AbsolutePressure p_start_fixed_charge = p_i * V_i / (V_i + A_p * x_0);

    inner Modelica.Fluid.System system(g=9.8, p_ambient=p_amb, T_ambient=T_i);
    Modelica.Fluid.Machines.SweptVolume gas(
      redeclare package Medium = Modelica.Media.Air.SimpleAir,
      nPorts=0,
      use_portsData=false,
      use_HeatTransfer=true,
      pistonCrossArea=A_p,
      clearance=V_c,
      massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
      energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
      p_start=p_start_fixed_charge,
      use_T_start=true,
      T_start=T_i);
    Modelica.Mechanics.Translational.Components.Fixed ground(s0=0.0);
    Modelica.Mechanics.Translational.Components.Spring spring(c=k_s, s_rel0=s_i);
    Modelica.Mechanics.Translational.Components.Mass piston(
      m=m_p, L=0.0, s(start=s_i + x_0, fixed=true), v(start=0.0, fixed=true));
    Modelica.Mechanics.Translational.Sources.ConstantForce preload(
      f_constant=-A_p * (p_i - p_amb), useSupport=false);
    Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_gw(G=G_gw);
    Modelica.Thermal.HeatTransfer.Components.HeatCapacitor wall(C=C_w, T(start=T_i, fixed=true));
    Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond_wa(G=G_a);
    Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_i);
  equation
    connect(ground.flange, spring.flange_a);
    connect(spring.flange_b, piston.flange_a);
    connect(preload.flange, piston.flange_a);
    connect(gas.flange, piston.flange_a);
    connect(gas.heatPort, cond_gw.port_a);
    connect(cond_gw.port_b, wall.port);
    connect(wall.port, cond_wa.port_a);
    connect(cond_wa.port_b, amb.port);
  end FiniteWallFreeMotion;

end B2_SweptGas;
