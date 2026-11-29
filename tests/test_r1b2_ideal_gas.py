"""R1b-2 native qualification and independent thermodynamic oracles."""
from __future__ import annotations

import hashlib
import json
import math
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from bisect import bisect_left
from pathlib import Path

from physlab.ledger import FLOORS, event_split_indices, stieltjes_split
from physlab.omc import (
    SANDBOX_ROOT, prepare_omc_env, read_csv_columns, read_init_xml_values, sha256_file,
)
from physlab.receipt import canonical_json, run_verified_simulation
from tests._runroot import RunRootCleanup  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "benchmarks/r1b/ideal_gas"
B2 = ROOT / "benchmarks/r1a/w1_compose"
PACK_PKG = ROOT / "physlab/pack/PhysLab/package.mo"
PACK_SUBPKG = PACK_PKG.parent / "Pack/package.mo"
IDEAL_GAS_MO = PACK_SUBPKG.with_name("IdealGasCylinder.mo")
PHASE_CHANGE_MO = PACK_SUBPKG.with_name("PhaseChangeBody.mo")
R_AIR = 8.31446261815324 / .0289651159
CV_AIR = 1005.45 - R_AIR
GAMMA_AIR = 1005.45 / CV_AIR
P_B2, V_B2, T_B2 = 120000., .001, 320.
C_B2 = P_B2 * V_B2 / (R_AIR * T_B2) * CV_AIR


def integral(flux, coordinate, time):
    return stieltjes_split(flux, coordinate, event_split_indices(time))


def interpolate(times, values, targets):
    def one(t):
        i = bisect_left(times, t)
        if i == 0 or i == len(times) or times[i] == t:
            return values[min(i, len(times) - 1)]
        weight = (t - times[i - 1]) / (times[i] - times[i - 1])
        return values[i - 1] + weight * (values[i] - values[i - 1])

    return [one(t) for t in targets]


def span(values):
    return max(values) - min(values)


def native_frame(folder, model):
    """Restore eliminated aliases and fixed parameters from the native init XML."""
    frame = read_csv_columns(folder / f"{model}_res.csv")
    xml = folder / f"{model}_init.xml"
    variables = {node.attrib["name"]: node for node in ET.parse(xml).findall(".//ScalarVariable")}
    size = len(frame["time"])
    for name, value in read_init_xml_values(xml).items():
        variable = variables[name]
        if variable.attrib.get("variability") in {"parameter", "constant"} and "aliasVariable" not in variable.attrib:
            frame.setdefault(name, [value] * size)
    for name, variable in variables.items():
        if name in frame or "aliasVariable" not in variable.attrib:
            continue
        sign = 1
        while "aliasVariable" in variable.attrib:
            sign *= -1 if variable.attrib["alias"] == "negatedAlias" else 1
            target = variable.attrib["aliasVariable"]
            variable = variables[target]
        if target in frame:
            frame[name] = frame[target] if sign == 1 else [-x for x in frame[target]]
    return frame


def exp_action(matrix, time, initial):
    """Apply exp(time * matrix) using a scaled Taylor series and squaring."""
    size = len(matrix)
    norm = abs(time) * max(sum(abs(x) for x in row) for row in matrix)
    squarings = max(0, math.ceil(math.log2(max(1., norm))))
    a = [[x * math.ldexp(time, -squarings) for x in row] for row in matrix]

    def product(left, right):
        return [[math.fsum(x * y for x, y in zip(row, col)) for col in zip(*right)]
                for row in left]

    exp = term = [[float(i == j) for j in range(size)] for i in range(size)]
    for k in range(1, 20):
        term = [[x / k for x in row] for row in product(a, term)]
        exp = [[x + y for x, y in zip(row, addition)] for row, addition in zip(exp, term)]
    for _ in range(squarings):
        exp = product(exp, exp)
    return [math.fsum(x * y for x, y in zip(row, initial)) for row in exp]


def b2_trajectory(times, kind, ambient):
    amp = 1e-6 if kind == "FiniteWallForced" else 5e-5
    volume = [V_B2 + amp * math.sin(t) for t in times]
    if kind == "FiniteWallForced":
        # The wall/gas states solve a linear, nonautonomous thermal system
        # with the exact periodic volume in its coefficients.
        def rhs(t, x):
            gas, wall, heat, work = x
            v = V_B2 + amp * math.sin(t)
            pdv = P_B2 * V_B2 * (gas / T_B2) / v * amp * math.cos(t)
            q = wall - gas
            return ((q - pdv) / C_B2, (-q + .8 * (T_B2 - wall)) / 2, q, pdv)

        states = []
        t_prev, x = 0., (T_B2, T_B2, 0., 0.)
        for t in times:
            steps = max(1, math.ceil((t - t_prev) / .01))
            dt = (t - t_prev) / steps
            for i in range(steps):
                at = t_prev + i * dt
                a = rhs(at, x)
                b = rhs(at + dt / 2, [y + dt * k / 2 for y, k in zip(x, a)])
                c = rhs(at + dt / 2, [y + dt * k / 2 for y, k in zip(x, b)])
                d = rhs(at + dt, [y + dt * k for y, k in zip(x, c)])
                x = tuple(y + dt * (ka + 2 * kb + 2 * kc + kd) / 6
                          for y, ka, kb, kc, kd in zip(x, a, b, c, d))
            states.append(x)
            t_prev = t
        temperature, wall, heat, work = map(list, zip(*states))
    elif kind == "AdiabaticPiston":
        temperature = [T_B2 * (V_B2 / v)**(GAMMA_AIR - 1) for v in volume]
        heat = [0.] * len(times)
        work = [C_B2 * (T_B2 - temp) for temp in temperature]
    else:
        temperature = [T_B2] * len(times)
        heat = work = [P_B2 * V_B2 * math.log(v / V_B2) for v in volume]
    pressure = [P_B2 * (temp / T_B2) * V_B2 / v for v, temp in zip(volume, temperature)]
    expected = dict(p=pressure, V=volume, T=temperature, F=[.01 * (p - ambient) for p in pressure],
                    U=[C_B2 * (temp - T_B2) for temp in temperature], Q=heat, W=work,
                    Wamb=[ambient * (v - V_B2) for v in volume])
    if kind == "FiniteWallForced":
        expected["wall"] = wall
    return expected


