"""Run with python -m unittest discover -s tests or pytest."""
from __future__ import annotations

import cmath
import hashlib
import json
import math
import re
import sys
import tempfile
import unittest
from dataclasses import dataclass, field
from importlib.util import find_spec
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from physlab.ledger import (
    delta_series, eval_expression, evaluate_ledger, evaluate_observables,
    evaluate_refinement, event_split_indices, stieltjes_split, trapz_split,
)
from physlab.omc import SANDBOX_ROOT, prepare_omc_env, read_csv_columns, simulate_model
from physlab.receipt import _native_run, canonical_json, run_verified_simulation, write_receipt
from tests._runroot import RunRootCleanup  # noqa: E402
from scripts.r1a_runtime_probes import run_omc_probes

FIXTURES = Path(__file__).resolve().parents[1] / "benchmarks" / "r1a" / "w1_compose"
MERGED = find_spec("physlab.lint") is not None and find_spec("physlab.registry") is not None


@dataclass
class FixtureReport:
    parsed: object
    ok: bool = True
    refusal: str | None = None
    rows_used: list = field(default_factory=list)
    warnings_classified: list = field(default_factory=list)
    layer_status: dict = field(default_factory=lambda: {"fallback": "native qualification only"})
    findings: list = field(default_factory=list)


class FixtureRegistry:
    sha256 = None

    def get_class(self, _):
        return {"overridable": ["d", "G", "Gr", "Q_flow"]}

    def classify_warning(self, line):
        disposition = "record" if "alias variables with redundant start" in line else "fatal"
        return {"text": line.strip(), "disposition": disposition}


def fixture_parse(path):
    """Extract known fixture structure while the production parser branch is pending."""
    source = path.read_text(encoding="utf-8")
    return SimpleNamespace(
        name=re.search(r"\bmodel (\w+)", source)[1], experiment={},
        connections=[tuple(part.strip() for part in m) for m in re.findall(r"\bconnect\(([^,]+),([^\)]+)\)", source)],
        trace={"observables": [dict(name=n, unit=u, expr=e) for n, e, u in re.findall(
            r'Observable\(name="([^"]+)", expr="([^"]+)", unit="([^"]+)"\)', source)]},
        components=[
            SimpleNamespace(name=name, type_path=typ, array_size=None,
                            modifiers=dict(re.findall(r"(\w+)\s*=\s*(\w+)", mods)))
            for typ, name, mods in re.findall(r"^\s*(?:inner )?(Modelica\.(?!Units)[\w.]+) (\w+)\(([^;]+)\);", source, re.M)
        ],
    )


def fixture_interfaces():
    lint = ModuleType("physlab.lint")
    registry = ModuleType("physlab.registry")
    lint.lint_file = lambda path, **_: FixtureReport(fixture_parse(path))
    registry.load_registry = FixtureRegistry
    registry.eval_expr = eval_expression
    return patch.dict(sys.modules, {"physlab.lint": lint, "physlab.registry": registry})


def registry_for_tests():
    if MERGED:
        from physlab.registry import load_registry

        return load_registry(profile="comparator")  # M-next-2 C-02.6 (RC-4c): Tier C lives in comparator.toml
    return FixtureRegistry()


