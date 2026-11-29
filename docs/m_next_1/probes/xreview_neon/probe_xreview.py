"""Neon independent adversarial cross-review probe for M-next-1 (b), (c), (e), and (a)/(d).
Writes ONLY under .physlab_tmp/m_next_1/xreview_neon/. Never touches tracked files.
"""
from __future__ import annotations
import collections, glob, json, math, re, shutil, subprocess, sys, time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from physlab.omc import prepare_omc_env, msl_preamble, run_mos, read_csv_columns
from physlab.registry import load_registry, eval_expr
from physlab.lint import lint_source, lint_file
from physlab import cli as physlab_cli

OUT = Path(__file__).resolve().parent
WORK = OUT / "work"
SUB = REPO / ".physlab_tmp" / "r2_runs" / "submissions" / "R-mo"
PACK = REPO / "physlab" / "pack" / "PhysLab" / "package.mo"
PROBE_B_WORK = REPO / ".physlab_tmp" / "m_next_1" / "probe_b" / "work"


def build(env, files, cls, folder, start=0.0, stop=10.0, count=500, rtol=1e-6, with_lint_ops=False):
    if folder.exists():
        shutil.rmtree(folder)
    s = msl_preamble(env.msl_dir)
    for f in files:
        s += f"if not loadFile({json.dumps(f.as_posix())}, uses=false) then print(getErrorString()); exit(1); end if;\n"
    if with_lint_ops:
        s += f'print("__CHECK__=" + checkModel({cls}) + "\\n");\n'
        s += f'writeFile("flat.mo", instantiateModel({cls}));\n'
    s += (f'buildModel({cls}, startTime={start!r}, stopTime={stop!r}, numberOfIntervals={count}, '
          f'tolerance={rtol!r}, method="dassl", outputFormat="csv");\nprint(getErrorString());\n')
    proc, wall = run_mos(env, s, folder, timeout=300)
    exe = folder / f"{cls}.exe"
    if not exe.is_file():
        raise RuntimeError(f"build failed {cls}: {proc.stdout[-1500:]} {proc.stderr[-1500:]}")
    return exe, wall, proc.stdout + "\n" + proc.stderr


def run_exe(env, exe, csv_name, *, init_xml=None, max_step=None, override=None, outputs=()):
    args = [str(exe), "-emit_protected", f"-r={csv_name}"]
    if init_xml is not None:
        args.append(f"-f={init_xml.name}")
    if max_step is not None and max_step > 0:
        args.append(f"-maxStepSize={max_step!r}")
    if override:
        args.append("-override=" + ",".join(f"{k}={v!r}" for k, v in sorted(override.items())))
    if outputs:
        args.append("-output=" + ",".join(outputs))
    t0 = time.perf_counter()
    p = subprocess.run(args, env=env.env, cwd=exe.parent, capture_output=True, text=True, timeout=300)
    wall = time.perf_counter() - t0
    log = p.stdout + "\n" + p.stderr
    ok = p.returncode == 0 and "The simulation finished successfully." in log
    echo = next((l for l in log.splitlines() if l.startswith("time=")), "")
    echoed = {k: float(v) for k, v in (s.split("=", 1) for s in echo.split(",")[1:])} if echo else {}
    warn = [l for l in log.splitlines() if re.search(r"warning|error|override|terminate", l, re.I)]
    return ok, wall, echoed, warn, exe.parent / csv_name, log


def compare(a: Path, b: Path):
    if not a.is_file() or not b.is_file():
        return {"error": f"missing csv: a={a.is_file()} b={b.is_file()}"}
    A, B = read_csv_columns(a), read_csv_columns(b)
    if not A.get("time") or not B.get("time"):
        return {"error": f"empty csv: lenA={len(A.get('time', []))} lenB={len(B.get('time', []))}"}
    common = [k for k in A if k in B]
    if len(A["time"]) != len(B["time"]):
        return {"rows": (len(A["time"]), len(B["time"])), "t_end": (A["time"][-1], B["time"][-1]),
                "max_abs": math.inf, "max_rel": math.inf, "worst": None}
    worst, mabs, mrel = None, 0.0, 0.0
    for k in common:
        scale = max(1e-300, max(abs(x) for x in A[k]))
        d = max(abs(x - y) for x, y in zip(A[k], B[k]))
        if d / scale > mrel:
            mrel, worst = d / scale, k
        mabs = max(mabs, d)
    return {"rows": len(A["time"]), "cols": len(common), "t_end": (A["time"][-1], B["time"][-1]),
            "max_abs": mabs, "max_rel": mrel, "worst": worst, "missing": sorted(set(A) ^ set(B))[:10]}


