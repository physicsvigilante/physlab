"""R1b-1 qualification of PhysLab.Pack.PhaseChangeBody against live, isolated OMC 1.27.1 + MSL 4.1.0.

Run with: python -m unittest tests.test_r1b1_phase_change -v

Every positive topology goes through run_verified_simulation (G-lint A0/A/B, 10x refinement, refined-grid
energy/entropy ledgers, dual-verdict receipt) and is then compared with closed-form oracles under the
custom-pack protocol section 1 acceptance |e_z| <= a_z + r S_z (r = 2e-4).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import tempfile
import unittest
from pathlib import Path

from physlab.lint import lint_source
from physlab.omc import SANDBOX_ROOT, prepare_omc_env, read_csv_columns
from physlab.receipt import _native_run, canonical_json, run_verified_simulation
from physlab.registry import load_registry
from tests._runroot import RunRootCleanup  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "benchmarks" / "r1b" / "phase_change"
PACK_PKG = ROOT / "physlab" / "pack" / "PhysLab" / "package.mo"
PHASE_CHANGE_MO = ROOT / "physlab" / "pack" / "PhysLab" / "Pack" / "PhaseChangeBody.mo"
# OMC 1.27.1 discovers PhysLab/Pack/ from the top-level package.mo; a separate loadFile of
# Pack/package.mo is rejected ("Expected the package to have within ;"). Reloading the component file
# afterwards is clean and puts its SHA-256 into the receipt's pack custody.
PACK_FILES = [PACK_PKG, PHASE_CHANGE_MO]

M, LAT, CP_S, CP_L, T_M, T_MIN, T_MAX = 0.1, 334000.0, 2100.0, 4200.0, 273.15, 250.0, 380.0
C_S, C_L, J = M * CP_S, M * CP_L, M * LAT
R_EXACT = 2e-4
FLOOR = {"K": 1e-6, "J": 1e-4, "W": 1e-5, "1": 1e-7, "m": 1e-7, "m/s": 1e-7, "s": 1e-6, "J/K": 1e-7}


def temperature(h):
    return T_M + h / C_S if h < 0 else T_M if h <= J else T_M + (h - J) / C_L


def fraction(h):
    return min(1.0, max(0.0, h / J))


def phase(h, tol=1e-6):
    return "solid" if h < -tol else "liquid" if h > J + tol else "plateau"


def chronology(values):
    labels = [phase(h) for h in values]
    return [x for i, x in enumerate(labels) if i == 0 or x != labels[i - 1]]


def entropy(h):
    """Relative store entropy (J/K) from section 2.1, referenced to pure solid at T_m."""
    return (C_S * math.log(min(temperature(h), T_M) / T_M) + min(max(h, 0.0), J) / T_M
            + C_L * math.log(max(temperature(h), T_M) / T_M))


class PhaseChangeQualification(RunRootCleanup, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = prepare_omc_env()
        cls.registry = load_registry()
        SANDBOX_ROOT.mkdir(exist_ok=True)
        cls.root = Path(tempfile.mkdtemp(prefix="r1b1-", dir=SANDBOX_ROOT))

    # ------------------------------------------------------------------ harness
    def qualify(self, model, case, stop, period, overrides=None, pack_row=True):
        root = self.root / case
        receipt = run_verified_simulation(FIXTURES / f"{model}.mo", stop_time=stop, rtol=1e-6, min_period=period,
                                          overrides=overrides, work_dir=root, omc_env=self.env, registry=self.registry,
                                          extra_mo_files=PACK_FILES, allow_pack=True)
        folder = next(root.iterdir())
        self.assertEqual(json.loads((folder / "receipt.json").read_bytes()), receipt)
        self.assertEqual(receipt["receipt_sha256"], hashlib.sha256(canonical_json(receipt).encode()).hexdigest())
        self.assertEqual(receipt["verdict_physical"], "verified", (case, receipt["messages"], receipt.get("lint")))
        self.assertEqual(receipt["verdict_lesson"], "pending_review")
        self.assertEqual(receipt["verdict"], "accepted")
        self.assertIsNone(receipt["refusal"])
        layers = receipt["lint"].get("effective_layers", receipt["lint"]["layers"])
        self.assertEqual(layers, {"A0": "pass", "A": "pass", "B": "pass"})
        self.assertEqual("W1-P01" in receipt["model"]["rows_used"], pack_row)
        self.assertEqual(set(receipt["toolchain"]["pack_sha256"]),  # M-next-2 RC-3: full pack tree, root package only
                         {"PhysLab/package.mo", "PhysLab/Pack/package.mo", "PhysLab/Pack/PhaseChangeBody.mo",
                          "PhysLab/Pack/IdealGasCylinder.mo"})
        self.assertTrue(all(m.get("disposition") == "record" for m in receipt["messages"]), receipt["messages"])
        self.assertTrue(receipt["refinement"]["ok"])
        self.assertEqual(receipt["ledger"]["gate"], "refined")
        self.assertTrue(receipt["ledger"]["ok"])
        self.assertTrue(receipt["ledger"]["base"]["ok"])
        self.assertGreaterEqual(receipt["ledger"]["second_law"]["sigma_min"], -FLOOR["J/K"])
        for override in receipt["overrides"]:
            self.assertEqual(override["base"], override["refined"])
        cols = read_csv_columns(folder / "refined" / f"{model}_res.csv")
        base_cols = read_csv_columns(folder / "base" / f"{model}_res.csv")
        events = [x for x in receipt["run"]["refined"]["events"] if x < stop]
        base_events = [x for x in receipt["run"]["base"]["events"] if x < stop]
        self.assertEqual(len(events), len(base_events))
        self._last_base = (base_cols, base_events)
        return receipt, cols, events

    def accept_protocol_grid(self, name, cols, key, exact_fn, unit, metrics, r=R_EXACT, scale=None, n_pts=201):
        """Protocol §1: evaluate oracle on endpoints, both event sides, and 201 interior points per smooth span."""
        t, y = cols["time"], cols[key]
        splits = [i for i in range(1, len(t)) if t[i] == t[i - 1]]
        spans = list(zip([0, *splits], [*splits, len(t)]))
        sim_vals, exact_vals = [], []
        for span_i, (lo, hi) in enumerate(spans):
            t0, t1 = t[lo], t[hi - 1]
            # Endpoints + both event sides
            for idx in (lo, hi - 1):
                sim_vals.append(y[idx])
                exact_vals.append(exact_fn(t[idx], span_i))
            if t1 > t0:
                j = lo
                for k in range(1, n_pts + 1):
                    tk = t0 + (t1 - t0) * k / (n_pts + 1)
                    while j + 1 < hi - 1 and t[j + 1] < tk:
                        j += 1
                    w = (tk - t[j]) / (t[j + 1] - t[j]) if t[j + 1] > t[j] else 0.0
                    sim_vals.append(y[j] + w * (y[j + 1] - y[j]))
                    exact_vals.append(exact_fn(tk, span_i))
        return self.accept(name, sim_vals, exact_vals, unit, metrics, r=r, scale=scale)

    def accept(self, name, simulated, exact, unit, metrics, r=R_EXACT, scale=None):
        error = max(abs(a - b) for a, b in zip(simulated, exact))
        scale = (max(exact) - min(exact)) if scale is None else scale
        limit = FLOOR[unit] + r * scale
        self.assertLessEqual(error, limit, (name, error, limit))
        metrics[name] = error
        return error

    def accept_events(self, events, expected, metrics, start=0.0):
        self.assertEqual(len(events), len(expected), events)
        worst, previous = 0.0, start
        for got, want in zip(events, expected):
            limit = FLOOR["s"] + R_EXACT * (want - previous)
            self.assertLessEqual(abs(got - want), limit, (events, expected))
            worst, previous = max(worst, abs(got - want)), want
        metrics["event_times_s"] = [round(x, 9) for x in events]
        metrics["event_time_err_s"] = worst

    def assert_continuous_at_events(self, cols, keys, units):
        t = cols["time"]
        for i in range(1, len(t)):
            if t[i] == t[i - 1]:
                for key, unit in zip(keys, units):
                    self.assertLessEqual(abs(cols[key][i] - cols[key][i - 1]), FLOOR[unit] + 1e-9 * J, (key, t[i]))

    def record(self, case, receipt, **metrics):
        ledger = receipt["ledger"]
        result = {**metrics, "refinement_max_rel_dev": receipt["refinement"]["max_rel_dev"],
                  "refinement_event_time_dev_s": receipt["refinement"]["event_time_dev"],
                  "energy_residual_j": {k: x["max_abs_residual"] for k, x in ledger["first_law"].items()},
                  "element_energy_residual_j": max(x["max_abs_residual"] for x in ledger["elements"].values()),
                  "entropy_residual_j_per_k": ledger["second_law"]["closure"]["max_abs_residual"],
                  "net_entropy_generated_j_per_k": ledger["second_law"]["net_entropy_generated"],
                  "sigma_min": ledger["second_law"]["sigma_min"], "samples": receipt["run"]["refined"]["samples"]}
        print(f"\n{case}: {json.dumps(result, sort_keys=True)}", flush=True)

    def check_store_ledger(self, cols, name, metrics):
        """Store rows Delta H = int q dt and Delta S = int q/T dt, evaluated independently of ledger.py."""
        t, h, q, tp = cols["time"], cols[f"{name}.H"], cols[f"{name}.port.Q_flow"], cols[f"{name}.port.T"]
        e_int, s_int, e_err, s_err, e_scale, s_scale = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        for i in range(1, len(t)):
            dt = t[i] - t[i - 1]
            e_int += 0.5 * (q[i] + q[i - 1]) * dt
            s_int += 0.5 * (q[i] / tp[i] + q[i - 1] / tp[i - 1]) * dt
            e_scale += 0.5 * (abs(q[i]) + abs(q[i - 1])) * dt
            s_scale += 0.5 * (abs(q[i] / tp[i]) + abs(q[i - 1] / tp[i - 1])) * dt
            e_err = max(e_err, abs(h[i] - h[0] - e_int))
            s_err = max(s_err, abs(entropy(h[i]) - entropy(h[0]) - s_int))
        self.assertLessEqual(e_err, FLOOR["J"] + 2e-5 * e_scale)
        self.assertLessEqual(s_err, FLOOR["J/K"] + 2e-5 * s_scale)
        metrics[f"{name}_energy_row_residual_j"] = e_err
        metrics[f"{name}_entropy_row_residual_j_per_k"] = s_err

    # ------------------------------------------------------------------ static component contract
    def test_component_contract_and_budget(self):
        source = PHASE_CHANGE_MO.read_text(encoding="utf-8")
        loc = len(source.splitlines())
        self.assertLessEqual(loc, 60)
        row = self.registry.get_class("PhysLab.Pack.PhaseChangeBody")
        declared = dict(re.findall(r"^\s*parameter Modelica\.Units\.SI\.\w+ (\w+)( =)?", source, re.M))
        # M-next-2 C-02.6 (1d) / contract v1.1 A-1: envelope bounds are optional with defaults; physical ones are not.
        self.assertEqual(set(declared), set(row["mandatory"]) | set(row["optional"]))
        self.assertTrue(all(declared[k] == "" for k in row["mandatory"]), "physical parameters carry no default")
        self.assertTrue(all(declared[k] == " =" for k in row["optional"]), "envelope bounds carry pack defaults")
        self.assertEqual(re.findall(r"^\s*(Modelica\.\S+Interfaces\.\w+) (\w+)", source, re.M),
                         [("Modelica.Thermal.HeatTransfer.Interfaces.HeatPort_a", "port")])
        self.assertEqual(row["init"]["vars"], ["H"])
        self.assertEqual(row["node_policy"], "finite_resistance_only")
        self.assertIn("H(stateSelect=StateSelect.always)", source)
        code = re.sub(r'"(?:[^"\\]|\\.)*"', '""', source)  # ignore descriptions and documentation text
        self.assertNotRegex(code, r"\bfixed\s*=|\bsmooth\b|\bnoEvent\b|\breinit\b|\bpre\(|\bwhen\b|\bhomotopy\b")
        self.assertEqual(len(re.findall(r"\bder\(", source)), 1)
        for name in ("H", "T", "f_liq", "C_s", "C_l", "J"):
            self.assertRegex(source, rf"\b{name}\b")
        print(f"\nPhaseChangeBody.mo: {loc} LOC, sha256={hashlib.sha256(PHASE_CHANGE_MO.read_bytes()).hexdigest()}")

    # ------------------------------------------------------------------ topology 1: prescribed rate
    def test_prescribed_rate_full_cycle(self):
        receipt, cols, events = self.qualify("P1_PrescribedCycle", "cycle", 760.0, 21.0)
        t, h, temp, frac, q = (cols[k] for k in ("time", "pcm.H", "pcm.T", "pcm.f_liq", "pcm.port.Q_flow"))
        metrics = {}
        self.accept_events(events, [21.0, 355.0, 380.0, 405.0, 739.0], metrics)
        h_exact = [-2100.0 + 100.0 * min(x, 380.0) - 100.0 * max(x - 380.0, 0.0) for x in t]
        self.accept("H_err_j", h, h_exact, "J", metrics)
        self.accept("T_err_k", temp, [temperature(x) for x in h_exact], "K", metrics)
        self.accept("f_liq_err", frac, [fraction(x) for x in h_exact], "1", metrics)
        base_cols, base_events = self._last_base
        self.accept_events(base_events, [21.0, 355.0, 380.0, 405.0, 739.0], {})
        h_fn = lambda x, _i: -2100.0 + 100.0 * min(x, 380.0) - 100.0 * max(x - 380.0, 0.0)
        for tag, c in (("base", base_cols), ("refined", cols)):
            self.accept_protocol_grid(f"H_grid_{tag}_j", c, "pcm.H", h_fn, "J", metrics)
            self.accept_protocol_grid(f"T_grid_{tag}_k", c, "pcm.T", lambda x, s: temperature(h_fn(x, s)), "K", metrics)
            self.accept_protocol_grid(f"f_grid_{tag}", c, "pcm.f_liq", lambda x, s: fraction(h_fn(x, s)), "1", metrics)
            self.accept_protocol_grid(f"q_grid_{tag}_w", c, "pcm.port.Q_flow", lambda x, s: 100.0 if s < 3 else -100.0, "W", metrics)
        # Signed fluxes on both sides of the reversal: +100 W into the store, then -100 W.
        sides = [i for i in range(1, len(t)) if t[i] == t[i - 1] and abs(t[i] - 380.0) < 1e-3]
        self.assertEqual(len(sides), 1)
        self.assertAlmostEqual(q[sides[0] - 1], 100.0, delta=FLOOR["W"])
        self.assertAlmostEqual(q[sides[0]], -100.0, delta=FLOOR["W"])
        self.accept("q_err_w", q, [100.0 if i < sides[0] else -100.0 for i in range(len(t))], "W", metrics)
        self.assertEqual(chronology(h), ["solid", "plateau", "liquid", "plateau", "solid"])
        self.assert_continuous_at_events(cols, ["pcm.H", "pcm.T"], ["J", "K"])
        plateau = [x for x, y in zip(t, h) if 0.0 <= y <= J]
        metrics["plateau_T_max_dev_k"] = max(abs(y - T_M) for y, z in zip(temp, h) if 0.0 <= z <= J)
        self.assertLessEqual(metrics["plateau_T_max_dev_k"], FLOOR["K"])
        metrics["plateau_durations_s"] = [events[1] - events[0], events[4] - events[3]]
        for duration in metrics["plateau_durations_s"]:
            self.assertAlmostEqual(duration, J / 100.0, delta=FLOOR["s"] + R_EXACT * 334.0)
        self.assertGreater(len(plateau), 0)
        self.check_store_ledger(cols, "pcm", metrics)
        self.record("P1_cycle", receipt, **metrics)

    def test_prescribed_rate_mid_plateau_reversal(self):
        receipt, cols, events = self.qualify("P1_PrescribedCycle", "mid_plateau", 297.0, 10.0,
                                             overrides={"H_i": J / 2, "t_rev": 60.0})
        t, h, temp, frac = (cols[k] for k in ("time", "pcm.H", "pcm.T", "pcm.f_liq"))
        metrics = {}
        self.accept_events(events, [60.0, 287.0], metrics)
        self.assertAlmostEqual(events[1] - events[0], 227.0, delta=FLOOR["s"] + R_EXACT * 227.0)
        h_exact = [J / 2 + 100.0 * min(x, 60.0) - 100.0 * max(x - 60.0, 0.0) for x in t]
        self.accept("H_err_j", h, h_exact, "J", metrics)
        self.accept("T_err_k", temp, [temperature(x) for x in h_exact], "K", metrics)
        self.accept("f_liq_err", frac, [fraction(x) for x in h_exact], "1", metrics)
        base_cols, base_events = self._last_base
        self.accept_events(base_events, [60.0, 287.0], {})
        h_fn = lambda x, _i: J / 2 + 100.0 * min(x, 60.0) - 100.0 * max(x - 60.0, 0.0)
        for tag, c in (("base", base_cols), ("refined", cols)):
            self.accept_protocol_grid(f"H_grid_{tag}_j", c, "pcm.H", h_fn, "J", metrics)
            self.accept_protocol_grid(f"T_grid_{tag}_k", c, "pcm.T", lambda x, s: temperature(h_fn(x, s)), "K", metrics)
            self.accept_protocol_grid(f"f_grid_{tag}", c, "pcm.f_liq", lambda x, s: fraction(h_fn(x, s)), "1", metrics)
            self.accept_protocol_grid(f"q_grid_{tag}_w", c, "pcm.port.Q_flow", lambda x, s: 100.0 if s < 1 else -100.0, "W", metrics)
        # Reversal inside the plateau leaves T = T_m on both sides and flips df/dt from +1/334 to -1/334 s^-1.
        i = next(k for k in range(1, len(t)) if t[k] == t[k - 1] and abs(t[k] - 60.0) < 1e-3)
        self.assertLessEqual(max(abs(temp[i - 1] - T_M), abs(temp[i] - T_M)), FLOOR["K"])
        slope = lambda a, b: (frac[b] - frac[a]) / (t[b] - t[a])
        before, after = slope(i - 20, i - 1), slope(i, i + 20)
        self.assertAlmostEqual(before, 100.0 / J, delta=1e-9)
        self.assertAlmostEqual(after, -100.0 / J, delta=1e-9)
        metrics["df_dt_before_after_per_s"] = [before, after]
        self.assertEqual(chronology(h), ["plateau", "solid"])
        self.assertAlmostEqual(temp[-1], T_M - 1000.0 / C_S, delta=FLOOR["K"] + R_EXACT * 1000.0 / C_S)
        self.assert_continuous_at_events(cols, ["pcm.H", "pcm.T"], ["J", "K"])
        self.check_store_ledger(cols, "pcm", metrics)
        self.record("P1_mid_plateau_reversal", receipt, **metrics)

    # ------------------------------------------------------------------ topology 2: two links + second store
    def test_two_links_and_second_latent_store(self):
        finals = {}
        for g12 in (3.0, 6.0):
            with self.subTest(G_12=g12):
                g_sum = 4.0 + 2.0 + g12
                receipt, cols, events = self.qualify("P2_TwoStoreLinks", f"two_store_G12_{g12:g}", 267.0,
                                                     C_L / g_sum, overrides=None if g12 == 3.0 else {"G_12": g12})
                t, h1, h2, t1, t2 = (cols[k] for k in ("time", "pcm1.H", "pcm2.H", "pcm1.T", "pcm2.T"))
                qh, qc, q12 = (cols[k] for k in ("link_h.Q_flow", "link_c.Q_flow", "link_12.Q_flow"))
                metrics = {}
                self.accept_events(events, [167.0], metrics)
                split = next(i for i in range(1, len(t)) if t[i] == t[i - 1])
                pre, post = range(split), range(split, len(t))

                def theta(tau):
                    return 100.0 * (1.0 - math.exp(-g_sum * tau / C_L)) / g_sum

                def h2_exact(tau):
                    return J / 3 + 100.0 * g12 / g_sum * (tau - C_L / g_sum * (1.0 - math.exp(-g_sum * tau / C_L)))

                taus = [max(x - 167.0, 0.0) for x in t]
                h1_exact = [J / 2 + 100.0 * x if x <= 167.0 else J + C_L * theta(tau) for x, tau in zip(t, taus)]
                theta_exact = [theta(tau) for tau in taus]
                self.accept("H1_err_j", h1, h1_exact, "J", metrics)
                self.accept("theta1_err_k", [x - T_M for x in t1], theta_exact, "K", metrics)
                self.accept("H2_err_j", h2, [h2_exact(tau) for tau in taus], "J", metrics,
                            scale=max(h2_exact(100.0) - J / 3, 1.0))
                base_cols, base_events = self._last_base
                self.accept_events(base_events, [167.0], {})
                for tag, c in (("base", base_cols), ("refined", cols)):
                    self.accept_protocol_grid(f"H1_grid_{tag}_j", c, "pcm1.H",
                        lambda x, _s: J / 2 + 100.0 * x if x <= 167.0 else J + C_L * theta(max(x - 167.0, 0.0)), "J", metrics)
                    self.accept_protocol_grid(f"T1_grid_{tag}_k", c, "pcm1.T",
                        lambda x, _s: T_M + theta(max(x - 167.0, 0.0)), "K", metrics)
                    self.accept_protocol_grid(f"H2_grid_{tag}_j", c, "pcm2.H",
                        lambda x, _s: h2_exact(max(x - 167.0, 0.0)), "J", metrics, scale=max(h2_exact(100.0) - J / 3, 1.0))
                    self.accept_protocol_grid(f"q12_grid_{tag}_w", c, "link_12.Q_flow",
                        lambda x, _s: g12 * theta(max(x - 167.0, 0.0)), "W", metrics, scale=g12 * theta(100.0))
                # Before exhaustion: both reservoir fluxes nonzero and summing to +100 W, zero inter-store flux.
                self.accept("pre_hot_flux_err_w", [qh[i] for i in pre], [120.0] * len(pre), "W", metrics, scale=120.0)
                self.accept("pre_cold_flux_err_w", [qc[i] for i in pre], [20.0] * len(pre), "W", metrics, scale=20.0)
                metrics["pre_inter_store_flux_max_w"] = max(abs(q12[i]) for i in pre)
                self.assertLessEqual(metrics["pre_inter_store_flux_max_w"], FLOOR["W"])
                metrics["pre_H2_drift_j"] = max(abs(h2[i] - J / 3) for i in pre)
                self.assertLessEqual(metrics["pre_H2_drift_j"], FLOOR["J"])
                self.accept("post_inter_store_flux_err_w", [q12[i] for i in post],
                            [g12 * theta_exact[i] for i in post], "W", metrics, scale=g12 * theta(100.0))
                self.assertLessEqual(max(abs(x - T_M) for x in t2), FLOOR["K"])
                self.assertEqual(chronology(h1), ["plateau", "liquid"])
                self.assertEqual(chronology(h2), ["plateau"])
                self.assert_continuous_at_events(cols, ["pcm1.H", "pcm1.T", "pcm2.H"], ["J", "K", "J"])
                self.check_store_ledger(cols, "pcm1", metrics)
                self.check_store_ledger(cols, "pcm2", metrics)
                finals[g12] = (t1[-1] - T_M, h2[-1] - J / 3, events[0])
                self.record(f"P2_two_store_G12_{g12:g}", receipt, **metrics)
        # Reciprocal influence: a stronger link slows sensible heating of store 1 and speeds melting of
        # store 2, while the exhaustion time (zero inter-store flux on a shared plateau) is G_12-independent.
        self.assertLess(finals[6.0][0], finals[3.0][0])
        self.assertGreater(finals[6.0][1], finals[3.0][1])
        self.assertAlmostEqual(finals[6.0][2], finals[3.0][2], delta=FLOOR["s"] + R_EXACT * 167.0)
        print(f"\nP2_reciprocity: theta1(267)={finals[3.0][0]:.9f}->{finals[6.0][0]:.9f} K, "
              f"dH2(267)={finals[3.0][1]:.6f}->{finals[6.0][1]:.6f} J", flush=True)

    # ------------------------------------------------------------------ topology 3: P-10 threshold approach
    def test_threshold_equilibrium_chatter(self):
        for case, h0, stop in (("below_melt", -210.0, 600.0), ("above_exhaustion", J + 420.0, 600.0),
                               ("below_melt_long", -210.0, 3000.0)):
            with self.subTest(case=case):
                below = h0 < 0
                tau = (C_S if below else C_L) / 2.0
                receipt, cols, events = self.qualify("P3_ThresholdApproach", f"threshold_{case}", stop, tau,
                                                     overrides=None if h0 == -210.0 else {"H_i": h0})
                t, h, temp, q = (cols[k] for k in ("time", "pcm.H", "pcm.T", "pcm.port.Q_flow"))
                metrics = {"events": len(events), "event_times_s": events}
                # Bounded event count: an asymptotic approach to the threshold produces no switching at all.
                self.assertEqual(events, [])
                edge = 0.0 if below else J
                h_exact = [edge + (h0 - edge) * math.exp(-x / tau) for x in t]
                self.accept("H_err_j", h, h_exact, "J", metrics)
                self.accept("T_err_k", temp, [temperature(x) for x in h_exact], "K", metrics)
                self.accept("q_err_w", q, [-2.0 * (temperature(x) - T_M) for x in h_exact], "W", metrics)
                base_cols, _ = self._last_base
                for tag, c in (("base", base_cols), ("refined", cols)):
                    h_p3 = lambda x, _s: edge + (h0 - edge) * math.exp(-x / tau)
                    self.accept_protocol_grid(f"H_grid_{tag}_j", c, "pcm.H", h_p3, "J", metrics)
                    self.accept_protocol_grid(f"T_grid_{tag}_k", c, "pcm.T", lambda x, s: temperature(h_p3(x, s)), "K", metrics)
                    self.accept_protocol_grid(f"q_grid_{tag}_w", c, "pcm.port.Q_flow",
                        lambda x, s: -2.0 * (temperature(h_p3(x, s)) - T_M), "W", metrics)
                if below:
                    metrics["H_max_j"] = max(h)
                    self.assertLessEqual(metrics["H_max_j"], 1e-6)
                    self.assertTrue(all(b >= a - FLOOR["J"] for a, b in zip(h, h[1:])))
                else:
                    metrics["H_min_minus_J_j"] = min(h) - J
                    self.assertGreaterEqual(metrics["H_min_minus_J_j"], -1e-6)
                    self.assertTrue(all(b <= a + FLOOR["J"] for a, b in zip(h, h[1:])))
                self.assertTrue(all(y < 0.0 for y in h) if below else all(y > J for y in h))
                metrics["final_T_gap_k"] = temp[-1] - T_M
                self.check_store_ledger(cols, "pcm", metrics)
                self.record(f"P3_threshold_{case}", receipt, **metrics)

    # ------------------------------------------------------------------ X1: damper into the phase store
    def test_cross_domain_damper_into_phase_change(self):
        decay, w = 0.5, math.sqrt(4.0 - 0.25)
        for case, t_amb in (("leak_at_T_m", T_M), ("leak_from_283K", 283.15)):
            with self.subTest(case=case):
                receipt, cols, events = self.qualify("X1_DamperIntoPhaseChange", f"x1_{case}", 20.0,
                                                     # 1/(4 decay): the base-grid trapezoid on the oscillating
                                                     # loss power then also closes, not only the refined gate.
                                                     0.25 / decay, overrides=None if t_amb == T_M else {"T_amb": t_amb})
                t, x, v, h, temp, q_leak, loss = (cols[k] for k in (
                    "time", "body.s", "body.v", "pcm.H", "pcm.T", "leak.Q_flow", "damper.lossPower"))
                metrics = {}
                self.assertEqual(events, [])
                x_exact = [math.exp(-decay * s) * (math.cos(w * s) + decay / w * math.sin(w * s)) for s in t]
                v_exact = [-(4.0 / w) * math.exp(-decay * s) * math.sin(w * s) for s in t]
                self.accept("x_err_m", x, x_exact, "m", metrics)
                self.accept("v_err_m_s", v, v_exact, "m/s", metrics)
                mech = [0.5 * 2.0 * b * b + 0.5 * 8.0 * a * a for a, b in zip(x_exact, v_exact)]
                w_loss = [4.0 - e for e in mech]
                q_in = 0.2 * (t_amb - T_M)  # leak into the store at the plateau temperature
                # Delta H = W_loss - Q_leak, with Q_leak = -q_in * t heat leaving through the finite link.
                self.accept("dH_err_j", [y - J / 2 for y in h], [wl + q_in * s for wl, s in zip(w_loss, t)], "J",
                            metrics, scale=max(4.0 + abs(q_in) * 20.0, 4.0))
                base_cols, _ = self._last_base
                def _h_x1(s, _i):
                    xs = math.exp(-decay * s) * (math.cos(w * s) + decay / w * math.sin(w * s))
                    vs = -(4.0 / w) * math.exp(-decay * s) * math.sin(w * s)
                    return J / 2 + (4.0 - (0.5 * 2.0 * vs * vs + 0.5 * 8.0 * xs * xs)) + q_in * s
                for tag, c in (("base", base_cols), ("refined", cols)):
                    self.accept_protocol_grid(f"x_grid_{tag}_m", c, "body.s",
                        lambda s, _i: math.exp(-decay * s) * (math.cos(w * s) + decay / w * math.sin(w * s)), "m", metrics)
                    self.accept_protocol_grid(f"v_grid_{tag}_m_s", c, "body.v",
                        lambda s, _i: -(4.0 / w) * math.exp(-decay * s) * math.sin(w * s), "m/s", metrics)
                    self.accept_protocol_grid(f"H_grid_{tag}_j", c, "pcm.H", _h_x1, "J", metrics,
                                              scale=max(4.0 + abs(q_in) * 20.0, 4.0))
                    self.accept_protocol_grid(f"q_leak_grid_{tag}_w", c, "leak.Q_flow",
                        lambda _s, _i: -q_in, "W", metrics, scale=max(abs(q_in), 1.0))
                self.accept("leak_flux_err_w", q_leak, [-q_in] * len(t), "W", metrics, scale=max(abs(q_in), 1.0))
                metrics["plateau_T_max_dev_k"] = max(abs(y - T_M) for y in temp)
                self.assertLessEqual(metrics["plateau_T_max_dev_k"], FLOOR["K"])
                self.assertTrue(all(p >= -FLOOR["W"] for p in loss))
                combined = [0.5 * 2.0 * b * b + 0.5 * 8.0 * a * a + y - q_in * s for a, b, y, s in zip(x, v, h, t)]
                metrics["combined_mech_thermal_drift_j"] = max(abs(c - combined[0]) for c in combined)
                self.assertLessEqual(metrics["combined_mech_thermal_drift_j"], FLOOR["J"] + 2e-5 * (4.0 + abs(q_in) * 20))
                transfers = receipt["ledger"]["transfers"]["damper"]
                metrics["damper_transfer_j"] = transfers["work"]
                self.assertAlmostEqual(transfers["work"], w_loss[-1], delta=FLOOR["J"] + 2e-5 * 4.0)
                self.assertTrue(receipt["ledger"]["first_law"]["combined"]["ok"])
                self.assertGreater(receipt["ledger"]["second_law"]["net_entropy_generated"], 0.0)
                self.check_store_ledger(cols, "pcm", metrics)
                self.record(f"X1_{case}", receipt, **metrics)

    # ------------------------------------------------------------------ negative controls
    def refused(self, source, name, code, needle):
        model = re.search(r"\bmodel (\w+)", source)[1]
        target = self.root / "negative" / name / f"{model}.mo"
        target.parent.mkdir(parents=True)
        target.write_text(source, encoding="utf-8")
        receipt = run_verified_simulation(target, work_dir=self.root / "negative" / name, omc_env=self.env,
                                          registry=self.registry, extra_mo_files=PACK_FILES, allow_pack=True)
        self.assertEqual(receipt["verdict"], "refused")
        self.assertEqual(receipt["verdict_physical"], "refused")
        self.assertEqual(receipt["refusal"], code, receipt["lint"])
        hits = [f for f in receipt["lint"]["findings"] if f["refusal"] == code and needle in f["message"]]
        self.assertTrue(hits, receipt["lint"]["findings"])
        print(f"\n{name}: {receipt['refusal']} {hits[0]['rule']} {hits[0]['message']}", flush=True)
        return receipt

    def test_n1_plateau_temperature_initialization_refused(self):
        p1 = (FIXTURES / "P1_PrescribedCycle.mo").read_text(encoding="utf-8")
        fixed_t = p1.replace("H(start=H_i, fixed=true)", "T(start=T_melt, fixed=true)")
        initial_t = p1.replace(", H(start=H_i, fixed=true)", "").replace(
            "equation\n", "initial equation\n  pcm.T = T_melt;\nequation\n", 1)
        fixed_h_no_start = p1.replace("H(start=H_i, fixed=true)", "H(fixed=true)")
        p3 = (FIXTURES / "P3_ThresholdApproach.mo").read_text(encoding="utf-8")
        initial_der_h = p3.replace(", H(start=H_i, fixed=true)", "").replace(
            "equation\n", "initial equation\n  der(pcm.H) = 0;\nequation\n", 1)
        self.assertNotEqual(fixed_t, p1)
        self.assertNotEqual(fixed_h_no_start, p1)
        self.assertIn("initial equation", initial_t)
        self.assertIn("der(pcm.H) = 0", initial_der_h)
        self.refused(fixed_t, "N1_fixed_T", "RF-INIT", "pcm.T")
        self.refused(initial_t, "N1_initial_equation_T", "RF-INIT", "pcm.T=T_melt")
        self.refused(fixed_h_no_start, "N1_fixed_H_no_start", "RF-INIT", "explicit start=")
        self.refused(initial_der_h, "N1_initial_equation_der_H", "RF-INIT", "singular")
        # Valid counterpart: an initial equation on the registry init var H is admitted.
        initial_h = p1.replace(", H(start=H_i, fixed=true)", "").replace(
            "equation\n", "initial equation\n  pcm.H = H_i;\nequation\n", 1)
        self.assertTrue(lint_source(initial_h, allow_pack=True, run_layer_b=False).ok)
        # Why the gate is needed: bypassing G-lint, OMC silently accepts T(0) = T_m and returns whichever
        # plateau enthalpy the start guess happens to supply (balanced but singular: any H in [0, J]).
        seen = {}
        for guess in (0.0, 5000.0):
            folder = self.root / "negative" / f"singular_{guess:g}"
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / "P1_PrescribedCycle.mo"
            mods = "T(start=T_melt, fixed=true)" if guess == 0.0 else f"H(start={guess!r}), T(start=T_melt, fixed=true)"
            path.write_text(p1.replace("H(start=H_i, fixed=true)", mods), encoding="utf-8")
            cols, *_ = _native_run(self.env, self.registry, [*PACK_FILES, path], "P1_PrescribedCycle",
                                   folder / "run", 0.0, 10.0, 100, 1e-6, 0.1, {}, [])
            self.assertAlmostEqual(cols["pcm.T"][0], T_M, delta=FLOOR["K"])
            seen[guess] = cols["pcm.H"][0]
        self.assertAlmostEqual(seen[0.0], 0.0, delta=FLOOR["J"])
        self.assertAlmostEqual(seen[5000.0], 5000.0, delta=FLOOR["J"])
        print(f"\nN1_ungated_omc: H(0) follows the start guess {seen} with T(0)=T_m", flush=True)

    def test_rf_node_direct_connections_refused(self):
        p2 = (FIXTURES / "P2_TwoStoreLinks.mo").read_text(encoding="utf-8")
        p3 = (FIXTURES / "P3_ThresholdApproach.mo").read_text(encoding="utf-8")
        b3 = (ROOT / "benchmarks" / "r1a" / "w1_compose" / "B3_HeatedPipeFHF.mo").read_text(encoding="utf-8")
        clamp = (p3.replace("  connect(pcm.port, link.port_a);\n  connect(link.port_b, bath.port);\n",
                            "  connect(pcm.port, bath.port);\n")
                 .replace("  Modelica.Thermal.HeatTransfer.Components.ThermalConductor link(G=G_link);\n", "")
                 .replace('{"pcm", "link", "bath"}', '{"pcm", "bath"}')
                 .replace('{{"pcm.port", "link.port_a"},\n          {"link.port_b", "bath.port"}}',
                          '{{"pcm.port", "bath.port"}}'))
        stores = (p2.replace("  connect(pcm1.port, link_12.port_a);\n  connect(link_12.port_b, pcm2.port);\n",
                             "  connect(pcm1.port, pcm2.port);\n")
                  .replace("  Modelica.Thermal.HeatTransfer.Components.ThermalConductor link_12(G=G_12);\n", "")
                  .replace(', "link_12"}', "}")
                  .replace('{"pcm1.port", "link_12.port_a"},\n          {"link_12.port_b", "pcm2.port"}}',
                           '{"pcm1.port", "pcm2.port"}}')
                  .replace('expr="link_12.Q_flow"', 'expr="pcm2.port.Q_flow"'))
        params = "".join(f"  parameter Modelica.Units.SI.{typ} {name} = {value!r};\n" for typ, name, value, _ in PCM_PARAMS)
        traces = "".join(f'        Param(name="{name}", source="2.1", value={value!r}, unit="{unit}", kind="stipulated"),\n'
                         for _, name, value, unit in PCM_PARAMS)
        pipe = (b3.replace("model B3_HeatedPipeFHF\n", "model B3_HeatedPipeFHF\n" + params)
                .replace("  Modelica.Thermal.HeatTransfer.Components.ThermalConductor wall_loss",
                         "  PhysLab.Pack.PhaseChangeBody pcm(m=m_pcm, L=L_f, c_s=c_sol, c_l=c_liq,\n"
                         "    T_m=T_melt, T_min=T_lo, T_max=T_hi, H(start=H_i, fixed=true));\n"
                         "  Modelica.Thermal.HeatTransfer.Components.ThermalConductor wall_loss")
                .replace("  connect(pipe.heatPort, wall_loss.port_a);\n",
                         "  connect(pipe.heatPort, wall_loss.port_a);\n  connect(pcm.port, pipe.heatPort);\n")
                .replace('"wall_loss", "wall_amb"}', '"wall_loss", "wall_amb", "pcm"}')
                .replace('{"pipe.heatPort", "wall_loss.port_a"},',
                         '{"pipe.heatPort", "wall_loss.port_a"},\n          {"pcm.port", "pipe.heatPort"},')
                .replace("      params={", "      params={\n" + traces, 1))
        for name, source, original, needle in (("RF-NODE_fixed_temperature", clamp, p3, "['bath.port']"),
                                               ("RF-NODE_store_to_store", stores, p2, "['pcm2.port']"),
                                               ("RF-NODE_pipe_heatPort", pipe, b3, "['pipe.heatPort']")):
            with self.subTest(control=name):
                self.assertNotEqual(source, original)
                receipt = self.refused(source, name, "RF-NODE", needle)
                self.assertEqual({f["refusal"] for f in receipt["lint"]["findings"]}, {"RF-NODE"})

    # ------------------------------------------------------------------ necessity over MSL-only HeatCapacitor
    def test_msl_heat_capacitor_cannot_represent_latent_plateau(self):
        """MSL 4.1.0 HeatCapacitor obeys C*der(T) = Q_flow with constant parameter C > 0, so dT/dE = 1/C > 0
        everywhere. An isothermal plateau (dT/dH = 0 for 0 <= H <= J) needs C -> infinity on the plateau and
        C = m*c_s on the solid branch at once; W1-compose cannot vary C with state (C is a parameter) and
        refuses authored equations, so the latent law needs a pack primitive. Verdict 1 still passes for the
        capacitor (it conserves energy) while the latent-cycle oracle fails by tens of kelvin."""
        receipt, cols, events = self.qualify("M0_MSLCapacitorCycle", "msl_capacitor", 760.0, 21.0, pack_row=False)
        t, temp = cols["time"], cols["cap.T"]
        h_exact = [-2100.0 + 100.0 * min(x, 380.0) - 100.0 * max(x - 380.0, 0.0) for x in t]
        exact = [temperature(x) for x in h_exact]
        error = max(abs(a - b) for a, b in zip(temp, exact))
        limit = FLOOR["K"] + R_EXACT * (max(exact) - min(exact))
        self.assertGreater(error, 1e4 * limit)
        # Capacity needed to hold the plateau within the 1e-6 K floor versus the solid-branch capacity.
        c_plateau = J / FLOOR["K"]
        self.assertGreater(c_plateau / C_S, 1e8)
        inline = ("model InlineLatentLaw\n  parameter Modelica.Units.SI.HeatCapacity C_sol = 210.0;\n"
                  "  Modelica.Units.SI.Energy H(start=-2100.0, fixed=true);\n"
                  "  Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow heater(Q_flow=100.0, alpha=0.0);\n"
                  "equation\n  der(H) = heater.port.Q_flow;\n"
                  "  heater.port.T = if H < 0 then 273.15 + H/C_sol else 273.15;\nend InlineLatentLaw;\n")
        report = lint_source(inline, allow_pack=True, run_layer_b=False)
        self.assertFalse(report.ok)
        self.assertEqual(report.refusal, "RF-STRUCTURE")
        self.record("M0_msl_capacitor", receipt, latent_oracle_err_k=error, acceptance_limit_k=limit,
                    T_at_355s_k=temp[min(range(len(t)), key=lambda i: abs(t[i] - 355.0))],
                    plateau_capacity_needed_j_per_k=c_plateau, inline_law_refusal=report.refusal)


PCM_PARAMS = (("Mass", "m_pcm", 0.1, "kg"), ("SpecificEnthalpy", "L_f", 334000.0, "J/kg"),
              ("SpecificHeatCapacity", "c_sol", 2100.0, "J/(kg.K)"),
              ("SpecificHeatCapacity", "c_liq", 4200.0, "J/(kg.K)"), ("Temperature", "T_melt", 273.15, "K"),
              ("Temperature", "T_lo", 250.0, "K"), ("Temperature", "T_hi", 380.0, "K"),
              ("Energy", "H_i", -2100.0, "J"))


if __name__ == "__main__":
    unittest.main()
