"""Regression tests for v2proto, from Pro's round-2 probes (issue #2, comment 7285494998). Python-only fixtures.
Run: python -m unittest v2proto.test_proto  (from the checkout root, with NumPy)."""
import copy, hashlib, json, tempfile, unittest
from pathlib import Path

import numpy as np

from v2proto import evidence as E, helpers as H


class R:
    def __init__(self, root, label, t, y):
        self.label, self.settings = label, {}
        self.t, self.y = np.array(t, float), np.array(y, float)
        d = Path(root) / label
        d.mkdir(exist_ok=True)
        f = d / "fixture_res.csv"
        f.write_text("time,y\n" + "".join(f"{a},{b}\n" for a, b in zip(t, y)))
        self.meta = {"status": "completed", "folder": str(d), "result_sha256": hashlib.sha256(f.read_bytes()).hexdigest()}

    ok = property(lambda self: self.meta["status"] == "completed")

    def __getitem__(self, key):
        return self.y


class Proto(unittest.TestCase):
    def setUp(self):
        self.p = Path(tempfile.mkdtemp(prefix="v2proto-test-"))
        self.runs = {k: R(self.p, k, [0, .5, 1], [1, 1, 1]) for k in ("base", "tol", "grid", "method", "step")}

    def test_A_nonfinite_variant_is_inconclusive(self):
        self.runs["grid"] = R(self.p, "grid", [0, .4, .8, 1], [1, 1, 1, 1])
        e = E.Evidence(self.p / "e.json", "t")
        with np.errstate(all="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                e.claim("q", "J", lambda r: np.mean(r["y"][r.t == .5]), self.runs, "value at .5", 1e-6)
        rp = e.doc["claims"]["q"]["reproduced"]
        self.assertEqual(rp["status"], "inconclusive")
        self.assertTrue(any("non-finite" in m and "grid" in m for m in rp["problems"]))

    def test_B_binding_covers_fields_and_document(self):
        e = E.Evidence(self.p / "e.json", "t")
        e.doc["prompt_sha256"] = "a" * 64
        e.claim("q", "J", lambda r: float(r["y"][-1]), self.runs, "final", 1e-6)
        e.answer(["q"], self.p / "a.json")
        self.assertEqual(E.verify_binding(self.p / "a.json", self.p / "e.json"), [])
        a0, e0 = json.loads((self.p / "a.json").read_text()), (self.p / "e.json").read_text()
        for key, val in (("unit", "K"), ("reproduced", "not_reproduced")):
            a = copy.deepcopy(a0); a["slots"]["q"][key] = val
            (self.p / "a.json").write_text(json.dumps(a))
            self.assertTrue(E.verify_binding(self.p / "a.json", self.p / "e.json"), key)
        a = copy.deepcopy(a0); a["slots"]["renamed"] = a["slots"].pop("q")
        (self.p / "a.json").write_text(json.dumps(a))
        self.assertTrue(E.verify_binding(self.p / "a.json", self.p / "e.json"))
        (self.p / "a.json").write_text(json.dumps(a0))
        ev = json.loads(e0); ev["prompt_sha256"] = "b" * 64
        (self.p / "e.json").write_text(json.dumps(ev, indent=1))
        self.assertTrue(E.verify_binding(self.p / "a.json", self.p / "e.json"))

    def test_C_window_ending_at_jump(self):
        r = R(self.p, "jump", [0, .25, .5, .5, .75, 1], [0, 0, 0, 1, 1, 1])
        self.assertAlmostEqual(H.mean(r, "y", 0, .5), 0.0)
        self.assertAlmostEqual(H.mean(r, "y", .5, 1), 1.0)
        self.assertAlmostEqual(H.mean(r, "y", 0, 1), 0.5)

    def test_D_cycles_is_screen_only(self):
        t = np.linspace(0, 8, 8001)
        r = R(self.p, "tail", t, np.sin(2 * np.pi * t) + np.exp(-t) + np.exp(-t / 1e6))
        out = H.cycles(r, "y", 1, 0, 8)
        self.assertTrue(out["screen_only"])
        self.assertNotIn("tail", out)  # no unqualified 'tail' that reads like a settling result
        self.assertGreater(out["means"][-1], 1.0)  # the finite-cycle statistic is what gets reported



class ProtoZu(Proto):
    """Gaps added by Zu (issue #2, comment 7285670085)."""

    def test_partial_variant_set_is_inconclusive(self):
        e = E.Evidence(self.p / "e.json", "t")
        runs = {k: self.runs[k] for k in ("base", "grid")}
        e.claim("q", "J", lambda r: float(r["y"][-1]), runs, "final", 1e-6, report="base")
        rp = e.doc["claims"]["q"]["reproduced"]
        self.assertEqual(rp["status"], "inconclusive")
        self.assertEqual(rp["executed"], ["grid"])

    def test_empty_answer_and_coverage(self):
        e = E.Evidence(self.p / "e.json", "t")
        e.claim("q", "J", lambda r: float(r["y"][-1]), self.runs, "final", 1e-6)
        e.answer([], self.p / "a.json")
        self.assertTrue(E.verify_binding(self.p / "a.json", self.p / "e.json"))
        e.answer(["q"], self.p / "a.json")
        self.assertEqual(E.verify_binding(self.p / "a.json", self.p / "e.json", expected_slots=["q"]), [])
        self.assertTrue(E.verify_binding(self.p / "a.json", self.p / "e.json", expected_slots=["q", "r"]))


if __name__ == "__main__":
    unittest.main()
