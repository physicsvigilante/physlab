# R8 scientific review

**Overall: accept with corrections.** The Case A model uses the specified 30 V heater, equal pressures, initial temperatures and heat capacities. Work leaves Chamber 1 and enters Chamber 2 with equal magnitude.

| Slot | Disposition | Checked value | Locked budget |
| --- | --- | ---: | ---: |
| s2.dt2_peak_a | accept_with_scope_correction | 16.454279623 K | 0.003390856 K |
| s2.t90_a | accept | 30.305048093 s | 0.007061010 s |

The tight DASSL run places the peak at 10.691167560 s. Using regular output samples with event rows excluded, local quadratic peak fits and interpolated first crossings agree with the events within 5.0e-10 K and 8.4e-7 s across all four runs. The maximum slot spreads across variants are 2.23e-6 K and 3.74e-6 s. Solving the steady heater–leak balance gives T1_eq = 443.095132369 K, x_eq = 0.04814159256 m and a displacement threshold of 0.04332743330 m. At 200 s the relative displacement gap is 7.97e-6 in the tight run.

The derivative check in the analysis counts sign changes in finite saved data. The all-time maximum follows from the equations. Define F as heater power minus the Chamber 1 leak, q = G2(T2 − 300), C_i = n_i Cv_i, a = nR T2/(T1 + T2), and b = nR T1/(T1 + T2). Then divider power is a dT1/dt − b dT2/dt. The vector field points inward on the boundaries of 300 ≤ T2 ≤ T1 ≤ T1_eq. In this region dT2/dt has numerator N = aF − (C1 + a)q and positive denominator C1 C2 + C1 b + C2 a. At an interior stationary point of T2, dT1/dt = q/a > 0 and F − q = C1 q/a > 0. Hence dN/dt = [(F − q)∂a/∂T1 + aF′] dT1/dt < 0. Every stationary point there is a strict maximum. Together with the observed turnover, this establishes the unique global peak. Divider power is positive away from equilibrium in this region, ensuring a unique displacement crossing.

The total energy balance integrates heater input minus the two ambient leaks and gives a maximum residual of 1.287e-4 J on the tight run, within 1e-3 J. Reconstructing internal work separately from pressure and measured volume increments gives maximum chamber residuals of 1.227e-4 J and 7.864e-6 J. The packet binding, model hash and bound function sources matched. Two independent data-analysis scripts and the supplied verifier were run. No new simulation was needed.
