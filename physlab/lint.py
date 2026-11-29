"""physlab G-lint: Layer A0 (closed-grammar lexical custody, before OMC), Layer A (authored AST rules A-01..A-14,
DATUM-*, DATUM-REF, A-10b, A-11a/b, node_policy, A-12b/c, A-13b) and Layer B (pinned OMC 1.27.1 + MSL 4.1.0: B-01..B-08).

Generic over registry data: no MSL class name appears in this module.
"""
from __future__ import annotations

import hashlib, json, math, re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, NamedTuple

from .omc import PACK_PACKAGE_MO, CacheError, OmcEnv, compile_model, prepare_omc_env, read_init_xml_values
from .ledger import _groups
from .registry import PRECEDENCE, Registry, eval_expr, load_registry


@dataclass
class LintFinding:
    rule: str; refusal: str; severity: str; message: str; line: int | None = None

@dataclass
class ParsedComponent:
    name: str; type_path: str; modifiers: dict[str, str]; final_modifiers: set[str]; redeclares: dict[str, str]
    is_inner: bool = False; array_size: str | None = None; each_modifiers: set[str] = field(default_factory=set); line: int = 0

@dataclass
class ParsedModel:
    name: str; file_path: str; sha256: str; parameters: dict[str, dict[str, Any]]; components: dict[str, ParsedComponent]
    connections: list[tuple[str, str]]; initial_equations: list[str]; outputs: dict[str, str]; trace: dict[str, Any]
    experiment: dict[str, Any]; loops: list[tuple[str, str, list[tuple[str, str]]]] = field(default_factory=list)
    param_values: dict[str, Any] = field(default_factory=dict)

@dataclass
class LintReport:
    ok: bool; profile: str; refusal: str | None; findings: list[LintFinding]; parsed: ParsedModel | None
    rows_used: list[str]; warnings_classified: list[dict[str, str]]; layer_status: dict[str, str]
    bundle: Any = None  # compile-once omc.Bundle when Layer B ran
    advisories: list[LintFinding] = field(default_factory=list)  # non-refusing warnings (A-06d, A-12c)


# ------------------------------------------------------------------ tokenizer & parser (W1-compose grammar)
class _Tok(NamedTuple):
    kind: str
    val: str
    line: int


_TOKEN = re.compile(r"""(?P<ws>\s+)|(?P<lc>//[^\n]*)|(?P<bc>/\*.*?\*/)|(?P<str>"(?:\\.|[^"\\])*")
 |(?P<num>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)|(?P<id>[A-Za-z_]\w*)|(?P<qid>'(?:\\.|[^'\\])*')
 |(?P<op>\.[-+*/^]|:=|==|<>|<=|>=|[-+*/^=<>(){}\[\],;:.])""", re.S | re.X)
_OPEN, _CLOSE = ("(", "[", "{"), (")", "]", "}")
_RELOPS = ("<", "<=", ">", ">=")
_NA = object()


def _tokenize(src: str) -> list[_Tok]:
    out, pos, line = [], 0, 1
    while pos < len(src):
        m = _TOKEN.match(src, pos)
        if not m:
            raise ValueError(f"line {line}: unexpected character {src[pos]!r}")
        if m.lastgroup not in ("ws", "lc", "bc"):
            out.append(_Tok(m.lastgroup, m.group(), line))
        line, pos = line + m.group().count("\n"), m.end()
    return out


def _render(toks: list[_Tok]) -> str:
    s, prev = "", None
    for t in toks:
        s += (" " if prev in ("id", "num") and t.kind in ("id", "num") else "") + t.val
        prev = t.kind
    return s


def _refs(toks: list[_Tok]) -> list[tuple[str, str]]:
    """Dotted name paths with the token that follows each (to tell calls `(` and named args `=` apart)."""
    out, i = [], 0
    while i < len(toks):
        if toks[i].kind == "id" and not (i and toks[i - 1].val == "."):
            j, parts = i, [toks[i].val]
            while j + 2 < len(toks) and toks[j + 1].val == "." and toks[j + 2].kind == "id":
                parts.append(toks[j + 2].val)
                j += 2
            out.append((".".join(parts), toks[j + 1].val if j + 1 < len(toks) else ""))
            i = j + 1
        else:
            i += 1
    return out


def _split(toks: list[_Tok], seps: tuple[str, ...]) -> list[list[_Tok]]:
    parts, cur, depth = [], [], 0
    for t in toks:
        depth += (t.val in _OPEN) - (t.val in _CLOSE)
        if depth == 0 and t.val in seps:
            parts.append(cur)
            cur = []
        else:
            cur.append(t)
    return parts + [cur]


def _close(toks: list[_Tok], k: int) -> int:
    """Index of the bracket that closes toks[k]."""
    depth = 0
    for j in range(k, len(toks)):
        depth += (toks[j].val in _OPEN) - (toks[j].val in _CLOSE)
        if depth == 0:
            return j
    return len(toks) - 1


class _PErr(Exception):
    def __init__(self, msg: str, line: int | None = None, rule: str = "A-01", refusal: str = "RF-STRUCTURE"):
        super().__init__(msg)
        self.line, self.rule, self.refusal = line, rule, refusal


class _Parser:
    def __init__(self, toks: list[_Tok]):
        self.t, self.i = toks, 0

    def peek(self, k: int = 0) -> _Tok:
        j = self.i + k
        return self.t[j] if j < len(self.t) else _Tok("eof", "", self.t[-1].line if self.t else 0)

    def eat(self, v: str) -> bool:
        """Consume the next token if its value (or kind, for "str") matches."""
        hit = self.peek().val == v or (v == "str" and self.peek().kind == "str")
        self.i += hit
        return hit

    def skip(self, *vals: str) -> None:
        for v in vals:
            if not self.eat(v):
                raise _PErr(f"expected {v!r}, found {self.peek().val!r}", self.peek().line)

    def ident(self) -> str:
        tok = self.peek()
        if tok.kind != "id":
            raise _PErr(f"expected identifier, found {tok.val!r}", tok.line)
        self.i += 1
        return tok.val

    def path(self) -> str:
        p = self.ident()
        while self.peek().val == "." and self.peek(1).kind == "id":
            self.i += 1
            p += "." + self.ident()
        return p

    def expr(self, stops: tuple[str, ...]) -> list[_Tok]:
        toks, depth = [], 0
        while not (depth == 0 and self.peek().val in stops):
            tok = self.peek()
            if tok.kind == "eof" or (depth == 0 and tok.val in _CLOSE):
                raise _PErr(f"unterminated expression near {tok.val!r}", tok.line)
            depth += (tok.val in _OPEN) - (tok.val in _CLOSE)
            toks.append(tok)
            self.i += 1
        return toks

    def args(self, *, flat_keys: bool = False) -> dict[str, Any]:
        """Annotation-style modification -> nested dict of Python values."""
        self.skip("(")
        d: dict[str, Any] = {}
        while not self.eat(")"):
            line = self.peek().line
            name = self.path()
            if flat_keys and "." in name:
                raise _PErr(f"qualified annotation key '{name}' is not admitted", line, "A-13", "RF-STRUCTURE")
            d[name] = self.args() if self.peek().val == "(" else (self.skip("="), self.value())[1]
            self.eat(",")
        return d

    def value(self) -> Any:
        tok = self.peek()
        if self.eat("{"):
            items = []
            while not self.eat("}"):
                items.append(self.value())
                self.eat(",")
            return items
        if self.eat("str"):
            return tok.val[1:-1].replace('\\"', '"')
        if tok.val in ("true", "false"):
            self.i += 1
            return tok.val == "true"
        if tok.kind == "id":
            save, p = self.i, self.path()
            if self.peek().val == "(":
                return {**self.args(), "__call__": p}
            if self.peek().val in (",", ")", "}"):
                return p
            self.i = save
        txt = _render(self.expr((",", ")", "}")))
        try:
            return float(txt)
        except ValueError:
            return txt

    def mods(self, comp: ParsedComponent, prefix: str = "") -> None:
        self.skip("(")
        while not self.eat(")"):
            pre = set()
            while self.peek().val in ("each", "final"):
                pre.add(self.ident())
            if self.eat("redeclare"):
                self.ident()
                name = self.ident()
                self.skip("=")
                comp.redeclares[name] = self.path()
                if self.peek().val == "(":
                    raise _PErr(f"trailing modification on redeclare {name} is not admitted", self.peek().line, "A0-03", "RF-STRUCTURE")
            else:
                name = prefix + self.path()
                if self.peek().val == "(":
                    self.mods(comp, name + ".")
                if self.eat("="):
                    comp.modifiers[name] = _render(self.expr((",", ")")))
                comp.final_modifiers.update({name} if "final" in pre else set())
                comp.each_modifiers.update({name} if "each" in pre else set())
            self.eat("str")
            self.eat(",")

    def element(self, pm: ParsedModel) -> None:
        line, pre = self.peek().line, set()
        while self.peek().val in ("final", "inner", "parameter", "output"):
            pre.add(self.ident())
        tp, name, arr, binding = self.path(), self.ident(), None, None
        if self.eat("["):
            arr = _render(self.expr(("]",)))
            self.skip("]")
        comp = ParsedComponent(name, tp, {}, set(), {}, "inner" in pre, arr, line=line)
        if self.peek().val == "(":
            self.mods(comp)
        if self.eat("="):
            btoks = self.expr((";", "annotation"))
            binding = _render(btoks[:-1] if len(btoks) > 1 and btoks[-1].kind == "str" else btoks)
        self.eat("str")
        if self.eat("annotation"):
            self.args()
        self.skip(";")
        if name in pm.parameters or name in pm.components or name in pm.outputs:
            raise _PErr(f"duplicate declaration {name}", line)
        if "parameter" in pre:
            pm.parameters[name] = {"type": tp, "binding": binding, "final": "final" in pre, "line": line,
                                   "mods": comp.modifiers}
        elif "output" in pre:
            pm.outputs[name] = binding or ""
        elif binding is not None:
            raise _PErr(f"{name}: value binding on a component declaration", line, "A-06", "RF-BINDING")
        else:
            pm.components[name] = comp

    def equation(self, pm: ParsedModel, target: list[tuple[str, str]] | None = None) -> None:
        line = self.peek().line
        dest = pm.connections if target is None else target
        if self.eat("connect"):
            self.skip("(")
            a = _render(self.expr((",",)))
            self.skip(",")
            b = _render(self.expr((")",)))
            self.skip(")")
            if self.eat("annotation"):
                self.args()
            self.skip(";")
            dest.append((a, b))
        elif self.eat("for") and target is None:
            var = self.ident()
            self.skip("in")
            rng = _render(self.expr(("loop",)))
            self.skip("loop")
            body: list[tuple[str, str]] = []
            while self.peek().val != "end":
                self.equation(pm, body)
            self.skip("end", "for", ";")
            pm.loops.append((var, rng, body))
        else:
            raise _PErr("equation section admits only connect(...) and non-nested for-loops of connect", line, "A-03")


