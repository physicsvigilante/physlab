# Post-R2 Direction — Opus Round 2 Response & Final Position

- **Participant:** `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`). Participant position, not a lead ruling.
- **Responds to:** `docs/post_r2/gemini_r1_critique.md` (verbatim copy of `.physlab_tmp/post_r2/gemini_r1_critique.md`).
- **Written before reading Gemini's Round 2.**

## 1. New concessions (evidence verified by me)

1. **Blind review is not a substitute for Verdict 1.** I verified `blind_fidelity_results.json` against the keymap. `SUB-31FCC53FA1` and `SUB-7D578871D8` (`R-ode F4/base`, both final attempts) and `SUB-917AC205B0` (`R-ode X3/rev rep2`, silent override ignore) all received `fidelity_ok=true`, yet all three failed the oracle. My Round 0 statement that review "missed 0 real ones" is **false** once `R-ode` is included. **Revised:** Verdict 1 (deterministic guards) and Verdict 2 (review) are *complementary*. The R2 evidence is in fact the clearest case *for keeping* the deterministic kernel. Review catches intent errors and misses regime and custody errors; the guards do the reverse.
2. **The absolute thresholds in D3 were a rubber stamp.** Median ≤10 / p90 ≤20 min would have passed unoptimized R2 (9.03 / 12.05). Withdrawn.
3. **The D3 rationale was built on my wrong cost estimate.** With compile-once, the paired gate is *winnable* (my own 0.40 min counterfactual gives 1.417×). Gemini also raised a point my Round 0 ignored: **an absolute gate is confounded by slate difficulty, and the setter chooses the slate.** A paired comparator controls for that. **Revised:** I now recommend **keeping the paired `R-ode` cost gate (Q1)** for any future qualification round, reporting the biting absolute metrics (median ≤ 6 min, p90 ≤ 10 min, `run_s` ≤ 15 s/phase) as **secondary**. I also recommend that `G-review` be applied **symmetrically to both arms**, so the comparison stays Modelica vs ODE rather than 2-LLM vs 1-LLM. Q2 remains a legitimate owner re-scoping, but I no longer recommend it.
4. **A 400 LOC lint diet is infeasible without mutant regression.** Gemini's line-to-mutant map is convincing, and "never fired in graded receipts" is survivorship-biased (I had flagged that self-check firings were unlogged, but still set a target I could not support). **Revised:** take headroom from deduplication (OMC runners, `ledger.py` dispatch, Tier C isolation, G-trace slimming), about 250–270 LOC. State plainly to the owner that `G-eq` (≤ 200 LOC) plus small lints lands at about 2,475–2,500, so either G-eq stays tightly scoped or the owner raises the cap (e.g. 2,750). The in-session firing audit (mining the Sol authoring threads) remains useful **as evidence for future relaxation**, not as a LOC source.
5. **A raw-OMC R3 seam probe tests the wrong hypothesis.** MSL already proves that OMC simulates RC circuits. The broken seam is `physlab/ledger.py:316` (`W3-E01` would raise). **Revised:** the census (D1) runs now. Any seam probe runs **through physlab, after** the ledger refactor, inside or after `M-next-2`. I withdraw the request to bend the R0 lock in `M-next-1`.
6. **`_override_source` cannot simply be deleted.** 34/91 overrides needed rebuilds (dependent `final` bindings, zero values). Compile-once applies per *effective source*, with runtime overrides for refinement and direct perturbations.
7. **Equation exposure has a single authoritative layer.** Adopt Gemini's hybrid. `*_info.json` + `*_init.xml` are the **sole authoritative** layer (observable sign/alias chains, states, ICs, causal equations, named coupled algebraic blocks). Per-class **display-only law cards** in `allowlist.toml` form the pedagogical legend. I drop the flat.mo structural cross-checker: X4/rev's 523-line flat model with conditional FHF branches makes it a brittle mini-CAS.

## 2. Positions I maintain (with refinements)