def patch_init_xml(exe: Path, tag: str, **attrs) -> Path:
    src = exe.with_name(exe.stem + "_init.xml")
    tree = ET.parse(src)
    de = tree.getroot().find("DefaultExperiment")
    for k, v in attrs.items():
        de.set(k, repr(v) if isinstance(v, (int, float)) else str(v))
    out = exe.with_name(f"{exe.stem}_{tag}_init.xml")
    tree.write(out, encoding="UTF-8", xml_declaration=True)
    return out


def rewrite_param(src: str, param: str, val: float) -> str:
    pat = re.compile(rf"(parameter\s+[\w.]+\s+{re.escape(param)}\s*=\s*)([-+0-9.eE]+)")
    if not pat.search(src):
        raise RuntimeError(f"param {param} not found")
    return pat.sub(lambda m: m[1] + repr(val), src, count=1)


def copy_exe_dir(src_dir: Path, dst_dir: Path, cls: str) -> Path:
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    for fn in src_dir.iterdir():
        if fn.is_file() and (fn.name in (f"{cls}.exe", f"{cls}_init.xml", f"{cls}_info.json") or fn.suffix == ".bin"):
            shutil.copy2(fn, dst_dir / fn.name)
    return dst_dir / f"{cls}.exe"


def run_b_probes(env, reg):
    res = {}
    # B1: Override T_i=350 on T1 (used in fixed=true start value cylinder.T(start=T_i, fixed=true) AND final T_min/T_max)
    mo_t1 = SUB / "T1/base/rep1/att1/model.mo"
    d = WORK / "B1_T1_fixed_start"
    exe_b = copy_exe_dir(PROBE_B_WORK / "T1_gas_pulse_dep/cold_base", d / "warm", "RigidHeatedCylinder")
    pmo = d / "pert_src/model.mo"
    pmo.parent.mkdir(parents=True, exist_ok=True)
    pmo.write_text(rewrite_param(mo_t1.read_text(encoding="utf-8"), "T_i", 350.0), encoding="utf-8")
    exe_c, tb, _ = build(env, [PACK, pmo], "RigidHeatedCylinder", d / "cold", 0.0, 20.0, 2000, 1e-6)
    okc, _, echoc, _, csvc, logc = run_exe(env, exe_c, "cold.csv", max_step=0.01, outputs=["T_i", "T_min", "T_max", "cylinder.T"])
    okw, _, echow, warnw, csvw, logw = run_exe(env, exe_b, "warm.csv", max_step=0.01, override={"T_i": 350.0},
                                               outputs=["T_i", "T_min", "T_max", "cylinder.T"])
    Ac = read_csv_columns(csvc) if csvc.is_file() else {}
    Aw = read_csv_columns(csvw) if csvw.is_file() else {}
    res["B1_T1_override_fixed_start_T_i"] = {
        "ok": (okc, okw), "warn": warnw[:8], "echo_cold": echoc, "echo_warm": echow,
        "T0_cold_warm": (Ac.get("cylinder.T", [None])[0] if Ac.get("cylinder.T") else None,
                         Aw.get("cylinder.T", [None])[0] if Aw.get("cylinder.T") else None),
        "logw_tail": logw[-500:] if not okw else "",
        "compare": compare(csvc, csvw),
    }

    # B2: Override h_i=1.1 on F1 (used in `initial equation tank.level = h_i` AND dependent `final dp0`, `final Kv1`)
    mo_f1 = SUB / "F1/base/rep1/att1/model.mo"
    d = WORK / "B2_F1_init_eq"
    exe_b = copy_exe_dir(PROBE_B_WORK / "F1_drain_final_dep/cold_base", d / "warm", "DrainingTank")
    pmo = d / "pert_src/model.mo"
    pmo.parent.mkdir(parents=True, exist_ok=True)
    pmo.write_text(rewrite_param(mo_f1.read_text(encoding="utf-8"), "h_i", 1.1), encoding="utf-8")
    exe_c, _, _ = build(env, [pmo], "DrainingTank", d / "cold", 0.0, 200.0, 2000, 1e-6)
    okc, _, echoc, _, csvc, _ = run_exe(env, exe_c, "cold.csv", max_step=0.1, outputs=["h_i", "dp0", "Kv1", "tank.level"])
    okw, _, echow, warnw, csvw, logw = run_exe(env, exe_b, "warm.csv", max_step=0.1, override={"h_i": 1.1},
                                               outputs=["h_i", "dp0", "Kv1", "tank.level"])
    Ac = read_csv_columns(csvc) if csvc.is_file() else {}
    Aw = read_csv_columns(csvw) if csvw.is_file() else {}
    res["B2_F1_override_initial_eq_h_i"] = {
        "ok": (okc, okw), "warn": warnw[:8], "echo_cold": echoc, "echo_warm": echow,
        "h0_cold_warm": (Ac.get("tank.level", [None])[0] if Ac.get("tank.level") else None,
                         Aw.get("tank.level", [None])[0] if Aw.get("tank.level") else None),
        "logw_tail": logw[-500:] if not okw else "",
        "compare": compare(csvc, csvw),
    }

    # B3: Non-zero -> zero override: T1 Q_in=0.0 (base is 450.0)
    d = WORK / "B3_T1_zero_override"
    exe_b = copy_exe_dir(PROBE_B_WORK / "T1_gas_pulse_dep/cold_base", d / "warm", "RigidHeatedCylinder")
    pmo = d / "pert_src/model.mo"
    pmo.parent.mkdir(parents=True, exist_ok=True)
    pmo.write_text(rewrite_param(mo_t1.read_text(encoding="utf-8"), "Q_in", 0.0), encoding="utf-8")
    exe_c, _, _ = build(env, [PACK, pmo], "RigidHeatedCylinder", d / "cold", 0.0, 20.0, 2000, 1e-6)
    okc, _, echoc, _, csvc, _ = run_exe(env, exe_c, "cold.csv", max_step=0.01, outputs=["Q_in", "heatCommand.amplitude", "T_max"])
    okw, _, echow, warnw, csvw, _ = run_exe(env, exe_b, "warm.csv", max_step=0.01, override={"Q_in": 0.0},
                                            outputs=["Q_in", "heatCommand.amplitude", "T_max"])
    res["B3_T1_nonzero_to_zero_Q_in"] = {
        "ok": (okc, okw), "warn": warnw[:5], "echo_cold": echoc, "echo_warm": echow,
        "compare": compare(csvc, csvw),
        "classified_warn": [reg.classify_warning(w) for w in warnw if "| warning |" in w.lower()],
    }

    # B4: Combined -f=<patched_init.xml> (refined) + -override=a1=0.0027 on F1 (shifts TerminateSimulation time!)
    d = WORK / "B4_F1_refined_plus_override"
    exe_b = copy_exe_dir(PROBE_B_WORK / "F1_drain_final_dep/cold_base", d / "warm", "DrainingTank")
    pmo = d / "pert_src/model.mo"
    pmo.parent.mkdir(parents=True, exist_ok=True)
    pmo.write_text(rewrite_param(mo_f1.read_text(encoding="utf-8"), "a1", 0.0027), encoding="utf-8")
    exe_c, _, _ = build(env, [pmo], "DrainingTank", d / "cold_ref", 0.0, 200.0, 20000, 1e-7)
    okc, _, echoc, warnc, csvc, _ = run_exe(env, exe_c, "cold_ref.csv", max_step=0.01, outputs=["a1", "Kv1"])
    xml_ref = patch_init_xml(exe_b, "refined", stepSize=0.01, tolerance=1e-7)
    okw, _, echow, warnw, csvw, _ = run_exe(env, exe_b, "warm_ref_pert.csv", init_xml=xml_ref, max_step=0.01,
                                            override={"a1": 0.0027}, outputs=["a1", "Kv1"])
    res["B4_F1_combined_patched_init_and_override"] = {
        "ok": (okc, okw), "warn_cold": warnc[:4], "warn_warm": warnw[:4],
        "echo_cold": echoc, "echo_warm": echow, "compare": compare(csvc, csvw),
    }

    # B5: Equilibrium mode (start=stop=0.0) & stopTime change via patched _init.xml on a simulate-built exe
    # Use F4_base (steady algebraic) AND T1_base (dynamic ODE with state)
    mo_f4 = SUB / "F4/base/rep1/att1/model.mo"
    d = WORK / "B5_equilibrium_and_stoptime"
    exe_f4_sim, _, _ = build(env, [mo_f4], "LaminarWaterPipe", d / "f4_sim", 0.0, 10.0, 500, 1e-6)
    exe_f4_eq_cold, _, _ = build(env, [mo_f4], "LaminarWaterPipe", d / "f4_eq_cold", 0.0, 0.0, 1, 1e-6)
    okc, _, _, _, csvc, _ = run_exe(env, exe_f4_eq_cold, "eq_cold.csv")
    xml_eq = patch_init_xml(exe_f4_sim, "eq", startTime=0.0, stopTime=0.0, stepSize=0.0, tolerance=1e-6)
    okw, _, _, warnw, csvw, _ = run_exe(env, exe_f4_sim, "eq_warm.csv", init_xml=xml_eq)
    # Also test T1 equilibrium mode (has state cylinder.T) and stopTime=10 on stopTime=20 exe
    exe_t1_b = copy_exe_dir(PROBE_B_WORK / "T1_gas_pulse_dep/cold_base", d / "t1_warm", "RigidHeatedCylinder")
    exe_t1_eq_c, _, _ = build(env, [PACK, mo_t1], "RigidHeatedCylinder", d / "t1_eq_cold", 0.0, 0.0, 1, 1e-6)
    oktc, _, _, _, csvtc, _ = run_exe(env, exe_t1_eq_c, "eq_cold.csv")
    xml_t1_eq = patch_init_xml(exe_t1_b, "eq", startTime=0.0, stopTime=0.0, stepSize=0.0, tolerance=1e-6)
    oktw, _, _, warntw, csvtw, _ = run_exe(env, exe_t1_b, "eq_warm.csv", init_xml=xml_t1_eq)
    exe_t1_s10_c, _, _ = build(env, [PACK, mo_t1], "RigidHeatedCylinder", d / "t1_s10_cold", 0.0, 10.0, 1000, 1e-6)
    oksc, _, _, _, csvsc, _ = run_exe(env, exe_t1_s10_c, "s10_cold.csv", max_step=0.01)
    xml_t1_s10 = patch_init_xml(exe_t1_b, "s10", startTime=0.0, stopTime=10.0, stepSize=0.01, tolerance=1e-6)
    oksw, _, _, warnsw, csvsw, _ = run_exe(env, exe_t1_b, "s10_warm.csv", init_xml=xml_t1_s10, max_step=0.01)
    res["B5_equilibrium_and_stoptime"] = {
        "F4_eq": {"ok": (okc, okw), "warn": warnw[:4], "compare": compare(csvc, csvw)},
        "T1_eq": {"ok": (oktc, oktw), "warn": warntw[:4], "compare": compare(csvtc, csvtw)},
        "T1_stopTime_10_on_20_exe": {"ok": (oksc, oksw), "warn": warnsw[:4], "compare": compare(csvsc, csvsw)},
    }

    # B6: Perturbation shifting PCM phase-change event timing in X1_rev (override G_gw from 10.0 -> 20.0, and T_m or m_pcm)
    mo_x1 = SUB / "X1/rev/rep1/att1/model.mo"
    d = WORK / "B6_X1_event_shift"
    exe_x1_b = copy_exe_dir(PROBE_B_WORK / "X1_gas_pcm_coupled/cold_base", d / "warm", "SpringLoadedGasWallPhaseChange")
    pmo = d / "pert_src/model.mo"
    pmo.parent.mkdir(parents=True, exist_ok=True)
    pmo.write_text(rewrite_param(mo_x1.read_text(encoding="utf-8"), "G_gw", 20.0), encoding="utf-8")
    exe_x1_c, _, _ = build(env, [PACK, pmo], "SpringLoadedGasWallPhaseChange", d / "cold", 0.0, 300.0, 3000, 1e-6)
    okc, _, _, _, csvc, _ = run_exe(env, exe_x1_c, "cold.csv", max_step=0.1)
    okw, _, _, warnw, csvw, _ = run_exe(env, exe_x1_b, "warm.csv", max_step=0.1, override={"G_gw": 20.0})
    # Also check X1_rev m_pcm override (changes pcm.C_s, pcm.C_l, pcm.J AND pcm.H initial value!)
    pmo2 = d / "pert_src2/model.mo"
    pmo2.parent.mkdir(parents=True, exist_ok=True)
    pmo2.write_text(rewrite_param(mo_x1.read_text(encoding="utf-8"), "m_pcm", 0.09), encoding="utf-8")
    exe_x1_c2, _, _ = build(env, [PACK, pmo2], "SpringLoadedGasWallPhaseChange", d / "cold2", 0.0, 300.0, 3000, 1e-6)
    okc2, _, echoc2, _, csvc2, _ = run_exe(env, exe_x1_c2, "cold2.csv", max_step=0.1, outputs=["m_pcm", "pcm.J", "pcm.H"])
    okw2, _, echow2, warnw2, csvw2, _ = run_exe(env, exe_x1_b, "warm2.csv", max_step=0.1, override={"m_pcm": 0.09},
                                                outputs=["m_pcm", "pcm.J", "pcm.H"])
    res["B6_X1_event_shift"] = {
        "G_gw_20": {"ok": (okc, okw), "warn": warnw[:4], "compare": compare(csvc, csvw)},
        "m_pcm_0.09": {"ok": (okc2, okw2), "warn": warnw2[:4], "echo_cold": echoc2, "echo_warm": echow2,
                       "compare": compare(csvc2, csvw2)},
    }

    # B7: Warning classification & isValueChangeable check for m in DrainingTank
    f1_xml = ET.parse(PROBE_B_WORK / "F1_drain_final_dep/cold_base/DrainingTank_init.xml")
    m_attrs = {v.attrib["name"]: {k: v.attrib.get(k) for k in ("variability", "causality", "isValueChangeable")}
               for v in f1_xml.findall(".//ScalarVariable") if v.attrib["name"] in ("m", "valve.m", "a1", "Kv1", "h_i", "p_atm_fhf")}
    res["B7_warnings_and_changeable"] = {
        "m_attrs": m_attrs,
        "classify_not_possible": reg.classify_warning("LOG_STDOUT        | warning | It is not possible to override the following quantity: m"),
        "classify_small_zero": reg.classify_warning("LOG_STDOUT        | warning | You are overriding Q_in with a small value or zero."),
    }

    # B8: Merged Layer B + buildModel timing (T1, X1)
    d = WORK / "B8_merged_timing"
    _, wall_t1_merged, _ = build(env, [PACK, mo_t1], "RigidHeatedCylinder", d / "t1_merged", 0.0, 20.0, 2000, 1e-6, with_lint_ops=True)
    _, wall_x1_merged, _ = build(env, [PACK, mo_x1], "SpringLoadedGasWallPhaseChange", d / "x1_merged", 0.0, 300.0, 3000, 1e-6, with_lint_ops=True)
    res["B8_merged_lint_and_build_s"] = {"T1": round(wall_t1_merged, 3), "X1": round(wall_x1_merged, 3)}
    return res