class LedgerMath(unittest.TestCase):
    def test_event_sides_and_large_jump_marker(self):
        t = [0., 1., 1., 2., 20., 21.]
        cuts = event_split_indices(t, [4])
        self.assertEqual(cuts, [2, 4])
        self.assertEqual(trapz_split(t, [2, 2, 5, 5, 10, 10], cuts), [0, 2, 2, 7, 7, 17])
        self.assertEqual(stieltjes_split([1] * len(t), [0, 1, 10, 11, 14, 15], cuts), [0, 1, 1, 2, 2, 3])
        self.assertEqual(delta_series([5, 6, 3]), [0, 1, -2])
        self.assertEqual(eval_expression("1e-3 + sqrt($.x^2)", {"$.x": [-2, 3]}), [2.001, 3.001])
        with self.assertRaises((ValueError, KeyError)):
            eval_expression("__import__('os')", {})

    def test_refinement_preserves_both_event_sides_and_cutoff(self):
        def trajectory(event, right, stop):
            return {"time": [0., 0.5, event, event, 1.5, stop], "x": [1., 1., 1., right, right, right]}

        base = trajectory(1., 4., 2.)
        match = evaluate_refinement(base, trajectory(1.000001, 4., 2.), {"x": "K"})
        self.assertTrue(match["ok"])
        wrong = evaluate_refinement(base, trajectory(1.000001, 5., 2.), {"x": "K"})
        self.assertEqual(wrong["refusal"], "RF-REFINEMENT")
        self.assertFalse(evaluate_refinement(base, trajectory(1.000001, 4., 2.01), {"x": "K"})["ok"])

    def test_second_law_detects_reversed_transfer(self):
        conductor = SimpleNamespace(name="link", type_path="Modelica.Thermal.HeatTransfer.Components.ThermalConductor",
                                   array_size=None)
        parsed = SimpleNamespace(components=[conductor], connections=[])
        cols = {"time": [0., 1.], "link.port_a.Q_flow": [-1., -1.],
                "link.port_b.Q_flow": [1., 1.], "link.Q_flow": [-1., -1.],
                "link.port_a.T": [310., 310.], "link.port_b.T": [290., 290.]}
        reg = registry_for_tests()
        report = evaluate_ledger(parsed, reg, cols)
        self.assertEqual(report["refusal"], "RF-LEDGER-ENTROPY")
        # S1 regression: long horizon (1e5 s) must not hide a pointwise negative sigma (W/K).
        long_cols = {"time": [0., 5e4, 1e5], "link.port_a.Q_flow": [1., 1., -0.5],
                     "link.port_b.Q_flow": [-1., -1., 0.5], "link.Q_flow": [1., 1., -0.5],
                     "link.port_a.T": [310., 310., 310.], "link.port_b.T": [290., 290., 290.]}
        self.assertEqual(evaluate_ledger(parsed, reg, long_cols)["refusal"], "RF-LEDGER-ENTROPY")

    def test_canonical_digest_and_force_sign(self):
        a = {"schema": "mp-receipt/1", "answer": 3.125, "created_at": "ignored"}
        b = {"answer": 3.125, "created_at": "also ignored", "schema": "mp-receipt/1"}
        self.assertEqual(canonical_json(a), canonical_json(b))
        SANDBOX_ROOT.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SANDBOX_ROOT) as tmp:
            path = Path(tmp) / "receipt.json"
            digest = write_receipt(a, path)
            self.assertEqual(digest, hashlib.sha256(canonical_json(b).encode()).hexdigest())
            self.assertEqual(json.loads(path.read_bytes())["receipt_sha256"], digest)
        parsed = fixture_parse(FIXTURES / "B2_FiniteWallFreeMotion.mo")
        parsed.trace["observables"] = [{"name": "force", "unit": "N", "expr": "preload.f"}]
        observed = evaluate_observables(parsed, registry_for_tests(), {"time": [0.], "preload.f": [200.]},
                                        {"preload.f_constant": -200.})
        self.assertEqual(observed["force"]["values"], [-200.])


