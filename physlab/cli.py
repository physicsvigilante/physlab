"""Command line interface for the Wave-1 verification pipeline."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m physlab.cli")
    parser.add_argument("command", choices=("check", "simulate", "equilibrium"))
    parser.add_argument("mo_file", type=Path)
    parser.add_argument("--profile", choices=("teach", "comparator"), default="teach")
    parser.add_argument("--stop-time", type=float)
    parser.add_argument("--intervals", type=int)
    parser.add_argument("--rtol", type=float, default=1e-6)
    parser.add_argument("--min-period", type=float)
    parser.add_argument("--override", metavar="NAME=VALUE", action="append", default=[])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--no-strict-trace", action="store_true")
    parser.add_argument("--allow-pack", action="store_true")
    args = parser.parse_args(argv)
    overrides = {}
    for raw in args.override:
        try:
            name, value = raw.split("=", 1)
            if not name.isidentifier() or name in overrides:
                raise ValueError
            overrides[name] = float(value)
        except ValueError:
            parser.error(f"Invalid or duplicate override {raw!r}")
    common = dict(profile=args.profile, strict_trace=not args.no_strict_trace, allow_pack=args.allow_pack)
    if args.command == "check":
        from .lint import lint_file

        if overrides:
            parser.error("Overrides require simulate or equilibrium")
        report = lint_file(args.mo_file, **common)
        summary = dict(ok=report.ok, refusal=report.refusal, findings=[asdict(f) for f in report.findings])
        if args.out:
            args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        passed = report.ok
    else:
        from .receipt import run_verified_simulation, write_receipt

        receipt = run_verified_simulation(
            args.mo_file, mode=args.command, stop_time=args.stop_time, intervals=args.intervals,
            rtol=args.rtol, min_period=args.min_period, overrides=overrides, **common)
        if args.out:
            write_receipt(receipt, args.out)
        summary = {k: receipt[k] for k in ("verdict", "verdict_physical", "verdict_lesson", "refusal", "receipt_sha256")}
        summary["answers"] = receipt["answers"]
        passed = receipt["verdict"] == "accepted"
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
