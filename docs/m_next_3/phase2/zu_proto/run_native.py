"""Build and run native OMC controls. Run with --repo pointing to frozen PhysLab."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from tempfile import mkdtemp
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

PROTO = Path(__file__).resolve().parent
I2_POINT = "0.53103660439402522"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def build(env, preamble, run_mos, root, model, sources):
    folder = root / "build" / model
    script = preamble(env.msl_dir)
    script += 'print(getVersion() + "\\n");\n'
    for source in sources:
        script += (
            f'if not loadFile({json.dumps(source.as_posix())}, uses=false) then '
            'print(getErrorString()); exit(1); end if;\n'
        )
    script += (
        f'buildModel({model}, startTime=0, stopTime=1, numberOfIntervals=500, '
        'tolerance=1e-6, method="dassl", outputFormat="csv");\n'
        'print(getErrorString());\n'
    )
    result, _ = run_mos(env, script, folder)
    log = result.stdout + "\n" + result.stderr
    (folder / "build.log").write_text(log, encoding="utf-8")
    if result.returncode or "Error:" in log or not (folder / f"{model}.exe").is_file():
        raise RuntimeError(f"Build failed, see {folder / 'build.log'}")
    return folder


def run(env, root, build_dir, name, start, stop, count, rtol, overrides, events=False):
    model = build_dir.name
    folder = root / name
    folder.mkdir()
    xml_file = folder / f"{model}_init.xml"
    xml = ET.parse(build_dir / xml_file.name)
    experiment = xml.getroot().find("DefaultExperiment")
    dt = (stop - start) / count
    for key, value in {"startTime": start, "stopTime": stop, "stepSize": dt, "tolerance": rtol}.items():
        experiment.set(key, f"{value:.15g}")
    xml.write(xml_file, encoding="utf-8", xml_declaration=True)
    out = folder / "trajectory.csv"
    cmd = [str(build_dir / f"{model}.exe"), f"-f={xml_file}", "-emit_protected",
           f"-r={out}", f"-maxStepSize={dt!r}"]
    if overrides:
        cmd.append("-override=" + ",".join(f"{k}={v}" for k, v in overrides.items()))
    if events:
        cmd.append("-lv=LOG_EVENTS,LOG_EVENTS_V")
    result = subprocess.run(cmd, env=env.env, cwd=build_dir, capture_output=True, text=True, timeout=90)
    log = result.stdout + "\n" + result.stderr
    (folder / "native.log").write_text(log, encoding="utf-8")
    record = dict(case=name, model=model, start=start, stop=stop, intervals=count,
                  rtol=rtol, max_step=dt, overrides=overrides, command=cmd,
                  returncode=result.returncode, successful="simulation finished successfully" in log,
                  assertions=log.count("LOG_ASSERT"), trajectory_sha256=digest(out) if out.is_file() else None,
                  native_log_sha256=digest(folder / "native.log"))
    write_json(folder / "run.json", record)
    return record


def pcm_rows(root, name):
    rows = read_rows(root / name / "trajectory.csv")
    keys = ("time", "pcm.H", "pcm.f_liq", "pcm.T", "rod.s", "rod.v")
    event_rows = []
    # Preserve row order and raw decimal strings to distinguish the two event sides.
    for before, after in zip(rows, rows[1:]):
        if before["time"] == after["time"] and abs(float(after["time"]) - 20) < 0.01:
            event_rows.append([{key: row[key] for key in keys} for row in (before, after)])
    return dict(event_pairs=event_rows, samples=len(rows),
                final={key: rows[-1][key] for key in keys},
                max_liquid_fraction=max(float(row["pcm.f_liq"]) for row in rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--cooled-rails", type=Path, default=Path(r"C:\z\P2\i2\CooledRails.mo"))
    ap.add_argument("--track", choices=("all", "i2", "accounting"), default="all")
    args = ap.parse_args()
    repo = args.repo.resolve()
    sys.path.insert(0, str(repo))
    from physlab.omc import PACK_PACKAGE_MO, msl_preamble, prepare_omc_env, run_mos

    scratch = repo / ".physlab_tmp" / "zu"
    scratch.mkdir(parents=True, exist_ok=True)
    root = Path(mkdtemp(prefix="native-", dir=scratch))
    print(root, flush=True)
    env = prepare_omc_env(sandbox_root=scratch.parent)
    pack = [PACK_PACKAGE_MO, args.cooled_rails.resolve()]
    models = {}
    cases = []
    if args.track in ("all", "i2"):
        models.update(CooledRails=pack, I2Restart=[*pack, PROTO / "I2Restart.mo"],
                      ExcursionControl=[PROTO / "ExcursionControl.mo"])
        cases += [
            ("CooledRails", name, 0, stop, count, rtol, {"incline_sine": value}, True)
            for name, stop, count, rtol, value in [
                ("exact_base", 20, 1001, 1e-8, I2_POINT),
                ("exact_refined", 20, 10000, 1e-9, I2_POINT),
                ("short", 19.99, 10000, 1e-9, I2_POINT),
                ("past", 20.03125, 10000, 1e-9, I2_POINT),
                ("long", 25, 10000, 1e-9, I2_POINT),
                ("long_same_grid", 25, 12500, 1e-9, I2_POINT),
                ("lower_neighbor", 20, 10000, 1e-9, "0.53103660192111912"),
                ("upper_neighbor", 20, 10000, 1e-9, "0.53103720108081187"),
                ("tiny_upper_neighbor", 20, 10000, 1e-9, "0.53103660439412581"),
            ]
        ]
        cases += [
            ("CooledRails", "invalid_pcm", 0, 20, 10000, 1e-9,
             {"incline_sine": I2_POINT, "L_f": "-120000"}, True),
            ("ExcursionControl", "genuine_safe", 0, 20, 1000, 1e-9, {"gain": "0.98"}),
            ("ExcursionControl", "genuine_excursion", 0, 20, 1000, 1e-9, {"gain": "1.02"}),
        ]
    if args.track in ("all", "accounting"):
        for model, name, stop, overrides in [
            ("GasPiston", "gas", 4, {}),
            ("ReversedMotor", "motor_reversed", 4, {"polarity": "-1"}),
            ("ReversedMotor", "motor_reference", 4, {"polarity": "1"}),
            ("ActuatorLoad", "actuator", 2, {}),
        ]:
            models[model] = [PROTO / f"{model}.mo"]
            cases.extend((model, f"{name}_{n}", 0, stop, n, 1e-9, overrides) for n in (1000, 4000))

    with ThreadPoolExecutor(max_workers=3) as pool:
        builds = {model: pool.submit(build, env, msl_preamble, run_mos, root, model, files)
                  for model, files in models.items()}
        jobs = [pool.submit(run, env, root, builds[model].result(), *settings)
                for model, *settings in cases]
        results = [job.result() for job in jobs]
    if args.track in ("all", "i2"):
        for label, source in [("pre", "short"), ("post", "past")]:
            row = read_rows(root / source / "trajectory.csv")[-1]
            start = float(row["time"])
            states = {key: row[col] for key, col in
                      [("H_restart", "pcm.H"), ("s_0", "rod.s"), ("v_0", "rod.v")]}
            results.append(run(env, root, builds["I2Restart"].result(), f"restart_{label}", start,
                               25, round((25 - start) / 0.002), 1e-9,
                               {"incline_sine": I2_POINT, **states}, True))
        for result in results:
            if result["model"] in ("CooledRails", "I2Restart") and result["successful"]:
                result.update(pcm_rows(root, result["case"]))

    write_json(root / "runs.json", dict(omc_sha256=env.omc_sha256,
               msl_archive_sha256=env.msl_archive_sha256,
               source_sha256={str(p): digest(p) for sources in models.values() for p in sources},
               runs=results))


if __name__ == "__main__":
    main()

