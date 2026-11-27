"""Isolated offline OpenModelica (omc.exe) runner for physlab.

Reuses the proven archive-staging and explicit-loadFile isolation pattern from
sim_fl@b07f4768eb without inheriting its engine architecture. Zero writes ever
escape `<repo>/.physlab_tmp/`.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_OMC = Path(r"C:\Users\samee\Documents\sim_therm\.tools\OpenModelica\bin\omc.exe")
PINNED_OMC_SHA256 = "461af7f3a8ea20252fa1659902206598739c49f5f5114617a6d8751173bf1da5"
PINNED_MSL_ARCHIVE = "7a4bf7de77a3986e8eb1e88cbb515d646f78f834.zip"
PINNED_MSL_ARCHIVE_SHA256 = "e1c9f6da69f089328917e6ec2b147f4dbf4730eec8683addfe727be40f6ba5e6"
PINNED_MSL_PACKAGE_SHA256 = "b9fe3f8b6259cf5715906b96b35523c7222259a2b86fff9394bc7703b6e39c8b"
PINNED_MSL_TREE_SHA256 = "e2710780c717181aaa14a8cef5427a88a21d56c12b2bee138eb1ffecd1644ab9"
REPO_ROOT = Path(__file__).resolve().parent.parent
SANDBOX_ROOT = REPO_ROOT / ".physlab_tmp"


@dataclass
class OmcEnv:
    omc: Path
    omc_sha256: str
    install_dir: Path
    msl_dir: Path
    msl_archive_sha256: str
    env: dict[str, str]


@dataclass
class SimResult:
    model: str
    ok: bool
    returncode: int
    wall_s: float
    equations: tuple[int, int] | None
    stdout: str
    stderr: str
    error_text: str
    csv_path: Path | None = None
    work_dir: Path | None = None
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare_omc_env(omc_path: Path = DEFAULT_OMC, sandbox_root: Path = SANDBOX_ROOT, verify_pin: bool = True) -> OmcEnv:
    """Prepare a strictly isolated, zero-network OpenModelica 1.27 + MSL 4.1.0 sandbox."""
    omc = Path(omc_path).resolve()
    if not omc.is_file():
        raise FileNotFoundError(f"Pinned omc.exe not found: {omc}")
    omc_hash = sha256_file(omc)
    if verify_pin and omc_hash != PINNED_OMC_SHA256:
        raise RuntimeError(f"OMC SHA-256 mismatch: {omc_hash} != {PINNED_OMC_SHA256}")
    install = omc.parent.parent
    archive = install / "share" / "omlibrary" / "cache" / PINNED_MSL_ARCHIVE
    if not archive.is_file():
        raise FileNotFoundError(f"Bundled MSL 4.1.0 archive not found: {archive}")
    archive_hash = sha256_file(archive)
    if verify_pin and archive_hash != PINNED_MSL_ARCHIVE_SHA256:
        raise RuntimeError(f"MSL archive SHA-256 mismatch: {archive_hash} != {PINNED_MSL_ARCHIVE_SHA256}")
    omc_base = sandbox_root.resolve() / "omc_env"
    home, roam, local, tmp, ccache = (omc_base / d for d in ("home", "roam", "local", "tmp", "ccache"))
    msl_dir = roam / ".openmodelica" / "libraries" / "MSL-4.1.0"
    folders = {
        "HOME": home, "USERPROFILE": home, "APPDATA": roam, "LOCALAPPDATA": local, "TEMP": tmp, "TMP": tmp,
        "TMPDIR": tmp, "XDG_CACHE_HOME": home / ".cache", "XDG_CONFIG_HOME": home / ".config",
        "XDG_DATA_HOME": home / ".local" / "share", "CCACHE_DIR": ccache,
    }
    for d in [msl_dir.parent, *folders.values()]:
        d.mkdir(parents=True, exist_ok=True)

    # Extract bundled MSL 4.1.0 offline once into physlab's own sandbox and verify extracted tree integrity.
    marker = msl_dir / ".complete"
    pkg_mo = msl_dir / "Modelica" / "package.mo"
    def _tree_sig() -> str:
        h = hashlib.sha256()
        for p in sorted(msl_dir.rglob("*.mo")):
            h.update(p.relative_to(msl_dir).as_posix().encode("utf-8"))
            h.update(p.read_bytes())
        return h.hexdigest()
    expected = marker.read_text(encoding="utf-8").splitlines() if marker.is_file() else []
    valid = (len(expected) == 2 and expected[0] == archive_hash and pkg_mo.is_file()
             and sha256_file(pkg_mo) == PINNED_MSL_PACKAGE_SHA256
             and _tree_sig() == (PINNED_MSL_TREE_SHA256 if verify_pin else expected[1]))
    if not valid:
        shutil.rmtree(msl_dir, ignore_errors=True)
        msl_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as zf:
            for item in zf.infolist():
                parts = Path(item.filename).parts[1:]
                if not parts or parts[0] not in {"Modelica", "ModelicaServices", "Complex.mo"}:
                    continue
                dest = msl_dir.joinpath(*parts).resolve()
                dest.relative_to(msl_dir.resolve())
                if item.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(zf.read(item))
        tree_hash = _tree_sig()
        if verify_pin and (not pkg_mo.is_file() or sha256_file(pkg_mo) != PINNED_MSL_PACKAGE_SHA256 or tree_hash != PINNED_MSL_TREE_SHA256):
            raise RuntimeError("Extracted MSL 4.1.0 integrity SHA-256 mismatch")
        marker.write_text(f"{archive_hash}\n{tree_hash}\n", encoding="utf-8")

    env = os.environ.copy()
    env.pop("OMDEV", None)
    for k, v in folders.items():
        env[k] = str(v)
    env.update(
        OPENMODELICAHOME=str(install),
        OPENMODELICALIBRARY=str(msl_dir),
        MODELICAPATH=str(msl_dir),
        MSYSTEM="UCRT64",
        MSYS2_PATH_TYPE="inherit",
    )
    env["PATH"] = (
        os.pathsep.join(str(p) for p in [install / "bin", install / "lib" / "omc", install / "tools" / "msys" / "ucrt64" / "bin"])
        + os.pathsep
        + env.get("PATH", "")
    )
    return OmcEnv(omc, omc_hash, install, msl_dir, archive_hash, env)


def msl_preamble(msl_dir: Path, unit_checking: bool = True) -> str:
    """Explicit offline MSL 4.1.0 loader with zero package-manager downloads."""
    lines: list[str] = []
    if unit_checking:
        lines.append('setCommandLineOptions("--unitChecking");')
    lines.extend([
        f"setModelicaPath({json.dumps(msl_dir.as_posix())});",
        f"loadFile({json.dumps((msl_dir / 'Complex.mo').as_posix())}, uses=false);",
        f"loadFile({json.dumps((msl_dir / 'ModelicaServices/package.mo').as_posix())}, uses=false);",
        f"loadFile({json.dumps((msl_dir / 'Modelica/package.mo').as_posix())}, uses=false);",
        'if getVersion(Modelica) <> "4.1.0" then print(getErrorString()); exit(1); end if;',
        "getErrorString();",
    ])
    return "\n".join(lines) + "\n"


def _parse_diagnostics(text: str) -> tuple[list[str], list[str]]:
    warnings, errors = [], []
    for line in text.splitlines():
        s = line.strip()
        if "Warning:" in s:
            warnings.append(s)
        elif "Error:" in s:
            errors.append(s)
    return warnings, errors


def run_mos(omc_env: OmcEnv, script_text: str, work_dir: Path, timeout: int = 180) -> tuple[subprocess.CompletedProcess[str], float]:
    work_dir.mkdir(parents=True, exist_ok=True)
    mos = work_dir / "run.mos"
    mos.write_text(script_text, encoding="utf-8")
    t0 = time.perf_counter()
    proc = subprocess.run([str(omc_env.omc), str(mos)], cwd=work_dir, env=omc_env.env, capture_output=True, text=True, timeout=timeout)
    return proc, time.perf_counter() - t0


def simulate_model(
    omc_env: OmcEnv, mo_files: list[Path], model_name: str, work_dir: Path, *,
    start_time: float = 0.0, stop_time: float = 10.0, number_of_intervals: int = 500, tolerance: float = 1e-8,
    method: str = "dassl", simflags: str = "", unit_checking: bool = True, timeout: int = 180,
) -> SimResult:
    """Check, compile, and simulate a Modelica model in an isolated directory."""
    work_dir.mkdir(parents=True, exist_ok=True)
    parts = [msl_preamble(omc_env.msl_dir, unit_checking=unit_checking)]
    for mf in mo_files:
        parts.append(f"if not loadFile({json.dumps(Path(mf).resolve().as_posix())}, uses=false) then print(getErrorString()); exit(1); end if;\n")
    parts.append(
        f'print("__CHECK__=" + checkModel({model_name}) + "\\n");\nprint("__CHECK_ERR__=" + getErrorString() + "\\n");\n'
        f'simulate({model_name}, startTime={start_time!r}, stopTime={stop_time!r}, numberOfIntervals={number_of_intervals}, '
        f'tolerance={tolerance!r}, method={json.dumps(method)}, outputFormat="csv", simflags={json.dumps(simflags)});\n'
        f'print("__SIM_ERR__=" + getErrorString() + "\\n");\n'
    )
    proc, wall = run_mos(omc_env, "".join(parts), work_dir, timeout=timeout)
    combined = proc.stdout + "\n" + proc.stderr
    bal = re.findall(r"has (\d+) equation\(s\) and (\d+) variable\(s\)", combined)
    eqs = (int(bal[-1][0]), int(bal[-1][1])) if bal else None
    warnings, errors = _parse_diagnostics(combined)
    csv_path = work_dir / f"{model_name}_res.csv"
    has_success = "The simulation finished successfully." in combined or "Simulation process exited with code 0" in combined
    ok = proc.returncode == 0 and csv_path.is_file() and has_success and not errors
    return SimResult(model_name, ok, proc.returncode, wall, eqs, proc.stdout, proc.stderr, "\n".join(errors + warnings),
                     csv_path if csv_path.is_file() else None, work_dir, warnings, errors)


def read_csv_columns(csv_path: Path) -> dict[str, list[float]]:
    """Read an OpenModelica CSV result into {signal_name: [floats]} using stdlib csv."""
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        headers = [h.strip().strip('"') for h in next(reader)]
        cols: dict[str, list[float]] = {h: [] for h in headers}
        for row in reader:
            if not row:
                continue
            for h, val in zip(headers, row):
                cols[h].append(float(val))
    return cols


def read_init_xml_values(xml_path: Path) -> dict[str, float]:
    """Read scalar start/parameter/folded values from OpenModelica *_init.xml."""
    out: dict[str, float] = {}
    root = ET.parse(xml_path).getroot()
    for sv in root.findall(".//ScalarVariable"):
        name = sv.attrib.get("name")
        real_el = sv.find("Real")
        if name and real_el is not None and "start" in real_el.attrib:
            try:
                out[name] = float(real_el.attrib["start"])
            except ValueError:
                pass
    return out
