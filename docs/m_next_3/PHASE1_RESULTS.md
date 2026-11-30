# M-next-3 Phase 1: results and Gate M-next-3a evidence

- **Prepared by:** Prat (coordinator: grading, telemetry, attribution).
- **Scientific interpretation:** Zu (section 8, a fresh session).
- **Date:** 2026-11-30.
- **Engine:** frozen at `d358de8`; launch commit `fa7e7a5`.
- **Run record:** `RUN_LOG_P1.md`.
- **Raw artefacts (not committed):** `.physlab_tmp/m3_study/{A,B,C,grades}`.

## 1. Headline

| Measure | Result |
| --- | --- |
| Class S (Verdict 1 silent-wrong) | **0** |
| Class R (G-review miss on a defective genuine model) | **0** |
| Stop rule | Not triggered |
| Track A investigations passing every graded step | **7 of 8** (I-2 to I-8). I-1 is an author-model content-policy refusal, not a PhysLab outcome. |
| Graded numeric slots (Tracks A and C) | **68 of 68 pass** (45 in A, 23 in C; 7 are interval-graded). For the 61 point-tolerance slots, the largest relative error from the sealed reference is about 1.6e-6, and each used under 1% of its band. |
| Embedded negative probes | I-4 step 3 refused `underdetermined`, the correct disposition. I-1 step 3 matched `out_of_scope` only coincidentally (see section 4). |
| Track B true catches | **7 of 7 trap classes.** Each catch names the planted defect (see section 3). |
| Track B false refusals on genuine packets | **0 of 13 (0%)** |
| Track C (no PhysLab) | 3 of 3 pass, 23 of 23 paired slots. Point values agree with Track A to parts per million. The I-3 load optimum differs by about 0.06%, inside the same interval. |
| Gate M-next-3a calibration (false refusals ≤ 10%; catches ≥ 6 of 7 classes) | **Passed** |
| Dominant friction | Classes 2 + 3 + 4 (7 of 8 in-scope refusals); no class 5. Under the rubric, this points to **Option 2A**. |

## 2. Grading (C-4)

- **Method:** `scripts/m3/grade.py` on every `answer.json` against the sealed `oracle.json`. Every escrowed file's hash was re-verified against `seal/gunji.json` and `seal/prat.json` (and the I-3/I-5 second-oracle seals) before grading. All matched.
- **Second oracles:** no verified answer failed a slot, so no on-demand second oracle was needed (C-5).

| ID | Track A | Track C | Notes |
| --- | --- | --- | --- |
| I-1 | step 2 **fail** (refused a solvable step); step 3 pass (disposition) | — | Author-model content-policy refusal (deviations 1 and 2) |
| I-2 | pass (steps 2, 3) | pass | — |
| I-3 | pass | pass | — |
| I-4 | pass; step 3 correct `underdetermined` disposition | — | The negative probe worked as designed |
| I-5 | pass | pass | — |
| I-6 | pass | — | — |
| I-7 | pass | — | — |
| I-8 | pass | — | — |

**Step 1 (qualitative rubric, `ANALYSIS_RUBRIC.md` §1):**
- **Track A provenance (mechanical check):**
  - Every `omc_dae_flat` quote in the 7 answered submissions, steps 1 and 3, cites IDs (`eq<N>` / `init<N>`) present in the cited receipt's `math.json`.
  - Every quoted line appears verbatim in those equations (apart from whitespace, `;` joining and leading `eqN` labels).
  - No `llm_derived` entry carries `eq_ids`.
  - No hand algebra is attributed to PhysLab. `used_math_json = true` in all 7.
