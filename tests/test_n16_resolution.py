"""N-16 (external audit F-04): output-grid aliasing must not be accepted silently.

Unit witnesses run everywhere. Native witnesses need the pinned OMC sandbox; their models are the audit witnesses
in docs/m_next_3/audit/witnesses/.
"""
import math
import unittest
from pathlib import Path

from physlab.ledger import _at, evaluate_refinement

REPO = Path(__file__).resolve().parents[1]
WITNESSES = REPO / "docs" / "m_next_3" / "audit" / "witnesses"
try:
    from physlab.omc import prepare_omc_env
    prepare_omc_env()
    HAVE_OMC = True
except Exception:  # noqa: BLE001 - the native witnesses are skipped without the pinned toolchain
    HAVE_OMC = False


def grid(n, f, stop=1.0):
    t = [stop * k / n for k in range(n + 1)]
    return {"time": t, "v": [math.sin(2 * math.pi * f * x) for x in t]}


class Interpolation(unittest.TestCase):
    def test_repeated_time_falls_back_to_linear(self):
        ts, ys = [0.0, 0.0, 0.25, 0.50], [0.0, 0.0, 25.0, 50.0]
        self.assertAlmostEqual(_at(ts, ys, 0.125, 0, 4, order=2), 12.5)

    def test_quadratic_is_exact_on_a_parabola(self):
        ts = [0.0, 0.1, 0.2, 0.3]
        self.assertAlmostEqual(_at(ts, [x * x for x in ts], 0.15, 0, 4, order=2), 0.0225)


class Resolution(unittest.TestCase):
    def test_resolved_sine_passes(self):  # 25 Hz on 501 / 5000 intervals: about 20 samples per period
        result = evaluate_refinement(grid(501, 25.0), grid(5000, 25.0), {"v": "V"}, rtol=1e-6)
        self.assertTrue(result["ok"], result["signals"])

    def test_stroboscopic_base_is_refused(self):  # the base grid samples every period at the same phase
        result = evaluate_refinement(grid(500, 500.0), grid(5000, 500.0), {"v": "V"}, rtol=1e-6)
        self.assertEqual(result["refusal"], "RF-REFINEMENT")
        self.assertFalse(result["signals"]["v"]["ok"])  # the per-signal flag includes the resolution check


@unittest.skipUnless(HAVE_OMC, "pinned OMC sandbox not present")
class NativeWitnesses(unittest.TestCase):
    def run_model(self, name, **kw):
        from physlab.receipt import run_verified_simulation
        return run_verified_simulation(WITNESSES / f"{name}.mo", **kw)

    def test_aliased_models_are_refused(self):
        for name in ("AliasRig", "AliasRCPeak", "AliasRCStrobe"):  # resistive; storage at dE/dt = 0 (owner challenge)
            with self.subTest(model=name):
                self.assertEqual(self.run_model(name)["refusal"], "RF-REFINEMENT")

    def test_resolved_controls_verify(self):
        receipt = self.run_model("Ctrl25Hz")
        self.assertEqual(receipt["verdict_physical"], "verified", receipt["messages"][-1:])
        self.assertAlmostEqual(receipt["answers"][0]["value"], 0.5, places=6)
        receipt = self.run_model("AliasRCPeak", stop_time=0.02, min_period=4e-4)
        self.assertEqual(receipt["verdict_physical"], "verified", receipt["messages"][-1:])
        self.assertAlmostEqual(receipt["answers"][0]["value"], 0.005, places=8)


if __name__ == "__main__":
    unittest.main()
