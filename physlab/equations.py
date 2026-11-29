"""G-eq: authoritative machine-readable mathematics (`physlab-math/1`).

A thin, lossless normalization of native OpenModelica output (`dumpXMLDAE(translationLevel="flat")`, `_init.xml`,
the executable's `-output` echo, `_info.json`) plus authored data, each item tagged with a closed provenance
`origin`. physlab never emits derived algebra; if this JSON and the native XML disagree, the XML wins.
"""
from __future__ import annotations

import hashlib, json, re, shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from .omc import CacheError, sha256_file

SCHEMA = "physlab-math/1"
ORIGINS = ("omc_dae_flat", "omc_init_eval", "omc_info_json", "authored_source", "authored_manifest",
           "physlab_resolved", "physlab_registry")
RULE = ("Entries are extracted deterministically from pinned OMC 1.27.1 artifacts or authored model/manifest data. "
        "Any rearrangement, elimination, closed-form result or explanation made downstream must be labelled "
        "origin='llm_derived' by its producer and is never attributed to physlab.")
_GROUPS = ("orderedVariables", "knownVariables", "aliasVariables")
_ATTRS = {"unit": "unit", "quantity": "quantity", "displayUnit": "display_unit", "minValue": "min",
          "maxValue": "max", "nominal": "nominal", "initialValue": "initial_expr", "fixed": "fixed"}


def _text(node):
    raw = node.attrib.get("string", (node.text or "").strip())
    return raw[1:-1] if len(raw) >= 2 and raw[0] == raw[-1] == '"' else raw


def load_dae(path: Path) -> dict:
    """Parse a native dae_flat.xml behind a fail-closed guard on the verified OMC 1.27.1 element paths."""
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as exc:
        raise CacheError(f"dae_flat.xml unreadable: {exc}") from exc
    if root.tag != "dae" or root.find("equations") is None or any(root.find(f"variables/{g}") is None for g in _GROUPS):
        raise CacheError("dae_flat.xml does not match the verified OMC 1.27.1 element paths")
    out = {}
    for group in _GROUPS:
        out[group] = []
        for v in root.findall(f"variables/{group}/variablesList/variable"):
            if "name" not in v.attrib:
                raise CacheError("dae_flat.xml: variable without a name")
            attrs = {key: _text(v.find(f"attributesValues/{a}")) for a, key in _ATTRS.items()
                     if v.find(f"attributesValues/{a}") is not None}
            bind = v.find("bindExpression")
            out[group].append({"name": v.attrib["name"], "variability": v.attrib.get("variability"),
                               "type": v.attrib.get("type"), "flow": v.attrib.get("flow"),
                               "comment": v.attrib.get("comment") or None, **{k: None for k in _ATTRS.values()},
                               **attrs, "fixed": attrs.get("fixed", v.attrib.get("fixed")) == "true",
                               "binding": _text(bind) if bind is not None else None})
    section = lambda path: [(e.attrib.get("id"), (e.text or "").strip()) for e in root.findall(path)]
    out.update(equations=section("equations/equation"), initial_equations=section("initialEquations/equation"),
               initial_algorithms=section("initialEquations/algorithm"), asserts=section("simpleEquations/algorithm"),
               zero_crossings=[_text(z) for z in root.findall("zeroCrossingList/zeroCrossingElement")])
    if not out["equations"] or not all(text for _, text in out["equations"]):
        raise CacheError("dae_flat.xml has an empty equation list")
    return out


def _source(entry):
    info = (entry.get("source") or {}).get("info") or {}
    path = re.sub(r"^.*/(MSL-4\.1\.0|physlab/pack)/", r"\1/", info.get("file", ""))
    return {"file": path, "line": info.get("lineStart")} if info else None


