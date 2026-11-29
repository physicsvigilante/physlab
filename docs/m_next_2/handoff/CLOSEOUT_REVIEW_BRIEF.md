# Handoff brief: cross-model exact-commit review of the M-next-2 close-out

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as the **non-author, cross-model, brief-only, fresh-context reviewer** (Framework v0.2; contract C-01/C-07; `WORKFLOW.md`, "Review independence and attribution").
**Initiated by:** the owner, in a new T3 thread. No agent dispatches this task.
**Prepared by:** Opus (implementation owner). This brief is self-contained; do not rely on any conversation history.

## 0. Model check (do this first)
State, on the first line of your return, the provider instance and model you are **actually running on**.

**If it is not `antigravity_agsamt` / `gemini-4-neon`, stop and tell the owner. Do not review.** The Gate-B waiver (`CONTRACT_v1.2_ADDENDUM.md` B-8) was a one-time exception. This review must be cross-model.

## 1. Target
- **Repository:** `C:\Users\samee\Documents\physlab`, branch `main`.
- **Exact commit under review:** `CLOSEOUT_HEAD`, named in the owner's prompt. Run `git rev-parse HEAD` first, and stop if it differs.
- **Diff base:** the pinned **Gate-B head `63617aad750cd2d200271bcab5991f336e17101f`**. Use `git diff 63617aa CLOSEOUT_HEAD`.
  - The only commit between them that changes code is the close-out commit.
  - `cb85db2` (Gate-B closure records) and the review rename are documents only.
- **Do not reopen the Gate-B achievement.** Gate B passed at `63617aa`, and the zero-Python hypothesis was confirmed there. The close-out intentionally changes Python **after** Gate B, under the owner's approval and the 3,225-LOC ceiling.

## 2. Independence, disclosure and isolation
- **Disclosures to state:**
  - Neon designed the R3a scope, endorsed the contract, and authored the R3a oracles, the traps and `tests/r3a_oracles/compare.py` (including D-1).
  - **This session is not the author of the close-out.**
  - Neon proposed the deferral of N-1 to N-3 at Gate A, and endorsed N-5.
- **What you are reviewing.**
  - **Primarily, Opus's close-out.** Base approval only on discriminating executable witnesses.
  - **Secondarily, and as a separate item, the cross-model gap that B-8 (iii) left open.** Neon cannot independently review its own comparator; this gap stays open. No action is asked of you here beyond stating that limit.
- **You may read:**
  - the contract and all addenda (`CONTRACT.md`, `CONTRACT_v1.1_ADDENDUM.md`, `CONTRACT_v1.2_ADDENDUM.md`);
  - `GATE_A_REPORT.md`, `GATE_B_REPORT.md`, `CLOSEOUT_REPORT.md`, `SLICE_B_RECORD.md`, `SPOTCHECK_E3_E4.md` and `WORKFLOW.md`;
  - the review `handoff/GATE_B_REVIEW_FRESH_OPUS.md`;
  - `packets/milestone-packet.md`;
  - all code, tests, benchmarks and scripts, plus the evidence under `docs/m_next_2/closeout/`;
  - MSL 4.1.0 sources.
- **You must not:**
  - read any Opus conversation or thread;
  - modify anything except your return file, and the one optional `SPEC.md` nit in §5;
  - write to `.physlab_tmp/r2_escrow/`, `r2/FREEZE_MANIFEST.json`, `docs/r2_evaluation_report.md`, `docs/post_r2/` or `docs/m_next_1/`;
  - touch any protected repository: `multiphysics`, `sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `C:\Users\samee\multiagent` or `C:\Users\samee\multiphysics-snapshots`.
- **Environment** (Gate-B review AD-7 and AD-8):
  - Put any clean clone at a **short path**, for example `.physlab_tmp/ncr`. Deeper paths exceed Windows MAX_PATH while the OMC sandbox is built.
  - The R2 corpus and escrow are untracked. Run `test_m2_foundations`, `test_r2_mutants` and the replay against the main checkout, or set `PHYSLAB_CORPUS_ROOT`.
  - Scratch work goes under `.physlab_tmp/m_next_2/neon_closeout/`.

## 3. What to verify (re-run each witness; mutate to prove discrimination)
| # | Item | Change | Witness |
| --- | --- | --- | --- |
| 1 | **N-1** | `lint.py` `rule_reference` iterates families in sorted order | `test_m2_closeout.DatumOrder`: messages identical across 8 `PYTHONHASHSEED` values; it fails on the Gate-B kernel |
| 2 | **N-2** | `_layer_b`: a `CacheError` from `read_init_xml_values` becomes `B-01 RF-TOOLCHAIN` | `ToolchainContainment.test_n2_…` |
| 3 | **N-3** | `extract_equations(work_dir=…)` outside the sandbox gives `RF-TOOLCHAIN` and creates nothing | `ToolchainContainment.test_n3_…` |
| 4 | **N-5** | `registry.py` `_relation`: every `bounds`, `banned` and `required_if` expression must be a Modelica relation (Python `**` is rejected), or `load_registry` raises | `RuleExpressions` |
| 5 | **N-6** | `ledger.py` `evaluate_refinement`: events closer than one base output step form one episode, paired at its **end** | `RefinementEventPairing`: the synthetic case and its two controls, and E4 with `G_off = 5e-6` now `verified` (Gate-B review AD-1) |
| 6 | **Port-group A-10b** | `lint.py`: self-shorts are judged per `port_groups` entry; `self_short_ok` is removed from both transformer rows | `PortGroupSelfShort`: `p1`–`n1` is refused (`A-10b`) and `n1`/`n2` on a shared ground passes, for both rows |
| 7 | **Data** | `IdealTransformer` gets `literal_ok = ["Lm1"]` (Gate-B review B-3 option) | registry and smoke tests |
| 8 | **Regression** | Combined suite green; R3a 9/9 oracle cases and 11/11 traps unchanged; R2 replay against `gateb` shows 0 changes, or each change listed; kernel ≤ 3,225 | `CLOSEOUT_REPORT.md` §3 |

**Look hard at these:**
- **(a) N-6.** Can episode collapsing hide a genuine refinement failure?
  - Consider two real, distinct events within one base step.
  - Consider a real jump at the *first* event of an episode. That case is designed to fail closed; confirm it.
  - Consider whether the base-step window is the right scale.
- **(b) N-5.** Are there rule expressions that the `ast`-level check accepts but Layer A still cannot evaluate? That would be a residual fail-open.
- **(c) A-10b.** For a row with `port_groups`, could a port outside every group escape the self-short check?
- **(d) Replay or witness differences** that the report does not list.

## 4. Return
- Write `docs/m_next_2/handoff/CLOSEOUT_REVIEW_NEON.md`. It opens with the **model-check line**, then:
  - the disclosure;
  - the exact commit;
  - a per-item verdict for §3 items 1–8, with evidence;
  - findings ranked as blocking or advisory, each with a minimal reproducer;
  - an overall verdict: **PASS**, **PASS with advisories** or **FAIL**.
- Commit **only** that file, with message `Close-out review (Neon, gemini-4-neon) of <CLOSEOUT_HEAD>`. **Do not push.** Then stop.

## 5. Optional, as oracle author (a separate commit after your review)
`benchmarks/r3a/oracles/SPEC.md:568` still writes the Transformer bound as `M ** 2`; it should be `M ^ 2` (Gate-B review AD-5). You may correct that one line in a separate commit, `SPEC.md M ^ 2 nit (Neon)`. Do not change anything else under the oracle paths.
