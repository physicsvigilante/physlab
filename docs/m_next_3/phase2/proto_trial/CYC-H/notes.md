# I-3 notes (HELPERS arm): slots s2.p_load_base and s2.eta_base only

## Results
| slot | value | status | dominant spread |
| --- | --- | --- | --- |
| s2.p_load_base | 14.40555 W (14.405553308739544) | reproduced | tol, 1.07e-5 W (budget 2.89e-3 W) |
| s2.eta_base | 0.456999 (0.4569990331146033) | reproduced | tol, 4.4e-7 (budget 9.24e-5) |

The other slots (s2.p_load_max, s2.r_load_opt, s3.*) were out of scope for this brief and are not answered.

## Model (`models/BridgeRig.mo`, MSL 4.1.0 components, flat DAE in the build's `_dae_flat.xml`)
- Primary: `SineVoltage` src (36 V, 5 Hz, phase 0, offset 0; eq 5) in series with `Resistor` rPri (4 Ohm, alpha = 0) into
  transformer port 1; primary has its own `Ground` gndPri.
- Transformer: MSL `Basic.Transformer` (L1 = 0.4 H, L2 = 0.25 H, M = 0.28 H), port currents i1, i2 entering p1, p2:
  `v1 = L1 di1/dt + M di2/dt` (eq 9); `v2 = v1 - dv`, `dv = (L1-M) di1/dt + (M-L2) di2/dt` (eqs 10-11), i.e.
  `v2 = M di1/dt + L2 di2/dt`. Initial state i1(0) = i2(0) = 0 (fixed = true). Linear, no core loss or saturation.
- Galvanic isolation: each port conserves its own current (p1.i + n1.i = 0, p2.i + n2.i = 0); the secondary has a separate
  reference `Ground` gndSec at DC-. The only coupling is magnetic (M). Check: gndSec current is exactly 0 in the output.
- Bridge: a = xfmr.p2, b = xfmr.n2; d1: a -> DC+, d2: b -> DC+, d3: DC- -> a, d4: DC- -> b; load rLoad (12 Ohm) DC+ -> DC-.
- Diodes: MSL `Ideal.IdealDiode` (Ron = 0.2, Goff = 1e-5, Vknee = 0.7), parametric form (eqs 13-15):
  `off = s < 0; v = s*(off ? 1 : Ron) + Vknee; i = s*(off ? Goff : 1) + Goff*Vknee`. Eliminating s gives exactly the
  question's characteristic (i = Goff v for v < Vknee; Goff Vknee + (v - Vknee)/Ron otherwise). Checked on the output:
  max |i - i_PWL(v)| = 5.4e-9 A over all four diodes.
- Powers (declared in the model): P_src = -src.v*src.i (power delivered by the source; MSL current enters src.p),
  P_pri = rPri.v*rPri.i, P_load = rLoad.v*rLoad.i, P_diodes = sum dk.v*dk.i, W_mag = L1 i1^2/2 + M i1 i2 + L2 i2^2/2.
  Accumulators der(E_x) = P_x, E_x(0) = 0. Isothermal 300 K ambient and alpha = 0 mean no thermal state is needed
  (all Joule heat leaves; resistances constant), so no heat ports are modelled.

## Analysis (`analysis/step2_base.py`)
- Window = 8th cycle [1.40, 1.60] s, as the question defines it. Energies are captured event-exactly by
  `when time >= t0/t1` snapshots, so the window statistic does not depend on the output grid:
  P_load_bar = (E_load(t1) - E_load(t0))/0.2 s; eta = dE_load/dE_src over the same window (ratio of cycle means).
- Variant settings: stop = 2.0 s (10 cycles, to screen convergence), 4000 output intervals (0.5 ms), base tol 1e-8 (DASSL);
  tol variant 1e-10; grid variant 40007 intervals; method variant gbode at 1e-10. A probe at tol 1e-6 had a
  ~1e-5 cycle-to-cycle noise floor and an energy-balance residual 3.5e-4 J, so 1e-8 was chosen as the base; 1e-10 (DASSL,
  IDA, 40007-interval grid) all agree with the reported value to <= 3e-8 W.
- Independent route: the helper's time-weighted trapezoid mean of the P_load samples on the tol run gives 14.4055507 W
  and eta 0.4569998 (differences 2.6e-6 W, 7e-7 from the event-exact values; within budget).
- Energy balance (grid run, 0-2 s): W_mag(t) - W_mag(0) - integral(P_src - P_pri - P_diodes - P_load) dt, max residual
  4.1e-6 J (budget set 1e-4 J vs ~6.3 J source energy per cycle): closed.
- Cycle convergence (h.cycles on P_load, cycles 1-10): drifts 1.08, 0.29, 0.055, 9.8e-3, 1.7e-3, 3.1e-4, 5.5e-5, 9.8e-6,
  1.7e-6 W; contraction rho ~ 0.177 per cycle (consistent with the ~0.1 s L/R decay of the primary DC transient,
  e^-2 = 0.135 per period, slowed by the coupled secondary), tail estimate 3.7e-7 W. The 8th-cycle mean differs from the
  10th by 1.15e-5 W (estimated distance of the 8th cycle from the true periodic state ~1.2e-5 W; for eta ~ 3e-7), far
  inside both budgets, so the 8th-cycle value is also the periodic-steady-state value to the reported precision.

## Assumptions / idealisations
- Ideal source (no internal impedance); diode Goff path and the PWL law as stated; diodes with no capacitance.
- "Power supplied by the source" = instantaneous v*i of the source, cycle-averaged (includes the reactive exchange, which
  averages out over the full cycle up to the tiny remaining transient).

## Unresolved
- Nothing for these two slots.
