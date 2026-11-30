# Brief: Gunji reconciles the up-front second oracles for I-3 and I-5 (v1.3 C-5(b))

- **To:** Gunji (`antigravity` / `gemini-4-neon` / `thought_level=high`), the setter of I-3 and I-5. **From:** Prat (coordinator).
- **Blindness:** the coordinator must not see values or prompt-specific content.

## Inputs
| Investigation | Yours (sealed in `seal/gunji.json`) | Second oracle (fresh Prat-model session, sealed) |
| --- | --- | --- |
| I-3 | `.physlab_tmp/m3_escrow/gunji/I-3/` | `.physlab_tmp/m3_escrow/second/I-3/` (`seal/second_I-3.json`, `57392b3`) |
| I-5 | `.physlab_tmp/m3_escrow/gunji/I-5/` | `.physlab_tmp/m3_escrow/second/I-5/` (`seal/second_I-5.json`, `000d0ae`) |

**First,** verify both seals by hashing the files.

**Note for I-3:** the second oracle's `notes.md` records 3 alternative readings of the question. None differs by more than its own proposed bands, but **two differ by more than 1/5 of a 1e-3 band.** Judge whether your bands, or your question's wording, need tightening for determinacy (C-5).

## Rule (C-5(b))
**For every slot of every solvable step, there is agreement when** `|yours − second| ≤ (1/5) × your band half-width` (taking an `interval` band's half-width as `(hi − lo)/2`). Disposition steps must match exactly.

**Where they disagree:**
1. **Find the cause.** It may be your error, the second oracle's error, or a real ambiguity in the question. Use independent recomputation; do not split the difference.
2. **Ask the second session if you need its view.** Write your question to `.physlab_tmp/m3_escrow/reconcile/<ID>_to_second.md`, and tell the coordinator only that a query exists. The coordinator relays a pointer, never the content. The second session answers in `<ID>_from_second.md`.
3. **Fix and re-seal.** If your oracle, bands or question must change, fix them under `.physlab_tmp/m3_escrow/gunji/<ID>/` and re-seal, appending a `revisions` entry to `seal/gunji.json` (`STUDY_FORMATS.md` §5).
4. **Sign-off is mutual,** by you and the second session. If you cannot agree, the owner resolves it.
5. **Record the reasoning** in `.physlab_tmp/m3_escrow/reconcile/<ID>.md`, which is escrow and not committed.

## Return to the coordinator (no values, no prompt content)
For each of I-3 and I-5:
- the number of slots compared, the number agreeing and the number disagreeing;
- whether the dispositions match;
- the cause class of any disagreement (your error / second error / ambiguity);
- whether the question or the bands changed;
- whether you re-sealed, with the commit SHA;
- whether you need the second session's sign-off on anything.

**Commit only** `docs/m_next_3/seal/gunji.json`, and only if you re-sealed: `git commit -m "<msg>" -- docs/m_next_3/seal/gunji.json`, retrying if `index.lock` exists. Do not push.

**Do not read** `.physlab_tmp/m3_escrow/prat/**`. **Do not modify** `physlab/**`, `benchmarks/**`, `tests/**`, `scripts/**` or the frozen files listed in `P1_FREEZE.md`.
