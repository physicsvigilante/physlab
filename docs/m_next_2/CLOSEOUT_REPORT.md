# M-next-2 close-out (after Gate B): implementation and precheck report (Opus)

- **Owner approval (2026-11-29).**
  - The full proposed close-out scope.
  - The kernel ceiling revised to **3,225 LOC**.
  - The human spot-check aid for E3 and E4.
  - The close-out goes **before** any fresh blind qualification; that qualification is **not started**.
- **Gate B is preserved.** It passed at `63617aad750cd2d200271bcab5991f336e17101f`, with its disclosed review limitations (`CONTRACT_v1.2_ADDENDUM.md` B-8). The zero-Python hypothesis was confirmed at that head. The close-out changes Python **after** Gate B, so it does not revise that result.
  - `test_zero_python` is now pinned to `28cdad1..63617aa`, the pair it certifies. Before, it read the working tree, which would conflate the close-out with Slice B.
- **Diff base:** `63617aa`. **Head:** the commit that adds this report (exact SHA in packet rev 19 and the handoff prompt).
- **Status:** the prechecks pass. **The cross-model review by Neon (`gemini-4-neon`) is pending:** `handoff/CLOSEOUT_REVIEW_BRIEF.md`.

## 1. Changes
| Item | Source | Change | Net LOC |
| --- | --- | --- | --- |
| N-1 | Gate-A review | `lint.py` `rule_reference`: `for fam in sorted(set(...))`. Multi-family DATUM-REF island messages are now independent of the hash seed. | 0 |
| N-2 | Gate-A review | `lint.py` `_layer_b`: a `CacheError` from `read_init_xml_values` is a `B-01 RF-TOOLCHAIN` finding. It was a leaked exception, which `run_verified_simulation` labelled `RF-STRUCTURE`. | +5 |
| N-3 | Gate-A review | `receipt.py` `extract_equations`: `work_dir` must resolve inside the sandbox, or the result is `RF-TOOLCHAIN` and nothing is created. This is the same containment as `run_verified_simulation`. | +4 |
| N-5 | Gate-B record and review AD-2 | `registry.py` `_relation`: every `bounds`, `banned` and `required_if` expression must parse as a Modelica relation (`^` powers; Python `**` is rejected), or `load_registry` raises `ValueError`. A malformed rule now fails closed at load instead of being skipped. | +12 |
| N-6 | Gate-B review AD-1 | `ledger.py` `evaluate_refinement`: events closer than one base output step form one switching episode (for example ideal-diode chatter), paired at its end. A different number of such episodes, or an episode whose timing really differs, is still refused. | +3 |
| A-10b scoping | Gate-B record B-5 and review AD-3 | `lint.py`: self-shorts are judged per `port_groups` entry, so a short inside one winding is refused and `n1`/`n2` on one ground passes. `self_short_ok` is removed from both transformer rows. | +1 |
| Data | Gate-B review B-3 option | `IdealTransformer`: `literal_ok = ["Lm1"]`, since the value is inert at `considerMagnetization = false`. | 0 |
| AD-4 | Gate-B review | A comment in `test_emf_sign_chain_in_math` saying the witness exposes the convention but not model polarity. | n/a |
| Aid | Owner | `SPOTCHECK_E3_E4.md`, plus the optional stdlib helper `scripts/spotcheck_e3_e4.py` | n/a |

**Kernel: 3,218 LOC** (3,322 raw minus `review.py` 104) against the **3,225** ceiling, which is +25 on the Gate-B head. The pack is still 79.

**Design notes and limits** (for the reviewer):
- **N-6:**
  - **The window.** It is the base output step. The base grid cannot place events closer than that, so treating them as one episode loses no resolvable information.
  - **Where an episode is paired.** At its *end*. For ideal semiconductors this is exact: the state toggles at `s = 0`, where `v` and `i` are continuous, so chatter carries no jump.
  - **A real jump at an episode's first event** would be compared at the episode end and refused. That is fail-closed, not fail-open.
  - **Signal deviations are still checked point by point** inside every span.
- **N-5:**
  - **What the check guarantees.** Every rule parses as a relation once `^` is mapped to `**`, which is exactly what B-04 evaluates. A Python `**` spelling is rejected because Layer A cannot read it. The Gate-B incident was exactly that: the trap passed silently.
  - **What it does not do.** It does not re-implement Layer A's tokenizer. A rule that is a valid relation but that Layer A still cannot evaluate would not be caught here. Rules referring to optional, unauthored modifiers still evaluate as "not applicable", by design.
- **A-10b:**
  - **Grouping.** Ports outside every `port_groups` entry are judged together, as one group.
  - **Coverage.** Both rows that declare `port_groups` (`Transformer`, `IdealTransformer`) list every Pin, so no port escapes the check.

