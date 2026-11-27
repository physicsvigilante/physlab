"""Run R1a pure-MSL runtime qualification benchmarks and OMC 1.27.1 probes."""
from __future__ import annotations

import cmath
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physlab.omc import (  # noqa: E402
    msl_preamble,
    prepare_omc_env,
    read_csv_columns,
    read_init_xml_values,
    run_mos,
    simulate_model,
)

BENCH = ROOT / "benchmarks" / "r1a"
OUT = ROOT / ".physlab_tmp" / "r1a_probes"


def max_abs_diff(a: list[float], b: list[float]) -> float:
    return max(abs(x - y) for x, y in zip(a, b))


def trapz(t: list[float], y: list[float]) -> float:
    return sum(0.5 * (y[i] + y[i + 1]) * (t[i + 1] - t[i]) for i in range(len(t) - 1))


def run_b1(omc_env) -> dict:
    mo = [BENCH / "b1_damped_thermal.mo"]
    results = {}

    # 1a. Adiabatic control (G=0, Gr=0)
    res_ad = simulate_model(
        omc_env, mo, "B1_DampedThermal.DampedThermal", OUT / "b1_adiabatic",
        stop_time=20.0, number_of_intervals=2000, tolerance=1e-9,
        simflags="-override=G_cond=0,Gr_rad=0",
    )
    cols = read_csv_columns(res_ad.csv_path)
    t, x, v, T = cols["time"], cols["body.s"], cols["body.v"], cols["cap.T"]
    lam = 2.0 / 4.0
    wd = math.sqrt(8.0 / 2.0 - lam * lam)
    x_ex = [math.exp(-lam * ti) * (math.cos(wd * ti) + (lam / wd) * math.sin(wd * ti)) for ti in t]
    em0 = 0.5 * 8.0 * 1.0**2
    T_ex = [300.0 + (em0 - (0.5 * 2.0 * vi**2 + 0.5 * 8.0 * xi**2)) / 2.0 for xi, vi in zip(x, v)]
    results["adiabatic"] = {
        "ok": res_ad.ok,
        "warnings": len(res_ad.warnings),
        "max_x_err": max_abs_diff(x, x_ex),
        "max_T_err": max_abs_diff(T, T_ex),
        "T_final": T[-1],
    }

    # 1b. Conduction-only control (G=0.2, Gr=0)
    res_c = simulate_model(
        omc_env, mo, "B1_DampedThermal.DampedThermal", OUT / "b1_conduction",
        stop_time=20.0, number_of_intervals=2000, tolerance=1e-9,
        simflags="-override=Gr_rad=0",
    )
    cols = read_csv_columns(res_c.csv_path)
    t, T = cols["time"], cols["cap.T"]
    # Exact modal integral for P_d(t) = d * v(t)^2, v(t) = -(k/(m*wd)) e^{-lam t} sin(wd t)
    # P_d(t) = d * (k/(m*wd))^2 * e^{-2 lam t} * (1/2) * (1 - cos(2 wd t))
    A_pd = 2.0 * (8.0 / (2.0 * wd)) ** 2 * 0.5
    alpha = 0.2 / 2.0
    def theta_cond(ti: float) -> float:
        modes = [(-2 * lam, 1.0), (complex(-2 * lam, 2 * wd), -0.5), (complex(-2 * lam, -2 * wd), -0.5)]
        s_val = 0j
        for s_m, coeff in modes:
            denom = s_m + alpha
            term = ti * cmath.exp(-alpha * ti) if abs(denom) < 1e-12 else (cmath.exp(s_m * ti) - cmath.exp(-alpha * ti)) / denom
            s_val += coeff * term
        return (A_pd / 2.0) * s_val.real
    T_cond_ex = [300.0 + theta_cond(ti) for ti in t]
    results["conduction"] = {
        "ok": res_c.ok,
        "warnings": len(res_c.warnings),
        "max_T_err": max_abs_diff(T, T_cond_ex),
        "T_final": T[-1],
    }

    # 1c. Full conduction + radiation (G=0.2, Gr=0.15) + energy balance & envelope bounds
    res_r = simulate_model(
        omc_env, mo, "B1_DampedThermal.DampedThermal", OUT / "b1_radiation",
        stop_time=20.0, number_of_intervals=2000, tolerance=1e-9,
    )
    cols = read_csv_columns(res_r.csv_path)
    t, x, v, T = cols["time"], cols["body.s"], cols["body.v"], cols["cap.T"]
    q_loss = [-(qc + qr) for qc, qr in zip(cols["cond.port_b.Q_flow"], cols["rad.port_b.Q_flow"])]
    em = [0.5 * 2.0 * vi**2 + 0.5 * 8.0 * xi**2 for xi, vi in zip(x, v)]
    e_bal_err = abs((em[0] - em[-1]) - (2.0 * (T[-1] - 300.0) + trapz(t, q_loss)))
    # Check cooling relative to conduction-only
    sigma = 5.670374419e-8
    g_lo = 0.2 + 4.0 * 0.15 * sigma * (300.0 ** 3)
    g_hi = 0.2 + 4.0 * 0.15 * sigma * ((300.0 + em[0] / 2.0) ** 3)
    def linear_T(g_eff: float, ti: float) -> float:
        a_eff = g_eff / 2.0
        modes = [(-2 * lam, 1.0), (complex(-2 * lam, 2 * wd), -0.5), (complex(-2 * lam, -2 * wd), -0.5)]
        sv = sum(c * ((cmath.exp(sm * ti) - cmath.exp(-a_eff * ti)) / (sm + a_eff)) for sm, c in modes)
        return 300.0 + (A_pd / 2.0) * sv.real
    envelope_ok = all(linear_T(g_hi, ti) - 1e-4 <= Ti <= linear_T(g_lo, ti) + 1e-4 for ti, Ti in zip(t, T))
    results["radiation"] = {
        "ok": res_r.ok,
        "warnings": len(res_r.warnings),
        "energy_balance_abs_err": e_bal_err,
        "envelope_ok": envelope_ok,
        "T_final": T[-1],
        "cooler_than_conduction": T[-1] < results["conduction"]["T_final"],
    }
    return results


