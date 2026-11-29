# M-next-1 Report: Post-R2 Investigation (Owner Gate M-next-1)

- **Milestone:** `M-next-1` (Tier 2, **investigation only**). It was authorized by OD-7 on 2026-11-29 (packet rev 8).
- **Base:** `main` @ `38be9c1`. **Zero edits to `physlab/`, `r2/`, `tests/` or `.physlab_tmp/r2_escrow/`.** All probes are scratch code. Runtime probes used pinned OMC 1.27.1 (SHA-256 `461af7f3…`) + MSL 4.1.0 in the isolated `.physlab_tmp` sandbox.
- **Participants:**
  - `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`): lead and participant; items (b), (c), (e).
  - `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`): participant; items (a), (d).
  - Each participant cross-reviewed the other's items with independent runtime and static checks.
- **Records in this directory, verbatim:**
  - `neon_a_jee_census.md`, `neon_d_coverage_map.md`, `opus_b_c_e_findings.md`
  - `opus_xreview_of_neon.md`, `neon_xreview_of_opus.md`
  - `probes/`: scripts plus small machine-readable outputs. Large build trees remain gitignored under `.physlab_tmp/m_next_1/`.
- **Evidence classes:** **[RT]** runtime, **[SI]** static inspection, **[LOG]** mined R2 authoring logs, **[EST]** estimate.

---

## 1. Findings

### (a) JEE coverage census (Neon; cross-checked by Opus)
- The census covers 45 purposive problem types across all 14 syllabus units. Chapter weights are coarse bands, and the aggregate uncertainty is ±5–7 pp **[EST]**.

| Classification | Weighted JEE share |
| --- | --- |
| **Expressible today (Wave 1)** | **≈ 19%** (15–23%). This replaces the earlier unverified "35–40%". |
| **Pure-MSL rows (R3)** | Electrical.Analog + Translational/RotationalEMF + Rotational + IdealGearR2T/IdealRollingWheel: **+≈ 27.5%**, for **≈ 46.5% total**. That is about 85% of the dynamical/network-composable JEE content. |
| **Small pure-Modelica pack primitives** | `CoulombFriction`, `RollingSlipContact`, `ElectromechanicalCapacitor`, `ThermalExpansionRod`: **+≈ 5–8%** |
| **Out of scope** | Optics, modern/nuclear, field integrals, impulses, wave PDEs, static hydrostatics: **≈ 45%** |

- **Verified MSL hazards [SI/RT]:**
  - `ExternalCombiTable1D` (external C, which `B-03` refuses) is used by Translational `SupportFriction` and `Brake`, and by Rotational `BearingFriction`, `Brake`, `Clutch`, `LossyGear` and `OneWayClutch`. `MassWithStopAndFriction` mentions it **only in a comment**: OMC flattening shows 0 externals. Opus withdrew its contrary claim.
  - `VariableCapacitor` and `VariableInductor` have no mechanical back-reaction, so they are excluded.
  - Ideal switches and diodes default to `Ron = Goff = 1e-5` and `useHeatPort = false`, and their control input is a `BooleanInput`.
  - `Resistor` natively implements R(T).
  - `TranslationalEMF` signs are `f = −k·i`.
- **Answer form:** many high-weight electrical types want a *number together with its governing equations*. That favours `equilibrium` mode plus G-eq View 1.

### (b) Compile-once (Opus; stress-tested by Neon)
- **Exactness [RT]: one compiled executable reproduces cold rebuilds bit for bit (max |Δ| = 0.0).** This holds across 4 archived models plus 6 adversarial cases Neon added. The runs covered:
  - the base grid;
  - the 10× refined grid, via a **patched `_init.xml` + `-f`**;
  - parameter perturbations via `-override`, including dependent `final` bindings, `fixed=true` start values and initial equations;
  - perturbations that shift `TerminateSimulation` or phase-change event times;
  - `equilibrium` mode (start = stop);
  - `--stop-time` changes.
- **What does not work [RT]:**
  - `-override=stepSize/tolerance` is rejected as "not found", and the run silently uses the base grid.
  - Structural parameters are refused with `It is not possible to override…`. **The current refusal regex misses that wording**; only the read-back assertion would catch it.
  - The zero-value override warning is classified as fatal.
  - **The executable is not standalone.** It needs its `*_Jac*.bin` sparsity files.
- **Bottleneck missed by the original pipeline [SI]:** `receipt.py:231` relaunches OMC Layer B on every perturbation.
- **Savings [EST], uncontended, agreed:** OMC time falls by about **50%** with no perturbations, **67–75%** with one (the median R2 phase), and **75–85%** with two or more. Neon's earlier counterfactual of a median paired ratio ≈ 1.42–1.45× remains in range.
- **Next limit:** the pure-Python ledger, which took 3.3 s on X1.

