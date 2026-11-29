"""Planned, manifest-bound cleanup of the gitignored sandbox `.physlab_tmp` (docs/m_next_2/PHYSLAB_TMP_CLEANUP_PROPOSAL.md).

    python scripts/tmp_cleanup.py plan [--tier-b NAME ...]   # read-only: writes the manifest and prints its SHA-256
    python scripts/tmp_cleanup.py restrict <manifest> <sha256> <before "YYYY-MM-DD HH:MM:SS"> [keep-path ...]
                                                             # strict subset: keeps older entries and named paths
    python scripts/tmp_cleanup.py apply <manifest> <sha256>  # deletes exactly the manifest paths (owner-approved),
                                                             # after zipping their small text evidence

`plan` never deletes. `apply` refuses unless the manifest bytes hash to the given SHA-256 (the one the owner
approved), every path is still inside the sandbox and outside the protected set, and nothing has been added under a
listed path since the plan was written (newest mtime must not be later than the plan). Tier P is never listed.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import shutil
import stat
import sys
import time
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SANDBOX = REPO / ".physlab_tmp"
OUT = SANDBOX / "cleanup"
# Tier P: never deleted, at any depth (protected R2 records, sandbox, evidence cited by tracked docs).
PROTECTED = ["r2_escrow", "r2_runs", "omc_env", "m_next_1", "post_r2", "lint", "r3a_electrical", "cache", "cleanup",
             "m_next_2/gate_a/replay_*.json", "m_next_2/gate_a/ledger_identity.json", "m_next_2/ledger_dump"]
# Tier A: regenerable scratch that no tracked file references.
TIER_A = ["r1b2-*", "qualification-*", "r1b1-*", "m_next_2/gate_a/work_*", "opus_r3a_probe", "opus_r3a_blind",
          "r3a_oracle_benchmarks", "m2_tests", "m2_closeout", "equations-*", "verified-*", "speed-*", "speed-cache-*",
          "tmp*", "r2-neg-test-*", "r2-rode-mut-*", "__pycache__"]
# Tier B: only when named on the command line (owner decision).
TIER_B = {"ngb": "ngb", "ncr": "ncr", "nrr": "nrr", "ngm": "ngm", "r2-setter-qual": "r2-setter-qual-*",
          "r2-prefreeze": "r2-prefreeze-*", "r2-x3": "r2-x3-*"}


def measure(path: Path, files_only: bool = False):
    if path.is_file():
        st = path.stat()
        return st.st_size, 1, st.st_mtime
    total, files, newest = 0, 0, 0.0 if files_only else path.stat().st_mtime
    for root, _, names in os.walk(path):
        for name in names:
            try:
                st = os.stat(os.path.join(root, name))
            except OSError:
                continue
            total, files, newest = total + st.st_size, files + 1, max(newest, st.st_mtime)
    return total, files, newest


def protected(rel: str) -> bool:
    return any(fnmatch.fnmatch(rel, pat) or rel.startswith(pat.rstrip("*") + "/") or pat.startswith(rel + "/")
               for pat in PROTECTED)


def expand(pattern: str):
    parent, _, leaf = pattern.rpartition("/")
    base = SANDBOX / parent if parent else SANDBOX
    return sorted(p for p in base.glob(leaf) if p.exists()) if base.is_dir() else []


def plan(tier_b: list[str]) -> None:
    unknown = [b for b in tier_b if b not in TIER_B]
    if unknown:
        sys.exit(f"unknown Tier-B items {unknown}; choose from {sorted(TIER_B)}")
    entries, seen = [], set()
    for tier, patterns in (("A", TIER_A), ("B", [TIER_B[b] for b in tier_b])):
        for pattern in patterns:
            for path in expand(pattern):
                rel = path.relative_to(SANDBOX).as_posix()
                if rel in seen:
                    continue
                seen.add(rel)
                if protected(rel):
                    sys.exit(f"refusing: {rel} matches the protected set")
                size, files, newest = measure(path)
                entries.append({"tier": tier, "pattern": pattern, "path": rel, "bytes": size, "files": files,
                                "newest": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(newest))})
    total_before = measure(SANDBOX)[0]
    doc = {"schema": "physlab-tmp-cleanup/1", "created": time.strftime("%Y-%m-%d %H:%M:%S"), "created_epoch": time.time(),
           "sandbox": str(SANDBOX), "tier_b": tier_b, "protected": PROTECTED, "sandbox_bytes": total_before,
           "delete_bytes": sum(e["bytes"] for e in entries), "delete_files": sum(e["files"] for e in entries),
           "entries": entries}
    OUT.mkdir(exist_ok=True)
    path = OUT / f"manifest_{time.strftime('%Y%m%d_%H%M%S')}.json"
    raw = json.dumps(doc, indent=1, sort_keys=True).encode()
    path.write_bytes(raw)
    summary = {}
    for e in entries:
        s = summary.setdefault((e["tier"], e["pattern"]), [0, 0, 0])
        s[0], s[1], s[2] = s[0] + 1, s[1] + e["bytes"], s[2] + e["files"]
    for (tier, pattern), (n, b, f) in sorted(summary.items(), key=lambda kv: -kv[1][1]):
        print(f"  tier {tier}  {b / 2**30:7.2f} GiB  {f:7d} files  {n:4d} paths  {pattern}")
    print(f"sandbox {total_before / 2**30:.2f} GiB; delete {doc['delete_bytes'] / 2**30:.2f} GiB "
          f"({doc['delete_files']} files, {len(entries)} paths); keep {(total_before - doc['delete_bytes']) / 2**30:.2f} GiB")
    print(f"manifest {path}\nsha256   {hashlib.sha256(raw).hexdigest()}")


def restrict(manifest: str, sha: str, before: str, keep: list[str]) -> None:
    """Write a strict subset of an approved manifest: drop entries last modified before `before` (historical records)
    and the named `keep` paths (cited evidence). Read-only apart from the new manifest file."""
    raw = Path(manifest).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        sys.exit("refusing: manifest SHA-256 differs from the approved one")
    doc = json.loads(raw)
    kept = [e for e in doc["entries"] if e["newest"] < before or e["path"] in keep]
    sub = [e for e in doc["entries"] if e not in kept]
    new = {**doc, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "created_epoch": time.time(), "entries": sub,
           "parent": {"manifest": Path(manifest).name, "sha256": sha, "kept_before": before, "kept_paths": keep,
                      "kept_entries": [e["path"] for e in kept]},
           "delete_bytes": sum(e["bytes"] for e in sub), "delete_files": sum(e["files"] for e in sub)}
    assert all(e in doc["entries"] for e in sub)  # strict subset of the approved list
    path = OUT / f"manifest_{time.strftime('%Y%m%d_%H%M%S')}_subset.json"
    out = json.dumps(new, indent=1, sort_keys=True).encode()
    path.write_bytes(out)
    print(f"kept {len(kept)} entries ({sum(e['bytes'] for e in kept) / 2**30:.2f} GiB); delete {len(sub)} entries "
          f"({new['delete_bytes'] / 2**30:.2f} GiB)\nmanifest {path}\nsha256   {hashlib.sha256(out).hexdigest()}")


def _writable_retry(func, path, _exc):
    """Git object files are read-only on Windows; clear the flag on that one file and retry."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def apply(manifest: str, sha: str) -> None:
    raw = Path(manifest).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        sys.exit("refusing: manifest SHA-256 differs from the approved one")
    doc = json.loads(raw)
    if "parent" in doc:  # a subset manifest must still be a strict subset of its approved parent
        parent = OUT / doc["parent"]["manifest"]
        praw = parent.read_bytes()
        if hashlib.sha256(praw).hexdigest() != doc["parent"]["sha256"]:
            sys.exit("refusing: parent manifest SHA-256 differs")
        if any(e not in json.loads(praw)["entries"] for e in doc["entries"]):
            sys.exit("refusing: subset manifest lists a path its parent does not")
    for e in doc["entries"]:
        path = (SANDBOX / e["path"]).resolve()
        if not path.is_relative_to(SANDBOX.resolve()) or path == SANDBOX.resolve() or protected(e["path"]):
            sys.exit(f"refusing: {e['path']} is outside the sandbox or protected")
        if path.exists() and measure(path, files_only=True)[2] > doc["created_epoch"]:  # deletions bump dir mtimes
            sys.exit(f"refusing: {e['path']} changed after the plan; re-plan")
    # Preserve the small text evidence (receipts, logs, reports) of every listed run before deleting the bulk.
    archive = OUT / f"preserved_text_{Path(manifest).stem}.zip"
    if archive.exists():  # a resumed apply keeps the archive written before the first deletion
        print(f"keeping existing evidence archive {archive}")
    else:
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            for e in doc["entries"]:
                base = SANDBOX / e["path"]
                for p in ([base] if base.is_file() else base.rglob("*")):
                    if p.is_file() and p.suffix in (".json", ".log", ".txt", ".md") and p.stat().st_size < 5_000_000:
                        zf.write(p, p.relative_to(SANDBOX).as_posix())
    print(f"preserved text evidence: {archive} ({archive.stat().st_size / 2**20:.1f} MiB)")
    freed = 0
    for e in doc["entries"]:
        path = SANDBOX / e["path"]
        if path.is_dir():
            shutil.rmtree(path, onexc=_writable_retry)
        elif path.exists():
            path.unlink()
        freed += e["bytes"]
    print(f"deleted {len(doc['entries'])} paths, {freed / 2**30:.2f} GiB; sandbox now {measure(SANDBOX)[0] / 2**30:.2f} GiB")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "plan":
        plan([a for a in sys.argv[2:] if a != "--tier-b"])
    elif len(sys.argv) >= 5 and sys.argv[1] == "restrict":
        restrict(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    elif len(sys.argv) == 4 and sys.argv[1] == "apply":
        apply(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
