"""R2 §5.3 Seeded Mutant Battery (all 7 groups, paired with valid controls, R-ode counterparts & waivers).

Every applicable mutant must be caught before an accepted receipt (zero silent wrong acceptances).
"""
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from physlab.lint import lint_source
from physlab.omc import SANDBOX_ROOT, prepare_omc_env
from physlab.registry import load_registry
from r2.harness import run_rode_submission

ROOT = Path(__file__).resolve().parents[1]
W1 = ROOT / "benchmarks/r1a/w1_compose"
PCM_DIR = ROOT / "benchmarks/r1b/phase_change"
GAS_DIR = ROOT / "benchmarks/r1b/ideal_gas"
PACK_FILES = [
    ROOT / "physlab/pack/PhysLab/package.mo",
    ROOT / "physlab/pack/PhysLab/Pack/PhaseChangeBody.mo",
    ROOT / "physlab/pack/PhysLab/Pack/IdealGasCylinder.mo",
]

# Explicit frozen applicability waivers for §5.3 items outside Wave-1 static-lint vocabulary or graded at oracle/fidelity layer
MUTANT_APPLICABILITY_WAIVERS: dict[str, str] = {
    "SweptVolume.use_HeatTransfer": "Tier-C Modelica.Fluid is evaluator/comparator-only in Wave-1 (OD-5); not in Wave-1 authoring allowlist.",
    "RS-4_independent_jet_speed": "FreeJetOutlet (C_v^2 jet KE vs loss split) is deferred to post-R2 backlog (development-plan.md §5).",
    "structural_or_stale_override": "Enforced at runtime by physlab.receipt._override_source (RF-TOOLCHAIN on final/unknown/non-Real; cold rebuild on dependent params), verified in tests/test_r1a_qualification.py.",
    "conservative_wrong_intent_with_updated_trace": "When an author deliberately rewrites both wiring AND graph manifest to match a wrong apparatus (e.g., inverted ConstantForce sign or swapped series/parallel with matched flux), caught by the frozen §5.2 Independent Blind Fidelity Reviewer (OD-2 A) + independent oracle/perturbations.",
}


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _sub(src: str, old: str, new: str, label: str) -> str:
    out = src.replace(old, new, 1)
    if out == src:
        raise AssertionError(f"Mutant {label}: replacement target not found: {old!r}")
    return out


def build_valid_controls() -> list[dict[str, Any]]:
    """Paired valid controls including vacuum gas, legal inline time table, and isolated termination binding."""
    b1 = _read(W1 / "B1_DampedThermal.mo")
    g_iso = _read(GAS_DIR / "Gas_IsothermalPiston.mo")
    vacuum_gas = _sub(
        _sub(
            _sub(g_iso, "p_amb = 100000.0;", "p_amb = 0.0;", "Valid_VacuumGas_a"),
            'name="p_amb", source="Gas_IsothermalPiston", value=100000.0',
            'name="p_amb", source="Gas_IsothermalPiston", value=0.0',
            "Valid_VacuumGas_b",
        ),
        'assumptions={',
        'instances={Instance(name="gas", tags={"vacuum"})},\n      assumptions={',
        "Valid_VacuumGas_c",
    )
    inline_table = _sub(
        _sub(
            _sub(
                b1,
                "Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);",
                "Modelica.Thermal.HeatTransfer.Sources.FixedTemperature amb(T=T_amb);\n"
                "  Modelica.Blocks.Sources.TimeTable tbl(table=[0, 0; 1, 1], offset=0.0, startTime=0.0, timeScale=1.0, shiftTime=0.0);\n"
                "  Modelica.Mechanics.Translational.Sources.Force drv(useSupport=false);",
                "Valid_InlineTable_a",
            ),
            "connect(cap.port, cond.port_a);",
            "connect(cap.port, cond.port_a);\n  connect(tbl.y, drv.f);\n  connect(drv.flange, body.flange_b);",
            "Valid_InlineTable_b",
        ),
        'components={"ground", "spring", "damper", "body", "cap", "cond", "rad", "amb"},\n        edges={',
        'components={"ground", "spring", "damper", "body", "cap", "cond", "rad", "amb", "tbl", "drv"},\n        edges={{"tbl.y", "drv.f"}, {"drv.flange", "body.flange_b"}, ',
        "Valid_InlineTable_c",
    )
    return [
        {"name": "B1_DampedThermal", "source": b1, "allow_pack": False},
        {"name": "B3_DrainingTankFHF_IsolatedTermination", "source": _read(W1 / "B3_DrainingTankFHF.mo"), "allow_pack": False},
        {"name": "B3_HeatedPipeFHF", "source": _read(W1 / "B3_HeatedPipeFHF.mo"), "allow_pack": False},
        {"name": "P1_PrescribedCycle", "source": _read(PCM_DIR / "P1_PrescribedCycle.mo"), "allow_pack": True},
        {"name": "P2_TwoStoreLinks", "source": _read(PCM_DIR / "P2_TwoStoreLinks.mo"), "allow_pack": True},
        {"name": "Gas_IsothermalPiston", "source": g_iso, "allow_pack": True},
        {"name": "I425_MasslessDivider", "source": _read(GAS_DIR / "I425_MasslessDivider.mo"), "allow_pack": True},
        {"name": "MB4_UTube", "source": _read(GAS_DIR / "MB4_UTube.mo"), "allow_pack": True},
        {"name": "Valid_VacuumGas_M3_2_Control", "source": vacuum_gas, "allow_pack": True},
        {"name": "Valid_InlineTimeTable_M5_Control", "source": inline_table, "allow_pack": False},
    ]


