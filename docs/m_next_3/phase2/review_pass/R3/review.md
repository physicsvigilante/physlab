# R3 scientific review

**Overall: accept with corrections.** All four numerical slots answer the assigned Step 3 question at 16 m/s. The checked values below are independent steady-state solutions.

| Slot | Checked value | Disposition |
| --- | ---: | --- |
| s3.a_occupant | 0.9673294043 m/s2 | accept |
| s3.x_body | 0.004745839565 m | accept |
| s3.p_susp | 14.6880613047 W | accept |
| s3.a_rms | 0.6840051814 m/s2 | accept |

The Modelica force directions and parameters match the three-mass problem. At 2 Hz I independently assembled the mass, stiffness and damping matrices from the relative displacements and solved the forced response. The peak acceleration is omega squared times the occupant displacement amplitude. The RMS is the peak divided by sqrt(2). The suspension power uses the wheel-to-body relative velocity and the suspension damping coefficient. The seat damper contributes separately, about 0.166 W. The exact steady dynamic tyre-force amplitude is 267 N against a 4,022 N static load.

Reprocessing the four CSVs reproduced the peak-to-peak, time-mean and RMS estimates. The two-period amplitude window [29, 30] s and eight-period integration window [26, 30] s capture the periodic response. A modal decomposition of the specified rest start bounded the remaining acceleration transient at 26 s by 3.64e-16 m/s2. The budgets were honored, and even the largest relative difference between a reported slot and its analytic value was 3.18e-7. The harmonic-agreement statement in the notes should give 3.17e-7 relative for the body displacement.

For the balance, differentiated mechanical storage equals road work rate minus both damper powers. The model evaluates storage from the states and advances the three power integrals separately. Its residual can detect disagreement between those terms because the model does not impose closure as an equation. The tight DASSL residual reproduced at 2.914e-6 J. I independently reconstructed the power terms from the motion, integrated them off-solver and obtained a residual of 1.064e-6 J with ninth-degree spline quadrature. This supports closure on the reported run. The accumulated GBODE residual was 3.137e-4 J at the same nominal tolerance, so the solver tolerance alone does not justify the balance threshold.

The standalone packet identity check returned BOUND, and the model and recorded analysis-source digests matched. The review checkout's v2 verifier requires a whole-evidence digest absent from the packet's v1 answer. This is a compatibility limitation of native verification with the current checkout. No simulations were needed.
