"""M-next-2 Slice B (R3a) Gate-B witnesses (contract C-05, C-07 Gate B).

    C:\\Users\\samee\\miniconda3\\python.exe -m unittest tests.test_r3a_electrical -v

- registry: 17 wave-2 rows (E01-E16, B08), active_wave = 2, Pin/Boolean connector data;
- Neon's independent oracles: every case in benchmarks/r3a/oracles/cases.json runs through run_verified_simulation
  and is judged by tests/r3a_oracles/compare.py, called unchanged (RC-8d);
- Neon's trap battery (tests/r3a_oracles/traps.json) refuses with the expected primary refusal and rule;
- the TranslationalEMF sign chain is exposed in physlab-math/1;
- every R3a row not exercised by a benchmark is admitted, lints, simulates and closes its ledger (smoke controls);
- the zero-Python hypothesis: physlab/*.py is unchanged since the pinned Gate-A head.
Live tests run the pinned isolated OMC 1.27.1 + MSL 4.1.0 sandbox (skipped if omc.exe is absent).
"""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physlab import omc  # noqa: E402
from physlab.lint import lint_file  # noqa: E402
from physlab.omc import SANDBOX_ROOT  # noqa: E402
from physlab.receipt import run_verified_simulation  # noqa: E402
from physlab.registry import load_registry  # noqa: E402
from tests.r3a_oracles.compare import compare  # noqa: E402

HAVE_OMC = omc.DEFAULT_OMC.is_file()
GATE_A = "28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed"
GATE_B = "63617aad750cd2d200271bcab5991f336e17101f"  # pinned Gate-B head (the close-out changes Python after it)
CASES = json.loads((ROOT / "benchmarks/r3a/oracles/cases.json").read_text(encoding="utf-8"))
TRAPS = json.loads((ROOT / "tests/r3a_oracles/traps.json").read_text(encoding="utf-8"))
EA = "Modelica.Electrical.Analog."
REG = load_registry()
WORK = SANDBOX_ROOT / "r3a_electrical"


def run_case(case, run_dir):
    kw = dict(mode=case["mode"], rtol=case.get("rtol", 1e-6), allow_pack=bool(case.get("allow_pack")), run_dir=run_dir,
              registry=REG)
    if case["mode"] == "simulate":
        kw["stop_time"] = case["stop_time"]
    for key in ("intervals", "min_period"):
        if case.get(key) is not None:
            kw[key] = case[key]
    return run_verified_simulation(ROOT / case["model_file"], **kw)


