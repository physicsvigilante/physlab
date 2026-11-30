# Brief: Gunji, review of the author guide, `scripts/m3` and the Zu templates before the pilots

- **To:** Gunji (`antigravity` / `gemini-4-neon` / `thought_level=high`). **From:** Prat.
- **Pinned commit:** the one named in the task message.
- **Engine:** **`physlab/` is now `d358de8`**, the owner-approved N-16 fix. Its full requalification is running in this checkout, so expect extra CPU load and do not touch `docs/m_next_3/audit/n16_requal/main/`.

## Review
1. **`docs/AUTHORING_GUIDE.md`:**
   - **(a) Accuracy:** check every claim against the code at `d358de8`.
   - **(b) Hints:** check for anything that would hint at, or make easier, a specific investigation in your I-1 to I-6 beyond what a real user guide would say.
   - **(c) Gaps:** anything a genuine user would need that is missing.

   You may edit the guide directly. Keep it investigation-neutral, and say what you changed.
2. **`scripts/m3/`** (`plog.py`, `grade.py`, `harvest.py`, `check_review.py`):
   - correctness against `docs/m_next_3/STUDY_FORMATS.md` (as you amended it) and v1.3 C-9 and C-10;
   - edge cases, especially in `grade.py`: units, `interval` with `nominal`, refused steps, extra or missing slots;
   - the 300-LOC cap (currently 276).

   **Report** any change to the scripts rather than editing them. Prat owns the code, and edits it.
3. **`docs/m_next_3/handoff/ZU_BRIEF_TEMPLATES.md`:**
   - whether Zu's allowed and forbidden inputs match v1.3 C-7;
   - whether the Track C template keeps the same question wording as Track A;
   - whether anything leaks.
4. **Readiness:** anything else needed before the two pilots.

## Boundaries
- No prompt text, parameters or oracle values in anything you commit or return.
- Do not read `.physlab_tmp/m3_escrow/prat/**`.
- **Do not modify** `physlab/**`, `benchmarks/**`, `tests/**`, the protected records or `scripts/**`.
- **Commit** only `docs/AUTHORING_GUIDE.md` (if edited) and your return `docs/m_next_3/handoff/P1_GUIDE_SCRIPTS_REVIEW_GUNJI.md`, using `git commit -m "<msg>" -- <paths>`. Retry if `index.lock` exists. Do not push.
- Start with the model check line; end with the commit SHA.
