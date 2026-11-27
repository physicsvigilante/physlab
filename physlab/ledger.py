"""Conservation and trajectory checks over the native result grid."""
from __future__ import annotations

import math
import re
from bisect import bisect_left
from collections import defaultdict
from itertools import accumulate

from .registry import eval_expr

FLOORS = {
    "K": 1e-6, "Pa": 1e-2, "m": 1e-7, "m/s": 1e-7, "m3": 1e-9,
    "m3/s": 1e-9, "kg": 1e-7, "kg/s": 1e-7, "N": 1e-5, "W": 1e-5,
    "J": 1e-4, "J/K": 1e-7, "W/K": 1e-7, "s": 1e-6, "1/s": 1e-6,
    "N/m": 1e-6, "1": 1e-7, "rad": 1e-6,
}
LEDGER_RTOL = 2e-5
REFINEMENT_RTOL = 0.25 * 2e-4
Series = list[float]
_PATH = re.compile(r"(?:\$\.)?[A-Za-z_]\w*(?:\[\d+\]|\.[A-Za-z_]\w*)*")
eval_expression = eval_expr


def event_split_indices(t: Series, jump_markers=()) -> list[int]:
    """Indices of right event samples. Explicit markers can separate unequal times."""
    if not t or any(not math.isfinite(x) for x in t) or any(a > b for a, b in zip(t, t[1:])):
        raise ValueError("Missing, nonfinite, or decreasing result times")
    splits = set(jump_markers)
    if any(not 0 < i < len(t) for i in splits):
        raise ValueError("Event marker out of range")
    return sorted(splits | {i for i in range(1, len(t)) if t[i - 1] == t[i]})


def stieltjes_split(f, s, splits=()):
    if len(f) != len(s):
        raise ValueError("Quadrature series length mismatch")
    cuts = set(splits)
    increments = (0.0 if i in cuts else (f[i - 1] + f[i]) * 0.5 * (s[i] - s[i - 1])
                  for i in range(1, len(f)))
    return list(accumulate(increments, initial=0.0))


def trapz_split(t, y, splits=()):
    return stieltjes_split(y, t, event_split_indices(t, splits))


def delta_series(x):
    return [v - x[0] for v in x]


def _instances(parsed, scope):
    components = parsed.components
    for c in components.values() if isinstance(components, dict) else components:
        if c.array_size is None:
            yield c, c.name
            continue
        prefixes = {k.split(".", 1)[0] for k in scope if k.startswith(c.name + "[")}
        if not prefixes:
            raise ValueError(f"No native values for component array {c.name}")
        for name in sorted(prefixes):
            yield c, name


def _groups(connections, scope):
    groups = []
    for a, b in connections:
        def _sub_const(ep):
            return re.sub(r"\[([A-Za-z_]\w*)\]",
                          lambda m: f"[{int(scope[m[1]])}]" if isinstance(scope.get(m[1]), (int, float)) else m[0], ep)
        a, b = _sub_const(a), _sub_const(b)
        marker = re.search(r"\[[A-Za-z_]\w*\]", a + b)
        endpoints = [(a, b)]
        if marker:
            loop = marker[0]
            varying = a if loop in a else b
            pattern = re.escape(varying).replace(re.escape(loop), r"\[(\d+)\]")
            indices = {m[1] for key in scope if (m := re.match(pattern + r"\.", key))}
            if not indices:
                raise ValueError(f"No native endpoints for connect({a}, {b})")
            endpoints = [(a.replace(loop, f"[{i}]"), b.replace(loop, f"[{i}]")) for i in sorted(indices)]
        for x, y in endpoints:
            nodes = {x, y}
            for group in groups[:]:
                if group & nodes:
                    nodes.update(group)
                    groups.remove(group)
            groups.append(nodes)
    return [sorted(group) for group in groups]


