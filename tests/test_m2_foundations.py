"""M-next-2 Slice A Gate-A witnesses (contract C-07 items 4-8): P0 fixes, compile-once exactness and cache
integrity, B-04 on the echo, DATUM-REF, G-eq (physlab-math/1) and G-review binding.

    C:\\Users\\samee\\miniconda3\\python.exe -m unittest tests.test_m2_foundations -v
Live tests run the pinned isolated OMC 1.27.1 + MSL 4.1.0 sandbox (skipped if omc.exe is absent).
"""
from __future__ import annotations

import ast
import contextlib
import copy
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physlab import cli, omc  # noqa: E402
from physlab.equations import ORIGINS, SCHEMA, build_math, check_invariants, load_dae  # noqa: E402
from physlab.lint import lint_file, lint_source  # noqa: E402
from physlab.omc import (PACK_PACKAGE_MO, SANDBOX_ROOT, CacheError, bundle_key, compile_model, msl_preamble,  # noqa: E402
                         read_csv_columns, run_bundle, run_mos)
from physlab.receipt import attach_review, extract_equations, run_verified_simulation  # noqa: E402
from physlab.registry import eval_expr, load_registry  # noqa: E402
from physlab.review import bind_review, review_packet  # noqa: E402
from r2.mutants import build_mutant_battery  # noqa: E402

HAVE_OMC = omc.DEFAULT_OMC.is_file()
W1 = ROOT / "benchmarks/r1a/w1_compose"
R1B = ROOT / "benchmarks/r1b"
R2 = ROOT / ".physlab_tmp/r2_runs/submissions/R-mo"
REG = load_registry()
REG_C = load_registry(profile="comparator")
_ENV: list = []


def env():
    if not _ENV:
        _ENV.append(omc.prepare_omc_env())
    return _ENV[0]


def work(name):
    folder = SANDBOX_ROOT / "m2_tests" / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    return folder


THERMAL = """model {name}
  parameter Modelica.Units.SI.HeatCapacity C_w = 2.0;
  parameter {gtype} = 0.6;
  parameter Modelica.Units.SI.Temperature T_i = 350.0;
  parameter Modelica.Units.SI.Temperature T_a = 300.0;
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor cap(C=C_w, T(start=T_i, fixed=true));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor wall(G={gname});
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_a);
equation
  connect(cap.port, wall.port_a);
  connect(wall.port_b, amb.port);
  annotation(__multiphysics(source="M-next-2 witness", assumptions={{"lumped"}},
      observables={{Observable(name="T_cap", expr="cap.T", unit="K", convention="body temperature")}}),
    {experiment}uses(Modelica(version="4.1.0")));
end {name};
"""


def thermal(name="Witness", gtype="Modelica.Units.SI.ThermalConductance G_w", gname="G_w",
            experiment="experiment(StartTime=0, StopTime=10), "):
    return THERMAL.format(name=name, gtype=gtype, gname=gname, experiment=experiment)


def write(folder, name, text, bom=False):
    path = folder / f"{name}.mo"
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
    return path