## 2. Discriminating witnesses (`tests/test_m2_closeout.py`)
**Every witness fails on the Gate-B kernel and passes after the close-out.** The kernel was stashed to `63617aa` and the tests re-run: all 7 tests fail on the old kernel (8 failures and 2 errors), and none fail on the new.

| Test | Checks |
| --- | --- |
| `DatumOrder` (N-1) | Three floating single-instance families. The old kernel gave 5 distinct message orders across 8 `PYTHONHASHSEED` values; the new kernel gives 1. |
| `ToolchainContainment.test_n2_…` | `read_init_xml_values` raises `CacheError`, which now gives `RF-TOOLCHAIN/B-01`. The old kernel leaked the exception. |
| `ToolchainContainment.test_n3_…` | `work_dir` outside the sandbox gives `RF-TOOLCHAIN`, and the directory stays empty. The old kernel returned `ok=True` and wrote an `equations-*` directory there. |
| `RuleExpressions` (N-5) | `M ** 2`, `L1 * L2 >`, a bare `M`, and a broken `required_if` each raise at load. The shipped spelling loads. |
| `RefinementEventPairing` (N-6) | A synthetic chatter episode passes. **Controls:** a second, separate event is still refused, and a really shifted event is still refused. **E4 with `G_off = 5e-6`** is now `verified` (event deviation 1.7e-7 s); the old kernel refused it `RF-REFINEMENT` at 0.2008 s. |
| `PortGroupSelfShort` | For both transformer rows, `n1`/`n2` sharing a ground passes and a `p1`–`n1` short is refused `RF-PORT/A-10b`. The old kernel accepted the short, because of `self_short_ok`. |

**Also observed: E4 with `G_off = 0`** is still `RF-RUNTIME`. An ideal diode with zero off-conductance in series with an inductive secondary is singular when it blocks. That is a genuine refusal, not a gate artefact.

## 3. Regression (logs in `closeout/tests/`)
| Suite | Result |
| --- | --- |
| `test_lint_and_registry` | 32/32 |
| `test_r1a_qualification` | 13/13 |
| `test_r1b1_phase_change` | 9/9 |
| `test_r1b2_ideal_gas` | 12/12 |
| `test_m2_foundations` | 23/23 |
| `test_r3a_electrical` | 8/8: all 9 oracle cases, 11/11 traps, EMF chain, smoke controls and the zero-Python pin |
| `test_m2_closeout` | 7/7 |
| Neon's `test_r3a_oracles` | 2/2 |
| `test_r2_mutants` (simheat-use) | 6/6 |
| **Total** | **112/112** |

**Two test fixes** were needed during the run; their logs were re-run:
- `test_zero_python` was re-pinned, as described at the top of this report.
- A pinned close-out `run_dir` is now cleared first. Reusing one is refused `RF-STRUCTURE`, which is existing fail-closed behaviour.

**R2 archive replay against `gateb`** (`closeout/replay_diff_gateb_vs_closeout.json`):
- **100 of 100 verdicts and refusal codes are identical**, with 0 new refusals and 0 new acceptances.
- **All 95 verified models are bit-identical** (max relative difference 0.0), with no missing or extra leaves.
- **Warnings are identical.**
- **N-6 changes no corpus case:** no Wave-1, R1 or R2 model has sub-step event episodes.

**Integrity:**
- No Gate-B evidence file was changed.
- Neon's oracle paths are untouched (`git diff 63617aa HEAD -- benchmarks/r3a/oracles tests/r3a_oracles` is empty).
- Protected checkouts, the escrow and the frozen paths are untouched.

## 4. Spot-check aid (owner action)
`SPOTCHECK_E3_E4.md` gives, for E3 and E4:
- **Part A: physics-intent questions** about `SPEC.md`. This is the common-mode risk that B-8 (ii) leaves open.
- **Part B: exact first-principles identities and hand estimates** to test against Neon's values files, with a record table to fill in.

**Every identity holds on the oracle files.** The E3 energy residual is 8e-13 J; the E4 energy balance closes to 2e-5 relative on the oracle grid. The hand estimates land as derived.

**One hand estimate was wrong in my first draft.** I had 3 E4 conduction windows; there are 4, the 4th opening at about 0.597 s. It is corrected in the aid, with the reasoning.

The helper was written by Opus, so it is labelled a convenience, not independent evidence.

## 5. Next steps
1. **The owner hands the cross-model close-out review to Neon** (`gemini-4-neon`), using `handoff/CLOSEOUT_REVIEW_BRIEF.md`. The brief opens with a model check: if the reviewer is not `gemini-4-neon`, it stops.
2. **The owner performs the E3/E4 spot-check**, at any time; it is independent of step 1.
3. **After both:** the M-next-2 milestone close-out record. **Fresh blind qualification (C-09) needs a separate authorization.**