def _metric(stores, transfers, zero, unit, *, internal_scale=0.0):
    terms = [*stores, *[[-v for v in w] for w, _ in transfers]]
    residual = list(map(math.fsum, zip(*terms))) if terms else zero
    storage_scale = max((math.fsum(map(abs, row)) for row in zip(*stores)), default=0)
    scale = max(storage_scale, sum(s for _, s in transfers) + internal_scale)
    error = max(map(abs, residual))
    limit = FLOORS.get(unit, 1e-5) + LEDGER_RTOL * scale
    return dict(max_abs_residual=error, rel=error / scale if scale else 0.0,
                scale=scale, limit=limit, final=residual[-1], minimum=min(residual), ok=error <= limit)


def evaluate_ledger(parsed, registry, columns, init_values=None, *, profile="teach", events=None, evaluator=None):
    """Check each element from native port fluxes and aggregate external balances."""
    t = columns["time"]
    cuts = event_split_indices(t, events or ())
    zero = [0.0] * len(t)
    scope = {**(init_values or {}), **columns}
    evaluate = evaluator or eval_expression
    energy, mass, entropy = defaultdict(lambda: ([], [])), defaultdict(lambda: ([], [])), defaultdict(lambda: ([], []))
    local, forces, sigma, named, transfers, densities = {}, {}, {}, {}, {}, {}
    exchanges, sink_devices = set(), set()
    connections = _groups(parsed.connections, scope)
    connected = {p for group in connections for p in group}

    def series(value):
        values = value if isinstance(value, list) else [value] * len(t)
        if len(values) != len(t) or not all(map(math.isfinite, values)):
            raise ValueError("Invalid ledger data")
        return values

    def work(power, coordinate=None):
        values = series(power)
        x = t if coordinate is None else series(coordinate)
        total = stieltjes_split(values, x, cuts)
        scale = math.fsum(0.5 * (abs(values[i - 1]) + abs(values[i])) * abs(x[i] - x[i - 1])
                          for i in range(1, len(t)) if i not in cut_set)
        return total, scale

    def book(key, values, family):
        named[key] = {"export": -values[0][-1], "throughput": values[1]}
        energy[family][1].append(values)

    def exchange(key, source, target, values):
        w, scale = values
        transfers[key] = {"from": source, "to": target, "work": w[-1], "scale": scale}
        out = [-x for x in w]
        exchanges.update((id(out), id(w)))
        energy[source][1].append((out, scale))
        energy[target][1].append(values)

    def neg(pair):
        return [-x for x in pair[0]], pair[1]

    def flux(expr):
        s = expr.strip()
        if s == "0":
            return zero, 0.0
        if s.startswith("integral(") and s.endswith(")"):
            return work(read(s[9:-1]))
        if s.startswith("stieltjes(") and s.endswith(")"):
            a, b = s[10:-1].split(",", 1)
            return work(read(a), read(b))
        m_d = re.fullmatch(r"(.+?)\s*\*\s*delta\((.+?)\)(?:\s*/\s*(.+))?", s)
        if m_d:
            coeff = f"({m_d.group(1)}) / ({m_d.group(3)})" if m_d.group(3) else m_d.group(1)
            return work(read(coeff), read(m_d.group(2)))
        return work(read(s))

    cut_set = set(cuts)
    for c, name in _instances(parsed, scope):
        row = registry.get_class(c.type_path)
        if row is None:
            raise ValueError(f"Missing ledger registry row for {c.type_path}")
        law, rid, tier = row.get("ledger", {}), row.get("id", ""), row.get("tier", "")
        role = law.get("role", "")
        inst_env = {k[len(name) + 1:]: v for k, v in scope.items() if k.startswith(name + ".")}

        def read(expr):
            if evaluate is eval_expr:
                return series(eval_expr(expr, scope, time=t, events=cuts, instance_env=inst_env))
            return series(evaluate(expr, {**scope, **inst_env}, time=t, events=cuts))

        def power(expr):
            return work(read(expr))

        def mechanical(port):
            return work(read(f"$.{port}.f"), read(f"$.{port}.s"))

        def store(family, *inputs):
            storage = law["E"][family] if isinstance(law["E"], dict) else law["E"]
            delta = delta_series(read(storage))
            energy[family][0].append(delta)
            local[f"{name}.{family}"] = _metric([delta], inputs, zero, "J")

        def entropy_row(inputs, use_store=True):
            s_expr, sig_expr = law.get("S", "0"), law.get("sigma", "0")
            delta = delta_series(read(s_expr)) if (use_store and s_expr != "0") else zero
            sigma[name] = read(sig_expr) if sig_expr != "0" else zero
            entropy[name][0].append(delta)
            entropy[name][1].extend([*inputs, work(sigma[name])])

        ports = ("flange_a", "flange_b")
        heat = "heatPort" if f"{name}.heatPort" in connected else None
        q_heat = [power(f"$.{heat}.Q_flow")] if heat else []
        s_heat = [power(f"$.{heat}.Q_flow / $.{heat}.T")] if heat else []

        if rid in {"W1-H01", "W1-P01"}:
            store("thermal", power("$.port.Q_flow"))
            entropy_row([power("$.port.Q_flow / $.port.T")])
        elif rid in {"W1-H02", "W1-H03", "W1-H04"}:
            hports = [p["name"] for p in row.get("ports", []) if p["connector"] == "HeatPort"]
            local[name] = _metric([], [power(f"$.{p}.Q_flow") for p in hports], zero, "J")
            entropy_row([power(f"$.{p}.Q_flow / $.{p}.T") for p in hports], use_store=False)
        elif rid in {"W1-H05", "W1-H06", "W1-H07", "W1-H08"}:
            energy["thermal"][1].append(flux(law["W_in"]))
            entropy["boundary"][1].append(flux(law["S_in"]))
        elif rid == "W1-M01":
            p, f = read("$.m * $.v"), read("$.flange_a.f + $.flange_b.f")
            store("mechanical", *[mechanical(port) for port in ports if f"{name}.{port}" in connected])
            forces[f"{name}.impulse"] = _metric([delta_series(p)], [work(f)], zero, "N.s")
            forces[f"{name}.instantaneous"] = _pointwise(read("$.m * $.a"), f, "N")
        elif rid == "W1-M02":
            store("mechanical", *[mechanical(port) for port in ports])
        elif rid == "W1-M03":
            loss = power(law["D"])
            delivered = power("-$.heatPort.Q_flow") if heat else (zero, 0.0)
            exchange(name, "mechanical", "thermal", delivered)
            if not heat:
                if any(read(law["D"])):
                    sink_devices.add(name)
                book(f"{name}.U_unacc", neg(loss), "mechanical")
            local[name] = _metric([loss[0]], [mechanical(p) for p in ports], zero, "J")
            if heat:
                local[f"{name}.heat"] = _metric([loss[0]], [delivered], zero, "J")
                entropy_row(s_heat, use_store=False)
        elif rid in {"W1-M04", "W1-M05", "W1-M06", "W1-M07"}:
            if rid == "W1-M04":
                forces[name] = _pointwise(read("$.flange.s"), read("$.s0"), "m")
            else:
                energy["mechanical"][1].append(flux(law["W_in"]))
                if rid != "W1-M05" and f"{name}.support" in connected:
                    energy["mechanical"][1].append(neg(mechanical("support")))
        elif rid in {"W1-C02", "W1-P02"}:
            p_expr = "$.medium.p" if rid == "W1-C02" else "$.p"
            if "* delta" not in law["W_amb"]:
                raise ValueError(f"Unsupported W_amb form for {rid}: {law['W_amb']}")
            amb_p = law["W_amb"].split("* delta", 1)[0].strip()
            gas_work = work(read("-" + p_expr), read("$.V"))
            book(f"{name}.W_amb", neg(flux(law["W_amb"])), "thermal")
            transfer = work(read(f"({p_expr}) - ({amb_p})"), read("$.V"))
            exchange(name, "thermal", "mechanical", transfer)
            store("thermal", *q_heat, gas_work)
            mports = [port for port in ("flange", *ports) if f"{name}.{port}" in connected]
            local[f"{name}.mechanical"] = _metric([], [transfer, *map(mechanical, mports)], zero, "J")
            mass[name][0].append(delta_series(read(law.get("mass", "0"))))
            entropy_row(s_heat)
        elif tier == "F" and role != "data":
            fports = [p["name"] for p in row.get("ports", []) if p["connector"] == "FlowPort"]
            for port in fports:
                p = f"$.{port}"
                densities[f"{name}.{port}"] = (read(p + ".m_flow"), read(p + ".H_flow"), read("$.medium.cp"))
            if role == "boundary":
                for family, expr in (("hydraulic", law["W_in"]["hydraulic"]), ("thermal", law["W_in"]["thermal"]),
                                     ("mass", law["mass"]), ("entropy", law["S_in"])):
                    target = {"mass": mass, "entropy": entropy}.get(family, energy)
                    target["boundary" if family in {"mass", "entropy"} else family][1].append(flux(expr))
                continue
            hydraulic, thermal, streams, flows = [], [], [], []
            for port in fports:
                p = f"$.{port}"
                flow = p + ".m_flow"
                flows.append(power(flow))
                hydraulic.append(power(f"{p}.p * {flow} / $.medium.rho"))
                thermal.append(power(p + ".H_flow"))
                m_s, h, cp_s = densities[f"{name}.{port}"]
                streams.append(work([mi * ci * math.log(hi / (mi * ci)) if (mi and hi / (mi * ci) > 0) else 0.0
                                     for hi, mi, ci in zip(h, m_s, cp_s)]))
            mass[name][0].append(delta_series(read(law["mass"])))
            mass[name][1].extend(flows)
            if rid == "W1-F01":
                amb = neg(flux(law["W_amb"]["hydraulic"]))
                book(f"{name}.W_amb", amb, "hydraulic")
                store("hydraulic", *hydraulic, amb)
            elif rid == "W1-F04":
                transfer = work(read("$.flowPort.p * $.A"), read("$.s"))
                exchange(name, "hydraulic", "mechanical", transfer)
                local[f"{name}.hydraulic"] = _metric([transfer[0]], hydraulic, zero, "J")
                local[f"{name}.mechanical"] = _metric([], [transfer, mechanical("flange"),
                    *([mechanical("support")] if f"{name}.support" in connected else [])], zero, "J")
            elif rid in {"W1-F02", "W1-F03"}:
                diss = power(law["D"])
                friction = power(f"$.frictionLoss * ({law['D']})")
                missing = read(law["U_unacc"])
                if any(missing):
                    sink_devices.add(name)
                exchange(name, "hydraulic", "thermal", friction)
                book(f"{name}.U_unacc", neg(work(missing)), "hydraulic")
                w_exp = law["W_exp"]["hydraulic"] if isinstance(law["W_exp"], dict) else law["W_exp"]
                elevation = neg(flux(w_exp))
                book(f"{name}.W_exp_elev", elevation, "hydraulic")
                local[f"{name}.hydraulic"] = _metric([diss[0]], [*hydraulic, elevation], zero, "J")
                thermal.append(friction)
            else:
                raise ValueError(f"Unknown F-tier ledger row {rid}")
            store("thermal", *thermal, *q_heat)
            entropy_row([*streams, *s_heat])
        elif rid in {"W1-C03", "W1-C04", "W1-C05"}:
            if rid == "W1-C03":
                amb = neg(flux(law["W_amb"]))
                book(f"{name}.W_amb", amb, "hydraulic")
                c_port = registry.get_connector("FluidPort")["power_in"]["hydraulic"].replace("$.", "$.ports[1].")
                store("hydraulic", flux(c_port), amb)
                mass[name][0].append(delta_series(read(law["mass"])))
                mass[name][1].append(power("$.ports[1].m_flow"))
                local[f"{name}.temperature"] = _pointwise(read("$.medium.T"), series(read("$.medium.T")[0]), "K")
            elif rid == "W1-C04":
                sink = read(law["U_unacc"])
                if any(sink) and profile != "comparator":
                    sink_devices.add(name)
                book(f"{name}.U_unacc", neg(work(sink)), "hydraulic")
            else:
                energy["hydraulic"][1].append(flux(law["W_in"]["hydraulic"]))
                mass["boundary"][1].append(flux(law["mass"]))
        elif role not in {"environment", "signal", "observer", "data"}:
            raise ValueError(f"No conservation equations for {c.type_path}")

    for group in connections:
        key = " | ".join(group)
        for flow, unit in (("Q_flow", "W"), ("m_flow", "kg/s"), ("H_flow", "W")):
            fields = [port + "." + flow for port in group]
            if all(field in scope for field in fields):
                samples = [series(scope[field]) for field in fields]
                local[f"{key}.{flow}"] = _pointwise(list(map(math.fsum, zip(*samples))), zero, unit,
                                                   scale=sum(max(map(abs, v)) for v in samples))
        if any(port + ".f" in scope for port in group):
            values = [series(scope[port + ".f"]) for port in group]
            forces[key] = _pointwise(list(map(math.fsum, zip(*values))), zero, "N",
                                     scale=sum(max(map(abs, v)) for v in values))
        if len(group) > 2 and all(port in densities for port in group):
            production = []
            for sample in zip(*(zip(*densities[port]) for port in group)):
                donors = [(m, h, cp) for m, h, cp in sample if m < 0]
                if len(donors) < 2:
                    production.append(0.0)
                    continue
                mixed = sum(h for _, h, _ in donors) / sum(m * cp for m, _, cp in donors)
                ratios = [(m, cp, h / (m * cp * mixed)) for m, h, cp in donors]
                production.append(math.fsum(-m * cp * (x - 1 - math.log(x)) for m, cp, x in ratios))
            sigma[key] = production
    families = ("thermal", "mechanical", "hydraulic")
    first = {f: _metric(*energy[f], zero, "J") for f in families}
    stores, inputs = _combine(energy.values())
    first["combined"] = _metric(stores, [x for x in inputs if id(x[0]) not in exchanges], zero, "J",
                                internal_scale=sum(x["scale"] for x in transfers.values()))
    masses = {k: _metric(*v, zero, "kg") for k, v in mass.items() if k != "boundary"}
    masses["global"] = _metric(*_combine(mass.values(), boundary_only=True), zero, "kg")
    second = {k: _metric(*v, zero, "J/K") for k, v in entropy.items() if k != "boundary"}
    # Aggregate external entropy flux, every store, and each internal production once.
    productions = [work(v) for v in sigma.values()]
    stores, inputs = [x for a, _ in entropy.values() for x in a], entropy["boundary"][1]
    closure = _metric(stores, inputs + productions, zero, "J/K")
    generation = _metric(stores, inputs, zero, "J/K")
    sigma_min = {k: min(v) for k, v in sigma.items()}
    nonnegative = all(sigma_min[k] >= -FLOORS["W/K"] - LEDGER_RTOL * max((abs(x) for x in v), default=0.0)
                      for k, v in sigma.items())
    energy_ok = not sink_devices and all(x["ok"] for x in [*first.values(), *local.values(), *masses.values(), *forces.values()])
    entropy_ok = nonnegative and generation["minimum"] >= -closure["limit"] and closure["ok"] and all(x["ok"] for x in second.values())
    refusal = "RF-LEDGER-ENERGY" if not energy_ok else "RF-LEDGER-ENTROPY" if not entropy_ok else None
    return dict(first_law=first, elements=local, mass=masses, momentum=forces, transfers=transfers,
                named_terms={term: math.fsum(v["export"] for k, v in named.items() if k.endswith("." + term))
                             for term in ("W_amb", "W_exp_elev", "U_unacc")},
                terms_by_component=named, second_law=dict(elements=second, closure=closure,
                    sigma_min=min(sigma_min.values(), default=0.0), sigma_by_transfer=sigma_min,
                    entropy_closure_rel=closure["rel"], net_entropy_generated=generation["final"],
                    trivial=not second and not sigma),
                ok=refusal is None, verdict="pass" if refusal is None else "fail", refusal=refusal)


