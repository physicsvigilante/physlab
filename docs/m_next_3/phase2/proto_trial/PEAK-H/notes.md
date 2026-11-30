# I-5 — Case A transient (HELPERS arm): notes

Slots answered: `s2.dt2_peak_a` = 16.4542796 K and `s2.t90_a` = 30.305049 s. Both are **reproduced** within the locked budgets, and `verify_binding` returns `[]`.

## Files
- `models/TwoChamber.mo`: the native Modelica model. It uses free equations only, with no MSL components.
- `analysis/claims.py`: builds the model, runs the variants, makes the claims, the energy balance and the checks, then writes `evidence.json` and `answer.json`.
- `analysis/explore.py`: the first exploratory run (300 s) used to locate the peak and the settling time. It is not part of the evidence.

## Governing equations (from `models/TwoChamber.mo`)
- Geometry: `V1 = V10 + A*x`, `V2 = V20 - A*x` (x is positive toward Chamber 2).
- Ideal gas with a common pressure (massless, frictionless divider): `p*V1 = n1*R*T1` and `p*V2 = n2*R*T2`, with `n1 = n2 = p0*V10/(R*T0)`.
- Heater: `Rh = Rref*(1 + alphaR*(T1 - Tref))` and `Ph = Vh^2/Rh`.
- Leaks: `Q1 = G1*(T1 - Tamb)` and `Q2 = G2*(T2 - Tamb)`.
- Divider work: `W = p*A*der(x)`. This is the work rate of gas 1 on the divider. The divider is insulated and massless, so the same W is delivered to gas 2.
- Chamber 1 energy: `n1*cv1*R*der(T1) = Ph - Q1 - W`, with Case A `cv1 = 5/2`.
- Chamber 2 energy: `n2*cv2*R*der(T2) = -Q2 + W`, with Case A `cv2 = 3/2`.
- Initial conditions: `T1(0) = T2(0) = 300 K` (fixed). Then x(0) = 0 and p(0) = 100 kPa follow from the algebraic equations.

OMC performs the index reduction: x and p are algebraic in T1 and T2, and der(x) appears in the energy equations. The build has no diagnostics now that start values are given for x, p, V1 and V2. An earlier build without them gave only a warning about a zero start for a nonlinear iteration variable.

## x_eq used for t90 (hand derivation, kept separate from the model)
At steady state all derivatives are zero, so W = 0. Then `Q2 = 0`, which gives T2 = Tamb, and `Ph(T1) = Q1(T1)`. With d = T1 − 300:

    G1*Rref*alphaR*d^2 + G1*Rref*d − Vh^2 = 0

This gives T1,eq = 443.0951 K. Equal moles and equal pressure give V1/V2 = T1/T2, so:

    x_eq = ((V10+V20)*T1/(T1+Tamb) − V10)/A = 0.0481415926 m

Model check: a 400 s run ends at x = 0.0481415928 m and T1 = 443.09513 K. The difference of 2.4e-10 m changes t90 by about 7e-7 s.

## Claim settings and why
`Model.variants(stop=80 s, intervals=8000, tol=1e-8)`:
- base: dassl at 1e-8.
- tol: dassl at 1e-10 (the reported run).
- grid: 80007 intervals.
- method: gbode/esdirk4 at 1e-10.

Choices:
- 80 s covers the T2 peak (about 10.7 s) and t90 (about 30.3 s) with a wide margin. Ending the run before steady state is harmless for these quantities, because x_eq is analytic.
- The output spacing of 0.01 s is far finer than both features. The T2 hump rises over about 10 s and decays with a time constant of about 18 s.

Analysis functions:
- Peak: `helpers.peak` on `dT2`, an interior maximum refined by a parabola.
- t90: `helpers.crossing` of x at 0.9·x_eq, with linear interpolation.

Observed spread:

| Slot | tol | grid | method | Budget |
| --- | --- | --- | --- | --- |
| `s2.dt2_peak_a` | 2.2e-6 K | 4.8e-10 K | 7.4e-8 K | 3.4e-3 K |
| `s2.t90_a` | 5.3e-6 s | 8.2e-7 s | 1.2e-7 s | 7.1e-3 s |

Resolution argument (spread is not an error bound):
- The peak is a smooth, broad maximum and is not at the window edge. At a spacing of 0.01 s the discretisation error of the parabola refinement is negligible, as the grid spread of 5e-10 K confirms.
- The interpolation error of the linear crossing is at most about dt²·|x''|/(8·x'), roughly 1e-6 s, where x'(t90) = 2.9e-4 m/s.

Energy balance on the tol run: U(t) − U(0) − ∫(Ph − Q1 − Q2)dt reaches 1.3e-4 J, against a budget of 1e-3 J, so it is closed.

## Assumptions and idealisations
- Ideal gases with constant Cv, and no divider mass or friction.
- Each chamber is lumped, with a uniform T and a common p.
- The heater resistor is at T1 and stores no heat.
- The conductances are constant.
- Tref = Tamb = T0 = 300 K.

## Unresolved
Nothing for these two slots. The other slots in the question were outside this brief and were not answered.