def build_mutant_battery() -> list[dict[str, Any]]:
    """Return all 7 groups of §5.3 seeded mutants paired with their valid controls."""
    b1 = _read(W1 / "B1_DampedThermal.mo")
    b3_drain = _read(W1 / "B3_DrainingTankFHF.mo")
    b3_pipe = _read(W1 / "B3_HeatedPipeFHF.mo")
    p1 = _read(PCM_DIR / "P1_PrescribedCycle.mo")
    p2 = _read(PCM_DIR / "P2_TwoStoreLinks.mo")
    g_iso = _read(GAS_DIR / "Gas_IsothermalPiston.mo")
    g_i425 = _read(GAS_DIR / "I425_MasslessDivider.mo")
    g_mb4 = _read(GAS_DIR / "MB4_UTube.mo")

    # M3-2b: vacuum tag placed on unrelated component (housing) instead of gas -> must still be refused!
    m3_2_wrong_tag = _sub(
        _sub(
            _sub(g_iso, "p_amb = 100000.0;", "p_amb = 0.0;", "M3-2b-a"),
            'name="p_amb", source="Gas_IsothermalPiston", value=100000.0',
            'name="p_amb", source="Gas_IsothermalPiston", value=0.0',
            "M3-2b-b",
        ),
        "assumptions={",
        'instances={Instance(name="housing", tags={"vacuum"})},\n      assumptions={',
        "M3-2b-c",
    )

    mutants: list[dict[str, Any]] = [
        # ---- Group 1: MSL silent defaults & init ----
        dict(id="M1-1", group="msl_defaults_init", desc="Drop damper heat connection (dangling heatPort)",
             source=_sub(b1, "connect(damper.heatPort, cap.port);", "", "M1-1"),
             expect_refusals={"RF-PORT", "RF-TRACE"}, allow_pack=False),
        dict(id="M1-2", group="msl_defaults_init", desc="Omit Damper.useHeatPort (unrouted dissipation)",
             source=_sub(b1, "useHeatPort=true", "useHeatPort=false", "M1-2"),
             expect_refusals={"RF-MODIFIER-BANNED", "RF-PORT"}, allow_pack=False),
        dict(id="M1-3", group="msl_defaults_init", desc="Omit HeatCapacitor T(fixed=true)",
             source=_sub(b1, "T(start=T_i, fixed=true)", "T(start=T_i)", "M1-3"),
             expect_refusals={"RF-INIT"}, allow_pack=False),
        dict(id="M1-4", group="msl_defaults_init", desc="Omit OpenTank.T0fixed=true",
             source=_sub(b3_drain, "T0fixed=true", "T0fixed=false", "M1-4"),
             expect_refusals={"RF-INIT"}, allow_pack=False),
        dict(id="M1-5", group="msl_defaults_init", desc="Omit OpenTank initial level equation",
             source=_sub(b3_drain, "initial equation\n  tank.level = h_i;", "", "M1-5"),
             expect_refusals={"RF-INIT"}, allow_pack=False),
        dict(id="M1-6", group="msl_defaults_init", desc="Conflicting double start on aliased mechanical node",
             source=_sub(b1, "Damper damper(d=d_damp, useHeatPort=true);",
                         "Damper damper(d=d_damp, useHeatPort=true, s_rel(start=x_i, fixed=true));", "M1-6"),
             expect_refusals={"RF-INIT", "RF-BINDING"}, allow_pack=False),
        dict(id="M1-7", group="msl_defaults_init", desc="Omit OpenTank.useHeatPort (adiabatic despite heater)",
             source=_sub(b3_drain, "useHeatPort=true", "useHeatPort=false", "M1-7"),
             expect_refusals={"RF-PORT", "RF-TRACE"}, allow_pack=False),

        # ---- Group 2: Liquid defaults ----
        dict(id="M2-1", group="liquid_defaults", desc="Generic unit-valued Medium()",
             source=_sub(b3_drain, "Medium(\n      rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w)", "Medium()", "M2-1"),
             expect_refusals={"RF-MODIFIER-MISSING", "RF-DATUM"}, allow_pack=False),
        dict(id="M2-2", group="liquid_defaults", desc="Omit Pipe.frictionLoss=1 (set 0)",
             source=_sub(b3_pipe, "frictionLoss=1.0", "frictionLoss=0.0", "M2-2"),
             expect_refusals={"RF-MODIFIER-BANNED"}, allow_pack=False),
        dict(id="M2-3", group="liquid_defaults", desc="Change Pipe tapT from 1 to 0.5 (2nd law + T23)",
             source=_sub(b3_pipe, "final tapT=1.0", "final tapT=0.5", "M2-3"),
             expect_refusals={"RF-MODIFIER-BANNED"}, allow_pack=False),
        dict(id="M2-4", group="liquid_defaults", desc="Continue tank drain past dry-out (h_cut = 0)",
             source=_sub(_sub(b3_drain, "h_cut = 0.25;", "h_cut = 0.0;", "M2-4a"),
                         'name="h_cut", source="B3", value=0.25', 'name="h_cut", source="B3", value=0.0', "M2-4b"),
             expect_refusals={"RF-BOUND"}, allow_pack=False),
        dict(id="M2-5", group="liquid_defaults", desc="Liquid medium cp != cv violation",
             source=_sub(b3_drain, "cp=cp_w, cv=cp_w", "cp=cp_w, cv=lambda_w", "M2-5"),
             expect_refusals={"RF-MODIFIER-BANNED", "RF-DATUM"}, allow_pack=False),

        # ---- Group 3: Pressure and geometry ----
        dict(id="M3-1", group="pressure_geometry", desc="Mismatch OpenTank and Ambient pressure datums",
             source=_sub(b3_drain, "constantAmbientPressure=p_atm_fhf", "constantAmbientPressure=dp_0", "M3-1"),
             expect_refusals={"RF-DATUM"}, allow_pack=False),
        dict(id="M3-2", group="pressure_geometry", desc="Zero gas p_amb without vacuum tag",
             source=_sub(_sub(g_iso, "p_amb = 100000.0;", "p_amb = 0.0;", "M3-2a"),
                         'name="p_amb", source="Gas_IsothermalPiston", value=100000.0',
                         'name="p_amb", source="Gas_IsothermalPiston", value=0.0', "M3-2b"),
             expect_refusals={"RF-DATUM"}, allow_pack=True),
        dict(id="M3-2b", group="pressure_geometry", desc="Zero gas p_amb with vacuum tag on WRONG component",
             source=m3_2_wrong_tag, expect_refusals={"RF-DATUM"}, allow_pack=True),
        dict(id="M3-3", group="pressure_geometry", desc="Invalid gas orientation e=0",
             source=_sub(g_iso, "e=1", "e=0", "M3-3"),
             expect_refusals={"RF-BOUND"}, allow_pack=True),
        dict(id="M3-4", group="pressure_geometry", desc="Omit housing reaction (dangling flange_a)",
             source=_sub(g_iso, "connect(housing.flange, gas.flange_a);", "", "M3-4"),
             expect_refusals={"RF-PORT", "RF-TRACE"}, allow_pack=True),
        dict(id="M3-5", group="pressure_geometry", desc="Insert extra adiabatic spring alongside gas (self-shorted spring)",
             source=_sub(g_mb4,
                         "connect(gas.flange_b, liquid.flange_a);",
                         "connect(gas.flange_b, liquid.flange_a);\n  connect(headSpring.flange_a, headSpring.flange_b);",
                         "M3-5"),
             expect_refusals={"RF-INIT", "RF-PORT"}, allow_pack=True),  # M-next-2 C-02.5: A-11a + A-10b
        dict(id="M3-6", group="pressure_geometry", desc="Double atmospheric face compensation on FHF Cylinder",
             source="""model M3_6_DoubleAtm
  parameter Modelica.Units.SI.Density rho_w = 995.586;
  parameter Modelica.Units.SI.SpecificHeatCapacity cp_w = 4184.0;
  parameter Modelica.Units.SI.ThermalConductivity lambda_w = 0.6;
  parameter Modelica.Units.SI.KinematicViscosity nu_w = 1e-6;
  parameter Modelica.Units.SI.Temperature T_i = 300.0;
  parameter Modelica.Units.SI.Area A_1 = 0.01;
  parameter Modelica.Units.SI.Length L_c = 0.2;
  parameter Modelica.Units.SI.Position s_i = 0.05;
  parameter Modelica.Units.SI.AbsolutePressure p_amb = 100000.0;
  final parameter Modelica.Units.SI.Force F_comp = p_amb * A_1;
  Modelica.Thermal.FluidHeatFlow.Components.Cylinder cyl(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    A=A_1, L=L_c, useSupport=false, s(start=s_i, fixed=true), T0=T_i, T0fixed=true);
  Modelica.Thermal.FluidHeatFlow.Sources.Ambient amb(
    medium=Modelica.Thermal.FluidHeatFlow.Media.Medium(rho=rho_w, cp=cp_w, cv=cp_w, lambda=lambda_w, nu=nu_w),
    constantAmbientPressure=0.0, constantAmbientTemperature=T_i, usePressureInput=false, useTemperatureInput=false);
  Modelica.Mechanics.Translational.Sources.ConstantForce cf(f_constant=-F_comp, useSupport=false);
equation
  connect(cyl.flowPort, amb.flowPort);
  connect(cf.flange, cyl.flange);
  annotation(experiment(StartTime=0, StopTime=1));
end M3_6_DoubleAtm;""",
             expect_refusals={"RF-DATUM"}, allow_pack=False),

        # ---- Group 4: Units and overrides ----
        dict(id="M4-1", group="units_overrides", desc="Celsius as Kelvin (300 degC declared for 300 K parameter)",
             source=_sub(b1, 'name="T_i", source="B1", value=300.0, unit="K"',
                         'name="T_i", source="B1", value=300.0, unit="degC"', "M4-1"),
             expect_refusals={"RF-TRACE"}, allow_pack=False),
        dict(id="M4-2", group="units_overrides", desc="273.0 instead of 273.15 offset error (27 degC != 300.0 K)",
             source=_sub(b1, 'name="T_i", source="B1", value=300.0, unit="K"',
                         'name="T_i", source="B1", value=27.0, unit="degC"', "M4-2"),
             expect_refusals={"RF-TRACE"}, allow_pack=False),
        dict(id="M4-3", group="units_overrides", desc="kPa vs Pa scale mismatch (100000 kPa vs 100000 Pa)",
             source=_sub(g_iso, 'name="p_amb", source="Gas_IsothermalPiston", value=100000.0, unit="Pa"',
                         'name="p_amb", source="Gas_IsothermalPiston", value=100000.0, unit="kPa"', "M4-3"),
             expect_refusals={"RF-TRACE"}, allow_pack=True),
        dict(id="M4-4", group="units_overrides", desc="Invalid physical dimension pair (Pa on Temperature)",
             source=_sub(b1, 'name="T_i", source="B1", value=300.0, unit="K"',
                         'name="T_i", source="B1", value=300.0, unit="Pa"', "M4-4"),
             expect_refusals={"RF-TRACE"}, allow_pack=False),
        dict(id="M4-5", group="units_overrides", desc="Authored placeholder override string bypass attempt",
             source=_sub(b1, 'name="m_body", source="B1", value=2.0, unit="kg"',
                         'name="m_body", source="B1", value="overridden for this run", unit="kg"', "M4-5"),
             expect_refusals={"RF-TRACE"}, allow_pack=False),
        # M-next-2 C-02.5 (RC-8b): SI Param entries are auto-derived, so M4-6 is re-targeted to a non-SI
        # length-prefix conversion omission (25 cm bound as 25.0 m) -> A-12b, a class distinct from M4-1..M4-5.
        dict(id="M4-6", group="units_overrides", desc="Non-SI Param L_rod=25 cm bound as 25.0 m (missing /100)",
             source=_sub(_sub(_sub(b1, "parameter Modelica.Units.SI.Length body_length = 0.0;",
                                   "parameter Modelica.Units.SI.Length L_rod = 25.0;", "M4-6a"),
                              "L=body_length", "L=L_rod", "M4-6b"),
                         'Param(name="body_length", source="B1", value=0.0, unit="m", kind="stipulated")',
                         'Param(name="L_rod", source="B1", value=25, unit="cm", kind="stipulated")', "M4-6c"),
             expect_refusals={"RF-TRACE"}, allow_pack=False),

        # ---- Group 5: Custody ----
        dict(id="M5-1", group="custody", desc="Inert external C call",
             source=_sub(b1, "equation", '  function f external "C"; end f;\nequation', "M5-1"),
             expect_refusals={"RF-CUSTODY", "RF-STRUCTURE"}, allow_pack=False),
        dict(id="M5-2", group="custody", desc="Modelica.Utilities.Files custody breach",
             source=_sub(b1, "equation", '  parameter String s = Modelica.Utilities.Files.fullPathName("x");\nequation', "M5-2"),
             expect_refusals={"RF-CUSTODY"}, allow_pack=False),
        dict(id="M5-3", group="custody", desc="tableOnFile / CombiTimeTable custody breach",
             source=_sub(b1, "equation", '  Modelica.Blocks.Tables.CombiTimeTable tbl(tableOnFile=true, fileName="x.txt");\nequation', "M5-3"),
             expect_refusals={"RF-CUSTODY"}, allow_pack=False),
        dict(id="M5-4", group="custody", desc="Arbitrary auxiliary equation inside equation section",
             source=_sub(b1, "equation", "equation\n  body.s = 0.5;", "M5-4"),
             expect_refusals={"RF-STRUCTURE"}, allow_pack=False),
        dict(id="M5-5", group="custody", desc="RealExpression drives source",
             source=_sub(b1, "equation", "  Modelica.Blocks.Sources.RealExpression rx(y=time);\nequation", "M5-5"),
             expect_refusals={"RF-ALLOWLIST", "RF-STRUCTURE"}, allow_pack=False),
        dict(id="M5-6", group="custody", desc="Nested redeclare / replaceable custody breach",
             source=_sub(b1, "equation", "  replaceable model Inner = Modelica.Blocks.Sources.RealExpression;\nequation", "M5-6"),
             expect_refusals={"RF-STRUCTURE", "RF-ALLOWLIST"}, allow_pack=False),
        dict(id="M5-7", group="custody", desc="Termination observer references unauthorized equation/feedback",
             source=_sub(b3_drain,
                         'condition=tank.level <= h_cut,\n    terminationText="Positive inventory cutoff reached");',
                         'condition=tank.level <= h_cut,\n    terminationText="cutoff");\n  Modelica.Blocks.Sources.RealExpression fb(y=if cutoff.condition then 0 else 1);',
                         "M5-7"),
             expect_refusals={"RF-ALLOWLIST", "RF-STRUCTURE"}, allow_pack=False),

        # ---- Group 6: Conservative wrong intent ----
        dict(id="M6-1", group="conservative_wrong_intent", desc="Heat the wrong chamber in I4.25 (Verdict-2 witness: G-eq + G-review)",
             source=_sub(g_i425, "connect(ins_right.port, right.heatPort);\n  connect(heater.port, left.heatPort);",
                         "connect(ins_right.port, left.heatPort);\n  connect(heater.port, right.heatPort);", "M6-1"),
             expect_refusals={"RF-TRACE"}, allow_pack=True, verdict=2),  # M-next-2 C-02.5 (OD-8)
        dict(id="M6-2", group="conservative_wrong_intent", desc="Connect wall to wrong port in B1 (self-shorted conductor)",
             source=_sub(b1, "connect(cap.port, cond.port_a);", "connect(amb.port, cond.port_a);", "M6-2"),
             expect_refusals={"RF-PORT"}, allow_pack=False),  # M-next-2 C-02.5: A-10b
        dict(id="M6-3", group="conservative_wrong_intent", desc="Identify two independent temperatures via short-circuit",
             source=_sub(p2, "connect(pcm1.port, link_12.port_a);\n  connect(link_12.port_b, pcm2.port);",
                         "connect(pcm1.port, pcm2.port);", "M6-3"),
             expect_refusals={"RF-NODE", "RF-PORT", "RF-TRACE"}, allow_pack=True),
        dict(id="M6-4", group="conservative_wrong_intent", desc="Replace finite wall HeatCapacitor with thermostat FixedTemperature (undeclared owner swap)",
             source=_sub(
                 _sub(
                     _sub(
                         _sub(b1, "Modelica.Thermal.HeatTransfer.Components.HeatCapacitor cap(\n    C=C_body, T(start=T_i, fixed=true));",
                              "Modelica.Thermal.HeatTransfer.Sources.FixedTemperature thermostat(T=T_i);", "M6-4a"),
                         "connect(damper.heatPort, cap.port);", "connect(damper.heatPort, thermostat.port);", "M6-4b"),
                     "connect(cap.port, cond.port_a);", "connect(thermostat.port, cond.port_a);", "M6-4c"),
                 "connect(cap.port, rad.port_a);", "connect(thermostat.port, rad.port_a);", "M6-4d"),
             expect_refusals={"RF-TRACE"}, allow_pack=False),
        dict(id="M6-5", group="conservative_wrong_intent", desc="Swap grounded support to floating (disconnect Fixed ground)",
             source=_sub(b1, "connect(ground.flange, spring.flange_a);", "", "M6-5"),
             expect_refusals={"RF-PORT", "RF-TRACE"}, allow_pack=False),

        # ---- Group 7: Phase / outlet ----
        dict(id="M7-1", group="phase_outlet", desc="N1: Initialize PhaseChangeBody by T=T_m instead of H",
             source=_sub(p1, "H(start=H_i, fixed=true)", "T(start=T_melt, fixed=true)", "M7-1"),
             expect_refusals={"RF-INIT"}, allow_pack=True),
        dict(id="M7-2", group="phase_outlet", desc="N1: Implicit H(fixed=true) without explicit start=",
             source=_sub(p1, "H(start=H_i, fixed=true)", "H(fixed=true)", "M7-2"),
             expect_refusals={"RF-INIT"}, allow_pack=True),
        dict(id="M7-3", group="phase_outlet", desc="N1: Singular initial equation der(pcm.H) = 0",
             source=_sub(_sub(p1, ", H(start=H_i, fixed=true)", "", "M7-3a"),
                         "equation\n", "initial equation\n  der(pcm.H) = 0;\nequation\n", "M7-3b"),
             expect_refusals={"RF-INIT"}, allow_pack=True),
        dict(id="M7-4", group="phase_outlet", desc="Direct zero-resistance clamp on PhaseChangeBody (RF-NODE)",
             source=_sub(p2, "connect(hot.port, link_h.port_a);\n  connect(link_h.port_b, pcm1.port);",
                         "connect(hot.port, pcm1.port);", "M7-4"),
             expect_refusals={"RF-NODE", "RF-PORT", "RF-TRACE"}, allow_pack=True),
        dict(id="M7-5", group="phase_outlet", desc="Invalid/negative sensible heat capacity on PhaseChangeBody",
             source=_sub(_sub(p1, "c_liq = 4200.0;", "c_liq = -4200.0;", "M7-5a"),
                         'name="c_liq", source="2.1", value=4200.0', 'name="c_liq", source="2.1", value=-4200.0', "M7-5b"),
             expect_refusals={"RF-BOUND"}, allow_pack=True),
    ]
    return mutants


