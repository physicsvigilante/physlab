# R2 scientific review

**Overall** — accept with corrections. All four numerical values answer their requested quantities. The suspension-power agreement in the notes needs a precision correction.

| Slot | Independent value | Disposition |
| --- | ---: | --- |
| Occupant acceleration amplitude | 0.967329404272 m/s² | accept |
| Body displacement amplitude | 0.00474583956513 m | accept |
| Suspension damper mean power | 14.6880613047 W | accept_with_scope_correction |
| Occupant acceleration RMS | 0.684005181402 m/s² | accept |

The Modelica force signs and mass equations match the three-mass setup. The archived init files confirm the parameters, including 16 m/s and the 300 kg body mass. At 2 Hz the independently calculated dynamic tyre force amplitude is 267 N against a 4,022 N static load. The slowest time constant of 0.754 s leaves about 40 time constants before the analysis window.

I solved the frequency-response equations and reproduced the harmonic fits on all four CSVs. I also recomputed extrema, mean squared acceleration, and mean suspension power over 30–40 s using spline interpolation and integration. A harmonic fit estimates the continuous response even when the fine grid misses a window endpoint. The suspension power comes from the wheel–body relative velocity and excludes the seat damper. The largest variant spread uses 0.27% of its locked budget. The power comparison in notes.md:41 differs by 1.19e-9 relative (1.74e-8 W), against a locked budget of 2.94e-3 W.

The energy check compares independently integrated road input with mechanical storage change and accumulated dissipation in both dampers. It uses a recomputed tyre force and road velocity at the moving boundary. I reproduced the fine-grid maximum residual of 1.01e-4 J. Recomputing storage and integrating both damper powers from the sampled velocities gives a maximum residual of 1.32e-5 J using Simpson quadrature. The coarse-grid trapezoidal residual falls from 8.80e-3 J to 3.66e-4 J with Simpson quadrature on the same base trajectory, supporting the quadrature explanation.

The packet identity check returned BOUND and the Modelica source hash matched. The archived answer uses the earlier binding format and mapped run paths, so this verification is specific to the archived packet. No new simulations were needed.