def run_e_checks(reg):
    out = {}
    # 1. Verify lambda bug directly via eval_expr and via lint_source on an FHF model with `parameter ... lambda = 0.6;`
    try:
        eval_expr("lambda", {"lambda": 0.6})
        out["eval_expr_lambda"] = "OK"
    except Exception as e:
        out["eval_expr_lambda"] = f"{type(e).__name__}: {e}"
    f1_src = (SUB / "F1/base/rep1/att1/model.mo").read_text(encoding="utf-8")
    f1_lam = re.sub(r"\blambda_w\b", "lambda", f1_src)
    rep_lam = lint_source(f1_lam, registry=reg, run_layer_b=False, allow_pack=False)
    out["lint_source_lambda_findings"] = [(f.rule, f.refusal, f.message) for f in rep_lam.findings]

    # 2. Verify cli check --allow-pack bug on T1/base/rep1/att1/model.mo
    mo_t1 = SUB / "T1/base/rep1/att1/model.mo"
    p = subprocess.run([sys.executable, "-m", "physlab.cli", "check", "--allow-pack", str(mo_t1)],
                       cwd=REPO, capture_output=True, text=True, timeout=120)
    out["cli_check_allow_pack"] = {"rc": p.returncode, "stdout": p.stdout.strip()[:600], "stderr": p.stderr.strip()[:300]}

    # 3. Verify BOM bug in lint_file
    bom_mo = WORK / "bom_test.mo"
    bom_mo.parent.mkdir(parents=True, exist_ok=True)
    bom_mo.write_bytes(b"\xef\xbb\xbf" + f1_src.encode("utf-8"))
    rep_bom = lint_file(bom_mo, registry=reg, run_layer_b=False)
    out["lint_file_bom_findings"] = [(f.rule, f.refusal, f.message) for f in rep_bom.findings]

    # 4. Forensic re-audit of friction.json + codex session logs (exact disjoint breakdown, unmapped `?` sessions, missed failures)
    fric = json.loads((REPO / ".physlab_tmp/m_next_1/probe_e/out/friction.json").read_text(encoding="utf-8"))
    per = fric["per_session"]
    mapped_count = sum(1 for r in per if r["family"] != "?")
    unmapped_count = sum(1 for r in per if r["family"] == "?")
    combos = collections.Counter(tuple(f) for r in per for f in r["fired"])
    # Re-scan raw codex logs to inspect the 5 `?` sessions AND exact messages per failed self-check AND any missed CLI/sim failures
    ROOTS = [Path(r"C:/Users/samee/.codex/sessions/2026/11/28"),
             Path(r"C:/Users/samee/.codex_t3_personal/sessions/2026/11/28"),
             Path(r"C:/Users/samee/.codex_t3_personal/sessions/2026/11/29")]
    unmapped_details = []
    disjoint_causes = collections.Counter()
    per_fail_details = []
    missed_failures = []
    for root in ROOTS:
        for f in sorted(root.glob("*.jsonl")):
            calls, outs, first_user, cwd = {}, {}, None, None
            for line in open(f, encoding="utf-8"):
                try:
                    j = json.loads(line)
                except json.JSONDecodeError:
                    continue
                p = j.get("payload") or {}
                t = p.get("type")
                if t == "message" and p.get("role") == "user" and first_user is None:
                    txt = " ".join(c.get("text", "") for c in p.get("content", []) if isinstance(c, dict))
                    m_cwd = re.search(r"<cwd>([^<]+)</cwd>", txt)
                    if m_cwd and cwd is None:
                        cwd = m_cwd[1].strip()
                    if "Arm R-mo" in txt:
                        first_user = txt
                elif t in ("custom_tool_call", "function_call"):
                    calls[p.get("call_id")] = p.get("input") or p.get("arguments") or ""
                elif t in ("custom_tool_call_output", "function_call_output"):
                    o = p.get("output")
                    o = o if isinstance(o, str) else json.dumps(o)
                    for _ in range(3):
                        o = o.replace(chr(92) + '"', '"').replace(chr(92) * 2, chr(92))
                    outs[p.get("call_id")] = o
            if not first_user or "Arm R-mo" not in first_user or "Guarded Direct Modelica" not in first_user:
                continue
            # Check if unmapped in friction.json
            rec = next((r for r in per if r["file"] == f.name), None)
            if rec and rec["family"] == "?":
                m_task = re.search(r"Task[:\s]+([^\n]+)|Phase[:\s]+([^\n]+)|Family[:\s]+([^\n]+)|##\s+([^\n]+)", first_user)
                unmapped_details.append({"file": f.name, "cwd": cwd, "calls_total": len(calls),
                                         "prompt_snippet": first_user[200:550]})
            # Check all tool calls invoking python/physlab check/sim/lint (not Get-Content/rg)
            for cid, inp in calls.items():
                is_check = "physlab.cli check" in inp
                is_sim = "run_rmo_submission" in inp or "physlab.cli simulate" in inp
                is_other_exec = ("run_verified_simulation" in inp or "lint_file" in inp or "lint_source" in inp or "physlab.cli equilibrium" in inp) and not (is_check or is_sim) and ("Get-Content" not in inp and "rg " not in inp)
                o = outs.get(cid, "")
                if is_check or is_sim:
                    failed_mine = ('"ok": false' in o) or ("False RF-" in o) or bool(re.search(r"\bFalse\s+'?RF-", o))
                    failed_broad = failed_mine or ('"verdict": "refused"' in o) or ("Traceback" in o) or bool(re.search(r"exit_code[\"']?:\s*[1-9]", o))
                    if failed_broad and not failed_mine:
                        missed_failures.append({"kind": "check_or_sim", "file": f.name, "family": rec["family"] if rec else "?",
                                                "cmd": inp[:180], "out": o[:300]})
                    if failed_mine:
                        has_lam = "field lambda must be positive" in o
                        has_pack = "Class PhysLab.Pack." in o and "not found" in o
                        has_bom = "\\ufeff" in o or "\ufeff" in o
                        has_a12b = '"rule": "A-12b"' in o
                        has_a06 = '"rule": "A-06"' in o
                        has_gtrace = '"rule": "G-trace"' in o
                        tags = [k for k, v in [("lambda_bug", has_lam), ("pack_cli_bug", has_pack),
                                               ("bom_bug", has_bom), ("A-12b", has_a12b),
                                               ("A-06_unit", has_a06), ("G-trace", has_gtrace)] if v]
                        if not tags:
                            tags = ["OTHER"]
                        disjoint_causes[tuple(tags)] += 1
                        per_fail_details.append({"family": rec["family"] if rec else "?", "tags": tags, "out_snip": o[:180]})
                elif is_other_exec:
                    if ('"ok": false' in o) or ('"verdict": "refused"' in o) or ("RF-" in o) or ("Traceback" in o):
                        missed_failures.append({"kind": "other_exec", "file": f.name, "family": rec["family"] if rec else "?",
                                                "cmd": inp[:180], "out": o[:300]})
    out["friction_audit"] = {
        "total_sessions": len(per),
        "mapped_sessions": mapped_count,
        "unmapped_sessions": unmapped_count,
        "unmapped_details": unmapped_details,
        "fired_combos": {str(k): v for k, v in combos.most_common()},
        "exact_disjoint_causes": {str(k): v for k, v in disjoint_causes.most_common()},
        "any_of_3_bugs_count": sum(v for k, v in disjoint_causes.items() if set(k) & {"lambda_bug", "pack_cli_bug", "bom_bug"}),
        "only_of_3_bugs_count": sum(v for k, v in disjoint_causes.items() if set(k) <= {"lambda_bug", "pack_cli_bug", "bom_bug"}),
        "missed_failures": missed_failures[:15],
        "missed_failures_total": len(missed_failures),
    }
    return out


