# R7 independent scientific review

**Overall: accept with corrections.**

Both values answer Step 2.1 over the specified eighth cycle at 12 Ω. The model uses the stated source, primary resistance, two initially unenergized coupled windings, and four-diode bridge with a separate secondary reference. Constant electrical properties make the 300 K heat sink implicit for these electrical observables. The tighter DASSL output matches the diode law to 5.42e-9 A.

The snapshots switch at 1.40 and 1.60 s to within the solver's event timing precision. Their differences give **14.40555330874 W** dissipated in the load and **0.4569990331** efficiency from signed source delivery, whose mean is 31.52206518 W. Independent trapezoids of the load and source terminal voltage–current products on the dense grid give 14.40555290552 W and 0.4569990078. The largest variant spreads are 1.07e-5 W and 4.41e-7 against budgets of 2.89e-3 W and 9.24e-5. The tight-tolerance comparison uses DASSL and GBODE. The dense grid holds the base DASSL tolerance. Two early GBODE pre-switch rows show diode-law discrepancies, with consistent companion post-switch rows and no such discrepancy in the answer window.

The balance compares magnetic energy computed from the winding currents against an independent trapezoidal integral of signed source input minus the terminal powers of all dissipative elements. It closes within 4.09e-6 J on the dense grid over 0–2 s, against its 1e-4 J budget. Magnetic energy still rises by about 9.8e-6 J over cycle 8.

Cycle-end accumulator differences from the tight DASSL run give 14.40556466532 W and 0.4570000706 in cycle 10. The last two cycle increments give estimated cycle-8 distances from the periodic limit of 1.18e-5 W and 1.07e-6. Convergence is adequate at the locked budgets. The values should be described as eighth-cycle results because the extrapolated limits round differently at the precision displayed in the notes.

The packet verifier returned BOUND. The supplied model, question and claim function digests also match the evidence.