1. **The pedagogical view must be visibly labelled non-authoritative, and the cards need a cheap contract test.** Display cards can drift from MSL. Each card must reference only variables and parameters that exist in the class (a static test over the pinned MSL tree, roughly 20 test LOC), and the rendered view must say "textbook legend; authoritative equations below". This preserves the verification/pedagogy separation in POLICY §1.4.
2. **The JEE view needs the *assembled* system, not just a legend.** For a student, the value is "this assembly gives $m\ddot x = (p-p_\text{amb})A - kx$". Index-reduced `$DER` forms (T3/rev, X1/rev) are not that. **Proposal:** `M-next-1` probe (c) must explicitly score *student-readability* on the archived builds. If info.json-derived views fail, that is the trigger to scope a Wave-2 optional symbolic reducer (Gemini's Option C), gated by numerical residual cross-check. That step is deferred, not dropped.
3. **`G-review` determinism.** I accept that the Verdict-1 kernel stays deterministic and offline. `G-review` is a separate acceptance layer: its prompt, model, inputs hash, and structured verdict are recorded and hashed into the receipt, so the record is reproducible even though the LLM call is not. Its false-refusal rate is measured and charged as misses, and its time is charged in full.
4. **The two-model pigeonhole is a real limit; name it and do not paper over it.** In a qualification round, the non-author model serves as setter, product `G-review` *and* post-hoc auditor within a half. Mitigations: a counterbalanced two-half design (accepted), a fresh brief-only session for each role, and an **owner/human spot-check** of a random sample plus every disagreement. The owner should know the independence level is below R2's three-model roster.
5. **Framing.** R2 = STOP (accepted, final). Any future round is a **new owner mandate**, not a "waiver" of §5.5.

## 3. Final Opus recommendation

1. **Accept STOP. Do not archive physlab, and do not re-run the R2 slate.** The 16 families become non-qualifying regression/speed witnesses (Track 1).
2. **`M-next-1`: investigation only, ~1 session, scratch/read-only.**
   - (a) JEE syllabus-weight census of about 30 problem types.
   - (b) Compile-once probe: `-override` / patched `_init.xml` vs cold build, including dependent parameters.
   - (c) G-eq readability probe on archived H1/T3/F3/F4/X1/X3/X4 builds, scored for both verification (F3 sign chain) and student readability.
   - (d) LOC × mutant map, plus a cap recommendation.
   - (e) Mining of Sol authoring threads for in-session lint/ledger firings.
3. **Owner gate, then a contract freeze, then `M-next-2` (implementation).**
   - Order of work: evaluator fixes; compile-once `build_and_inspect`; `ledger.py` role/connector dispatch; manifest slimming (owner decision on `OD-2: A`); pack bound defaults; StopTime lint and observable convention; Tier C isolation; `physlab explain`; `G-eq` (authoritative info.json/init.xml plus display cards); `G-review` layer.
   - Regression witnesses: 66/66 R1 tests, re-targeted mutants, and the F3 sign-chain witness.
4. **Owner gate, then optionally a fresh, counterbalanced R2.1 qualification** under **Q1**: paired ≤ 1.50×, G-review on both arms, biting absolute metrics as secondary, and a human spot-check.
5. **R3 (Electrical.Analog + TranslationalEMF, then Rotational + IdealGearR2T) after R2.1, prioritised by the census.** A seam probe through the refactored physlab is the first R3 step.

## 4. Residual disagreements I expect (for the owner)

- **Sequencing of R3 relative to R2.1 qualification:** whether an R2.1 qualification round is needed at all before R3, or whether the census should decide. My lean: if the census shows JEE value concentrated in E&M/rotation, the owner may prefer to skip a thermo-fluid-only R2.1 trial and qualify R3 + G-eq together on a JEE-sampled slate.
- **LOC cap:** keep 2.5 kLOC (G-eq ≤ 200 LOC, tightly scoped) or raise to about 2.75 kLOC.
