# I-3 notes (thin arm): slots s2.p_load_base, s2.eta_base

## Results
| slot | value | status | largest observed spread (factor) | budget |
|---|---|---|---|---|
| s2.p_load_base | 14.405553225 W | reproduced | 8.3e-6 W (method) | 2.89e-3 W |
| s2.eta_base | 0.4569990345 | reproduced | 6.8e-8 (tol) | 9.24e-5 |

Cycle-8 mean source power P_src = 31.52206 W. `verify_binding` returns `[]`.

## Model (models/BridgeRect.mo)
This is a native Modelica model built from MSL 4.1.0 components. The governing equations come from the component sources (read under `.physlab_tmp/omc_env/.../MSL-4.1.0`):
- **Source:** `Sources.SineVoltage`: v_src = 36 sin(2π·5·t). The supplied power is P_src = −src.v·src.i, where src.i is the current entering the source's + pin. It is positive when the source delivers energy.
- **Primary loop (KVL):** v_src = R_pri·i1 + v1, with R_pri = 4 Ω and alpha = 0.
- **Transformer:** `Basic.Transformer`: v1 = L1·di1/dt + M·di2/dt and v2 = M·di1/dt + L2·di2/dt. MSL implements the second equation as v2 = v1 − dv, with dv = (L1−M)·di1/dt + (M−L2)·di2/dt, which is algebraically identical. i1 and i2 enter the dotted terminals p1 and p2. The initial conditions are i1(0) = i2(0) = 0, both fixed. There is no core loss and no saturation.
- **Diodes:** `Ideal.IdealDiode`: v = s·(off ? 1 : Ron) + Vknee, i = s·(off ? Goff : 1) + Goff·Vknee, with off = s < 0. Eliminating s gives exactly the question's characteristic: i = Goff·v for v < Vknee, and i = Goff·Vknee + (v−Vknee)/Ron otherwise. Parameters: Ron = 0.2 Ω, Goff = 1e-5 S, Vknee = 0.7 V.
- **Bridge topology:** D1 runs a→p, D2 b→p, D3 n→a and D4 n→b. The load R_load = 12 Ω sits between p (+) and n (−). Node a is xfmr.p2 and node b is xfmr.n2.
- **Galvanic isolation:** the primary and the secondary are coupled only magnetically. Each side has its own `Ground`. The secondary ground at node b is only a potential reference. Because the transformer's port currents balance on each side (p2.i + n2.i = 0), that ground carries zero current, and the choice of reference does not affect any current or power.
- **Thermal:** every resistor has alpha = 0 and T = T_ref = 300 K, so the 300 K isothermal reservoir has no electrical effect. Heat rejection to it equals the Joule dissipation. No thermal states are needed for these two slots.
- **Analysis variables (declared in the model):**
  - Window accumulators: der(Wload) = P_load and der(Wsrc) = P_src for t in [1.40, 1.60), and 0 otherwise. The window edges are time events.
  - The run stops exactly at t = 1.60.
  - The answers are P̄_load = Wload(1.6)/0.2 and η = Wload(1.6)/Wsrc(1.6).
  - Because the quadrature is the solver's own, the values do not depend on output-grid interpolation.

## Settings and justification
- The runs use `m.variants(stop=1.6, intervals=3200, tol=1e-8)`:
  - base: DASSL at 1e-8;
  - tol: DASSL at 1e-10, which is the reported value;
  - grid: 32007 output intervals;
  - method: gbode/ESDIRK4 at 1e-10.
- Why these settings:
  - A tight tolerance is needed because each diode commutation is a state event, and the 1e-5 S off-branch makes the network stiff.
  - Output every 0.5 ms keeps the solver's output-coupled steps fine relative to the 200 ms cycle.
  - All four runs completed. The largest spread is far inside both locked budgets.

## Independent checks
- **Energy balance (`energy_whole_circuit`, tol run):** E_mag + E_load + E_pri + E_diodes − E_src is constant to 1.1e-7 J over [0, 1.6] s, against a budget of 1e-5 J. Here E_mag = ½L1·i1² + M·i1·i2 + ½L2·i2².
- **Hand-written SciPy integration (analysis/crosscheck_scipy.py; not part of the binding):**
  - The bridge node voltages are solved by exact Newton on the PWL diode network, and the ODE is integrated with Radau using an analytic Jacobian.
  - At rtol 1e-11 it gives P̄_load = 14.40555335 W and η = 0.45699903533.
  - These differ from the reported values by 1.2e-7 W and 8e-10, which rules out a shared modelling or quadrature weakness common to all OMC runs.
  - Output is in analysis/crosscheck_scipy_out.txt.
- **Cycle-to-cycle convergence (tol run):**
  - Cycle 7, t in [1.2, 1.4]: P̄_load = 14.405498 W and η = 0.456994.
  - The cycle-8 values differ by 5.5e-5 W (3.8e-6 relative) and 5.0e-6.
  - The 8th cycle is therefore periodic to better than 4e-6 relative. The slots are defined on the 8th cycle, and that is what is reported.
  - The residual drift comes from the slow decay of the initial transient, which has a primary-side L/R time constant.

## Assumptions and idealisations
- All parameters are taken exactly as stated.
- The transformer is linear and has no winding resistance on the secondary, since none is given.
- The diodes are ideal piecewise-linear with no capacitance.
- The source is ideal.
- "Power supplied by the primary AC source" means the instantaneous v_src·i1, averaged over the cycle. That average includes the power lost in R_pri, the diodes and the load. The net magnetic storage over a cycle is approximately 0.

## Unresolved
- Nothing for these two slots.
- The s2.p_load_max, s2.r_load_opt and s3.* slots were out of scope for this brief and were not answered.

## Runs used
- There was 1 model build. Its bundle was reused by the second script, because the source was unchanged.
- There were 5 OpenModelica runs: 1 exploratory run and the 4 variants.
- The SciPy cross-check ran 3 times (rtol 1e-7, 1e-9 and 1e-11). Earlier attempts had a Jacobian bug: J[1,0] was missing. They timed out and were discarded.
