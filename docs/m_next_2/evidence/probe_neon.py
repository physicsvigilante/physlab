"""Neon pre-contract scratch probe:
1. Verify dumpXMLDAE(flat, addMathMLCode=false) on X1_rev, F3_rev_att2, X4_rev (TerminateSimulation),
   F4_base (algebraic loop), and a live R3a coupled electromechanical/switched/diode/R(T) circuit.
2. Verify all R3a MSL 4.1.0 class definitions (ports, parameters, defaults, signs, LossPower, external C).
Writes strictly under .physlab_tmp/m_next_2/neon_probe/.
"""
from __future__ import annotations
import json, re, shutil, sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from physlab.omc import prepare_omc_env, msl_preamble, run_mos  # noqa: E402

WORK = Path(__file__).resolve().parent / "work"
SUB = REPO / ".physlab_tmp/r2_runs/submissions/R-mo"
PACK = REPO / "physlab/pack/PhysLab/package.mo"

R3A_MODEL = """model R3aProbe
  parameter Modelica.Units.SI.Voltage V_s = 12.0;
  parameter Modelica.Units.SI.Resistance R0 = 2.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.004;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.HeatCapacity C_th = 50.0;
  parameter Modelica.Units.SI.Capacitance C_e = 0.05;
  parameter Modelica.Units.SI.Inductance L_e = 0.1;
  parameter Modelica.Units.SI.Mass m_bar = 0.5;
  parameter Real k_emf(unit="N/A") = 0.8;
  parameter Modelica.Units.SI.Resistance R_on = 1e-3;
  parameter Modelica.Units.SI.Conductance G_off = 1e-9;
  parameter Modelica.Units.SI.Time t_sw = 0.2;

  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Sources.ConstantVoltage src(V=V_s);
  Modelica.Electrical.Analog.Ideal.IdealClosingSwitch sw(Ron=R_on, Goff=G_off, useHeatPort=true);
  Modelica.Blocks.Sources.BooleanStep sw_cmd(startTime=t_sw, startValue=false);
  Modelica.Electrical.Analog.Basic.Resistor res(R=R0, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Inductor ind(L=L_e, i(start=0.0, fixed=true));
  Modelica.Electrical.Analog.Basic.Capacitor cap(C=C_e, v(start=0.0, fixed=true));
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=k_emf, useSupport=false);
  Modelica.Mechanics.Translational.Components.Mass bar(m=m_bar, s(start=0.0, fixed=true), v(start=0.0, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor bath(C=C_th, T(start=T_i, fixed=true));
equation
  connect(gnd.p, src.n);
  connect(src.p, sw.p);
  connect(sw_cmd.y, sw.control);
  connect(sw.n, res.p);
  connect(res.n, ind.p);
  connect(ind.n, emf.p);
  connect(emf.n, gnd.p);
  connect(ind.n, cap.p);
  connect(cap.n, gnd.p);
  connect(emf.flange, bar.flange_a);
  connect(res.heatPort, bath.port);
  connect(sw.heatPort, bath.port);
  annotation(experiment(StartTime=0, StopTime=1));
end R3aProbe;
"""

R3A_DIODE_TRANS = """model R3aDiodeTrans
  parameter Modelica.Units.SI.Voltage V_amp = 10.0;
  parameter Modelica.Units.SI.Frequency freq = 2.0;
  parameter Modelica.Units.SI.Resistance R_load = 5.0;
  parameter Modelica.Units.SI.Resistance R_on = 1e-3;
  parameter Modelica.Units.SI.Conductance G_off = 1e-9;
  parameter Modelica.Units.SI.Voltage V_knee = 0.0;
  parameter Modelica.Units.SI.Inductance L1 = 0.2;
  parameter Modelica.Units.SI.Inductance L2 = 0.2;
  parameter Modelica.Units.SI.Inductance M12 = 0.1;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;

  Modelica.Electrical.Analog.Basic.Ground gnd;
  Modelica.Electrical.Analog.Sources.SineVoltage src(V=V_amp, f=freq, phase=0.0, offset=0.0, startTime=0.0);
  Modelica.Electrical.Analog.Basic.Transformer tr(L1=L1, L2=L2, M=M12, i1(start=0.0, fixed=true), i2(start=0.0, fixed=true));
  Modelica.Electrical.Analog.Ideal.IdealDiode diode(Ron=R_on, Goff=G_off, Vknee=V_knee, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor load(R=R_load, T_ref=T_amb, alpha=0.0, useHeatPort=true);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(gnd.p, src.n);
  connect(gnd.p, tr.n1);
  connect(gnd.p, tr.n2);
  connect(src.p, tr.p1);
  connect(tr.p2, diode.p);
  connect(diode.n, load.p);
  connect(load.n, gnd.p);
  connect(diode.heatPort, amb.port);
  connect(load.heatPort, amb.port);
  annotation(experiment(StartTime=0, StopTime=0.5));
end R3aDiodeTrans;
"""

