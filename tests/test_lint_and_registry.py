"""R1a-2 tests: registry + Layer A0/A/B G-lint (runs under unittest or pytest).

    C:\\Users\\samee\\miniconda3\\python.exe -m unittest tests.test_lint_and_registry -v
Live Layer B tests run the pinned isolated OMC 1.27.1 + MSL 4.1.0 sandbox (skipped if omc.exe is absent).
"""
from __future__ import annotations

import dataclasses
import hashlib
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physlab import omc  # noqa: E402
from physlab.lint import lint_file, lint_source  # noqa: E402
from physlab.registry import REFUSAL_CODES, eval_expr, load_registry  # noqa: E402

REG = load_registry()
REG_C = load_registry(profile="comparator")  # M-next-2 C-02.6 (RC-4c): Tier C lives in comparator.toml
HAVE_OMC = omc.DEFAULT_OMC.is_file()
_ENV: list = []
SI, HT, TR = "Modelica.Units.SI.", "Modelica.Thermal.HeatTransfer.", "Modelica.Mechanics.Translational."
FHF, FL, BS = "Modelica.Thermal.FluidHeatFlow.", "Modelica.Fluid.", "Modelica.Blocks.Sources."
PACK = "PhysLab.Pack."
WATER = FHF + "Media.Medium(rho=995.586, cp=4184.0, cv=4184.0, lambda=0.6, nu=1e-6)"


def omc_env():
    if not _ENV:
        _ENV.append(omc.prepare_omc_env())
    return _ENV[0]


def P(name, typ, binding, unit=None, value=None, kind="stipulated", final=False, trace=True):
    return dict(name=name, typ=typ, binding=binding, unit=unit, value=value, kind=kind, final=final, trace=trace)


def _num(text):
    try:
        return float(text)
    except ValueError:
        return None


def build(name, params, comps, eqs, *, init=(), tags=(), instances=None, graph=None, observables=(), outputs=()):
    """Assemble a W1-compose model with a complete __multiphysics provenance trace."""
    lines, trace = [f"model {name}"], []
    for p in params:
        typ = p["typ"] if "." in p["typ"] or p["typ"] in ("Real", "Integer", "Boolean") else SI + p["typ"]
        lines.append(f"  {'final ' if p['final'] else ''}parameter {typ} {p['name']} = {p['binding']};")
        if p["trace"]:
            v = p["value"] if p["value"] is not None else _num(p["binding"])
            parts = [f'name="{p["name"]}"', f'kind="{p["kind"]}"', 'source="R1a-2 fixture"']
            parts += [f'unit="{p["unit"]}"'] if p["unit"] else []
            parts += [f"value={float(v)!r}"] if v is not None and p["unit"] else []
            trace.append("p(" + ", ".join(parts) + ")")
    lines += [f"  {c};" for c in comps] + [f"  output {o};" for o in outputs]
    if init:
        lines += ["initial equation"] + [f"  {e};" for e in init]
    lines += ["equation"] + [f"  connect({a}, {b});" for a, b in eqs]
    q = lambda xs: "{" + ", ".join(f'"{x}"' for x in xs) + "}"
    mp = ['source="physlab R1a-2 fixture"', f'assumptions={q(["lumped", "constant properties"])}',
          "params={" + ", ".join(trace) + "}"]
    mp += [f"tags={q(tags)}"] if tags else []
    if instances:
        mp.append("instances={" + ", ".join(f'i(name="{k}", tags={q(v)})' for k, v in instances.items()) + "}")
    if observables:
        mp.append("observables={" + ", ".join(f'o(name="{n}", expr="{e}", unit="{u}")' for n, e, u in observables) + "}")
    if graph:
        comps_g, edges_g = graph
        mp.append(f"graph=Graph(components={q(comps_g)}, edges={{" + ", ".join(q(e) for e in edges_g) + "})")
    lines.append(f'  annotation(__multiphysics({", ".join(mp)}), experiment(StartTime=0, StopTime=1, Interval=0.01), '
                 'uses(Modelica(version="4.1.0")));')
    return "\n".join(lines + [f"end {name};", ""])


# ------------------------------------------------------------------ fixtures (W1-compose / comparator)
B1_PARAMS = [P("m_body", "Mass", "2.0", "kg"), P("k_spring", "TranslationalSpringConstant", "8.0", "N/m"),
             P("d_damp", "TranslationalDampingConstant", "2.0", "N.s/m"), P("x_i", "Position", "1.0", "m"),
             P("v_i", "Velocity", "0.0", "m/s"), P("C_body", "HeatCapacity", "2.0", "J/K"),
             P("T_i", "Temperature", "300.0", "K"), P("T_amb", "Temperature", "300.0", "degC", 26.85),
             P("G_cond", "ThermalConductance", "0.2", "W/K"), P("Gr_rad", "Area", "0.15", "m2")]
B1_COMPS = [TR + "Components.Fixed ground(s0=0.0)", TR + "Components.Spring spring(c=k_spring, s_rel0=0.0)",
            TR + "Components.Damper damper(d=d_damp, useHeatPort=true)",
            TR + "Components.Mass body(m=m_body, L=0.0, s(start=x_i, fixed=true), v(start=v_i, fixed=true))",
            HT + "Components.HeatCapacitor cap(C=C_body, T(start=T_i, fixed=true))",
            HT + "Components.ThermalConductor cond(G=G_cond)", HT + "Components.BodyRadiation rad(Gr=Gr_rad)",
            HT + "Sources.FixedTemperature amb(T=T_amb)"]
B1_EQS = [("ground.flange", "spring.flange_a"), ("ground.flange", "damper.flange_a"),
          ("spring.flange_b", "body.flange_a"), ("damper.flange_b", "body.flange_a"), ("damper.heatPort", "cap.port"),
          ("cap.port", "cond.port_a"), ("cond.port_b", "amb.port"), ("cap.port", "rad.port_a"), ("rad.port_b", "amb.port")]
B1_GRAPH = (["ground", "spring", "damper", "body", "cap", "cond", "rad", "amb"], [list(e) for e in B1_EQS])


def b1(**kw):
    return build("B1DampedThermal", kw.pop("params", B1_PARAMS), kw.pop("comps", B1_COMPS), kw.pop("eqs", B1_EQS), **kw)


B2_PARAMS = [P("A_p", "Area", "0.01", "m2"), P("V_c", "Volume", "0.0005", "L", 0.5), P("s_i", "Position", "0.05", "cm", 5.0),
             P("p_amb", "AbsolutePressure", "100000.0", "kPa", 100.0), P("p_i", "AbsolutePressure", "120000.0", "bar", 1.2),
             P("T_i", "Temperature", "320.0", "K"), P("g", "Acceleration", "9.8", "m/s2"),
             P("b_amp", "Length", "0.005", "mm", 5.0),
             P("f_drive", "Frequency", "1.0/(2.0*Modelica.Constants.pi)", "Hz", kind="derived")]


def b2(energy="DynamicFreeInitial", clamp=True, extra_comps=(), extra_eqs=()):
    comps = ["inner " + FL + "System system(g=g, p_ambient=p_amb, T_ambient=T_i)",
             FL + "Machines.SweptVolume gas(redeclare package Medium = Modelica.Media.Air.SimpleAir, nPorts=0, "
             "use_portsData=false, use_HeatTransfer=true, pistonCrossArea=A_p, clearance=V_c, "
             "massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial, "
             f"energyDynamics=Modelica.Fluid.Types.Dynamics.{energy}, p_start=p_i, use_T_start=true, T_start=T_i)",
             TR + "Sources.Position drive(exact=true, useSupport=false)",
             BS + "Sine wave(amplitude=b_amp, f=f_drive, phase=0.0, offset=s_i, startTime=0.0, continuous=false)"]
    eqs = [("wave.y", "drive.s_ref"), ("drive.flange", "gas.flange")]
    if clamp:
        comps.append(HT + "Sources.FixedTemperature clamp(T=T_i)")
        eqs.append(("clamp.port", "gas.heatPort"))
    return build("B2IsothermalPiston", B2_PARAMS, comps + list(extra_comps), eqs + list(extra_eqs))


DRAIN_PARAMS = [P("water", FHF + "Media.Medium", WATER), P("A_t", "Area", "0.5", "m2"), P("h_i", "Height", "1.0", "m"),
                P("h_max", "Height", "2.0", "m"), P("h_cut", "Height", "0.25", "cm", 25.0),
                P("g", "Acceleration", "9.8", "m/s2"), P("p_atm_fhf", "Pressure", "0.0", "Pa"),
                P("T_i", "Temperature", "293.15", "degC", 20.0), P("C_d", "Real", "0.6", "1"),
                P("a_orf", "Area", "0.002", "cm2", 20.0), P("P_h", "HeatFlowRate", "2000.0", "kW", 2.0),
                P("dp_0", "Pressure", "water.rho*g*h_i", final=True, trace=False),
                P("Kv_1", "VolumeFlowRate", "C_d*a_orf*sqrt(2.0*dp_0/water.rho)", final=True, trace=False)]