def build_math(bundle, parsed, registry, *, values=None, overrides=(), observed=None, provenance=None, solver=False):
    """physlab-math/1 for one compiled model. `values` is a run's -output echo; without it the compiled
    _init.xml start values are reported (and overridden parameters without a read-back stay null)."""
    dae = load_dae(bundle.file("_dae_flat.xml"))
    try:
        info = json.loads(bundle.file("_info.json").read_text(encoding="utf-8"))
        info_eqs = info["equations"]
    except (OSError, ValueError, KeyError) as exc:
        raise CacheError(f"_info.json does not match the verified OMC 1.27.1 layout: {exc}") from exc
    init = {sv.attrib["name"]: sv for sv in ET.parse(bundle.file("_init.xml")).getroot().findall(".//ScalarVariable")}
    evaluated = {}
    for name, sv in init.items():
        start = next(iter(sv), sv).attrib.get("start")
        try:
            evaluated[name] = float(start) if start not in ("true", "false") else start == "true"
        except (TypeError, ValueError):
            pass
    evaluated.update(values or {})
    requested = {o["param"]: o["requested"] for o in overrides}
    known = {v["name"]: v for v in dae["knownVariables"]}
    states = {k for k, v in info.get("variables", {}).items() if v.get("kind") == "state"}
    pick = lambda v, *keys: {k: v[k] for k in keys}
    parameters = [{**pick(v, "name", "type", "variability", "unit", "quantity", "comment", "binding"),
                   "value": None if values is None and v["name"] in requested else evaluated.get(v["name"]),
                   "authored": v["name"] in parsed.parameters,
                   "changeable": init[v["name"]].attrib.get("isValueChangeable") == "true" if v["name"] in init else None,
                   "override_requested": requested.get(v["name"]), "origin": {"binding": "omc_dae_flat", "value": "omc_init_eval"}}
                  for v in dae["knownVariables"] if v["variability"] in ("parameter", "constant")]
    variables = [{**pick(v, "name", "type", "variability", "unit", "quantity", "display_unit", "min", "max", "nominal",
                         "comment", "fixed", "flow", "initial_expr"), "origin": "omc_dae_flat",
                  "kind": "state" if v["name"] in states else "algebraic" if v["variability"] == "continuous" else "discrete"}
                 for v in dae["orderedVariables"]]
    aliases = {v["name"]: {**pick(v, "name", "unit", "quantity", "flow", "comment"), "origin": "omc_dae_flat",
                           "sign": -1 if (v["binding"] or "").startswith("-") else 1,
                           "target": (v["binding"] or "").lstrip("-").strip("() ")} for v in dae["aliasVariables"]}
    eqs = [{"id": f"eq{i}", "text": text, "origin": "omc_dae_flat"} for i, text in dae["equations"]]

    components = list(parsed.components.values() if isinstance(parsed.components, dict) else parsed.components)
    remaps = {f"{c.name}.{k}": e.replace("$.", c.name + ".") for c in components
              for k, e in ((registry.get_class(c.type_path) or {}).get("observables") or {}).items()}
    observables = []
    for spec in parsed.trace.get("observables", []):
        mapped = re.sub(r"[A-Za-z_]\w*(?:\[\d+\]|\.[A-Za-z_]\w*)*", lambda m: remaps.get(m[0], m[0]), str(spec.get("expr", "")))
        resolved, chain, ids = [], [], []
        for token in sorted(set(re.findall(r"[A-Za-z_]\w*(?:\[\d+\])?(?:\.[A-Za-z_]\w*(?:\[\d+\])?)*", mapped))):
            if token in known and known[token]["variability"] in ("parameter", "constant"):
                resolved.append({"var": token, "sign": 1, "resolves_to": token, "kind": "parameter",
                                 "binding": known[token]["binding"]})
                continue
            var, sign = token, 1
            while var in aliases and len(chain) < 64:  # follow the native signed alias chain
                a = aliases[var]
                chain.append({"var": var, "sign": a["sign"], "target": a["target"], "comment": a["comment"]})
                var, sign = a["target"], sign * a["sign"]
            resolved.append({"var": token, "sign": sign, "resolves_to": var, "kind": "variable"})
            pattern = re.compile(rf"(?<![\w.$]){re.escape(var)}(?![\w.(])")
            ids += [e["id"] for e in eqs if pattern.search(e["text"]) and e["id"] not in ids]
        seen = (observed or {}).get(spec.get("name"), {})
        observables.append({"name": spec.get("name"), "authored_expr": spec.get("expr"), "registry_mapped_expr": mapped,
                            "unit": spec.get("unit"), "convention": spec.get("convention"), "alias_chain": chain,
                            "resolved_vars": resolved, "defining_equation_ids": ids,
                            "defining_equations": [e["text"] for e in eqs if e["id"] in ids],
                            "initial_value": seen.get("initial"), "final_value": seen.get("final"),
                            "origin": "physlab_resolved", "expr_origin": "authored_manifest"})
    whens = [e for e in info_eqs if e.get("tag") == "when"]
    math = {
        "schema": SCHEMA,
        "provenance": {"authoritative_extracted_only": True, "contains_llm_derivations": False, "provenance_rule": RULE,
                       "origin_enum": list(ORIGINS), **(provenance or {}), "model_class": parsed.name,
                       "dae_flat_xml_sha256": sha256_file(bundle.file("_dae_flat.xml")),
                       "info_json_sha256": sha256_file(bundle.file("_info.json")),
                       "evaluated_values": "run -output echo" if values is not None else "compiled _init.xml start values"},
        "components": [{"name": c.name, "type_path": c.type_path, "row_id": (registry.get_class(c.type_path) or {}).get("id"),
                        "tags": {"values": sorted(parsed.trace["instances"].get(c.name, {}).get("tags", [])),
                                 "origin": "authored_manifest"}, "origin": "authored_source"} for c in components],
        "connections": _connection_sets(parsed, registry, components),
        "parameters": parameters, "variables": variables, "aliases": list(aliases.values()), "equations": eqs,
        "initial_conditions": {
            "fixed_starts": [{"var": v["name"], "expr": v["initial_expr"], "unit": v["unit"], "origin": "omc_dae_flat"}
                             for v in dae["orderedVariables"] + dae["knownVariables"]
                             if v["fixed"] and v["initial_expr"] is not None and v["variability"] == "continuous"],
            "initial_equations": [{"id": f"init{i}", "text": t, "origin": "omc_dae_flat"} for i, t in dae["initial_equations"]],
            "initial_algorithms": [{"id": f"initalg{i}", "text": t, "origin": "omc_dae_flat"} for i, t in dae["initial_algorithms"]]},
        "constraints": {
            "asserts": [{"id": f"assert{i}", "text": t, "origin": "omc_dae_flat"} for i, t in dae["asserts"]],
            "variable_bounds": [{"var": v["name"], "min": v["min"], "max": v["max"], "unit": v["unit"], "origin": "omc_dae_flat"}
                                for v in dae["orderedVariables"] + dae["aliasVariables"] if v["min"] or v["max"]],
            "zero_crossings": [{"expr": z, "origin": "omc_dae_flat"} for z in dae["zero_crossings"]],
            "termination_events": [{"uses": e.get("uses", []), "equation": e.get("equation", []), "source": _source(e),
                                    "text_binding": [known[u]["binding"] for u in e.get("uses", []) if u in known],
                                    "condition_equations": [x["text"] for u in e.get("uses", []) if u.startswith("$when")
                                                            for x in eqs if x["text"].startswith(u + " ")],
                                    "origin": "omc_info_json"} for e in whens]},
        "observable_relationships": observables,
        "solver_causal": {"states": sorted(states), "origin": "omc_info_json", "equations": [
            {**pick(e, *(k for k in ("eqIndex", "section", "tag", "defines", "uses", "equation") if k in e)),
             "source": _source(e)} for e in info_eqs]} if solver else None,
    }
    check_invariants(math)
    return math