### (c) Governing-equation exposure, G-eq (Opus prototype; scored independently by Neon). **Dissent D-2 is resolved.**
- A scratch prototype rendered three views for 8 archived R2 models:
  - **View 1:** declarative laws parsed from `flat.mo`, with connection sets, flow balances and per-component laws.
  - **View 2:** the causal system the solver integrates, from `*_info.json`.
  - **View 3:** observable sign/alias chains, from `*_init.xml` + `*_info.json`.
- **Verification witness [RT]:** View 3 exposes the R2 F3/rev silent wrong in one line:

  | Attempt | View 3 chain for `F_drive` |
  | --- | --- |
  | Correct | `donor.flange.f = +donor.f = ((-donor.flowPort.p)*donor.A)` |
  | Wrong | `drive.flange.f = −donor.f = −((-donor.flowPort.p)*donor.A)` |

- **Neon's independent readability scores, mean of verification / JEE value on a 1–5 scale:**

  | View | Overall | Non-FHF models | FHF-heavy models |
  | --- | --- | --- | --- |
  | View 1 | 3.1 / 3.0 | 4/4 | 2.6/2.2, from solvable clutter |
  | View 2 | 2.4 / 1.8 | — | — |
  | View 3 | 3.9 / 3.1 | — | — |

  View 3 scores 5/4 on the F3 witness.
- **Resolution, agreed by both participants:** **View 1 (parsed `flat.mo`) and View 3 are the defaults; View 2 is an opt-in solver view.** No hand-written law cards are needed as a primary layer.
- **Mandatory renderer work:**
  - include initial equations, `fixed=true` starts and declaration bindings;
  - collapse FHF internal enthalpy and `tapT` bookkeeping;
  - strip casts and `der` helper equations;
  - fix the flow-balance classifier;
  - show all parameter values, including Integer and Boolean ones;
  - resolve `system`, `tornsystem` and `when` tags;
  - add a fail-closed `*_info.json` schema guard.
- Neon identified 6 prototype bugs, all listed in its cross-review.

### (d) Code size × mutant coverage, and OD-8 implications (Neon; re-run by Opus)
- **The mutant claims were re-run [RT].** With `verify_g_trace` stubbed out, 38/42 mutants are still caught. `M3-5` is still refused (`RF-INIT`). `M6-1`, `M6-2` and `M6-4` escape.
- **Neon's deterministic replacements were prototyped by Opus [RT]:**

  | Check | Status | Catches |
  | --- | --- | --- |
  | `A-10b` self-shorted two-port | hard error | `M3-5`, `M6-2` |
  | Observable-instance existence | hard error | `M6-4` |
  | `A-06d` unused parameter | warning | `M6-4` |

  - False positives: 0/10 valid controls and 0/66 archived R2 models once `A-06d` is a warning. As a hard error, `A-06d` flagged `t_stop` in X2/rev.
- **OD-8 verification-coverage result:**
  - **41/42 mutants stay deterministic:** 38 as-is and 3 re-targeted (`M4-6` is waived to SI-typed auto-derivation plus `--unitChecking`).
  - **1/42 moves to Verdict 2:** `M6-1`, the chamber-heating swap. G-eq View 1 plus G-review covers it; G-trace only ever caught it as copy-paste drift.
  - **0 are lost.**
  - **Disclosed residual:** a non-SI prompt value (e.g. °C or kPa) whose `Param` entry the author omits is only partly caught deterministically, through the T ≥ 150 K bounds. The rest falls to G-review.
- **Code budget [EST]:**
  - Realistic simplification saves only **≈ 100–135 LOC**, not the 250–270 estimated during the debate.
  - Projected kernel after M-next-2 with the agreed scope: **≈ 2,700–2,760 LOC**. That is Neon's E1 table (2,658), adjusted for the G-eq renderer at 240–280 LOC and Opus's extra items (≈ +15–35).
  - **The 2,500 cap is exceeded, and the upper end touches the OD-11 conditional ceiling of 2,750** (see §3, OD-14).

### (e) Authoring friction (Opus; audited by Neon)
- **Data:** 58 Sol R-mo authoring sessions in local logs (53 mapped to families) with 148 self-check calls **[LOG]**.
  - **30 failed self-checks occurred in 21 sessions. All were repaired before submission**, which is why graded receipts show zero refusals.
  - **0 natural physics, datum, initialization or conservation catches.**
- **Causes, by disjoint split:**

  | Cause | Failed self-checks |
  | --- | --- |
  | Tooling bugs only | 16 |
  | Bug + ceremony | 3 |
  | Ceremony only (manifest `Param` trace values, `unit=` attribute bans, unit vocabulary) | 11 |

