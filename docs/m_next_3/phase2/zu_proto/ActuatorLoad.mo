model ActuatorLoad
  import SI = Modelica.Units.SI;
  model PrescribedStroke
    parameter SI.Length stroke = 0.1;
    parameter SI.Time duration = 2;
    Modelica.Mechanics.Translational.Interfaces.Flange_b drive;
  equation
    drive.s = stroke*(time/duration)^2;
  end PrescribedStroke;

  PrescribedStroke actuator;
  Modelica.Mechanics.Translational.Components.SpringDamper load(c=100, d=5, s_rel0=0);
  Modelica.Mechanics.Translational.Components.Fixed ground;
  SI.Position x;
  SI.Velocity v;
  SI.Energy stored;
  SI.Power inputPower;
  SI.Power dampingLoss;
equation
  connect(actuator.drive, load.flange_b);
  connect(ground.flange, load.flange_a);
  x = load.s_rel;
  v = der(x);
  stored = 0.5*load.c*x^2;
  inputPower = load.flange_b.f*v;
  dampingLoss = load.d*v^2;
end ActuatorLoad;