def inspect_msl(msl_dir: Path) -> dict:
    classes = [
        "Electrical/Analog/Basic/Ground.mo",
        "Electrical/Analog/Basic/Resistor.mo",
        "Electrical/Analog/Basic/Capacitor.mo",
        "Electrical/Analog/Basic/Inductor.mo",
        "Electrical/Analog/Basic/Transformer.mo",
        "Electrical/Analog/Basic/TranslationalEMF.mo",
        "Electrical/Analog/Ideal/IdealTransformer.mo",
        "Electrical/Analog/Ideal/IdealClosingSwitch.mo",
        "Electrical/Analog/Ideal/IdealOpeningSwitch.mo",
        "Electrical/Analog/Ideal/IdealCommutingSwitch.mo",
        "Electrical/Analog/Ideal/IdealDiode.mo",
        "Electrical/Analog/Sources/ConstantVoltage.mo",
        "Electrical/Analog/Sources/ConstantCurrent.mo",
        "Electrical/Analog/Sources/SineVoltage.mo",
        "Electrical/Analog/Sources/StepVoltage.mo",
        "Electrical/Analog/Sources/PulseVoltage.mo",
        "Electrical/Analog/Sensors/CurrentSensor.mo",
        "Electrical/Analog/Sensors/VoltageSensor.mo",
        "Electrical/Analog/Interfaces/IdealSwitch.mo",
        "Electrical/Analog/Interfaces/IdealSemiconductor.mo",
        "Electrical/Analog/Interfaces/ConditionalHeatPort.mo",
    ]
    out = {}
    for rel in classes:
        p = msl_dir / "Modelica" / rel
        if not p.is_file():
            out[rel] = {"exists": False}
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        out[rel] = {
            "exists": True,
            "has_external": bool(re.search(r'\bexternal\s+"', txt)),
            "extends": re.findall(r"^\s*extends\s+([^;(]+)", txt, re.M),
            "params": re.findall(r"^\s*(?:final\s+)?parameter\s+[^\n;]+;", txt, re.M),
            "eqs": [l.strip() for l in txt.splitlines() if any(k in l for k in ("LossPower", "useHeatPort", "Ron", "Goff", "Vknee", "f =", "v =", "der(", "L1", "n *"))][:12],
        }
    return out

def summarize_dae_xml(xml_path: Path) -> dict:
    root = ET.parse(xml_path).getroot()
    def _var(v):
        av = v.find("attributesValues")
        d = {k: v.attrib[k] for k in ("name", "variability", "type", "fixed", "flow", "comment") if k in v.attrib}
        if av is not None:
            for tag in ("unit", "quantity", "minValue", "maxValue", "initialValue", "fixed"):
                el = av.find(tag)
                if el is not None and "string" in el.attrib:
                    d[tag] = el.attrib["string"].strip('"')
        be = v.find("bindValueExpression")
        if be is not None and "string" in be.attrib:
            d["bind"] = be.attrib["string"]
        return d
    ordered = [_var(v) for v in root.findall("./variables/orderedVariables/variablesList/variable")]
    known = [_var(v) for v in root.findall("./variables/knownVariables/variablesList/variable")]
    alias = [_var(v) for v in root.findall("./variables/aliasVariables/variablesList/variable")]
    eqs = [(e.attrib.get("id"), (e.text or "").strip()) for e in root.findall("./equations/equation")]
    algs = [(a.attrib.get("id"), (a.text or "").strip()) for a in root.findall("./simpleEquations/algorithm")]
    inits = [(e.tag, e.attrib.get("id"), (e.text or "").strip()) for e in root.findall("./initialEquations/*")]
    zcs = [z.attrib.get("string", "") for z in root.findall("./zeroCrossingList/zeroCrossingElement")]
    whens = [(e.tag, (e.text or "").strip()) for e in root.findall("./whenEquations/*")]
    return {
        "bytes": xml_path.stat().st_size,
        "top_tags": [c.tag for c in root],
        "n_ordered": len(ordered), "n_known": len(known), "n_alias": len(alias),
        "n_eqs": len(eqs), "n_simple_algs": len(algs), "n_inits": len(inits),
        "n_zcs": len(zcs), "n_whens": len(whens),
        "eqs": eqs, "simple_algs": algs, "inits": inits, "zcs": zcs, "whens": whens,
        "sample_alias": alias[:15],
        "sample_ordered": ordered[:10],
        "sample_known": [k for k in known if not k["name"].endswith(".T_ref")][:12],
    }