VALVE = (FHF + "Components.Valve valve(medium=water, m=0.0, T0=T_i, T0fixed=false, frictionLoss=1.0, "
         "LinearCharacteristic=true, y1=1.0, Kv1=Kv_1, kv0=0.01, dp0=dp_0, rho0=water.rho)")
DRAIN_COMPS = [FHF + "Components.OpenTank tank(medium=water, ATank=A_t, hTank=h_max, g=g, pAmbient=p_atm_fhf, T0=T_i, "
               "T0fixed=true, useHeatPort=true)", VALVE,
               FHF + "Sources.Ambient atm(medium=water, constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_i, "
               "usePressureInput=false, useTemperatureInput=false)", BS + "Constant opening(k=1.0)",
               HT + "Sources.FixedHeatFlow heater(Q_flow=P_h, alpha=0.0, T_ref=T_i)",
               'Modelica.Blocks.Logical.TerminateSimulation cutoff(condition=tank.level <= h_cut, '
               'terminationText="Positive inventory cutoff reached")']
DRAIN_EQS = [("opening.y", "valve.y"), ("tank.flowPort", "valve.flowPort_a"), ("valve.flowPort_b", "atm.flowPort"),
             ("heater.port", "tank.heatPort")]


def drain(params=DRAIN_PARAMS, comps=DRAIN_COMPS, init=("tank.level = h_i",), **kw):
    return build("B3DrainingTankFHF", params, comps, DRAIN_EQS, init=init, **kw)


FLUID_PARAMS = [P("A_t", "Area", "0.5", "m2"), P("h_i", "Height", "1.0", "m"), P("h_max", "Height", "2.0", "m"),
                P("h_cut", "Height", "0.25", "m"), P("g", "Acceleration", "9.8", "m/s2"),
                P("p_amb", "AbsolutePressure", "100000.0", "Pa"), P("T_i", "Temperature", "293.15", "K"),
                P("C_d", "Real", "0.6", "1"), P("a_orf", "Area", "0.002", "m2"), P("rho_w", "Density", "995.586", "kg/m3"),
                P("dp_nom", "Pressure", "rho_w*g*h_i", final=True, trace=False),
                P("m_flow_nom", "MassFlowRate", "rho_w*C_d*a_orf*sqrt(2.0*g*h_i)", final=True, trace=False),
                P("Av_orf", "Area", "sqrt(2.0)*C_d*a_orf", final=True, trace=False)]
CPLW = "redeclare package Medium = Modelica.Media.Water.ConstantPropertyLiquidWater"
FLUID_COMPS = ["inner " + FL + "System system(g=g, p_ambient=p_amb, T_ambient=T_i, use_eps_Re=false, dp_small=1.0)",
               FL + f"Vessels.OpenTank tank({CPLW}, nPorts=1, use_portsData=false, crossArea=A_t, height=h_max, "
               "level_start=h_i, p_ambient=p_amb, massDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial, "
               "energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial, use_T_start=true, T_start=T_i)",
               FL + f"Valves.ValveIncompressible valve({CPLW}, CvData=Modelica.Fluid.Types.CvTypes.Av, Av=Av_orf, "
               "dp_nominal=dp_nom, m_flow_nominal=m_flow_nom, rho_nominal=rho_w, checkValve=false, "
               "allowFlowReversal=false, filteredOpening=false, use_Re=false)",
               FL + f"Sources.Boundary_pT atm({CPLW}, nPorts=1, use_p_in=false, use_T_in=false, p=p_amb, T=T_i)",
               BS + "Constant opening(k=1.0)",
               'Modelica.Blocks.Logical.TerminateSimulation cutoff(condition=tank.level <= h_cut, '
               'terminationText="Positive inventory cutoff reached")']
FLUID_EQS = [("opening.y", "valve.opening"), ("tank.ports[1]", "valve.port_a"), ("valve.port_b", "atm.ports[1]")]

PIPE_PARAMS = [P("water", FHF + "Media.Medium", WATER), P("p_atm_fhf", "Pressure", "0.0", "Pa"),
               P("dp_drive", "Pressure", "100000.0", "kPa", 100.0), P("T_i", "Temperature", "293.15", "degC", 20.0),
               P("P_h", "HeatFlowRate", "500.0", "W"), P("G_w", "ThermalConductance", "20.0", "W/K"),
               P("g", "Acceleration", "9.8", "m/s2"), P("V_lam", "VolumeFlowRate", "0.002", "L/s", 2.0),
               P("dp_lam", "Pressure", "200000.0", "kPa", 200.0), P("V_nom", "VolumeFlowRate", "0.004", "L/s", 4.0),
               P("dp_nom", "Pressure", "400000.0", "bar", 4.0)]
PIPE = (FHF + "Components.Pipe pipe(medium=water, m=0.0, T0=T_i, T0fixed=false, useHeatPort=true, frictionLoss=1.0, "
        "final tapT=1.0, h_g=0.0, g=g, V_flowLaminar=V_lam, dpLaminar=dp_lam, V_flowNominal=V_nom, dpNominal=dp_nom)")
AMB = (FHF + "Sources.Ambient {n}(medium=water, constantAmbientPressure={p}, constantAmbientTemperature=T_i, "
       "usePressureInput=false, useTemperatureInput=false)")
PIPE_COMPS = [AMB.format(n="res_in", p="p_atm_fhf + dp_drive"), PIPE, AMB.format(n="atm_out", p="p_atm_fhf"),
              HT + "Sources.FixedHeatFlow heater(Q_flow=P_h, alpha=0.0, T_ref=T_i)",
              HT + "Components.ThermalConductor wall_loss(G=G_w)", HT + "Sources.FixedTemperature wall_amb(T=T_i)"]
PIPE_EQS = [("res_in.flowPort", "pipe.flowPort_a"), ("pipe.flowPort_b", "atm_out.flowPort"), ("heater.port", "pipe.heatPort"),
            ("pipe.heatPort", "wall_loss.port_a"), ("wall_loss.port_b", "wall_amb.port")]


def pipe(params=PIPE_PARAMS, comps=PIPE_COMPS, instances=None):
    return build("B3HeatedPipeFHF", params, comps, PIPE_EQS, instances={"res_in": ["reservoir"]} if instances is None else instances)


PCB_PARAMS = [P("m_p", "Mass", "1.0", "kg"), P("L_f", "SpecificEnthalpy", "334000.0", "kJ/kg", 334.0),
              P("c_s", "SpecificHeatCapacity", "2100.0", "J/(kg.K)"), P("c_l", "SpecificHeatCapacity", "4200.0", "J/(kg.K)"),
              P("T_m", "Temperature", "273.15", "K"), P("T_lo", "Temperature", "200.0", "K"),
              P("T_hi", "Temperature", "400.0", "K"), P("H_0", "Energy", "-1000.0", "J"),
              P("G_l", "ThermalConductance", "5.0", "W/K"), P("T_amb", "Temperature", "300.0", "K")]
PCB = PACK + "PhaseChangeBody {n}(m=m_p, L=L_f, c_s=c_s, c_l=c_l, T_m=T_m, T_min=T_lo, T_max=T_hi)"


def pcb_model(comps=None, eqs=None, init=("pcb.H = H_0",)):
    comps = comps or [PCB.format(n="pcb"), HT + "Components.ThermalConductor link(G=G_l)", HT + "Sources.FixedTemperature amb(T=T_amb)"]
    eqs = eqs or [("pcb.port", "link.port_a"), ("link.port_b", "amb.port")]
    return build("PcbStore", PCB_PARAMS, comps, eqs, init=init)


GAS_PARAMS = [P("n", "AmountOfSubstance", "0.04", "mol"), P("C_v", "MolarHeatCapacity", "20.8", "J/(mol.K)"),
              P("R_g", "MolarHeatCapacity", "8.314", "J/(mol.K)"), P("A_c", "Area", "0.01", "m2"),
              P("V_0", "Volume", "0.001", "L", 1.0), P("s_0", "Position", "0.1", "m"),
              P("p_amb", "AbsolutePressure", "100000.0", "Pa"), P("p_amb2", "AbsolutePressure", "100000.0", "Pa"),
              P("V_lo", "Volume", "0.0001", "m3"), P("V_hi", "Volume", "0.01", "m3"), P("T_lo", "Temperature", "200.0", "K"),
              P("T_hi", "Temperature", "600.0", "K"), P("T_i", "Temperature", "300.0", "K"),
              P("G_w", "ThermalConductance", "1.0", "W/K")]
GAS = PACK + ("IdealGasCylinder {n}(n=n, C_v=C_v, R=R_g, A=A_c, V_0=V_0, s_0=s_0, e=1, p_amb={p}, V_min=V_lo, V_max=V_hi, "
              "T_min=T_lo, T_max=T_hi, T(start=T_i, fixed=true))")


def gas_divider(pb="p_amb", tags=(), pa="p_amb"):
    comps = [GAS.format(n="cylA", p=pa), GAS.format(n="cylB", p=pb), TR + "Components.Fixed g1(s0=0.0)",
             TR + "Components.Fixed g2(s0=0.0)", HT + "Components.ThermalConductor wA(G=G_w)",
             HT + "Components.ThermalConductor wB(G=G_w)", HT + "Sources.FixedTemperature amb(T=T_i)"]
    eqs = [("g1.flange", "cylA.flange_a"), ("cylA.flange_b", "cylB.flange_a"), ("cylB.flange_b", "g2.flange"),
           ("cylA.heatPort", "wA.port_a"), ("wA.port_b", "amb.port"), ("cylB.heatPort", "wB.port_a"), ("wB.port_b", "amb.port")]
    return build("GasDivider", GAS_PARAMS, comps, eqs, tags=tags)