def run_b2(omc_env) -> dict:
    mo = [BENCH / "b2_swept_gas.mo"]
    results = {}
    R_mol = 8.31446261815324
    M_air = 0.0289651159
    R_s = R_mol / M_air
    cp = 1005.45
    cv = cp - R_s
    gamma = cp / cv
    A_p, V_c, s_i, p_i, T_i = 0.01, 0.0005, 0.05, 120000.0, 320.0
    V_i = V_c + A_p * s_i
    stop = 4.0 * math.pi

    # 2a. Adiabatic SweptVolume
    res_ad = simulate_model(
        omc_env, mo, "B2_SweptGas.AdiabaticPiston", OUT / "b2_adiabatic",
        stop_time=stop, number_of_intervals=2000, tolerance=1e-9,
    )
    cols = read_csv_columns(res_ad.csv_path)
    t, p, T, s = cols["time"], cols["gas.medium.p"], cols["gas.medium.T"], cols["gas.flange.s"]
    V = [V_c + A_p * si for si in s]
    p_ex = [p_i * (V_i / vi) ** gamma for vi in V]
    T_ex = [T_i * (V_i / vi) ** (gamma - 1.0) for vi in V]
    results["adiabatic"] = {
        "ok": res_ad.ok,
        "warnings": len(res_ad.warnings),
        "max_p_rel_err": max(abs(a - b) / p_i for a, b in zip(p, p_ex)),
        "max_T_err": max_abs_diff(T, T_ex),
        "mass_rel_drift": abs(cols["gas.m"][-1] - cols["gas.m"][0]) / cols["gas.m"][0],
    }

    # 2b. Isothermal SweptVolume (DynamicFreeInitial under FixedTemperature clamp)
    res_iso = simulate_model(
        omc_env, mo, "B2_SweptGas.IsothermalPiston", OUT / "b2_isothermal",
        stop_time=stop, number_of_intervals=2000, tolerance=1e-9,
    )
    cols = read_csv_columns(res_iso.csv_path)
    p, T, s = cols["gas.medium.p"], cols["gas.medium.T"], cols["gas.flange.s"]
    V = [V_c + A_p * si for si in s]
    p_ex = [p_i * (V_i / vi) for vi in V]
    results["isothermal"] = {
        "ok": res_iso.ok,
        "warnings": len(res_iso.warnings),
        "max_p_rel_err": max(abs(a - b) / p_i for a, b in zip(p, p_ex)),
        "max_T_err": max(abs(Ti - T_i) for Ti in T),
    }

    # 2c. Finite wall forced + reciprocal free motion
    res_fw = simulate_model(
        omc_env, mo, "B2_SweptGas.FiniteWallForced", OUT / "b2_finite_wall",
        stop_time=16.0 * math.pi, number_of_intervals=4000, tolerance=1e-9,
    )
    cols = read_csv_columns(res_fw.csv_path)
    t, f_fl, s = cols["time"], cols["gas.flange.f"], cols["gas.flange.s"]
    # Cycle work absorbed over last full cycle [14*pi, 16*pi]
    idx = [i for i, ti in enumerate(t) if ti >= 14.0 * math.pi - 1e-9]
    w_cycle = sum(0.5 * (f_fl[idx[k]] + f_fl[idx[k + 1]]) * (s[idx[k + 1]] - s[idx[k]]) for k in range(len(idx) - 1))
    # Analytical Im K(i*w) * pi * b^2
    m_g = p_i * V_i / (R_s * T_i)
    C_g = m_g * cv
    s_j = 1j * 1.0
    Z = C_g * s_j + 1.0 * (2.0 * s_j + 0.8) / (2.0 * s_j + 1.8)
    K_iw = p_i * A_p**2 / V_i + (p_i**2 * A_p**2 / T_i) * s_j / Z
    w_ex = math.pi * (1e-4 ** 2) * K_iw.imag
    results["finite_wall_forced"] = {
        "ok": res_fw.ok,
        "warnings": len(res_fw.warnings),
        "w_cycle_sim": w_cycle,
        "w_cycle_exact": w_ex,
        "w_cycle_rel_err": abs(w_cycle - w_ex) / abs(w_ex),
    }

    res_free = simulate_model(
        omc_env, mo, "B2_SweptGas.FiniteWallFreeMotion", OUT / "b2_free_motion",
        stop_time=30.0, number_of_intervals=3000, tolerance=1e-9,
    )
    cols_f = read_csv_columns(res_free.csv_path)
    x_peak_start = abs(cols_f["piston.s"][0] - s_i)
    x_peak_end = max(abs(si - s_i) for si in cols_f["piston.s"][-500:])
    results["finite_wall_free"] = {
        "ok": res_free.ok,
        "warnings": len(res_free.warnings),
        "decayed_thermally": x_peak_end < x_peak_start,
        "x_peak_start": x_peak_start,
        "x_peak_end": x_peak_end,
    }
    return results


