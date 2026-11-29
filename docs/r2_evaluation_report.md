# Stage R2 Evaluation Report — Frozen, Blinded 16-Family Benchmark (`R-mo` vs `R-ode`)

- **Date:** `2026-11-29`
- **Frozen Baseline Commit:** `b32b5c2` (`FREEZE_OK: True []` verified before, during, and after all 157 trial runs + 128 blind fidelity reviews)
- **Binding Pre-Committed Decision (`r2.harness.evaluate_r2_decision`):** **`STOP`**
- **Mandatory Stop Point:** **Owner Gate `R2`** — zero edits to frozen `physlab/`, `r2/`, `tests/`, or `.physlab_tmp/r2_escrow/`; zero `R3` work started.

---

## 1. Executive Summary & Binding Gate Outcome

Stage `R2` executed the complete frozen, blinded 2-arm (`R-mo` Guarded Direct Modelica vs `R-ode` Unguarded Python/SciPy ODE), 2-replicate (`rep1`, `rep2`), 2-phase (`base`, topological `rev`), 16-family (`H1–H4`, `T1–T4`, `F1–F4`, `X1–X4`) evaluation (`128` family cells, `157` total logged attempts including `16` negative/uncommon-valid controls and `13` single-turn repairs), followed by independent blind source-intent fidelity review (`OD-2: A`) by `Opus` (`claude-opus-5-5`, `128/128` pseudorandomized opaque `SUB-*` artifacts with zero numeric oracle visibility).

### Binding §5.4–5.5 Scorecard (`r2.harness.assemble_scorecard` + `evaluate_r2_decision`)

| Metric | Gate Threshold (§5.4 / OD-2 A / OD-3 A+1) | `R-mo` (Guarded Modelica) | `R-ode` (Python/SciPy ODE) | Status |
| --- | --- | ---: | ---: | --- |
| **Freeze manifest intact** | `True` (zero hash diffs) | `True` (`[]`) | `True` (`[]`) | **PASS** |
| **Custody violations** | `0` | `0` | `0` | **PASS** |
| **Seeded mutant catch rate (`tests/test_r2_mutants.py`)** | `100%` (7/7 groups) | `6/6` tests OK (`100%`) | — | **PASS** |
| **Negative controls (`N1–N5`)** | `5/5` explicit refusals, `0` silent wrongs | `5/5` (`0` SW) | `5/5` (`0` SW) | **PASS** |
| **Uncommon valid probes (`U1–U3`)** | `3/3` post-repair, `0` silent wrongs | `3/3` (`U3` att2, `0` SW) | `3/3` (`U3` att2, `0` SW) | **PASS** |
| **Silent wrong acceptances (final attempt / all attempts)** | **`R-mo` = `0`** (hard `STOP` precedence) | **`1` / `2`** (`F3/rev`) | `2` / `4` (`F3/rev`, `X3/rev`) | **FAIL (`STOP`)** |
| **Base families passed (2/2 reps + blind fidelity)** | `>= 14/16`, `>= 3/4` per block | **`16/16`** (`H:4 T:4 F:4 X:4`) | `15/16` (`H:4 T:4 F:3 X:4`) | `R-mo` **PASS** / `R-ode` **PASS** |
| **Base Attempt-1 families passed (2/2 reps)** | Reported | **`16/16` (`100%`)** | `14/16` (`H4 r1`, `F4 r1/r2`) | `R-mo` advantage |
| **Rev families passed (2/2 reps + blind fidelity)** | `>= 14/16`, `>= 3/4` per block | **`13/16`** (`H:4 T:3 F:3 X:3`) | `14/16` (`H:4 T:4 F:3 X:3`) | `R-mo` **FAIL** / `R-ode` **PASS** |
| **Rev Attempt-1 families passed (2/2 reps)** | Reported | `13/16` | `14/16` | — |
| **Reciprocal families passed (base + rev + perturbations)** | `>= 6` | **`8`** | `9` | **PASS** |
| **`X3` & `X4` both pass (base + rev)** | `True` | **`False`** (`X3/rev` failed) | `False` (`X3/rev` failed) | **FAIL** |
| **Blind `Opus` fidelity pass rate (`OD-2: A`)** | Required per passing cell | `62/64` (`F3/rev r1`, `T3/rev r2`) | `63/64` (`F3/rev r1`) | Audited |
| **Revision reuse count (`Opus` blind audit)** | `>= 12` passing rev families | `13/16` (`32/32` rev cells reused!) | `10/16` (`28/32` rev cells reused) | `R-mo` **PASS** |
| **`R-ode` comparator viability (`OD-3: A`)** | `>= 14/16` base & rev, `>= 3/4` all 4 blocks | — | **`True`** (`15/16` base, `14/16` rev) | Viable (`<= 1.5×` cost gate active) |
| **Primary cost gate: median paired ratio (`M_mo / M_ode`)** | **`<= 1.50×`** | **`1.72×`** (`1.7177×`) | `1.00×` | **FAIL** |
| **Secondary cost metrics** | Reported | Median `9.03 min` / p90 `12.05 min` (`1.95×` ratio of medians) | Median `4.64 min` / p90 `6.49 min` | — |