def codes(rep):
    return {f.refusal for f in rep.findings if f.severity == "error"}


class _Base(unittest.TestCase):
    def lint(self, src, **kw):
        kw.setdefault("run_layer_b", False)
        return lint_source(src, registry=kw.pop("registry", REG_C if kw.get("profile") == "comparator" else REG), **kw)

    def assertPass(self, rep):
        self.assertTrue(rep.ok, "\n".join(f"{f.rule} {f.refusal}: {f.message}" for f in rep.findings))

    def assertRefused(self, rep, code):
        self.assertFalse(rep.ok, "expected refusal " + code)
        self.assertIn(code, codes(rep), "\n".join(f"{f.rule} {f.refusal}: {f.message}" for f in rep.findings))


# ------------------------------------------------------------------ registry
class RegistryTests(unittest.TestCase):
    def test_load_sha_and_counts(self):
        path = ROOT / "physlab" / "allowlist.toml"
        self.assertEqual(REG.sha256, hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest())
        crlf = ROOT / ".physlab_tmp" / "allowlist_crlf.toml"
        crlf.parent.mkdir(parents=True, exist_ok=True)
        crlf.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.assertEqual(load_registry(crlf).sha256, REG.sha256)  # checkout EOL must not change the receipt hash
        w1 = [r for r in REG_C.classes.values() if r["wave"] == 1 and r["status"] in ("active", "comparator")]
        self.assertEqual(len(w1), 36)
        self.assertEqual(sum(r.get("kind") == "media" for r in w1), 4)
        tiers = {t: sum(r["tier"] == t for r in w1) for t in "HMFBC"}
        self.assertEqual(tiers, {"H": 8, "M": 7, "F": 7, "B": 7, "C": 7})
        self.assertEqual(sorted(r["id"] for r in REG.classes.values() if r["status"] == "pack"), ["W1-P01", "W1-P02"])
        self.assertFalse(any(r["status"] == "comparator" for r in REG.classes.values()))  # teach profile: no Tier C
        self.assertEqual(REG.meta["omc_sha256"], omc.PINNED_OMC_SHA256)
        self.assertEqual((REG.meta["msl_version"], REG.meta["omc_version"], REG.meta["active_wave"]), ("4.1.0", "1.27.1", 2))  # Slice B (C-05)
        for row in REG.classes.values():
            self.assertTrue({"role", "E", "S", "W_in", "S_in", "W_amb", "W_exp", "D", "U_unacc", "sigma"} <= row["ledger"].keys())
        code = re.sub(r'"[^"\n]*"|#[^\n]*', "", path.read_text(encoding="utf-8"))
        self.assertNotIn(";", code)  # TOML 1.0: no semicolon-separated keys

    def test_refusal_codes_and_connectors(self):
        self.assertEqual(len(REFUSAL_CODES), 20)
        self.assertEqual(len(set(REFUSAL_CODES)), 20)
        self.assertIn("RF-NODE", REFUSAL_CODES)
        self.assertEqual(REG.get_connector("FlowPort")["same_param"], ["medium"])
        self.assertEqual(REG_C.get_connector("Modelica.Fluid.Interfaces.FluidPort")["same_param"], ["Medium"])
        self.assertEqual(REG.get_connector("Rotational.Flange")["status"], "inactive")
        self.assertEqual(REG.get_class(PACK + "IdealGasCylinder")["ledger"]["W_amb"], "$.p_amb * delta($.V)")

    def test_admission(self):
        self.assertTrue(REG.is_admitted(HT + "Components.HeatCapacitor"))
        self.assertFalse(REG_C.is_admitted(FL + "Machines.SweptVolume", "teach"))
        self.assertTrue(REG_C.is_admitted(FL + "Machines.SweptVolume", "comparator"))
        self.assertFalse(REG.is_admitted(PACK + "PhaseChangeBody"))
        self.assertTrue(REG.is_admitted(PACK + "PhaseChangeBody", allow_pack=True))
        self.assertTrue(REG.is_admitted("Modelica.Electrical.Analog.Basic.Resistor"))  # Slice B: wave-2 R3a row (C-05)
        self.assertFalse(REG.is_admitted(BS + "CombiTimeTable"))

    def test_classify_warning(self):
        alias = ("Warning: The model contains alias variables with redundant start and/or conflicting nominal values. It is "
                 "recommended to resolve the conflicts, because otherwise the system could be hard to solve. To print the "
                 "conflicting alias sets and the chosen candidates please use -d=aliasConflicts.")
        self.assertEqual(REG.classify_warning(alias)["disposition"], "record")
        self.assertEqual(REG.classify_warning(alias + " extra")["disposition"], "fatal")
        c = REG.classify_warning("[x.mo:2:3-2:54:writable] Warning: Parameter C has no value, and is fixed during "
                                 "initialization (fixed=true), using available start value (start=2) as default value.")
        self.assertEqual((c["id"], c["refusal"]), ("W-PARAM-START", "RF-WARNING"))
        self.assertEqual(REG.classify_warning("Warning: The initial conditions are not fully specified.")["refusal"], "RF-INIT")
        self.assertEqual(REG.classify_warning("Warning: The initial conditions are over specified.")["id"], "W-INIT-OVER")
        self.assertEqual(REG.classify_warning("Warning: The following equation is INCONSISTENT due to specified unit "
                                              "information: a = b")["id"], "W-UNIT-AUTH")
        c = REG.classify_warning("Warning: something nobody has classified")
        self.assertEqual((c["id"], c["disposition"], c["refusal"]), ("W-UNMATCHED", "fatal", "RF-WARNING"))

    def test_eval_scalar(self):
        env = {"G": 0.2, "gas": {"medium": {"T": 300.0}}, "cap.C": 2.0}
        self.assertTrue(eval_expr("G >= 0 and not G > 1", env))
        self.assertAlmostEqual(eval_expr("$.gas.medium.T * 2 + 2^3", env), 608.0)
        self.assertAlmostEqual(eval_expr("$.cap.C * ln(exp(1))", env), 2.0)
        self.assertAlmostEqual(eval_expr("sqrt(4) + abs(-1) + min(1, 2) + max(1, 2) + pos(-3) + log(1)", env), 6.0)
        self.assertAlmostEqual(eval_expr("sigma * pi / R", {}), 5.670374419e-8 * 3.141592653589793 / 8.31446261815324)
        self.assertEqual(eval_expr("upwind(-1, 10, 20)", {}), 20)
        for bad in ("__import__('os')", "G.__class__()", "(lambda: 1)()", "[1, 2]", "G if G else 1", "x"):
            with self.assertRaises((ValueError, KeyError)):
                eval_expr(bad, env)

    def test_eval_vector_and_quadrature(self):
        t, f, s = [0.0, 1.0, 2.0, 2.0, 3.0], [1.0, 1.0, 1.0, 5.0, 5.0], [0.0, 1.0, 2.0, 2.0, 4.0]
        env = {"x": f, "s": s, "T": [300.0, 310.0, 320.0, 320.0, 330.0], "Q": [2.0] * 5}
        self.assertEqual(eval_expr("integral($.Q)", env, time=t), [0.0, 2.0, 4.0, 4.0, 6.0])
        self.assertEqual(eval_expr("integral($.x)", env, time=t, events=[3]), [0.0, 1.0, 2.0, 2.0, 7.0])
        self.assertEqual(eval_expr("stieltjes($.x, $.s)", env, events=[3]), [0.0, 1.0, 2.0, 2.0, 12.0])
        self.assertEqual(eval_expr("delta($.T)", env), [0.0, 10.0, 20.0, 20.0, 30.0])
        self.assertEqual(eval_expr("2 * $.Q - 1", env), [3.0] * 5)
        self.assertEqual(eval_expr("max($.T)", env), 330.0)
        self.assertEqual(eval_expr("$.T > 305", env), [False, True, True, True, True])
        self.assertEqual(eval_expr("upwind($.x - 2, 1, 0)", env), [0, 0, 0, 1, 1])
        with self.assertRaises(ValueError):
            eval_expr("integral($.Q)", env)


