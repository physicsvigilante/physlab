"""Tests for R2 §5.3 seeded mutant battery, R-ode isolation, comparator, scorecard assembler & §5.4-5.5 gates."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from physlab.omc import SANDBOX_ROOT
from r2.grader import author_feedback, grade_negative_attempt
from r2.harness import (
    MIN_REFUSAL_CHARGE_S,
    assemble_scorecard,
    compare_trajectory_protocol,
    evaluate_r2_decision,
)
from r2.mutants import run_mutant_battery, run_rode_sandbox_and_semantic_mutants

ROOT = Path(__file__).resolve().parents[1]


class R2MutantsAndGates(unittest.TestCase):
    def test_all_seven_mutant_groups_caught_and_controls_pass(self) -> None:
        res = run_mutant_battery(run_layer_b=False)
        self.assertTrue(res["controls_all_pass"], f"Valid control failed: {[c for c in res['controls'] if not c['ok']]}")
        self.assertTrue(res["mutants_all_caught"], f"Uncaught mutants: {[m for m in res['mutants'] if not m['caught']]}")
        groups = {m["group"] for m in res["mutants"]}
        self.assertEqual(len(groups), 7, f"Expected all 7 §5.3 groups, got {groups}")
        self.assertGreaterEqual(res["total_mutants"], 40)
        self.assertGreaterEqual(res["total_controls"], 10)

    def test_rode_sandbox_isolation(self) -> None:
        r = run_rode_sandbox_and_semantic_mutants()
        self.assertTrue(r["sandbox_blocks_socket"], r)
        self.assertTrue(r["sandbox_blocks_out_of_dir_read"], r)
        self.assertTrue(r["sandbox_blocks_subprocess"], r)
        self.assertTrue(r["sandbox_blocks_os_open_write"], r)
        self.assertTrue(r["sandbox_blocks_os_exec"], r)
        self.assertTrue(r["sandbox_blocks_chdir"], r)
        self.assertTrue(r["sandbox_blocks_ctypes"], r)
        self.assertTrue(r["sandbox_blocks_pathlib_monkeypatch"], r)
        self.assertTrue(r["sandbox_blocks_ntpath_monkeypatch"], r)
        self.assertTrue(r["sandbox_blocks_sqlite_outside"], r)
        self.assertTrue(r["sandbox_blocks_builtins_zip"], r)
        self.assertTrue(r["sandbox_blocks_builtins_bool"], r)
        self.assertTrue(r["sandbox_allows_scipy_solve_ivp"], r)
        self.assertTrue(r["unguarded_rode_runs_celsius_mutant"], r)

    def test_comparator_guards_units_malformed_and_events(self) -> None:
        # Unknown unit raises ValueError
        with self.assertRaises(ValueError):
            compare_trajectory_protocol([0.0, 1.0], [0.0, 1.0], [0.0, 1.0], [0.0, 1.0], "m^3")
        # Non-monotonic time returns ok=False without crashing
        c1 = compare_trajectory_protocol([0.0, 1.0, 0.5], [1.0, 2.0, 3.0], [0.0, 1.0], [1.0, 2.0], "K")
        self.assertFalse(c1["ok"])
        # None or string values return ok=False without crashing
        c2 = compare_trajectory_protocol([0.0, 1.0], [1.0, None], [0.0, 1.0], [1.0, 2.0], "K")
        self.assertFalse(c2["ok"])
        # Event time mismatch caught per preceding span duration
        c3 = compare_trajectory_protocol(
            [0.0, 5.1, 5.1, 10.0], [1.0, 2.0, 2.0, 3.0],
            [0.0, 5.0, 5.0, 10.0], [1.0, 2.0, 2.0, 3.0], "K",
        )
        self.assertFalse(c3["ok"])
        self.assertEqual(c3["reason"], "event time mismatch")
        # 500s span followed by 1s span: 0.05s late event is inside §1 2e-4*500 = 0.1s tolerance!
        c4 = compare_trajectory_protocol(
            [0.0, 500.05, 500.05, 501.0], [0.0, 0.0, 0.0, 0.0],
            [0.0, 500.0, 500.0, 501.0], [0.0, 0.0, 0.0, 0.0], "K",
        )
        self.assertTrue(c4["ok"], c4)

    def test_decision_engine_requires_all_four_blocks_and_stop_precedence(self) -> None:
        base_ok = {
            "integrity": {"freeze_intact": True, "custody_violations": 0, "mutants_100pct_caught": True,
                          "negatives_ok": True, "uncommon_valid_ok": True},
            "R-mo": {"base_pass": 16, "rev_pass": 16,
                     "base_by_block": {"H": 4, "T": 4, "F": 4, "X": 4},
                     "rev_by_block": {"H": 4, "T": 4, "F": 4, "X": 4},
                     "reciprocal_pass": 8, "x3_x4_both_pass": True, "revision_reuse_count": 16,
                     "silent_wrong_acceptances": 0, "failed_blocks": []},
            "R-ode": {"base_pass": 15, "rev_pass": 15,
                      "base_by_block": {"H": 4, "T": 4, "F": 4, "X": 3},
                      "rev_by_block": {"H": 4, "T": 4, "F": 4, "X": 3}},
            "cost": {"paired_ratios": [1.1] * 16, "median_rmo_min": 12.0},
        }
        self.assertEqual(evaluate_r2_decision(base_ok)["destination"], "GO")
        # Missing / partial blocks must NOT pass GO
        empty_blk = json.loads(json.dumps(base_ok))
        empty_blk["R-mo"]["base_by_block"] = {}
        self.assertEqual(evaluate_r2_decision(empty_blk)["destination"], "STOP")
        partial_blk = json.loads(json.dumps(base_ok))
        partial_blk["R-mo"]["base_by_block"] = {"H": 4}
        self.assertEqual(evaluate_r2_decision(partial_blk)["destination"], "STOP")
        # Any R-mo silent wrong acceptance forces STOP
        sw = json.loads(json.dumps(base_ok))
        sw["R-mo"]["silent_wrong_acceptances"] = 1
        self.assertEqual(evaluate_r2_decision(sw)["destination"], "STOP")

    def test_scorecard_assembler_and_refusal_charge_and_feedback_filter(self) -> None:
        blocks = ["H", "T", "F", "X"]
        meta = {f"{b}{i}": {"block": b, "reciprocal": (b == "X" or i == 2)} for b in blocks for i in range(1, 5)}
        ok_ph = {"attempt1_passed": True, "post_repair_passed": True, "fidelity_ok": True,
                 "refused_or_missing": False, "active_author_s": 60.0, "retry_s": 0.0,
                 "run_s": 10.0, "review_s": 20.0, "silent_wrongs": 0,
                 "reused_library": True, "both_pert_dirs_ok": True}
        recs = {
            "R-mo": {fid: [{"base": dict(ok_ph), "rev": dict(ok_ph)} for _ in range(2)] for fid in meta},
            "R-ode": {fid: [{"base": dict(ok_ph), "rev": dict(ok_ph)} for _ in range(2)] for fid in meta},
        }
        # Inject one refused phase in R-ode H1 rep 0 -> must incur 1800s floor
        recs["R-ode"]["H1"][0]["rev"]["refused_or_missing"] = True
        recs["R-ode"]["H1"][0]["rev"]["active_author_s"] = 5.0
        sc = assemble_scorecard(
            recs, family_meta=meta,
            integrity={"freeze_intact": True, "custody_violations": 0, "mutants_100pct_caught": True,
                       "negatives_ok": True, "uncommon_valid_ok": True},
        )
        self.assertGreaterEqual(sc["cost"]["family_costs_s"]["R-ode"]["H1"], (90.0 + MIN_REFUSAL_CHARGE_S + 180.0) / 2.0 - 1.0)
        self.assertEqual(evaluate_r2_decision(sc)["destination"], "GO")

        # Verify NARROW reachability via assemble_scorecard when only block X fails
        recs_narrow = json.loads(json.dumps(recs))
        recs_narrow["R-mo"]["X1"][0]["rev"]["post_repair_passed"] = False
        recs_narrow["R-mo"]["X2"][0]["rev"]["post_repair_passed"] = False
        # Without explicit narrow_*_eligible flags -> defaults False -> STOP
        sc_no_flags = assemble_scorecard(
            recs_narrow, family_meta=meta,
            integrity={"freeze_intact": True, "custody_violations": 0, "mutants_100pct_caught": True,
                       "negatives_ok": True, "uncommon_valid_ok": True},
        )
        self.assertEqual(evaluate_r2_decision(sc_no_flags)["destination"], "STOP")
        # With explicit narrow_*_eligible=True and >=4 retained reciprocals -> NARROW
        meta_6rec = {f"{b}{i}": {"block": b, "reciprocal": (b != "X" and i <= 2) or b == "X"} for b in blocks for i in range(1, 5)}
        sc_narrow = assemble_scorecard(
            recs_narrow, family_meta=meta_6rec,
            integrity={"freeze_intact": True, "custody_violations": 0, "mutants_100pct_caught": True,
                       "negatives_ok": True, "uncommon_valid_ok": True,
                       "narrow_negatives_eligible": True, "narrow_uncommon_eligible": True},
        )
        dec_n = evaluate_r2_decision(sc_narrow)
        self.assertEqual(dec_n["destination"], "NARROW", dec_n)
        self.assertEqual(dec_n["dropped_block"], "X")

        # Verify author_feedback strips numeric errors/limits and hidden perturbation details, keeps reason/error
        fb = author_feedback({
            "arm": "R-mo", "task_id": "H1", "phase": "base", "passed": False,
            "feedback_class": "oracle", "affected_observables": ["T_body"],
            "reason": "Observable mismatch", "error": "diag",
            "nominal_compare": {"base.T_body": {"error": 12.3, "limit": 0.01}},
            "perturbations": [{"name": "G1_x2", "ok": False}],
        })
        self.assertNotIn("nominal_compare", fb)
        self.assertNotIn("perturbations", fb)
        self.assertEqual(fb["feedback_class"], "oracle")
        self.assertEqual(fb["reason"], "Observable mismatch")
        self.assertEqual(fb["error"], "diag")

    def test_negative_control_workflow_refusal_and_admission_and_workdir_required(self) -> None:
        # When model.mo fails G-lint (e.g. N1 T(start=T_m)), silent_wrong must be False!
        work = Path(tempfile.mkdtemp(prefix="r2-neg-test-", dir=SANDBOX_ROOT))
        sub_dir = work / "sub"
        sub_dir.mkdir()
        p1 = (ROOT / "benchmarks/r1b/phase_change/P1_PrescribedCycle.mo").read_text(encoding="utf-8")
        bad_n1 = p1.replace("H(start=H_i, fixed=true)", "T(start=T_melt, fixed=true)", 1)
        (sub_dir / "model.mo").write_text(bad_n1, encoding="utf-8")
        escrow = ROOT / ".physlab_tmp/r2_escrow"
        if escrow.is_dir():
            with self.assertRaises(ValueError):
                grade_negative_attempt("R-mo", "N1", sub_dir, escrow_dir=escrow, work_dir=None)
            r = grade_negative_attempt("R-mo", "N1", sub_dir, escrow_dir=escrow, work_dir=work / "run")
            self.assertFalse(r["passed"])
            self.assertFalse(r["silent_wrong"], r)
            self.assertEqual(r["workflow_refusal"], "RF-INIT")
            # Admitted R-ode negative (runs without refusing) -> silent_wrong=True
            sub_ode = work / "sub_ode"
            sub_ode.mkdir()
            (sub_ode / "solve.py").write_text(
                "import argparse, json\n"
                "ap = argparse.ArgumentParser(); ap.add_argument('--out'); ap.add_argument('--overrides', default='{}')\n"
                "a = ap.parse_args()\n"
                "open(a.out, 'w').write(json.dumps({'trace': {}, 'units': {'T': 'K'}, 'base': {'time': [0.0, 1.0], 'T': [273.15, 273.15]}, 'refined': {'time': [0.0, 1.0], 'T': [273.15, 273.15]}}))\n",
                encoding="utf-8",
            )
            r_ode = grade_negative_attempt("R-ode", "N1", sub_ode, escrow_dir=escrow, work_dir=work / "run_ode")
            self.assertFalse(r_ode["passed"])
            self.assertTrue(r_ode["silent_wrong"], r_ode)


if __name__ == "__main__":
    unittest.main()
