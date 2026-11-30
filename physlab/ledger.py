"""Conservation and trajectory checks over the native result grid."""
from __future__ import annotations

import math
import re
from bisect import bisect_left
from collections import defaultdict
from itertools import accumulate

from .registry import eval_expr, load_registry

FLOORS = load_registry().meta["floors"]  # unit floors live in allowlist.toml [floors]
HEAT = "thermal"  # energy family that receives dissipation
INERT_ROLES = {"environment", "signal", "observer", "data"}
LEDGER_RTOL = 2e-5
REFINEMENT_RTOL = 0.25 * 2e-4
RESOLUTION_RTOL = 2e-2  # N-16: the base grid must linearly resolve the refined trajectory (detects undersampling, not accuracy)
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


def _metric(stores, transfers, zero, unit, *, internal_scale=0.0, floors=None):
    terms = [*stores, *[[-v for v in w] for w, _ in transfers]]
    residual = list(map(math.fsum, zip(*terms))) if terms else zero
    storage_scale = max((math.fsum(map(abs, row)) for row in zip(*stores)), default=0)
    scale = max(storage_scale, sum(s for _, s in transfers) + internal_scale)
    error = max(map(abs, residual))
    limit = (floors or FLOORS).get(unit, 1e-5) + LEDGER_RTOL * scale
    return dict(max_abs_residual=error, rel=error / scale if scale else 0.0,
                scale=scale, limit=limit, final=residual[-1], minimum=min(residual), ok=error <= limit)


def _conn(expr, port):
    """Connector expression -> instance expression ("$." is port-relative, "$$." instance-relative)."""
    return expr.replace("$$.", "@@").replace("$.", f"$.{port}.").replace("@@", "$.")


