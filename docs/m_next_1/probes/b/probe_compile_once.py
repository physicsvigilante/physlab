"""M-next-1 (b) scratch probe: can one compiled OMC executable serve base, refined and
parameter-perturbation runs via runtime -override, bit-for-bit (or within solver noise)
equal to cold rebuilds?  Investigation only; imports physlab.omc read-only; writes only
under .physlab_tmp/m_next_1/probe_b/work/.
"""
from __future__ import annotations
import json, math, re, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from physlab.omc import prepare_omc_env, msl_preamble, run_mos, read_csv_columns  # noqa: E402

SUB = REPO / ".physlab_tmp" / "r2_runs" / "submissions" / "R-mo"
PACK = REPO / "physlab" / "pack" / "PhysLab" / "package.mo"
WORK = Path(__file__).resolve().parent / "work"

# (label, model file, class, uses_pack, stop, base_count, rtol, perturbation {param: value})
CASES = [
    ("F1_drain_final_dep", SUB / "F1/base/rep1/att1/model.mo", "DrainingTank", False, 200.0, 2000, 1e-6, {"a1": 0.0027}),
    ("T1_gas_pulse_dep", SUB / "T1/base/rep1/att1/model.mo", "RigidHeatedCylinder", True, 20.0, 2000, 1e-6, {"Q_in": 675.0}),
    ("X1_gas_pcm_coupled", SUB / "X1/rev/rep1/att1/model.mo", "SpringLoadedGasWallPhaseChange", True, 300.0, 3000, 1e-6, None),
    ("F3_cyl_rev", SUB / "F3/rev/rep1/att1/model.mo", "CoupledLiquidCylinders", True, 5.0, 500, 1e-6, None),
]


def build(env, files, cls, folder, stop, count, rtol, extra=""):
    if folder.exists():
        shutil.rmtree(folder)
    script = msl_preamble(env.msl_dir)
    for f in files:
        script += f"if not loadFile({json.dumps(f.as_posix())}, uses=false) then print(getErrorString()); exit(1); end if;\n"
    script += extra
    script += (f'buildModel({cls}, startTime=0.0, stopTime={stop!r}, numberOfIntervals={count}, '
               f'tolerance={rtol!r}, method="dassl", outputFormat="csv");\nprint(getErrorString());\n')
    proc, wall = run_mos(env, script, folder, timeout=300)
    exe = folder / f"{cls}.exe"
    if not exe.is_file():
        raise RuntimeError(f"build failed {cls}: {proc.stdout[-2000:]} {proc.stderr[-2000:]}")
    return exe, wall


def run(env, exe, csv_name, max_step, override=None, outputs=()):
    args = [str(exe), "-emit_protected", f"-r={csv_name}", f"-maxStepSize={max_step!r}"]
    if override:
        args.append("-override=" + ",".join(f"{k}={v!r}" for k, v in override.items()))
    if outputs:
        args.append("-output=" + ",".join(outputs))
    t0 = time.perf_counter()
    p = subprocess.run(args, env=env.env, cwd=exe.parent, capture_output=True, text=True, timeout=300)
    wall = time.perf_counter() - t0
    log = p.stdout + "\n" + p.stderr
    ok = p.returncode == 0 and "The simulation finished successfully." in log
    echo = next((l for l in log.splitlines() if l.startswith("time=")), "")
    echoed = {k: float(v) for k, v in (s.split("=", 1) for s in echo.split(",")[1:])} if echo else {}
    warn = [l for l in log.splitlines() if re.search(r"override|not found|ignored|warning", l, re.I)]
    return ok, wall, echoed, warn, exe.parent / csv_name


def compare(a: Path, b: Path):
    A, B = read_csv_columns(a), read_csv_columns(b)
    common = [k for k in A if k in B]
    if len(A["time"]) != len(B["time"]):
        return {"rows": (len(A["time"]), len(B["time"])), "max_abs": math.inf, "max_rel": math.inf, "worst": None}
    worst, mabs, mrel = None, 0.0, 0.0
    for k in common:
        scale = max(1e-300, max(abs(x) for x in A[k]))
        d = max(abs(x - y) for x, y in zip(A[k], B[k]))
        if d / scale > mrel:
            mrel, worst = d / scale, k
        mabs = max(mabs, d)
    return {"rows": len(A["time"]), "cols": len(common), "max_abs": mabs, "max_rel": mrel, "worst": worst,
            "missing": sorted(set(A) ^ set(B))[:10]}


