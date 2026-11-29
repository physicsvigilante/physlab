"""M-next-1 (b) scratch probe part 2: refine grid/tolerance on an already-compiled exe by
running it against a patched copy of <Model>_init.xml (DefaultExperiment stepSize/tolerance)
via the executable's -f flag; plus zero-value and structural-looking parameter overrides.
Reuses the cold builds produced by probe_compile_once.py.
"""
from __future__ import annotations
import json, math, re, subprocess, sys
from pathlib import Path
import xml.etree.ElementTree as ET

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from physlab.omc import prepare_omc_env  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe_compile_once import WORK, CASES, run, compare  # noqa: E402


def patched_init(exe: Path, step: float, tol: float, tag: str) -> Path:
    src = exe.with_name(exe.stem + "_init.xml")
    tree = ET.parse(src)
    de = tree.getroot().find("DefaultExperiment")
    de.set("stepSize", repr(step))
    de.set("tolerance", repr(tol))
    out = exe.with_name(f"{exe.stem}_{tag}_init.xml")
    tree.write(out, encoding="UTF-8", xml_declaration=True)
    return out


def run_f(env, exe, init_xml, csv_name, max_step, override=None):
    args = [str(exe), f"-f={init_xml.name}", "-emit_protected", f"-r={csv_name}", f"-maxStepSize={max_step!r}"]
    if override:
        args.append("-override=" + ",".join(f"{k}={v!r}" for k, v in override.items()))
    p = subprocess.run(args, env=env.env, cwd=exe.parent, capture_output=True, text=True, timeout=300)
    log = p.stdout + "\n" + p.stderr
    return (p.returncode == 0 and "The simulation finished successfully." in log,
            [l for l in log.splitlines() if re.search(r"warning|error|override", l, re.I)][:5], exe.parent / csv_name)


def main():
    env = prepare_omc_env()
    out = {}
    for label, mo, cls, pack, stop, count, rtol, pert in CASES:
        d = WORK / label
        exe_b = d / "cold_base" / f"{cls}.exe"
        step = stop / count
        xml = patched_init(exe_b, step / 10, rtol / 10, "refined")
        ok, log, csv_w = run_f(env, exe_b, xml, "warm_ref_f.csv", step / 10)
        rec = {"ok": ok, "log": log, "warm_f_vs_cold_refined": compare(d / "cold_ref" / "ref.csv", csv_w)}
        # Determinism: re-run cold refined exe and compare with itself.
        ok2, *_ , csv_again = run(env, d / "cold_ref" / f"{cls}.exe", "ref_again.csv", step / 10)
        rec["cold_refined_rerun_selfdiff"] = compare(d / "cold_ref" / "ref.csv", csv_again)["max_abs"]
        out[label] = rec
        print(label, json.dumps(rec, default=str)[:900], flush=True)
    # Zero-value override (code currently forces rebuild for |v| <= 1e-16).
    label, mo, cls = "F1_drain_final_dep", CASES[0][1], CASES[0][2]
    d = WORK / label
    exe_b = d / "cold_base" / f"{cls}.exe"
    zero = {}
    for k in ("p_atm_fhf", "m"):
        okz, _, _, warnz, csvz = run(env, exe_b, f"zero_{k}.csv", 200.0 / 2000, override={k: 0.0})
        zero[k] = {"ok": okz, "log": warnz[:3], "vs_base": compare(d / "cold_base" / "base.csv", csvz)["max_abs"]}
    # Non-zero override of a parameter that MSL uses in a structural way (FHF Pipe mass m=0 -> m>0
    # changes equation structure in MSL via conditional / if m>0).  Expect refusal or divergence.
    okm, _, _, warnm, csvm = run(env, exe_b, "m_nonzero.csv", 200.0 / 2000, override={"m": 0.5})
    zero["m_to_0.5_structural"] = {"ok": okm, "log": warnm[:3],
                                   "vs_base_max_abs": compare(d / "cold_base" / "base.csv", csvm)["max_abs"]}
    out["zero_and_structural"] = zero
    print(json.dumps(zero, default=str), flush=True)
    (WORK / "report_init_xml.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
