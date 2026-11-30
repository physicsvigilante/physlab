# Human spot-check aid: R3a benchmarks E3 and E4 (C-09)

- **For:** the owner, as the independent human checker (owner decision after Gate B).
- **Why these two.** Gate B used a same-model review under waiver B-8. That leaves one risk no agent check can close: **a common-mode error in `SPEC.md` itself.** If the specified physics is wrong, Neon's oracle and Opus's blind implementation would agree on the wrong answer. E3 (four domains with phase change) and E4 (diode conduction with mutual inductance) are the cases where that is most plausible.
- **What you need:**
  - `benchmarks/r3a/oracles/SPEC.md`: the E3 and E4 sections;
  - Neon's oracle values, `benchmarks/r3a/oracles/values/E3_SlidingRodPCM.json` and `E4_TransformerRectifier.json` (`t`, `series`);
  - a calculator or spreadsheet.

  **No physlab, OMC or `generate.py` is needed.**
- **Optional helper:** `scripts/spotcheck_e3_e4.py` (standard library only; it reads only the values files) prints every number used below. **Opus wrote it, so it is a convenience, not independent evidence.** Every check is stated so that you can do it by hand.
- **Approach:** the checks run in two layers. Part A asks whether the specified physics is what it claims to be; that is the common-mode question. Part B asks whether the oracle numbers obey first-principles identities and hand estimates.

## E3: sliding rod on inclined rails, R(T) and phase-change body

### A. Physics intent (judgment; read `SPEC.md` §E3)
| # | Question | What to expect if the specification is right |
| --- | --- | --- |
| A1 | **Driving force.** Is it the downslope gravity component, `F = m g sin θ`? | 2.0 kg × 9.8 m/s² × sin 30° = **9.8 N**. `sin_theta = 0.5` is exact. |
| A2 | **Motional EMF and Lenz's law.** Does the EMF `B·L·v` drive a current whose force **opposes** the motion? | `k = B·L = 1.5 N/A`; EMF `= k v`; braking force `= −k i`. **`f_elec` must be ≤ 0 while the rod moves down** (`v > 0`). |
| A3 | **Temperature-dependent resistance.** Is the linear R(T) plausible? | `R = 0.5 Ω × (1 + 0.004·(T − 300))`; α = 0.004 /K is copper-like. |
| A4 | **Heat path.** Is it adiabatic? | All Joule heat `i²R` goes into the PCM, and there is no ambient loss. That is a stated modelling assumption, not an error. |
| A5 | **Enthalpy reference.** Is it consistent? | H = 0 is pure solid at T_m = 303 K. Starting at 293 K gives H₀ = −m c_s ΔT = −0.002 × 2000 × 10 = **−40 J**, as specified. The latent heat is m L = **160 J**. |
| A6 | **Stated storyline.** Accelerate, heat the solid, melt on a plateau near terminal speed, then speed up again as R rises in the liquid. | This follows from `m dv/dt = F − k² v / R(T)`: the terminal speed is `v* = F R / k²`, and it grows with R. |

### B. Checks against the oracle values (E3)
**Exact identities.** These must hold at every oracle time, to rounding:
1. **Energy.** `H − H₀ = F·s − ½ m v²`. Gravity work equals kinetic energy plus heat, because nothing else stores or loses energy.
2. **Force.** `f_elec = −k · i_res`.
3. **Ohm's law on the EMF loop.** `i_res = k · v_rod / R_actual`.
4. **R(T).** `R_actual = 0.5 (1 + 0.004 (T_pcm − 300))`.
5. **T(H).** `T = 303 + H/4` for H < 0; `303` for 0 ≤ H ≤ 160; `303 + (H − 160)/5` above that. Also `f_liq = H/160` on the plateau.

**Hand estimates.** These are approximate; the tolerance is in brackets.
- **Time constant.** `τ = m R / k² ≈ 2 × 0.5 / 2.25 ≈ 0.44 s`, so the speed settles within about 2 s.
- **Melting starts** when `F s − v² = 40 J`. With `v ≈ v*(T ≈ 300 K) ≈ 2.11–2.18 m/s`, **t₁ ≈ 2.6 s** [±0.3 s].
- **Plateau speed.** `v* = 9.8 × 0.506 / 2.25 =` **2.2039 m/s**. The speed approaches this from below during the melt.
- **Melting ends** when `F s − v² = 200 J`, which is 160 J later at about 21.6 W (`F v*`). That is about 7.4 s later, so **t₂ ≈ 10.0 s** [±0.4 s].
- **At 15 s.** The liquid heats at about `F v / (m c_l) ≈ 4.4 K/s` for about 5 s, giving **T ≈ 320–326 K**. Then `v ≈ F R(T)/k² ≈` **2.35–2.40 m/s**.