def run_b3(omc_env) -> dict:
    mo = [BENCH / "b3_fluid_networks.mo"]
    results = {}
    rho, cp, A_t, h_i, h_cut, g_acc, C_d, a_orf = 995.586, 4184.0, 0.5, 1.0, 0.25, 9.8, 0.6, 0.002
    k_d = (C_d * a_orf / A_t) * math.sqrt(g_acc / 2.0)
    t_cut_ex = (math.sqrt(h_i) - math.sqrt(h_cut)) / k_d

    # 3a. Primary FHF drain (frictionLoss=1, gauge datum p_atm_fhf=0, P_h=2000 W)
    res_fhf = simulate_model(
        omc_env, mo, "B3_FluidNetworks.DrainingTankFHF", OUT / "b3_drain_fhf",
        stop_time=200.0, number_of_intervals=2000, tolerance=1e-9,
    )
    cols = read_csv_columns(res_fhf.csv_path)
    t, h, T = cols["time"], cols["tank.level"], cols["tank.T"]
    h_ex = [(math.sqrt(h_i) - k_d * ti) ** 2 for ti in t]
    T_ex = [293.15 + (2000.0 / (rho * A_t * cp * k_d)) * (1.0 / (math.sqrt(h_i) - k_d * ti) - 1.0 / math.sqrt(h_i)) for ti in t]
    # Check ~2.34 mK effluent warming at t=0 (h=1 m): dT = g*h/cp
    effluent_dT0 = cols["valve.T"][0] - cols["tank.T"][0]
    results["drain_fhf"] = {
        "ok": res_fhf.ok,
        "warnings": len(res_fhf.warnings),
        "t_cut_sim": t[-1],
        "t_cut_exact": t_cut_ex,
        "t_cut_err": abs(t[-1] - t_cut_ex),
        "max_h_err": max_abs_diff(h, h_ex),
        "max_T_err": max_abs_diff(T, T_ex),
        "effluent_dT0_mK": effluent_dT0 * 1000.0,
        "expected_dT0_mK": (g_acc * h_i / cp) * 1000.0,
    }

    # 3b. Required Modelica.Fluid hydraulic comparator (Av = sqrt(2)*Cd*a)
    res_fl = simulate_model(
        omc_env, mo, "B3_FluidNetworks.DrainingTankFluidComparator", OUT / "b3_drain_fluid",
        stop_time=200.0, number_of_intervals=2000, tolerance=1e-9,
    )
    cols_fl = read_csv_columns(res_fl.csv_path)
    t_fl, h_fl = cols_fl["time"], cols_fl["tank.level"]
    h_fl_ex = [(math.sqrt(h_i) - k_d * ti) ** 2 for ti in t_fl]
    results["drain_fluid_comparator"] = {
        "ok": res_fl.ok,
        "warnings": len(res_fl.warnings),
        "t_cut_sim": t_fl[-1],
        "t_cut_exact": t_cut_ex,
        "t_cut_diff_vs_fhf": abs(t_fl[-1] - t[-1]),
        "max_h_err": max_abs_diff(h_fl, h_fl_ex),
    }

    # 3c. Heated pipe between gauge reservoirs (+100/0 kPa and +80/0 kPa)
    for label, dp in [("100kPa", 100000.0), ("80kPa", 80000.0)]:
        res_p = simulate_model(
            omc_env, mo, "B3_FluidNetworks.HeatedPipeFHF", OUT / f"b3_pipe_{label}",
            stop_time=10.0, number_of_intervals=200, tolerance=1e-9,
            simflags=f"-override=dp_drive={dp}",
        )
        cols_p = read_csv_columns(res_p.csv_path)
        q_sim = cols_p["pipe.V_flow"][-1]
        q_ex = dp / 1e8
        T_out_sim = cols_p["pipe.T"][-1]
        T_out_ex = 293.15 + (500.0 + q_ex * dp) / (rho * q_ex * cp + 20.0)
        results[f"heated_pipe_{label}"] = {
            "ok": res_p.ok,
            "warnings": len(res_p.warnings),
            "q_err": abs(q_sim - q_ex),
            "T_out_sim": T_out_sim,
            "T_out_exact": T_out_ex,
            "T_out_err": abs(T_out_sim - T_out_ex),
        }
    return results


