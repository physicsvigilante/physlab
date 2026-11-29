# M-next-2 pre-contract evidence: native OMC 1.27.1 machine-readable mathematics

**Status.** Shared evidence for both participants, gathered by Opus before the contract proposals. This is a probe, not a design position.

**Script:** `probe_native_math.py`. **Outputs:** `work/<case>/` (`dae_{flat,optimiser,backEnd}.xml`, `instance.json`, `flat.mo`, `omc_stdout.txt`).

**Toolchain:** pinned OMC 1.27.1 + MSL 4.1.0, isolated sandbox.

**Cases.** Archived R2 R-mo submissions:
- `X1/rev rep1 att1`: gas, phase-change body, wall and spring.
- `F3/rev rep1 att2`: the FHF hydraulic-cylinder sign-flip model, i.e. the known R2 silent wrong.

## Native calls tested (all in one OMC launch, ~1.4 s total per model incl. MSL load)
| Call | Result |
| --- | --- |
| `dumpXMLDAE(cls, translationLevel="flat", addMathMLCode=true, addSolvingInfo=true)` | **Works.** XML (`DAE.xsd`), ~100–150 KB. See below. |
| `dumpXMLDAE(..., "optimiser")`, `(..., "backEnd")` | Work. Post-optimisation and BLT forms; adds `stateSelect`, more `fixed`. |
| `getModelInstance(cls, prettyPrint=true)` | Works. JSON instance tree (components, modifiers, connections, annotations), 0.5–0.8 MB (includes MSL class detail). |
| `instantiateModel(cls)` | Works (flat Modelica text, as used in M-next-1). |
| `translateModelFMU` | Not evaluated (script typing error; FMU not needed). |

## What `dumpXMLDAE(translationLevel="flat")` contains
- **Alias-eliminated declarative equations,** each as Modelica-syntax text **and** content MathML.
  - X1/rev has **19** equations; compare 50 statements in `flat.mo`, or 45 equations of which 27 are trivial.
  - F3/rev has **32** equations, including the FHF enthalpy/semiLinear bookkeeping.
  - Examples from X1: `gas.p * gas.V = gas.n * gas.R * gas.T`, `gas.n * gas.C_v * der(gas.T) = (-gasWall.Q_flow) - gas.p * der(gas.V)`, `gas.F = e * gas.A * (gas.p - gas.p_amb)`, the piecewise `pcm.T(H)` and `pcm.f_liq(H)`, Hooke, Fourier, capacitance.
  - Connection-set flow balances survive as genuine equations, e.g. `spring.f + (-load.f_constant) - gas.F = 0.0`.
- **Variables are grouped as `orderedVariables` (unknowns), `knownVariables` (parameters/constants) and `aliasVariables`.** Each carries:
  - `name`, `variability`, `type`, `fixed`, `flow`, MSL `comment` (e.g. `"Liquid mass fraction"`, `"Cut force directed into flange"`);
  - `unit`, `quantity`, `displayUnit`, `min`/`max`, `nominal`, `initialValue` (start);
  - `bindExpression` (parameter binding, or the alias target).
- **Signed aliases are explicit.** F3 att2: `drive.flange.f ← -donor.f` ("Cut force directed into flange") and `donor.flange.f ← donor.f`. Together with the equation `donor.flowPort.p * donor.A = -donor.f`, the R2 sign error is machine-readable natively.
- **Physical-validity constraints appear as `algorithm assert(...)` entries**, e.g. pack `T_min ≤ T ≤ T_max`, `V_min < V < V_max`, and FHF "Piston hit top of cylinder" bounds. `min`/`max` attributes appear on variables.
- **Not present:**
  - per-equation component/class origin (inferable from name prefixes; `*_info.json` has MSL source file/line for backend equations);
  - evaluated numeric values of *derived* parameters (bindings are symbolic; numbers come from `_init.xml` or a run's `-output` echo);
  - ~~initial equations: not yet checked~~. **Update (verified):** initial conditions **are** native. Each variable carries `fixed` + a symbolic `initialValue` in `attributesValues`, e.g. X1 `gas.T: initialValue=T_g_i, fixed=true`, `pcm.H: initialValue=H_i, fixed=true`, `gas.V: initialValue=V_0` (not fixed). A separate `initialEquations` section exists when the model has initial equations (F3: `recv.s = s2_i`, plus an MSL initial assert).

## Implications (evidence, not decisions)
1. Most of the owner-requested authoritative mathematics already exists **natively**: equations, constraints, parameters, units, initial values and alias/sign relations. A product G-eq could be a **thin, lossless normalisation** of native outputs plus provenance tags, rather than a physlab-built parser and renderer.
2. The M-next-1 prototype's `flat.mo` parser and the "View 1/2/3" presentation framing may be unnecessary. Presentation choices are left to the LLM, per the owner.
3. Cost is negligible: one extra call inside the compile-once OMC launch.
