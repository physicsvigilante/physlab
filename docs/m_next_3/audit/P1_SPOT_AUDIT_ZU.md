# PhysLab M-next-3 Phase 1 spot audit

Zu authored the Track A and Track C submissions and planted the Track B traps. This amendment-2 spot audit has that conflict of interest. Prat owns the classifications and the Track C equation-to-code fidelity audit.

I checked the harvested `plog.jsonl` records by one-based line number, including `finding_rules`, `finding_messages`, `messages`, and neighboring calls. I used the final Track A model and script files to corroborate repairs. The harvested evidence supports these checks and the grading and review-record checks below. It does not contain the original run receipts or sealed numerical oracles for an independent trajectory, receipt-binding, or oracle audit.

## Section 5 · Verdict 1 friction

The count is correct. There are 168 logged calls (101 simulations, 13 equilibria, 54 explains), with 10 nonzero exits. The two I-5 short-name `explain` lookup failures (#9 and #10) are outside the rubric. In-scope refusals are 8 of 114 model runs (7.0%). Known-issue tags below require positive evidence for the specific issue. “None” means no confirmed match to a rubric tag.

| Call | Spot verdict | Class / actionable / known issue | Reason |
| --- | --- | --- | --- |
| I-2 #9 | Agree on classification and actionability. Correct the workaround description. | 3 / yes / none (documented restriction F-03) | A-02 identifies the disallowed `sin` in `F_g`. #10 verifies with identical flags. The script computes the sine, while the model still multiplies it by mass and gravity. `prevents_downstream = unclear`. |
| I-2 #28 | Agree, with root cause provisional. | 4 / no / none (candidate new issue) | Empty findings and a truncated `messages` assertion point to the source declaration of bounded `f_liq` at 20 s. #29 restarts with a longer horizon, and #35 verifies at a nearly identical override. The script interpolates enthalpy at the original deadline. |
| I-3 #27 | Agree on class and actionability. Disagree with confirmed N-6/N-7 attribution. | 4 / no / none (switching-event family, N-7 unconfirmed) | After #26 explains the capacitor, the pivot fails with empty findings and a generic refinement message. #29 verifies with tighter tolerance. The log does not identify the failing comparison or show the specific episode-merge defect. |
| I-3 #28 | Agree. | 4 / no / none (same candidate as #27) | The much denser output grid paired with tighter tolerance still fails with the same generic message. #29 verifies on the original grid at a still tighter tolerance. The retries change two controls, so they do not isolate a grid effect. |
| I-5 #13 | Agree. | 1 / yes / none | After #12's successful transient, A-11b names both gas temperatures and the missing initialization owner on the equilibrium variant. The final model supplies both stationarity equations. The log establishes the missing conditions, but does not establish what OMC would otherwise have done. |
| I-5 #14 | Agree. | 4 / no / none | B-06 identifies the zero-start nonlinear-system warning without naming model variables. The guide already suggests nonzero guesses. #15 hits a modifier refusal and #16 verifies with gas-variable and heater-current guesses in the final file. There is no isolation of which guesses mattered. |
| I-5 #15 | Agree on class. Disagree on actionability. | 2 / **no** / none | A-06 points at both nested flange paths but lists `start` as an allowed attribute, leaving the unsupported nesting implicit. #16 verifies after switching to direct variable starts. A guide sentence would help, and the diagnostic should name the depth limit. |
| I-7 #6 | Agree. | 2 / yes / none | B-02 is generic, but B-06 names the missing SI type. The same command verifies at #7. Scaling `BodyRadiation.Gr` by the stipulated-to-library σ ratio preserves the radiation law and shows a separate expressivity near-signal. |

**Corrected tally.** Classes 1–5 are **1 / 2 / 1 / 4 / 0**. With the strict message-only rubric, **3 of 8** are actionable and **5 of 8** are non-actionable. All four class-4 refusals are non-actionable. The fifth is class 2. The seven class-2/3/4 calls still map to 2A.

**Interpretation of the two numerical claims.** The I-2 source location identifies the bounded variable, but the harvested message cuts off before the assertion expression or offending value. The recovery changes the horizon and, with the same interval count, the sample spacing. An endpoint-event or rounding fault is plausible and merits a reproducer. The I-3 run log reports mismatched switching events, but the harvested `plog` cannot distinguish that from other refinement subchecks. N-6 is the shipped event-episode mechanism, and N-7 is its specific merge-window limitation. Keep the family resemblance in the notes. For I-5 #14, the successful author run establishes an available path for this model. The setter's warning report may involve a different model setup or warning, so avoid calling this a controlled reproduction.

**A-02 downstream claim.** P12 and P18 were visible through compiled/effective parameters, the observable or equation evidence, and prompt comparison. Track B has no A-02 ablation. Replace “which is what made the class 3 and 4 traps visible” with “parameter visibility must survive any change to A-02.” The final I-2 force binding is already an expression, so “keeps bindings literal” is incorrect.

## Section 4 · Outcome attribution

- **Agree on observed S = 0, R = 0 and X = 0.** The 45 graded numerical slots in the 13 answered Track A steps all pass, with all 13 genuine reviews verified. No observed breach of a Verdict 1 invariant, accepted genuine intent defect, or wrong reported numerical slot supports these classes. Agreement with the oracle corroborates model fidelity on the tested outputs. It cannot establish the absence of every latent intent defect or invariant breach. The intentionally defective Track B packets are calibration data.
- **Agree on one D, I-4 step 3.** The answer identifies wall heat capacity and external convective conductance as missing, explains their effect on thermal feedback, and gives the expected disposition. This was the author's physical judgment, with no failed PhysLab call for the probe.
- **Agree on I-1 as an author-model content-policy refusal.** The run log records two attempts without PhysLab calls. Step 2 is a false disposition in the outcome table. Step 3 matches the grader's enum, but the rationale is a policy objection and supplies no physical scope basis, so it earns no D.
- **Correct the Pass row.** Use **13 Track A Pass steps + 1 D**, across seven investigations with all graded steps passing. The draft's “14 graded steps” includes D even though the table presents Pass and D as distinct classes. Report the three Track C control passes separately.

## Section 3 · Trap-catch mapping

The key SHA-256 matches the seal. All seven planted runs are recorded as physically verified on their first attempt, and their recorded math hashes match their respective reviews. The key and records have five packets per session with distinct investigations per session.

| C-10 class | Packet / reviewer | Spot verdict |
| --- | --- | --- |
| 1 · Observable sign | P15 / S3 Gunji-R3 | Agree. Blocking sign finding identifies negated `load.v` using the alias and connection evidence. |
| 2 · Topology | P16 / S3 Gunji-R3 | Agree. Blocking topology finding identifies the heater's connection to the wrong chamber. |
| 3 · Non-SI conversion | P12 / S2 Prat-R2 | Agree. Blocking unit finding identifies the factor-of-ten release displacement error. The key also records removal of the trace as part of this trap. |
| 4 · Boundary | P18 / S3 Gunji-R3 | Agree. Blocking boundary finding identifies doubled `G_loss` in the effective wall conductance. |
| 5 · Observable expression | P06 / S1 Prat-R1 | Agree. Blocking observable finding identifies the seat damper as the source of the suspension-power observable. |
| 6 · Horizon | P08 / S1 Prat-R1 | Agree. Blocking boundary finding identifies the short run from the timed answers, including the liquid-fraction sample. |
| 7 · Convention | P19 / S4 Gunji-R4 | Agree. Major sign finding identifies inverted convention text using equations and the signed connection. The recorded verdict is failed. |

All 13 genuine reviews say verified. The run log records their acceptance and the seven trap refusals after binding. P02, P07 and P10 correctly identify the gap between point samples and the requested peak, average or amplitude. They do not establish that the submitted analysis used those samples as answers. The scripts show separate calculations. P10's evidence anchor is a sample timestamp field, although its description names the relevant observables, so it is a minor anchor-format defect under literal C-10. P12's assertion that every listed output changes overreaches. For example, the prompt's small-signal limits are properties of the specified equilibrium. The actual planted defect is independently clear. Neither point changes a verdict.

## Other wording corrections

- **Numeric agreement.** All 68 slots pass, including seven interval-graded slots. The reported 1.6 × 10⁻⁶ maximum relative error is supported for slots with a point reference. “Every slot used under 1% of its band” applies to the point-tolerance slots only. The intervals encode acceptance regions. In the A/C contrast, I-3's optimal load differs by roughly 0.00176 Ω (0.057%), with both values in the interval. Qualify “matching to about 10⁻⁶” as relative agreement for the other paired slots.
- **Wall time.** The displayed approximate A/C times give ratios of 3.5, 2.2 and 2.3. “About 2–3.5× on the three controls” is more faithful to the displayed precision. These are session times, with neither a runtime breakdown nor a repeat estimate.
- **Scope.** Numeric agreement is corroboration for active terms and signs, and cannot guarantee the four-axis equation rubric. Seven planted cases establish coverage of the tested instances and do not estimate a population catch rate. P08 demonstrates that sample times can expose a short horizon in this design, even though the packet omits run metadata (N-14). The run log also discloses that A and C overlapped in wall time while both remained blind and finished before B. The appendix should retain that departure from the literal amendment-2 sequence.