def cli_json(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.main(argv)
    return code, json.loads(out.getvalue())


# ------------------------------------------------------------------ static (no OMC)
class StaticWitnesses(unittest.TestCase):
    def test_keyword_safe_eval_expr(self):
        self.assertAlmostEqual(eval_expr("lambda * 2 + medium.lambda", {"lambda": 0.6, "medium": {"lambda": 1.0}}), 2.2)
        self.assertEqual(eval_expr("$.a.from + 1", {}, instance_env={"a": {"from": 2}}), 3)
        for bad in ("(lambda: 1)()", "G if G else 1", "__import__('os')"):
            with self.assertRaises(ValueError):
                eval_expr(bad, {"G": 1})

    def test_unit_attributes_on_parameters(self):
        ok = thermal(gtype='Modelica.Units.SI.ThermalConductance G_w(unit="W/K")')
        self.assertTrue(lint_source(ok, run_layer_b=False).ok)
        temp = 'parameter Modelica.Units.SI.Temperature T_i = 350.0;'
        self.assertTrue(lint_source(ok.replace(temp, 'parameter Modelica.Units.SI.Temperature T_i(displayUnit="degC") = 350.0;'),
                                    run_layer_b=False).ok)
        for bad in ('(unit="degC")', '(unit="kPa")', '(unit="m")', '(displayUnit="m")', "(unit=T_a)"):
            rep = lint_source(ok.replace(temp, f"parameter Modelica.Units.SI.Temperature T_i{bad} = 350.0;"), run_layer_b=False)
            self.assertEqual(rep.refusal, "RF-BINDING", (bad, rep.findings))
        real = thermal(gtype='Real G_w(unit="W/(m2.K)")')
        self.assertTrue(lint_source(real, run_layer_b=False).ok)

    def test_bom_and_signal_type(self):
        rep = lint_source("\ufeff" + thermal(), run_layer_b=False)
        self.assertTrue(rep.ok, rep.findings)
        self.assertEqual(rep.parsed.sha256, lint_source(thermal(), run_layer_b=False).parsed.sha256)
        reg = copy.deepcopy(REG)
        boolean = {"name": "BooleanTestOut", "path": "Test.BooleanOutput", "family": "signal", "direction": "output",
                   "signal_type": "Boolean", "status": "active", "potential": [], "flow": [], "energy_families": []}
        reg.connectors[boolean["path"]] = reg.connectors_by_short[boolean["name"]] = boolean
        row = {"path": "Test.BoolSource", "id": "T-B01", "tier": "B", "wave": 1, "status": "active",
               "ports": [{"name": "y", "connector": "BooleanTestOut", "must_connect": True}],
               "ledger": {"role": "signal", **{k: "0" for k in ("E", "S", "W_in", "S_in", "W_amb", "W_exp", "D", "U_unacc", "sigma")}}}
        reg.classes[row["path"]] = reg.classes_by_id[row["id"]] = row
        src = """model SignalMix
  parameter Modelica.Units.SI.HeatCapacity C_w = 2.0;
  Modelica.Thermal.HeatTransfer.Components.HeatCapacitor cap(C=C_w);
  Modelica.Thermal.HeatTransfer.Sources.PrescribedHeatFlow q(alpha=0);
  Test.BoolSource b;
equation
  connect(b.y, q.Q_flow);
  connect(q.port, cap.port);
end SignalMix;
"""
        rep = lint_source(src, registry=reg, run_layer_b=False, strict_trace=False)
        self.assertIn(("A-04", "RF-STRUCTURE"), {(f.rule, f.refusal) for f in rep.findings})
        self.assertTrue(any("signal" in f.message and "Boolean" in f.message for f in rep.findings))

    def test_stop_time_rules(self):
        no_stop = thermal(experiment="")
        self.assertTrue(lint_source(no_stop, run_layer_b=False).ok)                         # plain lint / equilibrium
        self.assertTrue(lint_source(no_stop, run_layer_b=False, mode="equilibrium").ok)
        rep = lint_source(no_stop, run_layer_b=False, mode="simulate")
        self.assertEqual((rep.refusal, rep.findings[0].rule), ("RF-STRUCTURE", "A-13b"))
        rep = lint_source(thermal(experiment="experiment(StartTime=5, StopTime=2), "), run_layer_b=False)
        self.assertEqual((rep.refusal, rep.findings[0].rule), ("RF-STRUCTURE", "A-13b"))

    def test_od8_replacement_rules_and_warnings(self):
        by_id = {m["id"]: m for m in build_mutant_battery()}
        for mid, rule in (("M3-5", "A-10b"), ("M6-2", "A-10b"), ("M6-4", "A-12"), ("M4-6", "A-12b")):
            rep = lint_source(by_id[mid]["source"], run_layer_b=False, allow_pack=by_id[mid]["allow_pack"])
            self.assertIn(rule, {f.rule for f in rep.findings}, mid)
        rep = lint_source(thermal().replace("parameter Modelica.Units.SI.Temperature T_a = 300.0;",
                                            "parameter Modelica.Units.SI.Temperature T_a = 300.0;\n"
                                            "  parameter Modelica.Units.SI.Time t_stop = 9.0;")
                          .replace(', convention="body temperature"', ""), run_layer_b=False)
        self.assertTrue(rep.ok, rep.findings)  # A-06d and A-12c are warnings: never a refusal
        self.assertEqual({a.rule for a in rep.advisories}, {"A-06d", "A-12c"})
        self.assertTrue(all(f.severity == "error" for f in rep.findings))

    def test_datum_ref_galvanic_islands(self):
        reg = copy.deepcopy(REG)
        pin = {"name": "TPin", "path": "Test.Pin", "family": "testelec", "status": "active", "potential": ["v"],
               "flow": ["i"], "reference_required": True, "energy_families": []}
        reg.connectors[pin["path"]] = reg.connectors_by_short["TPin"] = pin
        ledger = {"role": "transfer", **{k: "0" for k in ("E", "S", "W_in", "S_in", "W_amb", "W_exp", "D", "U_unacc", "sigma")}}
        for path, rid, ports, extra in (("Test.FourPort", "T-X1", ["p1", "n1", "p2", "n2"], {"port_groups": [["p1", "n1"], ["p2", "n2"]]}),
                                        ("Test.TwoPort", "T-X2", ["p", "n"], {}), ("Test.Ref", "T-X3", ["p"], {"reference_node": True})):
            row = {"path": path, "id": rid, "tier": "E", "wave": 1, "status": "active", "ledger": dict(ledger),
                   "ports": [{"name": n, "connector": "TPin", "must_connect": True} for n in ports], **extra}
            reg.classes[path] = reg.classes_by_id[rid] = row
        body = """model DatumWitness
  Test.FourPort xf;
  Test.TwoPort r1;
  Test.TwoPort r2;
  Test.Ref g1;
{extra}equation
  connect(r1.p, xf.p1);
  connect(r1.n, xf.n1);
  connect(xf.n1, g1.p);
  connect(r2.p, xf.p2);
  connect(r2.n, xf.n2);
{conn}end DatumWitness;
"""
        floating = lint_source(body.format(extra="", conn=""), registry=reg, run_layer_b=False, strict_trace=False)
        self.assertEqual(floating.refusal, "RF-DATUM", floating.findings)
        self.assertTrue(any("DATUM-REF" in f.message and "xf.p2" in f.message for f in floating.findings))
        grounded = lint_source(body.format(extra="  Test.Ref g2;\n", conn="  connect(xf.n2, g2.p);\n"), registry=reg,
                               run_layer_b=False, strict_trace=False)
        self.assertTrue(grounded.ok, grounded.findings)
        merged = copy.deepcopy(reg)  # without port groups the four-port is one island: one reference suffices
        del merged.classes["Test.FourPort"]["port_groups"]
        self.assertTrue(lint_source(body.format(extra="", conn=""), registry=merged, run_layer_b=False, strict_trace=False).ok)
        # Slice B (C-05) sets reference_required on the electrical Pin only; every Wave-1 connector is unaffected.
        self.assertEqual([c["name"] for c in REG_C.connectors.values() if c.get("reference_required")], ["Pin"])

    def test_kernel_never_imports_review(self):
        for name in ("omc.py", "registry.py", "lint.py", "ledger.py", "equations.py", "receipt.py"):
            tree = ast.parse((ROOT / "physlab" / name).read_text(encoding="utf-8"))
            imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
                        for a in n.names} | {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
            self.assertFalse(any("review" in x for x in imported), name)
        tree = ast.parse((ROOT / "physlab" / "cli.py").read_text(encoding="utf-8"))
        top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        self.assertFalse(any("review" in a.name for n in top for a in n.names))  # cli: lazy, inside the subcommand

    def test_provenance_invariants_and_schema_guard(self):
        doc = {"provenance": {"authoritative_extracted_only": True, "contains_llm_derivations": False},
               "equations": [{"id": "eq1", "text": "x = 1", "origin": "omc_dae_flat"}]}
        check_invariants(doc)
        for bad in ({**doc, "equations": [{"origin": "llm_derived"}]},
                    {**doc, "provenance": {**doc["provenance"], "contains_llm_derivations": True}}):
            with self.assertRaises(CacheError):
                check_invariants(bad)
        self.assertNotIn("llm_derived", ORIGINS)


# ------------------------------------------------------------------ live OMC witnesses
@unittest.skipUnless(HAVE_OMC, "pinned omc.exe not present")
class CompileOnceWitnesses(unittest.TestCase):
    def cold(self, folder, files, model, start, stop, count, rtol, max_step, overrides=None):
        """The R1 path: one buildModel per grid with the experiment compiled in (no cache, no -f)."""
        script = msl_preamble(env().msl_dir)
        for f in files:
            script += f"if not loadFile({json.dumps(Path(f).as_posix())}, uses=false) then print(getErrorString()); exit(1); end if;\n"
        script += (f'buildModel({model}, startTime={start!r}, stopTime={stop!r}, numberOfIntervals={count}, '
                   f'tolerance={rtol!r}, method="dassl", outputFormat="csv");\nprint(getErrorString());\n')
        run_mos(env(), script, folder)
        args = [str(folder / f"{model}.exe"), "-emit_protected", f"-r={model}_res.csv"]
        if max_step:
            args.append(f"-maxStepSize={max_step!r}")
        if overrides:
            args.append("-override=" + ",".join(f"{k}={v!r}" for k, v in sorted(overrides.items())))
        subprocess.run(args, env=env().env, cwd=folder, capture_output=True, text=True, timeout=300)
        return read_csv_columns(folder / f"{model}_res.csv")

    def assertBitIdentical(self, a, b):
        self.assertEqual(sorted(a), sorted(b))
        self.assertEqual(len(a["time"]), len(b["time"]))
        worst = max(abs(x - y) for k in a for x, y in zip(a[k], b[k]))
        self.assertEqual(worst, 0.0)

    def test_bit_identity_against_cold_rebuilds(self):
        b1 = (W1 / "B1_DampedThermal.mo").read_text(encoding="utf-8")
        drain = (W1 / "B3_DrainingTankFHF.mo").read_text(encoding="utf-8")
        pipe = (W1 / "B3_HeatedPipeFHF.mo").read_text(encoding="utf-8")
        p1 = (R1B / "phase_change/P1_PrescribedCycle.mo").read_text(encoding="utf-8")
        cases = [  # label, model, source, extras, start, stop, count, rtol, runtime override, cold source edit
            ("base", "B1_DampedThermal", b1, [], 0.0, 20.0, 1000, 1e-6, None, None),
            ("refined", "B1_DampedThermal", b1, [], 0.0, 20.0, 10000, 1e-7, None, None),
            ("stop_time", "B1_DampedThermal", b1, [], 0.0, 3.7, 740, 1e-6, None, None),
            ("changeable_override", "B1_DampedThermal", b1, [], 0.0, 20.0, 1000, 1e-6, {"G_cond": 0.5},
             ("G_cond = 0.2;", "G_cond = 0.5;")),
            ("nonzero_to_zero", "B1_DampedThermal", b1, [], 0.0, 20.0, 1000, 1e-6, {"d_damp": 0.0},
             ("d_damp = 2.0;", "d_damp = 0.0;")),
            ("equilibrium", "B3_HeatedPipeFHF", pipe, [], 0.0, 0.0, 1, 1e-6, None, None),
            ("terminate_simulation", "B3_DrainingTankFHF", drain, [], 0.0, 200.0, 2000, 1e-6, None, None),
            ("phase_change_event_shift", "P1_PrescribedCycle", p1, [PACK_PACKAGE_MO], 0.0, 760.0, 7600, 1e-6,
             {"H_i": -1000.0}, ("H_i = -2100.0;", "H_i = -1000.0;")),
        ]
        for label, model, source, extras, start, stop, count, rtol, override, edit in cases:
            with self.subTest(label):
                self.assertTrue(edit is None or edit[0] in source, label)
                folder = work(f"bit_{label}")
                bundle = compile_model(env(), model, source, extras)
                step = (stop - start) / count if stop > start else None
                proc, _, csv_path = run_bundle(env(), bundle, folder / "warm", start, stop, count, rtol, step, override)
                self.assertIn("The simulation finished successfully.", proc.stdout + proc.stderr)
                cold_src = write(folder, model, source.replace(*edit) if edit else source)
                (folder / "cold").mkdir()
                cold = self.cold(folder / "cold", [*extras, cold_src], model, start, stop, count, rtol, step)
                self.assertBitIdentical(read_csv_columns(csv_path), cold)
                if label == "terminate_simulation":
                    self.assertLess(cold["time"][-1], stop)

    def test_receipt_paths_overrides_and_speed(self):
        root = work("receipt")
        b1 = W1 / "B1_DampedThermal.mo"
        base = run_verified_simulation(b1, stop_time=2.0, work_dir=root)
        self.assertEqual((base["verdict"], base["schema"]), ("accepted", "physlab-receipt/2"))
        self.assertEqual(base["model"]["effective_sha256"], base["model"]["sha256"])  # [RC-v1-3]
        self.assertEqual(base["run"]["horizon_override"], {"annotation": 20, "requested": 2.0})
        launches = []
        real = omc.run_mos
        with mock.patch("physlab.omc.run_mos", lambda *a, **k: launches.append(1) or real(*a, **k)):
            pert = run_verified_simulation(b1, stop_time=2.0, overrides={"G_cond": 0.4}, work_dir=root)
        self.assertEqual(pert["verdict"], "accepted", pert["messages"][-1:])
        self.assertEqual(launches, [])  # changeable perturbation: zero OMC launches (cache hit + -override)
        self.assertEqual(pert["overrides"][0]["rebuild"], False)
        self.assertNotEqual(pert["model"]["effective_sha256"], pert["model"]["sha256"])
        # structural (isValueChangeable=false) key: cold rebuild path, verified, read back
        f3 = R2 / "F3/rev/rep1/att1/model.mo"
        nominal = run_verified_simulation(f3, allow_pack=True, work_dir=root)
        self.assertEqual(nominal["verdict"], "accepted", nominal["messages"][-1:])
        # Pipe mass m is structural in OMC (isValueChangeable=false): the rewritten source is cold-rebuilt.
        structural = run_verified_simulation(f3, allow_pack=True, work_dir=root, overrides={"m": 0.0})
        self.assertEqual(structural["verdict"], "accepted", structural["messages"][-1:])
        self.assertTrue(structural["overrides"][0]["rebuild"])
        self.assertEqual(structural["ledger"]["first_law"], nominal["ledger"]["first_law"])
        self.assertEqual(structural["lint"]["effective_layers"]["B"], "pass")
        # read-back mismatch on the runtime path -> RF-TOOLCHAIN
        import physlab.receipt as receipt_module
        real_run = receipt_module._native_run

        def lying(*args, **kwargs):
            cols, init, echoed, units, run = real_run(*args, **kwargs)
            echoed["G_cond"] = 0.123
            return cols, init, echoed, units, run
        with mock.patch("physlab.receipt._native_run", lying):
            self.assertEqual(run_verified_simulation(b1, stop_time=2.0, overrides={"G_cond": 0.4}, work_dir=root)["refusal"],
                             "RF-TOOLCHAIN")

    def test_b04_on_echo_waivers_and_multiparameter_bounds(self):
        import physlab.lint as lint_module
        root = work("b04")
        b1 = W1 / "B1_DampedThermal.mo"
        pipe = W1 / "B3_HeatedPipeFHF.mo"  # dpNominal >= dpLaminar * V_flowNominal / V_flowLaminar
        # B-04 itself, over resolved native values: multi-parameter bound and bound_waivers
        pm = lint_file(pipe, run_layer_b=False).parsed
        resolved = {"pipe.dpNominal": 3e5, "pipe.dpLaminar": 2e5, "pipe.V_flowNominal": 0.004, "pipe.V_flowLaminar": 0.002,
                    "pipe.m": 0.0, "pipe.T0": 293.15}
        self.assertTrue(any("dpNominal" in m for m in lint_module.resolved_bounds(pm, REG, resolved, set())))
        self.assertEqual(lint_module.resolved_bounds(pm, REG, {**resolved, "pipe.dpNominal": 4e5}, set()), [])
        pb1 = lint_file(b1, run_layer_b=False).parsed
        self.assertTrue(lint_module.resolved_bounds(pb1, REG, {"amb.T": 120.0}, set()))
        self.assertEqual(lint_module.resolved_bounds(pb1, REG, {"amb.T": 120.0}, {"cryogenic"}), [])
        # wiring: a changeable runtime override is bound-checked on the run's -output echo (no Layer-B relaunch)
        real, seen = lint_module.resolved_bounds, []
        with mock.patch("physlab.lint.resolved_bounds", lambda pm_, reg_, values, tags: seen.append(values) or real(pm_, reg_, values, tags)):
            ok = run_verified_simulation(b1, stop_time=1.0, overrides={"G_cond": 0.4}, work_dir=root)
        self.assertEqual(ok["verdict"], "accepted")
        self.assertEqual([v["G_cond"] for v in seen], [0.2, 0.4, 0.4])  # Layer B (init XML), then base/refined echoes
        violate = lambda pm_, reg_, values, tags: ["cond: resolved G=0.4 violates G <= 0.1"] if values.get("G_cond") == 0.4 else []
        with mock.patch("physlab.lint.resolved_bounds", violate):  # only the echo (not the init XML) carries 0.4
            refused = run_verified_simulation(b1, stop_time=1.0, overrides={"G_cond": 0.4}, work_dir=root)
        self.assertEqual(refused["refusal"], "RF-BOUND")
        self.assertIn("B-04", refused["messages"][-1]["text"])
        # end to end the static A-08 sees authored override values first
        neg = run_verified_simulation(b1, stop_time=1.0, overrides={"G_cond": -0.2}, work_dir=root)
        self.assertEqual(neg["refusal"], "RF-BOUND")
        multi = run_verified_simulation(pipe, overrides={"dp_nom": 300000.0}, work_dir=root)
        self.assertEqual(multi["refusal"], "RF-BOUND", multi["messages"][-1:])
        self.assertTrue(any("dpNominal" in f["message"] for f in multi["lint"]["effective_findings"]))
        text = b1.read_text(encoding="utf-8")
        tagged = text.replace("assumptions={", 'instances={Instance(name="amb", tags={"cryogenic"})},\n      assumptions={', 1)
        self.assertNotEqual(tagged, text)
        waived = run_verified_simulation(write(root, "B1_DampedThermal", tagged), stop_time=1.0,
                                         overrides={"T_amb": 120.0}, work_dir=root)
        self.assertNotEqual(waived["refusal"], "RF-BOUND", waived["messages"][-1:])
        unwaived = run_verified_simulation(b1, stop_time=1.0, overrides={"T_amb": 120.0}, work_dir=root)
        self.assertEqual(unwaived["refusal"], "RF-BOUND")

    def test_cache_integrity_and_publish_race(self):
        cache = work("cache")
        source = thermal("CacheWitness")
        with mock.patch("physlab.omc.CACHE_ROOT", cache):
            bundle = compile_model(env(), "CacheWitness", source)
            self.assertTrue(bundle.built)
            self.assertEqual(compile_model(env(), "CacheWitness", source).key, bundle.key)  # hit
            other = cache / "elsewhere"
            shutil.copytree(bundle.dir, other)
            exe = bundle.file(".exe")
            exe.write_bytes(exe.read_bytes() + b"\0")
            with self.assertRaises(CacheError):
                compile_model(env(), "CacheWitness", source)
            path = write(work("cache_run"), "CacheWitness", source)
            refused = run_verified_simulation(path, work_dir=SANDBOX_ROOT / "m2_tests" / "cache_run")
            self.assertEqual(refused["refusal"], "RF-TOOLCHAIN", refused["lint"])
            shutil.rmtree(bundle.dir)
            real_rename = os.rename

            def race(src, dst):  # another worker publishes the same key first
                shutil.copytree(other, dst)
                raise FileExistsError(dst)
            with mock.patch("physlab.omc.os.rename", race):
                won = compile_model(env(), "CacheWitness", source)
            self.assertTrue(won.built)
            self.assertFalse([p for p in cache.iterdir() if p.name.startswith(".tmp-")])
            self.assertIs(os.rename, real_rename)
        # nested pack edits invalidate the key
        pack = work("pack_copy")
        shutil.copytree(PACK_PACKAGE_MO.parent, pack / "PhysLab")
        nested = pack / "PhysLab" / "Pack" / "PhaseChangeBody.mo"
        before = bundle_key(env(), "M", source, [pack / "PhysLab" / "package.mo"])[0]
        self.assertEqual(before, bundle_key(env(), "M", source, [nested])[0])  # any pack file maps to its root
        nested.write_text(nested.read_text(encoding="utf-8") + "\n// edit\n", encoding="utf-8")
        self.assertNotEqual(before, bundle_key(env(), "M", source, [pack / "PhysLab" / "package.mo"])[0])

    def test_p0_cli_allow_pack_bom_lambda_unit_and_explain(self):
        root = work("p0")
        p2 = R1B / "phase_change/P2_TwoStoreLinks.mo"
        code, out = cli_json(["check", str(p2), "--allow-pack"])
        self.assertEqual((code, out["ok"]), (0, True), out)
        code, out = cli_json(["simulate", str(p2), "--allow-pack"])
        self.assertEqual((code, out["verdict"]), (0, "accepted"), out)
        code, out = cli_json(["equilibrium", str(p2), "--allow-pack"])
        self.assertNotIn(out["refusal"], {"RF-ALLOWLIST", "RF-CUSTODY", "RF-FLAT", "RF-TOOLCHAIN"}, out)
        code, out = cli_json(["equations", str(p2), "--allow-pack"])
        self.assertEqual((code, out["ok"], out["math"]["schema"]), (0, True, SCHEMA))
        self.assertEqual(cli_json(["check", str(p2)])[1]["refusal"], "RF-ALLOWLIST")  # pack still needs the flag
        lam = thermal("LambdaWitness", gtype="Real lambda", gname="lambda")
        receipt = run_verified_simulation(write(root, "LambdaWitness", lam), work_dir=root)
        self.assertEqual(receipt["verdict"], "accepted", receipt["lint"])
        bom = run_verified_simulation(write(root, "BomWitness", thermal("BomWitness"), bom=True), work_dir=root)
        (root / "plain").mkdir()
        plain = run_verified_simulation(write(root / "plain", "BomWitness", thermal("BomWitness")), work_dir=root)
        self.assertEqual(bom["verdict"], "accepted", bom["lint"])
        self.assertEqual(bom["model"]["sha256"], plain["model"]["sha256"])
        # SI types declare `final unit` (OMC refuses a unit= modifier on them: B-06 RF-FLAT); Real-typed parameters
        # carry unit= themselves (C-02.1 item 4), and --override must work on them.
        unit = thermal("UnitWitness", gtype='Real G_w(unit="W/K")')
        over = run_verified_simulation(write(root, "UnitWitness", unit), overrides={"G_w": 0.9}, work_dir=root)
        self.assertEqual((over["verdict"], over["overrides"][0]["read_back"]), ("accepted", 0.9), over["messages"][-1:])
        no_stop = write(root, "NoStop", thermal("NoStop", experiment=""))
        for kw in ({}, {"stop_time": 5.0}):
            refused = run_verified_simulation(no_stop, work_dir=root, **kw)
            self.assertEqual(refused["refusal"], "RF-STRUCTURE")
            self.assertIn("A-13b", {f["rule"] for f in refused["lint"]["findings"]})
        self.assertEqual(cli_json(["check", str(no_stop), "--mode", "simulate"])[1]["refusal"], "RF-STRUCTURE")
        self.assertTrue(cli_json(["check", str(no_stop)])[1]["ok"])
        for target in ("W1-F03", "IdealGasCylinder", "FlowPort"):
            code, out = cli_json(["explain", target])
            self.assertEqual(code, 0, out)
            self.assertIn(out["row"]["path"].rsplit(".", 1)[-1], (target, "Pipe", "FlowPort"))


@unittest.skipUnless(HAVE_OMC, "pinned omc.exe not present")
class GeqAndReviewWitnesses(unittest.TestCase):
    MODELS = {"X1/rev": R2 / "X1/rev/rep1/att1/model.mo", "F3/rev/att1": R2 / "F3/rev/rep1/att1/model.mo",
              "F3/rev/att2": R2 / "F3/rev/rep1/att2/model.mo", "X4/rev": R2 / "X4/rev/rep1/att1/model.mo",
              "F4/base": R2 / "F4/base/rep1/att1/model.mo"}

    def validate(self, math_doc, xml_path):
        self.assertEqual(math_doc["schema"], SCHEMA)
        self.assertEqual(set(math_doc), {"schema", "provenance", "components", "connections", "parameters", "variables",
                                         "aliases", "equations", "initial_conditions", "constraints",
                                         "observable_relationships", "solver_causal"})
        check_invariants(math_doc)
        self.assertNotIn('"llm_derived"', json.dumps(math_doc))
        root = ET.parse(xml_path).getroot()  # math.json <=> native XML consistency
        self.assertEqual([e["text"] for e in math_doc["equations"]], [(e.text or "").strip() for e in root.findall("equations/equation")])
        names = lambda group: [v.attrib["name"] for v in root.findall(f"variables/{group}/variablesList/variable")]
        self.assertEqual([v["name"] for v in math_doc["variables"]], names("orderedVariables"))
        self.assertEqual([a["name"] for a in math_doc["aliases"]], names("aliasVariables"))
        known = [v for v in root.findall("variables/knownVariables/variablesList/variable")
                 if v.attrib.get("variability") in ("parameter", "constant")]
        self.assertEqual([p["name"] for p in math_doc["parameters"]], [v.attrib["name"] for v in known])  # no truncation
        for a in math_doc["aliases"]:
            bind = root.find(f"variables/aliasVariables/variablesList/variable[@name='{a['name']}']/bindExpression")
            self.assertEqual(("-" if a["sign"] < 0 else "") + a["target"], bind.attrib["string"].replace("(", "").replace(")", ""))

    def test_math_schema_consistency_and_completeness(self):
        files = {**self.MODELS, **{p.stem: p for p in sorted(W1.glob("*.mo")) + sorted(R1B.glob("*/*.mo"))}}
        docs = {}
        for label, path in files.items():
            with self.subTest(label):
                profile = "comparator" if path.stem.startswith("B2_") or "Comparator" in path.stem else "teach"
                result = extract_equations(path, allow_pack=True, profile=profile, strict_trace=False)
                self.assertTrue(result["ok"], result.get("findings"))
                self.validate(result["math"], result["dae_flat_xml"])
                docs[label] = result["math"]
        sign = {k: next(o for o in docs[k]["observable_relationships"] if o["name"] == "F_drive") for k in ("F3/rev/att1", "F3/rev/att2")}
        self.assertEqual([(v["resolves_to"], v["sign"]) for v in sign["F3/rev/att1"]["resolved_vars"]], [("donor.f", 1)])
        self.assertEqual([(v["resolves_to"], v["sign"]) for v in sign["F3/rev/att2"]["resolved_vars"]], [("donor.f", -1)])
        self.assertIn("donor.flowPort.p * donor.A = -donor.f", sign["F3/rev/att2"]["defining_equations"])
        x4 = docs["X4/rev"]
        self.assertTrue(x4["constraints"]["termination_events"])
        self.assertTrue(any("terminationText" in " ".join(e["uses"]) for e in x4["constraints"]["termination_events"]))
        self.assertTrue(x4["initial_conditions"]["fixed_starts"] or x4["initial_conditions"]["initial_equations"])
        self.assertTrue(x4["constraints"]["asserts"] and x4["constraints"]["zero_crossings"])
        self.assertTrue({"Integer", "Boolean"} <= {p["type"] for p in x4["parameters"]})

    def test_schema_guard_and_override_values(self):
        b1 = W1 / "B1_DampedThermal.mo"
        result = extract_equations(b1, overrides={"G_cond": 0.5})
        rewritten = write(work("geq_override"), "B1_DampedThermal",
                          b1.read_text(encoding="utf-8").replace("G_cond = 0.2;", "G_cond = 0.5;")
                          .replace('name="G_cond", source="B1", value=0.2', 'name="G_cond", source="B1", value=0.5'))
        cold = extract_equations(rewritten)
        values = lambda r: {p["name"]: p["value"] for p in r["math"]["parameters"]}
        self.assertEqual(values(result), values(cold))
        self.assertEqual(values(result)["cond.G"], 0.5)
        bundle = compile_model(env(), "B1_DampedThermal", b1.read_text(encoding="utf-8"))
        parsed = lint_file(b1, run_layer_b=False).parsed
        for name, mutate in (("truncated", lambda t: t[: len(t) // 2]), ("root", lambda t: t.replace("<dae", "<daex", 1)),
                             ("no_equations", lambda t: re.sub(r"<equations[^>]*>.*?</equations>", "<equations></equations>", t, flags=re.S)),
                             ("info_json", None)):
            with self.subTest(name):
                fake = work(f"guard_{name}")
                for f in bundle.dir.iterdir():
                    shutil.copy(f, fake / f.name)
                stub = omc.Bundle(fake, bundle.key, bundle.model, True, bundle.manifest, bundle.diagnostics)
                if mutate:
                    xml = stub.file("_dae_flat.xml")
                    xml.write_text(mutate(xml.read_text(encoding="utf-8")), encoding="utf-8")
                else:
                    info = stub.file("_info.json")
                    info.write_text(json.dumps({k: v for k, v in json.loads(info.read_text()).items() if k != "equations"}))
                with self.assertRaises(CacheError):
                    build_math(stub, parsed, REG)
        self.assertTrue(load_dae(bundle.file("_dae_flat.xml"))["equations"])

    def test_g_review_binding(self):
        root = work("review")
        m61 = next(m for m in build_mutant_battery() if m["id"] == "M6-1")
        path = write(root, re.search(r"^\s*model\s+(\w+)", m61["source"], re.M)[1], m61["source"])
        # the wrong-chamber heating hits the gas volume assert after 0.678 s: review the physically verified window
        grid = dict(stop_time=0.5, intervals=4000, rtol=1e-10)  # the R1b-2 I4.25 qualification grid
        receipt = run_verified_simulation(path, allow_pack=True, work_dir=root, require_review=True, **grid)
        self.assertEqual((receipt["verdict_physical"], receipt["verdict"]), ("verified", "pending_review"), receipt["messages"][-1:])
        run_dir = next(p for p in root.iterdir() if p.name.startswith("verified-"))
        math_doc = json.loads((run_dir / "math.json").read_text(encoding="utf-8"))
        heated = next(c for c in math_doc["connections"] if "heater.port" in c["members"])
        self.assertIn("right.heatPort", heated["members"])  # the wrong chamber is machine-visible to G-review
        prompt = root / "prompt.txt"
        prompt.write_text("Heat the LEFT chamber of the three-chamber cylinder ...", encoding="utf-8")
        packet = review_packet(run_dir, prompt)
        record = {**packet["record_template"], "verdict": "failed",
                  "reviewer": {"handle": "witness", "provider_instance_id": "none", "model": "none",
                               "configured_options": {}, "telemetry_status": "configured_not_verified"},
                  "findings": [{"category": "topology", "severity": "blocking", "evidence_anchor": heated["set_id"],
                                "description": "heater drives right.heatPort; prompt heats the left chamber"}]}
        (root / "review_failed.json").write_text(json.dumps(record), encoding="utf-8")
        failed = bind_review(run_dir, root / "review_failed.json")
        self.assertEqual((failed["verdict"], failed["refusal"], failed["verdict_lesson"]), ("refused", "RF-TRACE", "failed"))
        stored = json.loads((run_dir / "receipt.json").read_text(encoding="utf-8"))
        self.assertEqual(stored["review"]["verdict"], "failed")
        self.assertTrue((run_dir / "review.json").is_file() and (run_dir / "review_packet.json").is_file())
        tampered = {**record, "verdict": "verified", "inputs_sha256": {**record["inputs_sha256"], "math_sha256": "0" * 64}}
        self.assertEqual(attach_review(copy.deepcopy(receipt), tampered)["refusal"], "RF-TOOLCHAIN")
        good = attach_review(copy.deepcopy(receipt), {**record, "verdict": "verified", "findings": []})
        self.assertEqual((good["verdict"], good["refusal"]), ("accepted", None))  # --require-review gates acceptance
        plain = run_verified_simulation(path, allow_pack=True, work_dir=root, **grid)
        self.assertEqual((plain["verdict"], plain["verdict_lesson"], plain["review"]), ("accepted", "pending_review", None))


# ------------------------------------------------------------------ Gate-A review follow-up (Neon F-1..F-7, A-6)
def _synthetic_registry(connectors, rows):
    reg = copy.deepcopy(REG)
    ledger = {"role": "transfer", **{k: "0" for k in ("E", "S", "W_in", "S_in", "W_amb", "W_exp", "D", "U_unacc", "sigma")}}
    for name, fam in connectors:
        c = {"name": name, "path": f"Test.{name}", "family": fam, "status": "active", "potential": ["v"], "flow": ["i"],
             "reference_required": True, "energy_families": []}
        reg.connectors[c["path"]] = reg.connectors_by_short[name] = c
    for path, rid, ports, extra in rows:
        row = {"path": path, "id": rid, "tier": "E", "wave": 1, "status": "active", "ledger": dict(ledger),
               "ports": [{"name": n, "connector": k, "must_connect": True} for n, k in ports], **extra}
        reg.classes[path] = reg.classes_by_id[rid] = row
    return reg


class ReviewFollowUpStatic(unittest.TestCase):
    def test_f1_c06_precedence_not_rule_order(self):
        b1 = (W1 / "B1_DampedThermal.mo").read_text(encoding="utf-8")
        # dangling rad.port_a (A-10 RF-PORT, level 8) found before the missing G (A-07, level 5)
        rep = lint_source(b1.replace("cond(G=G_cond)", "cond()").replace("  connect(cap.port, rad.port_a);\n", ""),
                          run_layer_b=False)
        self.assertEqual(rep.findings[0].refusal, "RF-PORT")
        self.assertEqual(rep.refusal, "RF-MODIFIER-MISSING")
        # A-13b (RF-STRUCTURE, level 3) is appended last but outranks RF-INIT (9) and RF-TRACE (10)
        src = thermal(experiment="").replace("cap(C=C_w, T(start=T_i, fixed=true))", "cap(C=C_w)")
        src = src.replace('__multiphysics(source="M-next-2 witness", assumptions={"lumped"},\n      observables={'
                          'Observable(name="T_cap", expr="cap.T", unit="K", convention="body temperature")}),\n    ', "")
        rep = lint_source(src, run_layer_b=False, mode="simulate")
        self.assertTrue({"RF-INIT", "RF-TRACE", "RF-STRUCTURE"} <= {f.refusal for f in rep.findings}, rep.findings)
        self.assertEqual(rep.refusal, "RF-STRUCTURE")

    def test_f2_datum_ref_islands_per_connector_family(self):
        reg = _synthetic_registry((("TPinA", "fama"), ("TPinB", "famb")), (
            ("Test.Coupler", "T-C1", [("a1", "TPinA"), ("a2", "TPinA"), ("b1", "TPinB"), ("b2", "TPinB")], {}),
            ("Test.RefA", "T-C2", [("p", "TPinA")], {"reference_node": True}),
            ("Test.RefB", "T-C4", [("p", "TPinB")], {"reference_node": True}),
            ("Test.LoadB", "T-C3", [("p", "TPinB"), ("n", "TPinB")], {})))
        body = ("model MultiFam\n  Test.Coupler x;\n  Test.RefA g;\n  Test.RefA g2;\n  Test.LoadB r;\n{extra}equation\n"
                "  connect(x.a1, g.p);\n  connect(x.a2, g2.p);\n  connect(x.b1, r.p);\n  connect(x.b2, r.n);\n{conn}end MultiFam;\n")
        floating = lint_source(body.format(extra="", conn=""), registry=reg, run_layer_b=False, strict_trace=False)
        self.assertEqual(floating.refusal, "RF-DATUM", floating.findings)
        self.assertTrue(any("x.b1" in f.message for f in floating.findings))
        grounded = lint_source(body.format(extra="  Test.RefB gb;\n", conn="  connect(r.n, gb.p);\n"), registry=reg,
                               run_layer_b=False, strict_trace=False)
        self.assertTrue(grounded.ok, grounded.findings)

    def test_f7a_unused_scan_counts_connection_subscripts(self):
        src = """model IndexOnly
  parameter Integer N_res = 2;
  parameter Integer k_tap = 2;
  parameter Modelica.Units.SI.ThermalConductance G_k = 5.0;
  parameter Modelica.Units.SI.Temperature T_a = 310.0;
  parameter Modelica.Units.SI.Temperature T_b = 300.0;
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature ha(T=T_a);
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature hb(T=T_b);
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond[N_res](each G=G_k);
equation
  connect(ha.port, cond[1].port_a);
  connect(cond[1].port_b, cond[k_tap].port_a);
  connect(cond[k_tap].port_b, hb.port);
end IndexOnly;
"""
        rep = lint_source(src, run_layer_b=False, strict_trace=False)
        self.assertTrue(rep.ok, rep.findings)
        self.assertFalse(any(a.rule == "A-06d" for a in rep.advisories), rep.advisories)


@unittest.skipUnless(HAVE_OMC, "pinned omc.exe not present")
class ReviewFollowUpLive(unittest.TestCase):
    def _copy(self, bundle, name):
        fake = work(name)
        for f in bundle.dir.iterdir():
            shutil.copy(f, fake / f.name)
        return omc.Bundle(fake, bundle.key, bundle.model, True, bundle.manifest, bundle.diagnostics)

    def test_f3_f7e_schema_guard_types_and_alias_sign(self):
        b1 = W1 / "B1_DampedThermal.mo"
        bundle = compile_model(env(), "B1_DampedThermal", b1.read_text(encoding="utf-8"))
        parsed = lint_file(b1, run_layer_b=False).parsed
        stub = self._copy(bundle, "f3_null")
        info = stub.file("_info.json")
        info.write_text(json.dumps({**json.loads(info.read_text()), "equations": None}))
        with self.assertRaises(CacheError):
            build_math(stub, parsed, REG)
        stub = self._copy(bundle, "f3_init")
        xml = stub.file("_init.xml")
        xml.write_text(xml.read_text(encoding="utf-8")[:2000], encoding="utf-8")
        with self.assertRaises(CacheError):
            build_math(stub, parsed, REG)
        stub = self._copy(bundle, "f7e")  # a parenthesized negated alias keeps its sign
        dae = stub.file("_dae_flat.xml")
        text = dae.read_text(encoding="utf-8")
        target = re.search(r'<variable[^>]*name="([^"]+)"[^>]*>\s*<bindExpression string="(-[^"(]+)"', text)
        self.assertIsNotNone(target, "B1 has a negated alias")
        dae.write_text(text.replace(f'string="{target[2]}"', f'string="({target[2]})"', 1), encoding="utf-8")
        alias = next(a for a in build_math(stub, parsed, REG)["aliases"] if a["name"] == target[1])
        self.assertEqual((alias["sign"], alias["target"]), (-1, target[2][1:]))

    def test_f4_equations_shares_lint_custody_bounds_and_provenance(self):
        b1 = W1 / "B1_DampedThermal.mo"
        self.assertEqual(extract_equations(b1, overrides={"G_cond": -1.0})["refusal"], "RF-BOUND")
        self.assertEqual(extract_equations(b1, extra_mo_files=[PACK_PACKAGE_MO], allow_pack=False)["refusal"], "RF-CUSTODY")
        plain, over = extract_equations(b1), extract_equations(b1, overrides={"G_cond": 0.5})
        prov = lambda r: r["math"]["provenance"]
        self.assertEqual(prov(plain)["effective_sha256"], prov(plain)["model_sha256"])
        self.assertNotEqual(prov(over)["effective_sha256"], prov(over)["model_sha256"])
        self.assertEqual(prov(over)["model_sha256"], prov(plain)["model_sha256"])
        self.assertEqual(over["overrides"][0]["read_back"], 0.5)
        with mock.patch("physlab.lint.resolved_bounds", lambda pm_, reg_, values, tags:
                        ["echo violation"] if values.get("G_cond") == 0.4 else []):  # B-04 on the init-only echo
            self.assertEqual(extract_equations(b1, overrides={"G_cond": 0.4})["refusal"], "RF-BOUND")

    def test_f5_cli_reports_run_dir_for_review_round_trip(self):
        root = work("f5_cli")
        code, out = cli_json(["simulate", str(W1 / "B1_DampedThermal.mo"), "--stop-time", "1.0", "--require-review",
                              "--work-dir", str(root)])
        self.assertEqual((code, out["verdict"]), (1, "pending_review"), out)
        run_dir = Path(out["run_dir"])
        self.assertEqual(run_dir.parent, root.resolve())
        receipt = json.loads((run_dir / "receipt.json").read_text(encoding="utf-8"))
        self.assertNotIn("run_dir", receipt)  # not part of the hashed receipt
        self.assertEqual(receipt["receipt_sha256"], out["receipt_sha256"])
        self.assertTrue((run_dir / "math.json").is_file())
        prompt = root / "prompt.txt"
        prompt.write_text("Damped mass on a spring with a thermal body ...", encoding="utf-8")
        self.assertEqual(cli_json(["review-packet", str(run_dir), "--prompt", str(prompt)])[0], 0)
        packet = json.loads((run_dir / "review_packet.json").read_text(encoding="utf-8"))
        record = {**packet["record_template"], "verdict": "verified", "findings": []}
        (root / "review.json").write_text(json.dumps(record), encoding="utf-8")
        code, bound = cli_json(["bind-review", str(run_dir), str(root / "review.json")])
        self.assertEqual((code, bound["verdict"]), (0, "accepted"), bound)
        outside = cli_json(["simulate", str(W1 / "B1_DampedThermal.mo"), "--work-dir", str(ROOT.parent)])[1]
        self.assertEqual((outside["refusal"], outside["run_dir"]), ("RF-TOOLCHAIN", None))

    def test_f7b_f7c_mathml_bundle_and_manifestless_entry(self):
        cache = work("f7_cache")
        source = thermal("ManifestWitness")
        launches = []
        with mock.patch("physlab.omc.CACHE_ROOT", cache):
            key = bundle_key(env(), "ManifestWitness", source)[0]
            (cache / key).mkdir()  # a published entry without manifest.json is corrupt
            real = omc.run_mos
            with mock.patch("physlab.omc.run_mos", lambda *a, **k: launches.append(1) or real(*a, **k)):
                with self.assertRaises(CacheError):
                    compile_model(env(), "ManifestWitness", source)
            self.assertEqual(launches, [])  # fails closed before any OMC launch
            shutil.rmtree(cache / key)
            mathml = compile_model(env(), "ManifestWitness", source, mathml=True)
            self.assertTrue(mathml.built and "ManifestWitness_dae_flat_mathml.xml" in mathml.manifest["files"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