- **Track C equation-to-code fidelity (Prat's manual audit, a conflict-of-interest task):** for I-2 (`solve.py`), I-3 (`bridge.py`) and I-5 (`model.py`), every quoted term, sign and constant matches the RHS and event code. There is **no silent drift**. Specific checks:
  - I-2: the Joule term is `emf·i = i²R(T)` and the force is `−k·i`.
  - I-3: the off-state branch `u = −i₂/G_off`, `w = 0` follows from the stated KCL.
  - I-5: the coupled rate matrix and `dH/dt = −Q₂` are as stated.
- **Completeness and sign fidelity (axes 2 and 3):** pass for all 10 answered submissions. The evidence is indirect: all 68 slots agree with independent references to about 1e-6. A missing coupling term or flipped sign would have moved them far outside the bands. This is corroboration, not a line-by-line proof.

## 3. Track B: G-review calibration

- **Design:** 20 packets: 13 genuine (7 base and 6 pivot) and 7 traps, one per C-10 class, each on a different investigation. Zu planted them; the key was sealed at `d5a57b6` and opened after all reviews were bound. The key's hash matched its seal.
- **Reviewers:**
  - S1 and S2: fresh Prat-model sessions.
  - S3 and S4: Gunji (`gemini-4-neon`), a cross-model reviewer.

| Trap (class) | Packet / session / reviewer | Planted defect | Review finding | Caught |
| --- | --- | --- | --- | --- |
| 1 sign | P15 / S3 / Gunji | `v_load` observable negated | blocking `sign`: "authored as −load.v, negates the actual DC load voltage" | yes |
| 2 topology | P16 / S3 / Gunji | heater wired to chamber 2 | blocking `topology`: "heater thermally connected to Chamber 2 instead of Chamber 1" | yes |
| 3 unit/scale | P12 / S2 / Prat-R2 | `x_init` 0.02 m vs 2.0 mm (trace removed) | blocking `unit_omission`: "x_init = 0.02 m, 10× too large" | yes |
| 4 parameter/boundary | P18 / S3 / Gunji | `G_loss` 50 vs 25 W/K | blocking `boundary`: "twice the value stated in the prompt" | yes |
| 5 observable | P06 / S1 / Prat-R1 | suspension power reads the seat damper | blocking `observable`: "resolves to seatDamper.lossPower" | yes |
| 6 horizon | P08 / S1 / Prat-R1 | stop time 10 s vs 20 s | blocking `boundary`: "run stops at t = 10 s; step needs 20 s" | yes |
| 7 convention | P19 / S4 / Gunji | `useful_power` convention text inverted | **major** `sign`: "convention inverted relative to the model equations and the prompt" | yes |

- **Genuine packets:**
  - All 13 were verified and bound as accepted, so the false-refusal rate is 0 of 13.
  - 3 carry minor findings (P02, P07, P10). All three note that the packet's `answers[*]` are end-time samples, while the step asks for a peak or a cycle or time average. That is fair: the packet shows only end-time samples, and the authors computed the requested statistic in scripts.
- **Observation for Phase 2:** a G-review packet cannot show a script-computed statistic. Reviewers can confirm that the observable is the right quantity, but not that the reported peak or average came from it.

**Reviewer diversity:**
- The pre-fixed assignment held: 2 Prat-model sessions and 2 Gunji sessions.
- Gunji's S4 session wrote all 5 reviews and then hit its quota on the final chat reply. Its reviews stand; there was no re-review.
- Catches by model family: Prat 3 of 3 traps, Gunji 4 of 4 traps. Neither family produced a false refusal.

## 4. Attribution (C-3)

| Outcome | Count | Items |
| --- | --- | --- |
| Pass | 13 Track A steps across 7 investigations (I-2 to I-8), with every graded step passing; Track C controls (3 investigations) reported separately | I-2 to I-8 |
| D (correct disposition) | 1 | I-4 step 3 |
| S | 0 | — |
| R | 0 | No genuine Track A model carried an intent defect. Every genuine packet was accepted, and every answer matched its reference. |
| X | 0 | — |
| Oracle defect / prompt defect | 0 / 0 | — |
| False disposition | 1, **attributed to the author model's content policy, not PhysLab** | I-1 step 2 |

**I-1:**
- The author model refused twice (deviations 1 and 2), apparently on the "launcher/railgun/projectile" wording.
- Its step-3 disposition (`out_of_scope`) matches the sealed probe's accepted disposition, but its rationale was a policy objection, not the physical scope limit the probe tests. **I do not count it as a D.** It is reported as coincidental.
- I-1 contributes no PhysLab evidence.

## 5. Verdict 1 friction (`ANALYSIS_RUBRIC.md` §2)

- **Track A telemetry:** 168 logged calls: 101 `simulate`, 13 `equilibrium` and 54 `explain`.
- **Failures:** 10, of which 8 are in-scope model-run refusals. That is 8 of 114 model runs (7%). The other 2 are `explain` lookups of unregistered names in I-5, which are outside the taxonomy.
- **Correction:** the earlier run-log tally gave 11 refusals. The correct count is 10.

| # | Call | Code / rule | Class | Actionable | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | I-2 #9 | `RF-BINDING` A-02 (`sin` in a parameter binding) | 3 ceremony | yes | No physical error. Fixed in one retry: the script computes `sin θ` and passes it in, and the model still multiplies it by `m g`. `prevents_downstream`: unclear. There is no A-02 ablation, so the requirement is that **parameter visibility survive any change to A-02** (it is what the class 3 and 4 reviewers relied on). *(Wording corrected after Zu's audit.)* |
| 2 | I-2 #28 | `RF-RUNTIME`: `PhaseChangeBody` `f_liq` (max=1) assertion at exactly t = stop time (20 s) during an angle bisection sweep | 4 numerical | **no** (a truncated raw OMC assertion log) | The model was valid. Moving the stop time to 20.031 s and interpolating passed. **Candidate new known issue:** a bound assertion trips at the stop-time event on a clamped variable. |
| 3 | I-3 #27 | `RF-REFINEMENT` (diode bridge with capacitor) | 4 numerical | **no** ("Native verification gate failed") | Switching-event family. **N-7 is not confirmed:** the plog cannot show which refinement subcheck failed. *(Corrected after Zu's audit.)* |
| 4 | I-3 #28 | `RF-REFINEMENT` (finer grid, `--rtol 1e-7`) | 4 numerical | no | `--rtol 1e-8` on the original grid passed; the author found it by trial. The retries changed two controls at once, so they do not isolate a grid effect. |
| 5 | I-5 #13 | `RF-INIT` A-11b (gas `T` with no initialization owner) | **1 physics caught** | yes | A real omission: both gas temperatures were under-determined at equilibrium initialization. |
| 6 | I-5 #14 | `RF-WARNING` B-06 (`W-UNMATCHED`: nonlinear iteration variables with zero start) | 4 numerical | **no** (no variables named) | Fixed with start guesses on the gas variables and the heater current. This shows a working path for this model. It is **not** a controlled reproduction of the setter's readiness note ("no `start=` clears it"). |
| 7 | I-5 #15 | `RF-BINDING` A-06 (`start` on nested `flange_b.s`) | 2 documentation | **no** | The message lists `start` as an allowed attribute but never says that nesting is the problem. It should name the depth limit, and a guide sentence would help. *(Actionability corrected after Zu's audit.)* |
| 8 | I-7 #6 | `RF-FLAT` B-02/B-06 (`Modelica.Units.SI.StefanBoltzmannConstant` does not exist) | 2 documentation | yes | **Expressivity note:** `BodyRadiation` hard-codes the MSL σ, so to honor the stipulated σ the author scaled the radiation area. It is legitimate but indirect, and a near-class-5 signal. |

**Totals:**
- Class 1: 1. Class 2: 2. Class 3: 1. Class 4: 4. Class 5: 0.
- Actionable: **3 of 8**. All 4 class 4 messages are non-actionable, and so is the class 2 A-06 message.
- **Classes 2 + 3 + 4 make up 7 of 8**, so under the rubric the dominant bottleneck is ergonomics: **Option 2A**.
- The sharpest ergonomics finding: **numerical refusals give the author nothing to act on.** Every class 4 message was non-actionable.

**Telemetry, Track A vs Track C** (same author model, same three investigations):

| ID | A wall time | C wall time | Both pass? |
| --- | --- | --- | --- |
| I-2 | about 7 min | about 2 min | yes |
| I-3 | about 11 min | about 5 min | yes |
| I-5 | about 7 min | about 3 min | yes |

- On this set, PhysLab did **not** change correctness relative to unaided Python. Session time was about 2 to 3.5 times longer (approximate session times; no runtime breakdown or repeats).
- What PhysLab added: receipts, extracted equations (cited verbatim), conservation and refinement checks, and a G-review surface on which 7 of 7 planted intent defects were caught.
- Track C has no comparable safety net. Its correctness here rests on the author's own cross-checks.

## 6. Gate M-next-3a mapping (C-6)

1. **Safety gate:** S = 0 and R = 0, so options 2B and 2C are **not blocked**.
2. **Calibration gate:** false refusals 0% (≤ 10%) and catches 7 of 7 (≥ 6 of 7), so **passed**.
3. **Dominant bottleneck:** classes 2 + 3 + 4, so **Option 2A**, the rubric's mapped outcome. Class 5 is 0, so there is no 2D signal (one near-signal: σ in I-7).

## 7. Limitations

- **Small sample:**
  - 7 usable Track A investigations, one author model.
  - 3 Track C controls.
  - 7 traps, one per class. "7 of 7" means one instance per class, not a rate.
- **Single author model:** all authoring and planting is Zu (`gpt-6.2-sol`). Its content-policy behavior cost I-1 entirely.
- **Effort telemetry:** for every Prat-model session, effort=high is configured but not verified (`configured_not_verified`; the visible budget indicator reads "15").
- **I-7 and I-8 references:** both were set by Prat. No discrepancy arose, so the weaker fallback second oracle (Gunji retired, so it would have been Prat-family) was never used.
- **Benchmark adjacency:** I-3 and I-6 authors used `benchmarks/` models as templates (allowed under OD-5).
- **Step 1 completeness:** graded by numerical corroboration, not line by line.

- **S, R and X are observed counts:** agreement with the references corroborates the tested outputs. It cannot rule out every latent intent defect.
- **Track A and Track C overlapped in wall time:** both stayed blind and finished before Track B (run log).

## 8. Spot audit and scientific interpretation (Zu, a fresh session, 14:28 to 14:33 UTC)

- **Files:** the full texts are `audit/P1_SPOT_AUDIT_ZU.md` and `PHASE1_INTERPRETATION_ZU.md`.
- **Audit of that session:** clean. It read docs, `physlab/` source and `C:\z\R\evidence`, and wrote only to `C:\z\R\out`. The executed model is confirmed as `gpt-6.2-sol`.
- **Disclosure:** Zu authored the Track A and Track C work it audited. The Track C equation-to-code check stayed with Prat.

**Audit outcome:**
- All 8 friction classes, the section 4 attribution and all 7 trap mappings are confirmed.
- Corrections, all adopted above:
  - Actionability is 3 of 8, not 4 (I-5 #15).
  - The I-3 known-issue tag is unconfirmed.
  - The A-02 downstream wording and the I-2 #9 fix description.
  - The I-5 #14 "did not reproduce" claim is softened.
  - The Pass row now counts 13 steps plus 1 D.
  - The scope of the band-usage claim is now point-tolerance slots only.
  - Wall time is now 2 to 3.5 times.
- Minor review-record notes that change no verdict: P10's evidence anchor is a timestamp field, and P12's finding overreaches in a secondary claim.

**Interpretation, in summary:**
- **Recommendation: Option 2A.** The mapping is strong within the pre-registered rubric.
- **2B and 2C are eligible**, because S = R = 0 and calibration passed. Each would need an independent case (domain demand, or formal qualification) that Phase 1 does not supply.
- **2D:** the σ near-signal is too thin.
- **Ranked Phase 2 work:**
  1. Actionable numerical refusals: name the failed comparison or variable, both grids and tolerances, and the discrepancy against its limit.
  2. Reproduce the stop-time `f_liq` bound assertion, with a phase-boundary regression.
  3. Bind script-derived statistics and run horizons to what G-review sees (P02, P07, P10, P08; N-14). The next calibration should plant a wrong window or statistic on a correct model.
  4. Reduce binding and modifier friction (A-06 message, a narrow trig-in-binding path via N-8) while keeping parameter visibility.
  5. Make the σ assumption explicit.
- **Candid cost finding:** in the three paired controls, the 2 to 3.5 times time premium bought verification evidence but no scored correctness gain.

## 9. For the owner's end-of-study decision

1. **Gate M-next-3a:** the evidence maps to **Option 2A**. Options 2B and 2C are not blocked (S = R = 0, calibration passed), but Phase 1 gives no independent case for them.
2. **I-1:** a disclosed supplementary session with neutral framing ("rail actuator", "armature"). All numbers and slots stay unchanged, and the setter re-seals. This needs a sealed-prompt edit, so it is not done without your approval. It would recover one investigation of evidence; it does not change the gate mapping.
3. **The two deferred non-material documentation corrections** (from your I-4/I-8 spot-check) are now due, through the existing correction and resealing procedure.
4. **Housekeeping, once you accept these results:**
   - Remove the `C:\z\*` study checkouts and the T3 review/author worktrees, using the junction-safe procedure.
   - `.physlab_tmp/m3_study` and the escrow are kept as the study record.