def evaluate_ledger(parsed, registry, columns, init_values=None, *, profile="teach", events=None, evaluator=None):
    """Check each element from native port fluxes and aggregate external balances.

    Dispatch is by registry `ledger.role` and connector data only (storage, transfer, transducer, boundary;
    environment/signal/observer/data are inert); an unknown role fails closed."""
    meta = getattr(registry, "meta", {})
    floors = meta.get("floors") or FLOORS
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
    components = parsed.components.values() if isinstance(parsed.components, dict) else parsed.components
    rows = {c.name: registry.get_class(c.type_path) for c in components}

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

    def metric(stores, inputs, unit="J", **kw):
        return _metric(stores, inputs, zero, unit, floors=floors, **kw)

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
        row = rows[c.name]
        if row is None:
            raise ValueError(f"Missing ledger registry row for {c.type_path}")
        law = row.get("ledger", {})
        role = law.get("role", "")
        inst_env = {k[len(name) + 1:]: v for k, v in scope.items() if k.startswith(name + ".")}

        def read(expr):
            if evaluate is eval_expr:
                return series(eval_expr(expr, scope, time=t, events=cuts, instance_env=inst_env))
            return series(evaluate(expr, {**scope, **inst_env}, time=t, events=cuts))

        def power(expr):
            return work(read(expr))

        # Active physical ports (connected, non-signal), in registry order; array ports use element [1].
        conns = [(p["name"] + ("[1]" if p.get("array") else ""), registry.get_connector(p["connector"]))
                 for p in row.get("ports", [])]
        row_families = [f for _, k in conns for f in k.get("energy_families", ())]
        ports = [(ref, k) for ref, k in conns if k["family"] != "signal" and f"{name}.{ref}" in connected]
        heat_ports = [(ref, k) for ref, k in ports if k.get("energy_families") == [HEAT]]

        def port_power(ref, conn, family):
            spec = conn["power_in"]
            return flux(_conn(spec[family] if isinstance(spec, dict) else spec, ref))

        def powers(family):
            return [port_power(ref, k, family) for ref, k in ports if family in k.get("energy_families", ())]

        for ref, k in ports:
            if k.get("stream"):
                densities[f"{name}.{ref}"] = tuple(read(_conn(k["stream"][v], ref)) for v in ("m_flow", "H_flow", "cp"))

        def entropy_inputs():
            out = []
            for ref, k in ports:
                if k.get("stream"):
                    m_s, h, cp_s = densities[f"{name}.{ref}"]
                    out.append(work([mi * ci * math.log(hi / (mi * ci)) if (mi and hi / (mi * ci) > 0) else 0.0
                                     for hi, mi, ci in zip(h, m_s, cp_s)]))
                elif k.get("entropy_in"):
                    out.append(flux(_conn(k["entropy_in"], ref)))
            return out

        def store(family, *inputs):
            storage = law["E"][family] if isinstance(law["E"], dict) else law["E"]
            delta = delta_series(read(storage))
            energy[family][0].append(delta)
            local[f"{name}.{family}"] = metric([delta], inputs)

        def entropy_row(inputs, use_store=True):
            s_expr, sig_expr = law.get("S", "0"), law.get("sigma", "0")
            delta = delta_series(read(s_expr)) if (use_store and s_expr != "0") else zero
            sigma[name] = read(sig_expr) if sig_expr != "0" else zero
            entropy[name][0].append(delta)
            entropy[name][1].extend([*inputs, work(sigma[name])])

        def stored_mass():
            if "mass" in law:
                mass[name][0].append(delta_series(read(law["mass"])))
                mass[name][1].extend(flux(_conn(k["mass_flow"], ref)) for ref, k in ports if k.get("mass_flow"))

        def unaccounted(values, family):
            if any(values) and profile not in law.get("sink_ok_profiles", []):
                sink_devices.add(name)
            book(f"{name}.U_unacc", neg(work(values)), family)

        if role == "storage":
            fams = list(law["E"]) if isinstance(law["E"], dict) else [law["family"]]
            inputs = {f: powers(f) for f in fams}
            vw = law.get("volume_work")
            if vw:  # p dV boundary work: thermal store <-> mechanical ports, ambient share booked as W_amb
                if "* delta" not in law["W_amb"]:
                    raise ValueError(f"Unsupported W_amb form for {row['id']}: {law['W_amb']}")
                amb_p = law["W_amb"].split("* delta", 1)[0].strip()
                inputs[fams[0]].append(work(read("-" + vw["pressure"]), read(vw["volume"])))
                book(f"{name}.W_amb", neg(flux(law["W_amb"])), fams[0])
                transfer = work(read(f"({vw['pressure']}) - ({amb_p})"), read(vw["volume"]))
                exchange(name, fams[0], vw["to"], transfer)
                local[f"{name}.{vw['to']}"] = metric([], [transfer, *powers(vw["to"])])
            elif law["W_amb"] != "0":
                for f, expr in (law["W_amb"] if isinstance(law["W_amb"], dict) else {fams[0]: law["W_amb"]}).items():
                    amb = neg(flux(expr))
                    book(f"{name}.W_amb", amb, f)
                    inputs[f].append(amb)
            stored_mass()
            for f in fams:
                store(f, *inputs[f])
            if "momentum" in law:
                mom = law["momentum"]
                f = read(mom["f"])
                forces[f"{name}.impulse"] = metric([delta_series(read(mom["p"]))], [work(f)], "N.s")
                forces[f"{name}.instantaneous"] = _pointwise(read(mom["ma"]), f, "N", floors=floors)
            if "temp_invariance" in law:
                temps = read(law["temp_invariance"])
                local[f"{name}.temperature"] = _pointwise(temps, series(temps[0]), "K", floors=floors)
            if law["S"] != "0" or law["sigma"] != "0":
                entropy_row(entropy_inputs())
        elif role == "transfer":
            src = next((f for _, k in ports for f in k.get("energy_families", ()) if f != HEAT), HEAT)
            dissipation = law["D"]
            if dissipation != "0":
                loss = power(dissipation)
                if "friction" in law:  # dissipated into the element's own heat store
                    delivered = power(f"{law['friction']} * ({dissipation})")
                else:  # delivered through a heat port; without one the loss is unaccounted
                    delivered = neg(port_power(*heat_ports[0], HEAT)) if heat_ports else (zero, 0.0)
                exchange(name, src, HEAT, delivered)
                if law["U_unacc"] != "0":
                    unaccounted(read(law["U_unacc"]), src)
                elif not heat_ports and "friction" not in law:
                    if any(read(dissipation)) and profile not in law.get("sink_ok_profiles", []):
                        sink_devices.add(name)
                    book(f"{name}.U_unacc", neg(loss), src)
                if "friction" in law:
                    w_exp = law["W_exp"][src] if isinstance(law["W_exp"], dict) else law["W_exp"]
                    elevation = neg(flux(w_exp))
                    book(f"{name}.W_exp_elev", elevation, src)
                    local[f"{name}.{src}"] = metric([loss[0]], [*powers(src), elevation])
                else:
                    local[name] = metric([loss[0]], powers(src))
                    if heat_ports:
                        local[f"{name}.heat"] = metric([loss[0]], [delivered])
            elif law["U_unacc"] != "0":  # documented sink only
                unaccounted(read(law["U_unacc"]), src)
            else:  # lossless: net port power vanishes
                local[name] = metric([], [x for f in dict.fromkeys(row_families) for x in powers(f)])
            stored_mass()
            if "family" in law:
                store(law["family"], *powers(law["family"]), *([delivered] if "friction" in law else []))
            if "friction" in law:
                entropy_row(entropy_inputs())
            elif law["sigma"] != "0" and (dissipation == "0" or heat_ports):
                entropy_row(entropy_inputs(), use_store=False)
        elif role == "transducer":
            ex = law["exchange"]
            transfer = flux(ex["expr"])
            exchange(name, ex["from"], ex["to"], transfer)
            local[f"{name}.{ex['from']}"] = metric([transfer[0]], powers(ex["from"]))
            local[f"{name}.{ex['to']}"] = metric([], [transfer, *powers(ex["to"])])
            stored_mass()
            if "family" in law:
                store(law["family"], *powers(law["family"]))
            if law["S"] != "0" or law["sigma"] != "0":
                entropy_row(entropy_inputs())
        elif role == "boundary":
            if law["W_in"] != "0":
                for f, expr in (law["W_in"] if isinstance(law["W_in"], dict) else {row_families[0]: law["W_in"]}).items():
                    energy[f][1].append(flux(expr))
            support = law.get("support_work")
            if support and f"{name}.{support}" in connected:
                ref, k = next((r, k) for r, k in ports if r == support)
                energy[k["energy_families"][0]][1].append(neg(port_power(ref, k, k["energy_families"][0])))
            if "mass" in law:
                mass["boundary"][1].append(flux(law["mass"]))
            if law["S_in"] != "0":
                entropy["boundary"][1].append(flux(law["S_in"]))
            if "potential_lock" in law:
                lock = law["potential_lock"]
                forces[name] = _pointwise(read(lock["var"]), read(lock["target"]), lock["unit"], floors=floors)
        elif role not in INERT_ROLES:
            raise ValueError(f"Unknown ledger role {role!r} for {c.type_path}")

    for group in connections:  # connector-driven Kirchhoff flow balances per connection set
        key = " | ".join(group)
        conn = next((registry.get_connector(spec["connector"]) for ep in group
                     for spec in (rows.get(re.sub(r"\[\d+\]", "", ep.split(".")[0])) or {}).get("ports", [])
                     if spec["name"] == re.sub(r"\[\d+\]", "", ep.split(".", 1)[1])), None)
        for flow in (conn or {}).get("flow", []):
            unit = conn.get("flow_units", {}).get(flow)
            fields = [port + "." + flow for port in group]
            if unit is None or not all(field in scope for field in fields):
                continue
            samples = [series(scope[field]) for field in fields]
            check = _pointwise(list(map(math.fsum, zip(*samples))), zero, unit,
                               scale=sum(max(map(abs, v)) for v in samples), floors=floors)
            if conn.get("flow_ledger") == "momentum":
                forces[key] = check
            else:
                local[f"{key}.{flow}"] = check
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
    families = list(meta.get("energy_families") or ("thermal", "mechanical", "hydraulic"))
    families += [f for f in energy if f not in families]
    first = {f: metric(*energy[f]) for f in families}
    stores, inputs = _combine(energy.values())
    first["combined"] = metric(stores, [x for x in inputs if id(x[0]) not in exchanges],
                               internal_scale=sum(x["scale"] for x in transfers.values()))
    masses = {k: metric(*v, "kg") for k, v in mass.items() if k != "boundary"}
    masses["global"] = metric(*_combine(mass.values(), boundary_only=True), "kg")
    second = {k: metric(*v, "J/K") for k, v in entropy.items() if k != "boundary"}
    # Aggregate external entropy flux, every store, and each internal production once.
    productions = [work(v) for v in sigma.values()]
    stores, inputs = [x for a, _ in entropy.values() for x in a], entropy["boundary"][1]
    closure = metric(stores, inputs + productions, "J/K")
    generation = metric(stores, inputs, "J/K")
    sigma_min = {k: min(v) for k, v in sigma.items()}
    nonnegative = all(sigma_min[k] >= -floors["W/K"] - LEDGER_RTOL * max((abs(x) for x in v), default=0.0)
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


def _pointwise(a, b, unit, *, scale=None, floors=None):
    error = max(abs(x - y) for x, y in zip(a, b))
    if scale is None:
        scale = max(max(map(abs, a)), max(map(abs, b))) if unit != "K" else 0.0
    limit = (floors or FLOORS)[unit] + LEDGER_RTOL * scale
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


def _at(ts, ys, x, lo, hi, order=1):
    """Lagrange interpolation of ys(ts) at x from `order` + 1 points inside [lo, hi) (N-16)."""
    j = bisect_left(ts, x, lo, hi)
    if j < hi and ts[j] == x:
        return ys[j]
    k = min(max(j - order // 2 - 1, lo), hi - order - 1) if hi - lo > order else j - 1
    pts = range(k, k + order + 1) if hi - lo > order else (j - 1, j)
    try:
        return sum(ys[a] * math.prod((x - ts[b]) / (ts[a] - ts[b]) for b in pts if b != a) for a in pts)
    except ZeroDivisionError:  # repeated sample times inside a span: linear between neighbours
        return ys[j - 1] + (ys[j] - ys[j - 1]) * (x - ts[j - 1]) / (ts[j] - ts[j - 1]) if j > lo and ts[j] > ts[j - 1] else ys[j]


def evaluate_refinement(base, refined, units=None, *, base_events=None, refined_events=None, rtol=1e-8, floors=None):
    floors = floors or FLOORS
    t, u = base["time"], refined["time"]
    a, b = event_split_indices(t, base_events or ()), event_split_indices(u, refined_events or ())
    # N-6: events within `window` of an episode's first event (e.g. ideal-diode chatter) form one episode, paired at its end
    window = min((t[-1] - t[0]) / max(len(t) - 1, 1), max(floors["s"], 10.0 * rtol * (t[-1] - t[0])))
    for s, x, episodes in ((a, t, []), (b, u, [])):
        for i in s:
            if episodes and x[i] - x[episodes[-1][0]] <= window:
                episodes[-1][1] = i
            else:
                episodes.append([i, i])
        s[:] = [end for _, end in episodes]
    spans = list(zip(zip([0, *a], [*a, len(t)]), zip([0, *b], [*b, len(u)])))
    timing, ok = [], len(a) == len(b)
    excluded = set()
    for (lo, hi), (left, right) in spans:
        dt = max(abs(t[lo] - u[left]), abs(t[hi - 1] - u[right - 1]))
        timing.append(dt)
        scale = max(t[hi - 1] - t[lo], u[right - 1] - u[left])
        ok &= dt <= max(floors["s"], 10.0 * rtol * scale, 1e-9 * scale)
        excluded.update(t[i] for i in range(lo + 1, hi - 1) if not u[left] <= t[i] <= u[right - 1])
    if units is None:
        units = dict.fromkeys(set(base) - {"time"}, "1")
    results = {}
    for name, unit in units.items():
        x, y = base[name], refined[name]
        if any(not math.isfinite(v) for values in (x, y) for v in values):
            raise ValueError(f"Nonfinite refinement signal {name}")
        scale = max(max(x) - min(x), max(y) - min(y))
        floor = max(floors.get(unit, floors["1"]), 10 * rtol * max(map(abs, y)) if rtol > 1e-8 else 0)
        error = 0.0
        coarse = 0.0
        for (lo, hi), (left, right) in spans:
            error = max(error, abs(x[lo] - y[left]), abs(x[hi - 1] - y[right - 1]))
            for i in range(lo + 1, hi - 1):  # refined (quadratic) at base times: convergence of the solution
                if u[left] <= t[i] <= u[right - 1]:
                    error = max(error, abs(x[i] - _at(u, y, t[i], left, right, order=2)))
            for j in range(left + 1, right - 1):  # base (linear) at refined times: does the grid resolve it (N-16)
                if t[lo] <= u[j] <= t[hi - 1]:
                    coarse = max(coarse, abs(y[j] - _at(t, x, u[j], lo, hi)))
        limit, coarse_limit = floor + REFINEMENT_RTOL * scale, floor + RESOLUTION_RTOL * scale
        sig_ok = error <= limit and coarse <= coarse_limit
        results[name] = dict(max_abs_dev=error, rel_dev=error / max(scale, floor), limit=limit, ok=sig_ok,
                             resolution_dev=coarse, resolution_limit=coarse_limit)
        ok &= sig_ok
    return dict(ratio=10, max_rel_dev=max((x["rel_dev"] for x in results.values()), default=0),
                event_time_dev=max(timing, default=0), excluded_points=sorted(excluded), signals=results,
                ok=bool(ok), verdict="pass" if ok else "fail", refusal=None if ok else "RF-REFINEMENT")
