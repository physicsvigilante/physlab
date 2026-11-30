"""M-next-3 author session logger (docs/m_next_3/STUDY_FORMATS.md section 6).

Runs one physlab CLI call and appends one JSON line describing it:
    python scripts/m3/plog.py <log.jsonl> -- <physlab cli arguments ...>
Example:
    python scripts/m3/plog.py work/plog.jsonl -- simulate models/base.mo --override R=2.0
The physlab output is passed through unchanged, and the exit code is physlab's.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

CHECKOUT = Path(__file__).resolve().parents[2]


def _rules(items) -> list[str]:
    return sorted({str(f.get("rule")) for f in items or [] if isinstance(f, dict) and f.get("rule")})


def _messages(items) -> list[str]:  # rule and message, so the log alone supports friction classification
    return [f"{f.get('rule')}: {str(f.get('message'))[:240]}" for f in items or [] if isinstance(f, dict)][:8]


def _parse(stdout: str) -> dict:
    text = stdout.strip()
    for candidate in (text, text.splitlines()[-1] if text else ""):
        try:
            value = json.loads(candidate)
            return value if isinstance(value, dict) else {}
        except ValueError:
            continue
    return {}


def record(args: list[str], proc: subprocess.CompletedProcess, started: str, duration: float) -> dict:
    out = _parse(proc.stdout)
    entry = {"started": started, "duration_s": round(duration, 3), "command": args[0] if args else None,
             "args": args, "exit_code": proc.returncode, "ok": out.get("ok"), "verdict": out.get("verdict"),
             "verdict_physical": out.get("verdict_physical"), "refusal": out.get("refusal"),
             "run_dir": out.get("run_dir"), "finding_rules": _rules(out.get("findings")),
             "finding_messages": _messages(out.get("findings")),
             "stderr_tail": proc.stderr[-400:] if proc.returncode and proc.stderr else ""}
    receipt = Path(out["run_dir"]) / "receipt.json" if out.get("run_dir") else None
    if receipt and receipt.is_file():
        data = json.loads(receipt.read_text(encoding="utf-8"))
        lint = data.get("lint") or {}
        entry["finding_rules"] = sorted(set(entry["finding_rules"]) | set(_rules(lint.get("findings")))
                                        | set(_rules(lint.get("effective_findings"))))
        entry["messages"] = [m.get("text", "")[:300] for m in data.get("messages", [])][:5]
        entry["finding_messages"] += _messages([*(lint.get("findings") or []), *(lint.get("effective_findings") or [])])
        entry["receipt_sha256"] = data.get("receipt_sha256")
    return entry


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] != "--":
        print(__doc__, file=sys.stderr)
        return 2
    log, args = Path(argv[0]), argv[2:]
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, [str(CHECKOUT), os.environ.get("PYTHONPATH")]))}
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    t0 = time.perf_counter()
    proc = subprocess.run([sys.executable, "-m", "physlab.cli", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)
    duration = time.perf_counter() - t0
    sys.stdout.write(proc.stdout)
    sys.stderr.write(proc.stderr)
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record(args, proc, started, duration), ensure_ascii=False, sort_keys=True) + "\n")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