def run_omc_probes(omc_env) -> dict:
    """R1a §3.4 OMC introspection, --unitChecking, and SimpleAir.setState_psX bug probe."""
    probe_dir = OUT / "omc_probes"
    probe_dir.mkdir(parents=True, exist_ok=True)
    # Probe 1: SimpleAir setState_psX bug discriminator
    probe_mo = probe_dir / "SimpleAirProbe.mo"
    probe_mo.write_text(
        """
model SimpleAirProbe
  package Air = Modelica.Media.Air.SimpleAir;
  parameter Real p_ratio = 0.8;
  parameter Modelica.Units.SI.AbsolutePressure p_test = p_ratio * Air.reference_p;
  parameter Modelica.Units.SI.Temperature T_test = 300.0;
  Modelica.Units.SI.Temperature T_in;
  Air.ThermodynamicState st_pT;
  Modelica.Units.SI.SpecificEntropy s_val;
  Air.ThermodynamicState st_ps;
  Modelica.Units.SI.Temperature T_recovered;
  Air.ThermodynamicState st_ph;
  Modelica.Units.SI.Temperature T_ph_recovered;
equation
  T_in = T_test + 1e-6 * time;
  st_pT = Air.setState_pTX(p_test, T_in, Air.reference_X);
  s_val = Air.specificEntropy(st_pT);
  st_ps = Air.setState_psX(p_test, s_val, Air.reference_X);
  T_recovered = Air.temperature(st_ps);
  st_ph = Air.setState_phX(p_test, Air.specificEnthalpy(st_pT), Air.reference_X);
  T_ph_recovered = Air.temperature(st_ph);
end SimpleAirProbe;
""",
        encoding="utf-8",
    )
    res_ps = simulate_model(
        omc_env, [probe_mo], "SimpleAirProbe", probe_dir / "run_08",
        stop_time=0.1, number_of_intervals=2, tolerance=1e-9,
    )
    cols_08 = read_csv_columns(res_ps.csv_path)
    init_08 = read_init_xml_values(res_ps.work_dir / "SimpleAirProbe_init.xml")
    res_ps1 = simulate_model(
        omc_env, [probe_mo], "SimpleAirProbe", probe_dir / "run_10",
        stop_time=0.1, number_of_intervals=2, tolerance=1e-9,
        simflags="-override=p_ratio=1.0",
    )
    cols_10 = read_csv_columns(res_ps1.csv_path)
    t_ph_08 = cols_08["T_ph_recovered"][0]
    t_ps_08 = cols_08["T_recovered"][0]
    t_ps_10 = cols_10["T_recovered"][0]

    # Probe 2: Introspection APIs + --unitChecking negative test
    bad_unit_mo = probe_dir / "BadUnit.mo"
    bad_unit_mo.write_text(
        """
model BadUnit
  Modelica.Units.SI.Temperature T = 300.0;
  Modelica.Units.SI.Pressure p;
equation
  p = T;
end BadUnit;
""",
        encoding="utf-8",
    )
    mos = (
        msl_preamble(omc_env.msl_dir, unit_checking=True)
        + f'loadFile({json.dumps((BENCH / "b1_damped_thermal.mo").as_posix())}, uses=false);\n'
        + 'print("COMP_COUNT=" + String(size(getComponents(B1_DampedThermal.DampedThermal), 1)) + "\\n");\n'
        + 'print("CONN_COUNT=" + String(getConnectionCount(B1_DampedThermal.DampedThermal)) + "\\n");\n'
        + 'print("INST_LEN=" + String(length(instantiateModel(B1_DampedThermal.DampedThermal))) + "\\n");\n'
        + f'loadFile({json.dumps(bad_unit_mo.as_posix())}, uses=false);\n'
        + 'checkModel(BadUnit);\n'
        + 'print("BAD_UNIT_ERR=" + getErrorString() + "\\n");\n'
    )
    proc, _ = run_mos(omc_env, mos, probe_dir / "api")
    return {
        "simpleair_setState_psX_p08_T_recovered": t_ps_08,
        "simpleair_setState_psX_p08_bug_confirmed": abs(t_ps_08 - 300.0) > 10.0,
        "simpleair_setState_psX_p10_T_recovered": t_ps_10,
        "simpleair_setState_phX_p08_err": abs(t_ph_08 - 300.0),
        "api_stdout": proc.stdout.strip(),
        "unit_checking_caught_mismatch": "unit" in (proc.stdout + proc.stderr).lower() or "inconsistent" in (proc.stdout + proc.stderr).lower(),
    }


def main() -> None:
    omc_env = prepare_omc_env()
    report = {
        "omc_sha256": omc_env.omc_sha256,
        "msl_archive_sha256": omc_env.msl_archive_sha256,
        "b1_damped_thermal": run_b1(omc_env),
        "b2_swept_gas": run_b2(omc_env),
        "b3_fluid_networks": run_b3(omc_env),
        "omc_probes": run_omc_probes(omc_env),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "r1a_runtime_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