**Helper output (for comparison only).**
| Check | Result |
| --- | --- |
| Identity residuals 1–5 | ≤ 8e-13 |
| Signs (`f_elec ≤ 0`, `i ≥ 0`) | true |
| t₁, t₂ | 2.561 s, 9.980 s |
| Plateau speed | 2.178 to 2.2039 m/s |
| Final T, v | 325.31 K, 2.3788 m/s |

All of these agree with the hand estimates above.

## E4: mutual-inductance transformer and half-wave diode rectifier

### A. Physics intent (read `SPEC.md` §E4)
| # | Question | What to expect if the specification is right |
| --- | --- | --- |
| A1 | **Coupling.** Is it physical? | `k = M / √(L1 L2) = 0.16 / 0.2 =` **0.8**, which is < 1, so it is realizable. The turns ratio is about `√(L2/L1) = 0.5` (step-down). *Qualification (owner spot-check, 2026-11-30):* that is the turns ratio of an ideal equivalent. With imperfect coupling the open-circuit **voltage transfer ratio** is `M/L1 = k√(L2/L1) = 0.4`, which is not the same thing. |
| A2 | **Dot convention.** | With both currents into the `p` pins, `v1 = L1 i1' + M i2'` and `v2 = M i1' + L2 i2'` (MSL `Transformer`). |
| A3 | **Half-wave rectification.** | The diode runs `xf.p2 → diode → r_load → gnd2`, so the load current flows only one way, `i_load ≥ 0` apart from leakage. Reverse leakage is at most about `Goff × |v| ≈ 1e-5 × 10 = 1e-4 A`. |
| A4 | **Isolation and grounding.** | The secondary has its own ground (`gnd2`), with no galvanic link to the primary, so each island is referenced once. |
| A5 | **Start from rest** (`i1 = i2 = 0`). | Both currents start at zero. The primary, on its own an RL circuit with `τ = L1 / R_pri = 0.2 s`, carries a decaying offset over the 3 cycles, so the early peaks are larger than the steady peaks. |

### B. Checks against the oracle values (E4)
**Exact identities.** These must hold at every oracle time:
1. **KCL in the series secondary loop.** `i_sec = −i_load`.
2. **Load Ohm's law.** `v_load = 10 · i_load`.
3. **Load Joule power.** `P_load = 10 · i_load²`.
4. **Diode loss.** `P_diode ≥ 0` at all times. A diode never generates power.
5. **Energy balance over 0–0.6 s.** `∫ 24 sin(2π·5 t) · i_pri dt = ∫ (2 i_pri² + P_diode + P_load) dt + E_mag(0.6)`, where `E_mag = ½ L1 i1² + M i1 i2 + ½ L2 i2²` and `E_mag(0) = 0`. This uses only oracle series. A trapezoid sum on the oracle grid should close to about 1e-4 relative or better.

**Hand estimates.**
- **Primary current, secondary open.** `ω = 31.42 rad/s`, `ωL1 = 12.57 Ω`, `|Z| = 12.72 Ω`. The steady amplitude is **1.886 A**. Adding the start-up offset (decaying with τ ≈ 0.2 s), expect **peak |i_pri| ≈ 1.9–3.4 A**.
- **Load current bound.** The open-circuit secondary peak is `ω M · 1.886 ≈` **9.48 V**. That bounds **peak i_load < (9.48 − 0.7)/10.1 ≈ 0.87 A**. *Qualification (owner spot-check, 2026-11-30):* this is an **approximate** upper estimate, not a strict bound. It uses the steady primary amplitude, and the start-up transient can exceed that. Leakage reactance (`ω L2 (1 − k²) ≈ 1.13 Ω`) and primary loading make the real value lower, so expect **about 0.6–0.87 A**.
- **Conduction windows.**
  - **Mechanism:** the diode conducts while `v2 ≈ M di1/dt` exceeds Vknee. `di1/dt` is positive at the start of each cycle, so a window opens near `t ≈ 0, 0.2, 0.4, 0.6 s` and lasts about half a cycle.
  - **Expected count:** **3 full windows, plus a 4th starting just before 0.6 s.**
  - **Correction:** this corrects the "3 windows" in my first draft. The helper found 4, and the reasoning above explains why.