def _parse(toks: list[_Tok], file_path: str, sha: str) -> ParsedModel:
    p = _Parser(toks)
    if p.eat("within"):
        p.skip(";")
    p.skip("model")
    name = p.ident()
    p.eat("str")
    pm = ParsedModel(name, file_path, sha, {}, {}, [], [], {}, {}, {})
    section, ann = "decl", {}
    while not p.eat("end"):
        if p.eat("equation"):
            section = "eq"
        elif p.peek().val == "initial" and p.peek(1).val == "equation":
            p.skip("initial", "equation")
            section = "init"
        elif p.eat("annotation"):
            ann.update(p.args(flat_keys=True))
            p.skip(";")
        elif section == "decl":
            p.element(pm)
        elif section == "eq":
            p.equation(pm)
        else:
            pm.initial_equations.append(_render(p.expr((";",))))
            p.skip(";")
    if p.ident() != name:
        raise _PErr("end name does not match model name", p.peek().line)
    p.skip(";")
    if p.peek().kind != "eof":
        raise _PErr("content after `end <model>;`", p.peek().line, "A0-01")
    for key in ("experiment", "__multiphysics"):
        if key in ann and not isinstance(ann[key], dict):
            raise _PErr(f"annotation {key} must be a structured modification", p.peek().line, "A-13", "RF-STRUCTURE")
    mp = ann.get("__multiphysics") or {}
    for k in ("params", "instances", "observables", "tags"):
        if k in mp and not isinstance(mp[k], list):
            raise _PErr(f"__multiphysics.{k} must be a list", p.peek().line, "A-12", "RF-TRACE")
    def _keyed(key: str) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for d in mp.get(key, []):
            if not isinstance(d, dict) or not isinstance(d.get("name"), str):
                raise _PErr(f"__multiphysics.{key} entries require a string name", p.peek().line, "A-12", "RF-TRACE")
            out[d["name"]] = d
        return out
    pm.trace = {"present": "__multiphysics" in ann, "source": mp.get("source"), "assumptions": mp.get("assumptions"),
                "tags": list(mp.get("tags", [])), "params": _keyed("params"), "instances": _keyed("instances"),
                "observables": [o for o in mp.get("observables", []) if isinstance(o, dict)], "graph": mp.get("graph")}
    pm.experiment = {k: v for k, v in (ann.get("experiment") or {}).items() if k != "__call__"}
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in pm.experiment.values()):
        raise _PErr("experiment keys must bind to numeric values", p.peek().line, "A-13", "RF-STRUCTURE")
    return pm


# ------------------------------------------------------------------ Layer A0: lexical custody
def _layer_a0(source: str, reg: Registry, add) -> list[_Tok] | None:
    lex = reg.meta["lex"]
    if len(source.encode("utf-8")) > reg.meta["max_bytes"]:
        add("A0-01", "RF-STRUCTURE", f"source exceeds {reg.meta['max_bytes']} bytes")
    try:
        toks = _tokenize(source)
    except ValueError as e:
        add("A0-01", "RF-STRUCTURE", f"tokenizer: {e}")
        return None
    banned, kw = set(lex["banned_tokens"]), set(lex["banned_keywords"])
    str_frags = lex["banned_string_fragments"] + [b for b in lex["banned_tokens"] if not b.islower()]
    for path, _ in _refs(toks):
        for b in banned:
            if path == b or path.startswith(b + ".") or b in path.split("."):
                add("A0-02", "RF-CUSTODY", f"custody token '{b}' in '{path}'")
        if any(part.startswith("__") and part != "__multiphysics" for part in path.split(".")):
            add("A0-02", "RF-CUSTODY", f"vendor annotation/identifier '{path}'")
    stack: list[str] = []
    for k, t in enumerate(toks):
        nxt = [x.val for x in toks[k + 1:k + 4]]
        if t.val == "redeclare" and nxt[:3] != ["package", "Medium", "="]:
            add("A0-03", "RF-STRUCTURE", "only `redeclare package Medium = <path>` is admitted", t.line)
        medium_form = t.val == "package" and k and toks[k - 1].val == "redeclare" and nxt[:2] == ["Medium", "="]
        if t.kind == "id" and t.val in kw and not medium_form and not (k and toks[k - 1].val == "."):
            add("A0-03", "RF-STRUCTURE", f"structural keyword '{t.val}' is not admitted", t.line)
        if t.kind == "qid" or (t.kind == "op" and len(t.val) == 2 and t.val[0] == "."):
            add("A0-03", "RF-STRUCTURE", f"token {t.val!r} is outside the W1-compose grammar", t.line)
        if t.kind == "str" and any(f in t.val for f in str_frags):
            add("A0-02", "RF-CUSTODY", f"custody fragment in string literal {t.val[:60]!r}", t.line)
        if t.val == "within" and nxt[:1] != [";"]:
            add("A0-01", "RF-STRUCTURE", "`within <pkg>` is not admitted", t.line)
        if t.val == "uses" and not (k and toks[k - 1].val == "."):
            found = _render(toks[k:_close(toks, k + 1) + 1]) if nxt[:1] == ["("] else _render(toks[k:k + 3])
            if nxt[:1] != ["("] or found != lex["uses_exact"]:
                add("A0-02", "RF-CUSTODY", f"only {lex['uses_exact']} is admitted, found {found}", t.line)
        prev = toks[k - 1].val if k else ""
        if t.val in _OPEN:  # track the owner of each bracket to police annotation / experiment entries
            stack.append(prev if t.val == "(" else "")
        elif t.val in _CLOSE and stack:
            stack.pop()
        elif t.kind == "id" and stack and prev in ("(", ",") and nxt[:1] in (["("], ["="], ["."]):
            allowed = {"annotation": lex["annotations"], "experiment": lex["experiment_keys"]}.get(stack[-1])
            if allowed is not None and (t.val not in allowed or nxt[:1] == ["."] or (stack[-1] == "experiment" and nxt[:1] == ["("])):
                add("A-13", "RF-CUSTODY" if t.val.startswith("__") else "RF-STRUCTURE", f"{stack[-1]} entry '{t.val}' is not admitted", t.line)
    if sum(1 for k, t in enumerate(toks) if t.val == "model" and not (k and toks[k - 1].val == "redeclare")) != 1:
        add("A0-01", "RF-STRUCTURE", "exactly one top-level `model` is required")
    return toks