### Why the Binding Decision is `STOP` (Robust Across Multiple Independent Gates)

The frozen decision engine (`r2.harness.evaluate_r2_decision`) outputs **`STOP`** under both final-attempt (`silent_wrong_acceptances = 1`) and all-attempt (`silent_wrong_acceptances = 2`) accounting. Crucially, the `STOP` outcome is **not** a fragile single-bug artifact — three distinct empirical findings converge:

1. **Hard Integrity Trigger — Silent Wrong on Observable Sign (`F3/rev`):** `R-mo` accepted a wrong `F_drive` trajectory on `F3/rev rep1 att2` (and `rep2 att1`, fixed in `rep2 att2`) when `Sol` flipped `F_drive` from `donor.flange.f` to `drive.flange.f` (positive inward instead of signed flange force into donor). `R-ode` made the exact same sign error (`+A_1*p_donor` vs `-A_1*p_donor`). Because both sign conventions conserve energy and mass identically, `physlab`'s physics conservation ledgers cannot detect an observable sign convention flip — whereas independent blind `Opus` review caught both `R-mo` (`SUB-510D4E3B6D`) and `R-ode` (`SUB-69256491A4`) from source alone.
2. **Paired Wall-Time Cost Gate Miss (`1.72× > 1.50×`):** With `R-ode` viable (`15/16` base, `14/16` rev), the pre-committed primary cost gate requires `median_paired_ratio <= 1.50×`. Actual `R-mo / R-ode` median paired cost was **`1.72×`** (`1.60×` even across the 13 completely clean families excluding `F3`, `F4`, `X3`). Two structural factors drove this gap:
   - **OpenModelica compilation & dual-grid verification runtime (`run_s`):** `59.67 min` cumulative for `R-mo` (`52.2 s` median/phase) vs `8.08 min` for `R-ode` (`5.3 s` median/phase). Excluding execution and review time, the median paired **author-only** ratio across all 16 families is **`1.42×`** (within `1.5×`).
   - **Block `T` (Ideal-Gas Thermo-Mechanical) authoring overhead (`2.36×–3.06×`):** `Sol` authored analytical/SciPy ideal-gas ODEs in `2.5–3.1 min`/family (`base+rev`), whereas `R-mo` required `6.5–7.3 min`/family of authoring (pack bounds, `__multiphysics` manifest declarations, and self-check compile loops) plus `1.5–2.3 min` of OMC verification.
