"""Command line interface for the verification pipeline (python -m physlab.cli <command> ...)."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path


def _explain(target, profile):
    from .registry import load_registry

    reg = load_registry(profile=profile)
    rows = [r for r in reg.classes.values() if target in (r["path"], r["id"], r["path"].rsplit(".", 1)[-1])]
    rows += [c for c in reg.connectors.values() if target in (c["path"], c["name"])]
    if len(rows) != 1:
        return {"ok": False, "error": f"{target!r} matches {len(rows)} registry rows", "matches": [r["path"] for r in rows]}
    row = rows[0]
    connectors = {p["connector"]: reg.get_connector(p["connector"]) for p in row.get("ports", [])}
    return {"ok": True, "profile": profile, "registry_sha256": reg.sha256, "row": row, "connectors": connectors}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m physlab.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    model_cmds = {}
    for name in ("check", "simulate", "equilibrium", "equations"):
        p = model_cmds[name] = sub.add_parser(name)
        p.add_argument("mo_file", type=Path)
        p.add_argument("--profile", choices=("teach", "comparator"), default="teach")
        p.add_argument("--override", metavar="NAME=VALUE", action="append", default=[])
        p.add_argument("--out", type=Path)
        p.add_argument("--no-strict-trace", action="store_true")
        p.add_argument("--allow-pack", action="store_true")
    model_cmds["check"].add_argument("--mode", choices=("simulate", "equilibrium"))
    for name in ("simulate", "equilibrium"):
        for flag, kind in (("--stop-time", float), ("--intervals", int), ("--min-period", float)):
            model_cmds[name].add_argument(flag, type=kind)
        model_cmds[name].add_argument("--rtol", type=float, default=1e-6)
        model_cmds[name].add_argument("--require-review", action="store_true")
        model_cmds[name].add_argument("--solver", action="store_true")
        model_cmds[name].add_argument("--work-dir", type=Path, help="sandbox directory for the run directory")
    model_cmds["equations"].add_argument("--solver", action="store_true")
    model_cmds["equations"].add_argument("--mathml", action="store_true")
    p = sub.add_parser("explain")
    p.add_argument("target")
    p.add_argument("--profile", choices=("teach", "comparator"), default="teach")
    p = sub.add_parser("review-packet")
    p.add_argument("run_dir", type=Path)
    p.add_argument("--prompt", type=Path, required=True)
    p = sub.add_parser("bind-review")
    p.add_argument("run_dir", type=Path)
    p.add_argument("review", type=Path)
    p = sub.add_parser("cache")
    p.add_argument("action", choices=("prune",))
    p.add_argument("--older-than", type=float, default=7.0, metavar="DAYS")
    args = parser.parse_args(argv)

    if args.command == "explain":
        summary = _explain(args.target, args.profile)
        print(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=1))
        return 0 if summary["ok"] else 1
    if args.command == "cache":
        from .omc import prune_cache

        print(json.dumps(prune_cache(args.older_than), sort_keys=True))
        return 0
    if args.command in ("review-packet", "bind-review"):
        from . import review  # G-review lives outside the kernel; imported only here

        return review.main([args.command, str(args.run_dir), *(["--prompt", str(args.prompt)]
                            if args.command == "review-packet" else [str(args.review)])])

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
            parser.error("Overrides require simulate, equilibrium or equations")
        report = lint_file(args.mo_file, mode=args.mode, **common)
        summary = dict(ok=report.ok, refusal=report.refusal, findings=[asdict(f) for f in report.findings],
                       advisories=[asdict(f) for f in report.advisories])
        if args.out:
            args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        passed = report.ok
    elif args.command == "equations":
        from .receipt import extract_equations

        result = extract_equations(args.mo_file, overrides=overrides, solver=args.solver, mathml=args.mathml, **common)
        if args.out and result["ok"]:
            args.out.write_text(json.dumps(result["math"], ensure_ascii=False, sort_keys=True, indent=1) + "\n",
                                encoding="utf-8")
        summary = {k: v for k, v in result.items() if k != "math" or not args.out}
        passed = result["ok"]
    else:
        import tempfile

        from .omc import SANDBOX_ROOT
        from .receipt import run_verified_simulation, write_receipt

        root = Path(args.work_dir or SANDBOX_ROOT).resolve()
        run_dir = None  # the receipt refuses (RF-TOOLCHAIN) a work directory outside the sandbox
        if root.is_relative_to(SANDBOX_ROOT.resolve()):
            root.mkdir(parents=True, exist_ok=True)
            run_dir = Path(tempfile.mkdtemp(prefix="verified-", dir=root))
        receipt = run_verified_simulation(
            args.mo_file, mode=args.command, stop_time=args.stop_time, intervals=args.intervals,
            rtol=args.rtol, min_period=args.min_period, overrides=overrides, require_review=args.require_review,
            solver=args.solver, work_dir=root, run_dir=run_dir, **common)
        if args.out:
            write_receipt(receipt, args.out)
        summary = {k: receipt[k] for k in ("verdict", "verdict_physical", "verdict_lesson", "refusal", "receipt_sha256")}
        summary["answers"] = receipt["answers"]
        summary["math"] = receipt["math"]
        summary["run_dir"] = str(run_dir) if run_dir else None  # for review-packet / bind-review (not hashed)
        passed = receipt["verdict"] == "accepted"
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