def b2_native(frame, kind, ambient, swept=False):
    times = frame["time"]
    pressure = frame["gas.medium.p" if swept else "gas.p"]
    temp = frame["gas.medium.T" if swept else "gas.T"]
    v = frame["gas.V"]
    force = [-x for x in frame["gas.flange.f"]] if swept else frame["gas.F"]
    U = frame["gas.U"] if swept else [C_B2 * x for x in temp]
    q = frame.get("gas.heatPort.Q_flow", [0.] * len(times))
    native = dict(p=pressure, V=v, T=temp, F=force, U=[x - U[0] for x in U],
                  Q=integral(q, times, times), W=integral(pressure, v, times),
                  Wamb=[ambient * (x - v[0]) for x in v])
    if kind == "FiniteWallForced":
        native["wall"] = frame["wall.T"]
    return native


def b2_finite_wall_linear(times):
    """Closed-form first-order response, including the start-up transient."""
    amplitude = 1e-6
    matrix = (
        (-1/C_B2, 1/C_B2, 0., -P_B2*amplitude/C_B2),
        (.5, -.9, 0., 0.),
        (0., 0., 0., 1.),
        (0., 0., -1., 0.),
    )
    pressure, temp, wall = [], [], []
    for t in times:
        gas_offset, wall_offset, sine, _ = exp_action(matrix, t, (0., 0., 0., 1.))
        pressure.append(P_B2*(1+gas_offset/T_B2-amplitude*sine/V_B2))
        temp.append(T_B2+gas_offset)
        wall.append(T_B2+wall_offset)
    return {"p": pressure, "T": temp, "wall": wall}


