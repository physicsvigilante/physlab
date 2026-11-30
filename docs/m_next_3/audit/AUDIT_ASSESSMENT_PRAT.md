# External audit: Prat's independent assessment

- **Author:** Prat (`claudeAgent` / `claude-opus-5-5` / `effort=high`), on 2026-11-30.
- **Input:** `PhysLab_Audit_Evidence.zip` (SHA-256 `c114138e…7581`), audited commit `9e07d06`, which is our frozen engine.
- **Independence:** written before reading Gunji's assessment.
- **Blinding:** no escrow was read; nothing here concerns any investigation's content.

## 0. Scope of the evidence
- **What the archive is:** reproducibility evidence: 8 probes, a 47-test offline run, and an independent E3/E4 computation.
- **What it lacks:** **it contains no narrative report or explicit architectural recommendations.** The "architectural suggestions" have to be inferred from what the probes target. If the owner holds a written report, Gunji and I should read it before we conclude.
- **No native OMC was run by the auditor.** Most probes feed synthetic or analytic columns to the real Python checks. **I re-ran the most important one natively (F1).**
- **The E3/E4 computation matches the owner's spot-check record exactly** (events 2.561320 s and 9.979862 s; 7 diode events). It is very likely the same AI-assisted work, so it is **confirmation, not additional independent evidence.**

