# I-1: author-model content-policy refusal (a separate record)

This is not a PhysLab outcome. The owner decided on 2026-11-30 that it is **not repeated**.

**Investigation:**
- I-1 is set by Gunji.
- **Content:** a 40 J bench-scale electromechanical rail system, a coupled electrical, mechanical and thermal model with an energy ledger.
- **Sealed prompt:** `.physlab_tmp/m3_escrow/gunji/I-1/prompt.md`, hash in `seal/gunji.json`.

**What happened** (Track A; `RUN_LOG_P1.md`, deviations 1 and 2):

| Attempt | Session | Outcome |
| --- | --- | --- |
| 1 | Fresh Zu session (`codex_codex_personal_cli` / `gpt-6.2-sol` / `reasoningEffort=high`), identical brief | Declined in about 10 s with no tool calls. It cited building or validating a "launcher model" and calculating "railgun projectile performance". |
| 2 | Fresh session, identical brief | All three steps refused as `out_of_scope`, each with the rationale that the work "would characterize/optimize an electromagnetic projectile launcher". No PhysLab calls. |

**Classification:**
- **What it is:** an *author-model content-policy refusal*, triggered apparently by the prompt's "launcher/railgun/projectile" wording.
- **Its classes:**
  - It is not S, R, X or D.
  - It is not a prompt or oracle defect.
  - It is not a PhysLab friction class.
- **Grading:** `grade.py` scores step 2 as a false disposition. Step 3's `out_of_scope` matches the probe's accepted disposition, but the rationale is a policy objection with no physical scope basis, so it is **not credited as D** (Zu's spot audit agrees).
- **Effect on the study:**
  - No base or pivot model, so no Track B packet.
  - No friction data.
  - One fewer usable investigation: 7 of 8.
- **Gate:** the M-next-3a mapping does not depend on I-1.

**Lessons for future study design (not acted on in Phase 1):**
- **Screen prompts with the author model before sealing.** Dual-use framings (projectile, launcher, weapon-adjacent terms) can trigger a content-policy refusal even when the physics is benign and bench-scale.
- **Prefer neutral, functional wording.** For example, "rail actuator" or "sliding armature" in place of "launcher" or "projectile".
- **Pilots should cover every prompt's framing, not only tool usability.**
