"""M-next-3 Track B review-record validator: run it before every bind-review (audit F-09 to F-11, backlog N-21).

    python scripts/m3/check_review.py <review.json> <review_packet.json>

Exit 0 when the record is bindable. Otherwise it prints the problems and exits 1. The frozen engine's attach_review
checks only the model, effective and math hashes, and that prompt_sha256 is present. This adds the checks it lacks:
1. the review answers this packet's prompt;
2. the verdict is consistent with the findings;
3. reviewer provenance and findings are complete.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SEVERITIES = {"blocking", "major", "minor"}


def problems(review: dict, packet: dict) -> list[str]:
    out = []
    if review.get("schema") != "physlab-review/1" or review.get("origin") != "llm_review":
        out.append("schema must be 'physlab-review/1' with origin 'llm_review'")
    got, want = review.get("inputs_sha256") or {}, packet.get("inputs_sha256") or {}
    for key in ("prompt_sha256", "model_sha256", "effective_sha256", "math_sha256"):
        if not want.get(key) or got.get(key) != want.get(key):
            out.append(f"inputs_sha256.{key} missing or does not match the packet")
    findings = review.get("findings")
    if not isinstance(findings, list):
        out.append("findings must be a list (empty when there are none)")
        findings = []
    serious = [f for f in findings if isinstance(f, dict) and f.get("severity") in ("blocking", "major")]
    if review.get("verdict") == "verified" and serious:
        out.append("verdict 'verified' with blocking or major findings")
    if review.get("verdict") == "failed" and not serious:
        out.append("verdict 'failed' without any blocking or major finding")
    if review.get("verdict") not in ("verified", "failed"):
        out.append("verdict must be 'verified' or 'failed'")
    for i, f in enumerate(findings):
        if not isinstance(f, dict) or f.get("severity") not in SEVERITIES or any(
                not str(f.get(k) or "").strip() or str(f.get(k)).strip().startswith("<") for k in ("evidence_anchor", "description")):
            out.append(f"findings[{i}] needs severity, evidence_anchor and description")
    reviewer = review.get("reviewer") if isinstance(review.get("reviewer"), dict) else {}
    for key in ("handle", "provider_instance_id", "model"):
        if not reviewer.get(key) or str(reviewer.get(key)).startswith("<"):
            out.append(f"reviewer.{key} missing")
    wall = review.get("wall_s")
    if isinstance(wall, bool) or not isinstance(wall, (int, float)) or not math.isfinite(wall) or wall < 0:
        out.append("wall_s must be a finite, non-negative number")
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    load = lambda p: json.loads(Path(p).read_text(encoding="utf-8-sig"))  # noqa: E731
    found = problems(load(argv[0]), load(argv[1]))
    print(json.dumps({"bindable": not found, "problems": found}, indent=1))
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
