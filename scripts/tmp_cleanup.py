"""Planned, manifest-bound cleanup of the gitignored sandbox `.physlab_tmp` (docs/m_next_2/PHYSLAB_TMP_CLEANUP_PROPOSAL.md).

    python scripts/tmp_cleanup.py plan [--tier-b NAME ...]   # read-only: writes the manifest and prints its SHA-256
    python scripts/tmp_cleanup.py apply <manifest> <sha256>  # deletes exactly the manifest paths (owner-approved)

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
import sys
import time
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


def measure(path: Path):
    if path.is_file():
        st = path.stat()
        return st.st_size, 1, st.st_mtime
    total, files, newest = 0, 0, path.stat().st_mtime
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


def apply(manifest: str, sha: str) -> None:
    raw = Path(manifest).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        sys.exit("refusing: manifest SHA-256 differs from the approved one")
    doc = json.loads(raw)
    for e in doc["entries"]:
        path = (SANDBOX / e["path"]).resolve()
        if not path.is_relative_to(SANDBOX.resolve()) or path == SANDBOX.resolve() or protected(e["path"]):
            sys.exit(f"refusing: {e['path']} is outside the sandbox or protected")
        if path.exists() and measure(path)[2] > doc["created_epoch"]:
            sys.exit(f"refusing: {e['path']} changed after the plan; re-plan")
    freed = 0
    for e in doc["entries"]:
        path = SANDBOX / e["path"]
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
        freed += e["bytes"]
    print(f"deleted {len(doc['entries'])} paths, {freed / 2**30:.2f} GiB; sandbox now {measure(SANDBOX)[0] / 2**30:.2f} GiB")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "plan":
        plan([a for a in sys.argv[2:] if a != "--tier-b"])
    elif len(sys.argv) == 4 and sys.argv[1] == "apply":
        apply(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
