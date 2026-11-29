"""G-review (OD-9, Verdict 2): independent source-intent review, outside the deterministic kernel.

The kernel (omc, registry, lint, ledger, equations, receipt) never imports this module. It prepares a
hash-bound review packet for a host-run, fresh-context reviewer (different model or brief-only session, with
no access to the author's conversation or any oracle) and binds the returned `physlab-review/1` record into the
receipt via the kernel's deterministic `receipt.attach_review`.

    python -m physlab.review review-packet <run_dir> --prompt <prompt.txt>
    python -m physlab.review bind-review   <run_dir> <review.json>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

INSTRUCTIONS = (
    "You are an independent reviewer. Judge whether the verified model answers the PROMPT as stated, using only "
    "this packet. physlab has already verified numerics, conservation and refinement (Verdict 1); you judge intent "
    "(Verdict 2): topology and placement versus the prompt, signs and directions of reported quantities (use "
    "math.observable_relationships[*].alias_chain and the connection-set flow_direction), unit or scale omissions "
    "(compare prompt values with model.auto_params), assumptions, boundary conditions, and whether each answer "
    "observable is the quantity asked for. Warnings A-12c (missing convention) and A-06d (unused parameter) are "
    "hints, not verdicts. Return exactly one JSON object following record_template: verdict 'verified' only if "
    "no blocking or major finding remains; cite evidence anchors (equation id, observable or parameter name). Any "
    "derivation you make is yours (llm_derived) and must not be attributed to physlab.")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def review_packet(run_dir: Path, prompt_path: Path) -> dict:
    run_dir = Path(run_dir)
    receipt = json.loads((run_dir / "receipt.json").read_text(encoding="utf-8"))
    if not receipt.get("math"):
        raise SystemExit("receipt has no math.json (the model did not compile); nothing to review")
    math_bytes = (run_dir / receipt["math"]["path"]).read_bytes()
    if _sha(math_bytes) != receipt["math"]["sha256"]:
        raise SystemExit("math.json does not match receipt.math.sha256")
    prompt = Path(prompt_path).read_bytes()
    inputs = {"prompt_sha256": _sha(prompt), "model_sha256": receipt["model"]["sha256"],
              "effective_sha256": receipt["model"]["effective_sha256"], "math_sha256": receipt["math"]["sha256"]}
    warnings = receipt.get("lint", {}).get("advisories", [])
    packet = {
        "schema": "physlab-review-packet/1", "instructions": INSTRUCTIONS,
        "prompt": prompt.decode("utf-8-sig"), "inputs_sha256": inputs, "receipt_sha256": receipt.get("receipt_sha256"),
        "verdict_physical": receipt["verdict_physical"], "math": json.loads(math_bytes),
        "assumptions": (receipt["model"].get("trace") or {}).get("assumptions"),
        "source_note": (receipt["model"].get("trace") or {}).get("source"),
        "auto_graph": receipt["model"].get("auto_graph"), "auto_params": receipt["model"].get("auto_params"),
        "lint_warnings": warnings, "answers": receipt.get("answers"), "observables": receipt.get("observables"),
        "record_template": {
            "schema": "physlab-review/1", "origin": "llm_review",
            "reviewer": {"handle": "<handle>", "provider_instance_id": "<instance>", "model": "<model>",
                         "configured_options": {}, "telemetry_status": "configured_not_verified"},
            "inputs_sha256": inputs, "verdict": "verified | failed",
            "findings": [{"category": "sign | topology | unit_omission | assumption | boundary | observable",
                          "severity": "blocking | major | minor", "evidence_anchor": "<eq id / observable / param>",
                          "description": "..."}],
            "wall_s": 0.0},
    }
    (run_dir / "review_packet.json").write_text(json.dumps(packet, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                                                encoding="utf-8")
    return packet


def bind_review(run_dir: Path, review_path: Path) -> dict:
    from .receipt import attach_review, write_receipt

    run_dir = Path(run_dir)
    receipt = json.loads((run_dir / "receipt.json").read_text(encoding="utf-8"))
    record = json.loads(Path(review_path).read_text(encoding="utf-8"))
    if Path(review_path).resolve() != (run_dir / "review.json").resolve():
        shutil.copyfile(review_path, run_dir / "review.json")  # retained with the receipt
    receipt = attach_review(receipt, record)
    write_receipt(receipt, run_dir / "receipt.json")
    return receipt


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m physlab.review")
    parser.add_argument("command", choices=("review-packet", "bind-review"))
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("review", type=Path, nargs="?")
    parser.add_argument("--prompt", type=Path)
    args = parser.parse_args(argv)
    if args.command == "review-packet":
        if not args.prompt:
            parser.error("review-packet requires --prompt")
        packet = review_packet(args.run_dir, args.prompt)
        print(json.dumps({"packet": str(args.run_dir / "review_packet.json"), "inputs_sha256": packet["inputs_sha256"]}))
        return 0
    if not args.review:
        parser.error("bind-review requires <review.json>")
    receipt = bind_review(args.run_dir, args.review)
    print(json.dumps({k: receipt[k] for k in ("verdict", "verdict_physical", "verdict_lesson", "refusal", "receipt_sha256")}))
    return 0 if receipt["verdict"] == "accepted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
