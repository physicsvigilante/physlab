"""M-next-2 close-out witnesses (after Gate B at 63617aa): N-1, N-2, N-3, N-5, N-6 and the port-group-scoped A-10b.

    C:\\Users\\samee\\miniconda3\\python.exe -m unittest tests.test_m2_closeout -v

Each witness fails on the Gate-B kernel (63617aa) and passes after the close-out. Live tests run the pinned isolated
OMC 1.27.1 + MSL 4.1.0 sandbox (skipped if omc.exe is absent).
"""
from __future__ import annotations

import ast
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physlab import omc  # noqa: E402
from physlab.ledger import evaluate_refinement  # noqa: E402
from physlab.lint import _Lint, _refs, _tokenize, lint_file, lint_source  # noqa: E402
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


def layer_a_rule_problem(reg, expr):
    """None if `expr` is a relation that Layer A evaluates to a bool (every name bound to 1.0), else the reason.

    Runs the real Layer-A path (`_tokenize`, `_Lint._py`, `_Lint.val` -> `eval_expr`); `_relation` at load is only a
    syntax screen (close-out review CA-2)."""
    stub = types.SimpleNamespace(ex=reg.meta["expr"], reg=reg)
    stub._py = lambda toks: _Lint._py(stub, toks)
    stub._media_call = lambda toks: _Lint._media_call(stub, toks)
    try:
        toks = _tokenize(expr)
    except ValueError as exc:
        return f"Layer A cannot tokenize it: {exc}"
    names = {path for path, _ in _refs(toks)} - {"true", "false"} - set(reg.meta["expr"]["functions"])
    value = _Lint.val(stub, expr, dict.fromkeys(names, 1.0))
    if not isinstance(value, bool):
        return "Layer A does not evaluate it to a bool"

    def relation(n):
        return (isinstance(n, ast.Compare) or (isinstance(n, ast.BoolOp) and all(map(relation, n.values)))
                or (isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not) and relation(n.operand)))
    return None if relation(ast.parse(stub._py(toks), mode="eval").body) else "an and/or operand is not a relation"


class RegistryGuards(unittest.TestCase):
    """Zero-kernel guards on developer-authored registry data (close-out review CA-2, CA-3)."""

    def test_every_rule_is_a_layer_a_relation(self):
        for reg in (REG, load_registry(profile="comparator")):
            for row in reg.classes.values():
                rules = [*row.get("bounds", {}).values(), *row.get("banned", {}).values(),
                         *(r[k] for r in row.get("required_if", []) for k in ("when", "require"))]
                for expr in rules:
                    with self.subTest(row=row["id"], rule=expr):
                        self.assertIsNone(layer_a_rule_problem(reg, expr))
        # The guard discriminates the forms _relation lets through (review CA-2) and accepts Modelica <>.
        for bad in ("R != 0", "R % 2 == 0", "R in (1, 2)", "sin(R) > 0", "L1 * L2 > pow(M, 2)", "L1 > 0 and M"):
            with self.subTest(bad=bad):
                self.assertIsNotNone(layer_a_rule_problem(REG, bad))
        self.assertIsNone(layer_a_rule_problem(REG, "R <> 0"))

    def test_port_groups_are_disjoint_and_cover_their_family(self):
        for row in REG.classes.values():
            groups = row.get("port_groups")
            if not groups:
                continue
            with self.subTest(row=row["id"]):
                grouped = [p for g in groups for p in g]
                self.assertEqual(len(grouped), len(set(grouped)), "port_groups overlap")
                families = {REG.get_connector(p["connector"])["family"] for p in row["ports"] if p["name"] in grouped}
                family_ports = {p["name"] for p in row["ports"] if REG.get_connector(p["connector"])["family"] in families}
                self.assertEqual(set(grouped), family_ports, "a port of a grouped family is outside every group")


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
    BASE = [k * 0.1 for k in range(11)]      # base output step 0.1 s
    FINE = [k * 0.01 for k in range(101)]    # refined output step 0.01 s

    @staticmethod
    def _run(grid, jumps):
        """y sampled on `grid` plus every jump time (duplicated as left/right samples); jumps = {time: value after}."""
        t, y = [], []
        def value(x, right):
            return next((v for tj, v in sorted(jumps.items(), reverse=True) if (tj <= x if right else tj < x)), 0.0)
        for x in sorted({*grid, *jumps}):
            t.append(x)
            y.append(value(x, False))
            if x in jumps:
                t.append(x)
                y.append(value(x, True))
        return {"time": t, "y": y}

    def _ok(self, base_jumps, refined_jumps):
        rep = evaluate_refinement(self._run(self.BASE, base_jumps), self._run(self.FINE, refined_jumps), {"y": "1"},
                                  rtol=1e-6)
        return rep["ok"], rep

    def test_n6_chatter_is_one_episode(self):
        # Ideal-semiconductor chatter: the state toggles at s = 0, where v and i are continuous, so the signal settles
        # by the episode's end. Base: one event at 0.5; refined: three within 0.9 us (window = 1e-5 s here).
        ok, rep = self._ok({0.5: 1.0}, {0.5: 0.0, 0.5000004: 0.0, 0.5000009: 1.0})
        self.assertTrue(ok, rep)
        self.assertLess(rep["event_time_dev"], 1e-6)

    def test_n6_controls_still_refuse(self):
        # Close-out review CA-1 probes and controls: none of these may be collapsed into a pass. Events that carry
        # no jump (value unchanged, like a state event at a kink) isolate the event count and timing logic.
        cases = {
            "extra earlier event (count mismatch)": {0.25: 0.0, 0.5: 1.0},
            "later separate event": {0.5: 1.0, 0.75: 2.0},
            "really shifted event": {0.5003: 1.0},
            "a2 sub-step pulse before the event": {0.45: 1.0, 0.48: 0.0, 0.5: 1.0},
            "a4 chained burst over 0.35 s": {0.15: 0.0, 0.24: 0.0, 0.33: 0.0, 0.42: 0.0, 0.5: 1.0},
            "real jump at the episode's first event": {0.5: 1.0, 0.5000004: 1.0, 0.5000009: 1.0},
        }
        for name, refined in cases.items():
            with self.subTest(case=name):
                self.assertFalse(self._ok({0.5: 1.0}, refined)[0])
        with self.subTest(case="a3 two distinct events, first shifted by 20 ms"):
            self.assertFalse(self._ok({0.45: 0.0, 0.5: 1.0}, {0.47: 0.0, 0.5: 1.0})[0])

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


class RunRootHygiene(unittest.TestCase):
    """N-10 (owner-approved): qualification run roots are removed after a passing class and kept after a failure."""

    def _run_class(self, fail):
        from tests._runroot import RunRootCleanup

        class Probe(RunRootCleanup, unittest.TestCase):
            @classmethod
            def setUpClass(cls):
                cls.root = Path(tempfile.mkdtemp(prefix="runroot-probe-", dir=SANDBOX_ROOT))

            def test_it(self):
                self.assertFalse(fail)

        result = unittest.TestResult()
        unittest.defaultTestLoader.loadTestsFromTestCase(Probe).run(result)
        return Probe.root, result

    def test_root_removed_on_success_kept_on_failure(self):
        root, result = self._run_class(fail=False)
        self.assertTrue(result.wasSuccessful())
        self.assertFalse(root.exists())
        root, result = self._run_class(fail=True)
        self.assertEqual(len(result.failures), 1)
        self.assertTrue(root.exists())  # evidence from a failed run is preserved
        shutil.rmtree(root)


if __name__ == "__main__":
    unittest.main()
