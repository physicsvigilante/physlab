"""physlab registry: loads allowlist.toml (the single source of physics knowledge) and evaluates the
restricted, ast-whitelisted expression language used by bounds, rules and G-ledger rows.

Python here holds zero MSL class names: every class, connector, unit and warning lives in the TOML.
"""
from __future__ import annotations

import ast
import hashlib
import keyword
import math
import operator
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REFUSAL_CODES: tuple[str, ...] = (
    "RF-CUSTODY", "RF-STRUCTURE", "RF-ALLOWLIST", "RF-BINDING", "RF-MODIFIER-MISSING", "RF-MODIFIER-BANNED",
    "RF-BOUND", "RF-DATUM", "RF-PORT", "RF-INIT", "RF-NODE", "RF-TRACE", "RF-FLAT", "RF-WARNING", "RF-RUNTIME",
    "RF-REFINEMENT", "RF-LEDGER-ENERGY", "RF-LEDGER-ENTROPY", "RF-SCOPE", "RF-TOOLCHAIN",
)
# C-06 status/error precedence (levels 1-16; level 17, a failed Verdict-2 review, is bound last by attach_review).
PRECEDENCE: dict[str, int] = {code: level for level, codes in enumerate((
    ("RF-TOOLCHAIN",), ("RF-CUSTODY",), ("RF-STRUCTURE",), ("RF-ALLOWLIST",),
    ("RF-MODIFIER-MISSING", "RF-MODIFIER-BANNED", "RF-BINDING"), ("RF-BOUND",), ("RF-DATUM",), ("RF-PORT", "RF-NODE"),
    ("RF-INIT",), ("RF-TRACE",), ("RF-FLAT", "RF-WARNING"), ("RF-SCOPE",), ("RF-RUNTIME",), ("RF-LEDGER-ENERGY",),
    ("RF-LEDGER-ENTROPY",), ("RF-REFINEMENT",)), 1) for code in codes}
DEFAULT_PATH = Path(__file__).with_name("allowlist.toml")
STATUSES = ("active", "comparator", "pack", "inactive")
LEDGER_KEYS = ("E", "S", "W_in", "S_in", "W_amb", "W_exp", "D", "U_unacc", "sigma")
CONSTANTS: dict[str, float] = {"pi": math.pi, "sigma": 5.670374419e-8, "R": 8.31446261815324}
_POS_PREFIX = re.compile(r"^\[[^\]]*\]\s*")
_KIND_PREFIX = re.compile(r"^(?:Warning|Error|Notification):\s*")
_IDENT = re.compile(r"(?<![\w])[A-Za-z_]\w*")  # identifiers and dotted segments; Python keywords get mangled
_KEEP = {"and", "or", "not", "True", "False"}


def _relation(expr: str) -> bool:
    """A registry rule is a Modelica relation (`^` for powers; Python `**` is rejected, Layer A cannot read it)."""
    try:
        return "**" not in expr and isinstance(ast.parse(expr.replace("^", "**"), mode="eval").body, (ast.Compare, ast.BoolOp))
    except SyntaxError:
        return False


def _unmangle(name: str) -> str:
    return name[5:-2] if name.startswith("__kw_") and name.endswith("__") else name


@dataclass
class Registry:
    sha256: str
    meta: dict[str, Any]
    connectors: dict[str, dict[str, Any]]
    connectors_by_short: dict[str, dict[str, Any]]
    classes: dict[str, dict[str, Any]]
    classes_by_id: dict[str, dict[str, Any]]
    warnings: list[dict[str, Any]]
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    def get_class(self, path: str) -> dict[str, Any] | None:
        return self.classes.get(path)

    def get_connector(self, name_or_path: str) -> dict[str, Any] | None:
        return self.connectors.get(name_or_path) or self.connectors_by_short.get(name_or_path)

    def is_admitted(self, path: str, profile: str = "teach", allow_pack: bool = False) -> bool:
        row = self.classes.get(path)
        if row is None or profile not in self.meta["profiles"] or row["wave"] > self.meta["active_wave"]:
            return False
        st = row["status"]
        return st == "active" or (st == "comparator" and profile == "comparator") or (st == "pack" and allow_pack)

    def classify_warning(self, text: str) -> dict[str, Any]:
        """Closed-world B-06 classification: exact/regex match against [[warning]] rows; unmatched is fatal."""
        stripped = _POS_PREFIX.sub("", text.strip())
        is_error = stripped.startswith("Error:")
        body = _KIND_PREFIX.sub("", stripped, count=1).strip()
        for w in self.warnings:
            if is_error and w["disposition"] != "fatal":
                continue
            hit = body == w["match"] if w["mode"] == "exact" else re.search(w["match"], body) is not None
            if hit:
                return {"id": w["id"], "disposition": w["disposition"], "refusal": w.get("refusal"), "text": body}
        return {"id": "W-ERROR" if is_error else "W-UNMATCHED", "disposition": "fatal",
                "refusal": "RF-FLAT" if is_error else "RF-WARNING", "text": body}


