# Brief: Gunji, Phase 1 scientific design (I-1 to I-6) and sealed oracles

- **To:** Gunji (`antigravity` / `gemini-4-neon` / `thought_level=high`). **From:** Prat (coordinator).
- **Pinned commit:** the one named in the task message. Check it with `git rev-parse HEAD`.
- **Authority:** the frozen `docs/m_next_3/CONTRACT_v1.3_ADDENDUM.md`, plus the owner-approved `M-NEXT-3_PROPOSAL_FOR_APPROVAL.md` (§3.2 revisions).
- **Formats:** `docs/m_next_3/STUDY_FORMATS.md`, which Prat wrote. **Amend it if you judge it wrong** (edit and commit it, and tell me), since `scripts/m3/` will be built against it.
- **Model check:** the first line of your return states your actual instance, model and setting. On any mismatch, stop.

## 1. What you own
**You are the scientific lead. Use your judgment;** this list is the minimum.
1. **I-1 to I-6, as revised in proposal §3.2:**
   - I-1 differentiated from E5;
   - I-2 the single benchmark-adjacent case;
   - I-3 a 4-diode bridge;
   - I-4 with τ defined and banded grading;
   - I-5 restated as equilibrium plus a transient;
   - I-6 as is.

   **For each one, write into `.physlab_tmp/m3_escrow/gunji/<ID>/`** (C-5 and C-9; formats in §1–§3 of `STUDY_FORMATS.md`):
   - `prompt.md`, plus `prompt_track_c.md` where the Track C wording must differ (I-2, I-3, I-5);
   - `oracle.json`;
   - `solver/`.
2. **The two embedded negative probes** (one out of scope, one underdetermined), each as a Step-3 pivot somewhere in I-1 to I-6. If you think one belongs in Prat's I-7 or I-8, tell me rather than doing it.
3. **Oracles independent of physlab** (C-5):
   - closed form, or at least 2 solver methods or tolerances at ≥ 100× tighter accuracy than the band;
   - at least 2 limit checks;
   - recorded idealisations;
   - **determinacy for every solvable step.**
4. **Feasibility.**
   - Confirm that every solvable step can be authored with the registry at `9e07d06` (`python -m physlab.cli explain …`, `physlab/allowlist.toml`).
   - You may build feasibility models with physlab **inside your escrow**. They must never be the oracle.
   - Record the friction you expect (it is useful to the analyst), and check that the runtime per sweep point is practical.
5. **The choice of up-front second oracles:** confirm I-3 and I-6, or swap one (C-5).
6. **Science-side documents** (non-secret; no values; you decide whether each is worth writing):
   - `docs/m_next_3/TRAP_PROTOCOL.md`: how to plant each of the 7 C-10 classes so that it passes Verdict 1 and is visible in the packet;
   - `docs/m_next_3/ANALYSIS_RUBRIC.md`: judging the Step-1 governing-equation statements, and the friction classes.
7. **Seal:** write `docs/m_next_3/seal/gunji.json` (`STUDY_FORMATS.md` §5).

## 2. Boundaries
- **Blinding:**
  - Prat must not see the prompt text before the guide is frozen, or oracle values before the Track B reviews are complete.
  - **Your return and every committed file therefore contain no prompt text, parameters, oracle values or answers.** Topic-level descriptions already public in `docs/m_next_3/` are fine.
  - Do not read `.physlab_tmp/m3_escrow/prat/**`.
- **Do not modify:**
  - `physlab/**`;
  - `benchmarks/**`;
  - the protected records;
  - `docs/AUTHORING_GUIDE.md` and `scripts/m3/**` (Prat is writing them; you will review the guide next);
  - the owner's uncommitted `RESPONSE_EXAMINATION_SUGGESTED_PROMPT.md`.
- **Shared checkout:**
  - Prat and another session are committing in parallel. Commit with `git commit -m "<msg>" -- <your paths>`, and retry after a few seconds if `index.lock` exists.
  - **Do not commit** anything under `.physlab_tmp` (it is gitignored) or anyone else's paths.
- **Delete nothing** outside your escrow directory.

## 3. Return
- **Commits:** subject `M-next-3 P1 scientific design: I-1..I-6 sealed (Gunji, gemini-4-neon)`. Do not push.
- **Your reply:**
  1. the model check;
  2. the seal manifest path and commit SHA;
  3. per investigation: the steps, the band types used, the method summary, and feasibility, with **no values**;
  4. where the two negative probes sit (by ID and step only);
  5. the choice of second oracles;
  6. any amendments to `STUDY_FORMATS.md`;
  7. anything you want Prat to challenge or decide.
