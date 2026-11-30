# Owner spot-checks before the study (v1.3 C-5(a)): one investigation per setter

- **Purpose:** an independent human-directed check that a sealed question is **well posed** and that its sealed answer is **right**. It guards against a setter's error that no agent check would catch: an error in the question itself, shared by the oracle and by anyone who reads it the same way.
- **Prat (the coordinator) has not read any of these files.** Do not share their contents with the coordinator before the Track B reviews are complete.
- **You may use AI assistance, as with E3/E4.** Record that you did.

## Suggested picks (your choice)
| Setter | Suggestion | Why |
| --- | --- | --- |
| Gunji | **I-4** | Its bands depend most on judgement (τ definition, peak-damping conductance), and it gets no up-front second oracle (I-3 and I-5 do) |
| Prat (blind setter session) | **I-8** | Its answer includes an optimum (objective value plus an argmax interval), the band that depends most on judgement |

## Files (read-only)
- **Gunji's I-n:** `.physlab_tmp/m3_escrow/gunji/I-n/`, containing:
  - `prompt.md`, the question;
  - `oracle.json`, the answers and bands;
  - `solver/`, with `idealisations.md` and the limit checks.
- **Prat's I-n:** `.physlab_tmp/m3_escrow/prat/I-n/`, with the same files.
- **Integrity:** the SHA-256 of every file is committed in `docs/m_next_3/seal/gunji.json` or `seal/prat.json`. Check that the files you read hash to those values.

## What to check
1. **Determinacy.** Does the question state every quantity and idealisation the answer depends on? Could a competent physicist read it two ways with materially different answers? (Embedded negative probes are meant to be unanswerable.)
2. **Physics.** Are the governing equations implied by the setup the ones the solver uses (`idealisations.md`)?
3. **Answer.** Do the oracle values hold up against an independent estimate or calculation of your own, or against the setter's limit checks?
4. **Bands.** Is each tolerance band sensible: not so tight that a correct answer fails, nor so wide that a wrong one passes? For optima, is the argmax interval honest about how flat the optimum is?

## Record (to fill in)
| Item | Determinacy | Physics | Answer | Bands | Notes |
| --- | --- | --- | --- | --- | --- |
| I-4 (Gunji) | ☑ OK | ☑ OK | ☑ OK | ☑ OK | PASS |
| I-8 (Prat) | ☑ OK | ☑ OK | ☑ OK | ☑ OK | PASS |

**Checked by:** the owner  **Date:** 2026-11-30  **AI-assisted:** ☑ yes

## Outcome (recorded by the coordinator from the owner's verdict; no values or problem content)
- **Integrity:** PASS. The files examined hash to the committed seals.
- **I-4 and I-8:** PASS on all four criteria. Both are scientifically ready for the study, and **no material scientific or grading defect** was found.
- **Minor supporting-document corrections:** the owner recorded these privately for the setters. Any edit to a sealed file follows the correction and re-seal procedure (C-5; `STUDY_FORMATS.md` §5, a `revisions` entry). The coordinator has not seen them.
- **Nature:** an independent, owner-directed check with AI assistance, not an unaided human derivation (as with E3/E4).
- **Packaging:** the owner received the five items as a ZIP outside the repository, which was built without the coordinator reading any contents.

**If you find an issue:** the setter fixes it and re-seals (C-5), and the coordinator records only the outcome.