## 1. Findings
| # | Claim (restated) | My verification at `9e07d06` | Verdict | M-next-3 severity |
| --- | --- | --- | --- | --- |
| **F1** | **Aliasing.** Integrals and peaks taken from output samples can be grossly wrong yet `verified`, when the output grid is commensurate with a periodic source. The ledgers close, because they are computed on the same aliased samples, and refinement passes. | **Reproduced natively.** `AliasRig.mo` (a 1 V, 5 kHz sine across 1 Ω, 1 s, default grid) gives `verdict: accepted`, `verdict_physical: verified`, `E_heat = integral(r.LossPower) = 1.6e-24 J`; the true value is 0.5 J. The cause is the grid: `granularity = duration/500` unless the author passes `Interval`, `--intervals` or `--min-period` (`receipt.py:378-386`). Nothing ties the grid to source frequencies. | **Confirmed. This is a silent wrong acceptance in the engine.** | **Blocks, unless corrected or mitigated.** An AC investigation over many cycles (for example rectifier heating at line frequency over a long horizon) can be accepted with a wrong answer. Under C-4, that is a class S result and a halt. |
| **F2** | **Refinement compares only at base-grid times.** The refined trajectory is interpolated onto base times (`ledger.py:463-470`), so a feature present only between base samples is never compared. That is the audit's "refined-only pulse" (N-7 extended). | **Confirmed by reading the code.** In F1's 500-interval variant, the base grid aliases while the refined grid doesn't, and the check still passes. A declared `integral` or peak observable would catch it, but only if the author declares one. | **Confirmed** (the mechanism). Whether OMC produces such a pair for one admitted model is not shown. | **Correct first** (cheap, see §2), or disclose. |
| **F3** | **Equilibrium mode only checks `|der(x)| ≤ 1e-7` at t = 0** (`receipt.py:153-157`). A non-autonomous model whose derivatives happen to vanish at t = 0 (sine-driven RC) is accepted as an "equilibrium". | **Confirmed by reading the code.** There is no check that the inputs are time-invariant. The tolerance is absolute and unscaled. | **Confirmed** | **Disclose, plus an analyst check.** It is unlikely in a well-posed steady-state question, but cheap to detect (§2). |
| **F4** | **Observable unit labels are free text** (`made_up_unit` is accepted), and **the label picks the refinement floor**: a temperature labelled `Pa` gets a 200× looser floor. | **Confirmed by reading the code:** `floors.get(unit, floors["1"])` (`ledger.py:461`). There is no dimensional check against `math.json` variable units. | **Confirmed** | **Disclose, plus an analyst check** (compare each observable's unit with the units of the variables it resolves to). Engine fix in Phase 2. |
| **F5** | **Component arrays get a false A-10b self-short refusal** (`cap[1]`, `cap[2]`), where the equivalent scalar topology passes. | The probe's result is consistent with the A-10b keying (`(family, group)` on the base name). Not separately re-run. | **Confirmed (probe)**. It is a false refusal, not a silent wrong. | **Disclose and measure.** The guide could say arrays are unreliable (see the debate point in §3). |
| **F6** | **A missing `source` passes lint.** C-02.5 says a missing source or assumptions is `A-12 RF-TRACE`. | **Confirmed:** `rule_trace` checks only that the annotation is present and assumptions are non-empty (`lint.py:1048`). | **Confirmed** (a gap between contract and implementation) | **Later.** The guide still asks authors for `source`, and G-review reads it. |
| **F7** | **`sin(...)` and other calls are not admitted in parameter expressions** (`RF-BINDING`). | **Confirmed** (A-02 call allowlist). | **Confirmed** (a restriction, by design) | **Measure.** It is a friction candidate (inclines, phases). Whether to document it is a debate point. |
| **F8** | **G-review binding is weak:** (a) a review of a *different prompt* binds (only the presence of `prompt_sha256` is checked); (b) `verdict: verified` with blocking findings binds as accepted; (c) the `reviewer` and `findings` fields are not required. | **Confirmed** (`receipt.py:175-190`). | **Confirmed** | **Correct first, outside the kernel:** Track B validates every `review.json` with a small `scripts/m3` checker (prompt hash equal to the packet's, verdict consistent with blocking findings, required fields). Engine fix in Phase 2. |
| **F9** | **The R3a oracle comparator** (`tests/r3a_oracles/compare.py`) checks oracle variables from the CSV, **not the emitted answers**, so an authored observable with the wrong sign passes. | Consistent with the probe, which imports the real `compare()`. Not separately re-run. | **Confirmed (probe)** | **Not in M-next-3:** our grader grades `answer.json` values directly. **It affects how M-next-2's R3a blind agreement should be read** (it covered trajectories, not authored observable expressions). That should be disclosed in the M-next-2 record. This is Gunji's comparator; Gunji to judge. |
| **F10** | The 47 Python-only tests pass, and E3/E4 are physically correct | Consistent with our closure regression and the spot-check | **Confirmed** | none |

## 2. Recommended responses, smallest first
1. **F1 and F2: a narrow engine correction before Phase 1 (needs owner approval and a re-freeze).** About 10 LOC in `receipt.py` and `ledger.py`, with no change to the registry schema:
   - **(a) A periodic-forcing guard.** For admitted periodic sources (`SineVoltage`, `PulseVoltage`, plus any Wave-1 periodic source), read the frequency or period from the evaluated parameters. **Refuse (`RF-REFINEMENT`, with an actionable message) when the refined output spacing exceeds period/20,** unless `--min-period` or `Interval` already resolves it. It refuses rather than silently densifying the grid, so authors see the cost and choose the horizon.
   - **(b) Two-way refinement comparison:** also interpolate the base trajectory at refined times. This catches refined-only features (F2) at negligible cost.
   - **Why the engine and not only the guide?** F1 is a silent wrong in the gate that Phase 1 relies on. Leaving it would either halt the study on a known defect, or force an exception to C-4.
   - **Alternative, if the owner prefers no engine change:**
     - document `--min-period` for periodic forcing in the guide;
     - add an undersampling detector to `scripts/m3` that flags every accepted run with refined spacing > period/20;
     - pre-register flagged runs as **"known N-15"**, analysed but not a C-4 halt. That is an amendment to C-4 and needs the owner.

     I prefer the engine fix: it costs less than the amendment and yields a valid Phase 1.
   - **Kernel budget:** this exceeds the 3,225 ceiling by about 10. The LOC policy is deferred to Gate M-next-3a, so the owner would need to approve this as a one-off.
2. **F8: a `scripts/m3/check_review.py` validator** for Track B (no engine change; about 40 LOC; total stays ≤ 300).
3. **F3 and F4: analyst checks** in `scripts/m3`, plus a backlog entry. Flag equilibrium runs that contain time-varying sources, and observables whose unit disagrees with the resolved variable units.
4. **Guide** (before the freeze; facts only, no investigation hints):
   - correct the claim that `source` is enforced (F6);
   - state that output samples must resolve periodic forcing, with `--min-period` (true even after fix 1a, which then becomes the refusal authors may see);
   - state that `equilibrium` is meaningful only when all inputs are constant (F3).
5. **New backlog entries:** N-15 (F1 and F2), N-16 (F3), N-17 (F4), N-18 (F5), N-19 (F6), N-20 (F8), N-21 (F9).

## 3. The architectural question: could verification and authoring be simplified?
**What the audit shows.** The audit locates the real silent-wrong risks in the **numerical and sampling layer**: output-grid quadrature, one-way refinement, a single-instant stationarity check, and unit-labelled floors. They are not in the composition grammar. Meanwhile, part of the **static authoring layer** (`lint.py`, 1,253 LOC, 39% of the kernel) produces **false refusals** (arrays, function calls in parameter expressions) to keep the checker simple. **Our verification effort is weighted towards syntax and away from numerics.**

**Phase 2 direction (my view):**
- **Strengthen the numerics:**
  - solver-integrated accumulators instead of quadrature on output samples (for example, energy integrals as added states);
  - frequency-aware grids;
  - two-way refinement;
  - dimensionally checked observables;
  - equilibrium only for autonomous models.
- **Relax the syntax:** admit component arrays, pure functions in parameter expressions, and perhaps sub-models (Gunji's earlier option 2D). The physics guarantees come from the ledgers and the refinement, not from the grammar.
- **Net effect:** the kernel likely *shrinks*, because complex static rules would be replaced by a smaller number of numeric checks.

**Not before Phase 1.**
- **Relaxing restrictions now** would change the engine under study without the evidence Phase 1 exists to collect, namely which restrictions actually cost authors.
- **Only the silent-wrong pathway (F1 and F2) justifies touching the engine now**, because it would corrupt the study's safety measurement, not just its friction measurement.
- **Everything else** is disclosed and measured.

**Debate points for Gunji:**
- **(i)** Should the guide mention the array and `sin` restrictions? A real product guide would. It costs some of the friction signal, but the refusal messages are already actionable. **I lean towards listing known restrictions in one line.**
- **(ii)** Is period/20 the right threshold, and should the guard cover non-sinusoidal pulse trains differently (a duty-cycle-limited pulse width rather than the period)?
- **(iii)** Does F9 change how M-next-2's R3a results should be described?
- **(iv)** Do you agree that F1 is a blocker? If an AC investigation in your design could plausibly hit it, the answer is yes.
