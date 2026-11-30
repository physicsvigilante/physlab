# I-5 notes: slots s2.dt2_peak_a and s2.t90_a (THIN arm)

Answered: `s2.dt2_peak_a` = 16.45427962 K and `s2.t90_a` = 30.30504809 s. Both are `reproduced`, and `verify_binding` returns [].
The question's other slots were out of scope for this brief, so they were not answered.

## Model (`models/TwoChamber.mo`, Case A defaults: cv1 = 5/2, cv2 = 3/2, Vh = 30 V)
The governing equations are written directly in my model, not taken from `m.math_xml` IDs. Sign convention: x > 0 means the divider moves toward Chamber 2.
- Geometry: V1 = V10 + A x, V2 = V20 - A x, with A = 0.02 m^2 and V10 = V20 = 5 L.
- Gas laws: p V1 = n1 R T1 and p V2 = n2 R T2, with one common pressure p (massless, frictionless divider) and n1 = n2 = p0 V10 / (R T0).
- Heater: Rh = Rref [1 + alphaR (T1 - Tref)] and P_h = Vh^2 / Rh.
- Leaks: Q1 = G1 (T1 - Tamb) and Q2 = G2 (T2 - Tamb).
- Chamber energy equations (the divider is adiabatic, so it carries work but no heat):
  - n1 cv1 R dT1/dt = P_h - Q1 - p A dx/dt
  - n2 cv2 R dT2/dt = -Q2 + p A dx/dt
- The constraint fixes x algebraically from T1 and T2, through V1/V2 = T1/T2. OMC index-reduces this DAE, with T1 and T2 as the states.
- Initial conditions: T1(0) = T2(0) = 300 K, which gives x(0) = 0 and p(0) = p0.
- Hand-derived steady state: with no source in Chamber 2, T2 = Tamb. The steady state then follows from G1 u Rref (1 + alphaR u) = Vh^2, where u = T1 - 300, so u = (-1 + sqrt(1 + 4 alphaR Vh^2 / (G1 Rref))) / (2 alphaR).
  - This gives T1_eq = 443.0951324 K and x_eq = (Vtot T1_eq / (T1_eq + Tamb) - V10) / A = 0.04814159 m.
  - It is used in the model, as the parameter `x_eq` for the t90 event, and is also solved independently in Python with brentq. The two values agree.

## Analysis (`analysis/run_claims.py`, written in NumPy/SciPy only)
- **dt2_peak_a:** the model records T2 - Tamb in a `when der(T2) < 0` event, which the solver locates by root-finding. That event fires at t = 10.69 s.
  - Cross-check: the global sampled maximum, refined by a parabola through the 3 top samples (duplicate event instants removed), agrees within 1e-5 K.
  - The analysis also checks that der(T2) changes sign only once, so the peak is unique and is the global maximum.
- **t90_a:** the model records the time of a `when x >= 0.9 x_eq` event, which fires only the first time x reaches the threshold.
  - Cross-check: linear interpolation of the samples, using the independent brentq x_eq, agrees within 1e-4 s.
  - The analysis also checks that x(200 s) is within 1e-4 relative of x_eq. The observed gap is 8e-6 relative, so the run has reached steady state.
- If any cross-check fails, the analysis raises an error, which makes the claim `inconclusive`.

## Variant settings and why
- `Model.variants(stop=200, intervals=20000, tol=1e-8)`:
  - base: DASSL at tol 1e-8;
  - tol: tol 1e-10;
  - grid: 200007 intervals;
  - method: gbode/ESDIRK4 at tol 1e-10.
- stop = 200 s is about 6.6 × t90. That is long enough for the steady-state check and well past the peak at 10.7 s.
- The output interval of 0.01 s keeps the sample-based cross-checks tight. The claimed values come from events, so they do not depend on the sampling grid.
- The tolerances are tight because the budgets are small: about 3.4e-3 K for the peak and 7.1e-3 s for t90.
- Observed spreads:

  | Slot | tol spread | method spread | grid spread |
  | --- | --- | --- | --- |
  | dt2_peak_a | 2.2e-6 K | 7.4e-8 K | about 1e-13 |
  | t90_a | 3.7e-6 s | 9.7e-8 s | about 1e-13 |

  Every spread is far within its budget.
- Caveat on the grid factor: the grid variant changed DASSL's results only at about 1e-13. It therefore barely varied the solver's steps here. The real numerical checks are the tolerance and method factors.
- Energy balance on the tol run: U = n1 cv1 R T1 + n2 cv2 R T2 against the integral of (P_h - Q1 - Q2), with a residual of 1.3e-4 J against a budget of 1e-3 J. The divider's work cancels between the two chambers because the total volume is fixed.

## Assumptions
- Ideal gases with constant Cv.
- The heater resistor is at T1, and all of its Joule power goes into gas 1.
- The divider is massless and frictionless, and there are no limits on its travel.
- Each chamber is lumped, with uniform T and p.

## Unresolved
Nothing.
