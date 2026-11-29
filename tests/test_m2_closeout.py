"""M-next-2 close-out witnesses (after Gate B at 63617aa): N-1, N-2, N-3, N-5, N-6 and the port-group-scoped A-10b.

    C:\\Users\\samee\\miniconda3\\python.exe -m unittest tests.test_m2_closeout -v

Each witness fails on the Gate-B kernel (63617aa) and passes after the close-out. Live tests run the pinned isolated
OMC 1.27.1 + MSL 4.1.0 sandbox (skipped if omc.exe is absent).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physlab import omc  # noqa: E402
from physlab.ledger import evaluate_refinement  # noqa: E402
from physlab.lint import lint_file, lint_source  # noqa: E402
from physlab.omc import SANDBOX_ROOT, CacheError  # noqa: E402
from physlab.receipt import extract_equations, run_verified_simulation  # noqa: E402
from physlab.registry import DEFAULT_PATH, load_registry  # noqa: E402

HAVE_OMC = omc.DEFAULT_OMC.is_file()
REG = load_registry()
E4 = ROOT / "benchmarks/r3a/E4_TransformerRectifier.mo"
WORK = SANDBOX_ROOT / "m2_closeout"

XF = """model XfShort
  parameter Modelica.Units.SI.Voltage V_amp = 10.0;
  parameter Modelica.Units.SI.Frequency f_ac = 5.0;
  parameter Modelica.Units.SI.Angle phi_0 = 0.0;
  parameter Modelica.Units.SI.Voltage V_off = 0.0;
  parameter Modelica.Units.SI.Time t_0 = 0.0;
  parameter Modelica.Units.SI.Resistance R_a = 2.0;
  parameter Modelica.Units.SI.Resistance R_b = 10.0;
  parameter Modelica.Units.SI.Temperature T_ref = 300.0;
  parameter Modelica.Units.SI.LinearTemperatureCoefficient alpha_R = 0.0;
  parameter Modelica.Units.SI.Temperature T_amb = 300.0;
{params}
  Modelica.Electrical.Analog.Sources.SineVoltage src(V=V_amp, f=f_ac, phase=phi_0, offset=V_off, startTime=t_0);
  Modelica.Electrical.Analog.Basic.Resistor ra(R=R_a, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  Modelica.Electrical.Analog.Basic.Resistor rb(R=R_b, T_ref=T_ref, alpha=alpha_R, useHeatPort=true);
  {xf}
  Modelica.Electrical.Analog.Basic.Ground g;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);
equation
  connect(src.p, ra.p);
  connect(ra.n, xf.p1);
  connect(src.n, g.p);
  connect(xf.n1, g.p);
  connect(xf.p2, rb.p);
  connect(rb.n, g.p);
  connect(xf.n2, g.p);
{extra}  connect(ra.heatPort, amb.port);
  connect(rb.heatPort, amb.port);
  annotation(__multiphysics(source="close-out A-10b witness", assumptions={{"Ideal lumped elements"}}),
    experiment(StartTime=0, StopTime=1), uses(Modelica(version="4.1.0")));
