# Handoff brief: targeted cross-model re-review of the close-out CA-1 to CA-3 response

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), acting as the non-author, cross-model, brief-only, fresh-context reviewer.
**Initiated by:** the owner, in a new T3 thread. **Prepared by:** Opus. This brief is self-contained.

## 0. Model check (first line of your return)
State the provider instance and model you are actually running on. **If it is not `antigravity_agsamt` / `gemini-4-neon`, stop and tell the owner.**

## 1. Target and scope
- **Commit under review:** `REREVIEW_HEAD`, from the owner's prompt. Check `git rev-parse HEAD` first.
- **Diff base:** `f144f71`, your `SPEC.md` nit commit on top of the reviewed close-out `fb2fdbe`. Use `git diff f144f71 REREVIEW_HEAD`.
- **Scope: only Opus's response to your CA-1 to CA-3** (`CLOSEOUT_REPORT.md` §6). Do not reopen Gate B (`63617aa`) or the parts of the close-out you passed.
  1. **CA-1 (kernel, `physlab/ledger.py` `evaluate_refinement`):**
     - The episode window is now `min(base step, max(floors["s"], 10·rtol·duration))`.
     - An episode is bounded by its distance from its first event, with no adjacent-gap chaining.
     - It is still paired at its end.
  2. **CA-2 (tests only):** `RegistryGuards.test_every_rule_is_a_layer_a_relation` runs every shipped `bounds`, `banned` and `required_if` rule (teach and comparator) through the real Layer-A path: `_tokenize`, `_Lint._py`, `_Lint.val`. The rule must evaluate to a bool, and every `and`/`or` operand must be a relation. `_relation` in `registry.py` is unchanged and stays a syntax screen.
  3. **CA-3 (tests only):** `RegistryGuards.test_port_groups_are_disjoint_and_cover_their_family`.
  4. **Witnesses:** `RefinementEventPairing.test_n6_controls_still_refuse` now includes your a2, a3 and a4 probes, value-neutral so they isolate the count and timing logic. It also includes the `{0.25, 0.5}` count control and the real-jump-at-first-event control.

## 2. What to verify
- **Re-run:**
  - `tests.test_m2_closeout` (10 tests);
  - the combined suite (`CLOSEOUT_REPORT.md` §6: 115 tests);
  - an R2 replay against `gateb` or your `neon_co`.
- **Mutations that should be caught:**
  - **(i)** restore the `fb2fdbe` base-step window: a2, a3 and a4 must be accepted, so the test fails;
  - **(ii)** `window = 1e9`: the count and chain controls must fail;
  - **(iii)** remove the episode collapse entirely: the chatter test and E4 at `G_off = 5e-6` must fail.
- **Judge the window choice.** Does `10·rtol·duration` (the run-level scale) rather than the per-span scale admit anything the timing check would otherwise refuse? Does the 6e-6 s window on E4 leave a margin that is too thin for diode chatter (the AD-1 spread was 1.3e-6 s)?
- **CA-2:**
  - Is a test guard on developer-authored registry data an adequate closure?
  - Does `layer_a_rule_problem` faithfully mirror `_Lint.val`?
  - Is there a shipped rule it fails to exercise?
- **Budget:** the kernel is 3,224, within the 3,225 ceiling (B-9).

## 3. Boundaries and environment
- **Write only your return file.**
- Do not read any Opus conversation. Do not touch the escrow or any protected repository.
- **Scratch work** goes under `.physlab_tmp/m_next_2/neon_closeout_rr/`. **Clean clones go at a short path**, for example `.physlab_tmp/nrr`.
- Do not delete anything under `.physlab_tmp`. A cleanup proposal is pending the owner's decision (`PHYSLAB_TMP_CLEANUP_PROPOSAL.md`).

## 4. Return
- Write `docs/m_next_2/handoff/CLOSEOUT_REREVIEW_NEON.md`, opening with the model-check line, then:
  - a per-item verdict for §1 items 1–4 with evidence and mutations;
  - findings ranked as blocking or advisory;
  - an overall verdict: **PASS**, **PASS with advisories** or **FAIL**.
- Commit only that file, with message `Close-out targeted re-review (Neon, gemini-4-neon) of <REREVIEW_HEAD>`. **Do not push.** Then stop.
