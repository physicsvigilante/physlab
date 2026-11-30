# R1 scientific review

**Overall** `accept_with_corrections`

| Slot | Disposition | Checked value |
| --- | --- | ---: |
| `s2.p_load_base` | `accept` | 14.4055532251 W |
| `s2.eta_base` | `accept_with_scope_correction` | 0.456999034508 |

The baseline model has the specified isolated four-diode bridge, transformer, 12 Ω load, and zero initial winding currents. The exported winding and diode data satisfy the specified constitutive laws, and the secondary reference carries zero current. An implicit isothermal heat sink is electrically equivalent here because the specified device characteristics are temperature-independent.

The two accumulators integrate load dissipation and signed source delivery over 1.40–1.60 s. The reported run gives mean source delivery of 31.5220649 W. Independently integrating the dense-grid terminal data gave 14.40555337 W and 0.4569990421. All four variant results are within the locked budgets. The packet verifier returned `BOUND`, and the supplied question, model, and claim functions matched their evidence hashes.

The whole-circuit balance adds magnetic energy from the winding currents to the accumulated resistor and diode dissipation and subtracts accumulated source delivery. Its 1.09e-7 J maximum residual checks electrical energy accounting. An independent trapezoidal integration of the dense-grid terminal powers and a magnetic-energy calculation from the currents gave a maximum residual of 2.81e-6 J. Cycle 8 gains about 9.76e-6 J of magnetic energy, small compared with the 6.3044 J supplied.

From cycle 7 to cycle 8, load power changes by 3.82e-6 relative and efficiency by 1.09e-5 relative. The 4e-6 figure applies to the mean load power. The efficiency drift of 4.99e-6 in absolute units is within budget. The averages and the small winding-current drift support using the requested eighth cycle. The late current decay gives an effective time of about 0.116 s in the coupled circuit. The separately implemented Radau calculation corroborates the outputs for the same circuit equations.
