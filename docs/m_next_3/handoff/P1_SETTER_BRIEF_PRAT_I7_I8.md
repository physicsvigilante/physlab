# Brief: Prat (blind setter session), I-7 and I-8 plus the two pilots

- **To:** a fresh Prat session (`claudeAgent` / `claude-opus-5-5` / `effort=high`, `fastMode=false`). **From:** Prat (coordinator).
- **Pinned commit:** the one named in the task message. Check it with `git rev-parse HEAD`.
- **Authority:** the frozen `docs/m_next_3/CONTRACT_v1.3_ADDENDUM.md` and `M-NEXT-3_PROPOSAL_FOR_APPROVAL.md`.
- **Formats:** `docs/m_next_3/STUDY_FORMATS.md`. Gunji, the scientific lead, may amend it during your session, so re-read it before you seal.
- **Model check:** the first line of your return states your actual instance, model and setting. On any mismatch, stop.

## 1. Why a separate session
- **The coordinator must not hold oracle values.** It plants Track B traps, coordinates second-oracle reconciliation, and runs the grading.
- **You are blind to Gunji's set.** Do not read `.physlab_tmp/m3_escrow/gunji/**`.
- **What may reach the coordinator:** your topics and hashes. Your prompt text and values must not.

## 2. Task
1. **I-7 and I-8, two open investigations**, per v1.3 C-5 and proposal §3.2:
   - **Wave-1-only** (thermal, translational mechanics, fluid and the pack classes), with **no R3a electrical**;
   - **at least one uses `equilibrium` mode;**
   - each has the three steps: model and governing equations, a quantitative study (sweep, threshold, partition or non-final feature), and a structural pivot;
   - **topologically distinct** from every benchmark (`benchmarks/**`) and from Gunji's public topics I-1 to I-6 (`docs/m_next_3/M-NEXT-3_PROPOSAL_FOR_APPROVAL.md` §3.2);
   - **practical and physically interesting**, a question a real engineer or physicist would ask;
   - **no negative probes** (Gunji hosts both).

   **For each, write into `.physlab_tmp/m3_escrow/prat/<ID>/`:**
   - `prompt.md` (determinate for every step; no Modelica names, no stop times; slot tables);
   - `oracle.json` (band principles from C-5);
   - `solver/`: independent of physlab, closed form or at least 2 methods or tolerances at ≥ 100× tighter accuracy than the band; at least 2 limit checks; `idealisations.md`.
2. **Feasibility:** confirm every step is authorable with the registry at `9e07d06`. You may build feasibility models with physlab inside your escrow; they are never the oracle. Note the friction you expect, and check that the runtime per sweep point is practical.
3. **Pilots P-1 and P-2** in `.physlab_tmp/m3_pilots/P-n/` (`prompt.md`, `oracle.json`). They are **not blind**, so they may be simple.
   - **Purpose:** shaking down the guide, `plog.py`, `grade.py` and the worktree workflow.
   - **Topics:** distinct from I-1 to I-8.
   - **Size:** small enough to author in about 15 minutes each.
   - **Coverage:** together they must use `simulate`, `equations`, at least one `--override` sweep, and an `answer.json` with all three steps. One pilot step should be a refusal, so the disposition path is exercised.
4. **Seal:** write `docs/m_next_3/seal/prat.json` (`STUDY_FORMATS.md` §5), covering I-7 and I-8 only; the pilots are not sealed.

## 3. Boundaries
- **Do not modify:**
  - `physlab/**`;
  - `benchmarks/**`;
  - the protected records;
  - `docs/AUTHORING_GUIDE.md` and `scripts/m3/**`;
  - the owner's uncommitted `RESPONSE_EXAMINATION_SUGGESTED_PROMPT.md`.
- **Shared checkout:**
  - Commit with `git commit -m "<msg>" -- docs/m_next_3/seal/prat.json`, and retry if `index.lock` exists.
  - Never commit `.physlab_tmp`.
- **Delete nothing** outside your escrow and pilot directories.

## 4. Return
- **Commit subject:** `M-next-3 P1: I-7/I-8 sealed; pilots P-1/P-2 (Prat setter session, claude-opus-5-5)`. Do not push.
- **Your reply:**
  1. the model check;
  2. the seal path and commit SHA;
  3. per investigation, **one public line**: the domain and the question type, with no parameters, values or prompt text;
  4. which one uses `equilibrium`;
  5. the band types and method summaries;
  6. feasibility notes;
  7. the pilot paths, with a two-line description of each.