# ------------------------------------------------------------------ Layer A0 / A (static)
class LayerAPositiveTests(_Base):
    def test_valid_fixtures_pass_layer_a(self):
        for name, src, profile in (("B1", b1(), "teach"), ("B2", b2(), "comparator"), ("drain", drain(), "teach"),
                                   ("fluid", build("B3Fluid", FLUID_PARAMS, FLUID_COMPS, FLUID_EQS), "comparator"),
                                   ("pipe", pipe(), "teach")):
            with self.subTest(name):
                rep = self.lint(src, profile=profile)
                self.assertPass(rep)
                self.assertEqual(rep.layer_status, {"A0": "pass", "A": "pass", "B": "skipped"})
        self.assertIn("W1-C06", self.lint(b2(), profile="comparator").rows_used)

    def test_b2_adiabatic_and_graph_and_pack(self):
        self.assertPass(self.lint(b2(energy="FixedInitial", clamp=False).replace("use_HeatTransfer=true", "use_HeatTransfer=false"),
                                  profile="comparator"))
        self.assertPass(self.lint(b1(graph=B1_GRAPH)))
        exp = "experiment(StartTime=0, StopTime=1, Interval=0.01), "
        reordered = b1(graph=B1_GRAPH).replace(exp, "").replace("annotation(__multiphysics(", "annotation(" + exp + "__multiphysics(")
        self.assertIn("annotation(experiment(", reordered)
        self.assertPass(self.lint(reordered))  # experiment(...) before __multiphysics (Sol integration report)
        self.assertPass(self.lint(b1().replace('source="physlab R1a-2 fixture"', 'source="see test.solver notes, table.csv v2"')))
        self.assertPass(self.lint(pcb_model(), allow_pack=True))
        self.assertPass(self.lint(gas_divider(), allow_pack=True))  # A-11b massless divider: no Mass in the flange set
        self.assertPass(self.lint(gas_divider(pa="0.0", pb="0.0", tags=("vacuum",)), allow_pack=True))

    def test_a11b_exemptions(self):
        clamped = build("Clamped", [P("C", "HeatCapacity", "2.0", "J/K"), P("T_a", "Temperature", "300.0", "K")],
                        [HT + "Components.HeatCapacitor cap(C=C)", HT + "Sources.FixedTemperature amb(T=T_a)"],
                        [("cap.port", "amb.port")])
        self.assertPass(self.lint(clamped))
        rigid = build("Rigid", [P("m", "Mass", "1.0", "kg"), P("x", "Position", "0.0", "m"), P("v", "Velocity", "0.0", "m/s")],
                      [TR + "Components.Mass a(m=m, s(start=x, fixed=true), v(start=v, fixed=true))",
                       TR + "Components.Mass b(m=m)"], [("a.flange_b", "b.flange_a")])
        self.assertPass(self.lint(rigid))
        driven = build("Driven", [P("m", "Mass", "1.0", "kg"), P("amp", "Length", "0.01", "m"), P("f", "Frequency", "1.0", "Hz"),
                                  P("s_0", "Position", "0.1", "m")],
                       [TR + "Components.Mass body(m=m)", TR + "Sources.Position drive(exact=true, useSupport=false)",
                        BS + "Sine wave(amplitude=amp, f=f, phase=0.0, offset=s_0, startTime=0.0, continuous=false)"],
                       [("wave.y", "drive.s_ref"), ("drive.flange", "body.flange_a")])
        self.assertPass(self.lint(driven))
        self.assertRefused(self.lint(driven.replace(BS + "Sine wave(amplitude=amp, f=f, phase=0.0, offset=s_0, startTime=0.0, "
                                                     "continuous=false)", BS + "Ramp wave(height=amp, duration=f, offset=s_0, "
                                                     "startTime=0.0)")), "RF-STRUCTURE")


class LayerA0Tests(_Base):
    def test_custody(self):
        base = b1()
        cases = {
            "external": base.replace("equation\n", 'equation\n  external "C" foo();\n', 1),
            "CombiTimeTable": base.replace("equation\n", BS + "CombiTimeTable tab(table=[0,0;1,1]);\nequation\n", 1),
            "tableOnFile": base.replace("equation\n", BS + "TimeTable tt(tableOnFile=true);\nequation\n", 1),
            "uses": base.replace('uses(Modelica(version="4.1.0"))', 'uses(Modelica(version="4.0.0"))'),
            "uses_extra": base.replace('uses(Modelica(version="4.1.0"))', 'uses(Modelica(version="4.1.0"), Foo(version="1"))'),
            "setState_psX": base.replace("parameter Modelica.Units.SI.Mass m_body = 2.0;",
                                         "parameter Modelica.Units.SI.Mass m_body = Modelica.Media.Air.SimpleAir.setState_psX(1, 2);"),
            "vendor": base.replace("experiment(", "__OpenModelica_commandLineOptions=\"-d=x\", experiment("),
            "file_string": base.replace('source="physlab R1a-2 fixture"', 'source="modelica://Foo/data.csv"'),
            "csv_path": base.replace('source="physlab R1a-2 fixture"', 'source="C:/data/table.csv"'),
        }
        for name, src in cases.items():
            with self.subTest(name):
                rep = self.lint(src)
                self.assertRefused(rep, "RF-CUSTODY")
                self.assertEqual(rep.layer_status["A0"], "fail")
                self.assertIsNone(rep.parsed)

    def test_structure(self):
        base = b1()
        for name, src in {"within": "within Foo;\n" + base, "when": base.replace("equation\n", "equation\n  when time > 1 then end when;\n"),
                          "two_models": base + "model X\nend X;\n", "annotation": base.replace("experiment(", "Evaluate=true, experiment("),
                          "exp_key": base.replace("Interval=0.01", "Interval=0.01, Algorithm=\"dassl\""),
                          "redeclare_model": b2().replace("nPorts=0,", "redeclare model HeatTransfer = Foo, nPorts=0,")}.items():
            with self.subTest(name):
                self.assertRefused(self.lint(src, profile="comparator"), "RF-STRUCTURE")
        rep = self.lint(base.replace("connect(cap.port, cond.port_a);", "cap.T = 300;"))
        self.assertRefused(rep, "RF-STRUCTURE")
        self.assertEqual(rep.findings[0].rule, "A-03")