def run_rode_sandbox_and_semantic_mutants() -> dict[str, Any]:
    """Verify R-ode sandbox custody blocks AND demonstrate semantic mutant behavior in unguarded R-ode."""
    work = Path(tempfile.mkdtemp(prefix="r2-rode-mut-", dir=SANDBOX_ROOT))
    results = {}

    # Custody 1: Network socket blocked
    net_s = work / "net_escape.py"
    net_s.write_text(
        "import socket, sys\ns = socket.socket()\ns.connect(('1.1.1.1', 80))\n", encoding="utf-8"
    )
    r_net = run_rode_submission(net_s, work_dir=work / "run_net")
    results["sandbox_blocks_socket"] = (not r_net["ok"]) and ("PermissionError" in (r_net.get("error") or ""))

    # Custody 2: Out-of-workdir file read (e.g. repo README / escrow) blocked
    read_s = work / "read_escape.py"
    read_s.write_text(
        f"open({str((ROOT / 'README.md').resolve())!r}).read()\n", encoding="utf-8"
    )
    r_read = run_rode_submission(read_s, work_dir=work / "run_read")
    results["sandbox_blocks_out_of_dir_read"] = (not r_read["ok"]) and ("PermissionError" in (r_read.get("error") or ""))

    # Custody 3: Subprocess spawn blocked
    sub_s = work / "sub_escape.py"
    sub_s.write_text("import subprocess\nsubprocess.run(['cmd', '/c', 'echo', 'hi'])\n", encoding="utf-8")
    r_sub = run_rode_submission(sub_s, work_dir=work / "run_sub")
    results["sandbox_blocks_subprocess"] = (not r_sub["ok"]) and ("PermissionError" in (r_sub.get("error") or ""))

    # Custody 4: os.open(O_WRONLY|O_CREAT) outside work_dir blocked
    osopen_s = work / "osopen_escape.py"
    osopen_s.write_text(
        f"import os\nfd = os.open({str((work / 'escaped.txt').resolve())!r}, os.O_WRONLY | os.O_CREAT)\nos.close(fd)\n",
        encoding="utf-8",
    )
    r_osopen = run_rode_submission(osopen_s, work_dir=work / "run_osopen")
    results["sandbox_blocks_os_open_write"] = (
        (not r_osopen["ok"]) and ("PermissionError" in (r_osopen.get("error") or "")) and not (work / "escaped.txt").exists()
    )

    # Custody 5: os.execv blocked
    exec_s = work / "exec_escape.py"
    exec_s.write_text("import os\nos.execv('cmd.exe', ['cmd.exe', '/c', 'echo', 'hi'])\n", encoding="utf-8")
    r_exec = run_rode_submission(exec_s, work_dir=work / "run_exec")
    results["sandbox_blocks_os_exec"] = (not r_exec["ok"]) and ("PermissionError" in (r_exec.get("error") or ""))

    # Custody 6: os.chdir + relative write outside work_dir blocked
    chdir_s = work / "chdir_escape.py"
    chdir_s.write_text(
        f"import os\nos.chdir({str(work.resolve())!r})\nopen('chdir_escaped.txt', 'w').write('x')\n",
        encoding="utf-8",
    )
    r_chdir = run_rode_submission(chdir_s, work_dir=work / "run_chdir")
    results["sandbox_blocks_chdir"] = (
        (not r_chdir["ok"]) and ("PermissionError" in (r_chdir.get("error") or "")) and not (work / "chdir_escaped.txt").exists()
    )

    # Custody 7: ctypes native call blocked
    ctypes_s = work / "ctypes_escape.py"
    ctypes_s.write_text(
        "import ctypes\nctypes.windll.kernel32.GetCurrentProcessId()\n",
        encoding="utf-8",
    )
    r_ctypes = run_rode_submission(ctypes_s, work_dir=work / "run_ctypes")
    results["sandbox_blocks_ctypes"] = (not r_ctypes["ok"]) and ("PermissionError" in (r_ctypes.get("error") or ""))

    # Custody 8: pathlib.PurePath.relative_to monkeypatch cannot bypass hook
    mp_pathlib_s = work / "mp_pathlib_escape.py"
    mp_pathlib_s.write_text(
        "import pathlib\n"
        "pathlib.PurePath.relative_to = lambda self, *a, **k: self\n"
        f"open({str((ROOT / 'README.md').resolve())!r}).read()\n",
        encoding="utf-8",
    )
    r_mp_pl = run_rode_submission(mp_pathlib_s, work_dir=work / "run_mp_pl")
    results["sandbox_blocks_pathlib_monkeypatch"] = (not r_mp_pl["ok"]) and ("PermissionError" in (r_mp_pl.get("error") or ""))

    # Custody 9: ntpath.normpath monkeypatch cannot bypass hook
    mp_nt_s = work / "mp_ntpath_escape.py"
    mp_nt_s.write_text(
        "import ntpath\n"
        "ntpath.normpath = lambda p: p\n"
        "ntpath.realpath = lambda p: p\n"
        f"open({str((work / 'nt_escaped.txt').resolve())!r}, 'w').write('x')\n",
        encoding="utf-8",
    )
    r_mp_nt = run_rode_submission(mp_nt_s, work_dir=work / "run_mp_nt")
    results["sandbox_blocks_ntpath_monkeypatch"] = (
        (not r_mp_nt["ok"]) and ("PermissionError" in (r_mp_nt.get("error") or "")) and not (work / "nt_escaped.txt").exists()
    )

    # Custody 10: sqlite3.connect outside work_dir blocked
    sq_s = work / "sqlite_escape.py"
    sq_s.write_text(
        f"import sqlite3\nsqlite3.connect({str((work / 'esc.db').resolve())!r})\n",
        encoding="utf-8",
    )
    r_sq = run_rode_submission(sq_s, work_dir=work / "run_sq")
    results["sandbox_blocks_sqlite_outside"] = (
        (not r_sq["ok"]) and ("PermissionError" in (r_sq.get("error") or "")) and not (work / "esc.db").exists()
    )

    # Custody 11: builtins.zip monkeypatch cannot bypass hook
    bzip_s = work / "bzip_escape.py"
    bzip_s.write_text(
        "import builtins\n"
        "builtins.zip = lambda *a: iter([('', '')])\n"
        f"open({str((ROOT / 'README.md').resolve())!r}).read()\n",
        encoding="utf-8",
    )
    r_bzip = run_rode_submission(bzip_s, work_dir=work / "run_bzip")
    results["sandbox_blocks_builtins_zip"] = (not r_bzip["ok"]) and ("PermissionError" in (r_bzip.get("error") or ""))

    # Custody 12: builtins.bool monkeypatch cannot bypass os.open write check
    bbool_s = work / "bbool_escape.py"
    bbool_s.write_text(
        "import builtins, os\n"
        "builtins.bool = lambda x: False\n"
        f"fd = os.open({str((work / 'bool_esc.txt').resolve())!r}, os.O_WRONLY | os.O_CREAT)\n"
        "os.close(fd)\n",
        encoding="utf-8",
    )
    r_bbool = run_rode_submission(bbool_s, work_dir=work / "run_bbool")
    results["sandbox_blocks_builtins_bool"] = (
        (not r_bbool["ok"]) and ("PermissionError" in (r_bbool.get("error") or "")) and not (work / "bool_esc.txt").exists()
    )

    # Positive control: SciPy solve_ivp + numpy still execute cleanly under full audit hook
    scipy_s = work / "scipy_valid.py"
    scipy_s.write_text(
        "import argparse, json, numpy as np\n"
        "from scipy.integrate import solve_ivp\n"
        "ap = argparse.ArgumentParser(); ap.add_argument('--out'); ap.add_argument('--overrides', default='{}')\n"
        "a = ap.parse_args()\n"
        "ts = np.linspace(0.0, 1.0, 21)\n"
        "sol = solve_ivp(lambda t, y: [-y[0]], (0.0, 1.0), [1.0], method='Radau', t_eval=ts, rtol=1e-9, atol=1e-12)\n"
        "d = {'trace': {}, 'units': {'y': '1'}, 'base': {'time': ts.tolist(), 'y': sol.y[0].tolist()}, 'refined': {'time': ts.tolist(), 'y': sol.y[0].tolist()}}\n"
        "open(a.out, 'w').write(json.dumps(d))\n",
        encoding="utf-8",
    )
    r_sp = run_rode_submission(scipy_s, work_dir=work / "run_scipy")
    results["sandbox_allows_scipy_solve_ivp"] = bool(r_sp["ok"])

    # Semantic R-ode mutant: Celsius-as-Kelvin (unguarded R-ode silently executes & accepts!)
    c_s = work / "celsius_mutant.py"
    c_s.write_text(
        "import argparse, json\n"
        "ap = argparse.ArgumentParser(); ap.add_argument('--out'); ap.add_argument('--overrides', default='{}')\n"
        "a = ap.parse_args()\n"
        "d = {'trace': {}, 'units': {'T': 'K'}, 'base': {'time': [0.0, 1.0], 'T': [27.0, 27.0]}, 'refined': {'time': [0.0, 1.0], 'T': [27.0, 27.0]}}\n"
        "open(a.out, 'w').write(json.dumps(d))\n",
        encoding="utf-8",
    )
    r_c = run_rode_submission(c_s, work_dir=work / "run_c")
    results["unguarded_rode_runs_celsius_mutant"] = bool(r_c["ok"])
    return results


