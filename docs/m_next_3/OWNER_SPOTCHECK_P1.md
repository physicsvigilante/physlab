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
| I-__ (Gunji) | ☐ OK ☐ issue | ☐ OK ☐ issue | ☐ OK ☐ issue | ☐ OK ☐ issue | |
| I-__ (Prat) | ☐ OK ☐ issue | ☐ OK ☐ issue | ☐ OK ☐ issue | ☐ OK ☐ issue | |

**Checked by:** ______  **Date:** ______  **AI-assisted:** ☐ yes ☐ no

**If you find an issue:** the setter fixes it and re-seals (C-5), and the coordinator records only the outcome.
