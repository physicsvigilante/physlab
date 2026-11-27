"""Conservation and trajectory checks over the native result grid."""
from __future__ import annotations

import ast
import math
import operator
import re
from bisect import bisect_left
from collections import defaultdict
from itertools import accumulate

FLOORS = {
    "K": 1e-6, "Pa": 1e-2, "m": 1e-7, "m/s": 1e-7, "m3": 1e-9,
    "m3/s": 1e-9, "kg": 1e-7, "kg/s": 1e-7, "N": 1e-5, "W": 1e-5,
    "J": 1e-4, "J/K": 1e-7, "s": 1e-6, "1/s": 1e-6, "N/m": 1e-6,
    "1": 1e-7, "rad": 1e-6,
}
LEDGER_RTOL = 2e-5
REFINEMENT_RTOL = 0.25 * 2e-4
Series = list[float]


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


_BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Pow: math.pow}
_POINTWISE = {"ln": math.log, "log": math.log, "exp": math.exp, "sqrt": math.sqrt,
              "abs": abs, "min": min, "max": max, "pos": lambda x: max(x, 0),
              "upwind": lambda flow, incoming, outgoing: incoming if flow >= 0 else outgoing}
_PATH = re.compile(r"(?:\$\.)?[A-Za-z_]\w*(?:\[\d+\]|\.[A-Za-z_]\w*)*")


