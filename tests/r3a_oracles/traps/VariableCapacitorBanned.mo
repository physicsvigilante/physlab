model VariableCapacitorBanned
  parameter Modelica.Units.SI.Voltage V_src = 10.0;
  parameter Modelica.Units.SI.Capacitance C_nom = 0.5;

  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_src);
  Modelica.Electrical.Analog.Basic.VariableCapacitor vcap;
  Modelica.Blocks.Sources.Constant c_sig(k=C_nom);
  Modelica.Electrical.Analog.Basic.Ground gnd;
equation
  connect(src.p, vcap.p);
  connect(vcap.n, gnd.p);
  connect(src.n, gnd.p);
  connect(c_sig.y, vcap.C);
  annotation(
    __multiphysics(
      source="R3a negative trap VariableCapacitorBanned (C-05 / [N§4.2.6])",
      assumptions={"Single defect: VariableCapacitor lacks mechanical flange and is excluded from R3a; A-02 must refuse RF-ALLOWLIST"},
      observables={
        Observable(name="v_cap", expr="vcap.v", unit="V", convention="vcap.p.v - vcap.n.v")
      }),
    experiment(StartTime=0, StopTime=1),
    uses(Modelica(version="4.1.0")));
end VariableCapacitorBanned;