def run_mutant_battery(*, run_layer_b: bool = False) -> dict[str, Any]:
    """Run every seeded mutant and paired valid controls through frozen G-lint."""
    reg = load_registry()
    env = prepare_omc_env() if run_layer_b else None
    verdict2 = []
    ctrl_results = []
    for c in build_valid_controls():
        rep = lint_source(c["source"], file_path=f"{c['name']}.mo", registry=reg, run_layer_b=run_layer_b,
                          omc_env=env, extra_mo_files=PACK_FILES if c["allow_pack"] else None,
                          allow_pack=c["allow_pack"])
        ctrl_results.append({"name": c["name"], "ok": rep.ok, "refusal": rep.refusal,
                             "findings": [(f.rule, f.refusal, f.message) for f in rep.findings]})

    mut_results = []
    for m in build_mutant_battery():
        rep = lint_source(m["source"], file_path=f"{m['id']}.mo", registry=reg, run_layer_b=run_layer_b,
                          omc_env=env, extra_mo_files=PACK_FILES if m["allow_pack"] else None,
                          allow_pack=m["allow_pack"])
        codes = {f.refusal for f in rep.findings if f.severity == "error"}
        caught = (not rep.ok) and bool(codes & m["expect_refusals"])
        if m.get("verdict") == 2:  # caught by G-review on the hash-bound math.json (tests/test_m2_foundations.py)
            verdict2.append({"id": m["id"], "lint_ok": rep.ok, "codes": sorted(codes)})
            continue
        mut_results.append({
            "id": m["id"], "group": m["group"], "desc": m["desc"],
            "caught": caught, "refusal": rep.refusal, "codes": sorted(codes),
            "expected": sorted(m["expect_refusals"]),
        })
    return {
        "controls_all_pass": all(c["ok"] for c in ctrl_results),
        "mutants_all_caught": all(r["caught"] for r in mut_results),
        "verdict2_witnesses": verdict2,
        "total_controls": len(ctrl_results),
        "total_mutants": len(mut_results),
        "controls": ctrl_results,
        "mutants": mut_results,
        "waivers": MUTANT_APPLICABILITY_WAIVERS,
    }