def eval_expression(expr, env, *, time=None, events=None):
    """Evaluate arithmetic over scalar/trajectory fields without executing source text."""
    names = {}

    def substitute(match):
        name = match[0]
        if name in _POINTWISE or name in {"integral", "stieltjes", "delta"}:
            return name
        token = f"_v{len(names)}"
        names[token] = name
        return token

    # Word boundaries keep the exponent in scientific notation out of the path lexer.
    tree = ast.parse(re.sub(r"(?<![\w.])" + _PATH.pattern, substitute,
                            expr.replace("^", "**")).strip(), mode="eval")

    def series(x):
        return x if isinstance(x, list) else [x] * len(time)

    def apply(fn, *args):
        if any(isinstance(x, list) for x in args):
            size = max(len(x) for x in args if isinstance(x, list))
            return [fn(*row) for row in zip(*(x if isinstance(x, list) else [x] * size for x in args), strict=True)]
        return fn(*args)

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in {int, float}:
            return node.value
        if isinstance(node, ast.Name):
            key = names[node.id]
            return env[key] if key in env else env[key.removeprefix("$.")]
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
            return apply(_BINARY[type(node.op)], visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            return apply(operator.neg if isinstance(node.op, ast.USub) else operator.pos, visit(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            name = node.func.id
            args = [visit(arg) for arg in node.args]
            if name in {"min", "max"} and len(args) == 1 and isinstance(args[0], list):
                return _POINTWISE[name](args[0])
            if name in _POINTWISE:
                return apply(_POINTWISE[name], *args)
            if name == "delta" and len(args) == 1:
                return delta_series(series(args[0]))
            if name == "integral" and len(args) == 1:
                return trapz_split(time, series(args[0]), events or ())
            if name == "stieltjes" and len(args) == 2:
                return stieltjes_split(*map(series, args), event_split_indices(time, events or ()))
        raise ValueError(f"Unsupported expression: {expr}")

    return visit(tree.body)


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

    cut_set = set(cuts)
    for c, name in _instances(parsed, scope):
        row = registry.get_class(c.type_path)
        if row is None:
            raise ValueError(f"Missing ledger registry row for {c.type_path}")
        law = row.get("ledger", {})
        kind = c.type_path.rsplit(".", 1)[-1]
        env = {**scope, **{k[len(name)+1:]: v for k, v in scope.items() if k.startswith(name + ".")}}

        def read(expr):
            return series(evaluate(expr, env, time=t, events=cuts))

        def power(expr):
            return work(read(expr))

        def mechanical(port):
            return work(read(f"$.{port}.f"), read(f"$.{port}.s"))

        def store(family, expr, *inputs):
            storage = law.get("E", expr)
            if isinstance(storage, dict):
                storage = storage.get(family, expr)
            delta = delta_series(read(storage))
            energy[family][0].append(delta)
            local[f"{name}.{family}"] = _metric([delta], inputs, zero, "J")

        def entropy_row(expr, inputs, production):
            delta = delta_series(read(law.get("S", expr))) if expr else zero
            sigma[name] = read(production) if production else zero
            entropy[name][0].append(delta)
            entropy[name][1].extend([*inputs, work(sigma[name])])

        ports = ("flange_a", "flange_b")
        heat = "heatPort" if f"{name}.heatPort" in connected else None
        q_heat = [power(f"$.{heat}.Q_flow")] if heat else []
        s_heat = [power(f"$.{heat}.Q_flow / $.{heat}.T")] if heat else []

        if kind in {"HeatCapacitor", "PhaseChangeBody"}:
            e, s = ("$.C * $.T", "$.C * ln($.T)") if kind == "HeatCapacitor" else ("$.H",
                "$.m * $.c_s * ln(min($.T, $.T_m) / $.T_m) + min(pos($.H), $.m * $.L) / $.T_m"
                " + $.m * $.c_l * ln(max($.T, $.T_m) / $.T_m)")
            store("thermal", e, power("$.port.Q_flow"))
            entropy_row(s, [power("$.port.Q_flow / $.port.T")], None)
        elif kind in {"ThermalConductor", "BodyRadiation", "Convection"}:
            a, b = ("solid", "fluid") if kind == "Convection" else ("port_a", "port_b")
            local[name] = _metric([], [power(f"$.{p}.Q_flow") for p in (a, b)], zero, "J")
            entropy_row(None, [power(f"$.{p}.Q_flow / $.{p}.T") for p in (a, b)],
                        f"$.{a}.Q_flow * (1/$.{b}.T - 1/$.{a}.T)")
        elif kind in {"FixedTemperature", "PrescribedTemperature", "FixedHeatFlow", "PrescribedHeatFlow"}:
            energy["thermal"][1].append(power("-$.port.Q_flow"))
            entropy["boundary"][1].append(power("-$.port.Q_flow / $.port.T"))
        elif kind == "Mass":
            p = read("$.m * $.v")
            f = read("$.flange_a.f + $.flange_b.f")
            store("mechanical", "0.5 * $.m * $.v^2",
                  *[mechanical(port) for port in ports if f"{name}.{port}" in connected])
            forces[f"{name}.impulse"] = _metric([delta_series(p)], [work(f)], zero, "N.s")
            forces[f"{name}.instantaneous"] = _pointwise(read("$.m * $.a"), f, "N")
        elif kind == "Spring":
            store("mechanical", "0.5 * $.c * ($.s_rel - $.s_rel0)^2",
                  *[mechanical(port) for port in ports])
        elif kind == "Damper":
            loss = power("$.lossPower")
            delivered = power("-$.heatPort.Q_flow") if heat else (zero, 0.0)
            exchange(name, "mechanical", "thermal", delivered)
            if not heat:
                if any(read("$.lossPower")):
                    sink_devices.add(name)
                book(f"{name}.U_unacc", ([-x for x in loss[0]], loss[1]), "mechanical")
            local[name] = _metric([loss[0]], [mechanical(p) for p in ports], zero, "J")
            if heat:
                local[f"{name}.heat"] = _metric([loss[0]], [delivered], zero, "J")
                entropy_row(None, s_heat, "$.lossPower / $.heatPort.T")
        elif kind in {"Fixed", "Position", "Force", "ConstantForce"}:
            if kind != "Fixed":
                bound = work(read("$.f_constant"), read("$.s")) if kind == "ConstantForce" else (
                    work(read("-$.flange.f"), read("$.flange.s")))
                energy["mechanical"][1].append(bound)
                if kind != "ConstantForce" and f"{name}.support" in connected:
                    w, scale = mechanical("support")
                    energy["mechanical"][1].append(([-x for x in w], scale))
            else:
                forces[name] = _pointwise(read("$.flange.s"), read("$.s0"), "m")
        elif kind in {"SweptVolume", "IdealGasCylinder"}:
            swept = kind == "SweptVolume"
            p, v, e, s = ("$.medium.p", "$.V", "$.U",
                          "$.m * (1005.45 * ln($.medium.T) - $.medium.R_s * ln($.medium.p))") if swept else (
                              "$.p", "$.V", "$.n * $.C_v * $.T", "$.n * ($.C_v * ln($.T) + $.R * ln($.V))")
            ambient = "system.p_ambient" if swept else "$.p_amb"
            gas_work = work(read("-" + p), read(v))
            ambient_work = work(read("-" + ambient), read(v))
            book(f"{name}.W_amb", ambient_work, "thermal")
            transfer = work(read(f"{p} - {ambient}"), read(v))
            exchange(name, "thermal", "mechanical", transfer)
            store("thermal", e, *q_heat, gas_work)
            mechanical_ports = [port for port in ("flange", *ports) if f"{name}.{port}" in connected]
            local[f"{name}.mechanical"] = _metric([], [transfer, *map(mechanical, mechanical_ports)], zero, "J")
            mass[name][0].append(delta_series(read(law.get("mass", "$.m" if swept else "0"))))
            entropy_row(s, s_heat, None)
        elif ".FluidHeatFlow." in c.type_path:
            fluid_ports = ("flowPort_a", "flowPort_b") if kind in {"Pipe", "Valve"} else ("flowPort",)
            hydraulic, thermal, streams, flows = [], [], [], []
            for port in fluid_ports:
                p = f"$.{port}"
                flow = p + ".m_flow"
                densities[f"{name}.{port}"] = (read(flow), read(p + ".H_flow"), read("$.medium.cp"))
                flows.append(power(flow))
                hydraulic.append(power(f"{p}.p * {flow} / $.medium.rho"))
                thermal.append(power(p + ".H_flow"))
                # At exactly zero flow no stream temperature is defined.
                h, m, cp = densities[f"{name}.{port}"][1], read(flow), read("$.medium.cp")
                streams.append(work([mi * ci * math.log(hi / (mi * ci)) if mi else 0.0
                                     for hi, mi, ci in zip(h, m, cp)]))
            if kind == "Ambient":
                for family, flux in (("hydraulic", hydraulic), ("thermal", thermal),
                                     ("mass", flows), ("entropy", streams)):
                    target = {"mass": mass, "entropy": entropy}.get(family, energy)
                    key = "boundary" if family in {"mass", "entropy"} else family
                    target[key][1].extend(([-x for x in w], scale) for w, scale in flux)
                continue
            m = law.get("mass", "$.medium.rho * $.A * $.s" if kind == "Cylinder" else "$.m")
            cp, T = "$.medium.cp", "$.T"
            mass[name][0].append(delta_series(read(m)))
            mass[name][1].extend(flows)
            if kind in {"OpenTank", "Cylinder"}:
                x = "$.T_port / $.T"
                production = f"pos($.flowPort.m_flow) * {cp} * ({x} - 1 - ln({x}))"
                if kind == "OpenTank":
                    amb = work(read("-$.pAmbient / $.medium.rho"), read(m))
                    book(f"{name}.W_amb", amb, "hydraulic")
                    store("hydraulic", "$.m * $.g * $.level / 2", *hydraulic, amb)
                else:
                    transfer = work(read("$.flowPort.p * $.A"), read("$.s"))
                    exchange(name, "hydraulic", "mechanical", transfer)
                    local[f"{name}.hydraulic"] = _metric([transfer[0]], hydraulic, zero, "J")
                    local[f"{name}.mechanical"] = _metric([], [transfer, mechanical("flange"),
                        *([mechanical("support")] if f"{name}.support" in connected else [])], zero, "J")
            else:
                D = law.get("D", "$.dp * $.V_flow" if kind == "Valve" else "$.pressureDrop * $.volumeFlow")
                friction = power(f"$.frictionLoss * {D}")
                missing_heat = read(law.get("U_unacc", f"(1 - $.frictionLoss) * ({D})"))
                if any(missing_heat):
                    sink_devices.add(name)
                sink = work([-x for x in missing_heat])
                exchange(name, "hydraulic", "thermal", friction)
                book(f"{name}.U_unacc", sink, "hydraulic")
                elevation = power("-$.medium.rho * $.g * $.h_g * $.V_flow") if kind == "Pipe" else (zero, 0.0)
                book(f"{name}.W_exp_elev", elevation, "hydraulic")
                local[f"{name}.hydraulic"] = _metric([power(D)[0]], [*hydraulic, elevation], zero, "J")
                x = f"upwind($.V_flow, $.T_a, $.T_b) / {T}"
                production = f"$.frictionLoss * ({D}) / {T} + abs($.flowPort_a.m_flow) * {cp} * ({x} - 1 - ln({x}))"
                thermal.append(friction)
            store("thermal", f"{m} * {cp} * {T}", *thermal, *q_heat)
            entropy_row(f"{m} * {cp} * ln({T})", [*streams, *s_heat], production)
        elif kind in {"OpenTank", "ValveIncompressible", "Boundary_pT"}:
            rho = "995.586"  # ConstantPropertyLiquidWater in the hydraulic comparator.
            if kind == "OpenTank":
                flux = power(f"$.ports[1].p * $.ports[1].m_flow / {rho}")
                amb = work(read("-$.p_ambient"), read("$.V"))
                book(f"{name}.W_amb", amb, "hydraulic")
                store("hydraulic", "$.m * system.g * $.level / 2", flux, amb)
                mass[name][0].append(delta_series(read("$.m")))
                mass[name][1].append(power("$.ports[1].m_flow"))
                # The comparator uses an adiabatic, single-state liquid without heat recovery.
                local[f"{name}.temperature"] = _pointwise(read("$.medium.T"), series(read("$.medium.T")[0]), "K")
            elif kind == "ValveIncompressible":
                sink = read(f"-$.dp * $.m_flow / {rho}")
                if any(sink) and profile != "comparator":
                    sink_devices.add(name)
                book(f"{name}.U_unacc", work(sink), "hydraulic")
            else:
                energy["hydraulic"][1].append(power(f"-$.ports[1].p * $.ports[1].m_flow / {rho}"))
                mass["boundary"][1].append(power("-$.ports[1].m_flow"))
        elif kind != "System" and not c.type_path.startswith("Modelica.Blocks."):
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
            entropy["junction"][1].append(work(production))

    families = ("thermal", "mechanical", "hydraulic")
    first = {f: _metric(*energy[f], zero, "J") for f in families}
    stores, inputs = _combine(energy.values())
    first["combined"] = _metric(stores, [x for x in inputs if id(x[0]) not in exchanges], zero, "J",
                                internal_scale=sum(x["scale"] for x in transfers.values()))
    masses = {k: _metric(*v, zero, "kg") for k, v in mass.items() if k != "boundary"}
    masses["global"] = _metric(*_combine(mass.values(), boundary_only=True), zero, "kg")
    second = {k: _metric(*v, zero, "J/K") for k, v in entropy.items() if k not in {"boundary", "junction"}}
    # Aggregate external entropy flux, every store, and each internal production once.
    productions = [work(v) for v in sigma.values()]
    stores, inputs = [x for a, _ in entropy.values() for x in a], entropy["boundary"][1]
    closure = _metric(stores, inputs + productions, zero, "J/K")
    generation = _metric(stores, inputs, zero, "J/K")
    sigma_min = {k: min(v) for k, v in sigma.items()}
    nonnegative = all(sigma_min[k] >= -FLOORS["J/K"] - LEDGER_RTOL * work(v)[1]
                      for k, v in sigma.items())
    energy_ok = not sink_devices and all(x["ok"] for x in [*first.values(), *local.values(), *masses.values(), *forces.values()])
    entropy_ok = nonnegative and generation["minimum"] >= -closure["limit"] and closure["ok"] and all(x["ok"] for x in second.values())
    refusal = "RF-LEDGER-ENERGY" if not energy_ok else "RF-LEDGER-ENTROPY" if not entropy_ok else None
    return dict(first_law=first, elements=local, mass=masses, momentum=forces, transfers=transfers,
                named_terms={term: math.fsum(v["export"] for k, v in named.items() if k.endswith("." + term))
                             for term in ("W_amb", "W_exp_elev", "U_unacc")},
                terms_by_component=named, second_law=dict(elements=second, closure=closure,
                    sigma_min=min(sigma_min.values(), default=0.0), sigma_by_transfer=sigma_min,
                    net_entropy_generated=generation["final"]),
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
        if c.type_path == "Modelica.Mechanics.Translational.Sources.ConstantForce":
            mappings[f"{name}.f"] = f"{name}.f_constant"
            mappings.setdefault(f"{name}.applied_force", f"{name}.f_constant")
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
        ok &= dt <= FLOORS["s"] + REFINEMENT_RTOL * scale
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
