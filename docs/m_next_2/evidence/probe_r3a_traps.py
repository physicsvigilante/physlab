"""Quick 5-second OMC 1.27.1 runtime probe for R3a contract clauses (init, Goff=0, floating secondary, cap charge sharing)."""
from __future__ import annotations
import json, shutil, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from physlab.omc import prepare_omc_env, msl_preamble, run_mos, read_csv_columns  # noqa: E402
from physlab.registry import load_registry  # noqa: E402

WORK = Path(__file__).resolve().parent / "work_r3a_traps"

MODELS = {
    "CapUninit": """model CapUninit
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=0.01);
  Modelica.Electrical.Analog.Basic.Resistor r(R=10.0, T_ref=300.0, alpha=0.0, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=300.0);
equation
  connect(gnd.p, cap.n); connect(cap.p, r.p); connect(r.n, gnd.p); connect(r.heatPort, amb.port);
  annotation(experiment(StartTime=0, StopTime=0.1));
end CapUninit;""",

    "IndUninit": """model IndUninit
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Basic.Inductor ind(L=0.1);
  Modelica.Electrical.Analog.Basic.Resistor r(R=10.0, T_ref=300.0, alpha=0.0, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=300.0);
equation
  connect(gnd.p, ind.n); connect(ind.p, r.p); connect(r.n, gnd.p); connect(r.heatPort, amb.port);
  annotation(experiment(StartTime=0, StopTime=0.1));
end IndUninit;""",

    "FloatingSecondary": """model FloatingSecondary
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=10.0);
  Modelica.Electrical.Analog.Basic.Transformer tr(L1=0.2, L2=0.2, M=0.1, i1(start=0, fixed=true), i2(start=0, fixed=true));
  Modelica.Electrical.Analog.Basic.Resistor r(R=5.0, T_ref=300.0, alpha=0.0, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=300.0);
equation
  connect(gnd.p, src.n); connect(src.p, tr.p1); connect(tr.n1, gnd.p);
  connect(tr.p2, r.p); connect(r.n, tr.n2);
  connect(r.heatPort, amb.port);
  annotation(experiment(StartTime=0, StopTime=0.1));
end FloatingSecondary;""",

    "CapShareGoff0": """model CapShareGoff0
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Basic.Capacitor c1(C=1.0, v(start=10.0, fixed=true));
  Modelica.Electrical.Analog.Basic.Capacitor c2(C=1.0, v(start=0.0, fixed=true));
  Modelica.Electrical.Analog.Ideal.IdealClosingSwitch sw(Ron=0.1, Goff=0.0, useHeatPort=true);
  Modelica.Blocks.Sources.BooleanStep cmd(startTime=0.1, startValue=false);
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor bath(C=100.0, T(start=300.0, fixed=true));
equation
  connect(gnd.p, c1.n); connect(gnd.p, c2.n);
  connect(c1.p, sw.p); connect(sw.n, c2.p);
  connect(cmd.y, sw.control); connect(sw.heatPort, bath.port);
  annotation(experiment(StartTime=0, StopTime=2.0));
end CapShareGoff0;""",

    "EmfFixed": """model EmfFixed
  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=12.0);
  Modelica.Electrical.Analog.Ideal.IdealClosingSwitch sw(Ron=1e-3, Goff=0.0, useHeatPort=true);
  Modelica.Blocks.Sources.BooleanStep sw_cmd(startTime=0.2, startValue=false);
  Modelica.Electrical.Analog.Basic.Resistor res(R=2.0, T_ref=300.0, alpha=0.004, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Inductor ind(L=0.1, i(start=0.0, fixed=true));
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=0.05);
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=0.8, useSupport=false);
  Modelica.Mechanics.Translational.Components.Mass bar(m=0.5, s(start=0.0, fixed=true), v(start=0.0, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor bath(C=50.0, T(start=300.0, fixed=true));
equation
  connect(gnd.p, src.n); connect(src.p, sw.p); connect(sw_cmd.y, sw.control);
  connect(sw.n, res.p); connect(res.n, ind.p); connect(ind.n, emf.p); connect(emf.n, gnd.p);
  connect(ind.n, cap.p); connect(cap.n, gnd.p);
  connect(emf.flange, bar.flange_a); connect(res.heatPort, bath.port); connect(sw.heatPort, bath.port);
  annotation(experiment(StartTime=0, StopTime=1.0));
end EmfFixed;""",
}

def main():
    env = prepare_omc_env()
    reg = load_registry()
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    for name, src in MODELS.items():
        d = WORK / name
        d.mkdir()
        mo = d / f"{name}.mo"
        mo.write_text(src, encoding="utf-8")
        s = msl_preamble(env.msl_dir, unit_checking=True)
        s += f"loadFile({json.dumps(mo.as_posix())}, uses=false);\n"
        s += f'print("__CHECK__=" + checkModel({name}) + "\\n");\nprint("__ERR0__=" + getErrorString() + "\\n");\n'
        if name in ("CapShareGoff0", "EmfFixed"):
            s += f'simulate({name}, outputFormat="csv", tolerance=1e-8);\nprint("__ERR1__=" + getErrorString() + "\\n");\n'
        else:
            s += f'print("__TRANS__=" + String(translateModel({name})) + "\\n");\nprint("__ERR1__=" + getErrorString() + "\\n");\n'
        proc, wall = run_mos(env, s, d, timeout=120)
        out = proc.stdout + "\n" + proc.stderr
        diags = [l.strip() for l in out.splitlines() if "Warning:" in l or "Error:" in l]
        classified = [reg.classify_warning(x) for x in diags]
        print(f"=== {name} ({wall:.2f}s, rc={proc.returncode}) ===")
        for line in out.splitlines():
            if line.startswith(("__CHECK__", "__TRANS__")):
                print(" ", line[:160])
        for c in classified:
            print(f"  DIAG [{c['id']} / {c['disposition']} / {c['refusal']}]: {c['text'][:140]}")
        csv_p = d / f"{name}_res.csv"
        if name == "CapShareGoff0" and csv_p.is_file():
            cols = read_csv_columns(csv_p)
            e0 = 0.5 * 1.0 * cols["c1.v"][0]**2 + 0.5 * 1.0 * cols["c2.v"][0]**2 + 100.0 * cols["bath.T"][0]
            ef = 0.5 * 1.0 * cols["c1.v"][-1]**2 + 0.5 * 1.0 * cols["c2.v"][-1]**2 + 100.0 * cols["bath.T"][-1]
            print(f"  CapShare: v1_f={cols['c1.v'][-1]:.6f} v2_f={cols['c2.v'][-1]:.6f} dT={cols['bath.T'][-1]-300:.6f} dE={ef-e0:.3e}")

if __name__ == "__main__":
    main()
