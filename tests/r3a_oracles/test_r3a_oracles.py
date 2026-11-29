"""Independent R3a oracle & trap test suite (authored by Neon before Slice B implementation).

Runs:
  1. All 11 R3a negative traps from `tests/r3a_oracles/traps.json`, asserting exact
     primary refusal under C-06 precedence (and expected rule when specified).
  2. All 9 R3a benchmark cases from `benchmarks/r3a/oracles/cases.json` against
     `benchmarks/r3a/<Id>.mo` via `run_verified_simulation` and `compare(...)`.

Expected to fail loudly before Slice B adds the R3a rows to `physlab/allowlist.toml`
and authors `benchmarks/r3a/*.mo`. Never skips silently.
"""
from __future__ import annotations

import json
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from physlab.lint import lint_file  # noqa: E402
from physlab.omc import SANDBOX_ROOT, prepare_omc_env  # noqa: E402
from physlab.receipt import run_verified_simulation  # noqa: E402
from physlab.registry import load_registry  # noqa: E402
from tests.r3a_oracles.compare import compare  # noqa: E402

CASES_JSON = ROOT / "benchmarks" / "r3a" / "oracles" / "cases.json"
TRAPS_JSON = ROOT / "tests" / "r3a_oracles" / "traps.json"


class R3aTrapsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.traps = json.loads(TRAPS_JSON.read_text(encoding="utf-8"))
        cls.registry = load_registry()
        cls.omc_env = prepare_omc_env()

    def test_all_r3a_traps(self) -> None:
        self.assertEqual(len(self.traps), 11, "Expected 11 R3a traps per C-05")
        work_root = SANDBOX_ROOT / "r3a_oracle_traps"
        shutil.rmtree(work_root, ignore_errors=True)
        work_root.mkdir(parents=True, exist_ok=True)

        for entry in self.traps:
            trap = entry["trap"]
            mo_path = ROOT / entry["file"]
            with self.subTest(trap=trap):
                self.assertTrue(mo_path.is_file(), f"Missing trap fixture: {mo_path}")
                if entry["entry"] == "lint":
                    rep = lint_file(
                        mo_path,
                        run_layer_b=True,
                        mode="simulate",
                        registry=self.registry,
                        omc_env=self.omc_env,
                    )
                    self.assertFalse(rep.ok, f"Trap {trap} unexpectedly passed lint")
                    self.assertEqual(
                        rep.refusal,
                        entry["expected_refusal"],
                        f"Trap {trap}: got refusal={rep.refusal!r}, expected={entry['expected_refusal']!r}; "
                        f"findings={[(f.rule, f.refusal, f.message) for f in rep.findings]}",
                    )
                    if entry.get("expected_rule"):
                        rules_for_refusal = {f.rule for f in rep.findings if f.refusal == entry["expected_refusal"]}
                        self.assertIn(
                            entry["expected_rule"],
                            rules_for_refusal,
                            f"Trap {trap}: expected rule {entry['expected_rule']!r} not in {rules_for_refusal}; "
                            f"findings={[(f.rule, f.refusal, f.message) for f in rep.findings]}",
                        )
                elif entry["entry"] == "simulate":
                    run_dir = work_root / trap
                    rec = run_verified_simulation(
                        mo_path,
                        work_dir=run_dir,
                        registry=self.registry,
                        omc_env=self.omc_env,
                    )
                    self.assertEqual(rec["verdict"], "refused", f"Trap {trap} unexpectedly accepted")
                    self.assertEqual(
                        rec["refusal"],
                        entry["expected_refusal"],
                        f"Trap {trap}: got refusal={rec['refusal']!r}, expected={entry['expected_refusal']!r}; "
                        f"messages={rec.get('messages')}",
                    )
                else:
                    self.fail(f"Unknown trap entry mode: {entry['entry']!r}")


class R3aOracleBenchmarksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = json.loads(CASES_JSON.read_text(encoding="utf-8"))
        cls.registry = load_registry()
        cls.omc_env = prepare_omc_env()
        cls.work_root = SANDBOX_ROOT / "r3a_oracle_benchmarks"
        shutil.rmtree(cls.work_root, ignore_errors=True)
        cls.work_root.mkdir(parents=True, exist_ok=True)

    def test_all_r3a_oracle_cases(self) -> None:
        self.assertEqual(len(self.cases), 9, "Expected 9 R3a oracle cases (E0a-E0c, E1-E5, E5b)")
        for case in self.cases:
            cid = case["id"]
            mo_path = ROOT / case["model_file"]
            with self.subTest(case=cid):
                self.assertTrue(
                    mo_path.is_file(),
                    f"Benchmark model not yet implemented at {mo_path} (expected before Slice B)",
                )
                run_dir = self.work_root / cid
                kwargs: dict = {
                    "mode": case["mode"],
                    "rtol": case.get("rtol", 1e-6),
                    "allow_pack": bool(case.get("allow_pack", False)),
                    "run_dir": run_dir,
                    "registry": self.registry,
                    "omc_env": self.omc_env,
                }
                if case["mode"] == "simulate":
                    kwargs["stop_time"] = case["stop_time"]
                if case.get("intervals") is not None:
                    kwargs["intervals"] = case["intervals"]
                if case.get("min_period") is not None:
                    kwargs["min_period"] = case["min_period"]

                receipt = run_verified_simulation(mo_path, **kwargs)
                result = compare(case, receipt, run_dir)
                self.assertTrue(
                    result["ok"],
                    f"{cid} failed oracle comparison: errors={result['errors']}; "
                    f"observables={result['observables']}; ledger={result['ledger_checks']}",
                )


if __name__ == "__main__":
    unittest.main()