def _connection_sets(parsed, registry, components):
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    for a, b in parsed.connections:
        parent[find(a)] = find(b)
    sets = {}
    for node in list(parent):
        sets.setdefault(find(node), []).append(node)
    rows = {c.name: registry.get_class(c.type_path) or {} for c in components}
    out = []
    for i, members in enumerate(sorted(sorted(m) for m in sets.values()), 1):
        comp, _, port = re.sub(r"\[\d+\]", "", members[0]).partition(".")
        spec = next((p for p in rows.get(comp, {}).get("ports", []) if p["name"] == port), None)
        conn = registry.get_connector(spec["connector"]) if spec else {}
        out.append({"set_id": f"c{i}", "connector": conn.get("name"), "members": members,
                    "flow_vars": [f"{m}.{f}" for m in members for f in conn.get("flow", [])],
                    "potential_vars": [f"{m}.{v}" for m in members for v in conn.get("potential", [])],
                    "flow_direction": "positive into component", "origin": "authored_source",
                    "registry_origin": "physlab_registry"})
    return out


def check_invariants(math: dict) -> None:
    """Contract-tested provenance invariants: extracted-only, no LLM derivations, closed origin enum."""
    prov = math["provenance"]
    if prov["authoritative_extracted_only"] is not True or prov["contains_llm_derivations"] is not False:
        raise CacheError("physlab-math/1 provenance invariants violated")
    stack = [math]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for key, value in node.items():
                tags = value.values() if isinstance(value, dict) else [value]
                if key in ("origin", "expr_origin", "registry_origin") and not set(tags) <= set(ORIGINS):
                    raise CacheError(f"origin {value!r} is outside the closed physlab-math/1 enum")
                stack.append(value)
        elif isinstance(node, list):
            stack.extend(node)


def write_math(folder: Path, bundle, math: dict) -> dict:
    """Write math.json plus a byte copy of the native XML authority into the run directory; return receipt.math."""
    xml = folder / bundle.file("_dae_flat.xml").name
    shutil.copyfile(bundle.file("_dae_flat.xml"), xml)
    text = (json.dumps(math, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=1) + "\n").encode("utf-8")
    (folder / "math.json").write_bytes(text)
    return {"path": "math.json", "schema": SCHEMA, "sha256": hashlib.sha256(text).hexdigest(),
            "dae_flat_xml_sha256": sha256_file(xml)}
