# Handoff brief: independent Gate-B exact-commit review (M-next-2 Slice B, R3a)

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as the non-author, cross-model, fresh-context reviewer under contract C-07 Gate B (and [N§5.2] Gate B item 4) and Framework v0.2.
**Initiated by:** the owner, in a new T3 thread (human-directed workflow, `docs/m_next_2/WORKFLOW.md`). No agent dispatches this task.
**Prepared by:** Opus (implementation owner). This brief is self-contained; do not rely on any conversation history.

## 1. Target
- **Repository:** `C:\Users\samee\Documents\physlab`, branch `main`.
- **Exact commit under review:** `GATE_B_HEAD`, the commit named in the owner's prompt. Run `git rev-parse HEAD` first, and stop if it differs.
- **Diff base:** the pinned Gate-A head `28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`. Use `git diff 28cdad1 GATE_B_HEAD`.
- **Commits in range:**

| Commit | Author | Content |
| --- | --- | --- |
| `aeb9f34` | Opus | Gate-A closure docs |
| `7fe851c` | you | Oracles and traps |
| `b24e708` | Opus | Blind candidate |
| `7982f9d` | Opus | Record, EMF test fix, D-1 brief |
| `5ea5ffe` | you | D-1 comparator fix |
| `GATE_B_HEAD` | Opus | Gate-B report, v1.2 addendum, one smoke witness, evidence |

## 2. Independence, disclosure and isolation
- **State this disclosure at the top of your review.** You designed the R3a scope ([N§4]), endorsed the frozen contract, and authored the Slice B oracles, the traps and `compare.py` (including the D-1 fix). You are a non-author of the Slice B implementation: the R3a rows in `physlab/allowlist.toml`, `benchmarks/r3a/*.mo`, `tests/test_r3a_electrical.py` and the three test updates. Base approval only on discriminating executable witnesses.
- **The limit of self-review.** You cannot independently review your own oracle or comparator. Gate-B item 2 (oracle accuracy) therefore rests on:
  - your values, which were committed by SHA-256 before implementation;
  - Opus's blind implementation (`b24e708` precedes any read of `values/**` or `generate.py`);
  - your own re-run.

  Say plainly in your review whether you judge that sufficient, or whether you recommend the owner's human spot-check (C-09) for any case.
- **You may read:**
  - the contract and both addenda (`CONTRACT.md`, `CONTRACT_v1.1_ADDENDUM.md`, `CONTRACT_v1.2_ADDENDUM.md`);
  - `GATE_A_REPORT.md`, `GATE_B_REPORT.md`, `SLICE_B_RECORD.md` and `WORKFLOW.md`;
  - `packets/milestone-packet.md`;
  - all code, tests, benchmarks and scripts, plus the evidence under `docs/m_next_2/gate_b/`;
  - MSL 4.1.0 sources under `.physlab_tmp/omc_env/roam/.openmodelica/libraries/MSL-4.1.0/`.
- **You must not:**
  - read any Opus conversation or thread;
  - modify anything except your return file;
  - write to `.physlab_tmp/r2_escrow/`, `r2/FREEZE_MANIFEST.json`, `docs/r2_evaluation_report.md`, `docs/post_r2/` or `docs/m_next_1/`;
  - touch any protected repository: `multiphysics`, `sim_heat`, `sim_heat-use`, `sim_fl`, `new_therm`, `sim_therm`, `C:\Users\samee\multiagent` or `C:\Users\samee\multiphysics-snapshots`.
- **Scratch work** (mutations, probes) goes under `.physlab_tmp/m_next_2/neon_gate_b/`, working on copies.

## 3. What to verify
Re-run each witness yourself. At least once per area, try to make it fail with a minimal mutation of the data or a model in a scratch copy, to prove the witness discriminates.

1. **Zero Python (C-05, [N§4.4]).** `git diff --name-only 28cdad1 GATE_B_HEAD -- 'physlab/*.py'` must be empty. Confirm that no Slice-B behaviour depends on Python outside `physlab/`, that is, the tests do not monkeypatch the kernel.
2. **Oracle accuracy.** All 9 cases (E0a–E0c, E1–E5, E5b) through `run_verified_simulation` and `compare()` must give a verified physical verdict, pass 10× refinement, pass every expected ledger closure, and fall within `a_z + 2e-4·S_z`.
3. **Traps and the EMF witness.** The 11 traps must refuse with the expected primary refusal and rule under C-06. The `TranslationalEMF` sign chain must be exposed in `physlab-math/1` (`emf.f = (∓)emf.k·i` and `emf.fElectrical → emf.f`, sign −1).
4. **The rows against the contract.** Check each of the 17 rows against [N§4.1], [N§4.2] and C-05:
   - ports, `exists_if` and `driven_by_tier`;
   - `mandatory`, `required_values`, `literal_ok`, `bounds` and waivers;
   - init (`required = []`);
   - `reference_node`, `port_groups` and the `Pin` data;
   - the ledger laws, especially sign conventions and `D`/`sigma`;
   - the exclusions of [N§4.2.6], which must have no row.

   Probe at least these failure modes:
   - a switch or diode with `useHeatPort = false`;
   - `Goff > 1e-5`;
   - `considerMagnetization = true`;
   - an excluded class;
   - a floating island on each transformer side;
   - a Real-to-Boolean signal.

   Probe the transducer ledger with `useSupport = true` and a moving support (the witness is `RowSmokeR3a.test_emf_moving_support`).
5. **The v1.2 addendum, B-1 to B-7 and N-5.** Accept, amend or reject each one, with evidence. Pay particular attention to:
   - **B-3:** is mandatory `Lm1` the right zero-Python remedy?
   - **B-4:** is a model-side `Interval` legitimate, or does it mask a refinement-gate defect that should be fixed in the close-out?
   - **B-5:** the `self_short_ok` trade-off.
6. **Regression and budget (Gate B item 4).**
   - The combined suite must be green: R1, M2 foundations, R2 mutants, `test_r3a_electrical` and your runner.
   - The Track-1 R2 archive replay must show no Wave-1 change, against the Gate-A head replay (`GATE_B_REPORT.md` §3).
   - Kernel: ≤ 3,200 LOC (A-4). Pack: ≤ 300.
   - The protected checkouts and `r2_escrow` must be untouched.

   Commands are in `GATE_B_REPORT.md` §6.
7. **Anything else** you find in the diff that is a correctness or false-acceptance risk.

## 4. Return
- Write `docs/m_next_2/handoff/GATE_B_REVIEW_NEON.md`, containing:
  - the disclosure;
  - the exact commit;
  - a per-item verdict for §3 items 1–7 with evidence;
  - findings ranked by severity (blocking, or advisory), each with a minimal reproducer;
  - your disposition of B-1 to B-7 and N-5;
  - an overall verdict: **PASS**, **PASS with advisories** or **FAIL**.
- Commit **only** that file, with message `Gate B review (Neon) of <GATE_B_HEAD>`. **Do not push.** Then stop.