def _combine(rows, boundary_only=False):
    rows = list(rows)
    return ([d for stores, _ in rows for d in stores],
            [term for stores, terms in rows if not boundary_only or not stores for term in terms])


def _pointwise(a, b, unit, *, scale=None):
    error = max(abs(x - y) for x, y in zip(a, b))
    if scale is None:
        scale = max(max(map(abs, a)), max(map(abs, b))) if unit != "K" else 0.0
    limit = FLOORS[unit] + LEDGER_RTOL * scale
    return dict(max_abs_residual=error, scale=scale, limit=limit, ok=error <= limit)


def evaluate_observables(parsed, registry, columns, init_values=None, *, events=None, evaluator=None):
    env = {**(init_values or {}), **columns}
    specs = parsed.trace.get("observables", [])
    if isinstance(specs, dict):
        specs = [dict(value, name=name) for name, value in specs.items()]
    mappings = {}
    for c, name in _instances(parsed, env):
        row = registry.get_class(c.type_path)
        for key, expr in (row or {}).get("observables", {}).items():
            mappings[f"{name}.{key}"] = expr.replace("$.", name + ".")
    result = {}
    for spec in specs:
        expr = _PATH.sub(lambda m: mappings.get(m[0], m[0]), spec["expr"])
        value = (evaluator or eval_expression)(expr, env, time=columns["time"],
                                                events=event_split_indices(columns["time"], events or ()))
        values = value if isinstance(value, list) else [value] * len(columns["time"])
        if not all(map(math.isfinite, values)):
            raise ValueError(f"Nonfinite observable {spec['name']}")
        result[spec["name"]] = {"unit": spec["unit"], "values": values}
    return result