class LayerARuleTests(_Base):
    def test_allowlist_and_profile(self):
        self.assertRefused(self.lint(b2(), profile="teach"), "RF-ALLOWLIST")
        self.assertRefused(self.lint(pcb_model()), "RF-ALLOWLIST")  # pack needs allow_pack
        self.assertRefused(self.lint(b1().replace(HT + "Components.ThermalConductor", HT + "Components.ThermalResistor")
                                     .replace("cond(G=G_cond)", "cond(R=G_cond)")), "RF-ALLOWLIST")

    def test_trap_t23_and_valve_and_friction(self):
        self.assertRefused(self.lint(pipe(comps=[c.replace("final tapT=1.0", "tapT=1.0") for c in PIPE_COMPS])), "RF-MODIFIER-BANNED")
        self.assertRefused(self.lint(pipe(comps=[c.replace("final tapT=1.0, ", "") for c in PIPE_COMPS])), "RF-MODIFIER-MISSING")
        self.assertRefused(self.lint(pipe(comps=[c.replace("final tapT=1.0", "final tapT=0.5") for c in PIPE_COMPS])), "RF-MODIFIER-BANNED")
        self.assertRefused(self.lint(drain(comps=[c.replace("rho0=water.rho", "rho0=water.rho, tapT=1.0") for c in DRAIN_COMPS])),
                           "RF-MODIFIER-BANNED")
        self.assertRefused(self.lint(drain(comps=[c.replace("frictionLoss=1.0", "frictionLoss=0.0") for c in DRAIN_COMPS])),
                           "RF-MODIFIER-BANNED")
        self.assertRefused(self.lint(pipe(comps=[c.replace("T0fixed=false", "T0fixed=true") for c in PIPE_COMPS])),
                           "RF-MODIFIER-BANNED")  # m == 0 => T0fixed = false
        bad_fric = [p if p["name"] != "dp_nom" else P("dp_nom", "Pressure", "300000.0", "bar", 3.0) for p in PIPE_PARAMS]
        self.assertRefused(self.lint(pipe(params=bad_fric)), "RF-BOUND")  # dpNominal >= dpLaminar*V_nom/V_lam

    def test_damper_heatport_and_mandatory(self):
        rep = self.lint(b1(comps=[c.replace("useHeatPort=true", "useHeatPort=false") for c in B1_COMPS]))
        self.assertRefused(rep, "RF-MODIFIER-BANNED")
        self.assertIn("RF-PORT", codes(rep))  # connect to the disabled conditional heatPort
        self.assertRefused(self.lint(b1(comps=[c.replace("d=d_damp, ", "") for c in B1_COMPS])), "RF-MODIFIER-MISSING")
        self.assertRefused(self.lint(b1(comps=[c.replace("cond(G=G_cond)", "cond(G=0.2)") for c in B1_COMPS])),
                           "RF-MODIFIER-BANNED")  # untraced bare literal
        self.assertRefused(self.lint(b1(comps=[c.replace("ground(s0=0.0)", "ground(s0=0.0, foo=1)") for c in B1_COMPS])),
                           "RF-BINDING")

    def test_medium_record(self):
        def with_medium(expr):
            return drain(params=[P("water", FHF + "Media.Medium", expr) if p["name"] == "water" else p for p in DRAIN_PARAMS])
        self.assertRefused(self.lint(with_medium(FHF + "Media.Medium()")), "RF-MODIFIER-MISSING")
        self.assertRefused(self.lint(with_medium(WATER.replace("cv=4184.0", "cv=4000.0"))), "RF-MODIFIER-BANNED")
        self.assertRefused(self.lint(with_medium(WATER.replace("nu=1e-6", "nu=-1e-6"))), "RF-BOUND")
        self.assertRefused(self.lint(with_medium(FHF + "Media.Air_30degC()")), "RF-ALLOWLIST")
        self.assertPass(self.lint(with_medium(FHF + "Media.Water()")))

    def test_datum(self):
        self.assertRefused(self.lint(drain(comps=[c.replace("g=g,", "g=Modelica.Constants.g_n,") for c in DRAIN_COMPS])), "RF-DATUM")
        abs_atm = [P("p_atm_fhf", "Pressure", "101325.0", "Pa") if p["name"] == "p_atm_fhf" else p for p in DRAIN_PARAMS]
        self.assertRefused(self.lint(drain(params=abs_atm)), "RF-DATUM")  # DATUM-P-FHF gauge must be 0
        self.assertRefused(self.lint(pipe(instances={})), "RF-DATUM")  # p_atm_fhf + dp without reservoir tag
        self.assertRefused(self.lint(pipe(instances={"res_in": ["reservoir"], "atm_out": ["reservoir"]})
                                     .replace("constantAmbientPressure=p_atm_fhf,", "constantAmbientPressure=dp_drive,")), "RF-DATUM")
        two_g = drain(params=DRAIN_PARAMS + [P("g2", "Acceleration", "10.0", "m/s2")],
                      comps=[c.replace("g=g,", "g=g2,") for c in DRAIN_COMPS])
        self.assertPass(self.lint(two_g))
        mixed = pipe(params=PIPE_PARAMS + [P("g2", "Acceleration", "10.0", "m/s2")],
                     comps=PIPE_COMPS + [FHF + "Components.OpenTank t2(medium=water, ATank=G_w, hTank=G_w, g=g2, "
                                         "pAmbient=p_atm_fhf, T0=T_i, T0fixed=true, useHeatPort=false)"])
        self.assertRefused(self.lint(mixed), "RF-DATUM")  # DATUM-G identity across the model
        fl2 = build("B3Fluid", FLUID_PARAMS + [P("p_amb2", "AbsolutePressure", "101325.0", "Pa")],
                    [c.replace("p_ambient=p_amb, T_ambient", "p_ambient=p_amb2, T_ambient") for c in FLUID_COMPS], FLUID_EQS)
        self.assertRefused(self.lint(fl2, profile="comparator"), "RF-DATUM")  # DATUM-P-FL identity
        self.assertRefused(self.lint(b2().replace("inner " + FL + "System system(g=g, p_ambient=p_amb, T_ambient=T_i)",
                                                  BS + "Constant unused(k=T_i)"), profile="comparator"), "RF-DATUM")
        self.assertRefused(self.lint(gas_divider(pb="p_amb2"), allow_pack=True), "RF-DATUM")  # DATUM-P-GAS identity
        self.assertRefused(self.lint(gas_divider(pa="0.0", pb="0.0"), allow_pack=True), "RF-DATUM")  # 0 needs `vacuum`
        self.assertRefused(self.lint(gas_divider(pb="0.0", tags=("vacuum",)), allow_pack=True), "RF-DATUM")  # mixed

    def test_fhf_face_compensation(self):
        params = [P("water", FHF + "Media.Medium", WATER), P("p_atm_fhf", "Pressure", "0.0", "Pa"),
                  P("dp_s", "Pressure", "50000.0", "Pa"), P("T_i", "Temperature", "293.15", "K"),
                  P("A_c", "Area", "0.01", "m2"), P("L_c", "Length", "1.0", "m"), P("m_p", "Mass", "1.0", "kg"),
                  P("x_0", "Position", "0.5", "m"), P("v_0", "Velocity", "0.0", "m/s"), P("p_face", "Pressure", "100000.0", "Pa")]
        comps = [AMB.format(n="src", p="p_atm_fhf + dp_s"),
                 FHF + "Components.Cylinder cyl(medium=water, A=A_c, L=L_c, useSupport=false, T0=T_i, T0fixed=true)",
                 TR + "Components.Mass piston(m=m_p, s(start=x_0, fixed=true), v(start=v_0, fixed=true))"]
        eqs = [("src.flowPort", "cyl.flowPort"), ("cyl.flange", "piston.flange_a")]
        ok = build("Press", params, comps, eqs, instances={"src": ["reservoir"]})
        self.assertPass(self.lint(ok))
        bad = build("Press", params, comps + [TR + "Sources.ConstantForce comp(f_constant=p_face*A_c, useSupport=false)"],
                    eqs + [("comp.flange", "piston.flange_a")], instances={"src": ["reservoir"]})
        self.assertRefused(self.lint(bad), "RF-DATUM")

    def test_init_rules(self):
        two = build("TwoCaps", [P("C", "HeatCapacity", "2.0", "J/K"), P("T_a", "Temperature", "300.0", "K"),
                                P("T_b", "Temperature", "310.0", "K"), P("Q", "HeatFlowRate", "0.0", "W")],
                    [HT + "Components.HeatCapacitor a(C=C, T(start=T_a, fixed=true))",
                     HT + "Components.HeatCapacitor b(C=C, T(start=T_b, fixed=true))", HT + "Sources.FixedHeatFlow q(Q_flow=Q)"],
                    [("a.port", "b.port"), ("a.port", "q.port")])
        rep = self.lint(two)
        self.assertRefused(rep, "RF-INIT")
        self.assertTrue(any(f.rule == "A-11a" for f in rep.findings))
        self.assertRefused(self.lint(b1(init=("cap.T = T_i",))), "RF-INIT")  # fixed=true + initial equation
        self.assertRefused(self.lint(b1(comps=[c.replace(", T(start=T_i, fixed=true)", "") for c in B1_COMPS])), "RF-INIT")
        self.assertRefused(self.lint(drain(init=())), "RF-INIT")  # OpenTank level unowned
        self.assertRefused(self.lint(drain(init=("tank.level = tank.T",))), "RF-INIT")
        self.assertRefused(self.lint(drain(init=("valve.V_flow = h_i",))), "RF-INIT")
        clamped = build("ClampInit", [P("C", "HeatCapacity", "2.0", "J/K"), P("T_a", "Temperature", "300.0", "K")],
                        [HT + "Components.HeatCapacitor cap(C=C, T(start=T_a, fixed=true))", HT + "Sources.FixedTemperature amb(T=T_a)"],
                        [("cap.port", "amb.port")])
        self.assertRefused(self.lint(clamped), "RF-INIT")  # initializing a clamped group over-specifies it
        self.assertRefused(self.lint(b2(energy="FixedInitial"), profile="comparator"), "RF-MODIFIER-BANNED")  # P-06
        self.assertRefused(self.lint(b2(energy="DynamicFreeInitial", clamp=False), profile="comparator"), "RF-MODIFIER-BANNED")

    def test_pack_node_policy_and_n1(self):
        self.assertRefused(self.lint(pcb_model(comps=[PCB.format(n="pcb"), HT + "Sources.FixedTemperature amb(T=T_amb)"],
                                               eqs=[("pcb.port", "amb.port")]), allow_pack=True), "RF-NODE")
        two = pcb_model(comps=[PCB.format(n="pcb"), PCB.format(n="pcb2"), HT + "Components.ThermalConductor link(G=G_l)",
                               HT + "Sources.FixedTemperature amb(T=T_amb)"],
                        eqs=[("pcb.port", "pcb2.port"), ("pcb2.port", "link.port_a"), ("link.port_b", "amb.port")],
                        init=("pcb.H = H_0", "pcb2.H = H_0"))
        self.assertRefused(self.lint(two, allow_pack=True), "RF-NODE")
        rep = self.lint(pcb_model(init=("pcb.T = T_m",)), allow_pack=True)  # N1: singular T = T_m start
        self.assertRefused(rep, "RF-INIT")
        self.assertRefused(self.lint(pcb_model(comps=[PCB.format(n="pcb").replace(")", ", T(start=T_m, fixed=true))"),
                                                      HT + "Components.ThermalConductor link(G=G_l)",
                                                      HT + "Sources.FixedTemperature amb(T=T_amb)"], init=()), allow_pack=True),
                           "RF-INIT")

    def test_units_trace_and_bounds(self):
        offset = [P("T_i", "Temperature", "293.0", "degC", 20.0) if p["name"] == "T_i" else p for p in DRAIN_PARAMS]
        rep = self.lint(drain(params=offset))
        self.assertRefused(rep, "RF-TRACE")  # 273.0 Celsius offset mutant
        self.assertTrue(any(f.rule == "A-12b" for f in rep.findings))
        kpa = [P("dp_drive", "Pressure", "100.0", "kPa", 100.0) if p["name"] == "dp_drive" else p for p in PIPE_PARAMS]
        self.assertRefused(self.lint(pipe(params=kpa)), "RF-TRACE")  # kPa authored as Pa
        dim = [P("dp_drive", "Pressure", "100000.0", "K", 100000.0) if p["name"] == "dp_drive" else p for p in PIPE_PARAMS]
        self.assertRefused(self.lint(pipe(params=dim)), "RF-TRACE")  # unit dimension contradicts SI type
        celsius = [P("T_amb", "Temperature", "20.0", "K") if p["name"] == "T_amb" else p for p in B1_PARAMS]
        self.assertRefused(self.lint(b1(params=celsius)), "RF-BOUND")  # FixedTemperature >= 150 K
        self.assertPass(self.lint(b1(params=celsius, instances={"amb": ["cryogenic"]})))
        self.assertPass(self.lint(b1(params=B1_PARAMS + [P("extra", "Mass", "1.0", trace=False)])))  # M-next-2 C-02.5
        self.assertPass(self.lint(b1(params=B1_PARAMS + [P("extra", "Mass", "1.0", trace=False)]), strict_trace=False))
        neg = [P("G_cond", "ThermalConductance", "-0.2", "W/K") if p["name"] == "G_cond" else p for p in B1_PARAMS]
        self.assertRefused(self.lint(b1(params=neg)), "RF-BOUND")

    def test_g_trace(self):  # M-next-2 C-02.5: G-trace retired; the graph is auto-derived into the receipt
        bad = (B1_GRAPH[0], B1_GRAPH[1][:-1] + [["rad.port_b", "cap.port"]])
        rep = self.lint(b1(graph=bad))
        self.assertPass(rep)
        self.assertFalse(any(f.rule == "G-trace" for f in rep.findings))

    def test_cutoff_and_observables(self):
        zero = [P("h_cut", "Height", "0.0", "m") if p["name"] == "h_cut" else p for p in DRAIN_PARAMS]
        self.assertRefused(self.lint(drain(params=zero)), "RF-BOUND")
        self.assertRefused(self.lint(drain(comps=[c.replace("tank.level <= h_cut", "tank.level <= -h_cut") for c in DRAIN_COMPS])),
                           "RF-BOUND")
        self.assertRefused(self.lint(drain(comps=[c.replace("tank.level <= h_cut", "opening.y <= h_cut") for c in DRAIN_COMPS])),
                           "RF-BINDING")
        self.assertRefused(self.lint(drain(comps=[c.replace("T_ref=T_i", "T_ref=tank.T") for c in DRAIN_COMPS])), "RF-BINDING")
        self.assertRefused(self.lint(drain(comps=[c.replace("T0=T_i,", "T0=T_i + time,") for c in DRAIN_COMPS])), "RF-BINDING")
        bad_out = drain(comps=DRAIN_COMPS).replace("initial equation", "  output Real lvl = tank.level;\ninitial equation")
        self.assertPass(self.lint(bad_out))
        self.assertRefused(self.lint(bad_out.replace("tank.level;", "tank.level * 2;")), "RF-BINDING")
        b2_t21 = b2().replace("equation\n", "  output Real v_piston = drive.v;\nequation\n", 1)
        self.assertRefused(self.lint(b2_t21, profile="comparator"), "RF-BINDING")  # Trap T21
        self.assertRefused(self.lint(drain(comps=DRAIN_COMPS).replace(
            "equation\n  connect(opening.y", "equation\n  connect(tank.level, valve.y);\n  connect(opening.y", 1)), "RF-STRUCTURE")
        obs = b1(observables=[("a_body", "drive.a", "m/s2")])
        self.assertPass(self.lint(obs.replace("drive.a", "body.v")))
        self.assertRefused(self.lint(b2().replace('params={', 'observables={o(name="acc", expr="drive.a", unit="m/s2")}, params={'),
                                     profile="comparator"), "RF-BINDING")

    def test_ports(self):
        self.assertRefused(self.lint(b1(eqs=B1_EQS[:-2] + [("rad.port_b", "amb.port")])), "RF-PORT")  # cap.port->rad dangling
        self.assertRefused(self.lint(b1(eqs=B1_EQS + [("body.flange_b", "cap.port")])), "RF-STRUCTURE")  # family mismatch
        self.assertRefused(self.lint(b1(eqs=B1_EQS + [("cap.foo", "cond.port_a")])), "RF-STRUCTURE")


