# Post-R2 Direction: Debate Synthesis for Owner Decision

- **Compiled by:** `Opus` as lead. Where this document gives Opus's own view, it is labelled as such. Everything else is reconstructed from the verbatim records below.
- **Participants:** `Opus` (`claudeAgent` / `claude-opus-5-5`, `effort=high`) and `Gemini` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`). Sol and all other instances were excluded.
- **Verbatim record:** all files are in `docs/post_r2/`.
  - Round 0, blind: `opus_r0_blind_proposal.md` (hash committed before dispatch) and `gemini_r0_blind_proposal.md`.
  - Round 1, cross-critique: `opus_r1_critique.md` and `gemini_r1_critique.md`. Each side wrote without seeing the other's critique.
  - Round 2, final positions: `opus_r2_final_position.md` and `gemini_r2_final_position.md`. Each side wrote without seeing the other's final position.
- **Status:** debate only. No implementation, no OMC runs, and no edits to frozen `physlab/`, `r2/`, `tests/` or escrow.

## 1. Agreed by both participants

1. **R2 = STOP, accepted literally (§5.5).**
   - NARROW and STRUCTURE are ineligible.
   - Any future trial is a **new owner mandate with fresh pre-registration**, not a "waiver" and not a "retest".
   - The 16 R2 families are now unblinded. They may serve only as non-qualifying regression and speed witnesses ("Track 1").
2. **Corrected diagnosis.**
   - Two STOP drivers were engineering defects:
     - Compile tax: about 93% of run time is redundant `buildModel` calls.
     - Grader and escrow defects: the `dp_lam`/`dpLaminar` mismatch, and the grader dropped `RF-TOOLCHAIN` and returned empty `affected_observables`. That empty feedback induced the `rep1 att2` sign flip.
   - One driver was an authoring omission: StopTime was missing in `T3/rev`.
   - One driver is a **genuine verification gap**. `F3/rev rep2 att1` was a spontaneous first-attempt sign error in both arms. Conservation ledgers cannot detect it by construction.
3. **Cost arithmetic.**
   - Compile-once alone brings the binding median paired ratio to **1.42–1.45×**.
   - Block T stays at **1.9–2.7×**; that gap is authoring boilerplate.
   - Opus's Round 0 estimate of 1.6–1.7× was wrong.
4. **Verdict 1 and Verdict 2 are complementary.**
   - Blind review caught 3/3 intent defects.
   - It passed 3 R-ode artifacts that failed the oracle (F4 regime ×2, X3 override ignore).
   - The deterministic kernel therefore stays, fully offline and deterministic.
5. **Add independent intent review (`G-review`) to the product's acceptance workflow, above the deterministic kernel.**
   - It reviews the prompt against the equation receipt, the observable sign chains and the assumptions.
   - A pre-acceptance catch counts as a correctness miss. This is pre-registered and never applied to R2 retroactively.
   - Its time and any repairs are charged in full, and its false refusals are gated (Gemini proposes ≤ 10%).
   - The LLM call, inputs hash and verdict are recorded in the receipt.
6. **Simplify first, from deduplication, not by gutting lint.** Realistic saving is about **250–270 LOC**:
   - (1c) `ledger.py:198-316`: replace the 17 hardcoded row-ID branches with role/connector dispatch. **This is ranked #1**: it is what blocks R3, and it falsifies the R0 claim of "zero Python for scalar domains".
   - (1a) One cached compile-once `build_and_inspect`, with runtime overrides. The `_override_source` fallback stays for the 37% of overrides with dependent parameters.
   - (1b) Slim `__multiphysics`: auto-derive `graph` and SI params; keep `source`, `assumptions`, `observables` plus `convention`, and non-SI unit checks.
   - (1d) Optional defaults for non-physical pack bounds, with asserts kept.
   - (1e) Move Tier C to `comparator.toml`.
   - Opus's 400 LOC lint target is withdrawn.
7. **Targeted fixes.**
   - StopTime lint.
   - `convention=` on observables, shown next to the compiled sign chain.
   - `literal_ok` documentation and `physlab explain`.
   - Evaluator fixes: refusal propagation, a pre-freeze validator that checks prompt symbol ⇔ override key ⇔ oracle key, and R-ode rejection of unknown override keys.
   - No new pack components yet.
8. **Governing-equation exposure (`G-eq`) becomes a core capability.**
   - Built from **compiled OMC artifacts only**, with no new dependencies, about 200–230 LOC and no extra OMC runtime.
   - View 2: the causal system from `*_info.json` (torn + residual equations, with a fail-closed schema contract test against OMC 1.27.1).
   - View 3: observable sign and alias chains from `*_init.xml`. This exposes the F3 flip in one line: `F_drive := drive.flange.f = −donor.f = +donor.flowPort.p·donor.A`.
   - Symbolic (SymPy) textbook reduction is deferred and must be numerically residual-checked if ever added.
9. **Sequencing.**
   - **M-next-1** (investigation only):
     - (a) JEE syllabus-weight census of about 30 problem types.
     - (b) Compile-once `-override` / `_init.xml` probe.
     - (c) G-eq prototype on archived builds, scored for verification and for student readability.
     - (d) LOC × mutant map.
     - (e) Mining the Sol authoring threads for in-session lint friction.
   - Then an **owner gate**, a contract freeze, **M-next-2** (implementation), and Track 1 replay.
   - Then an optional fresh **R2.1** qualification, an owner gate, and **R3** (Electrical.Analog + TranslationalEMF, then Rotational + IdealGearR2T), prioritised by the census and probed *through* the refactored physlab.
   - Opus withdrew its raw-OMC R3 probe. The R0 R3 lock is kept.
10. **Qualification design, if one is run.**
    - Counterbalanced two halves: Gemini sets and reviews while a fresh brief-only Opus session authors, then the roles swap.
    - Escrow sits outside all author worktrees.
    - Owner/human spot-check of a random sample plus every disagreement.
    - Disclose that this is a capability qualification: 0/12–16 gives a rule-of-three bound of about 19–25%, not a population rate.
    - Disclose that independence is below R2's three-model roster.
11. **LOC cap.** The deterministic kernel stays at ≤ 2,500. The G-review wrapper sits outside the kernel. If M-next-1 shows G-eq cannot fit, request a bounded revision to 2,750.

## 2. Remaining disagreements

The two participants **crossed over** in Round 2. Each moved toward the other's Round 1 argument without seeing the other move.

| # | Issue | Opus final | Gemini final | Nature |
| --- | --- | --- | --- | --- |
| D-1 | **Qualification gate** | **Q1:** keep paired `R-ode` ≤ 1.50×, with G-review applied symmetrically to both arms; the absolute metrics (median ≤ 6 min, p90 ≤ 10 min, run ≤ 15 s/phase) are secondary. *Reason:* an absolute gate is confounded by slate difficulty, and the setter chooses the slate. A paired control removes that confound. | **Q2:** absolute product gate with the same biting thresholds; Q1 is a documented fallback. *Reasons:* R2 already settled the comparator question; G-review breaks 1-LLM-vs-1-LLM symmetry; dropping R-ode cells buys 12–16 families instead of 8, which tightens the bound from about 37% to about 19%. | Genuine trade-off: **difficulty control vs statistical power and cost**. Neither side has rebutted the other's latest argument. |
| D-2 | **G-eq View 1 (declarative per-component laws)** | Display-only law cards in `allowlist.toml`, each contract-tested to reference real class variables. The info.json/init.xml views are the sole authoritative layer; the flat.mo cross-checker is dropped. | Parse `flat.mo` (compiled truth), preserving statement-level `if/elseif` blocks and collapsing aliases. This is based on Gemini's inspection of four archived flat models, which it found readable. Cards are optional annotations. | Empirical. Both participants name **M-next-1 probe (c)** as the decider. Lead note (Opus): flat.mo is compiled truth with no drift risk, so if the probe shows it is readable, Opus would accept Gemini's position. |

**Disagreements Gemini lists that are already resolved.** Gemini's Round 2 was blind to Opus's Round 2, so it still lists these items as open. In each case Opus withdrew in Gemini's direction, so they need no adjudication:
- the raw-OMC R3 probe;
- the 10/20-minute thresholds;
- the 400 LOC lint target;
- the determinism boundary.

## 3. Owner decisions required

- **OD-7: mandate.** Choose one:
  - Record "R2: STOP (accepted)" and authorize **M-next-1 (investigation only)**, with a gate afterward. Both participants recommend this.
  - Conclude and archive physlab.
  - Give other direction.
- **OD-8: manifest slimming.** This amends `OD-2: A`. Auto-derive `graph` and SI params. Re-target mutants `M3-5` and `M6-1/2/4` to G-eq + G-review, and waive the redundant SI mutant `M4-6`. Both participants recommend this. Mutants move from deterministic coverage to Verdict 2, and that shift is disclosed.
- **OD-9: G-review in the product workflow.** Pre-registered and never applied to R2. Both participants recommend it.
- **OD-10: gate choice for any future qualification. This is disputed (D-1).** The options are Q1 (paired), Q2 (absolute), or deferring the choice until after M-next-1. Opus would accept deferral: the census may show that qualification should run on a JEE-sampled multi-domain slate, and that changes the comparator question.
- **OD-11: LOC policy.** Kernel ≤ 2,500, with up to 2,750 pre-authorized only if the M-next-1 audit shows it is needed.
- **OD-12: R3 timing.** Keep the R0 lock, with R3 after R2.1 and prioritised by the census. Both participants recommend this. The owner may alternatively let the census decide whether a thermo-fluid-only R2.1 trial is skipped in favour of qualifying R3 + G-eq together. Opus raised this as a lean; Gemini has not addressed it.
