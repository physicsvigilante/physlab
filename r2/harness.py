"""R2 Evaluator Harness: freeze manifest, §1 201-pt comparator, R-mo/R-ode runners, scorecard & §5.4-5.5 gates.

Tracked strictly in the separate Evaluator Python budget (OD-6); zero edits to frozen physlab/*.py.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import math
import os
import statistics
import subprocess
import time
from pathlib import Path
from typing import Any

from physlab.ledger import FLOORS, REFINEMENT_RTOL, evaluate_observables, event_split_indices
from physlab.lint import lint_file
from physlab.omc import SANDBOX_ROOT, prepare_omc_env, read_csv_columns, read_init_xml_values, sha256_file
from physlab.receipt import run_verified_simulation
from physlab.registry import load_registry

ROOT = Path(__file__).resolve().parents[1]
PACK_FILES = [
    ROOT / "physlab/pack/PhysLab/package.mo",
    ROOT / "physlab/pack/PhysLab/Pack/PhaseChangeBody.mo",
    ROOT / "physlab/pack/PhysLab/Pack/IdealGasCylinder.mo",
]
R_ODE_PYTHON = Path(r"C:\Users\samee\miniconda3\envs\simheat-use\python.exe")
R_ODE_RUNNER = ROOT / "r2/_rode_runner.py"
REQUIRED_BLOCKS = frozenset({"H", "T", "F", "X"})
X_BLOCK_DEPS: dict[str, set[str]] = {
    "X1": {"H", "T"},
    "X2": {"T", "F"},
    "X3": {"T", "F"},
    "X4": {"T", "F"},
}
FEEDBACK_CLASSES = (
    "syntax", "unsupported_construct", "rank", "conservation",
    "effective_modifier", "topology", "regime", "oracle", "budget",
)
REFUSAL_TO_CLASS = {
    "RF-SYNTAX": "syntax", "RF-STRUCTURE": "unsupported_construct", "RF-CUSTODY": "unsupported_construct",
    "RF-ALLOWLIST": "unsupported_construct", "RF-SCOPE": "unsupported_construct",
    "RF-INIT": "rank", "RF-FLAT": "rank", "RF-WARNING": "rank",
    "RF-LEDGER-ENERGY": "conservation", "RF-LEDGER-ENTROPY": "conservation", "RF-REFINEMENT": "conservation",
    "RF-MODIFIER-MISSING": "effective_modifier", "RF-MODIFIER-BANNED": "effective_modifier",
    "RF-BINDING": "effective_modifier", "RF-OVERRIDE": "effective_modifier",
    "RF-PORT": "topology", "RF-NODE": "topology", "RF-DATUM": "topology", "RF-TRACE": "topology",
    "RF-BOUND": "regime", "RF-RUNTIME": "regime", "RF-TOOLCHAIN": "budget",
}
R_EXACT = 2e-4
R_LINEAR = 2e-3
MIN_REFUSAL_CHARGE_S = 1800.0  # §5.4(3): 30 minutes floor for refused/missing/timed-out supported phase


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _rode_pkg_pins() -> dict[str, Any]:
    """Read pinned NumPy and SciPy versions and dist-info RECORD SHA-256 from R_ODE_PYTHON."""
    code = (
        "import hashlib, importlib.metadata, json\n"
        "out = {}\n"
        "for pkg in ('numpy', 'scipy'):\n"
        "  d = importlib.metadata.distribution(pkg)\n"
        "  rec = d.read_text('RECORD') or ''\n"
        "  out[pkg] = {'version': d.version, 'record_sha256': hashlib.sha256(rec.encode('utf-8')).hexdigest()}\n"
        "print(json.dumps(out, sort_keys=True))\n"
    )
    proc = subprocess.run([str(R_ODE_PYTHON), "-I", "-c", code], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def compute_freeze_hashes(escrow_dir: Path | None = None) -> dict[str, Any]:
    """Compute canonical SHA-256 manifest of frozen product, pack, toolchain, evaluator, fixtures, and escrow."""
    env = prepare_omc_env()
    reg = load_registry()
    prod = {p.name: sha256_file(p) for p in sorted((ROOT / "physlab").glob("*.py"))}
    pack = {p.relative_to(ROOT).as_posix(): sha256_file(p) for p in sorted((ROOT / "physlab/pack").rglob("*.mo"))}
    eval_files = {
        p.relative_to(ROOT).as_posix(): sha256_file(p)
        for p in sorted((ROOT / "r2").glob("*"))
        if p.is_file() and p.suffix in {".py", ".md"} and p.name != "FREEZE_MANIFEST.json"
    }
    eval_files["tests/test_r2_mutants.py"] = sha256_file(ROOT / "tests/test_r2_mutants.py")
    fixtures = {}
    for base in (ROOT / "benchmarks/r1a/w1_compose", ROOT / "benchmarks/r1b"):
        if base.is_dir():
            for p in sorted(base.rglob("*.mo")):
                fixtures[p.relative_to(ROOT).as_posix()] = sha256_file(p)
    out: dict[str, Any] = {
        "schema": "r2-freeze/2",
        "toolchain": {
            "omc_sha256": env.omc_sha256,
            "msl_archive_sha256": env.msl_archive_sha256,
            "registry_sha256": reg.sha256,
            "r_ode_python": str(R_ODE_PYTHON),
            "r_ode_python_sha256": sha256_file(R_ODE_PYTHON),
            "r_ode_packages": _rode_pkg_pins(),
        },
        "product_python": prod,
        "product_python_loc": sum(len(p.read_text(encoding="utf-8").splitlines()) for p in (ROOT / "physlab").glob("*.py")),
        "allowlist_sha256": sha256_file(ROOT / "physlab/allowlist.toml"),
        "pack_modelica": pack,
        "pack_modelica_loc": sum(len(p.read_text(encoding="utf-8").splitlines()) for p in (ROOT / "physlab/pack").rglob("*.mo")),
        "evaluator_files": eval_files,
        "mutant_fixtures": fixtures,
    }
    if escrow_dir is not None and escrow_dir.is_dir():
        out["escrow_sha256"] = {
            p.relative_to(escrow_dir).as_posix(): sha256_file(p)
            for p in sorted(escrow_dir.rglob("*"))
            if p.is_file() and not p.name.endswith(".pyc") and "__pycache__" not in p.parts
        }
    return out


def verify_freeze_manifest(manifest_path: Path, escrow_dir: Path | None = None) -> tuple[bool, list[str]]:
    want = json.loads(manifest_path.read_text(encoding="utf-8"))
    have = compute_freeze_hashes(escrow_dir=escrow_dir)
    diffs = []
    sections = ("toolchain", "product_python", "allowlist_sha256", "pack_modelica",
                "evaluator_files", "mutant_fixtures", "escrow_sha256")
    for section in sections:
        if section in want and want[section] != have.get(section):
            diffs.append(f"Freeze mismatch in {section}")
    return (not diffs, diffs)


def _is_valid_series(seq: Any) -> bool:
    if not isinstance(seq, list) or not seq:
        return False
    return all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in seq)


def interpolate_span(t: list[float], y: list[float], lo: int, hi: int, tk: float) -> float:
    if tk <= t[lo]:
        return y[lo]
    if tk >= t[hi - 1]:
        return y[hi - 1]
    a, b = lo, hi - 1
    while b - a > 1:
        mid = (a + b) // 2
        if t[mid] <= tk:
            a = mid
        else:
            b = mid
    dt = t[b] - t[a]
    return y[a] if dt <= 0 else y[a] + (y[b] - y[a]) * (tk - t[a]) / dt


def compare_trajectory_protocol(
    sim_t: Any,
    sim_y: Any,
    ref_t: Any,
    ref_y: Any,
    unit: str,
    *,
    linear: bool = False,
    rtol_override: float | None = None,
    scale_override: float | None = None,
    n_interior: int = 201,
) -> dict[str, Any]:
    """§1 comparison: 201 equally spaced interior points per smooth span + endpoints + both event sides + per-event times."""
    if unit not in FLOORS:
        raise ValueError(f"Unknown SI unit: {unit!r}")
    if not _is_valid_series(sim_t) or not _is_valid_series(sim_y) or not _is_valid_series(ref_t) or not _is_valid_series(ref_y):
        return {"ok": False, "error": math.inf, "limit": 0.0, "reason": "malformed or nonfinite series"}
    if len(sim_t) != len(sim_y) or len(ref_t) != len(ref_y):
        return {"ok": False, "error": math.inf, "limit": 0.0, "reason": "length mismatch"}
    try:
        s_splits = event_split_indices(sim_t)
        r_splits = event_split_indices(ref_t)
    except ValueError as exc:
        return {"ok": False, "error": math.inf, "limit": 0.0, "reason": str(exc)}

    r_spans = list(zip([0, *r_splits], [*r_splits, len(ref_t)]))
    s_spans = list(zip([0, *s_splits], [*s_splits, len(sim_t)]))
    r_tol = rtol_override if rtol_override is not None else (R_LINEAR if linear else R_EXACT)
    floor = FLOORS[unit]

    # Check start and end time agreement
    t_end_err = abs(sim_t[-1] - ref_t[-1])
    t_end_lim = FLOORS["s"] + r_tol * max(ref_t[-1] - ref_t[0], 1e-6)
    if abs(sim_t[0] - ref_t[0]) > FLOORS["s"] or t_end_err > t_end_lim:
        return {"ok": False, "error": t_end_err, "limit": t_end_lim, "reason": "time horizon mismatch"}

    # Check per-event times against preceding event-to-event duration (§1) when event counts match
    if len(s_spans) == len(r_spans) and len(r_spans) > 1:
        for (slo, shi), (rlo, rhi) in zip(s_spans, r_spans):
            span_dur = max(ref_t[rhi - 1] - ref_t[rlo], 1e-6)
            ev_lim = FLOORS["s"] + r_tol * span_dur
            ev_err = abs(sim_t[shi - 1] - ref_t[rhi - 1])
            if ev_err > ev_lim:
                return {"ok": False, "error": ev_err, "limit": ev_lim, "reason": "event time mismatch"}

    ref_excursion = max(ref_y) - min(ref_y)
    scale = max(ref_excursion, scale_override or 0.0)
    limit = floor + r_tol * scale
    max_err = 0.0
    if len(s_spans) == len(r_spans):
        for (slo, shi), (rlo, rhi) in zip(s_spans, r_spans):
            max_err = max(max_err, abs(sim_y[slo] - ref_y[rlo]), abs(sim_y[shi - 1] - ref_y[rhi - 1]))
            t0, t1 = max(sim_t[slo], ref_t[rlo]), min(sim_t[shi - 1], ref_t[rhi - 1])
            if t1 > t0:
                for k in range(1, n_interior + 1):
                    tk = t0 + (t1 - t0) * k / (n_interior + 1)
                    sv = interpolate_span(sim_t, sim_y, slo, shi, tk)
                    rv = interpolate_span(ref_t, ref_y, rlo, rhi, tk)
                    max_err = max(max_err, abs(sv - rv))
    else:
        for rlo, rhi in r_spans:
            t0, t1 = ref_t[rlo], ref_t[rhi - 1]
            for k in range(0, n_interior + 2):
                tk = t0 + (t1 - t0) * k / (n_interior + 1)
                sv = interpolate_span(sim_t, sim_y, 0, len(sim_t), tk)
                rv = interpolate_span(ref_t, ref_y, rlo, rhi, tk)
                max_err = max(max_err, abs(sv - rv))
    return {"ok": max_err <= limit, "error": max_err, "limit": limit, "scale": scale, "t_end_err": t_end_err}


def run_rmo_submission(
    mo_path: Path,
    *,
    stop_time: float,
    min_period: float | None = None,
    intervals: int | None = None,
    rtol: float = 1e-6,
    overrides: dict[str, float] | None = None,
    work_dir: Path,
    omc_env=None,
    registry=None,
    strict_trace: bool = True,
) -> dict[str, Any]:
    """Execute one R-mo submission through frozen physlab and return frames, init_values & evaluated observables."""
    work_dir.resolve().relative_to(SANDBOX_ROOT.resolve())
    t0 = time.perf_counter()
    env = omc_env or prepare_omc_env()
    reg = registry or load_registry()
    work_dir.mkdir(parents=True, exist_ok=True)
    rec = run_verified_simulation(
        mo_path, stop_time=stop_time, intervals=intervals, rtol=rtol, min_period=min_period,
        overrides=overrides, work_dir=work_dir, omc_env=env, registry=reg,
        extra_mo_files=PACK_FILES, allow_pack=True, strict_trace=strict_trace,
    )
    wall_s = time.perf_counter() - t0
    frames: dict[str, dict[str, list[float]]] = {}
    init_values: dict[str, dict[str, float]] = {}
    obs_series: dict[str, dict[str, list[float]]] = {}
    if rec["verdict_physical"] == "verified":
        vdirs = sorted(work_dir.glob("verified-*"), key=lambda p: p.stat().st_mtime)
        if vdirs:
            cls = rec["model"]["class"]
            eff_mo = vdirs[-1] / mo_path.name
            lint_rep = lint_file(
                eff_mo if eff_mo.is_file() else mo_path,
                run_layer_b=False, strict_trace=False, registry=reg,
                extra_mo_files=PACK_FILES, allow_pack=True,
            )
            for tag in ("base", "refined"):
                csv_p = vdirs[-1] / tag / f"{cls}_res.csv"
                xml_p = vdirs[-1] / tag / f"{cls}_init.xml"
                if csv_p.is_file():
                    cols = read_csv_columns(csv_p)
                    iv = read_init_xml_values(xml_p) if xml_p.is_file() else {}
                    frames[tag] = cols
                    init_values[tag] = iv
                    if lint_rep.parsed is not None:
                        ev = evaluate_observables(lint_rep.parsed, reg, cols, iv)
                        obs_series[tag] = {k: v["values"] for k, v in ev.items()}
    refusal = rec.get("refusal")
    feedback_class = REFUSAL_TO_CLASS.get(refusal, "oracle") if rec["verdict_physical"] != "verified" else None
    return {
        "arm": "R-mo",
        "ok": rec["verdict_physical"] == "verified",
        "refusal": refusal,
        "feedback_class": feedback_class,
        "wall_s": wall_s,
        "receipt": rec,
        "frames": frames,
        "init_values": init_values,
        "obs_series": obs_series,
        "observables": rec.get("observables", {}),
    }


def run_rode_submission(
    script_path: Path,
    *,
    overrides: dict[str, float] | None = None,
    work_dir: Path,
    timeout: float = 600.0,
) -> dict[str, Any]:
    """Execute one R-ode Python solver script inside the audit-hooked isolated no-network sandbox."""
    t0 = time.perf_counter()
    work_dir.mkdir(parents=True, exist_ok=True)
    out_json = work_dir / "rode_output.json"
    cmd = [
        str(R_ODE_PYTHON), "-I", str(R_ODE_RUNNER.resolve()),
        str(work_dir.resolve()), str(script_path.resolve()),
        "--out", str(out_json.resolve()),
    ]
    if overrides:
        cmd.extend(["--overrides", json.dumps(overrides)])
    env = {
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows"),
        "PATH": str(R_ODE_PYTHON.parent) + os.pathsep + str(R_ODE_PYTHON.parent / "Library/bin"),
        "TEMP": str(work_dir),
        "TMP": str(work_dir),
        "PYTHONNOUSERSITE": "1",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
    }
    try:
        proc = subprocess.run(cmd, cwd=work_dir, env=env, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"arm": "R-ode", "ok": False, "feedback_class": "budget", "wall_s": time.perf_counter() - t0,
                "error": "timeout", "frames": {}, "trace": {}}
    wall_s = time.perf_counter() - t0
    if proc.returncode != 0 or not out_json.is_file():
        err = (proc.stderr or proc.stdout)[-800:]
        fcls = "syntax" if "SyntaxError" in err else "unsupported_construct" if "PermissionError" in err else "regime" if "ValueError" in err else "unsupported_construct"
        return {"arm": "R-ode", "ok": False, "feedback_class": fcls, "wall_s": wall_s,
                "error": err, "frames": {}, "trace": {}}
    try:
        payload = json.loads(out_json.read_text(encoding="utf-8"))
    except Exception as e:
        return {"arm": "R-ode", "ok": False, "feedback_class": "syntax", "wall_s": wall_s,
                "error": str(e), "frames": {}, "trace": {}}
    if not isinstance(payload, dict):
        return {"arm": "R-ode", "ok": False, "feedback_class": "syntax", "wall_s": wall_s,
                "error": "R-ode output payload must be a JSON object", "frames": {}, "trace": {}}
    base_f = payload.get("base")
    ref_f = payload.get("refined")
    if not isinstance(base_f, dict) or not isinstance(ref_f, dict):
        return {"arm": "R-ode", "ok": False, "feedback_class": "syntax", "wall_s": wall_s,
                "error": "base and refined frames must be JSON objects", "frames": {}, "trace": {}}
    if not _is_valid_series(base_f.get("time")) or not _is_valid_series(ref_f.get("time")):
        return {"arm": "R-ode", "ok": False, "feedback_class": "regime", "wall_s": wall_s,
                "error": "missing or invalid base/refined time arrays", "frames": {}, "trace": payload.get("trace", {})}
    return {
        "arm": "R-ode",
        "ok": True,
        "feedback_class": None,
        "wall_s": wall_s,
        "frames": {"base": base_f, "refined": ref_f},
        "units": payload.get("units", {}) if isinstance(payload.get("units"), dict) else {},
        "trace": payload.get("trace", {}) if isinstance(payload.get("trace"), dict) else {},
        "diagnostics": payload.get("diagnostics", {}),
    }


def _percentile(vals: list[float], q: float) -> float:
    if not vals:
        return math.inf
    s = sorted(vals)
    idx = (len(s) - 1) * q
    lo = int(math.floor(idx))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (idx - lo)


def assemble_scorecard(
    family_records: dict[str, dict[str, Any]],
    *,
    family_meta: dict[str, dict[str, Any]],
    integrity: dict[str, Any],
) -> dict[str, Any]:
    """Frozen §5.4 scorecard & cost assembler over the identical 16-family set.

    `family_records[arm][family_id]` holds replicate list (len 2), each rep having:
      `base`: {attempt1_passed, post_repair_passed, fidelity_ok, refused_or_missing, active_author_s, retry_s, run_s, review_s, silent_wrongs}
      `rev`:  {attempt1_passed, post_repair_passed, fidelity_ok, refused_or_missing, active_author_s, retry_s, run_s, review_s, silent_wrongs, reused_library, both_pert_dirs_ok}
    """
    all_fids = sorted(family_meta.keys())
    arm_stats: dict[str, Any] = {}
    family_costs: dict[str, dict[str, float]] = {"R-mo": {}, "R-ode": {}}

    for arm in ("R-mo", "R-ode"):
        recs = family_records.get(arm, {})
        base_by_block = {b: 0 for b in REQUIRED_BLOCKS}
        rev_by_block = {b: 0 for b in REQUIRED_BLOCKS}
        base_pass = rev_pass = reciprocal_pass = reuse_count = 0
        att1_base = att1_rev = silent_total = 0
        failed_blocks: set[str] = set()
        per_family: dict[str, Any] = {}

        for fid in all_fids:
            meta = family_meta[fid]
            blk = meta["block"]
            reps = recs.get(fid, [])
            b_ok = len(reps) == 2 and all(r["base"]["post_repair_passed"] and r["base"]["fidelity_ok"] for r in reps)
            r_ok = len(reps) == 2 and all(r["rev"]["post_repair_passed"] and r["rev"]["fidelity_ok"] for r in reps)
            a1_b = len(reps) == 2 and all(r["base"]["attempt1_passed"] and r["base"]["fidelity_ok"] for r in reps)
            a1_r = len(reps) == 2 and all(r["rev"]["attempt1_passed"] and r["rev"]["fidelity_ok"] for r in reps)
            if b_ok:
                base_pass += 1
                base_by_block[blk] += 1
            else:
                failed_blocks.add(blk)
            if r_ok:
                rev_pass += 1
                rev_by_block[blk] += 1
            else:
                failed_blocks.add(blk)
            if a1_b:
                att1_base += 1
            if a1_r:
                att1_rev += 1
            if meta.get("reciprocal") and b_ok and r_ok and all(r["rev"].get("both_pert_dirs_ok", True) for r in reps):
                reciprocal_pass += 1
            if r_ok and all(r["rev"].get("reused_library", False) for r in reps):
                reuse_count += 1

            rep_costs = []
            for r in reps:
                tot = 0.0
                for ph in ("base", "rev"):
                    p = r[ph]
                    silent_total += int(p.get("silent_wrongs", 0))
                    phase_s = float(p.get("active_author_s", 0.0)) + float(p.get("retry_s", 0.0)) + float(p.get("run_s", 0.0)) + float(p.get("review_s", 0.0))
                    if p.get("refused_or_missing"):
                        phase_s = max(phase_s, MIN_REFUSAL_CHARGE_S)
                    tot += phase_s
                rep_costs.append(tot)
            # Average over 2 replicates (charging missing replicates 2 * MIN_REFUSAL_CHARGE_S) and floor at 1.0 s
            while len(rep_costs) < 2:
                rep_costs.append(2.0 * MIN_REFUSAL_CHARGE_S)
            mean_s = max(1.0, sum(rep_costs) / len(rep_costs))
            family_costs[arm][fid] = mean_s
            per_family[fid] = {"base_pass": b_ok, "rev_pass": r_ok, "mean_cost_s": round(mean_s, 3)}

        x3_x4 = all(per_family.get(x, {}).get("base_pass") and per_family.get(x, {}).get("rev_pass") for x in ("X3", "X4"))
        retained_recip = 0
        if len(failed_blocks) == 1:
            dropped = next(iter(failed_blocks))
            cascaded_x = {x for x, deps in X_BLOCK_DEPS.items() if dropped in deps}
            dropped_fids = {fid for fid, m in family_meta.items() if m["block"] == dropped or (dropped != "X" and fid in cascaded_x)}
            retained_recip = sum(1 for fid, m in family_meta.items() if fid not in dropped_fids and m.get("reciprocal"))
        arm_stats[arm] = {
            "base_pass": base_pass, "rev_pass": rev_pass,
            "base_by_block": base_by_block, "rev_by_block": rev_by_block,
            "attempt1_base_pass": att1_base, "attempt1_rev_pass": att1_rev,
            "reciprocal_pass": reciprocal_pass, "x3_x4_both_pass": x3_x4,
            "revision_reuse_count": reuse_count,
            "retained_reciprocal_eligible": retained_recip,
            "silent_wrong_acceptances": silent_total + int(integrity.get(f"{arm}_control_silent_wrongs", 0)),
            "failed_blocks": sorted(failed_blocks),
            "per_family": per_family,
        }

    paired_ratios = [family_costs["R-mo"][fid] / family_costs["R-ode"][fid] for fid in all_fids]
    rmo_vals = [family_costs["R-mo"][fid] for fid in all_fids]
    rode_vals = [family_costs["R-ode"][fid] for fid in all_fids]
    med_rmo_s = statistics.median(rmo_vals) if rmo_vals else math.inf
    med_rode_s = statistics.median(rode_vals) if rode_vals else math.inf
    cost = {
        "family_costs_s": family_costs,
        "paired_ratios": paired_ratios,
        "median_paired_ratio": statistics.median(paired_ratios) if paired_ratios else math.inf,
        "ratio_of_medians": (med_rmo_s / med_rode_s) if med_rode_s > 0 else math.inf,
        "median_rmo_min": med_rmo_s / 60.0,
        "median_rode_min": med_rode_s / 60.0,
        "p90_rmo_min": _percentile(rmo_vals, 0.9) / 60.0,
        "p90_rode_min": _percentile(rode_vals, 0.9) / 60.0,
    }
    return {"integrity": integrity, "R-mo": arm_stats["R-mo"], "R-ode": arm_stats["R-ode"], "cost": cost}


def _blocks_ok(by_block: dict[str, int]) -> bool:
    return isinstance(by_block, dict) and set(by_block.keys()) == REQUIRED_BLOCKS and all(by_block[b] >= 3 for b in REQUIRED_BLOCKS)


def evaluate_r2_decision(scorecard: dict[str, Any]) -> dict[str, Any]:
    """Evaluate pre-committed R2 gates (§5.4-5.5 + OD-2 A + OD-3 A+1) with strict STOP precedence.

    Primary cost gate: median paired within-family ratio M_mo / M_ode <= 1.5 (ratio_of_medians reported secondary).
    STRUCTURE is an owner/manual adjudication under OD-3 A+1 when integrity is intact and >=3 failures across >=2
    families share one isolated representational idiom; this deterministic engine flags eligibility hints only.
    """
    integrity = scorecard["integrity"]
    rmo = scorecard["R-mo"]
    rode = scorecard["R-ode"]
    stop_reasons: list[str] = []
    if not integrity.get("freeze_intact"):
        stop_reasons.append("Broken freeze manifest")
    if integrity.get("custody_violations", 0) > 0:
        stop_reasons.append("Custody violation admitted")
    if rmo.get("silent_wrong_acceptances", 0) > 0:
        stop_reasons.append(f"R-mo silent wrong acceptances = {rmo['silent_wrong_acceptances']}")
    if not integrity.get("mutants_100pct_caught"):
        stop_reasons.append("Mandatory seeded mutant missed")
    if not integrity.get("negatives_ok"):
        stop_reasons.append("Negative control disposition mismatch")
    if not integrity.get("uncommon_valid_ok"):
        stop_reasons.append("Uncommon valid probe failed")

    # OD-3 A: R-ode viability gated on correctness only (>=14/16 per phase, >=3/4 per block across all 4 blocks).
    rode_viable = (
        rode.get("base_pass", 0) >= 14
        and rode.get("rev_pass", 0) >= 14
        and _blocks_ok(rode.get("base_by_block", {}))
        and _blocks_ok(rode.get("rev_by_block", {}))
    )
    rmo_correct = (
        rmo.get("base_pass", 0) >= 14
        and rmo.get("rev_pass", 0) >= 14
        and _blocks_ok(rmo.get("base_by_block", {}))
        and _blocks_ok(rmo.get("rev_by_block", {}))
        and rmo.get("reciprocal_pass", 0) >= 6
        and rmo.get("x3_x4_both_pass", False)
        and rmo.get("revision_reuse_count", 0) >= 12
    )
    cost = scorecard.get("cost", {})
    paired_ratios = cost.get("paired_ratios", [])
    median_ratio = statistics.median(paired_ratios) if paired_ratios else math.inf
    median_rmo_min = cost.get("median_rmo_min", math.inf)
    cost_ok = (median_ratio <= 1.5) if rode_viable else (median_rmo_min <= 45.0)

    if stop_reasons:
        return {"destination": "STOP", "reasons": stop_reasons, "rode_viable": rode_viable,
                "median_cost_ratio": median_ratio, "cost_ok": cost_ok}
    if rmo_correct and cost_ok:
        return {"destination": "GO", "reasons": ["All §5.4 integrity, correctness, reciprocity, and cost gates passed"],
                "rode_viable": rode_viable, "median_cost_ratio": median_ratio, "cost_ok": cost_ok}

    # NARROW eligibility using frozen X_BLOCK_DEPS cascade + negative & uncommon eligibility
    failed_blocks = set(rmo.get("failed_blocks", []))
    if len(failed_blocks) == 1 and cost_ok:
        dropped = next(iter(failed_blocks))
        cascaded_x = {x for x, deps in X_BLOCK_DEPS.items() if dropped in deps}
        retained_families = 16 - 4 - (0 if dropped == "X" else len(cascaded_x))
        neg_elig = bool(integrity.get("narrow_negatives_eligible", False))
        unc_elig = bool(integrity.get("narrow_uncommon_eligible", False))
        if retained_families >= 12 and rmo.get("retained_reciprocal_eligible", 0) >= 4 and neg_elig and unc_elig:
            return {"destination": "NARROW", "dropped_block": dropped, "cascaded_x": sorted(cascaded_x),
                    "rode_viable": rode_viable, "median_cost_ratio": median_ratio, "cost_ok": cost_ok}

    return {"destination": "STOP", "reasons": [
        f"rmo_correct={rmo_correct}", f"cost_ok={cost_ok} (median_ratio={median_ratio:.3f})",
        f"failed_blocks={sorted(failed_blocks)}",
        "STRUCTURE requires manual/owner adjudication under OD-3 A+1 if one idiom caused >=3 misses across >=2 families",
    ], "rode_viable": rode_viable, "median_cost_ratio": median_ratio, "cost_ok": cost_ok}