def params_of(exe):
    import xml.etree.ElementTree as ET
    xml = exe.with_name(exe.stem + "_init.xml")
    out = {}
    for sv in ET.parse(xml).findall(".//ScalarVariable"):
        r = sv.find("Real")
        if sv.attrib.get("variability") == "parameter" and r is not None:
            out[sv.attrib["name"]] = {"start": r.attrib.get("start"), "isValueChangeable": sv.attrib.get("isValueChangeable"),
                                      "fixed": r.attrib.get("fixed")}
    return out


def main():
    env = prepare_omc_env()
    WORK.mkdir(parents=True, exist_ok=True)
    report = {"omc_sha256": env.omc_sha256, "cases": {}}
    # Per-launch MSL load overhead.
    t_load = []
    for i in range(2):
        _, w = run_mos(env, msl_preamble(env.msl_dir) + 'print("ok");\n', WORK / f"load_only_{i}")
        t_load.append(w)
    report["msl_load_only_s"] = t_load
    for label, mo, cls, pack, stop, count, rtol, pert in CASES:
        files = ([PACK] if pack else []) + [mo]
        d = WORK / label
        step = stop / count
        rec = {}
        exe_b, tb = build(env, files, cls, d / "cold_base", stop, count, rtol)
        okb, rb, *_ = run(env, exe_b, "base.csv", step)
        exe_r, tr = build(env, files, cls, d / "cold_ref", stop, count * 10, rtol / 10)
        okr, rr, *_ = run(env, exe_r, "ref.csv", step / 10)
        okw, rw, _, warn_w, csv_w = run(env, exe_b, "warm_ref.csv", step / 10,
                                        override={"stepSize": step / 10, "tolerance": rtol / 10})
        rec.update(build_base_s=tb, build_ref_s=tr, run_base_s=rb, run_ref_s=rr, run_warm_ref_s=rw,
                   ok=(okb, okr, okw), warm_override_log=warn_w[:5],
                   warm_vs_cold_refined=compare(d / "cold_ref" / "ref.csv", csv_w))
        # Same exe, refined settings, -override vs base exe w/o override: confirms override actually took effect.
        rec["warm_ref_vs_cold_base_rows"] = compare(d / "cold_base" / "base.csv", csv_w)["rows"]
        if pert:
            (k, v), = pert.items()
            src = mo.read_text(encoding="utf-8")
            pat = re.compile(rf"(parameter\s+[\w.]+\s+{re.escape(k)}\s*=\s*)([-+0-9.eE]+)")
            if not pat.search(src):
                raise RuntimeError(f"cannot find {k}")
            pmo = d / "pert_src" / mo.name
            pmo.parent.mkdir(parents=True, exist_ok=True)
            pmo.write_text(pat.sub(lambda m: m[1] + repr(v), src, count=1), encoding="utf-8")
            pfiles = ([PACK] if pack else []) + [pmo]
            exe_p, tp = build(env, pfiles, cls, d / "cold_pert", stop, count, rtol)
            pinfo = params_of(exe_b)
            dependents = [n for n in pinfo if n != k][:0]
            outs = sorted(n for n in pinfo if re.fullmatch(r"[A-Za-z_]\w*(\.\w+)*", n))
            okp, rp, echo_cold, _, csv_cp = run(env, exe_p, "pert_cold.csv", step, outputs=outs)
            okq, rq, echo_warm, warn_q, csv_wp = run(env, exe_b, "pert_warm.csv", step, override={k: v}, outputs=outs)
            diffs = {n: (echo_cold.get(n), echo_warm.get(n)) for n in outs
                     if echo_cold.get(n) is not None and echo_warm.get(n) is not None
                     and not math.isclose(echo_cold[n], echo_warm[n], rel_tol=1e-12, abs_tol=1e-14)}
            changeable = {n: pinfo[n]["isValueChangeable"] for n in pinfo if n == k}
            rec["perturbation"] = {"param": k, "value": v, "build_s": tp, "ok": (okp, okq),
                                   "override_log": warn_q[:5], "param_isValueChangeable": changeable,
                                   "parameter_readback_mismatches_warm_vs_cold": diffs,
                                   "trajectory_warm_vs_cold": compare(csv_cp, csv_wp)}
        report["cases"][label] = rec
        print(label, json.dumps(rec, default=str)[:1500], flush=True)
    (WORK / "report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