end XfShort;
"""
XF_ROWS = {
    "Transformer": ("  parameter Modelica.Units.SI.Inductance L_1 = 0.4;\n  parameter Modelica.Units.SI.Inductance L_2 = 0.1;\n"
                    "  parameter Modelica.Units.SI.Inductance M_12 = 0.16;\n  parameter Modelica.Units.SI.Current i_0 = 0.0;",
                    "Modelica.Electrical.Analog.Basic.Transformer xf(L1=L_1, L2=L_2, M=M_12, i1(start=i_0, fixed=true), "
                    "i2(start=i_0, fixed=true));"),
    "IdealTransformer": ("  parameter Real n_turns = 2.0;",
                         "Modelica.Electrical.Analog.Ideal.IdealTransformer xf(n=n_turns, considerMagnetization=false, Lm1=1.0);"),
}


class PortGroupSelfShort(unittest.TestCase):
    def test_a10b_is_scoped_per_winding(self):
        # B-5 closed: no self_short_ok on the transformer rows; n1-n2 on one ground passes, a shorted winding is refused.
        for name in ("Basic.Transformer", "Ideal.IdealTransformer"):
            self.assertNotIn("self_short_ok", REG.get_class("Modelica.Electrical.Analog." + name))
        for row, (params, decl) in XF_ROWS.items():
            with self.subTest(row=row):
                shared = lint_source(XF.format(params=params, xf=decl, extra=""), run_layer_b=False)
                self.assertTrue(shared.ok, shared.findings)
                short = lint_source(XF.format(params=params, xf=decl, extra="  connect(xf.p1, xf.n1);\n"), run_layer_b=False)
                self.assertEqual(short.refusal, "RF-PORT", short.findings)
                self.assertTrue(any(f.rule == "A-10b" and "xf" in f.message for f in short.findings), short.findings)


class RuleExpressions(unittest.TestCase):
    def _load_with(self, old, new):
        text = DEFAULT_PATH.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "allowlist.toml"
            path.write_text(text.replace(old, new), encoding="utf-8")
            return load_registry(path)

    def test_n5_malformed_rule_fails_closed_at_load(self):
        bound = 'M = "L1 * L2 > M ^ 2"'
        self.assertIsNotNone(self._load_with(bound, bound))  # control: the shipped spelling loads
        for bad in ('M = "L1 * L2 > M ** 2"', 'M = "L1 * L2 >"', 'M = "M"'):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, "malformed rule expression"):
                    self._load_with(bound, bad)
        with self.assertRaisesRegex(ValueError, "malformed rule expression"):
            self._load_with('{ when = "m == 0", require = "T0fixed == false" }', '{ when = "m == 0", require = "T0fixed =" }')


class DatumOrder(unittest.TestCase):
    def test_n1_multi_family_messages_are_hash_seed_independent(self):
        script = r"""
import copy, sys
sys.path.insert(0, sys.argv[1])
from physlab.lint import lint_source
from physlab.registry import load_registry
reg = copy.deepcopy(load_registry())
ledger = {"role": "transfer", **{k: "0" for k in ("E", "S", "W_in", "S_in", "W_amb", "W_exp", "D", "U_unacc", "sigma")}}
for fam in ("famA", "famB", "famC"):
    c = {"name": fam, "path": "T." + fam, "family": fam, "status": "active", "potential": ["v"], "flow": ["i"],
         "reference_required": True, "energy_families": []}
    reg.connectors[c["path"]] = reg.connectors_by_short[fam] = c
# One floating instance, no connect(): the island order is exactly the per-family iteration order inside DATUM-REF.
ports = [{"name": f"{f}{k}", "connector": f, "must_connect": False} for f in ("famA", "famB", "famC") for k in (1, 2)]
reg.classes["T.Multi"] = {"path": "T.Multi", "id": "T-M", "tier": "E", "wave": 1, "status": "active", "ledger": ledger,
                          "ports": ports}
