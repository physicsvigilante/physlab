"""Compute signed cumulative residuals from saved native OMC trajectories."""
import argparse
import json
from math import isclose, isfinite
from pathlib import Path

from run_native import digest, read_rows

TOL_J = 1e-4


def load(root, case):
    folder = root / case
    run = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    trajectory = folder / "trajectory.csv"
    assert run["successful"] and run["returncode"] == run["assertions"] == 0
    assert digest(trajectory) == run["trajectory_sha256"]
    rows = read_rows(trajectory)
    assert len(rows) >= 2
    columns = {name: [float(row[name]) for row in rows] for name in rows[0]}
    assert all(isfinite(value) for col in columns.values() for value in col)
    assert all(a <= b for a, b in zip(columns["time"], columns["time"][1:]))
    assert columns["time"][0] == run["start"] and columns["time"][-1] == run["stop"]
    return columns


def balance(data, storage, supplies):
    times = data["time"]
    energy = data[storage]
    power = [sum(sign * data[name][i] for name, sign in supplies) for i in range(len(times))]
    work = 0.0
    residual = [0.0]
    for i, dt in enumerate(b - a for a, b in zip(times, times[1:])):
        work += 0.5 * dt * (power[i] + power[i + 1])
        residual.append(energy[i + 1] - energy[0] - work)
    return dict(delta_storage_J=energy[-1] - energy[0], integrated_supply_J=work,
                end_residual_J=residual[-1], max_abs_residual_J=max(map(abs, residual)))


def check(root, n):
    gas = load(root, f"gas_{n}")
    flange = [("heatIn", 1), ("flangePowerIn", 1)]
    gas_results = {
        "U_with_ambient": balance(gas, "U", flange + [("ambientPowerIn", 1)]),
        "Eprime_with_flange": balance(gas, "Eprime", flange),
        "U_missing_ambient": balance(gas, "U", flange),
        "circular_with_flange": balance(gas, "circular", flange),
    }
    expected_omission = -100000 * (gas["V"][-1] - gas["V"][0])
    assert isclose(gas_results["U_missing_ambient"]["end_residual_J"], expected_omission, abs_tol=TOL_J)

    result = {"gas": gas_results}
    for case, orientation in [("motor_reversed", -1), ("motor_reference", 1)]:
        motor = load(root, f"{case}_{n}")
        result[case] = balance(motor, "stored", [("sourcePower", 1), ("copperLoss", -1), ("dragLoss", -1)])
        result[case].update(final_speed_rad_s=motor["w"][-1], final_current_A=motor["i"][-1],
                            final_torque_Nm=motor["torque"][-1], stipulated_direction_met=motor["w"][-1] > 0)
        assert orientation * motor["w"][-1] > 0 and motor["i"][-1] > 0

    actuator = load(root, f"actuator_{n}")
    result["actuator"] = balance(actuator, "stored", [("inputPower", 1), ("dampingLoss", -1)])
    mid = min(range(len(actuator["time"])), key=lambda i: abs(actuator["time"][i] - 1.0))
    result["actuator"].update(mid_time_s=actuator["time"][mid], mid_extension_m=actuator["x"][mid],
                              final_extension_m=actuator["x"][-1], final_velocity_m_s=actuator["v"][-1],
                              final_force_into_load_N=actuator["load.flange_b.f"][-1],
                              max_stroke_law_error_m=max(abs(x - 0.1*(t/2)**2)
                                                         for t, x in zip(actuator["time"], actuator["x"])))
    assert isclose(result["actuator"]["final_force_into_load_N"], 10.5, abs_tol=1e-8)
    assert result["actuator"]["max_stroke_law_error_m"] < 1e-10
    assert all(item["max_abs_residual_J"] < TOL_J
               for name, item in gas_results.items() if name != "U_missing_ambient")
    grid_tolerance = TOL_J if n == 4000 else 1e-3
    assert all(result[name]["max_abs_residual_J"] < grid_tolerance
               for name in ("motor_reversed", "motor_reference", "actuator"))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_root", type=Path)
    args = parser.parse_args()
    print(json.dumps({n: check(args.run_root, n) for n in (1000, 4000)}, indent=2))


