# I-8 Step 3 (thin arm): notes

Slots answered: `s3.a_occupant`, `s3.x_body`, `s3.p_susp`, `s3.a_rms`. All four claims are `reproduced`, and `verify_binding` returns `[]`.

## Model (`models/QuarterCarSeat.mo`)
This is a 3-DOF linear chain, road → tyre → wheel → suspension → body → seat cushion → occupant. All displacements are measured upward from static equilibrium.
- Force laws:
  - tyre `Ft = kt (y − xw)`, no tyre damping;
  - suspension `Fs = ks (xw − xb) + cs (vw − vb)`;
  - seat `Fc = kc (xb − xo) + cc (vb − vo)`.
- Equations of motion:
  - `mw xw'' = Ft − Fs`;
  - `mb xb'' = Fs − Fc`;
  - `mo xo'' = Fc`.
- Road input: `y = Y0 sin(ω t)`, with `ω = 2π v/λ = 4π rad/s` (period 0.5 s) at v = 16 m/s.
- Damper power: `P_susp = cs (vw − vb)²`, which is what the slot asks for. `P_seat` is computed separately and excluded from the slot.
- Values: mw = 40, mb = 300, mo = 70 kg; kt = 180, ks = 18, kc = 45 kN/m; cs = 1200, cc = 1000 N·s/m; Y0 = 10 mm; λ = 8 m.
- Equations come straight from the model source. OMC built it with no warnings (`m.diagnostics == []`).

## Assumptions and idealisations
- **Gravity.** The system is linear, so gravity only shifts the static position (as the question states) and is omitted from the dynamics.
- **Contact.** The tyre is taken to stay in contact as stated. At 16 m/s the dynamic tyre force amplitude is far below the static load, though I did not record this as a claim.
- **Start-up.** The model starts from rest at equilibrium. The start-up transient decays at the slowest mode rate τ = 0.754 s (eigenvalues −1.327 ± 6.527j, from `analysis/analytic_check.py`). The analysis window [30 s, 40 s] starts after about 40τ, so the leftover transient is about e⁻⁴⁰ relative.
- **Damper heat.** The heat goes to air at 20 °C. It does not affect the mechanics and is not modelled thermally.

## Analysis (`analysis/step3.py`)
- **Amplitudes.** The steady state of a linear system under sinusoidal forcing is a pure sinusoid at ω. Half the peak-to-peak value is therefore the amplitude of a least-squares fit `c0 + a cos ωt + b sin ωt` over 20 whole periods. Fitting avoids missing the peak between samples. Each function asserts that the fit residual is below 1e-5 of the amplitude, which checks that the motion is periodic.
- **p_susp.** In steady state the damper power is a constant plus a 2ω harmonic. The whole-period mean is the constant term of the fit `c0 + a cos 2ωt + b sin 2ωt`.
- **a_rms.** Computed as `sqrt(c0² + amp²/2)` from the occupant-acceleration fit, i.e. the RMS over whole periods.

## Variant settings
- **Base run:** `Model.variants(stop=40, intervals=8000, tol=1e-8)`. This gives a 0.005 s output step, or 100 samples per period. DASSL is coupled to the output points, so this also caps its step.
- **Variants:** tol 1e-10; grid 80007 intervals (incommensurate with the period); method gbode at 1e-10.
- **Observed spreads** (largest factor for each):
  - a_occupant 1.3e-7 against a budget of 1.9e-4;
  - x_body 7.7e-10 against 9.5e-7;
  - p_susp 7.9e-6 against 2.9e-3;
  - a_rms 9.1e-8 against 1.4e-4.

## Independent checks
- **Frequency response.** `analysis/analytic_check.py` solves `(K − ω²M + iωC) X = F` directly and gives a_occ = 0.96732940427, x_body = 0.00474583957, P_susp = 14.6880613047, a_rms = 0.68400518140. These agree with the simulated claims to about 1e-10 relative.
- **Energy balance.** The balance is road work in = stored energy (kinetic + elastic) + heat in both dampers. On the grid run it closes to 1.0e-4 J over 40 s, against a budget of 1e-3 J.
- **Why the grid run.** A first attempt on the 0.005 s grid gave 8.8e-3 J. That residual came from trapezoidal quadrature of the recomputed road power at 100 samples per period. It is not a model error, and the 10x finer grid run removes it.

## Unresolved
Nothing. The extra slot `s3.a_rms` follows the same Step 3 setup and the same steady-state window.
