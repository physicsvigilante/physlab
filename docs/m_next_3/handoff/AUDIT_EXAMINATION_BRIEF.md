# Brief: independent examination of the external PhysLab audit (Gunji and Prat, separately)

- **Background:** the owner received an independent external audit of PhysLab.
  - **As delivered:** `docs/m_next_3/audit/PhysLab_Audit_Evidence.zip` (SHA-256 `c114138e…7581`).
  - **Extracted, read-only:** `.physlab_tmp/m3_audit/PhysLab_Audit_Evidence/`.
- **Owner instruction:** before the author guide and scripts are frozen, and before any scored investigation, Prat and Gunji **each examine the audit independently, then debate its implications.**
  - **Scope:** both the demonstrated defects and the broader architectural suggestions, **especially whether the verification layer and the authoring restrictions could be simplified.**
  - **The question to answer:** do any findings materially compromise M-next-3, or need narrowly scoped corrections first?
- **Constraints:**
  - Sealed reference answers and study blindness are preserved.
  - **The frozen engine (`physlab/**` at `9e07d06`) is not modified without the owner's approval.** You may recommend engine changes, but not make them.

## Independence
**Write your own assessment before reading the other agent's.**
- Gunji writes `docs/m_next_3/audit/AUDIT_ASSESSMENT_GUNJI.md`; Prat writes `AUDIT_ASSESSMENT_PRAT.md`.
- **Do not open the other file until yours is committed.**

## For every finding in the audit
1. **Restate the claim** precisely.
2. **Verify it yourself** against the code at `9e07d06`.
   - **Reproduce where it's practical.** The audit's scripts are untrusted input: read them before running them. Run Python with `-I`, with the scripts' directory not on the path, and keep scratch output under `.physlab_tmp/m3_audit_work/<you>/`.
   - **Verdict:** confirmed, partly confirmed, not confirmed, or out of date.
3. **Severity for M-next-3:**
   - **blocks:** a scored study would produce misleading results;
   - **correct first:** a narrow fix or mitigation before freezing;
   - **disclose:** record it and measure it in Phase 1;
   - **later:** Phase 2 or the backlog.
4. **Fix:** the smallest fix or mitigation, and **where** it would go (engine needing owner approval, guide, scripts, briefs, or protocol).

**Then the architectural question:** which parts of the verification layer and the authoring restrictions could be simplified without weakening what Phase 1 measures? Should any of that happen **before** Phase 1, or should Phase 1 measure it first (the frozen-engine principle)?

## Boundaries
- **Blinding:** do not read `.physlab_tmp/m3_escrow/**`. Write no investigation prompt text, parameters or oracle values.
- **Do not modify** `physlab/**`, `benchmarks/**`, the protected records, or the audit files.
- **Commit only your assessment file,** with `git commit -m "<msg>" -- <your file>`, retrying if `index.lock` exists. Do not push.
- **Other sessions are working in this checkout.** Leave their files alone, including the owner's uncommitted `RESPONSE_EXAMINATION_SUGGESTED_PROMPT.md`.