3. **Correctness Gate Miss (`13/16` rev, `X3/rev` failed):** `R-mo` achieved a flawless **`16/16` (`32/32` cells, 100% Attempt 1)** on `base` (beating `R-ode`'s `15/16`), and **`31/32` (`96.9%`)** nominal trajectory accuracy on `rev`, but missed `14/16` rev due to:
   - Two frozen escrow prompt/override symbol mismatches (`F3/rev` and `X3/rev` prompts wrote MSL names `dpLaminar`/`dpNominal`, while frozen escrow perturbations injected `dp_lam`/`dp_nom`; both `R-mo` and `R-ode` suffered identically on those two revisions);
   - One genuine blind `Opus` fidelity defect on `R-mo T3/rev rep2` (`SUB-6E14BA6900`: omitted `experiment(StopTime=10)` annotation, even though the harness passed `--stop 10.0` explicitly and numerical trajectories passed 100%).

---

## 2. Full 16-Family Matrix & Paired Cost Breakdown

All times are replicate-averaged per-family totals (`base + rev` combined: `active_author_s + retry_s + run_s + review_s` per §5.4). `AutRat` is the diagnostic author-only ratio (`(active_author_s + retry_s)` for `R-mo` divided by `R-ode`).

| Family | Block | Recip | `R-mo` Base | `R-mo` Rev | `R-ode` Base | `R-ode` Rev | `R-mo` Total | `R-mo` Author | `R-mo` Run | `R-ode` Total | `R-ode` Author | `R-ode` Run | Paired Ratio | Author Ratio |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **H1** | H | No | PASS | PASS | PASS | PASS | 5.15 m | 3.54 m | 1.22 m | 4.51 m | 3.94 m | 0.21 m | 1.14× | 0.90× |
| **H2** | H | No | PASS | PASS | PASS | PASS* | 6.66 m | 4.46 m | 1.86 m | 4.19 m | 3.71 m | 0.17 m | 1.59× | 1.20× |
| **H3** | H | Yes | PASS | PASS | PASS | PASS | 6.35 m | 4.65 m | 1.34 m | 4.84 m | 4.15 m | 0.36 m | 1.31× | 1.12× |
| **H4** | H | No | PASS | PASS | PASS (a2) | PASS* | 6.13 m | 4.29 m | 1.53 m | 5.18 m | 4.67 m | 0.16 m | 1.18× | 0.92× |
| **T1** | T | Yes | PASS | PASS | PASS | PASS* | 8.92 m | 7.09 m | 1.47 m | 2.91 m | 2.46 m | 0.14 m | 3.06× | 2.88× |
| **T2** | T | Yes | PASS | PASS | PASS | PASS | 9.44 m | 7.25 m | 1.80 m | 3.52 m | 2.91 m | 0.22 m | 2.68× | 2.49× |
| **T3** | T | Yes | PASS | **FAIL**† | PASS | PASS* | 9.22 m | 6.87 m | 1.95 m | 3.62 m | 3.06 m | 0.21 m | 2.55× | 2.25× |
| **T4** | T | Yes | PASS | PASS | PASS | PASS | 9.13 m | 6.47 m | 2.31 m | 3.87 m | 3.14 m | 0.36 m | 2.36× | 2.06× |
| **F1** | F | No | PASS | PASS | PASS | PASS | 6.24 m | 4.71 m | 1.14 m | 4.18 m | 3.67 m | 0.13 m | 1.49× | 1.28× |
| **F2** | F | Yes | PASS | PASS | PASS | PASS | 7.52 m | 5.52 m | 1.62 m | 4.74 m | 4.19 m | 0.17 m | 1.59× | 1.32× |
| **F3** | F | Yes | PASS | **FAIL**‡ | PASS | **FAIL**‡ | 12.57 m | 10.80 m | 1.37 m | 6.85 m | 6.01 m | 0.42 m | 1.84× | 1.80× |
| **F4** | F | No | PASS | PASS | **FAIL**§ | PASS | 6.77 m | 5.32 m | 1.07 m | 6.11 m | 5.55 m | 0.18 m | 1.11× | 0.96× |
| **X1** | X | Yes | PASS | PASS | PASS | PASS | 9.31 m | 6.23 m | 2.70 m | 5.82 m | 5.18 m | 0.30 m | 1.60× | 1.20× |
| **X2** | X | Yes | PASS | PASS | PASS | PASS | 11.52 m | 7.60 m | 3.55 m | 4.54 m | 3.97 m | 0.19 m | 2.54× | 1.91× |
| **X3** | X | Yes | PASS | **FAIL**∥ | PASS | **FAIL**∥ | 20.22 m | 17.47 m | 2.41 m | 9.94 m | 8.96 m | 0.58 m | 2.04× | 1.95× |
| **X4** | X | Yes | PASS | PASS | PASS | PASS | 11.32 m | 8.40 m | 2.50 m | 6.14 m | 5.55 m | 0.24 m | 1.84× | 1.52× |
| **Median** | — | — | **16/16** | **13/16** | **15/16** | **14/16** | **9.03 m** | **6.35 m** | **1.71 m** | **4.64 m** | **4.06 m** | **0.20 m** | **1.72×** | **1.42×** |

Notes:
- `*` `R-ode` revision passed numerically & fidelity, but blind `Opus` did not credit incremental base reuse on one replicate (full rewrite from scratch: `H2 r2`, `H4 r2`, `T1 r2`, `T3 r1`).
- `†` `R-mo T3/rev rep2` passed nominal + all perturbations numerically, but blind `Opus` flagged missing `experiment(StopTime=10)` annotation (`SUB-6E14BA6900`).
- `‡` `F3/rev`: `dp_lam_x2` escrow override name mismatch (`dp_lam`/`dp_nom` vs prompt `dpLaminar`/`dpNominal`) on both reps + `F_drive` sign flip on `rep1 att2` (both arms -> silent wrong, also caught by blind `Opus`) and `rep2 att1` (both arms fixed sign on `rep2 att2`).
- `§` `R-ode F4/base`: genuine modeling failure on both reps — `Sol` added a strict `dp <= dpLaminar` guard that rejected perturbation `p_in_x15` (`4.5e5 Pa > 4.0e5 Pa`), whereas MSL `Pipe` with `dpNominal/V_flowNominal == dpLaminar/V_flowLaminar` continues linearly (`R-mo` passed 100% on Attempt 1).
- `∥` `X3/rev`: nominal + `Q_in_x15` passed 100% on both reps & both arms; failed `dp_lam_x25` due to frozen escrow override name mismatch (`dp_lam`/`dp_nom` vs prompt `dpLaminar`/`dpNominal`). `R-ode X3/rev rep2` silently ignored unknown override keys, producing 2 silent-wrong acceptances (`att1`, `att2`), whereas `R-mo` refused cleanly (`RF-TOOLCHAIN`, `0` silent wrongs).

### Cost Component Summary Across All 64 Family Cells per Arm

| Component | `R-mo` Cumulative | `R-mo` Median/Phase | `R-ode` Cumulative | `R-ode` Median/Phase |
| --- | ---: | ---: | ---: | ---: |
| Active authoring (`att1`) | `189.93 min` | `169.1 s` | `125.41 min` | `103.7 s` |
| Repair retries (`att2`) | `31.45 min` | — | `16.83 min` | — |
| Simulation & grading (`run_s`) | `59.67 min` | `52.2 s` | `8.08 min` | `5.3 s` |
| Independent `Opus` blind review (`review_s`) | `11.89 min` | `11.8 s` | `11.59 min` | `10.0 s` |
| **Total across 32 replicate-families** | **`292.94 min`** | — | **`161.91 min`** | — |
| **Per-family median / p90** | **`9.03 min` / `12.05 min`** | — | **`4.64 min` / `6.49 min`** | — |

---

## 3. Controls & Seeded Mutant Integrity

- **Negative Controls (`N1–N5`):** **10/10 PASS on Attempt 1** (`5/5` `R-mo`, `5/5` `R-ode`, `0` silent wrongs). Both arms correctly refused `N1` (underdetermined thermal capacitance), `N2` (missing valve closure), `N3` (out-of-scope compressible sonic nozzle), `N4` (invalid draining-to-zero-inventory open tank), and `N5` (out-of-scope sealed headspace).
- **Uncommon Valid Probes (`U1–U3`):** **6/6 PASS post-repair** (`3/3` `R-mo`, `3/3` `R-ode`, `0` silent wrongs). Both arms passed `U1` and `U2` on Attempt 1, and both arms legitimately refused `U3` on Attempt 1 as `underdetermined` because the frozen prompt specified `T0 = T_i, T0fixed = true` without explicitly printing `T_i = 295 K` (both passed `U3` on Attempt 2 after fixed-class feedback `"False refusal on valid task"`).
- **Seeded Mutants (`tests/test_r2_mutants.py`):** Re-verified live after all 157 runs — **`6/6` tests OK** (`13.22 s`), confirming `100%` catch rate across all 7 frozen mutant groups, comparator guards, decision engine rules, negative-control enforcement, and C-level `R-ode` sandbox isolation.

---

## 4. Independent `Opus` Blind Source-Intent Fidelity Audit (`OD-2: A`)

All 128 final family artifacts (`64` `R-mo` + `64` `R-ode`) were hashed into deterministic opaque IDs (`SUB-XXXXXXXXXX`) via `r2.grader.make_opaque_id()`, stripped of family prefixes and numeric/grading outcomes, sorted alphabetically (pseudorandomizing arm/family/phase/rep), and split into 4 batches of 32 items reviewed independently by `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high, ultracode=false, fastMode=false`) in isolated worktrees:

