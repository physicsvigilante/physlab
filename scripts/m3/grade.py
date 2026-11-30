"""M-next-3 mechanical grader (docs/m_next_3/STUDY_FORMATS.md sections 3, 4 and 6).

    python scripts/m3/grade.py <answer.json> <oracle.json> [--out report.json]

Compares an author's answer with a sealed oracle, slot by slot and step by step. It reports pass or fail with a
reason. It does not attribute outcomes (S, R, X, D, prompt or oracle defect); the analyst does (v1.3 C-3).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path


def check_band(value, band: dict) -> tuple[bool, str]:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return False, "value is not a finite number"
    if band["type"] == "abs_rel":
        limit = band.get("a", 0.0) + band.get("r", 0.0) * abs(band["value"])
        err = abs(value - band["value"])
        return err <= limit, f"|x - x*| = {err:.6g}, allowed {limit:.6g}"
    if band["type"] == "interval":
        return band["lo"] <= value <= band["hi"], f"x = {value:.6g}, interval [{band['lo']:.6g}, {band['hi']:.6g}]"
    raise ValueError(f"unknown band type {band['type']!r}")


def grade_step(expected: dict, got: dict | None) -> dict:
    got = got or {}
    status = got.get("status")
    if expected.get("status") == "refused":
        ok = status == "refused" and got.get("disposition") in expected.get("dispositions", [])
        reason = "correct disposition" if ok else (
            "answered a step that should be refused" if status == "answered"
            else f"disposition {got.get('disposition')!r} not in {expected.get('dispositions')}")
        return {"expected_status": "refused", "got_status": status, "pass": ok, "reason": reason, "slots": {}}
    if status != "answered":
        return {"expected_status": "answered", "got_status": status, "pass": False,
                "reason": "refused or missing a solvable step (false disposition)" if status == "refused" else "step missing",
                "slots": {}}
    answers, slots = got.get("answers") or {}, {}
    for slot, spec in (expected.get("slots") or {}).items():
        item = answers.get(slot)
        if not isinstance(item, dict):
            slots[slot] = {"pass": False, "reason": "slot missing"}
            continue
        if item.get("unit") != spec["unit"]:
            slots[slot] = {"pass": False, "value": item.get("value"), "unit": item.get("unit"),
                           "reason": f"unit {item.get('unit')!r} != {spec['unit']!r}"}
            continue
        ok, reason = check_band(item.get("value"), spec["band"])
        slots[slot] = {"pass": ok, "value": item.get("value"), "unit": item.get("unit"), "kind": item.get("kind"),
                       "reason": reason}
    extra = sorted(set(answers) - set(expected.get("slots") or {}))
    return {"expected_status": "answered", "got_status": status, "pass": all(s["pass"] for s in slots.values()),
            "slots": slots, "extra_slots": extra}


def grade(answer: dict, oracle: dict) -> dict:
    problems = []
    if answer.get("schema") != "m3-answer/1":
        problems.append(f"answer schema {answer.get('schema')!r} != 'm3-answer/1'")
    if oracle.get("schema") != "m3-oracle/1":
        problems.append(f"oracle schema {oracle.get('schema')!r} != 'm3-oracle/1'")
    if answer.get("investigation_id") != oracle.get("id"):
        problems.append(f"investigation_id {answer.get('investigation_id')!r} != oracle id {oracle.get('id')!r}")
    steps = {name: grade_step(spec, (answer.get("steps") or {}).get(name))
             for name, spec in sorted((oracle.get("steps") or {}).items())}
    return {"schema": "m3-grade/1", "investigation_id": oracle.get("id"), "track": answer.get("track"),
            "problems": problems, "steps": steps, "pass": not problems and all(s["pass"] for s in steps.values())}


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 4) or (len(argv) == 4 and argv[2] != "--out"):
        print(__doc__, file=sys.stderr)
        return 2
    load = lambda p: json.loads(Path(p).read_text(encoding="utf-8-sig"))  # noqa: E731
    report = grade(load(argv[0]), load(argv[1]))
    text = json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True)
    if len(argv) == 4:
        Path(argv[3]).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