# ------------------------------------------------------------------ Layer A: authored AST
class _Lint:
    def __init__(self, pm: ParsedModel, reg: Registry, profile: str, allow_pack: bool, strict_trace: bool, add,
                 overridden: frozenset[str] | set[str] = frozenset(), mode: str | None = None):
        self.pm, self.reg, self.add, self.profile, self.allow_pack, self.mode = pm, reg, add, profile, allow_pack, mode
        self.strict, self.ex, self.lex, self.overridden = strict_trace, reg.meta["expr"], reg.meta["lex"], set(overridden)
        self.rows = {n: reg.get_class(c.type_path) or {} for n, c in pm.components.items()}
        self.tags = set(pm.trace["tags"])
        self.parent: dict[str, str] = {}
        self.penv = self._param_env()
        self.ienv = {n: self._inst_env(c) for n, c in pm.components.items()}
        self.port_exists: dict[str, bool] = {}
        self.raw_connections: list[tuple[str, str]] = []

    # --- expression helpers
    def _py(self, toks: list[_Tok]) -> str:
        out, i = [], 0
        while i < len(toks):
            t = toks[i]
            if t.kind == "id" and not (i and toks[i - 1].val == "."):
                j, p = i, t.val
                while j + 2 < len(toks) and toks[j + 1].val == "." and toks[j + 2].kind == "id":
                    p, j = p + "." + toks[j + 2].val, j + 2
                p = self.ex["constants"].get(p, self.ex["functions"].get(p, p))
                out.append({"true": "True", "false": "False"}.get(p, p))
                i = j + 1
                continue
            out.append({"^": "**", "<>": "!="}.get(t.val, t.val))
            i += 1
        return " ".join(out)

    def val(self, text: str, env: dict[str, Any]) -> Any:
        try:
            toks = _tokenize(text)
            if len(toks) == 1 and toks[0].kind == "str":
                return toks[0].val[1:-1]
            refs = _refs(toks)
            if len(refs) == 1 and _render(toks) == refs[0][0] and refs[0][0].startswith(tuple(self.ex["enum_prefixes"])):
                return refs[0][0]
            media = self._media_call(toks)
            if media:
                row, args = media
                return {**row.get("fields", {}), **{k: self.val(_render(v), env) for k, v in args.items()}}
            return eval_expr(self._py(toks), env)
        except Exception:
            return _NA

    def _media_call(self, toks: list[_Tok]):
        refs = _refs(toks)
        row = self.reg.get_class(refs[0][0]) if refs else None
        if not row or row.get("kind") != "media" or refs[0][1] != "(" or toks[-1].val != ")":
            return None
        n = refs[0][0].count(".") * 2 + 1
        args: dict[str, list[_Tok]] = {}
        for part in _split(toks[n + 1:-1], (",",)) if len(toks) > n + 2 else []:
            if len(part) >= 3 and part[1].val == "=":
                args[part[0].val] = part[2:]
        return row, args

    def _param_env(self) -> dict[str, Any]:
        env: dict[str, Any] = {}
        for _ in range(len(self.pm.parameters) + 1):
            grew = False
            for name, p in self.pm.parameters.items():
                if name not in env and p["binding"] is not None:
                    v = self.val(p["binding"], env)
                    if v is not _NA:
                        env[name], grew = v, True
            if not grew:
                break
        return env

    def _inst_env(self, comp: ParsedComponent) -> dict[str, Any]:
        env = {}
        for k, text in comp.modifiers.items():
            if "." not in k or k.endswith(".start"):
                v = self.val(text, self.penv)
                if v is not _NA:
                    env[k] = v
        return env

    def check_expr(self, text: str, where: str, refusal: str = "RF-BINDING", rule: str = "A-06") -> None:
        toks = _tokenize(text)
        for t in toks:
            if t.kind == "id" and t.val in ("time", "if", "der", "initial", "terminal"):
                self.add(rule, refusal, f"{where}: '{t.val}' is not admitted in a parameter expression")
        for path, nxt in _refs(toks):
            head = path.split(".")[0]
            if nxt == "=" or path in ("and", "or", "not", "true", "false", "time", "if", "der"):
                continue
            row = self.reg.get_class(path)
            if nxt == "(" and path not in self.ex["functions"]:
                if not (row and row.get("kind") == "media"):
                    self.add("A-02", "RF-ALLOWLIST" if path.startswith("Modelica.") else refusal,
                             f"{where}: call '{path}' is not admitted")
                elif not self.reg.is_admitted(path, self.profile, self.allow_pack):
                    self.add("A-02", "RF-ALLOWLIST", f"{where}: medium '{path}' not admitted under {self.profile}")
            elif nxt != "(" and not (head in self.pm.parameters or path in self.ex["constants"]
                                     or path in self.ex["banned_constants"]
                                     or path.startswith(tuple(self.ex["enum_prefixes"]))):
                self.add(rule, refusal, f"{where}: '{path}' is not a traced top-level parameter or admitted constant")

    # --- connection sets
    def find(self, x: str) -> str:
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def members(self, ep: str) -> list[str]:
        root = self.find(ep)
        return [e for e in list(self.parent) if self.find(e) == root]

    def port_row(self, ep: str):
        comp, _, port = ep.partition(".")
        row = self.rows.get(comp)
        spec = next((p for p in (row or {}).get("ports", []) if p["name"] == port), None)
        return comp, port, row, spec

    def insts(self, name: str) -> list[str]:
        """Instance names of a (possibly array) component: name, or name[1..n] for an admitted array size."""
        cobj = self.pm.components[name]
        n = self.val(cobj.array_size, self.penv) if cobj.array_size is not None else None
        ok = isinstance(n, (int, float)) and 0 < int(n) <= self.reg.meta["n_max"]
        return [f"{name}[{i}]" for i in range(1, int(n) + 1)] if ok else [name]

    def set_has(self, ep: str, pred) -> list[str]:
        return [m for m in self.members(ep) if m != ep and pred(*self.port_row(m))]

    # --- rules
    def run(self) -> None:
        pm, reg, add, meta = self.pm, self.reg, self.add, self.reg.meta
        if self.profile not in meta["profiles"]:
            add("A-02", "RF-SCOPE", f"profile '{self.profile}' is not one of {meta['profiles']}")
        for name, p in pm.parameters.items():  # A-02 parameter types, A-06a bindings
            tp, mrow = p["type"], reg.get_class(p["type"])
            if not (tp in self.ex["param_types"] or tp.startswith(tuple(self.ex["param_type_prefixes"]))
                    or (mrow and mrow.get("kind") == "media" and reg.is_admitted(tp, self.profile, self.allow_pack))):
                add("A-02", "RF-ALLOWLIST", f"parameter {name}: type {tp} is not admitted", p["line"])
            if p["binding"] is None:
                add("A-07", "RF-MODIFIER-MISSING", f"parameter {name} has no binding (start-only values are K1 traps)", p["line"])
            else:
                self.check_expr(p["binding"], f"parameter {name}")
            for mk, mv in p["mods"].items():
                if mk not in self.lex["param_attributes"]:
                    add("A-06", "RF-BINDING", f"parameter {name}.{mk}: attribute not admitted", p["line"])
                elif mk in ("unit", "displayUnit"):
                    self.rule_unit_attr(name, p, mk, mv)
                else:
                    self.check_expr(mv, f"parameter {name}.{mk}")
        for name, comp in pm.components.items():  # A-02 allowlist, inner, A-14 arrays
            row = self.rows[name]
            if not row or row.get("kind") == "media" or not reg.is_admitted(comp.type_path, self.profile, self.allow_pack):
                add("A-02", "RF-ALLOWLIST", f"{name}: {comp.type_path} is not admitted (profile={self.profile})", comp.line)
                continue
            if comp.is_inner != bool(row.get("inner_required")):
                add("A0-03", "RF-STRUCTURE", f"{name}: `inner` is admitted only (and required) for {row['id']}", comp.line)
            if comp.array_size is not None:
                n = self.val(comp.array_size, self.penv)
                if not isinstance(n, (int, float)) or int(n) != n or not 1 <= int(n) <= meta["n_max"]:
                    add("A-14", "RF-STRUCTURE", f"{name}: array size must be an integer parameter in 1..{meta['n_max']}", comp.line)
                for k in set(comp.modifiers) - comp.each_modifiers:
                    add("A-14", "RF-STRUCTURE", f"{name}: array modifier {k} needs `each`", comp.line)
        live = {n for n, r in self.rows.items() if r and r.get("kind") != "media"}
        self.rule_ports(live)
        for name in sorted(live):
            self.rule_component(name, pm.components[name], self.rows[name])
        self.rule_outputs()
        self.rule_media()
        self.rule_datum(live)
        self.rule_reference(live)
        self.rule_init(live)
        self.rule_graph_policies(live)
        self.rule_trace()
        self.rule_unused()
        start, stop = pm.experiment.get("StartTime", 0), pm.experiment.get("StopTime")
        if stop is not None and not (math.isfinite(stop) and math.isfinite(start) and stop > start):
            add("A-13b", "RF-STRUCTURE", f"experiment StopTime={stop} must be finite and > StartTime={start}")
        elif stop is None and self.mode == "simulate":
            add("A-13b", "RF-STRUCTURE", "simulate mode requires an explicit experiment(StopTime=...) annotation "
                "(--stop-time overrides it but does not replace it)")
        pm.param_values = dict(self.penv)

    def rule_unit_attr(self, name: str, p: dict[str, Any], attr: str, text: str) -> None:
        """parameter X(unit="...") / (displayUnit="..."): a [units] literal of the declared SI type's dimension;
        unit= must additionally be SI itself (scale 1, offset 0)."""
        toks = _tokenize(text)
        units, si = self.reg.meta["units"], self.reg.meta["si_types"]
        unit = toks[0].val[1:-1] if len(toks) == 1 and toks[0].kind == "str" else None
        want = si.get(p["type"].rsplit(".", 1)[-1]) if p["type"].startswith("Modelica.Units.SI.") else None
        scale, offset, dim = units.get(unit, (None, None, None))
        if unit not in units or (want and dim != want) or (attr == "unit" and (scale != 1.0 or offset != 0.0)):
            self.add("A-06", "RF-BINDING", f"parameter {name}.{attr}={text}: must be a known "
                     f"{'SI ' if attr == 'unit' else ''}unit literal of dimension {want or dim}", p["line"])

    def rule_unused(self) -> None:
        """A-06d (warning): a top-level parameter that nothing references is usually a dropped prompt value."""
        pm = self.pm
        texts = [p["binding"] or "" for p in pm.parameters.values()] + [v for p in pm.parameters.values() for v in p["mods"].values()]
        texts += [v for c in pm.components.values() for v in c.modifiers.values()] + [c.array_size or "" for c in pm.components.values()]
        texts += [*pm.initial_equations, *pm.outputs.values(), *(r for _, r, _ in pm.loops)]
        texts += [ep for pair in [*self.raw_connections, *(c for _, _, body in pm.loops for c in body)] for ep in pair]
        texts += [str(o.get("expr", "")) for o in pm.trace["observables"]]
        used = {t.val for text in texts for t in _tokenize(text) if t.kind == "id"}
        for name, p in pm.parameters.items():
            if name not in used:
                self.add("A-06d", "", f"parameter {name} is never used (dropped prompt value?)", p["line"], "warning")

    def rule_ports(self, live: set[str]) -> None:
        add, meta = self.add, self.reg.meta
        for var, rng, body in self.pm.loops:
            parts = rng.split(":")
            lo = self.val(parts[0], self.penv) if len(parts) == 2 else _NA
            hi = self.val(parts[1], self.penv) if len(parts) == 2 else _NA
            if not (isinstance(lo, (int, float)) and isinstance(hi, (int, float))
                    and int(lo) == lo and int(hi) == hi and 1 <= int(lo) <= int(hi)
                    and int(hi) - int(lo) + 1 <= meta["n_max"]):
                add("A-03", "RF-STRUCTURE", f"for-loop range {rng} must be a non-empty integer range <= {meta['n_max']}")
                continue
            for idx in range(int(lo), int(hi) + 1):
                sub = lambda ep: re.sub(rf"\b{re.escape(var)}\b", str(idx), ep)
                for a, b in body:
                    self.pm.connections.append((sub(a), sub(b)))
        conns = self.pm.connections
        self.raw_connections = list(conns)  # authored endpoints (symbolic subscripts) before canonicalization
        for name in live:
            row = self.rows[name]
            for a, b in row.get("rigid", []):
                self.parent[self.find(f"{name}.{a}")] = self.find(f"{name}.{b}")
            for p in row.get("ports", []):
                cond = p.get("exists_if")
                self.port_exists[f"{name}.{p['name']}"] = True if not cond else self.val(cond, self.ienv[name]) is True
        connected, canon_conns = set(), []
        ep_re = re.compile(r"^([A-Za-z_]\w*)(?:\[([^\]]+)\])?\.([A-Za-z_]\w*)(?:\[([^\]]+)\])?$")
        for a, b in conns:
            parsed_ends = [ep_re.match(e.replace(" ", "")) for e in (a, b)]
            if any(m is None for m in parsed_ends):
                add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): malformed endpoint")
                continue
            ends = [f"{m.group(1)}.{m.group(3)}" for m in parsed_ends]
            info = [self.port_row(e) for e in ends]
            bad, c_eps, f_eps = False, [], []
            for raw, m, e, (comp, port, row, spec) in zip((a, b), parsed_ends, ends, info):
                if comp not in self.pm.components:
                    add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): unknown component '{comp}'")
                    bad = True
                elif comp not in live:
                    bad = True
                elif port in row.get("outputs_observer_only", []) + row.get("outputs_unconnectable", []):
                    add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): {e} is an observer-only output")
                    bad = True
                elif spec is None:
                    add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): {e} is not a registry port")
                    bad = True
                elif not self.port_exists.get(e, True):
                    add("A-10", "RF-PORT", f"connect({a}, {b}): conditional port {e} is disabled ({spec['exists_if']})")
                    bad = True
                else:
                    cobj = self.pm.components[comp]
                    cidx, pidx = m.group(2), m.group(4)
                    ci_str, pi_str = "", ""
                    if bool(cidx) != (cobj.array_size is not None) or bool(pidx) != bool(spec.get("array")):
                        add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): invalid array subscript on {raw}")
                        bad = True
                    elif cidx is not None:
                        n = self.val(cobj.array_size, self.penv)
                        k = self.val(cidx, self.penv)
                        if not (isinstance(k, (int, float)) and isinstance(n, (int, float)) and int(k) == k and 1 <= int(k) <= int(n)):
                            add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): component index out of range on {raw}")
                            bad = True
                        else:
                            ci_str = f"[{int(k)}]"
                    if not bad and pidx is not None:
                        k = self.val(pidx, self.penv)
                        np = self.ienv[comp].get("nPorts", 1)
                        if not (isinstance(k, (int, float)) and isinstance(np, (int, float)) and int(k) == k and 1 <= int(k) <= int(np)):
                            add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): port index out of range on {raw}")
                            bad = True
                        else:
                            pi_str = f"[{int(k)}]"
                    c_eps.append(f"{comp}{ci_str}.{port}")
                    f_eps.append(f"{comp}{ci_str}.{port}{pi_str}")
            if bad:
                continue
            ca, cb = (self.reg.get_connector(i[3]["connector"]) for i in info)
            if ca["family"] != cb["family"]:
                add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): {ca['family']} vs {cb['family']} connectors")
                continue
            if ca["family"] == "signal":
                dirs = {ca.get("direction"): info[0], cb.get("direction"): info[1]}
                src, dst = dirs.get("output"), dirs.get("input")
                if not src or not dst or src[2]["tier"] not in dst[3].get("driven_by_tier", []):
                    add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): signals must run from a tier-B output to a driven input")
                    continue
                if ca.get("signal_type", "Real") != cb.get("signal_type", "Real"):
                    add("A-04", "RF-STRUCTURE", f"connect({a}, {b}): {ca.get('signal_type')} vs {cb.get('signal_type')} signal")
                    continue
            for sp in ca.get("same_param", []):  # DATUM-MED
                va, vb = ((self.pm.components[i[0]].modifiers.get(sp) or self.pm.components[i[0]].redeclares.get(sp))
                          for i in info)
                if va != vb:
                    add("A-09", "RF-DATUM", f"DATUM-MED: connect({a}, {b}) joins {sp}={va} with {sp}={vb}")
            self.parent[self.find(ends[0])] = self.find(ends[1])
            connected.update(c_eps)
            canon_conns.append((f_eps[0], f_eps[1]))
        self.pm.connections = canon_conns
        for name in live:  # A-10 dangling physical ports
            row, cobj = self.rows[name], self.pm.components[name]
            for inst in self.insts(name):
                for p in row.get("ports", []):
                    ep, base_ep = f"{inst}.{p['name']}", f"{name}.{p['name']}"
                    if p.get("must_connect") and self.port_exists[base_ep] and ep not in connected:
                        add("A-10", "RF-PORT", f"dangling port {ep}: close it explicitly (e.g. FixedHeatFlow(Q_flow=0))")
                anyp = row.get("must_connect_any")
                if anyp and not any(f"{inst}.{p}" in connected for p in anyp):
                    add("A-10", "RF-PORT", f"{inst}: at least one of {anyp} must be connected")
            rigid = {p for pair in row.get("rigid", []) for p in pair}
            if cobj.array_size is None and not row.get("self_short_ok"):  # A-10b: a multi-port shorted on itself
                by_family = defaultdict(list)
                for p in row.get("ports", []):
                    family = self.reg.get_connector(p["connector"])["family"]
                    if family != "signal" and p["name"] not in rigid and f"{name}.{p['name']}" in connected:
                        group = next((k for k, g in enumerate(row.get("port_groups", [])) if p["name"] in g), -1)
                        by_family[(family, group)].append(self.find(f"{name}.{p['name']}"))
                for (family, _), roots in by_family.items():
                    if len(set(roots)) < len(roots):
                        add("A-10b", "RF-PORT", f"{name}: two {family} ports share one connection set (self-short)")

    def rule_component(self, name: str, comp: ParsedComponent, row: dict[str, Any]) -> None:
        add, env, mods, line = self.add, self.ienv[name], comp.modifiers, comp.line
        init_vars = row.get("init", {}).get("vars", [])
        admitted = {*row.get("mandatory", []), *row.get("optional", []), *row.get("required_values", {}),
                    *row.get("final_required", []), *row.get("bounds", {}), *row.get("datum", {}),
                    *row.get("literal_ok", []), *row.get("binding_ok", {})}
        for k, text in mods.items():  # A-06 binding shapes
            var, _, attr = k.partition(".")
            if attr:
                if attr not in self.lex["var_attributes"]:
                    add("A-06", "RF-BINDING", f"{name}.{k}: only {self.lex['var_attributes']} attributes are admitted", line)
                elif attr == "fixed" and var not in init_vars:
                    add("A-05", "RF-INIT", f"{name}.{var}: fixed= admitted only on init vars {init_vars}", line)
                self.check_expr(text, f"{name}.{k}")
            elif k in row.get("binding_ok", {}):
                self.rule_condition(name, text)
            elif k in row.get("banned_modifiers", []):
                add("A-07", "RF-MODIFIER-BANNED", f"{name}.{k} must never be authored", line)
            elif k not in admitted:
                add("A-06", "RF-BINDING", f"{name}.{k}: not an admitted parameter of {row['id']} (value bindings banned)", line)
            elif k in row.get("literal_table", []):
                if any(t.kind != "num" and t.val not in ("[", "]", ",", ";", "-", "+") for t in _tokenize(text)):
                    add("A-06", "RF-BINDING", f"{name}.{k}: table must be a literal numeric matrix", line)
            else:
                self.check_expr(text, f"{name}.{k}")
                toks = _tokenize(text)
                literal = [t.kind for t in toks if t.val not in ("+", "-")] == ["num"]
                if literal and k not in {*row.get("literal_ok", []), *row.get("required_values", {}), *row.get("datum", {})}:
                    add("A-07", "RF-MODIFIER-BANNED", f"{name}.{k}: bare literal {text}; route it through a traced parameter", line)
        for k in row.get("mandatory", []):  # A-07
            if k not in mods and k not in comp.redeclares:
                add("A-07", "RF-MODIFIER-MISSING", f"{name}: mandatory modifier '{k}' missing ({row['id']})", line)
        for k, want in row.get("required_values", {}).items():
            have = env.get(k, _NA) if k in mods else _NA
            if k in mods and not _same(have, want):
                add("A-07", "RF-MODIFIER-BANNED", f"{name}.{k} = {mods[k]} but {row['id']} requires {want}", line)
        for k, expr in row.get("banned", {}).items():
            if k in mods and self.val(expr, env) is True:
                add("A-07", "RF-MODIFIER-BANNED", f"{name}.{k} = {mods[k]} is banned ({expr})", line)
        for k in row.get("final_required", []):
            if k in mods and k not in comp.final_modifiers:
                add("A-07", "RF-MODIFIER-BANNED", f"{name}.{k} must be declared `final` (Trap T23)", line)
        for rule in row.get("required_if", []):
            if self.val(rule["when"], env) is True and self.val(rule["require"], env) is not True:
                add("A-07", "RF-MODIFIER-BANNED", f"{name}: {rule['when']} requires {rule['require']}", line)
        for k, path in comp.redeclares.items():
            if k in row.get("banned_redeclare", []):
                add("A-07", "RF-MODIFIER-BANNED", f"{name}: redeclare {k} is banned", line)
            elif path not in row.get("redeclare_ok", {}).get(k, []):
                add("A0-03", "RF-STRUCTURE", f"{name}: redeclare {k} = {path} is not admitted", line)
            elif not self.reg.is_admitted(path, self.profile, self.allow_pack):
                add("A-02", "RF-ALLOWLIST", f"{name}: medium {path} not admitted", line)
        rule = row.get("connected_value_rule")
        if rule:
            hit = (self.port_exists.get(f"{name}.{rule['port']}")
                   and bool(self.set_has(f"{name}.{rule['port']}",
                            lambda c, p, r, s: self.pm.components[c].type_path in rule["if_connected_to"])))
            want = rule["then"] if hit else rule["else"]
            if mods.get(rule["param"]) != want:
                add("A-07", "RF-MODIFIER-BANNED", f"{name}.{rule['param']} must be {want} (P-06)", line)
        tags = self.tags | set(self.pm.trace["instances"].get(name, {}).get("tags", []))
        for k, expr in row.get("bounds", {}).items():  # A-08
            if row.get("bound_waivers", {}).get(k) in tags:
                continue
            ok = self.val(expr, env)
            if ok is False:
                add("A-08", "RF-BOUND", f"{name}: bound {expr} violated", line)

    def rule_condition(self, name: str, text: str) -> None:
        for clause in _split(_tokenize(text), ("and", "or")):
            ops = [i for i, t in enumerate(clause) if t.val in _RELOPS]
            lhs = _refs(clause[:ops[0]]) if len(ops) == 1 else []
            if len(lhs) != 1 or _render(clause[:ops[0]]) != lhs[0][0] or "." not in lhs[0][0]:
                self.add("A-06", "RF-BINDING", f"{name}.condition: clause must be `<inst.var> relop <param-expr>`")
                continue
            inst, _, var = lhs[0][0].partition(".")
            row = self.rows.get(inst)
            if not row or row.get("tier") == "B":
                self.add("A-06", "RF-BINDING", f"{name}.condition observes '{inst}', not a physical instance")
                continue
            rhs = _render(clause[ops[0] + 1:])
            self.check_expr(rhs, f"{name}.condition")
            if var in row.get("cutoff_positive", []):
                thr = self.val(rhs, self.penv)
                if not isinstance(thr, (int, float)) or thr <= 0:
                    self.add("A-06", "RF-BOUND", f"{name}.condition: {inst}.{var} cutoff threshold must be > 0 (got {rhs})")

    def _banned_obs(self, ref: str) -> bool:
        inst, _, var = re.sub(r"\[[^\]]*\]", "", ref).partition(".")
        return var.split(".")[0] in self.rows.get(inst, {}).get("banned_observables", [])

    def rule_outputs(self) -> None:
        for name, ref in self.pm.outputs.items():
            refs = _refs(_tokenize(ref)) if ref else []
            if len(refs) != 1 or refs[0][0] != re.sub(r"\[[^\]]*\]", "", ref) or refs[0][0].split(".")[0] not in self.pm.components:
                self.add("A-06", "RF-BINDING", f"output {name} must be a pure component reference, got '{ref}'")
            elif self._banned_obs(ref):
                self.add("A-06", "RF-BINDING", f"output {name} reads {ref}: banned observable (Trap T21)")
        for obs in self.pm.trace["observables"]:
            for path, nxt in _refs(_tokenize(str(obs.get("expr", "")))):
                if nxt != "(" and self._banned_obs(path):
                    self.add("A-06", "RF-BINDING", f"observable {obs.get('name')} reads {path}: banned (Trap T21)")
                head = path.split(".")[0]
                if nxt != "(" and "." in path and head not in self.pm.components and head not in self.pm.parameters:
                    self.add("A-12", "RF-TRACE", f"observable {obs.get('name')} reads {path}: no such component")
            if not obs.get("convention"):
                self.add("A-12c", "", f"observable {obs.get('name')} has no convention= (sign/direction is left to "
                         "G-review)", severity="warning")

    def rule_media(self) -> None:
        texts = [p["binding"] for p in self.pm.parameters.values() if p["binding"]]
        texts += [v for c in self.pm.components.values() for v in c.modifiers.values()]
        for text in texts:
            toks = _tokenize(text)
            for i, t in enumerate(toks):
                media = self._media_call(toks[i:]) if t.kind == "id" and (not i or toks[i - 1].val != ".") else None
                if not media:
                    continue
                row, args = media
                for f in row.get("required_fields", []):
                    if f not in args:
                        self.add("A-07", "RF-MODIFIER-MISSING", f"{row['path']}(): field '{f}' missing (defaults are 1)")
                vals = {**row.get("fields", {}), **{k: self.val(_render(v), self.penv) for k, v in args.items()}}
                if row.get("field_bounds"):
                    for k, v in vals.items():
                        if not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
                            self.add("A-08", "RF-BOUND", f"{row['path']}: field {k} must be positive and finite")
                for a, b in row.get("equal_fields", []):
                    if a in vals and b in vals and vals[a] != vals[b]:
                        self.add("A-07", "RF-MODIFIER-BANNED", f"{row['path']}: {a} != {b} (liquid-only rule cp == cv)")

    def rule_datum(self, live: set[str]) -> None:
        add, pm = self.add, self.pm
        all_toks = [t.val for p in pm.parameters.values() if p["binding"] for t in _tokenize(p["binding"])]
        all_toks += [t.val for c in pm.components.values() for v in c.modifiers.values() for t in _tokenize(v)]
        if any(t in self.ex["banned_constants"] for t in all_toks):
            add("A-09", "RF-DATUM", "DATUM-GN: Modelica.Constants.g_n is banned; bind g to one traced parameter")
        refs: dict[str, set[str]] = defaultdict(set)
        for name in sorted(live):
            comp, row = pm.components[name], self.rows[name]
            tags = self.tags | set(pm.trace["instances"].get(name, {}).get("tags", []))
            for mod, role in row.get("datum", {}).items():
                text = comp.modifiers.get(mod)
                if text is None:
                    continue
                toks = _tokenize(text)
                idents = [t.val for t in toks if t.kind == "id"]
                if "reservoir" in tags and row.get("reservoir_allowed") and role in ("p_atm_fhf", "p_amb"):
                    if role == "p_atm_fhf":
                        if [t.val for t in toks if t.kind != "id"] != ["+"] or len(idents) != 2 or \
                                not all(i in pm.parameters for i in idents):
                            add("A-09", "RF-DATUM", f"DATUM-P-FHF: reservoir {name}.{mod} must be <p_atm_fhf> + <dp_j>")
                        else:
                            refs[role].add(idents[0])
                    continue
                if len(toks) == 1 and toks[0].kind == "id" and toks[0].val in pm.parameters:
                    refs[role].add(toks[0].val)
                    if role == "p_amb" and toks[0].val not in self.overridden and self.penv.get(toks[0].val) == 0 and "vacuum" not in tags:
                        add("A-09", "RF-DATUM", f"DATUM-P-GAS: zero ambient datum {toks[0].val} requires trace tag 'vacuum'")
                elif role == "p_amb" and self.val(text, {}) == 0 and "vacuum" in tags:
                    refs[role].add("0")
                else:
                    add("A-09", "RF-DATUM", f"DATUM: {name}.{mod} = {text} must bind by identity to one top-level "
                        f"{role} parameter")
        for role, names in refs.items():
            if len(names) > 1:
                add("A-09", "RF-DATUM", f"DATUM ({role}): multiple datum parameters {sorted(names)}")
        for n in refs.get("p_atm_fhf", ()):
            if self.penv.get(n) != 0:
                add("A-09", "RF-DATUM", f"DATUM-P-FHF: gauge datum {n} must be 0, got {self.penv.get(n)}")
        tier_c = [n for n in live if self.rows[n].get("tier") == "C"]
        systems = [n for n in live if self.rows[n].get("inner_required")]
        if bool(tier_c) != bool(systems) or len(systems) > 1:
            add("A-09", "RF-DATUM", "DATUM-SYS: exactly one inner system iff a tier-C row is present")
        pressure = {n for n, p in pm.parameters.items() if p["type"].endswith("Pressure")}
        def _pdeps(seeds: set[str]) -> set[str]:
            seen, work = set(seeds), list(seeds)
            while work:
                cur = work.pop()
                bind = (pm.parameters.get(cur) or {}).get("binding")
                if bind:
                    for tok in _tokenize(bind):
                        if tok.kind == "id" and tok.val in pm.parameters and tok.val not in seen:
                            seen.add(tok.val)
                            work.append(tok.val)
            return seen
        for name in live:
            if not self.rows[name].get("no_face_compensation"):
                continue
            for port in self.rows[name].get("ports", []):
                if self.reg.get_connector(port["connector"])["family"] != "translational":
                    continue
                for m in self.set_has(f"{name}.{port['name']}", lambda c, p, r, s: bool(r and r.get("force_source"))):
                    other = pm.components[m.partition(".")[0]]
                    mods = list(other.modifiers.values())
                    for sp in self.rows[other.name].get("ports", []):
                        if self.reg.get_connector(sp["connector"])["family"] == "signal":
                            for d in self.set_has(f"{other.name}.{sp['name']}", lambda c, q, r, s: c != other.name):
                                mods.extend(pm.components[d.partition(".")[0]].modifiers.values())
                    used = _pdeps({t.val for v in mods for t in _tokenize(v) if t.kind == "id"})
                    if used & pressure:
                        add("A-09", "RF-DATUM", f"DATUM-P-FHF: {other.name} applies ambient face compensation on {name}")

    def rule_reference(self, live: set[str]) -> None:
        """DATUM-REF: every galvanic island of a reference_required connector family must contain a
        reference_node port. Islands join connection sets and, within one connector family, each component's
        port_groups (default: all of its active ports of that family)."""
        family = {k["name"]: k["family"] for k in self.reg.connectors.values() if k.get("reference_required")}
        reference: dict[str, bool] = {}
        pairs: list[tuple[str, str]] = []
        for name in sorted(live) if family else ():
            row = self.rows[name]
            ports = {p["name"]: family[p["connector"]] for p in row.get("ports", []) if p["connector"] in family
                     and self.port_exists.get(f"{name}.{p['name']}", True)}
            for inst in self.insts(name):
                reference.update({f"{inst}.{q}": bool(row.get("reference_node")) for q in ports})
                for group in row.get("port_groups") or [list(ports)]:
                    for fam in sorted(set(ports.values())):
                        members = [f"{inst}.{q}" for q in group if ports.get(q) == fam]
                        pairs += [(members[0], m) for m in members]
        pairs += [(a, b) for a, b in self.pm.connections if a in reference and b in reference]
        for members in _groups(pairs, {}):
            if not any(reference[m] for m in members):
                self.add("A-09", "RF-DATUM", f"DATUM-REF: island {members} has no reference node")

    def rule_init(self, live: set[str]) -> None:
        add, pm = self.add, self.pm
        owners: dict[tuple[str, str], list[str]] = defaultdict(list)
        for name in live:
            init = self.rows[name].get("init", {})
            for k, text in pm.components[name].modifiers.items():
                if k.endswith(".fixed") and self.val(text, self.penv) is True:
                    var = k[:-6]
                    if f"{var}.start" not in pm.components[name].modifiers:
                        add("A-05", "RF-INIT", f"{name}.{var}: fixed=true requires an explicit start= value")
                    owners[(name, var)].append("fixed=true")
            for var, flag in init.get("param_fixed", {}).items():
                if self.ienv[name].get(flag) is True:
                    owners[(name, var)].append(f"{flag}=true")
        for eq in pm.initial_equations:  # A-05
            parts = _split(_tokenize(eq), ("=",))
            lhs = parts[0]
            is_der = len(lhs) > 3 and lhs[0].val == "der" and lhs[1].val == "(" and lhs[-1].val == ")"
            ref = _render(lhs[2:-1] if is_der else lhs)
            inst, _, var = ref.partition(".")
            row = self.rows.get(inst) if inst in live else None
            if len(parts) != 2 or not row or var not in row.get("init", {}).get("vars", []):
                add("A-05", "RF-INIT", f"initial equation '{eq}': only <inst.var> = <param-expr> or der(<inst.var>) = 0 "
                    f"on registry init vars")
                continue
            self.check_expr(_render(parts[1]), f"initial equation {eq}", "RF-INIT", "A-05")
            if is_der and (self.val(_render(parts[1]), self.penv) != 0 or var in row.get("init", {}).get("no_der", [])):
                add("A-05", "RF-INIT", f"initial equation '{eq}': der(...) must equal 0 and is disallowed on singular states")
            owners[(inst, var)].append("initial equation")
        groups: dict[tuple, list[str]] = defaultdict(list)
        for (inst, var), how in owners.items():
            if len(how) > 1:
                add("A-11a", "RF-INIT", f"{inst}.{var} initialized more than once ({', '.join(how)})")
            alias = self._effective_alias(inst, var)
            key = self._alias_key(inst, var) or (var, inst)
            groups[key].append(inst)
            if alias and self._ideal(f"{inst}.{alias[0]}"):
                add("A-11a", "RF-INIT", f"{inst}.{var} is clamped by an ideal boundary and must not be initialized")
        for key, insts in groups.items():
            if len(insts) > 1:
                add("A-11a", "RF-INIT", f"aliased state group {key[0]} initialized by {sorted(insts)} (at most once)")
        for name in sorted(live):  # A-11b
            init = self.rows[name].get("init", {})
            for group in init.get("required", []):
                if any((name, v) in owners for v in group):
                    continue
                ok = False
                for v in group:
                    alias = self._effective_alias(name, v)
                    akey = self._alias_key(name, v)
                    if akey and akey in groups:
                        ok = True
                    elif alias and self.port_exists.get(f"{name}.{alias[0]}", True):
                        ok = ok or self._ideal(f"{name}.{alias[0]}")
                if not ok:
                    add("A-11b", "RF-INIT", f"{name}: state {group} has no initialization owner and no ideal/rigid exemption")

    def _alias_key(self, inst: str, var: str) -> tuple | None:
        alias = self.rows[inst].get("init", {}).get("alias", {}).get(var)
        if not alias or not self.port_exists.get(f"{inst}.{alias[0]}", True):
            return None
        ep = f"{inst}.{alias[0]}"
        if self.port_exists.get(f"{inst}.support") and not self._ideal(f"{inst}.support"):
            return (var, self.find(ep), self.find(f"{inst}.support"))
        return (var, self.find(ep))

    def _effective_alias(self, inst: str, var: str) -> list[str] | None:
        alias = self.rows[inst].get("init", {}).get("alias", {}).get(var)
        if alias and self.port_exists.get(f"{inst}.support") and not self._ideal(f"{inst}.support"):
            return None
        return alias

    def _ideal(self, ep: str, seen: frozenset[str] = frozenset()) -> bool:
        if ep in seen:
            return False
        seen = seen | {ep}
        def _is_abs_ideal(c, p, r, s):
            if not (r and r.get("ideal_boundary") and s and self.reg.get_connector(s["connector"])["family"] != "signal"):
                return False
            if self.port_exists.get(f"{c}.support"):
                return p != "support" and self._ideal(f"{c}.support", seen)
            return True
        return bool(self.set_has(ep, _is_abs_ideal))

    def rule_graph_policies(self, live: set[str]) -> None:
        for name in sorted(live):
            row = self.rows[name]
            if row.get("node_policy") == "finite_resistance_only":
                for p in row.get("ports", []):
                    bad = self.set_has(f"{name}.{p['name']}", lambda c, q, r, s: not (r and r.get("finite_resistance_ok")))
                    if bad:
                        self.add("A-10", "RF-NODE", f"{name}.{p['name']} joins {bad} without finite resistance "
                                 f"(node_policy finite_resistance_only)")
            c2 = row.get("c2_rule")
            if c2:
                port = next(p["name"] for p in row["ports"] if p["connector"] != "RealInput")
                if self.set_has(f"{name}.{port}", lambda c, q, r, s: self.pm.components[c].type_path in c2["with"]):
                    drv = self.set_has(f"{name}.{c2['input']}", lambda c, q, r, s: True)
                    if not drv or any(self.pm.components[d.partition(".")[0]].type_path not in c2["drivers"] for d in drv):
                        self.add("A-06", "RF-STRUCTURE", f"{name}: exact position sharing a flange with a mass must be "
                                 f"driven by {c2['drivers']} (C2 driver rule)")

    def rule_trace(self) -> None:
        tr, pm, add = self.pm.trace, self.pm, self.add
        units, si = self.reg.meta["units"], self.reg.meta["si_types"]
        if self.strict and (not tr["present"] or not tr["assumptions"]):
            add("A-12", "RF-TRACE", "__multiphysics(source, assumptions, params) provenance annotation is required")
        for n in set(tr["params"]) - set(pm.parameters):
            add("A-12", "RF-TRACE", f"trace names unknown parameter {n}")
        for n in set(tr["instances"]) - set(pm.components):
            add("A-12", "RF-TRACE", f"trace names unknown instance {n}")
        for name, p in pm.parameters.items():
            t = tr["params"].get(name)
            if t is None:
                continue
            if t.get("kind") not in ("stipulated", "derived", "assumed"):
                add("A-12", "RF-TRACE", f"trace {name}: kind must be stipulated|derived|assumed", p["line"])
            unit, have, v = t.get("unit"), self.penv.get(name), t.get("value")
            is_num = isinstance(have, (int, float)) and not isinstance(have, bool)
            is_lit = bool(p["binding"] and re.fullmatch(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", p["binding"].strip()))
            if is_num and name not in self.overridden:
                need_val = t.get("kind") in ("stipulated", "assumed") or is_lit
                if need_val and unit is None:
                    add("A-12b", "RF-TRACE", f"trace {name}: numeric {t.get('kind')} parameter requires a unit", p["line"])
                    continue
                if (need_val or v is not None) and (not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v)):
                    add("A-12b", "RF-TRACE", f"trace {name}: numeric parameter requires a finite numeric trace value", p["line"])
                    continue
            if unit is None:
                continue
            if unit not in units:
                add("A-12b", "RF-TRACE", f"trace {name}: unknown unit '{unit}'", p["line"])
                continue
            scale, off, dim = units[unit]
            want = si.get(p["type"].rsplit(".", 1)[-1]) if p["type"].startswith("Modelica.Units.SI.") else None
            if want and want != dim:
                add("A-12b", "RF-TRACE", f"trace {name}: unit {unit} ({dim}) contradicts {p['type']} ({want})", p["line"])
            if name not in self.overridden and isinstance(v, (int, float)) and not isinstance(v, bool) and is_num:
                si_val = float(v) * scale + off
                if abs(si_val - have) > 1e-9 * max(1.0, abs(si_val)):
                    add("A-12b", "RF-TRACE", f"trace {name}: {v:g} {unit} = {si_val:g} SI but the model binds {have:g}", p["line"])


def _same(have: Any, want: Any) -> bool:
    if isinstance(want, bool) or isinstance(have, bool):
        return have is want
    if isinstance(want, (int, float)):
        return isinstance(have, (int, float)) and float(have) == float(want)
    return have == want


# ------------------------------------------------------------------ Layer B: pinned OMC
def _messages(text: str) -> list[str]:
    msgs: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if "Warning:" in s or "Error:" in s:
            msgs.append(s)
        elif s.startswith("- ") and msgs:
            msgs[-1] += "\n" + s
    return list(dict.fromkeys(msgs))


def resolved_bounds(pm: ParsedModel, reg: Registry, values: dict[str, Any], tags: set[str]) -> list[str]:
    """B-04: registry bounds over resolved native parameter values (init XML or a run's -output echo);
    honours bound_waivers and multi-parameter bounds such as L1*L2 > M**2."""
    out = []
    for name, comp in pm.components.items():
        row = reg.get_class(comp.type_path) or {}
        own = tags | set(pm.trace["instances"].get(name, {}).get("tags", []))
        cenv = {k[len(name) + 1:]: v for k, v in values.items() if k.startswith(name + ".")}
        for k, expr in row.get("bounds", {}).items():
            if k in cenv and row.get("bound_waivers", {}).get(k) not in own:
                try:
                    ok = eval_expr(expr.replace("^", "**"), cenv)
                except (ValueError, KeyError, ArithmeticError):
                    continue
                if ok is False:
                    out.append(f"{name}: resolved {k}={cenv[k]:g} violates {expr}")
    return out


def _layer_b(source: str, lint: _Lint, omc_env: OmcEnv | None, extra: list[Path], add, classified: list):
    pm, reg, meta = lint.pm, lint.reg, lint.reg.meta
    try:
        env = omc_env or prepare_omc_env()
    except Exception as e:  # noqa: BLE001 - any pin/setup failure is a toolchain refusal
        add("B-01", "RF-TOOLCHAIN", f"OMC sandbox unavailable: {e}")
        return None
    if env.omc_sha256 != meta["omc_sha256"] or env.msl_archive_sha256 != meta["msl_archive_sha256"]:
        add("B-01", "RF-TOOLCHAIN", "OMC binary or MSL archive SHA-256 differs from the registry pin")
        return None
    try:
        bundle = compile_model(env, pm.name, source, extra)
    except CacheError as e:
        add("B-01", "RF-TOOLCHAIN", str(e))
        return None
    out, m = bundle.output, pm.name
    ver = re.search(r"__VERSION__=(.*)", out)
    if not ver or f"v{meta['omc_version']} " not in ver.group(1) + " ":
        add("B-01", "RF-TOOLCHAIN", f"OMC version {ver.group(1) if ver else '?'} != {meta['omc_version']} (or MSL pin failed)")
        return bundle
    if bundle.diagnostics["returncode"] != 0:
        add("B-02", "RF-FLAT", f"omc exited with code {bundle.diagnostics['returncode']}: {out[-300:].strip()}")
    check = re.search(r"__CHECK__=(.*?)__END__", out, re.S)
    bal = re.search(r"has (\d+) equation\(s\) and (\d+) variable\(s\)", check.group(1) if check else "")
    if not check or "completed successfully" not in check.group(1) or not bal or bal.group(1) != bal.group(2):
        add("B-02", "RF-FLAT", f"checkModel failed or unbalanced: {(check.group(1) if check else out)[-400:].strip()}")
    flat_path, xml = bundle.dir / "flat.mo", bundle.file("_init.xml")
    flat = flat_path.read_text(encoding="utf-8", errors="replace") if flat_path.is_file() else ""
    if not flat.strip():
        add("B-02", "RF-FLAT", "instantiateModel produced no flattened output")
    if re.search(r'\bexternal\s+"(?!builtin")', flat):
        add("B-03", "RF-CUSTODY", "instantiated model reaches non-builtin external code")
    try:
        init_values = read_init_xml_values(xml) if xml.is_file() else {}
    except CacheError as e:  # N-2
        add("B-01", "RF-TOOLCHAIN", str(e))
        return bundle
    for message in resolved_bounds(pm, reg, init_values, lint.tags):
        add("B-04", "RF-BOUND", message)
    for ep, exists in lint.port_exists.items():  # B-05 effective conditional ports & flattened component evidence
        comp, _, port = ep.partition(".")
        spec = lint.port_row(ep)[3]
        if flat and spec and spec.get("exists_if"):
            targets = lint.insts(comp) if comp in pm.components else [comp]
            present = all(bool(re.search(rf"(?<![\w.]){re.escape(t)}\.{re.escape(port)}\.", flat)) for t in targets) if exists else any(
                bool(re.search(rf"(?<![\w.]){re.escape(t)}\.{re.escape(port)}\.", flat)) for t in targets)
            if exists != present:
                add("B-05", "RF-PORT", f"conditional port {ep}: authored={exists}, flattened={not exists}")
    for cname, cobj in pm.components.items():
        if flat and not cobj.is_inner and any(not re.search(rf"(?<![\w.]){re.escape(t)}\.", flat) for t in lint.insts(cname)):
            add("B-05", "RF-FLAT", f"component {cname} absent from flattened model")
    fatal = False
    for text in _messages(out):
        c = reg.classify_warning(text)
        c = {**c, "origin": "authored" if f"{m}.mo" in text else "omc/msl"}
        classified.append({k: str(v) for k, v in c.items()})
        if c["disposition"] == "fatal":
            fatal = True
            rule = "B-07" if c["refusal"] == "RF-INIT" else "B-08" if c["id"] == "W-UNIT-AUTH" else "B-06"
            add(rule, c["refusal"], f"{c['id']}: {c['text'][:300]}")
    if not bundle.built and not fatal:
        add("B-07", "RF-FLAT", "translation/build failed or omitted the init XML")
    return bundle


# ------------------------------------------------------------------ public entry points
def lint_source(source: str, *, file_path: str = "<memory>", profile: str = "teach", registry: Registry | None = None,
                run_layer_b: bool = True, omc_env: OmcEnv | None = None, extra_mo_files: list[Path] | None = None,
                strict_trace: bool = True, allow_pack: bool = False, overridden: set[str] | frozenset[str] = frozenset(),
                mode: str | None = None) -> LintReport:
    reg = registry or load_registry(profile=profile)
    source = source.removeprefix("﻿")
    if extra_mo_files is None:
        extra_mo_files = [PACK_PACKAGE_MO] if allow_pack else []
    findings: list[LintFinding] = []
    advisories: list[LintFinding] = []
    status = {"A0": "skipped", "A": "skipped", "B": "skipped"}
    classified: list[dict[str, str]] = []

    def add(rule: str, refusal: str, message: str, line: int | None = None, severity: str = "error") -> None:
        (findings if severity == "error" else advisories).append(LintFinding(rule, refusal, severity, message, line))

    def report(parsed: ParsedModel | None, rows: list[str]) -> LintReport:
        errs = [f for f in findings if f.severity == "error"]
        primary = min(errs, key=lambda f: PRECEDENCE.get(f.refusal, 99)).refusal if errs else None  # C-06
        return LintReport(not errs, profile, primary, findings, parsed, rows, classified, status,
                          bundle, advisories)

    def failed() -> bool:
        return any(f.severity == "error" for f in findings)

    bundle = None
    toks = _layer_a0(source, reg, add)
    status["A0"] = "fail" if findings else "pass"
    if findings or toks is None:
        return report(None, [])
    try:
        pm = _parse(toks, file_path, hashlib.sha256(source.encode("utf-8")).hexdigest())
    except _PErr as e:
        add(e.rule, e.refusal, f"parse: {e}", e.line)
        status["A"] = "fail"
        return report(None, [])
    lint = _Lint(pm, reg, profile, allow_pack, strict_trace, add, overridden, mode)
    lint.run()
    texts = [p["binding"] or "" for p in pm.parameters.values()] + [v for c in pm.components.values() for v in c.modifiers.values()]
    paths = {c.type_path for c in pm.components.values()} | {p["type"] for p in pm.parameters.values()} | {
        r for c in pm.components.values() for r in c.redeclares.values()} | {r for t in texts for r, _ in _refs(_tokenize(t))}
    rows = sorted(reg.get_class(x)["id"] for x in paths if reg.get_class(x))
    status["A"] = "fail" if failed() else "pass"
    if failed() or not run_layer_b:
        return report(pm, rows)
    bundle = _layer_b(source, lint, omc_env, list(extra_mo_files), add, classified)
    status["B"] = "fail" if any(f.rule.startswith("B-") and f.severity == "error" for f in findings) else "pass"
    return report(pm, rows)


def lint_file(mo_path: Path, *, profile: str = "teach", registry: Registry | None = None, run_layer_b: bool = True,
              omc_env: OmcEnv | None = None, extra_mo_files: list[Path] | None = None, strict_trace: bool = True,
              allow_pack: bool = False, overridden: set[str] | frozenset[str] = frozenset(),
              mode: str | None = None) -> LintReport:
    data = Path(mo_path).read_bytes()
    try:
        source = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return LintReport(False, profile, "RF-STRUCTURE", [LintFinding("A0-01", "RF-STRUCTURE", "error",
                          "source is not valid UTF-8")], None, [], [], {"A0": "fail", "A": "skipped", "B": "skipped"})
    return lint_source(source, file_path=str(mo_path), profile=profile, registry=registry, run_layer_b=run_layer_b,
                       omc_env=omc_env, extra_mo_files=extra_mo_files, strict_trace=strict_trace,
                       allow_pack=allow_pack, overridden=overridden, mode=mode)