class RegistryR3a(unittest.TestCase):
    def test_rows_and_connectors(self):
        wave2 = {r["id"]: r for r in REG.classes.values() if r["wave"] == 2}
        self.assertEqual(sorted(wave2), sorted([f"W2-E{k:02d}" for k in range(1, 17)] + ["W2-B08"]))
        self.assertTrue(all(r["status"] == "active" for r in wave2.values()))
        self.assertEqual(REG.meta["active_wave"], 2)
        self.assertIn("electrical", REG.meta["energy_families"])
        pin = REG.get_connector("Pin")
        self.assertEqual((pin["status"], pin["reference_required"], pin["flow_units"]), ("active", True, {"i": "A"}))
        self.assertEqual({REG.get_connector(n)["signal_type"] for n in ("BooleanInput", "BooleanOutput")}, {"Boolean"})
        self.assertTrue(REG.get_class(EA + "Basic.Ground")["reference_node"])
        for name in ("Basic.Transformer", "Ideal.IdealTransformer"):
            self.assertEqual(REG.get_class(EA + name)["port_groups"], [["p1", "n1"], ["p2", "n2"]])
        for name in ("Basic.Resistor", "Ideal.IdealClosingSwitch", "Ideal.IdealOpeningSwitch", "Ideal.IdealTwoWaySwitch",
                     "Ideal.IdealDiode"):  # N§4.2.2-3: every Joule element books its loss through a heat port
            row = REG.get_class(EA + name)
            self.assertEqual(row["required_values"], {"useHeatPort": True}, name)
            self.assertEqual(row["ledger"]["D"], "$.LossPower", name)
        for name in ("Basic.Capacitor", "Basic.Inductor", "Basic.Transformer"):  # N§4.2.5: B-07 is the authority
            self.assertEqual(REG.get_class(EA + name)["init"]["required"], [], name)

    def test_wave_gate(self):
        # R3a admission is the active_wave data switch alone: at wave 1 the same rows are refused.
        self.assertTrue(REG.is_admitted(EA + "Basic.Resistor"))
        wave1 = copy.copy(REG)
        wave1.meta = {**REG.meta, "active_wave": 1}
        self.assertFalse(wave1.is_admitted(EA + "Basic.Resistor"))
        self.assertFalse(REG.is_admitted(EA + "Basic.VariableCapacitor"))  # N§4.2.6 exclusion: no row

    def test_zero_python(self):
        # C-05 / [N§4.4]: Slice B is data, models and tests only (Gate-A head to Gate-B head; confirmed at Gate B).
        out = subprocess.run(["git", "diff", "--name-only", GATE_A, GATE_B, "--", "physlab/*.py"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(out.strip(), "")


@unittest.skipUnless(HAVE_OMC, "pinned OMC sandbox not present")
class TrapsR3a(unittest.TestCase):
    def test_trap_battery(self):
        self.assertEqual(len(TRAPS), 11)
        for entry in TRAPS:
            with self.subTest(trap=entry["trap"]):
                self.assertEqual(entry["entry"], "lint")
                rep = lint_file(ROOT / entry["file"], run_layer_b=True, mode="simulate", registry=REG)
                findings = [(f.rule, f.refusal, f.message) for f in rep.findings]
                self.assertEqual(rep.refusal, entry["expected_refusal"], findings)
                self.assertIn(entry["expected_rule"], {f.rule for f in rep.findings if f.refusal == rep.refusal}, findings)


@unittest.skipUnless(HAVE_OMC, "pinned OMC sandbox not present")
class OraclesR3a(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(WORK / "cases", ignore_errors=True)
        cls.results = {}
        for case in CASES:
            run_dir = WORK / "cases" / case["id"]
            receipt = run_case(case, run_dir)
            cls.results[case["id"]] = (receipt, run_dir, compare(case, receipt, run_dir))

    def test_cases_match_independent_oracles(self):
        self.assertEqual(len(CASES), 9)
        for case in CASES:
            with self.subTest(case=case["id"]):
                receipt, _, result = self.results[case["id"]]
                self.assertEqual(receipt["verdict_physical"], "verified", receipt.get("messages"))
                self.assertTrue(result["ok"], result["errors"])

    def test_emf_sign_chain_in_math(self):
        # C-05: the TranslationalEMF sign convention is exposed in physlab-math/1 (eq text and observable chain).
        # These are class-level facts: they do not detect a model wired with reversed polarity (Gate-B review AD-4).
        # Polarity is discriminated by the oracle cases (E3, E5) and, for other models, by G-review on `convention=`.
        for cid in ("E3_SlidingRodPCM", "E5_RailGunLauncher", "E5b_EmfCapCoupled"):
            with self.subTest(case=cid):
                math_doc = json.loads((self.results[cid][1] / "math.json").read_text(encoding="utf-8"))
                # OMC alias elimination picks the representative (emf.i vs -res.i, emf.v vs cap.v), so match the
                # constitutive shape rather than one spelling: f = (+/-)k * <current>, k * vel = <voltage>.
                texts = [e["text"] for e in math_doc["equations"]]
                self.assertTrue(any(t.startswith("emf.f = ") and "emf.k" in t for t in texts), texts)
                self.assertTrue(any(t.startswith("emf.k * emf.vel = ") for t in texts), texts)
                if cid != "E5b_EmfCapCoupled":  # E5b declares no force observable
                    rel = next(r for r in math_doc["observable_relationships"] if r["name"] == "f_elec")
                    self.assertTrue(rel["convention"])
                    self.assertIn({"var": "emf.fElectrical", "target": "emf.f", "sign": -1},
                                  [{k: a[k] for k in ("var", "target", "sign")} for a in rel["alias_chain"]])
                    self.assertTrue(any(eq.startswith("emf.f = ") for eq in rel["defining_equations"]), rel)


HEAD = "\n".join([
    "  parameter Modelica.Units.SI.Temperature T_ref = 300.0;",
    "  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;",
    "  parameter Modelica.Units.SI.Temperature T_amb = 300.0;",
    "  parameter Modelica.Units.SI.Resistance R_a = 4.0;",
    "  parameter Modelica.Units.SI.Resistance R_b = 8.0;",
    "  parameter Modelica.Units.SI.Resistance R_on = 0.01;",
    "  parameter Modelica.Units.SI.Conductance G_off = 1e-6;",
    "  parameter Modelica.Units.SI.Time t_sw = 0.3;",
    "  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);",
    "  Modelica.Electrical.Analog.Basic.Resistor ra(R=R_a, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);",
    "  Modelica.Electrical.Analog.Basic.Resistor rb(R=R_b, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);",
    "  Modelica.Blocks.Sources.BooleanStep ctrl(startTime=t_sw, startValue=false);",
])
TAIL = ('  annotation(__multiphysics(source="Slice B row smoke control", assumptions={{"Ideal lumped elements"}},\n'
        '    observables={{Observable(name="P_rb", expr="rb.LossPower", unit="W", convention="Joule power of rb")}}),\n'
        '    experiment(StartTime=0, StopTime=1), uses(Modelica(version="4.1.0")));\nend {name};\n')
SMOKE = {
    # E06 IdealTransformer, E11 StepVoltage, E14 IdealOpeningSwitch; isolated secondary, shared-ground primary.
    "SmokeIdealTransformer": [
        "  parameter Modelica.Units.SI.Voltage V_step = 6.0;",
        "  parameter Modelica.Units.SI.Voltage V_off = 1.0;",
        "  parameter Modelica.Units.SI.Time t_step = 0.2;",
        "  parameter Real n_turns = 2.0;",
        "  parameter Modelica.Units.SI.Inductance L_m = 1.0;",
        "  Modelica.Electrical.Analog.Sources.StepVoltage src(V=V_step, offset=V_off, startTime=t_step);",
        "  Modelica.Electrical.Analog.Ideal.IdealTransformer xf(n=n_turns, considerMagnetization=false, Lm1=L_m);",
        "  Modelica.Electrical.Analog.Ideal.IdealOpeningSwitch sw(Ron=R_on, Goff=G_off, useHeatPort=true);",
        "  Modelica.Electrical.Analog.Basic.Ground g1;",
        "  Modelica.Electrical.Analog.Basic.Ground g2;",
        "equation",
        "  connect(src.p, ra.p);", "  connect(ra.n, xf.p1);", "  connect(xf.n1, g1.p);", "  connect(src.n, g1.p);",
        "  connect(xf.p2, sw.p);", "  connect(sw.n, rb.p);", "  connect(rb.n, g2.p);", "  connect(xf.n2, g2.p);",
        "  connect(ctrl.y, sw.control);",
        "  connect(ra.heatPort, amb.port);", "  connect(rb.heatPort, amb.port);", "  connect(sw.heatPort, amb.port);",
    ],
    # E09 ConstantCurrent, E12 PulseVoltage, E15 IdealTwoWaySwitch, E05 Transformer with n1 and n2 on one ground.
    "SmokeTwoWaySources": [
        "  parameter Modelica.Units.SI.Voltage V_pulse = 5.0;",
        "  parameter Real width_pct = 50.0;",
        "  parameter Modelica.Units.SI.Time period_p = 0.25;",
        "  parameter Modelica.Units.SI.Voltage V_off = 0.0;",
        "  parameter Modelica.Units.SI.Time t_0 = 0.0;",
        "  parameter Modelica.Units.SI.Current I_src = 0.5;",
        "  parameter Modelica.Units.SI.Inductance L_1 = 0.2;",
        "  parameter Modelica.Units.SI.Inductance L_2 = 0.05;",
        "  parameter Modelica.Units.SI.Inductance M_12 = 0.05;",
        "  parameter Modelica.Units.SI.Current i_0 = 0.0;",
        "  Modelica.Electrical.Analog.Sources.PulseVoltage src(V=V_pulse, width=width_pct, period=period_p, offset=V_off,"
        " startTime=t_0);",
        "  Modelica.Electrical.Analog.Ideal.IdealTwoWaySwitch sw(Ron=R_on, Goff=G_off, useHeatPort=true);",
        "  Modelica.Electrical.Analog.Sources.ConstantCurrent isrc(I=I_src);",
        "  Modelica.Electrical.Analog.Basic.Resistor rc(R=R_a, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);",
        "  Modelica.Electrical.Analog.Basic.Transformer xf(L1=L_1, L2=L_2, M=M_12, i1(start=i_0, fixed=true),"
        " i2(start=i_0, fixed=true));",
        "  Modelica.Electrical.Analog.Basic.Resistor rd(R=R_a, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);",
        "  Modelica.Electrical.Analog.Basic.Resistor re(R=R_b, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);",
        "  Modelica.Electrical.Analog.Basic.Ground g;",
        "equation",
        "  connect(src.p, sw.p);", "  connect(sw.n1, ra.p);", "  connect(sw.n2, rb.p);", "  connect(ra.n, g.p);",
        "  connect(rb.n, g.p);", "  connect(src.n, g.p);", "  connect(ctrl.y, sw.control);",
        "  connect(src.p, rd.p);", "  connect(rd.n, xf.p1);", "  connect(xf.n1, g.p);", "  connect(xf.n2, g.p);",
        "  connect(xf.p2, re.p);", "  connect(re.n, g.p);",
        "  connect(isrc.p, g.p);", "  connect(isrc.n, rc.p);", "  connect(rc.n, g.p);",
        "  connect(sw.heatPort, amb.port);", "  connect(ra.heatPort, amb.port);", "  connect(rb.heatPort, amb.port);",
        "  connect(rc.heatPort, amb.port);", "  connect(rd.heatPort, amb.port);", "  connect(re.heatPort, amb.port);",
    ],
}


@unittest.skipUnless(HAVE_OMC, "pinned OMC sandbox not present")
class RowSmokeR3a(unittest.TestCase):
    """Rows E05 (common ground), E06, E09, E11, E12, E14, E15 are not exercised by an oracle case."""

    def test_unexercised_rows_verify(self):
        folder = WORK / "smoke"
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        for name, body in SMOKE.items():
            with self.subTest(model=name):
                path = folder / f"{name}.mo"
                path.write_bytes((f"model {name}\n{HEAD}\n" + "\n".join(body) + "\n" + TAIL.format(name=name)).encode())
                rec = run_verified_simulation(path, stop_time=1.0, run_dir=folder / name, registry=REG)
                self.assertEqual((rec["verdict_physical"], rec["refusal"]), ("verified", None), rec.get("messages"))
                ledger = rec["ledger"]
                for fam in ("electrical", "thermal", "combined"):
                    self.assertTrue(ledger["first_law"][fam]["ok"], (fam, ledger["first_law"][fam]))
                self.assertFalse(ledger["second_law"]["trivial"])
                self.assertTrue(ledger["second_law"]["closure"]["ok"])

    def test_emf_moving_support(self):
        # E07 with useSupport = true on a free stator mass: the reaction work at the moving support is booked by the
        # transducer's port sums (no support_work key, v1.2 B-6c); momentum is exchanged between rod and stator.
        folder = WORK / "smoke_emf"
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        path = folder / "SmokeEmfSupport.mo"
        path.write_bytes(EMF_SUPPORT.encode())
        rec = run_verified_simulation(path, stop_time=3.0, run_dir=folder / "run", registry=REG)
        self.assertEqual((rec["verdict_physical"], rec["refusal"]), ("verified", None), rec.get("messages"))
        ledger = rec["ledger"]
        for fam in ("electrical", "mechanical", "combined"):
            self.assertTrue(ledger["first_law"][fam]["ok"], (fam, ledger["first_law"][fam]))
        self.assertTrue(all(v["ok"] for v in ledger["momentum"].values()), ledger["momentum"])
        self.assertIn("emf.support | stator.flange_a", ledger["momentum"])
        self.assertAlmostEqual(rec["observables"]["v_rod"]["final"], 1.5, delta=0.01)  # equal masses share p0


EMF_SUPPORT = """model SmokeEmfSupport
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;
  parameter Modelica.Units.SI.Resistance R_a = 4.0;
  parameter Modelica.Units.SI.ElectricalForceConstant k_emf = 2.0;
  parameter Modelica.Units.SI.Mass m_rod = 1.0;
  parameter Modelica.Units.SI.Position s_0 = 0.0;
  parameter Modelica.Units.SI.Velocity v_0 = 3.0;
  parameter Modelica.Units.SI.Position s_st = 0.0;
  parameter Modelica.Units.SI.Velocity v_st = 0.0;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
  Modelica.Electrical.Analog.Basic.Resistor ra(R=R_a, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.TranslationalEMF emf(k=k_emf, useSupport=true);
  Modelica.Mechanics.Translational.Components.Mass rod(m=m_rod, L=0.0, s(start=s_0, fixed=true), v(start=v_0, fixed=true));
  Modelica.Mechanics.Translational.Components.Mass stator(m=m_rod, L=0.0, s(start=s_st, fixed=true), v(start=v_st, fixed=true));
  Modelica.Electrical.Analog.Basic.Ground g;
equation
  connect(emf.flange, rod.flange_a);
  connect(emf.support, stator.flange_a);
  connect(emf.p, ra.p);
  connect(ra.n, g.p);
  connect(emf.n, g.p);
  connect(ra.heatPort, amb.port);
  annotation(__multiphysics(source="Slice B row smoke control", assumptions={"Ideal lumped elements"},
    observables={Observable(name="v_rod", expr="rod.v", unit="m/s", convention="rod velocity")}),
    experiment(StartTime=0, StopTime=3), uses(Modelica(version="4.1.0")));
end SmokeEmfSupport;
"""


if __name__ == "__main__":
    unittest.main()