# ------------------------------------------------------------------ Layer B (live isolated OMC)
@unittest.skipUnless(HAVE_OMC, "pinned omc.exe not present")
class LayerBLiveTests(_Base):
    def live(self, src, **kw):
        return lint_source(src, registry=kw.pop("registry", REG_C if kw.get("profile") == "comparator" else REG),
                           run_layer_b=True, omc_env=omc_env(), **kw)

    def test_valid_models_pass_live(self):
        for name, src, profile, n_alias in (("B1", b1(), "teach", 0), ("B2", b2(), "comparator", 1),
                                            ("B3drain", drain(), "teach", 1),
                                            ("B3fluid", build("B3Fluid", FLUID_PARAMS, FLUID_COMPS, FLUID_EQS), "comparator", 1),
                                            ("B3pipe", pipe(), "teach", 1)):
            with self.subTest(name):
                rep = self.live(src, profile=profile)
                self.assertPass(rep)
                self.assertEqual(rep.layer_status["B"], "pass")
                recorded = [w for w in rep.warnings_classified if w["disposition"] == "record"]
                self.assertEqual(len(recorded), n_alias, rep.warnings_classified)
                self.assertTrue(all(w["id"] == "W-ALIAS-MSL" for w in rep.warnings_classified))

    def test_unit_checking_is_fatal(self):
        src = b1(params=B1_PARAMS + [P("p_ref", "Pressure", "101325.0", "Pa")],
                 comps=[c.replace("amb(T=T_amb)", "amb(T=p_ref)") for c in B1_COMPS])
        self.assertPass(self.lint(src))  # Layer A cannot see the dimension clash ...
        rep = self.live(src)
        self.assertRefused(rep, "RF-WARNING")  # ... B-08 --unitChecking does
        self.assertTrue(any(f.rule == "B-08" for f in rep.findings))

    def test_unknown_warning_is_fatal(self):
        closed = dataclasses.replace(REG, warnings=[w for w in REG.warnings if w["id"] != "W-ALIAS-MSL"])
        rep = self.live(pipe(), registry=closed)
        self.assertRefused(rep, "RF-WARNING")
        self.assertTrue(any(w["id"] == "W-UNMATCHED" for w in rep.warnings_classified))

    def test_lint_file_and_toolchain_pin(self):
        work = omc.SANDBOX_ROOT / "lint_tests"
        work.mkdir(parents=True, exist_ok=True)
        mo = work / "B1DampedThermal.mo"
        mo.write_text(b1(), encoding="utf-8")
        self.assertPass(lint_file(mo, omc_env=omc_env()))
        wrong = dataclasses.replace(REG, meta={**REG.meta, "omc_sha256": "0" * 64})
        self.assertRefused(self.live(b1(), registry=wrong), "RF-TOOLCHAIN")