src = "model M\n  T.Multi a;\nequation\nend M;\n"
rep = lint_source(src, registry=reg, run_layer_b=False, strict_trace=False)
print([f.message for f in rep.findings if "DATUM-REF" in f.message])
"""
        outs = set()
        for seed in ("0", "1", "2", "3", "4", "5", "6", "7"):
            env = {**os.environ, "PYTHONHASHSEED": seed}
            out = subprocess.run([sys.executable, "-c", script, str(ROOT)], capture_output=True, text=True, env=env)
            self.assertEqual(out.returncode, 0, out.stderr)
            outs.add(out.stdout.strip())
        self.assertEqual(len(outs), 1, outs)
        self.assertEqual(next(iter(outs)).count("DATUM-REF"), 3)


class RefinementEventPairing(unittest.TestCase):
    @staticmethod
    def _run(grid, events, jump_at):
        """Samples of y = (t > jump_at) on `grid`, with each event time duplicated (left, right sample)."""
        t, y = [], []
        for x in sorted({*grid, *events}):
            t.append(x)
            y.append(1.0 if x > jump_at else 0.0)
            if x in events:
                t.append(x)
                y.append(1.0 if x >= jump_at else 0.0)
        return {"time": t, "y": y}

    def test_n6_chatter_within_one_base_step_is_one_episode(self):
        # Ideal-semiconductor chatter: the state toggles at s = 0, where v and i are continuous, so the signal is
        # settled by the episode's end. Base: one event at 0.5; refined: three within 0.9 us (one base step = 0.1).
        base = self._run([k * 0.1 for k in range(11)], {0.5}, 0.5)
        chatter = {0.5, 0.5000004, 0.5000009}
        refined = self._run([k * 0.01 for k in range(101)], chatter, 0.5000009)
        rep = evaluate_refinement(base, refined, {"y": "1"}, rtol=1e-6)
        self.assertTrue(rep["ok"], rep)
        self.assertLess(rep["event_time_dev"], 1e-6)
        # Controls: a second, separate event (more than one base step later) is still a count mismatch, and an
        # episode whose timing really differs is still refused.
        late = self._run([k * 0.01 for k in range(101)], {0.5, 0.75}, 0.5)
        self.assertFalse(evaluate_refinement(base, late, {"y": "1"}, rtol=1e-6)["ok"])
        shifted = self._run([k * 0.01 for k in range(101)], {0.5003}, 0.5003)
        self.assertFalse(evaluate_refinement(base, shifted, {"y": "1"}, rtol=1e-6)["ok"])

    @unittest.skipUnless(HAVE_OMC, "pinned OMC sandbox not present")
    def test_n6_e4_in_bound_goff_verifies(self):
        # Gate-B review AD-1: G_off = 5e-6 (inside [0, 1e-5]) chattered at the 0.199 s diode turn-off (base 8 events,
        # refined 10) and was refused RF-REFINEMENT (event_time_dev 0.2008 s).
        run_dir = WORK / "e4_goff_5e-6"
        shutil.rmtree(run_dir, ignore_errors=True)  # a pinned run_dir must be fresh
        rec = run_verified_simulation(E4, stop_time=0.6, min_period=0.05, overrides={"G_off": 5e-6},
                                      run_dir=run_dir, registry=REG)
        self.assertEqual((rec["verdict_physical"], rec["refusal"]), ("verified", None), rec["refinement"])
        self.assertLess(rec["refinement"]["event_time_dev"], 1e-6)


class ToolchainContainment(unittest.TestCase):
    def test_n3_extract_equations_work_dir_is_contained(self):
        outside = Path(tempfile.mkdtemp(prefix="physlab-outside-"))
        try:
            res = extract_equations(E4, work_dir=outside, registry=REG)
            self.assertEqual((res["ok"], res["refusal"]), (False, "RF-TOOLCHAIN"))
            self.assertEqual(list(outside.iterdir()), [])
        finally:
            shutil.rmtree(outside, ignore_errors=True)  # on a failing kernel, equations-* lands here

    @unittest.skipUnless(HAVE_OMC, "pinned OMC sandbox not present")
    def test_n2_malformed_init_xml_is_a_layer_b_toolchain_refusal(self):
        with mock.patch("physlab.lint.read_init_xml_values", side_effect=CacheError("E4_init.xml is unreadable")):
            rep = lint_file(E4, run_layer_b=True, mode="simulate", registry=REG)
        self.assertEqual(rep.refusal, "RF-TOOLCHAIN", rep.findings)
        self.assertTrue(any(f.rule == "B-01" and "unreadable" in f.message for f in rep.findings), rep.findings)


if __name__ == "__main__":
    unittest.main()