def evaluate_refinement(base, refined, units=None, *, base_events=None, refined_events=None, rtol=1e-8):
    t, u = base["time"], refined["time"]
    a, b = event_split_indices(t, base_events or ()), event_split_indices(u, refined_events or ())
    spans = list(zip(zip([0, *a], [*a, len(t)]), zip([0, *b], [*b, len(u)])))
    timing, ok = [], len(a) == len(b)
    excluded = set()
    for (lo, hi), (left, right) in spans:
        dt = max(abs(t[lo] - u[left]), abs(t[hi - 1] - u[right - 1]))
        timing.append(dt)
        scale = max(t[hi - 1] - t[lo], u[right - 1] - u[left])
        ok &= dt <= max(FLOORS["s"], 10.0 * rtol * scale, 1e-9 * scale)
        excluded.update(t[i] for i in range(lo + 1, hi - 1) if not u[left] <= t[i] <= u[right - 1])
    if units is None:
        units = dict.fromkeys(set(base) - {"time"}, "1")
    results = {}
    for name, unit in units.items():
        x, y = base[name], refined[name]
        if any(not math.isfinite(v) for values in (x, y) for v in values):
            raise ValueError(f"Nonfinite refinement signal {name}")
        scale = max(max(x) - min(x), max(y) - min(y))
        floor = max(FLOORS.get(unit, FLOORS["1"]), 10 * rtol * max(map(abs, y)) if rtol > 1e-8 else 0)
        error = 0.0
        for (lo, hi), (left, right) in spans:
            error = max(error, abs(x[lo] - y[left]), abs(x[hi - 1] - y[right - 1]))
            for i in range(lo + 1, hi - 1):
                if not u[left] <= t[i] <= u[right - 1]:
                    continue
                j = bisect_left(u, t[i], left, right)
                value = y[j] if u[j] == t[i] else y[j - 1] + (y[j] - y[j - 1]) * (t[i] - u[j - 1]) / (u[j] - u[j - 1])
                error = max(error, abs(x[i] - value))
        limit = floor + REFINEMENT_RTOL * scale
        results[name] = dict(max_abs_dev=error, rel_dev=error / max(scale, floor), limit=limit, ok=error <= limit)
        ok &= error <= limit
    return dict(ratio=10, max_rel_dev=max((x["rel_dev"] for x in results.values()), default=0),
                event_time_dev=max(timing, default=0), excluded_points=sorted(excluded), signals=results,
                ok=bool(ok), verdict="pass" if ok else "fail", refusal=None if ok else "RF-REFINEMENT")