def run_a_mass_stop_check(env):
    """Test whether MSL MassWithStopAndFriction actually instantiates ExternalCombiTable1D / external C."""
    d = WORK / "A_mass_stop_check"
    d.mkdir(parents=True, exist_ok=True)
    mo = d / "TestMSF.mo"
    mo.write_text("""model TestMSF
  Modelica.Mechanics.Translational.Components.MassWithStopAndFriction blk(
    m=1.0, F_Coulomb=2.0, F_Stribeck=0.0, F_prop=0.0, fexp=1.0, smax=10.0, smin=-10.0,
    s(start=0.0, fixed=true), v(start=1.0, fixed=true));
  Modelica.Mechanics.Translational.Sources.ConstantForce drv(f_constant=5.0);
equation
  connect(drv.flange, blk.flange_a);
end TestMSF;
""", encoding="utf-8")
    s = msl_preamble(env.msl_dir)
    s += f'loadFile({json.dumps(mo.as_posix())}, uses=false);\n'
    s += 'writeFile("flat.mo", instantiateModel(TestMSF));\nprint(getErrorString());\n'
    proc, _ = run_mos(env, s, d, timeout=120)
    flat = (d / "flat.mo").read_text(encoding="utf-8") if (d / "flat.mo").is_file() else ""
    ext_hits = re.findall(r'\bexternal\s+"[^"]*"', flat)
    tbl_hits = re.findall(r'ExternalCombiTable\w*', flat)
    return {"flat_len": len(flat), "external_hits": ext_hits, "table_hits": tbl_hits}


def main():
    env = prepare_omc_env()
    reg = load_registry()
    WORK.mkdir(parents=True, exist_ok=True)
    report = {}
    report["section_b"] = run_b_probes(env, reg)
    print("DONE B", flush=True)
    report["section_e"] = run_e_checks(reg)
    print("DONE E", flush=True)
    report["section_a_msf"] = run_a_mass_stop_check(env)
    print("DONE A", flush=True)
    (OUT / "xreview_probe_report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(json.dumps(report, indent=1, default=str)[:8000])


if __name__ == "__main__":
    main()