**Helper output (for comparison only).**
| Check | Result |
| --- | --- |
| Identities 1–3 | exact (0 residual) |
| Minimum `P_diode` | 0 |
| Minimum `i_load` | −1.0e-4 A (leakage) |
| Energy balance (5) | 4.5554 J against 4.5555 J, a relative gap of 2.0e-5 |
| Windows | 4 |
| Peak `i_load` | 0.8286 A |
| Peak \|`i_pri`\| | 3.031 A |

## What this spot-check can and cannot establish
- **It can establish:**
  - that the specified physics matches the stated scenarios (Part A);
  - that the oracle trajectories obey energy, force and constitutive identities exactly;
  - that they land where independent hand estimates predict, at times, speeds, temperatures and peaks.
- **It cannot establish** point-by-point numerical accuracy of the oracle beyond those identities. That accuracy rests on Neon's method (`values/*.json` `method`: Radau at rtol 1e-12, cross-checked with DOP853 and BDF) and on the blind agreement with physlab, which is at most 0.06% of tolerance on E3 and E4.

## Record (to fill in)
| Case | Part A (intent) | Part B (identities) | Part B (estimates) | Notes / disagreements |
| --- | --- | --- | --- | --- |
| E3 | ☑ OK | ☑ OK | ☑ OK | Independent RK45 solve with separate phase-change regimes. Melting starts at 2.561320 s and ends at 9.979862 s. 303/303 checkpoints agree with the oracle, max \|ΔH\| ≈ 1.0e-11 J. |
| E4 | ☑ OK | ☑ OK | ☑ OK | Independent piecewise-analytical coupled-inductor solution, with the diode switching events located independently. 7/7 switching events agree within 3.4e-16 s, and 608/608 checkpoints agree, max \|Δi\| < 4.2e-13 A. Two explanatory qualifications are recorded in A1 and in the load-current estimate above. |

Checked by: **the owner, with ChatGPT assistance** (an owner-accepted, independent AI-assisted physics spot-check, **not** an unaided human derivation). Date: **2026-11-30**. If you find an issue, it reopens the affected case and goes to Neon (oracle) and Opus (implementation) through the usual handoff.

## Result (recorded by Prat, 2026-11-30)
**PASS for both E3 and E4**, accepted by the owner, on all four counts: physical intent (Part A), the conservation and constitutive identities, the hand estimates, and independently computed solutions. **No material physics defect was found. No engine change was requested.**

**What kind of evidence this is.**
- It is **an owner-accepted, independent, AI-assisted physics spot-check.** The owner directed it, with assistance from ChatGPT.
- ChatGPT is **not** a project agent under `docs/WORKFLOW.md`. It acted as the owner's own tool.
- Its independence from the oracle (Gunji) and the implementation (Prat) comes from a different model family and context, and from different numerical methods. E3 used RK45 with separately integrated phase-change regimes, not Gunji's Radau/DOP853/BDF. E4 used piecewise analytical solutions, not numerical integration.
- The results above are **as reported by the owner.** The working files of the independent solutions are not in the repository.

**Corroborated by Prat in the repository:**
- The values files hash to Gunji's original commitments (`SLICE_B_ORACLES_NEON.md`, re-stated unchanged in `SLICE_B_COMPARATOR_FIX_NEON.md`): E3 `9aef1890…bf43a`, E4 `22b74850…d8b58`.
- The checkpoint counts are 303 (E3) and 608 (E4).
- The 7 E4 switching events are consistent with the 4 conduction windows in the aid: 4 openings and 3 closings inside 0–0.6 s.

**Scope.**
- It closes the carried-forward entry condition (M-next-2 limitation 3.1 (ii)) for E3 and E4. Both the specified physics and the oracle trajectories were independently confirmed.
- It does not extend to the other R3a cases, which were not spot-checked.

**Qualifications.** The two explanatory qualifications (the voltage transfer ratio versus the turns ratio, and the load-current estimate being approximate) are annotated inline above. They concern the wording of this aid only, not `SPEC.md`, the oracles or the engine.