- **Three tooling bugs refuse valid models; all were reproduced [RT]:**
  1. `registry.eval_expr` parses expressions with Python `ast`, so a Modelica identifier named `lambda` (the natural mirror of MSL `Medium.lambda`) raises `SyntaxError`. This surfaces as an `A-08` "must be positive" refusal.
  2. `physlab.cli --allow-pack` does not load the pack sources in `check`, and Neon found the same bug in `simulate` and `equilibrium`. It concentrates in Blocks T and X, where the authoring gap is largest.
  3. The tokenizer rejects a UTF-8 BOM.

---

## 2. Joint recommendations for the M-next-2 contract (both participants)

1. **P0 false-refusal fixes.** These are small and need no decision:
   - keyword-safe `eval_expr`;
   - `--allow-pack` loading the pack in all three CLI commands;
   - BOM acceptance;
   - unit vocabulary (e.g. `W/(m2.K)`);
   - admitting `unit=` on top-level parameters.
2. **Compile-once runner (1a).**
   - One OMC launch covers Layer B and `buildModel`.
   - The compiled runtime bundle (`.exe`, `_init.xml`, `_info.json`, `flat.mo`, `*_Jac*.bin`) is cached by content, keyed on (effective source, model, pack, OMC and MSL SHAs, compile flags, schema version), and published atomically.
   - Refinement uses a patched `_init.xml`; perturbations use `-override`.
   - No Layer-B relaunch for changeable-parameter perturbations.
   - Fail closed on `isValueChangeable="false"` and on `It is not possible to override`.
   - Keep the read-back assertions, and keep an explicit policy for zero-value overrides.
3. **Ledger role/connector dispatch (1c).** This replaces the 17 hardcoded row-ID branches.
4. **OD-8 manifest slimming.**
   - Auto-derive `graph` and SI parameters.
   - Keep `source`, `assumptions`, `observables` + `convention`, `instances` tags, and `A-12b` on authored non-SI `Param` entries.
   - Add the `A-10b` and observable-existence hard errors and the `A-06d` warning.
   - Re-target or waive mutants as tabulated, and use the 66 archived R2 models as a standing false-positive corpus.
5. **Pack bound defaults (1d), `comparator.toml` isolation (1e, option E1), StopTime lint, `physlab explain`.**
6. **G-eq.**
   - Add `physlab/equations.py` and a `physlab equations` command, with the equations in the receipt.
   - View 1 + View 3 by default, View 2 opt-in, all renderer fixes, and the schema guard.
7. **G-review (OD-9).**
   - An independent intent review sits above the deterministic kernel. It reads the prompt, View 1 and View 3, and the assumptions.
   - Its record is hashed into the receipt, its time is charged in full, and its false-refusal rate is measured.
   - It sits outside the kernel LOC cap.
8. **Regression witnesses:**
   - 66/66 R1 tests;
   - the re-targeted mutant battery (41/42 deterministic);
   - compile-once bit-identity tests;
   - the F3 sign-chain witness;
   - the R2 archive replay, which is non-qualifying (Track 1).

## 3. Decisions for the owner

| ID | Decision | Participant positions |
| --- | --- | --- |
| **OD-8 (final)** | Accept slimming on the demonstrated coverage: 41/42 deterministic, 1/42 moves to Verdict 2 (`M6-1`), 0 lost, plus the disclosed non-SI omission residual. | **Both recommend accepting.** |
| **OD-12 (reconsider)** | Include **R3a** (Electrical.Analog + TranslationalEMF + BooleanStep, about 15 rows, with switch and diode contract clauses) in M-next-2 as a **second slice after 1c + G-eq pass regression**, or keep M-next-2 Wave-1 only. | **Both see a strong case for including it.** Neon: it doubles JEE coverage (≈ 19% → ≈ 38%) and tests the multi-domain claim. Opus: a ledger refactor qualified only on Wave-1 domains cannot demonstrate its own purpose, and "zero Python for R3" is a hypothesis to qualify, not a given. It bends the R0 lock, so it is the owner's call. |
| **OD-13: M-next-2 authorization** | Authorize the M-next-2 contract drafting and freeze, with non-author contract review, then implementation per §2. | Both recommend this. A contract freeze precedes code. |
| **OD-14: LOC** | The projection of about 2,700–2,760 may touch 2,750. Options: (i) allow up to 2,750 and keep G-eq View 2 opt-in *outside* the kernel cap if needed; (ii) raise the conditional ceiling to about 2,850; (iii) trim G-eq scope. | Opus leans to (i). Neon has not yet stated a position on this specific option. |
| **OD-10: qualification gate (still deferred)** | Q1 (paired against R-ode) or Q2 (absolute). | No new evidence on this axis. Recorded positions: Opus favours Q1 (controls for slate difficulty), Neon favours Q2 (statistical power and cost). Both suggest deciding it at the **M-next-2 contract freeze**, because slate composition depends on OD-12. |

**Stop point:** Owner Gate M-next-1. **No production implementation has started.**