def main():
    env = prepare_omc_env()
    WORK.mkdir(parents=True, exist_ok=True)
    msl_info = inspect_msl(env.msl_dir)
    (WORK / "msl_r3a_inspection.json").write_text(json.dumps(msl_info, indent=2), encoding="utf-8")

    r3a_mo = WORK / "R3aProbe.mo"
    r3a_mo.write_text(R3A_MODEL, encoding="utf-8")
    r3a_dt_mo = WORK / "R3aDiodeTrans.mo"
    r3a_dt_mo.write_text(R3A_DIODE_TRANS, encoding="utf-8")

    cases = [
        ("X1_rev", SUB / "X1/rev/rep1/att1/model.mo", True),
        ("F3_rev_att2", SUB / "F3/rev/rep1/att2/model.mo", False),
        ("X4_rev", SUB / "X4/rev/rep1/att1/model.mo", True),
        ("F4_base", SUB / "F4/base/rep1/att1/model.mo", False),
        ("R3aProbe", r3a_mo, False),
        ("R3aDiodeTrans", r3a_dt_mo, False),
    ]
    report = {}
    for label, mo, use_pack in cases:
        cls = re.search(r"^\s*model\s+(\w+)", mo.read_text(encoding="utf-8"), re.M)[1]
        d = WORK / label
        shutil.rmtree(d, ignore_errors=True)
        s = msl_preamble(env.msl_dir, unit_checking=True)
        if use_pack:
            s += f"loadFile({json.dumps(PACK.as_posix())}, uses=false);\n"
        s += f"loadFile({json.dumps(mo.as_posix())}, uses=false);\n"
        s += f'print("__CHECK__=" + checkModel({cls}) + "\\n");\nprint("__ERR0__=" + getErrorString() + "\\n");\n'
        s += (f'(b_nomath, x_nomath) := dumpXMLDAE({cls}, translationLevel="flat", addOriginalAdjacencyMatrix=false, '
              f'addSolvingInfo=false, addMathMLCode=false, dumpResiduals=false, fileNamePrefix="dae_flat_nomath");\n'
              f'print("__XML__=" + String(b_nomath) + " " + x_nomath + "\\n"); print("__ERR1__=" + getErrorString() + "\\n");\n')
        s += f'buildModel({cls}, outputFormat="csv");\nprint("__ERR2__=" + getErrorString() + "\\n");\n'
        proc, wall = run_mos(env, s, d, timeout=300)
        out = proc.stdout + "\n" + proc.stderr
        (d / "omc.log").write_text(out, encoding="utf-8")
        xml_p = d / "dae_flat_nomath.xml"
        info_p = d / f"{cls}_info.json"
        init_p = d / f"{cls}_init.xml"
        entry = {
            "class": cls, "wall_s": round(wall, 2), "rc": proc.returncode,
            "xml_ok": xml_p.is_file(), "info_ok": info_p.is_file(), "init_ok": init_p.is_file(),
            "errors": [l for l in out.splitlines() if "Error:" in l or "Warning:" in l][:10],
        }
        if xml_p.is_file():
            entry["dae_flat"] = summarize_dae_xml(xml_p)
        if info_p.is_file():
            info = json.loads(info_p.read_text(encoding="utf-8"))
            eqs = info.get("equations", [])
            entry["info_sections"] = sorted({e.get("section", "") for e in eqs if isinstance(e, dict)})
            entry["info_tags"] = sorted({e.get("tag", "") for e in eqs if isinstance(e, dict)})
            entry["info_when_eqs"] = [e for e in eqs if isinstance(e, dict) and e.get("tag") == "when"]
            entry["info_initial_eqs"] = [e for e in eqs if isinstance(e, dict) and e.get("section") == "initial"][:10]
        report[label] = entry
        print(f"{label}: rc={proc.returncode} wall={wall:.2f}s xml={entry['xml_ok']} ({entry.get('dae_flat',{}).get('bytes',0)}B) eqs={entry.get('dae_flat',{}).get('n_eqs')} inits={entry.get('dae_flat',{}).get('n_inits')} algs={entry.get('dae_flat',{}).get('n_simple_algs')} errs={len(entry['errors'])}")
    (WORK / "probe_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
