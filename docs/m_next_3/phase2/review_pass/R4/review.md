# R4 scientific review

**Overall disposition: reject.** Three slots satisfy their locked budgets. The bound suspension power measures startup.

| Slot | Disposition | Independently checked value | Absolute error | Locked budget at bound value |
| --- | --- | ---: | ---: | ---: |
| `s3.a_occupant` | accept | 0.9673294043 m/s² | 1.00e−7 m/s² | 1.94e−4 m/s² |
| `s3.x_body` | accept | 0.004745839565 m | 1.51e−9 m | 9.50e−7 m |
| `s3.p_susp` | reject | 14.68806130 W | 1.09532 W | 2.72e−3 W |
| `s3.a_rms` | accept | 0.6840051814 m/s² | 1.28e−11 m/s² | 1.38e−4 m/s² |

The model uses the correct 16 m/s operating point, masses, coupling forces and signs. Solving the three-mass steady-state system at 2 Hz confirms the displacement and acceleration amplitudes and gives the RMS as the acceleration amplitude divided by √2. The slowest free-mode decay rate is 1.32664 s⁻¹. Fits to the last two periods and time-weighted RMS over [26, 30] s agree across all four runs well within budget. The steady dynamic tyre force amplitude is 267 N against a static load of 4,022 N.

The model's suspension dissipation is correctly (1200(v_w-v_b)^2) and excludes seat heat. The bound analysis averages [0, 0.5] s from rest, yielding 13.59274040 W on the tol run. Averaging [26, 30] s yields 14.68806129 W, also recovered from the suspension energy accumulator. Applying that late window across all four CSVs gives 14.68805363–14.68806206 W. The bound reproduction status applies to the early-window statistic. The notes' power value and agreement with the accumulator apply to the late window. The standalone identity check reports BOUND, and the whole evidence digest matches. The power analysis excerpt in the evidence contains only an import line.

The mechanical energy balance is meaningful because it compares energy reconstructed from the simulated displacements and velocities with independently integrated road work and damper dissipation. It checks an invariant of the simulated equations. The tol residual peaks at 2.914e−6 J over 446.31 J of road work, which meets the disclosed revised 1e−5 J criterion for that run. Direct quadrature of the power residual gives about 9.83e−3 J on the 5 ms grid and 9.85e−5 J on the denser grid, consistent with the stated quadrature error. The delivered evidence has no balance record, although the tol CSV supports the notes' residual. No new simulations were needed.

