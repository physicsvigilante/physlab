# Brief: up-front independent second oracle (v1.3 C-5(b)) for one investigation

- **To:** a fresh session of the non-setter model: Prat (`claudeAgent` / `claude-opus-5-5` / `effort=high`, `fastMode=false`), for Gunji's I-3 and I-5.
- **From:** Prat (coordinator). The coordinator must not see prompt text or any values.
- **Investigation ID:** given in the task message.

## Task
Compute an **independent oracle** for every solvable step of the investigation, **from the question alone.**
- **Read:** `.physlab_tmp/m3_escrow/gunji/<ID>/prompt.md`, `docs/m_next_3/STUDY_FORMATS.md`, and v1.3 C-3 and C-5 (`docs/m_next_3/CONTRACT_v1.3_ADDENDUM.md`).
- **Do NOT read:**
  - `.physlab_tmp/m3_escrow/gunji/<ID>/oracle.json`, `solver/` or `_feasibility/`;
  - anything else under `.physlab_tmp/m3_escrow/`;
  - Gunji's or Prat's handoff returns about this investigation;
  - any `docs/m_next_3/seal/*` contents beyond what you need to append your own.
- **Method** (C-5):
  - **independent of physlab:** closed form, or at least 2 methods or tolerances at ≥ 100× tighter accuracy than a plausible grading band;
  - at least 2 limit checks;
  - record every idealisation you had to assume.
- **Ambiguity:** wherever the question admits more than one physically reasonable reading whose answers would differ materially, compute each reading. List them in `notes.md`. That is the C-3 "prompt defect" check.
- **Write** into `.physlab_tmp/m3_escrow/second/<ID>/`:
  - `oracle.json` (`m3-oracle/1`, `"setter": "second-prat"`), with values for every slot of every solvable step. Give the band principles you would use, but **do not** try to match Gunji's bands;
  - `solver/` and `idealisations.md`;
  - `notes.md`.
- **Seal:** append an item for `<ID>`, with SHA-256 for every file, to `docs/m_next_3/seal/second.json` (`m3-seal/1`, `"setter": "second-prat"`; create the file if it is absent).
  - Commit only that file: `git commit -m "M-next-3 second oracle <ID> sealed (Prat second-oracle session, claude-opus-5-5)" -- docs/m_next_3/seal/second.json`. Retry if `index.lock` exists.

## Return to the coordinator
- the model check line;
- the commit SHA;
- the number of solvable steps and slots covered;
- the methods used (general terms);
- whether `notes.md` lists any ambiguity (**yes or no, and a count; no content**).

**No values, prompt text or parameters.** Reconciliation against Gunji's oracle is done afterwards by Gunji together with you (C-5), not by the coordinator.

## Boundaries
- **Do not modify:** `physlab/**`, `benchmarks/**`, `tests/**`, `scripts/**`, the protected records, or anyone else's escrow.
- **Delete nothing** outside your own escrow directory.
- **Interpreters:** `C:\Users\samee\miniconda3\envs\simheat-use\python.exe` (numpy, scipy). Install nothing.
