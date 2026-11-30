# D1 evidence: native OMC 1.27 on legacy physics-rule witnesses (Prat, debate round 1)

- **Script:** `probe2.py`. Raw diagnostics: `probe2.json`.
- **Setup:** pinned OMC 1.27 and MSL 4.1.0, with physlab's own `--unitChecking` preamble; `checkModel` plus `simulate`.
- **Timing:** run after `CRITIQUE_PRAT_OF_ZU.md` was committed, and before reading Zu's critique.

| Witness | Legacy rule | Native OMC result | Verdict |
| --- | --- | --- | --- |
| Missing electrical ground | RF-DATUM | Build fails with internal errors ("Circular Equalities", "pantelidesIndexReduction failed") | **Caught, not actionable.** Needs translation into a clear message. |
| Source self-shorted | RF-NODE | Build fails ("pantelidesIndexReduction failed") | **Caught, not actionable** |
| Capacitor terminal left open | RF-PORT | Only "initial conditions are not fully specified" | **Misdiagnosed** (would refuse for the wrong reason) |
| Negative resistance | RF-BOUND (B-04) | No diagnostic; simulates | **Missed** |
| Heat capacitor with no initial temperature | A-11b | "initial conditions are not fully specified" | **Caught** (clear) |
| Two grounds in one circuit | RF-DATUM (duplicate) | No diagnostic | Not a physics error; the legacy rule may be over-strict |
| Unit-inconsistent equation | A-12b / unit checking | "equation is INCONSISTENT due to specified unit information" | **Caught** (clear) |

**What this changes in Prat's position:**
- "Delete by default" holds for the grammar and ceremony rules (connect-only, A-02, A-06 nesting, A-07 literals, mandatory `useHeatPort`).
- Three physics predicates have direct evidence for keeping them in some form:
  - **parameter and start bounds** (B-04);
  - **unconnected physical ports** (RF-PORT);
  - **datum and self-short message translation** (OMC catches these, but the message is useless).
- That supports part of Zu's D1 position.
- This is a 7-case probe, not the full Stage 0 sweep over the R1, R2 and R3a witnesses and the mutants.

## Correction (2026-11-30, after Pro's round-1 assessment, issue #2; confirmed natively by Prat and Zu)
- **Negative resistance:** "Missed" is wrong. MSL 4.1.0 `Resistor` documents that R "is allowed to be positive, zero, or negative", and its only assertion is on the temperature factor. Native acceptance is correct library behaviour. Passivity (R > 0) is an **apparatus assumption**, checked only when the question stipulates a passive element.
- **Open capacitor terminal:** "Misdiagnosed" is wrong. With one terminal open the branch current is 0, so the capacitor voltage is constant but unspecified, and the initialization warning is correct. The control run with `c(v(start=0, fixed=true))` simulates with no warning, with the open terminal at 10 V and zero current.
- **Missing ground and self-short:** native OMC refuses both. Only the message needs translating.