class IdealGasQualification(RunRootCleanup, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = prepare_omc_env()
        cls.root = Path(tempfile.mkdtemp(prefix="r1b2-", dir=SANDBOX_ROOT))
        path = cls.root / "qualification.jsonl"
        payload = {"evidence": str(cls.root), "msl": str(cls.env.msl_dir),
                          "omc_sha256": cls.env.omc_sha256, "msl_sha256": cls.env.msl_archive_sha256,
                          "pack_files": {str(p.relative_to(ROOT)): sha256_file(p) for p in
                                         (PACK_PKG, PACK_SUBPKG, IDEAL_GAS_MO, PHASE_CHANGE_MO) if p.is_file()}}
        path.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        print(json.dumps(payload), flush=True)

    def qualify(self, model, *, case=None, stop=None, shortest=None, overrides=None, intervals=None, swept=False,
                rtol=1e-6):
        case = case or model
        source = (B2 if swept else FIXTURES) / (model + ".mo")
        # OMC reads subpackages via their directory hierarchy on loadFile(root).
        # Explicit loadFile calls for nested package.mo and class files reject their within clauses.
        package_files = [] if swept else [PACK_PKG]
        root = self.root / case
        if stop is not None and intervals is not None:
            # OMC can emit one extra step when dt*count rounds below stop.
            minimum = max(500, math.ceil(100*stop/shortest)) if shortest else 500
            intervals = max(intervals, minimum)
            while any(stop/count*count < stop for count in (intervals, 10*intervals)):
                intervals += 1
        receipt = run_verified_simulation(source, profile="comparator" if swept else "teach",
                                          stop_time=stop, min_period=shortest, intervals=intervals, rtol=rtol,
                                          overrides=overrides, work_dir=root, omc_env=self.env,
                                          allow_pack=True, extra_mo_files=package_files)
        folder, = root.iterdir()
        self.assertEqual(json.loads((folder / "receipt.json").read_text(encoding="utf-8")), receipt)
        self.assertEqual(receipt["receipt_sha256"], hashlib.sha256(canonical_json(receipt).encode()).hexdigest())
        self.assertEqual(receipt["verdict_physical"], "verified", (case, folder, receipt["refusal"],
                                                                 receipt["lint"], receipt["messages"]))
        self.assertEqual(receipt["verdict_lesson"], "pending_review")
        self.assertEqual(receipt["verdict"], "accepted")
        self.assertTrue(receipt["refinement"]["ok"])
        self.assertEqual(receipt["refinement"]["ratio"], 10)
        self.assertEqual(receipt["ledger"]["gate"], "refined")
        ledger = receipt["ledger"]
        self.assertTrue(ledger["ok"])
        self.assertTrue(ledger["base"]["ok"], (case, "baseline ledger", folder / "receipt.json"))
        self.assertGreaterEqual(ledger["second_law"]["sigma_min"], -1e-7)
        if not swept and model != "X4_HeatedSupplyDrain":
            self.assertIn("W1-P02", receipt["model"]["rows_used"])
        keys = ("first_law", "elements", "mass", "momentum")
        summary = {key: {n: x["max_abs_residual"] for n, x in ledger[key].items()} for key in keys}
        summary.update({"receipt": str(folder / "receipt.json"),
                        "entropy": ledger["second_law"]["closure"]["max_abs_residual"],
                        "sigma": ledger["second_law"]["sigma_by_transfer"],
                        "refinement": receipt["refinement"]["max_rel_dev"],
                        "max_band_fraction": max(x["max_abs_dev"] / x["limit"] for x in
                                                 receipt["refinement"]["signals"].values()),
                        "base": {key: {n: x["max_abs_residual"] for n, x in ledger["base"][key].items()} for key in keys},
                        "base_entropy": ledger["base"]["second_law"]["closure"]["max_abs_residual"],
                        "warnings": receipt["lint"]["warnings"] + receipt["messages"]})
        self.record(case, "gates", summary)
        frames = {label: native_frame(folder / label, model) for label in ("base", "refined")}
        # A clamped temperature can alias a calculated parameter with no XML start.
        # The refined receipt has the native parameter read-back and verifies the
        # same traced observable against the baseline before accepting the run.
        for observation in receipt["model"]["trace"]["observables"]:
            value = receipt["observables"][observation["name"]]
            if value["min"] == value["max"]:
                for frame in frames.values():
                    frame.setdefault(observation["expr"], [value["initial"]] * len(frame["time"]))
        return receipt, frames

    def record(self, case, family, values):
        with (self.root / "qualification.jsonl").open("a", encoding="utf-8") as report:
            report.write(json.dumps({"case": case, "check": family, **values}, sort_keys=True) + "\n")
        print(f"{case} {family} {json.dumps(values, sort_keys=True)}", flush=True)

    def compare(self, actual, expected, unit, *, linear=False, scale=0.):
        self.assertEqual(len(actual), len(expected))
        error = max(abs(a - b) for a, b in zip(actual, expected))
        limit = FLOORS[unit] + (2e-3 if linear else 2e-4) * max(span(expected), scale)
        self.assertLessEqual(error, limit, (unit, error, limit))
        return error

    def signal(self, frame, key, expected, unit, **kwargs):
        return self.compare(frame[key], expected, unit, **kwargs)

    def test_b2_swept_overlap_and_ambient(self):
        units = dict(p="Pa", V="m3", T="K", F="N", U="J", Q="J", W="J", Wamb="J", wall="K")
        for kind in ("AdiabaticPiston", "IsothermalPiston", "FiniteWallForced"):
            with self.subTest(kind=kind):
                finite = kind == "FiniteWallForced"
                a, d = 1/C_B2, .9
                shortest = 2/(a+d+math.sqrt((a-d)**2+2/C_B2)) if finite else math.tau
                stop = (8 if finite else 2) * math.tau
                grid = max(2000, 200 * math.ceil(stop / shortest / 2))
                options = dict(stop=stop, shortest=shortest, intervals=grid)
                _, swept = self.qualify("B2_" + kind, swept=True, **options)
                pack_rec, pack = self.qualify("Gas_" + kind, **options)
                raised_rec, raised = self.qualify("Gas_" + kind, case=kind + "_110kPa",
                                                  overrides={"p_amb": 110000.}, **options)
                # Direct ledger ambient-work throughput scales strictly by 110 kPa / 100 kPa = 1.1.
                w_base = pack_rec["ledger"]["terms_by_component"]["gas.W_amb"]["throughput"]
                w_high = raised_rec["ledger"]["terms_by_component"]["gas.W_amb"]["throughput"]
                self.assertGreater(w_base, 1.0)
                self.assertAlmostEqual(w_high / w_base, 1.1, delta=1e-5)
                if finite:
                    points = [stop*i/202 for i in range(203)]
                    linear = b2_finite_wall_linear(points)
                for label in pack:
                    t = pack[label]["time"]
                    baseline = b2_native(pack[label], kind, 1e5)
                    witness = b2_native(swept[label], kind, 1e5, swept=True)
                    higher = b2_native(raised[label], kind, 110000.)
                    oracle = b2_trajectory(t, kind, 1e5)
                    for name, run, x, expected in (
                        ("pack", pack[label], baseline, oracle),
                        ("swept", swept[label], witness, b2_trajectory(swept[label]["time"], kind, 1e5)),
                        ("overlap", swept[label], witness, baseline),
                        ("ambient", raised[label], higher,
                         {**baseline, "F": [v - 100 for v in baseline["F"]],
                          "Wamb": [w + 1e4 * (v - V_B2) for w, v in zip(baseline["Wamb"], baseline["V"])]}),
                    ):
                        errors = {}
                        for key, values in x.items():
                            aligned = interpolate(run["time"], values, t) if name in ("overlap", "ambient") else values
                            errors[key] = self.compare(aligned, expected[key], units[key])
                        self.record(kind, name + "_" + label, errors)
                    if finite:
                        for name, run, data in (("pack", pack[label], baseline), ("swept", swept[label], witness)):
                            errors = {key: self.compare(interpolate(run["time"], data[key], points), expected,
                                                        units[key], linear=True)
                                      for key, expected in linear.items()}
                            self.record(kind, name + "_linear_" + label, errors)

    def test_moving_housing(self):
        for speed in (.003, -.006):
            case = f"MovingHousing_{speed}"
            with self.subTest(housing_speed=speed):
                _, runs = self.qualify("MovingHousing", case=case,
                                       overrides=None if speed == .003 else {"b": speed})
                for label, f in runs.items():
                    t = f["time"]
                    volume = [.001 + .01 * .001 * x for x in t]
                    pressure = [120. / v for v in volume]
                    force = [.01 * (p - 1e5) for p in pressure]
                    sa = [speed * x for x in t]
                    sb = [.05 + (speed + .001) * x for x in t]
                    work_a = integral(f["gas.flange_a.f"], f["gas.flange_a.s"], t)
                    work_b = integral(f["gas.flange_b.f"], f["gas.flange_b.s"], t)
                    self.record(case, label, {
                        "housing_m": self.signal(f, "gas.flange_a.s", sa, "m"),
                        "piston_m": self.signal(f, "gas.flange_b.s", sb, "m"),
                        "housing_N": self.signal(f, "gas.flange_a.f", force, "N"),
                        "piston_N": self.signal(f, "gas.flange_b.f", [-x for x in force], "N"),
                        "net_work_J": self.compare([a + b for a, b in zip(work_a, work_b)],
                                                   [1e5 * (v - .001) - 120 * math.log(v / .001)
                                                    for v in volume], "J"),
                    })

    def test_stepped_area_piston(self):
        for right in (.006, .01):
            case = f"SteppedPiston_{right}"
            with self.subTest(right_area=right):
                _, runs = self.qualify("SteppedPiston", case=case, intervals=600,
                                       overrides=None if right == .006 else {"A_right": right})
                # Outbound half-cycle (t = 5 s, max stroke x = 0.005 m) reads named W_amb directly from ledger,
                # verifying exposed-annulus ambient work (2.0 J for A_R=0.006) vs exact cancellation (0.0 J for A_R=0.01).
                out_rec, _ = self.qualify("SteppedPiston", case=case + "_outbound", stop=5.0, intervals=500,
                                          overrides=None if right == .006 else {"A_right": right})
                w_amb_ledger = out_rec["ledger"]["named_terms"]["W_amb"]
                self.assertAlmostEqual(w_amb_ledger, 1e5 * (.01 - right) * .005, delta=1e-4)
                for label, f in runs.items():
                    t = f["time"]
                    x = [.0025 * (1 - math.cos(math.tau * u / 10.)) for u in t]
                    vl = [.001 + .01 * u for u in x]
                    vr = [.0008 - right * u for u in x]
                    pl, pr = [120 / v for v in vl], [96 / v for v in vr]
                    force = [.01 * (l - 1e5) - right * (r - 1e5) for l, r in zip(pl, pr)]
                    amb = [1e5 * (l - f["left.V"][0] + r - f["right.V"][0])
                           for l, r in zip(f["left.V"], f["right.V"])]
                    errors = {"force_N": self.signal(f, "piston.flange.f", force, "N"),
                              "ambient_J": self.compare(amb, [1e5 * (.01 - right) * a for a in x], "J"),
                              "outbound_ledger_W_amb_J": w_amb_ledger,
                              "left_pressure_Pa": self.signal(f, "left.p", pl, "Pa"),
                              "right_pressure_Pa": self.signal(f, "right.p", pr, "Pa")}
                    for gas, vi, v in (("left", .001, vl), ("right", .0008, vr)):
                        work = integral(f[gas + ".p"], f[gas + ".V"], t)
                        errors[gas + "_work_J"] = self.compare(work, [1.2e5 * vi * math.log(y / vi) for y in v], "J")
                        self.assertGreater(span(work), 1.)
                    self.record(case, label, errors)

    def test_i416_rigid_bulb(self):
        for tag, t_init, q_rate, ov in (
            ("base", 300.0, 24900.0, None),
            ("Ti_360", 360.0, 24900.0, {"T_i": 360.0}),
            ("Q_half", 300.0, 12450.0, {"heater_rate": 12450.0}),
        ):
            case = f"I416_RigidBulb_{tag}"
            with self.subTest(case=case):
                _, runs = self.qualify("I416_RigidBulb", case=case, overrides=ov)
                c_tot = (16 / 3) * 12.45
                for label, f in runs.items():
                    t = f["time"]
                    exact = [t_init + (q_rate / c_tot) * x for x in t]
                    self.record(case, label, {
                        "T_K": self.signal(f, "gas.T", exact, "K"),
                        "p_Pa": self.signal(f, "gas.p", [(16/3) * 8.3 * x / .0083 for x in exact], "Pa"),
                        "work_J": self.compare(integral(f["gas.p"], f["gas.V"], t), [0.] * len(t), "J"),
                        "heat_J": self.compare(integral(f["gas.heatPort.Q_flow"], t, t), [q_rate * x for x in t], "J"),
                    })

    def test_massless_dividers(self):
        for model, names, hot, end_ratio in (
            ("I425_MasslessDivider", ("left", "right"), 0, 32.),
            ("ThreeChambers_middle", ("left", "middle", "right"), 1, 1.25),
            ("ThreeChambers_left", ("left", "middle", "right"), 0, 1.25),
        ):
            with self.subTest(model=model):
                count = len(names)
                ratios = (2.5, 1.5) if count == 2 else (1.5, 2.5, 3.)
                n = (1., 1.) if count == 2 else (1., 2., 3.)
                v0 = [x * 8.314 * 300 / 1e5 for x in n]
                stop = 1. if count == 2 else 10.

                def volumes(r):
                    v = [vi * r**(-1 / (1 + 1 / cv)) for vi, cv in zip(v0, ratios)]
                    v[hot] = sum(v0) - sum(v[j] for j in range(count) if j != hot)
                    return v

                def heat(r, v):
                    return math.fsum(cv * 1e5 * (r * y - vi) for cv, y, vi in zip(ratios, v, v0))

                final_heat = heat(end_ratio, volumes(end_ratio))
                intervals = 4000 if count == 2 else 600
                _, runs = self.qualify(model, intervals=intervals, rtol=1e-10 if count == 2 else 1e-6)
                for label, f in runs.items():
                    times = f["time"]
                    pressure, expected_v, expected_t, expected_w = [], [], [], []
                    q = [final_heat * t / stop for t in times]
                    for qi in q:
                        low, high = 1., end_ratio
                        for _ in range(43):
                            mid = (low + high) / 2
                            if heat(mid, volumes(mid)) < qi:
                                low = mid
                            else:
                                high = mid
                        ratio = (low + high) / 2
                        p = ratio * 1e5
                        v = volumes(ratio)
                        temp = [p * y / (x * 8.314) for x, y in zip(n, v)]
                        w = [-cv * (p * y - 1e5 * vi) for cv, y, vi in zip(ratios, v, v0)]
                        w[hot] += qi
                        pressure.append(p)
                        expected_v.append(v)
                        expected_t.append(temp)
                        expected_w.append(w)
                    works, errors = [], {}
                    for i, g in enumerate(names):
                        work = integral(f[g + ".p"], f[g + ".V"], times)
                        works.append(work)
                        errors[g+"_p_Pa"] = self.signal(f, g+".p", pressure, "Pa")
                        errors[g+"_V_m3"] = self.signal(f, g+".V", [x[i] for x in expected_v], "m3")
                        errors[g+"_T_K"] = self.signal(f, g+".T", [x[i] for x in expected_t], "K")
                        errors[g+"_work_J"] = self.compare(work, [x[i] for x in expected_w], "J")
                        if i < count - 1:
                            shifts = [sum(v[j] - v0[j] for j in range(i + 1)) / .05 for v in expected_v]
                            errors[g+"_divider_m"] = self.signal(f, g+".flange_b.s", shifts, "m")
                    errors["total_work_J"] = self.compare(list(map(math.fsum, zip(*works))), [0.] * len(times), "J")
                    errors["heat_J"] = self.compare(integral(f["heater.port.Q_flow"], times, times),
                                                    [-x for x in q], "J")
                    self.record(model, label, errors)

    def test_mb1_rigid_bulbs(self):
        for cold in (1500., 3000.):
            case = f"MB1_cold_{cold}"
            with self.subTest(cold_capacity=cold):
                _, runs = self.qualify("MB1_TwoRigidBulbs", case=case, shortest=500/(.2*(1+500/cold)),
                                       overrides=None if cold == 1500 else {"C_cold": cold})
                for label, f in runs.items():
                    times = f["time"]
                    mean = (500*353.15 + cold*293.15) / (500+cold)
                    difference = [60*math.exp(-.2*(1/500+1/cold)*t) for t in times]
                    errors = {}
                    for name, cap, fraction in (("hot", 500., cold/(500+cold)), ("cold", cold, -500/(500+cold))):
                        temp = [mean + fraction*d for d in difference]
                        errors[name+"_T_K"] = self.signal(f, name+".T", temp, "K")
                        errors[name+"_p_Pa"] = self.signal(f, name+".p", [cap/20*8.314*x/.05 for x in temp], "Pa")
                        errors[name+"_work_J"] = self.compare(integral(f[name+".p"], f[name+".V"], times),
                                                              [0.] * len(times), "J")
                    self.record(case, label, errors)

    @unittest.skipUnless(PHASE_CHANGE_MO.is_file(), "R1b-1 PhaseChangeBody will qualify MB-2 after merge")
    def test_mb2_phase_change(self):
        for isobaric in (False, True):
            model = "MB2_GasPhaseChange" + ("_Isobaric" if isobaric else "")
            capacity = 25 * (20 + (8.314 if isobaric else 0))
            T0, Tm, liquid, G = 373.15, 273.15, 420., 4.
            v0 = 25 * 8.314 * T0 / 2e5
            for m_pcm in (0.1, 0.3):
                latent = m_pcm * 334000.0
                incomplete = latent > capacity * (T0 - Tm)
                case = model + ("_triple_mass" if incomplete else "")
                with self.subTest(case=case):
                    tau = capacity / G if incomplete else 1 / (G * (1 / capacity + 1 / liquid))
                    exhaustion = None if incomplete else -capacity / G * math.log1p(-latent / (capacity * (T0 - Tm)))
                    stop = float(math.ceil(5 * tau if incomplete else exhaustion + 5 * tau))
                    receipt, runs = self.qualify(model, case=case, stop=stop,
                                                 shortest=tau if incomplete else min(tau, exhaustion),
                                                 intervals=1000, overrides={"m_pcm": m_pcm} if incomplete else None)
                    for label, f in runs.items():
                        times = f["time"]
                        gas_t, body_t, body_h = [], [], []
                        if incomplete:
                            for t in times:
                                a = Tm + (T0 - Tm) * math.exp(-G * t / capacity)
                                gas_t.append(a)
                                body_t.append(Tm)
                                body_h.append(capacity * (T0 - a))
                        else:
                            t_ex = T0 - latent / capacity
                            mean = (capacity * t_ex + liquid * Tm) / (capacity + liquid)
                            for t in times:
                                if t <= exhaustion:
                                    a = Tm + (T0 - Tm) * math.exp(-G * t / capacity)
                                    b, h = Tm, capacity * (T0 - a)
                                else:
                                    d = (t_ex - Tm) * math.exp(-(t - exhaustion) / tau)
                                    a, b = mean + liquid / (capacity + liquid) * d, mean - capacity / (capacity + liquid) * d
                                    h = latent + liquid * (b - Tm)
                                gas_t.append(a)
                                body_t.append(b)
                                body_h.append(h)
                        volume = [v0 * x / T0 if isobaric else v0 for x in gas_t]
                        pressure = [2e5 if isobaric else 2e5 * x / T0 for x in gas_t]
                        events = [times[i] for i in event_split_indices(times) if times[i] < stop]
                        if incomplete:
                            self.assertEqual(events, [], (case, events))
                            self.assertLess(body_h[-1], latent)
                        else:
                            self.assertTrue(any(abs(te - exhaustion) <= 1e-6 + 2e-4 * exhaustion for te in events),
                                            (case, exhaustion, events))
                        w_gas = integral(f["gas.p"], f["gas.V"], times)
                        metrics = {
                            "gas_K": self.signal(f, "gas.T", gas_t, "K"),
                            "phase_K": self.signal(f, "pcm.T", body_t, "K"),
                            "phase_J": self.signal(f, "pcm.H", body_h, "J"),
                            "gas_Pa": self.signal(f, "gas.p", pressure, "Pa"),
                            "gas_m3": self.signal(f, "gas.V", volume, "m3"),
                            "work_J": self.compare(w_gas, [2e5 * (v - v0) for v in volume], "J"),
                        }
                        if isobaric:
                            # Explicitly verify p dV is counted once and splits into pistonLoad + ambient work.
                            w_load = integral(f["gas.F"], f["pistonLoad.flange.s"], times)
                            metrics["load_work_J"] = self.compare(w_load, [1e5 * (v - v0) for v in volume], "J")
                            if label == "refined":
                                w_transfer = receipt["ledger"]["transfers"]["gas"]["work"]
                                w_amb = receipt["ledger"]["named_terms"]["W_amb"]
                                self.assertAlmostEqual(w_transfer, w_load[-1], delta=1e-3)
                                self.assertAlmostEqual(w_amb, 1e5 * (volume[-1] - v0), delta=1e-3)
                                self.assertAlmostEqual(w_transfer + w_amb, w_gas[-1], delta=1e-3)
                                metrics["transfer_ledger_J"] = w_transfer
                                metrics["ambient_ledger_J"] = w_amb
                        self.record(case, label, metrics)

    def test_mb4_finite_wall(self):
        inertia, head, k0 = 2e5, 1.96e6, 1e8
        cg = 2.5 * 1e5 * .001 / 300
        matrix = (
            (0., 1., 0., 0.),
            (-(head+k0)/inertia, 0., -1e5/(300*inertia), 0.),
            (0., 1e5/cg, -1/cg, 1/cg),
            (0., 0., .5, -.9),
        )
        # Scale each coordinate before evaluating the exponential.
        scales = [1e-6, 3e-5, .15, .02]
        normalized = [[x * scales[j] / scales[i] for j, x in enumerate(row)]
                      for i, row in enumerate(matrix)]
        for amplitude in (1e-6, 1e-7):
            case = f"MB4_UTube_{amplitude}"
            with self.subTest(amplitude=amplitude):
                receipt, runs = self.qualify("MB4_UTube", case=case, shortest=.23, intervals=10000,
                                             rtol=1e-9, overrides=None if amplitude == 1e-6 else {"y_amp": amplitude})
                for label, f in runs.items():
                    times = f["time"]
                    # Resolve the sub-second oscillations on a uniform oracle grid.
                    grid = [times[-1] * i / 4000 for i in range(4001)]
                    if label == "base":
                        reference = list(zip(*(exp_action(normalized, t, [amplitude/scales[0], 0., 0., 0.])
                                               for t in grid)))
                    errors = {}
                    for i, (key, unit, factor, offset) in enumerate((
                        ("liquid.s", "m3", .01, 0.), ("liquid.v", "m3/s", .01, 0.),
                        ("gas.T", "K", 1., 300.), ("wall.T", "K", 1., 300.),
                    )):
                        calc = [factor * (x-offset) for x in interpolate(times, f[key], grid)]
                        errors[key] = self.compare(calc, [x*scales[i] for x in reference[i]], unit,
                                                   linear=True, scale=amplitude if i == 0 else 0.)
                    energy = receipt["ledger"]["terms_by_component"]["gas.W_amb"]["export"]
                    errors["ambient_J"] = self.compare([energy], [-1e5*.01*(f["liquid.s"][-1]-amplitude/.01)],
                                                       "J", scale=1e5*amplitude)
                    self.record(case, label, errors)
        # Clamped-wall (3rd-order cubic) vs finite-wall (4th-order) free-response contrast at amplitude = 1e-6.
        clamped_mat = (
            (0., 1., 0.),
            (-(head + k0) / inertia, 0., -1e5 / (300 * inertia)),
            (0., 1e5 / cg, -1 / cg),
        )
        c_scales = [1e-6, 3e-5, .15]
        c_norm = [[x * c_scales[j] / c_scales[i] for j, x in enumerate(row)] for i, row in enumerate(clamped_mat)]
        _, c_runs = self.qualify("MB4_UTube", case="MB4_UTube_clamped_wall", shortest=.23, intervals=10000,
                                 rtol=1e-9, overrides={"C_w": 1e6, "G_a": 1e6})
        for label, f in c_runs.items():
            times = f["time"]
            grid = [times[-1] * i / 4000 for i in range(4001)]
            if label == "base":
                c_ref = list(zip(*(exp_action(c_norm, t, [1e-6 / c_scales[0], 0., 0.]) for t in grid)))
                f_ref = list(zip(*(exp_action(normalized, t, [1e-6 / scales[0], 0., 0., 0.]) for t in grid)))
                self.assertGreater(max(abs(a * c_scales[2] - b * scales[2]) for a, b in zip(c_ref[2], f_ref[2])), 1e-3)
            errors = {}
            for i, (key, unit, factor, offset) in enumerate((
                ("liquid.s", "m3", .01, 0.), ("liquid.v", "m3/s", .01, 0.), ("gas.T", "K", 1., 300.),
            )):
                calc = [factor * (x - offset) for x in interpolate(times, f[key], grid)]
                errors[key] = self.compare(calc, [x * c_scales[i] for x in c_ref[i]], unit,
                                           linear=True, scale=1e-6 if i == 0 else 0.)
            self.record("MB4_UTube_clamped_wall", label, errors)

    def test_mb4_clamped_wall_loss_peak(self):
        tau = 2.5 * 1e5 * .001 / 300
        kh, k0, gamma = 1.96e6, 1e8, 1.4
        peak = math.sqrt((kh+k0)/(kh+gamma*k0))
        gas_only = 1/math.sqrt(gamma)
        stiffnesses = []
        for factor, amplitude in ((.7, 1e-7), (1., 1e-7), (1.4, 1e-7), (1., 1e-6)):
            x = factor * peak
            frequency = x / (math.tau * tau)
            period = 1/frequency
            case = f"MB4_clamped_{factor}" if amplitude == 1e-7 else "MB4_clamped_peak_full_amplitude"
            with self.subTest(frequency=frequency, amplitude=amplitude):
                _, runs = self.qualify("MB4_ClampedWallForced", case=case, stop=6*period, shortest=tau,
                                       intervals=200 * math.ceil(6*period / (2*tau)), rtol=1e-9,
                                       overrides={"f_drive": frequency, "y_amp": amplitude})
                stiffness = k0 * (1 + 1j*gamma*x) / (1 + 1j*x)
                expected = kh + stiffness
                for label, f in runs.items():
                    grid = [period * (4 + 2*j/2000) for j in range(2001)]
                    force = interpolate(f["time"], f["piston.flange.f"], grid)
                    # Component force opposes positive compression. The driver flange
                    # measures that reaction, so negate it to recover restoring stiffness.
                    phase = [math.tau * j/1000 for j in range(2001)]
                    measured = -1 / (1000 * .01 * amplitude) * complex(
                        math.fsum(v*math.sin(a) for v, a in zip(force[:-1], phase)),
                        math.fsum(v*math.cos(a) for v, a in zip(force[:-1], phase)),
                    )
                    ratio = measured.imag / measured.real
                    self.assertLessEqual(abs(measured-expected), 2e-3*abs(expected), (case, label, measured, expected))
                    self.assertLessEqual(abs(ratio-expected.imag/expected.real),
                                         2e-3*expected.imag/expected.real)
                    if label == "refined" and amplitude == 1e-7:
                        stiffnesses.append((x, measured))
                    self.record(case, label, {"omega_tau": x, "loss_tangent": ratio,
                                              "stiffness_error_Pa_per_m3": abs(measured-expected)})
        # Fit Re(K) = (K_low + K_high (omega*tau)^2)/(1+(omega*tau)^2)
        # from two off-peak witnesses, then locate the maximum of Im(K)/Re(K).
        self.assertEqual(len(stiffnesses), 3)
        lo, hi = stiffnesses[0], stiffnesses[-1]
        high_k = (hi[1].real*(1+hi[0]**2)-lo[1].real*(1+lo[0]**2))/(hi[0]**2-lo[0]**2)
        low_k = lo[1].real*(1+lo[0]**2)-high_k*lo[0]**2
        observed_peak = math.sqrt(low_k/high_k)
        low, at, high = [k.imag/k.real for _, k in stiffnesses]
        self.assertGreater(at, max(low, high))
        self.assertLess(abs(observed_peak-peak), min(2e-3*peak, (peak-gas_only)/2))
        self.record("MB4_clamped", "peak", {"measured": observed_peak, "oracle": peak, "gas_only": gas_only})

    def test_x3_gas_hydraulic(self):
        finals = {}
        for tag, q_rate, tank_area, ov in (
            ("base", 2.0, .05, None),
            ("heat_x2", 4.0, .05, {"heater_rate": 4.0}),
            ("area_x2", 2.0, .10, {"A_t": .10}),
        ):
            case = f"X3_{tag}"
            with self.subTest(case=case):
                receipt, runs = self.qualify("X3_GasHydraulic", case=case, overrides=ov)
                self.assertIn("W1-F04", receipt["model"]["rows_used"])
                for label, f in runs.items():
                    times = f["time"]
                    rho, gravity, area, h0, v0 = 995.586, 9.8, .01, 1., .001
                    p0 = 1e5 + rho * gravity * h0
                    beta = rho * gravity / tank_area
                    b = 3.5 * p0 + 2.5 * beta * v0
                    swept = [2 * (q_rate * t) / (b + math.sqrt(b * b + 12 * beta * (q_rate * t))) for t in times]
                    p = [p0 + beta * v for v in swept]
                    v = [v0 + x for x in swept]
                    temp = [300 * pi * vi / (p0 * v0) for pi, vi in zip(p, v)]
                    work = [p0 * x + .5 * beta * x * x for x in swept]
                    if label == "refined":
                        finals[tag] = (f["gas.p"][-1], f["tank.level"][-1], f["gas.V"][-1])
                    self.record(case, label, {
                        "p_Pa": self.signal(f, "gas.p", p, "Pa"),
                        "V_m3": self.signal(f, "gas.V", v, "m3"),
                        "T_K": self.signal(f, "gas.T", temp, "K"),
                        "donor_stroke_m": self.signal(f, "donor.s", [.05 - x / area for x in swept], "m"),
                        "donor_mass_kg": self.signal(f, "donor.m", [rho * (area * .05 - x) for x in swept], "kg"),
                        "tank_level_m": self.signal(f, "tank.level", [h0 + x / tank_area for x in swept], "m"),
                        "tank_temperature_K": self.signal(f, "tank.T", [300.] * len(times), "K"),
                        "gauge_pressure_Pa": self.signal(f, "tank.flowPort.p", [x - 1e5 for x in p], "Pa"),
                        "gas_work_J": self.compare(integral(f["gas.p"], f["gas.V"], times), work, "J"),
                    })
        # Bidirectional coupling: higher thermal drive raises both tank level and gas pressure;
        # wider tank lowers hydraulic stiffness -> lower gas pressure and larger swept volume.
        self.assertGreater(finals["heat_x2"][0], finals["base"][0])
        self.assertGreater(finals["heat_x2"][1], finals["base"][1])
        self.assertLess(finals["area_x2"][0], finals["base"][0])
        self.assertGreater(finals["area_x2"][2], finals["base"][2])

    def test_x4_single_bottom_junction(self):
        for speed, case in ((.002, "X4_net_drain"), (.003, "X4_zero_net"), (.004, "X4_net_inflow")):
            with self.subTest(regime=case):
                receipt, runs = self.qualify("X4_HeatedSupplyDrain", case=case,
                                             overrides=None if speed == .002 else {"travel_rate": speed})
                ledger = receipt["ledger"]["second_law"]
                junction = "donor.flowPort | tank.flowPort | valve.flowPort_a"
                self.assertIn(junction, ledger["sigma_by_transfer"])
                self.assertGreaterEqual(ledger["sigma_by_transfer"][junction], 0.)
                q_in, kv, area, rho, cp = speed * .01, 3e-5, .05, 995.586, 4184.
                zero_net = math.isclose(q_in, kv, rel_tol=0.0, abs_tol=1e-15)
                for label, f in runs.items():
                    times = f["time"]
                    level, drain, liquid_t, mixed_t, sigma = [], [], [], [], []
                    for t in times:
                        if zero_net:
                            h, q_out = 1.0, kv
                            t_tank = 323.15 - 30 * math.exp(-50 * t / (rho * cp * area))
                            t_node, production = 323.15, 0.0
                        else:
                            # A dh/dt = q_in - Kv sqrt(h), solved by inverting
                            # the exact time integral from h=1 on the same branch.
                            def elapsed(u):
                                return -2 * area / kv * ((u - 1) + q_in / kv * math.log1p(-kv * (u - 1) / (q_in - kv)))

                            low, high = sorted((1., 1 + (q_in - kv) * t / (2 * area)))
                            for _ in range(35):
                                u = (low + high) / 2
                                if (elapsed(u) < t) == (q_in > kv):
                                    low = u
                                else:
                                    high = u
                            u = (low + high) / 2
                            h, q_out = u * u, kv * u
                            log_flow = math.log1p(-kv * (u - 1) / (q_in - kv))
                            inverse_volume = 2 / q_in * (math.log(u) - log_flow)
                            exponent = 50 / (rho * cp) * inverse_volume + (math.log(h) if q_in > kv else 0.)
                            t_tank = 323.15 - 30 * math.exp(-exponent)
                            t_node = ((q_in * 323.15 + (q_out - q_in) * t_tank) / q_out if q_in < kv else 323.15)
                            production = (rho * cp * (q_out * math.log(t_node) - q_in * math.log(323.15)
                                                      - (q_out - q_in) * math.log(t_tank)) if q_in < kv else 0.)
                        level.append(h)
                        drain.append(q_out)
                        liquid_t.append(t_tank)
                        mixed_t.append(t_node)
                        sigma.append(production)
                    flow = f["tank.flowPort.m_flow"]
                    if zero_net:
                        self.assertTrue(all(abs(q) <= 1e-12 for q in flow))
                        self.assertEqual(max(sigma), 0.)
                    else:
                        self.assertTrue(all(q < 0 if speed < .003 else q > 0 for q in flow))
                        if speed < .003:
                            self.assertGreater(min(sigma), 0.)
                        else:
                            self.assertEqual(max(sigma), 0.)
                    incoming = f["valve.flowPort_a.H_flow"]
                    actual_mix = [h / (rho * cp * q) for h, q in zip(incoming, f["valve.V_flow"])]
                    actual_sigma = ([rho * cp * (q * math.log(t_mix) - q_in * math.log(323.15)) + m * cp * math.log(tank)
                                     for q, t_mix, tank, m in zip(f["valve.V_flow"], actual_mix, f["tank.T"], flow)]
                                    if speed < .003 else [0.] * len(times))
                    self.record(case, label, {
                        "level_m": self.signal(f, "tank.level", level, "m"),
                        "tank_mass_kg": self.signal(f, "tank.m", [rho * area * h for h in level], "kg"),
                        "tank_T_K": self.signal(f, "tank.T", liquid_t, "K"),
                        "net_in_kg_per_s": self.compare(flow, [rho * (q_in - q) for q in drain], "kg/s"),
                        "drain_m3_per_s": self.signal(f, "valve.V_flow", drain, "m3/s"),
                        "mixed_T_K": self.compare(actual_mix, mixed_t, "K"),
                        "effluent_T_K": self.signal(f, "valve.T",
                                                    [t + 9.8 * h / cp for t, h in zip(mixed_t, level)], "K"),
                        "junction_entropy_J_per_K": self.compare(integral(actual_sigma, times, times),
                                                                  integral(sigma, times, times), "J/K"),
                        "junction_enthalpy_W": self.compare(
                            [a + b + c for a, b, c in zip(f["donor.flowPort.H_flow"], f["tank.flowPort.H_flow"], incoming)],
                            [0.] * len(times), "W"),
                    })

    def test_simpleair_scientific_limits(self):
        from physlab.omc import simulate_model

        room = self.root / "SimpleAirLimits"
        room.mkdir()
        # Trusted evaluator probe. The entropy inverse is deliberately banned in W1-compose.
        path = room / "SimpleAirLimits.mo"
        path.write_text("""model SimpleAirLimits
  package Air = Modelica.Media.Air.SimpleAir;
  parameter Real ratio = 0.8;
  Real temperature(unit="K");
  Real inverse(unit="K");
  Air.ThermodynamicState forward;
equation
  temperature = 300 + 1e-6*time;
  forward = Air.setState_pTX(ratio*Air.reference_p, temperature, Air.reference_X);
  inverse = Air.temperature(Air.setState_psX(ratio*Air.reference_p, Air.specificEntropy(forward), Air.reference_X));
end SimpleAirLimits;
""", encoding="utf-8")
        inverses = {}
        for ratio in (.8, 1.):
            result = simulate_model(self.env, [path], path.stem, room / str(ratio), stop_time=.1,
                                    number_of_intervals=2, simflags=f"-override=ratio={ratio}")
            self.assertTrue(result.ok, result.error_text)
            inverses[ratio] = read_csv_columns(result.csv_path)["inverse"][0]
        self.assertTrue(math.isclose(inverses[.8], 4.86e-26, rel_tol=.01))
        self.assertAlmostEqual(inverses[1.], 300., places=6)
        modelica = self.env.msl_dir / "Modelica"
        air = (modelica / "Media/Air/SimpleAir.mo").read_text(encoding="utf-8")
        self.assertIn("T_max=Cv.from_degC(100)", air)
        self.assertIn("T_min=Cv.from_degC(0)", air)
        self.assertIn("cp_const=1005.45", air)
        self.assertIn("MM_const=0.0289651159", air)
        machines = (modelica / "Fluid/Machines.mo").read_text(encoding="utf-8")
        swept = machines.split("model SweptVolume", 1)[1].split("end SweptVolume;", 1)[0]
        self.assertIn("V=clearance+flange.s*pistonCrossArea;", swept.replace(" ", ""))
        self.assertNotIn("support", swept.split("annotation", 1)[0])
        m_tmax = re.search(r"T_max\s*=\s*Cv\.from_degC\(([0-9.]+)\)", air)
        self.assertIsNotNone(m_tmax)
        air_t_max = 273.15 + float(m_tmax[1])
        # Read actual observed peak temperatures from live I4.16 and I4.25 receipts (not hardcoded literals).
        i416_rec, i416_runs = self.qualify("I416_RigidBulb", case="SimpleAir_witness_I416")
        i425_rec, i425_runs = self.qualify("I425_MasslessDivider", case="SimpleAir_witness_I425",
                                           stop=1.0, intervals=4000, rtol=1e-10)
        i416_max_t = max(i416_runs["refined"]["gas.T"])
        i425_max_t = max(i425_runs["refined"]["left.T"])
        self.assertGreater(i416_max_t, air_t_max)
        self.assertGreater(i425_max_t, air_t_max)
        gamma = GAMMA_AIR
        self.assertFalse(math.isclose(1 / (gamma - 1), 1.5, rel_tol=.01))
        self.record("SimpleAir", "limits", {"inverse_0.8_K": inverses[.8], "inverse_1_K": inverses[1.],
                                             "SimpleAir_T_max_K": air_t_max, "SimpleAir_Cv_over_R": 1 / (gamma - 1),
                                             "I416_observed_max_K": i416_max_t, "I425_observed_max_K": i425_max_t})
