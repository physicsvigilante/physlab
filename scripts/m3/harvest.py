"""M-next-3 artifact harvest: copy an author's work out of a disposable worktree before it is removed.

    python scripts/m3/harvest.py <author_dir> <dest_dir>

`author_dir` is the author's work directory inside the worktree, for example
<worktree>/.physlab_tmp/m3_author/<ID>. It is copied to <dest_dir>/author. Every run directory named by
`receipt_paths` in its answer.json, or by a `run_dir` in its plog.jsonl, is copied to <dest_dir>/runs/<name>,
so the analyst can re-run the author's analysis scripts (class X attribution). Nothing is deleted.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path


def run_dirs(author: Path) -> set[Path]:
    found = set()
    answer = author / "answer.json"
    if answer.is_file():
        for step in (json.loads(answer.read_text(encoding="utf-8-sig")).get("steps") or {}).values():
            for item in step.get("receipt_paths") or []:
                path = item.get("path") if isinstance(item, dict) else item
                if path:  # relative paths resolve against the author directory, then the checkout root
                    p = Path(path)
                    p = p if p.is_absolute() else next((b / p for b in (author, author.parents[2]) if (b / p).exists()), p)
                    found.add(p.parent)
    log = author / "plog.jsonl"
    if log.is_file():
        for line in log.read_text(encoding="utf-8").splitlines():
            run = json.loads(line).get("run_dir") if line.strip() else None
            if run:
                found.add(Path(run))
    return {d.resolve() for d in found if (d / "receipt.json").is_file()}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    author, dest = Path(argv[0]).resolve(), Path(argv[1]).resolve()
    if dest.exists():
        print(f"refusing: {dest} already exists", file=sys.stderr)
        return 1
    shutil.copytree(author, dest / "author", ignore=shutil.ignore_patterns("omc_env", "cache"))  # toolchain state
    runs = sorted(run_dirs(author))
    for run in runs:
        shutil.copytree(run, dest / "runs" / run.name)
    print(json.dumps({"dest": str(dest), "runs_copied": len(runs)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