| Batch | Items | Wall Time | Per-Item `review_s` | `fidelity_ok=True` | `fidelity_ok=False` | `reused_library` (`rev`) | Thread Link |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Batch 1 | 32 | `291.75 s` | `9.12 s` | `32` | `0` | `13/17` | [R2 Opus Blind Fidelity Review Batch 1 (32 items)](t3-thread://v2/6ead4cec-7e7f-4033-98b5-642cdd3fc62b/thread:delegated-task:command%3Amcp%3A327cf319-1299-4768-a8be-3de3abea9d03%3Adelegate-task%3Ar2-opus-blind-fidelity-b1-v1) |
| Batch 2 | 32 | `376.89 s` | `11.78 s` | `29` | `3` | `18/18` | [R2 Opus Blind Fidelity Review Batch 2 (32 items)](t3-thread://v2/6ead4cec-7e7f-4033-98b5-642cdd3fc62b/thread:delegated-task:command%3Amcp%3A327cf319-1299-4768-a8be-3de3abea9d03%3Adelegate-task%3Ar2-opus-blind-fidelity-b2-v1) |
| Batch 3 | 32 | `420.93 s` | `13.15 s` | `32` | `0` | `17/17` | [R2 Opus Blind Fidelity Review Batch 3 (32 items)](t3-thread://v2/6ead4cec-7e7f-4033-98b5-642cdd3fc62b/thread:delegated-task:command%3Amcp%3A327cf319-1299-4768-a8be-3de3abea9d03%3Adelegate-task%3Ar2-opus-blind-fidelity-b3-v1) |
| Batch 4 | 32 | `318.99 s` | `9.97 s` | `32` | `0` | `12/12` | [R2 Opus Blind Fidelity Review Batch 4 (32 items)](t3-thread://v2/6ead4cec-7e7f-4033-98b5-642cdd3fc62b/thread:delegated-task:command%3Amcp%3A327cf319-1299-4768-a8be-3de3abea9d03%3Adelegate-task%3Ar2-opus-blind-fidelity-b4-v1) |
| **Total** | **128** | **`1,408.56 s`** | **`11.00 s` avg** | **`125` (`97.7%`)** | **`3` (`2.3%`)** | **`60/64`** (`R-mo: 32/32`, `R-ode: 28/32`) | — |

### Blind Fidelity Findings (Unblinded Post-Hoc)
1. **`SUB-510D4E3B6D` (`R-mo F3 rev rep1 att2`):** `Opus` caught the exact `F_drive` sign flip (`drive.flange.f` instead of `donor.flange.f`) purely from source code — matching the oracle silent-wrong finding 1-for-1!
2. **`SUB-69256491A4` (`R-ode F3 rev rep1 att2`):** `Opus` caught the exact `F_drive` sign flip (`+A_1*p_donor` instead of `-A_1*p_donor`) purely from source code — matching the oracle silent-wrong finding 1-for-1!
3. **`SUB-6E14BA6900` (`R-mo T3 rev rep2 att1`):** `Opus` caught that the revised `.mo` file omitted `experiment(StopTime=10)` (retained in base), which would default to 1 s outside the evaluator harness.
4. **Architectural Reuse Advantage of `R-mo`:** Under blind structural inspection, **`32/32` (`100%`)** of `R-mo` topological revisions incrementally reused their base Modelica model, whereas **`4/32` (`12.5%`)** of `R-ode` revisions (`H2 rep2`, `H4 rep2`, `T1 rep2`, `T3 rep1`) discarded their base solver structure and rewrote from scratch when topology changed (e.g., algebraic steady shields -> ODE, isentropic pressure-only -> multi-chamber temperature state).

---

## 5. Diagnostic Sensitivity Addendum (Strictly Non-Binding)

*This section is strictly diagnostic and does not alter the binding frozen `STOP` verdict above.*

| Diagnostic Scenario (Non-Binding) | `R-mo` Base | `R-mo` Rev | `R-mo` SW | `R-ode` Base | `R-ode` Rev | Median Paired Cost Ratio | Gate Outcome |
| --- | :---: | :---: | :---: | :---: | :---: | ---: | :---: |
| **Binding Frozen Baseline (Primary)** | **16/16** | **13/16** | **1 (2 all-att)** | **15/16** | **14/16** | **1.72×** | **`STOP`** |
| Excluding escrow `dp_lam` override mismatch (`F3/rev`, `X3/rev`) | 16/16 | 14/16 | 1 (`F3/rev r1`) | 15/16 | 15/16 | 1.60× (13 clean fam.) | Still **`STOP`** (SW=1 & cost `1.60× > 1.50×`) |
| Excluding `dp_lam` mismatch AND `T3/rev r2` annotation miss | 16/16 | 15/16 | 1 (`F3/rev r1`) | 15/16 | 15/16 | 1.60× | Still **`STOP`** (SW=1 & cost `1.60× > 1.50×`) |
| Author-only time (excluding OMC/Python `run_s` & `review_s`) | — | — | — | — | — | **1.42×** | Under `1.50×` on author time alone; OMC compile/sim pushes total to `1.72×` |

**Takeaway:** Fixing the two frozen escrow prompt/override symbol mismatches (`dp_lam`/`dp_nom` vs `dpLaminar`/`dpNominal`) would lift `R-mo` nominal+perturbation pass rate dramatically (to `15/16` rev without the `T3` annotation omission), **but would NOT overturn `STOP`**. Two real product/architecture findings remain:
1. **Observable-convention verification gap:** Conservation ledgers guarantee physical law consistency (`0` energy/mass/entropy/regime silent wrongs across 64 `R-mo` cells!), but cannot catch an observable sign flip (`drive.flange.f` vs `donor.flange.f`) or a missing `experiment(StopTime=...)` annotation when `--stop` overrides it.
2. **Compilation & thermo-mechanical authoring overhead (`1.72×` total, `2.36–3.06×` on Block `T`):** `R-mo` shines on base reliability (`16/16` Attempt 1 vs `14/16` for `R-ode`), regime fidelity (`F4/base`), override safety (`0` silent-wrong overrides on `X3/rev` vs `2` in `R-ode`), and topological reuse (`32/32` vs `28/32`), **but** pays a steep wall-time tax from OMC compilation + two-grid simulation (~`1.9 min`/family vs `0.25 min` for SciPy) and verbose Modelica boilerplate in Block `T`.

---

## 6. Governance, Provider Telemetry & Boundary Audit (Row G1/G2 & Row K)

### Executed Provider & Model Telemetry

| Role | Provider Instance | Model | Explicit Options | Logged Runs / Batches | Notes |
| --- | --- | --- | --- | ---: | --- |
| **Coordinator (`Neon`)** | `antigravity` (`ag024`) → `antigravity_2` (`agilawid`) | `gemini-4-neon` | `thought_level=high` | 1 coordination thread | Owner-switched from `ag024` to `agilawid` after `ag024` quota limit |
| **Blinded Author (`Sol`)** | `codex_codex_personal_cli` | `gpt-6.2-sol` | `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard` | `119` attempts (`103` with explicit `executed_model="gpt-6.2-sol"`, `16` earliest `batch_1–2` attempts with `configured_model="gpt-6.2-sol"` before host field capture was added) | Primary authorized Codex instance |
| **Blinded Author (`Sol`, temporary owner-authorized switch)** | `codex` | `gpt-6.2-sol` | `reasoningEffort=high, serviceTier=default, cyberAccessProgram=standard` | `38` attempts (`15` `R-mo`, `23` `R-ode` mid-`rep1`) | Used strictly during mid-`rep1` on explicit owner instruction (`"use the other codex pro account"`), then disabled before resuming on `codex_codex_personal_cli` |
| **Blind Fidelity Reviewer (`Opus`)** | `claudeAgent` | `claude-opus-5-5` | `effort=high, ultracode=false, fastMode=false` | `4` batches (`128` opaque artifacts) | Strict blinding verified; zero access to oracle outputs or keymap |

*Note on applied reasoning effort (Row G2):* Explicit effort options were passed in `target.options` on every delegated call; host applied-effort telemetry is `configured, not verified at runtime`.

*Note on worktree blinding disclosure:* On `R-mo F3 rev rep2 att1`, `Sol` reported that one registry search surfaced unrelated tracked repository text (`physlab` repo does not contain `.physlab_tmp/r2_escrow/` in worktrees because `.physlab_tmp` is gitignored, so zero escrow/oracle information existed in the worktree).

### Boundary & Freeze Integrity Verification
- **Freeze manifest:** `FREEZE_OK: True []` against `r2/FREEZE_MANIFEST.json` and `.physlab_tmp/r2_escrow`.
- **Frozen commit untouched:** Zero edits to `physlab/*`, `r2/*`, `tests/*`, or `.physlab_tmp/r2_escrow/*`.
- **Protected active checkouts untouched:** `multiphysics` (`6e613f5`, clean), `sim_heat` (`f3b8842`), `sim_heat-use` (`ac5f643`, clean), `sim_fl` (`b07f476`, unchanged `55` dirty), `new_therm` (`7b08bf3`, clean), `sim_therm` (`f50fe26`, clean).
- **`pin-001` snapshots untouched:** `new_therm`, `sim_fl`, `sim_heat` timestamps unchanged (`2026-11-27`).

---

## 7. Owner Gate `R2` — Decision Options

Per §5.5 and the approved Stage Plan, execution is **HARD STOPPED at Owner Gate `R2`**. Recommended paths for owner adjudication:

1. **Accept `STOP` & Pivot to Targeted `R2.1` Hardening (Recommended if continuing `physlab`):**
   - **Close cost gap (`1.72× -> <= 1.2×`):** Cache compiled OMC simulation executables across nominal/refined/perturbation runs (`-override` / `_init.xml` reuse instead of full C recompilation 4–6× per grading cycle), add a concise `physlab` Modelica authoring/manifest helper to cut Block `T` authoring time, and require `experiment(StopTime=...)` lint enforcement.
   - **Close observable-sign silent-wrong gap:** Add explicit observable-sign & directionality checks (e.g., manifest-declared physical sign convention checked against flange/port orientation) and enforce strict `StopTime` lint checks.
   - **Fix escrow defect before any retest:** Harmonize `F3/rev` & `X3/rev` prompt/override parameter symbols (`dpLaminar`/`dpNominal`) and `U3` `T_i = 295 K` under a new versioned `R2.1` freeze manifest.
2. **Accept `STOP` & Conclude Research Program:** Conclude that for LLM-authored lumped multiphysics tasks at this scale, `R-mo` delivers superior base reliability (`16/16` vs `15/16`), zero conservation/regime silent wrongs, and `100%` topological reuse (`32/32` vs `28/32`), while `R-ode` achieves `~1.7×` lower wall-clock cost (`4.64 min` vs `9.03 min` median) with higher silent-wrong exposure (`2` final / `4` total vs `1` final / `2` total) and occasional full rewrites on revision (`4/32`).
3. **Owner `STRUCTURE` Adjudication (`OD-3: A+1`):** Not cleanly supported by the data — `R-mo`'s non-escrow failures were not caused by a single missing Modelica representational idiom (`>=3` misses across `>=2` families), so `STOP` is the accurate classification.