def load_registry(path: Path | None = None, *, profile: str = "teach") -> Registry:
    """Load, validate and index allowlist.toml (+ comparator.toml under the comparator profile).

    The registry SHA-256 covers every loaded file (EOL-normalized) and enters every receipt."""
    main = Path(path or DEFAULT_PATH)
    files = [main] + ([main.with_name("comparator.toml")] if profile == "comparator" else [])
    blobs = [f.read_bytes().replace(b"\r\n", b"\n") for f in files]  # EOL-stable hash (core.autocrlf)
    raw = tomllib.loads(blobs[0].decode("utf-8"))
    for extra in blobs[1:]:
        for table, rows in tomllib.loads(extra.decode("utf-8")).items():
            raw[table] = raw.get(table, []) + rows
    meta = raw.get("meta", {})
    if meta.get("schema") != 1:
        raise ValueError(f"allowlist schema must be 1, got {meta.get('schema')!r}")
    for key in ("msl_version", "omc_version", "omc_sha256", "msl_archive_sha256", "active_wave", "profiles"):
        if key not in meta:
            raise ValueError(f"[meta] missing {key}")
    meta = {**meta, "units": raw.get("units", {}), "si_types": raw.get("si_types", {}), "floors": raw.get("floors", {})}
    connectors: dict[str, dict[str, Any]] = {}
    by_short: dict[str, dict[str, Any]] = {}
    families: list[str] = []  # energy families of every non-inactive connector, in registry order
    for c in raw.get("connector", []):
        if not {"name", "path", "family"} <= c.keys():
            raise ValueError(f"connector row incomplete: {c}")
        connectors[c["path"]] = c
        by_short[c["name"]] = c
        power = c.get("power_in")
        c["energy_families"] = list(power) if isinstance(power, dict) else [c["energy_family"]] if power else []
        if c.get("status") != "inactive":
            families += [f for f in c["energy_families"] if f not in families]
    meta["energy_families"] = families
    classes: dict[str, dict[str, Any]] = {}
    by_id: dict[str, dict[str, Any]] = {}
    for row in raw.get("class", []):
        missing = {"path", "id", "tier", "wave", "status", "ledger"} - row.keys()
        if missing or row["status"] not in STATUSES or "role" not in row["ledger"]:
            raise ValueError(f"class row {row.get('path')} invalid (missing={sorted(missing)})")
        if row["path"] in classes or row["id"] in by_id:
            raise ValueError(f"duplicate class row {row['path']} / {row['id']}")
        for key in LEDGER_KEYS:  # uniform ledger rows for G-ledger
            row["ledger"].setdefault(key, "0")
        for expr in [*row.get("bounds", {}).values(), *row.get("banned", {}).values(),
                     *(rule[k] for rule in row.get("required_if", []) for k in ("when", "require"))]:
            if not _relation(expr):  # N-5: a malformed rule expression fails closed at load, never skips silently
                raise ValueError(f"class row {row['path']}: malformed rule expression {expr!r}")
        for port in row.get("ports", []):
            if port["connector"] not in by_short:
                raise ValueError(f"{row['path']}.{port['name']}: unknown connector {port['connector']}")
        classes[row["path"]] = row
        by_id[row["id"]] = row
    warnings = raw.get("warning", [])
    for w in warnings:
        if w.get("mode") not in ("exact", "regex") or w.get("disposition") not in ("record", "fatal"):
            raise ValueError(f"warning row {w.get('id')} invalid")
        if w["disposition"] == "fatal" and w.get("refusal") not in REFUSAL_CODES:
            raise ValueError(f"warning row {w['id']} needs a refusal code")
    digest = hashlib.sha256(blobs[0] if len(blobs) == 1 else b"\0".join(blobs)).hexdigest()
    return Registry(digest, meta, connectors, by_short, classes, by_id, warnings, raw)


# ------------------------------------------------------------------ restricted expression evaluator
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: math.pow}
_CMP = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
        ast.Eq: operator.eq, ast.NotEq: operator.ne}


def _vmap(fn, *args):
    """Apply fn elementwise when any argument is a vector (list), broadcasting scalars."""
    n = next((len(a) for a in args if isinstance(a, list)), None)
    if n is None:
        return fn(*args)
    if any(isinstance(a, list) and len(a) != n for a in args):
        raise ValueError("vector length mismatch")
    return [fn(*(a[k] if isinstance(a, list) else a for a in args)) for k in range(n)]


def _cumquad(y, x, events):
    """Cumulative trapezoid of y dx, split at event indices (the interval ending at an event index is skipped)."""
    if not isinstance(x, list):
        raise ValueError("quadrature needs a sampled abscissa (time grid or vector)")
    y = y if isinstance(y, list) else [y] * len(x)
    skip, out = set(events or ()), [0.0] * len(x)
    for k in range(1, len(x)):
        out[k] = out[k - 1] + (0.0 if k in skip else 0.5 * (y[k - 1] + y[k]) * (x[k] - x[k - 1]))
    return out