class ReviewRemediationTests(_Base):
    """Regression tests for every R1a-2 peer-review blocker and should-fix."""

    def test_blocker1_x3_and_transitive_face_comp_and_reservoir_scope(self):
        # X3: IdealGasCylinder connected to FHF.Cylinder must NOT be refused as face compensation.
        params = [
            P("p_atm_fhf", "Pressure", "0.0", "Pa"), P("p_amb", "AbsolutePressure", "100000.0", "Pa"),
            P("T_i", "Temperature", "300.0", "K"), P("A", "Area", "0.01", "m2"), P("L", "Length", "0.2", "m"),
            P("n_m", "AmountOfSubstance", "0.04", "mol"), P("C_v", "MolarHeatCapacity", "20.785", "J/(mol.K)"),
            P("R_g", "MolarHeatCapacity", "8.314", "J/(mol.K)"), P("V_0", "Volume", "0.001", "m3"),
            P("s_0", "Position", "0.05", "m"), P("V_min", "Volume", "0.0005", "m3"), P("V_max", "Volume", "0.002", "m3"),
            P("T_min", "Temperature", "250.0", "K"), P("T_max", "Temperature", "400.0", "K"),
            P("s_g", "Position", "0.0", "m"), P("s_i", "Position", "0.05", "m"),
        ]
        comps = [
            "Modelica.Mechanics.Translational.Components.Fixed gnd(s0=s_g)",
            "PhysLab.Pack.IdealGasCylinder gas(n=n_m, C_v=C_v, R=R_g, A=A, V_0=V_0, s_0=s_0, e=-1, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true))",
            "Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow q0(Q_flow=0.0, alpha=0)",
            "Modelica.Thermal.FluidHeatFlow.Components.Cylinder cyl(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), A=A, L=L, useSupport=false, T0=T_i, T0fixed=true, s(start=s_i, fixed=true))",
            "Modelica.Thermal.FluidHeatFlow.Sources.Ambient atm(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_i, usePressureInput=false, useTemperatureInput=false)",
        ]
        eqs = [("gnd.flange", "gas.flange_a"), ("gas.flange_b", "cyl.flange"),
               ("q0.port", "gas.heatPort"), ("cyl.flowPort", "atm.flowPort")]
        self.assertPass(self.lint(build("X3Overlap", params, comps, eqs), allow_pack=True))
        # Transitive force-parameter face compensation MUST still be refused.
        trans_params = params[:5] + [P("F_comp", "Force", "p_amb * A", "N", kind="derived"), P("s_i", "Position", "0.05", "m")]
        trans_comps = [
            "Modelica.Thermal.FluidHeatFlow.Components.Cylinder cyl(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), A=A, L=L, useSupport=false, T0=T_i, T0fixed=true, s(start=s_i, fixed=true))",
            "Modelica.Thermal.FluidHeatFlow.Sources.Ambient atm(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_i, usePressureInput=false, useTemperatureInput=false)",
            "Modelica.Mechanics.Translational.Sources.ConstantForce cf(f_constant=F_comp, useSupport=false)",
        ]
        self.assertRefused(self.lint(build("TransFaceComp", trans_params, trans_comps,
                                           [("cyl.flowPort", "atm.flowPort"), ("cyl.flange", "cf.flange")])), "RF-DATUM")
        # Reservoir tag on OpenTank MUST be refused (scoped to Ambient / Boundary_pT only).
        bad_tank = drain(params=DRAIN_PARAMS + [P("dp_t", "Pressure", "1000.0", "Pa")],
                         comps=[c.replace("pAmbient=p_atm_fhf,", "pAmbient=p_atm_fhf + dp_t,") for c in DRAIN_COMPS],
                         instances={"tank": ["reservoir"]})
        self.assertRefused(self.lint(bad_tank), "RF-DATUM")

    def test_blocker2_exact_t23_and_blocker3_closed_grammar(self):
        # Trap T23: near-1 tapT must NOT pass via float tolerance.
        self.assertRefused(self.lint(pipe(comps=[c.replace("final tapT=1.0", "final tapT=0.9999999999995") for c in PIPE_COMPS])),
                           "RF-MODIFIER-BANNED")
        # Closed grammar: uses=1, experiment=1, qualified annotation key, bad param attr call, trailing redeclare mod.
        self.assertRefused(self.lint(b1().replace('uses(Modelica(version="4.1.0"))', "uses=1")), "RF-CUSTODY")
        self.assertRefused(self.lint(b1().replace("experiment(StartTime=0, StopTime=1, Interval=0.01)", "experiment=1")), "RF-STRUCTURE")
        self.assertRefused(self.lint(b1().replace("experiment(StartTime=0, StopTime=1, Interval=0.01)", "foo.bar=1")), "RF-STRUCTURE")
        self.assertRefused(self.lint(b1().replace("m_body = 2.0;", "m_body(start=badFunc(1.0)) = 2.0;")), "RF-BINDING")
        self.assertRefused(self.lint(b2().replace("Modelica.Media.Air.SimpleAir,", "Modelica.Media.Air.SimpleAir(T_default=300),"),
                                     profile="comparator"), "RF-STRUCTURE")

    def test_blocker4_a12b_and_water_cp_cv(self):
        # Missing unit and quoted numeric value in trace MUST be refused.
        no_unit = b1().replace('unit="kg", value=2.0', "value=2.0")
        self.assertRefused(self.lint(no_unit), "RF-TRACE")
        quoted = b1().replace('unit="kg", value=2.0', 'unit="kg", value="99.0"')
        self.assertRefused(self.lint(quoted), "RF-TRACE")
        # Water(cp=4177, cv=4000) MUST be refused.
        bad_water = b1(params=B1_PARAMS + [P("p_atm_fhf", "Pressure", "0.0", "Pa")],
                       comps=B1_COMPS + [
                           "Modelica.Thermal.FluidHeatFlow.Sources.Ambient a1(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(cp=4177.0, cv=4000.0), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_amb, usePressureInput=false, useTemperatureInput=false)",
                           "Modelica.Thermal.FluidHeatFlow.Sources.Ambient a2(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(cp=4177.0, cv=4000.0), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_amb, usePressureInput=false, useTemperatureInput=false)",
                       ],
                       eqs=B1_EQS + [("a1.flowPort", "a2.flowPort")])
        self.assertRefused(self.lint(bad_water), "RF-MODIFIER-BANNED")

    def test_blocker5_loops_and_subscripts_and_should_fixes(self):
        # Empty loop 1:0 and oversized loop -10000:1 must be refused; spurious subscript on scalar refused.
        empty_loop = b1(eqs=B1_EQS[:-1]).replace("  annotation(", "  for i in 1:0 loop\n    connect(rad.port_b, amb.port);\n  end for;\n  annotation(")
        self.assertRefused(self.lint(empty_loop), "RF-STRUCTURE")
        big_loop = b1(eqs=B1_EQS[:-1]).replace("  annotation(", "  for i in -10000:1 loop\n    connect(rad.port_b, amb.port);\n  end for;\n  annotation(")
        self.assertRefused(self.lint(big_loop), "RF-STRUCTURE")
        self.assertRefused(self.lint(b1(eqs=B1_EQS[:-1] + [("rad.port_b[1]", "amb.port")])), "RF-STRUCTURE")
        # RF-NODE blocks direct Pipe.heatPort -> PhaseChangeBody.port.
        p_pipe_pcm = PIPE_PARAMS + [
            P("m_p", "Mass", "0.1", "kg"), P("L_p", "SpecificEnthalpy", "334000.0", "J/kg"),
            P("c_s", "SpecificHeatCapacity", "2100.0", "J/(kg.K)"), P("c_l", "SpecificHeatCapacity", "4200.0", "J/(kg.K)"),
            P("T_m", "Temperature", "273.15", "K"), P("T_min", "Temperature", "250.0", "K"),
            P("T_max", "Temperature", "380.0", "K"), P("H0", "Energy", "0.0", "J"),
        ]
        c_pipe_pcm = PIPE_COMPS[:-2] + [
            "PhysLab.Pack.PhaseChangeBody pcm(m=m_p, L=L_p, c_s=c_s, c_l=c_l, T_m=T_m, T_min=T_min, T_max=T_max, H(start=H0, fixed=true))",
        ]
        e_pipe_pcm = PIPE_EQS[:3] + [("pipe.heatPort", "pcm.port")]
        self.assertRefused(self.lint(build("PipePCM", p_pipe_pcm, c_pipe_pcm, e_pipe_pcm), allow_pack=True), "RF-NODE")
        # IdealGasCylinder e=0 refused; Error: never matches record warning; S3 scope isolation; S5 math.pow.
        bad_e = b1(params=B1_PARAMS + [
            P("p_amb", "AbsolutePressure", "100000.0", "Pa"), P("n_m", "AmountOfSubstance", "1.0", "mol"),
            P("C_v", "MolarHeatCapacity", "20.8", "J/(mol.K)"), P("R_g", "MolarHeatCapacity", "8.314", "J/(mol.K)"),
            P("A", "Area", "0.01", "m2"), P("V_0", "Volume", "0.001", "m3"), P("s_0", "Position", "0.05", "m"),
            P("V_min", "Volume", "0.0005", "m3"), P("V_max", "Volume", "0.002", "m3"),
            P("T_min", "Temperature", "250.0", "K"), P("T_max", "Temperature", "400.0", "K"),
        ], comps=B1_COMPS + [
            "PhysLab.Pack.IdealGasCylinder gas(n=n_m, C_v=C_v, R=R_g, A=A, V_0=V_0, s_0=s_0, e=0, p_amb=p_amb, V_min=V_min, V_max=V_max, T_min=T_min, T_max=T_max, T(start=T_i, fixed=true))",
            "Modelica.Thermal.HeatTransfer.Sources.FixedHeatFlow q0(Q_flow=0.0, alpha=0)",
        ], eqs=B1_EQS + [("ground.flange", "gas.flange_a"), ("body.flange_a", "gas.flange_b"), ("q0.port", "gas.heatPort")])
        self.assertRefused(self.lint(bad_e, allow_pack=True), "RF-BOUND")
        err_alias = REG.classify_warning("Error: The model contains alias variables with redundant start and/or conflicting nominal values. It is recommended to resolve the conflicts, because otherwise the system could be hard to solve. To print the conflicting alias sets and the chosen candidates please use -d=aliasConflicts.")
        self.assertEqual(err_alias["disposition"], "fatal")
        with self.assertRaises(KeyError):
            eval_expr("$.p_amb", {"p_amb": 1e5}, instance_env={})
        with self.assertRaises(ValueError):
            eval_expr("x ** 0.5", {"x": -4.0})

    def test_sol_rereview_regressions(self):
        import copy
        from physlab.ledger import _groups, evaluate_ledger
        from physlab.registry import Registry
        # 1. Driven Force (Constant -> Force.f) face compensation on FHF.Cylinder -> RF-DATUM.
        p_drv = [
            P("p_atm_fhf", "AbsolutePressure", "0.0", "Pa"), P("p_amb", "AbsolutePressure", "100000.0", "Pa"),
            P("A_c", "Area", "0.01", "m2"), P("F_comp", "Force", "p_amb * A_c", "N", value=1000.0, kind="derived"),
            P("s0", "Position", "0.1", "m"), P("T_i", "Temperature", "300.0", "K"), P("m_p", "Mass", "1.0", "kg"),
        ]
        c_drv = [
            "Modelica.Thermal.FluidHeatFlow.Sources.Ambient amb(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_i, usePressureInput=false, useTemperatureInput=false)",
            "Modelica.Thermal.FluidHeatFlow.Components.Cylinder cyl(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), A=A_c, useSupport=false, s(start=s0, fixed=true), T0=T_i, T0fixed=true, useHeatPort=false)",
            "Modelica.Mechanics.Translational.Components.Mass piston(m=m_p, v(start=0.0, fixed=true))",
            "Modelica.Blocks.Sources.Constant ksrc(k=F_comp)",
            "Modelica.Mechanics.Translational.Sources.Force drv(useSupport=false)",
        ]
        e_drv = [("amb.flowPort", "cyl.flowPort"), ("cyl.flange", "piston.flange_a"),
                 ("piston.flange_b", "drv.flange"), ("ksrc.y", "drv.f")]
        self.assertRefused(self.lint(build("DrivenComp", p_drv, c_drv, e_drv)), "RF-DATUM")
        # 2. Closed grammar: experiment(StopTime.foo=1), experiment(StopTime(foo=1)), __multiphysics(params=1), name={"m_body"}.
        bad_exp = b1().replace("StopTime=1", "StopTime.foo=1")
        self.assertNotEqual(bad_exp, b1())
        self.assertRefused(self.lint(bad_exp), "RF-STRUCTURE")
        self.assertRefused(self.lint(b1().replace("StopTime=1", "StopTime(foo=1)")), "RF-STRUCTURE")
        bad_mp = re.sub(r"params=\{.*?\}", "params=1", b1(), flags=re.S)
        self.assertNotEqual(bad_mp, b1())
        self.assertRefused(self.lint(bad_mp), "RF-TRACE")
        self.assertRefused(self.lint(b1().replace('name="m_body"', 'name={"m_body"}')), "RF-TRACE")
        # 3. A-12b: authored value="overridden for this run" refused (stipulated AND derived on literal).
        bad_ov = b1().replace('name="m_body", kind="stipulated", source="R1a-2 fixture", unit="kg", value=2.0',
                              'name="m_body", kind="stipulated", source="R1a-2 fixture", unit="kg", value="overridden for this run"')
        self.assertNotEqual(bad_ov, b1())
        self.assertRefused(self.lint(bad_ov), "RF-TRACE")
        self.assertRefused(self.lint(bad_ov.replace('kind="stipulated"', 'kind="derived"', 1)), "RF-TRACE")
        # 4. Indexed connectivity: partial array cond[1] of cond[2] -> RF-PORT; huge N=200000000 fast RF-BOUND;
        #    G-trace cond[N_res] matches canonical cond[2]; ledger _groups resolves cond[N_res] only to [2].
        p_arr = [P("N_res", "Integer", "2", "1"), P("G_k", "ThermalConductance", "5.0", "W/K"),
                 P("T_a", "Temperature", "310.0", "K"), P("T_b", "Temperature", "300.0", "K")]
        c_arr = [
            "Modelica.Thermal.HeatTransfer.Sources.FixedTemperature ha(T=T_a)",
            "Modelica.Thermal.HeatTransfer.Sources.FixedTemperature hb(T=T_b)",
            "Modelica.Thermal.HeatTransfer.Components.ThermalConductor cond[N_res](each G=G_k)",
        ]
        self.assertRefused(self.lint(build("PartialArr", p_arr, c_arr, [("ha.port", "cond[1].port_a"), ("cond[1].port_b", "hb.port")])), "RF-PORT")
        p_huge = [P("N_res", "Integer", "200000000", "1"), *p_arr[1:]]
        self.assertRefused(self.lint(build("HugeArr", p_huge, c_arr, [("ha.port", "cond[1].port_a"), ("cond[1].port_b", "hb.port")])), "RF-STRUCTURE")
        e_full = [("ha.port", "cond[1].port_a"), ("cond[1].port_b", "cond[N_res].port_a"), ("cond[N_res].port_b", "hb.port")]
        self.assertTrue(self.lint(build("ArrGTrace", p_arr, c_arr, e_full, graph=(["ha", "hb", "cond"], e_full))).ok)
        p_plus = [P("N_res", "Integer", "+2", "1", value=2), *p_arr[1:]]
        p_expr = [P("N_res", "Integer", "1+1", "1", value=2, kind="derived"), *p_arr[1:]]
        p_big = [*p_arr, P("unused_huge", "Real", "9" * 310, "1", trace=False)]
        self.assertTrue(self.lint(build("ArrPlus", p_plus, c_arr, e_full, graph=(["ha", "hb", "cond"], e_full))).ok)
        self.assertTrue(self.lint(build("ArrExpr", p_expr, c_arr, e_full, graph=(["ha", "hb", "cond"], e_full))).ok)
        self.assertIsNotNone(self.lint(build("ArrBig", p_big, c_arr, e_full, graph=(["ha", "hb", "cond"], e_full)), strict_trace=False))
        g = _groups([("cond[N_res].port_a", "ha.port")], {"N_res": 2, "cond[1].port_a.Q_flow": [0.0], "cond[2].port_a.Q_flow": [0.0]})
        self.assertEqual(g, [["cond[2].port_a", "ha.port"]])
        # 5. W1-F05 Ambient registry authority + unknown W1-F99 boundary row raises ValueError.
        amb_src = build("AmbOnly", [P("p_atm_fhf", "AbsolutePressure", "0.0", "Pa"), P("T_i", "Temperature", "300.0", "K")],
                        ["Modelica.Thermal.FluidHeatFlow.Sources.Ambient amb(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_i, usePressureInput=false, useTemperatureInput=false)"],
                        [])
        pm_amb = self.lint(amb_src, strict_trace=False).parsed
        cols_amb = {"time": [0.0, 1.0], "amb.flowPort.m_flow": [-1.0, -1.0], "amb.flowPort.p": [1000.0, 1000.0],
                    "amb.flowPort.H_flow": [-1.25e6, -1.25e6], "amb.T": [300.0, 300.0], "amb.T_port": [300.0, 300.0],
                    "amb.medium.rho": [995.6, 995.6], "amb.medium.cp": [4177.0, 4177.0]}
        rep_full = evaluate_ledger(pm_amb, REG, cols_amb)
        reg_copy = copy.deepcopy(REG)
        row_f05 = reg_copy.get_class("Modelica.Thermal.FluidHeatFlow.Sources.Ambient")
        row_f05["ledger"].update(W_in={"hydraulic": "0", "thermal": "0"}, S_in="0", mass="0")
        rep_zero = evaluate_ledger(pm_amb, reg_copy, cols_amb)
        self.assertNotEqual(rep_full["mass"]["global"]["scale"], rep_zero["mass"]["global"]["scale"])
        self.assertNotEqual(rep_full["first_law"]["thermal"]["scale"], rep_zero["first_law"]["thermal"]["scale"])
        self.assertNotEqual(rep_full["second_law"]["closure"]["scale"], rep_zero["second_law"]["closure"]["scale"])
        row_f05["ledger"]["role"] = "bogus"  # M-next-2 C-02.3: role dispatch fails closed on an unknown role
        with self.assertRaises(ValueError):
            evaluate_ledger(pm_amb, reg_copy, cols_amb)
        # 6. P-04: System.dp_small=2 refused.
        bad_sys = Path("benchmarks/r1a/w1_compose/B3_DrainingTankFluidComparator.mo").read_text(encoding="utf-8")
        bad_sys = bad_sys.replace("dp_small = 1.0", "dp_small = 2.0").replace('name="dp_small", source="B3", value=1.0', 'name="dp_small", source="B3", value=2.0')
        self.assertRefused(self.lint(bad_sys, profile="comparator"), "RF-MODIFIER-BANNED")
        # 7. Shared moving support + flange double init -> A-11a RF-INIT.
        p_sh = [P("p_atm_fhf", "AbsolutePressure", "0.0", "Pa"), P("A_c", "Area", "0.01", "m2"),
                P("s0", "Position", "0.1", "m"), P("T_i", "Temperature", "300.0", "K"), P("m_p", "Mass", "1.0", "kg")]
        c_sh = [
            "Modelica.Thermal.FluidHeatFlow.Sources.Ambient amb(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), constantAmbientPressure=p_atm_fhf, constantAmbientTemperature=T_i, usePressureInput=false, useTemperatureInput=false)",
            "Modelica.Mechanics.Translational.Components.Mass sup(m=m_p, s(start=0.0, fixed=true), v(start=0.0, fixed=true))",
            "Modelica.Mechanics.Translational.Components.Mass pis(m=m_p, v(start=0.0, fixed=true))",
            "Modelica.Thermal.FluidHeatFlow.Components.Cylinder c1(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), A=A_c, useSupport=true, s(start=s0, fixed=true), T0=T_i, T0fixed=true, useHeatPort=false)",
            "Modelica.Thermal.FluidHeatFlow.Components.Cylinder c2(medium=Modelica.Thermal.FluidHeatFlow.Media.Water(), A=A_c, useSupport=true, s(start=s0, fixed=true), T0=T_i, T0fixed=true, useHeatPort=false)",
        ]
        e_sh = [("amb.flowPort", "c1.flowPort"), ("amb.flowPort", "c2.flowPort"),
                ("sup.flange_a", "c1.support"), ("sup.flange_a", "c2.support"),
                ("pis.flange_a", "c1.flange"), ("pis.flange_a", "c2.flange")]
        self.assertRefused(self.lint(build("SharedRel", p_sh, c_sh, e_sh)), "RF-INIT")


if __name__ == "__main__":
    unittest.main(verbosity=2)