class NativeQualification(RunRootCleanup, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = prepare_omc_env()
        cls.registry = registry_for_tests()
        cls.root = Path(tempfile.mkdtemp(prefix="qualification-", dir=SANDBOX_ROOT))
        if not MERGED:
            cls.enterClassContext(fixture_interfaces())

    def qualify(self, model, case, stop, period=None, overrides=None, profile="teach"):
        root = self.root / case
        # Keep the final forced cycle boundaries on the native output grid.
        count = 8 * math.ceil(stop * 100 / (period * 8)) if model == "B2_FiniteWallForced" else None
        receipt = run_verified_simulation(FIXTURES / f"{model}.mo", profile=profile, stop_time=stop,
            rtol=1e-8, min_period=period, intervals=count,
            overrides=overrides, work_dir=root, omc_env=self.env,
            registry=self.registry)
        folder = next(root.iterdir())
        self.assertEqual(json.loads((folder / "receipt.json").read_bytes()), receipt)
        self.assertEqual(receipt["receipt_sha256"], hashlib.sha256(canonical_json(receipt).encode()).hexdigest())
        self.assertEqual(receipt["verdict_physical"], "verified", (case, receipt.get("ledger"), receipt["messages"]))
        self.assertEqual(receipt["verdict_lesson"], "pending_review")
        self.assertEqual(receipt["verdict"], "accepted")
        self.assertTrue(receipt["refinement"]["ok"])
        self.assertEqual(receipt["ledger"]["gate"], "refined")
        self.assertTrue(receipt["ledger"]["ok"])
        self.assertGreaterEqual(receipt["ledger"]["second_law"]["sigma_min"], -1e-10)
        self.assertLessEqual(receipt["run"]["termination"]["t"], stop)
        for override in receipt["overrides"]:
            self.assertEqual(override["base"], override["refined"])
            self.assertAlmostEqual(override["requested"], override["read_back"])
        cols = read_csv_columns(folder / "refined" / f"{model}_res.csv")
        return receipt, cols

    def record(self, case, receipt, **metrics):
        ledger = receipt["ledger"]
        result = {
            **metrics, "refinement": receipt["refinement"]["max_rel_dev"],
            "event_time_dev_s": receipt["refinement"]["event_time_dev"],
            "energy_residual_j": {k: x["max_abs_residual"] for k, x in ledger["first_law"].items()},
            "mass_residual_kg": {k: x["max_abs_residual"] for k, x in ledger["mass"].items()},
            "momentum_residual": max((x["max_abs_residual"] for x in ledger["momentum"].values()), default=0),
            "entropy_residual_j_per_k": ledger["second_law"]["closure"]["max_abs_residual"],
            "sigma_min": ledger["second_law"]["sigma_min"],
        }
        print(f"{case}: {json.dumps(result, sort_keys=True)}", flush=True)

    def test_b1_mechanical_thermal(self):
        temperatures = {}
        for case, d, G, Gr in (("adiabatic", 2, 0, 0), ("conduction", 2, .2, 0),
                               ("radiation", 2, .2, .15), ("increased_damping", 3, .2, .15),
                               ("undamped", 0, .2, .15)):
            with self.subTest(case=case):
                decay = d / 4
                w = math.sqrt(4 - decay**2)
                cooling = (G + 4 * Gr * 5.670374419e-8 * 302**3) / 2
                shortest = min(math.tau / w, 1 / decay if decay else math.inf,
                               1 / cooling if cooling else math.inf)
                receipt, cols = self.qualify("B1_DampedThermal", case, 20., shortest,
                    {"d_damp": d, "G_cond": G, "Gr_rad": Gr})
                t, x, T = (cols[k] for k in ("time", "body.s", "cap.T"))
                exact = [math.exp(-decay*t0) * (math.cos(w*t0) + decay/w*math.sin(w*t0)) for t0 in t]
                err = max(abs(a-b) for a, b in zip(x, exact))
                self.assertLess(err, 2e-6)
                alpha = G/2

                def modal(t0, cooling):
                    modes = [(-2*decay, 1.), (complex(-2*decay, 2*w), -0.5),
                             (complex(-2*decay, -2*w), -0.5)]
                    response = sum(c * ((cmath.exp(m*t0)-cmath.exp(-cooling*t0))/(m+cooling)
                        if m+cooling else t0*cmath.exp(m*t0)) for m, c in modes)
                    return 300 + d * (4/w)**2 * response.real / 4

                upper = [modal(t0, alpha + 2*Gr*5.670374419e-8*300**3) for t0 in t]
                lower = [modal(t0, alpha + 2*Gr*5.670374419e-8*302**3) for t0 in t]
                self.assertTrue(all(lo - 3e-6 <= y <= hi + 3e-6 for lo, y, hi in zip(lower, T, upper)))
                temperatures[case] = T[-1]
                self.record(case, receipt, x_error_m=err, final_temperature_k=T[-1],
                            max_upper_envelope_gap_k=max(abs(a-b) for a,b in zip(upper,T)))
        self.assertLess(temperatures["radiation"], temperatures["conduction"])

    def test_b2_closed_gas(self):
        air_r = 8.31446261815324 / .0289651159
        gamma = 1005.45 / (1005.45 - air_r)
        initial_v, initial_t, initial_p, area = .001, 320., 120000., .01
        cg = initial_p * initial_v / (air_r * initial_t) * (1005.45 - air_r)
        a, d = 1 / cg, 1.8 / 2
        shortest_thermal = 2 / (a + d + math.sqrt((a - d)**2 + 2 / cg))
        shortest_mechanical = math.tau * math.sqrt(100 / (100 + gamma * initial_p * area**2 / initial_v))
        forces = {}
        for case, model, stop, overrides in [
            ("adiabatic_gas", "AdiabaticPiston", 4*math.pi, None),
            ("ambient_plus_10kpa", "AdiabaticPiston", 4*math.pi, {"p_amb": 110000.}),
            ("isothermal_gas", "IsothermalPiston", 4*math.pi, None),
            ("finite_wall_forced", "FiniteWallForced", 16*math.pi, None),
            ("finite_wall_free", "FiniteWallFreeMotion", 30., None),
        ]:
            with self.subTest(case=case):
                period = math.tau
                if model.startswith("FiniteWall"):
                    period = shortest_thermal
                if model == "FiniteWallFreeMotion":
                    period = min(period, shortest_mechanical)
                receipt, cols = self.qualify("B2_" + model, case, stop, period, overrides, "comparator")
                t, s, p, T, f = (cols[k] for k in ("time", "gas.flange.s", "gas.medium.p",
                                                    "gas.medium.T", "gas.flange.f"))
                metrics = {}
                if model in {"AdiabaticPiston", "IsothermalPiston"}:
                    exponent = gamma if model == "AdiabaticPiston" else 1.
                    compression = [initial_v / (.0005 + area * x) for x in s]
                    metrics["pressure_rel_err"] = max(abs(p0 / initial_p - ratio**exponent) for p0, ratio in zip(p, compression))
                    metrics["temperature_err_k"] = max(abs(y - initial_t * ratio**(exponent-1)) for y, ratio in zip(T, compression))
                    self.assertLess(metrics["pressure_rel_err"], 2e-6)
                    self.assertLess(metrics["temperature_err_k"], 1e-4)
                    forces[case] = f[0]
                elif model == "FiniteWallForced":
                    i = min(range(len(t)), key=lambda i: abs(t[i] - 14*math.pi))
                    cycle = stieltjes_split(f[i:], s[i:], event_split_indices(t[i:]))[-1]
                    z = cg*1j + (2j+.8)/(2j+1.8)
                    expected = math.pi * 1e-8 * (initial_p**2 * area**2 / initial_t * 1j / z).imag
                    metrics["cycle_work_j"] = cycle
                    metrics["cycle_work_rel_err"] = abs(cycle/expected-1)
                    self.assertLess(metrics["cycle_work_rel_err"], 2e-3)
                else:
                    metrics["final_amplitude_m"] = max(abs(x-.05) for x, time in zip(s, t) if time > 25)
                    self.assertLess(metrics["final_amplitude_m"], 5e-6)
                    self.assertAlmostEqual(receipt["observables"]["force"]["initial"], -200.)
                self.record(case, receipt, **metrics)
        self.assertAlmostEqual(forces["ambient_plus_10kpa"] - forces["adiabatic_gas"], 100.)

    def test_b3_hydraulic_thermal(self):
        for case, area, heat, comparator in (("draining_fhf", .002, 2000., False),
            ("draining_area_x1_25", .0025, 2000., False), ("draining_heat_x2", .002, 4000., False),
            ("draining_fluid", .002, 0., True)):
            with self.subTest(case=case):
                model = "B3_DrainingTankFluidComparator" if comparator else "B3_DrainingTankFHF"
                overrides = {} if comparator else {"a_orf": area, "P_h": heat}
                receipt, cols = self.qualify(model, case, 200., overrides=overrides,
                    profile="comparator" if comparator else "teach")
                t, h = cols["time"], cols["tank.level"]
                k = .6*area/.5 * math.sqrt(9.8/2)
                cutoff = .5/k
                h_err = max(abs(y-(1-k*x)**2) for x, y in zip(t,h))
                self.assertLess(h_err, 1e-6)
                self.assertLess(abs(t[-1]-cutoff), 3e-5)
                self.assertEqual(receipt["run"]["termination"]["reason"], "TerminateSimulation")
                metrics = {"height_error_m": h_err, "cutoff_error_s": abs(t[-1]-cutoff)}
                if comparator:
                    self.assertGreater(receipt["ledger"]["named_terms"]["U_unacc"], 0.)
                else:
                    T = cols["tank.T"]
                    metrics["temperature_error_k"] = max(abs(y-293.15-heat/(995.586*.5*4184*k)
                        *(1/(1-k*x)-1)) for x, y in zip(t,T))
                    self.assertLess(metrics["temperature_error_k"], 1e-5)
                    self.assertAlmostEqual(cols["valve.T"][0]-T[0], 9.8/4184., places=9)
                self.record(case, receipt, **metrics)
        for pressure in (100000., 80000.):
            with self.subTest(pressure=pressure):
                receipt, cols = self.qualify("B3_HeatedPipeFHF", f"pipe_{pressure:g}", 10.,
                    overrides={"dp_drive": pressure})
                q = pressure/1e8
                exact = 293.15 + (500+q*pressure)/(995.586*q*4184.+20)
                qe, te = abs(cols["pipe.V_flow"][-1]-q), abs(cols["pipe.T"][-1]-exact)
                self.assertLess(qe, 1e-10)
                self.assertLess(te, 1e-8)
                self.record(f"pipe_{pressure:g}", receipt, flow_error_m3_s=qe, outlet_error_k=te)

    def test_override_readback_refuses_disagreement(self):
        def mismatch(*args, **kwargs):
            cols, init, echoes, units, run = _native_run(*args, **kwargs)
            echoes["d_damp"] = 2.
            return cols, init, echoes, units, run

        with patch("physlab.receipt._native_run", mismatch):
            receipt = run_verified_simulation(FIXTURES / "B1_DampedThermal.mo", stop_time=.1,
                overrides={"d_damp": 3.}, work_dir=self.root, omc_env=self.env, registry=self.registry)
        self.assertEqual(receipt["refusal"], "RF-TOOLCHAIN")
        self.assertIn("Override read-back disagrees", receipt["messages"][-1]["text"])

    def test_t22_single_port_bypass_and_junction_entropy(self):
        path = self.root / "SinglePortBypass.mo"
        c = "Modelica.Thermal.FluidHeatFlow.Components"
        b = "Modelica.Thermal.FluidHeatFlow.Sources.Ambient"
        water = "Modelica.Thermal.FluidHeatFlow.Media.Water()"
        pressure = 995.6 * 9.8
        pipe = ("medium=" + water + ", m=0, T0=300, T0fixed=false, useHeatPort=false, "
                "frictionLoss=1, final tapT=1, g=9.8, h_g=0, V_flowLaminar=0.002, V_flowNominal=0.004")
        source = f"""model SinglePortBypass
  {b} cold(medium={water}, constantAmbientPressure={2*pressure}, constantAmbientTemperature=290);
  {b} hot(medium={water}, constantAmbientPressure={2*pressure}, constantAmbientTemperature=310);
  {b} sink(medium={water}, constantAmbientPressure=0, constantAmbientTemperature=293.15);
  {c}.Pipe fromCold({pipe}, dpLaminar=2e5, dpNominal=4e5);
  {c}.Pipe fromHot({pipe}, dpLaminar=2e5, dpNominal=4e5);
  {c}.Pipe outgoing({pipe}, dpLaminar=1e5, dpNominal=2e5);
  {c}.OpenTank tank(medium={water}, ATank=0.5, hTank=2, pAmbient=0, g=9.8,
    useHeatPort=false, T0=293.15, T0fixed=true, level(start=1, fixed=true));
equation
  connect(cold.flowPort, fromCold.flowPort_a);
  connect(hot.flowPort, fromHot.flowPort_a);
  connect(fromCold.flowPort_b, tank.flowPort);
  connect(fromHot.flowPort_b, tank.flowPort);
  connect(tank.flowPort, outgoing.flowPort_a);
  connect(outgoing.flowPort_b, sink.flowPort);
end SinglePortBypass;
"""
        path.write_text(source, encoding="utf-8")
        cols, init, *_ = _native_run(self.env, self.registry, [path], path.stem, self.root / "bypass",
                                    0., 1., 5000, 1e-9, .0002, {}, [])
        scope = {**init, **{k: v[0] for k, v in cols.items()}}
        self.assertAlmostEqual(scope["tank.flowPort.m_flow"], 0., places=10)
        self.assertGreater(scope["outgoing.V_flow"], 1e-4)
        self.assertAlmostEqual(scope["tank.T"], 293.15, places=9)
        ledger = evaluate_ledger(fixture_parse(path), self.registry, cols, init)
        self.assertTrue(ledger["ok"], ledger)
        sigma = ledger["second_law"]["sigma_by_transfer"]
        junction = next(v for k, v in sigma.items() if " | " in k)
        self.assertGreater(junction, 0.)

    def test_equilibrium_is_stationary_and_disclaims_uniqueness(self):
        for file, physical, fidelity in (("B3_HeatedPipeFHF", "verified", "failed"),
                                         ("B1_DampedThermal", "refused", None)):
            with self.subTest(file=file):
                receipt = run_verified_simulation(FIXTURES / f"{file}.mo", mode="equilibrium",
                    work_dir=self.root, omc_env=self.env, registry=self.registry, lesson_fidelity=fidelity)
                self.assertEqual(receipt["verdict_physical"], physical, receipt["messages"])
                self.assertFalse(receipt["run"]["uniqueness_claimed"])
                self.assertEqual(receipt["verdict"], "refused")
                if physical == "verified":
                    self.assertEqual(receipt["run"]["termination"]["t"], 0.)
                    self.assertEqual(receipt["verdict_lesson"], "failed")
                    self.assertEqual(receipt["refusal"], "RF-TRACE")

    def test_runtime_traps_and_medium(self):
        probes = run_omc_probes(self.env)
        self.assertTrue(probes["simpleair_setState_psX_p08_bug_confirmed"])
        self.assertLess(probes["simpleair_setState_phX_p08_err"], 1e-9)
        self.assertIn("INCONSISTENT", probes["api_stdout"])
        cases = (
            ("K3", "B1_DampedThermal", "useHeatPort=true", "useHeatPort=false", 2.,
             "  connect(damper.heatPort, cap.port);\n"),
            ("K11", "B3_DrainingTankFHF", "frictionLoss=1.0", "frictionLoss=0.0", 4., ""),
            ("T23", "B3_HeatedPipeFHF", "final tapT=1.0", "tapT=1.0", 1., ""),
        )
        for trap, model, old, new, stop, remove in cases:
            with self.subTest(trap=trap):
                path = self.root / f"{model}.mo"
                source = (FIXTURES / path.name).read_text().replace(old, new, 1)
                path.write_text(source.replace(remove, "") if remove else source, encoding="utf-8")
                if trap == "T23":
                    res = simulate_model(self.env, [path], model, self.root / trap,
                                         stop_time=stop, number_of_intervals=500, tolerance=1e-9)
                    self.assertFalse(res.ok)
                    self.assertRegex(res.stdout + res.stderr, r"(?i)inf|nan|division by zero")
                else:
                    cols, init, *_ = _native_run(self.env, self.registry, [path], model, self.root / trap,
                                                0., stop, 5000, 1e-9, stop/5000, {}, [])
                    ledger = evaluate_ledger(fixture_parse(path), self.registry, cols, init)
                    self.assertEqual(ledger["refusal"], "RF-LEDGER-ENERGY")
                    self.assertGreater(ledger["named_terms"]["U_unacc"], 0)
        receipt = run_verified_simulation(FIXTURES / "B1_DampedThermal.mo", overrides={"no_such_parameter": 8.},
                                          work_dir=self.root, omc_env=self.env, registry=self.registry)
        self.assertEqual(receipt["refusal"], "RF-TOOLCHAIN")


@unittest.skipUnless(MERGED, "Awaiting production registry/lint integration")
class PlantedLintTraps(unittest.TestCase):
    def test_phase_change_init_and_node_traps(self):
        from physlab.lint import lint_source

        source = """model LatentNode
  parameter Modelica.Units.SI.Mass m = 0.1;
  parameter Real L = 334000;
  parameter Real c_s = 2100;
  parameter Real c_l = 4200;
  parameter Modelica.Units.SI.Temperature T_m = 273.15;
  parameter Modelica.Units.SI.Temperature T_min = 250;
  parameter Modelica.Units.SI.Temperature T_max = 380;
  parameter Modelica.Units.SI.Energy H_i = 100;
  parameter Modelica.Units.SI.HeatFlowRate Q = 10;
  PhysLab.Pack.PhaseChangeBody body(m=m, L=L, c_s=c_s, c_l=c_l,
    T_m=T_m, T_min=T_min, T_max=T_max, H(start=H_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow source(Q_flow=Q, alpha=0);
equation
  connect(source.port, body.port);
end LatentNode;
"""
        node = source.replace("FixedHeatFlow source(Q_flow=Q, alpha=0)", "FixedTemperature source(T=T_m)")
        init = source.replace("H(start=H_i, fixed=true)", "T(start=T_m, fixed=true)")
        self.assertTrue(lint_source(source, allow_pack=True, strict_trace=False, run_layer_b=False).ok)
        for trap, mutant, code in (("N1", init, "RF-INIT"), ("node", node, "RF-NODE")):
            with self.subTest(trap=trap):
                report = lint_source(mutant, allow_pack=True, strict_trace=False, run_layer_b=False)
                self.assertFalse(report.ok)
                self.assertEqual(report.refusal, code, report.findings)
                print(f"{trap}: {report.refusal}")

    def test_strict_trace_and_planted_mutations(self):
        from physlab.lint import lint_file, lint_source

        for path in sorted(FIXTURES.glob("*.mo")):
            profile = "comparator" if path.name.startswith("B2") or "Comparator" in path.name else "teach"
            with self.subTest(valid=path.name):
                report = lint_file(path, profile=profile, run_layer_b=False)
                self.assertTrue(report.ok, report.findings)
        mutants = [
            ("K1", "B1_DampedThermal", "C=C_body, ", "", "RF-MODIFIER-MISSING"),
            ("K2", "B1_DampedThermal", "s_rel0=s_natural", "", "RF-MODIFIER-MISSING"),
            ("K3", "B1_DampedThermal", "useHeatPort=true", "useHeatPort=false", "RF-MODIFIER-BANNED"),
            ("K4", "B1_DampedThermal", "s(start=x_i, fixed=true)", "s(start=x_i, fixed=false)", "RF-INIT"),
            ("K6", "B2_FiniteWallFreeMotion", ", useSupport=false", "", "RF-MODIFIER-MISSING"),
            ("K7", "B2_IsothermalPiston", "exact=true", "exact=false", "RF-MODIFIER-BANNED"),
            ("K8", "B3_DrainingTankFHF", "pAmbient=p_atm_fhf", "pAmbient=dp_0", "RF-DATUM"),
            ("K9", "B3_DrainingTankFHF", "g=g_acc", "g=Modelica.Constants.g_n", "RF-DATUM"),
            ("K10", "B1_DampedThermal", "model B1_DampedThermal", "model B1_DampedThermal\n  external \"C\";", "RF-CUSTODY"),
            ("K11", "B3_DrainingTankFHF", "frictionLoss=1.0", "frictionLoss=0.0", "RF-MODIFIER-BANNED"),
            ("T21", "B2_IsothermalPiston", 'expr="gas.flange.s"', 'expr="drive.v"', "RF-BINDING"),
            ("T23", "B3_HeatedPipeFHF", "final tapT=1.0", "tapT=1.0", "RF-MODIFIER-BANNED"),
            ("A-12b", "B2_AdiabaticPiston", 'value=120000.0, unit="Pa"', 'value=120000.0, unit="kPa"', "RF-TRACE"),
            ("cutoff", "B3_DrainingTankFHF", "h_cut = 0.25;", "h_cut = 0;", "RF-BOUND"),
        ]  # M-next-2 C-02.5 [RC-v1-1]: the G-trace mutant is retired with verify_g_trace
        for trap, model, old, new, refusal in mutants:
            source = (FIXTURES / f"{model}.mo").read_text()
            profile = "comparator" if model.startswith("B2") else "teach"
            with self.subTest(trap=trap):
                self.assertIn(old, source)
                variant = source.replace(old, new, 1).replace(", );", ");")
                if trap == "K3":
                    variant = variant.replace("  connect(damper.heatPort, cap.port);\n", "").replace(
                        '          {"damper.heatPort", "cap.port"},\n', "")
                report = lint_source(variant, profile=profile, run_layer_b=False)
                self.assertFalse(report.ok, report.findings)
                self.assertEqual(report.refusal, refusal, report.findings)
                print(f"{trap}: {report.refusal}")


if __name__ == "__main__":
    unittest.main()