def _reduce_or_map(fn):
    return lambda *a: fn(a[0]) if len(a) == 1 and isinstance(a[0], list) else _vmap(lambda *v: fn(v), *a)


_FUNCS = {
    "ln": lambda x: _vmap(math.log, x), "log": lambda x: _vmap(math.log, x), "exp": lambda x: _vmap(math.exp, x),
    "sqrt": lambda x: _vmap(math.sqrt, x), "abs": lambda x: _vmap(abs, x),
    "min": _reduce_or_map(min), "max": _reduce_or_map(max), "pos": lambda x: _vmap(lambda v: max(v, 0.0), x),
    "upwind": lambda v, a, b: _vmap(lambda vv, aa, bb: aa if vv >= 0 else bb, v, a, b),
}


def _lookup(env: dict[str, Any], path: str, *, allow_constants: bool = True) -> Any:
    if path in env:
        return env[path]
    parts = path.split(".")
    for i in range(len(parts) - 1, 0, -1):
        head = ".".join(parts[:i])
        if isinstance(env.get(head), dict):
            return _lookup(env[head], ".".join(parts[i:]), allow_constants=False)
    if allow_constants and path in CONSTANTS:
        return CONSTANTS[path]
    raise KeyError(path)


def _path(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return _unmangle(node.id)
    if isinstance(node, ast.Attribute):
        return f"{_path(node.value)}.{_unmangle(node.attr)}"
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, int):
        return f"{_path(node.value)}[{node.slice.value}]"
    raise ValueError(f"disallowed expression node {type(node).__name__}")


def eval_expr(expr: str, env: dict[str, Any], *, time: list[float] | None = None,
              events: list[int] | None = None, instance_env: dict[str, Any] | None = None) -> Any:
    """Evaluate a registry expression over scalars or sampled vectors.

    `$.a.b` is the instance-relative path a.b (strictly scoped to instance_env when provided);
    bare dotted names resolve against env (flat keys or nested dicts).
    Quadratures: integral(x) over `time`, stieltjes(f, s), delta(x); all event-split and cumulative.
    """
    src = re.sub(r"\$\.", "_S_.", expr.strip()).replace("^", "**")
    src = _IDENT.sub(lambda m: f"__kw_{m[0]}__" if keyword.iskeyword(m[0]) and m[0] not in _KEEP else m[0], src)
    try:
        tree = ast.parse(src, mode="eval")
    except SyntaxError as exc:  # e.g. "(lambda: 1)()" or "G if G else 1" once keywords are mangled
        raise ValueError(f"invalid expression {expr!r}: {exc.msg}") from exc

    def ev(n: ast.AST) -> Any:
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float, bool)):
            return n.value
        if isinstance(n, (ast.Name, ast.Attribute, ast.Subscript)):
            p = _path(n)
            if p.startswith("_S_."):
                rel = p[4:]
                target = instance_env if instance_env is not None else env
                if f"$.{rel}" in target:
                    return target[f"$.{rel}"]
                return _lookup(target, rel, allow_constants=instance_env is None)
            return _lookup(env, p)
        if isinstance(n, ast.BinOp) and type(n.op) in _BIN:
            return _vmap(_BIN[type(n.op)], ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp):
            v = ev(n.operand)
            if isinstance(n.op, ast.USub):
                return _vmap(operator.neg, v)
            if isinstance(n.op, ast.UAdd):
                return v
            if isinstance(n.op, ast.Not):
                return _vmap(operator.not_, v)
        if isinstance(n, ast.Compare):
            left, res = ev(n.left), True
            for op, comp in zip(n.ops, n.comparators):
                if type(op) not in _CMP:
                    break
                right = ev(comp)
                res = _vmap(lambda a, b: bool(a and b), res, _vmap(_CMP[type(op)], left, right))
                left = right
            else:
                return res
        if isinstance(n, ast.BoolOp):
            vals = [ev(v) for v in n.values]
            fn = (lambda a, b: bool(a and b)) if isinstance(n.op, ast.And) else (lambda a, b: bool(a or b))
            out = vals[0]
            for v in vals[1:]:
                out = _vmap(fn, out, v)
            return out
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            name, args = n.func.id, [ev(a) for a in n.args]
            if name in _FUNCS:
                return _FUNCS[name](*args)
            if name == "delta" and len(args) == 1:
                return _vmap(lambda v: v - args[0][0], args[0]) if isinstance(args[0], list) else 0.0
            if name == "integral" and len(args) == 1:
                if time is None:
                    raise ValueError("integral() needs a time grid")
                return _cumquad(args[0], time, events)
            if name == "stieltjes" and len(args) == 2:
                return _cumquad(args[0], args[1], events)
        raise ValueError(f"disallowed expression: {ast.dump(n)[:80]}")

    return ev(tree.body)
