# M-next-3 pilots P-1 and P-2 (unscored): record

- **Date and engine:** 2026-11-30, engine `d358de8`.
- **Author:** Zu (`codex_codex_personal_cli` / `gpt-6.2-sol` / `reasoningEffort=high`), one fresh session per pilot.
- **Checkout:** a T3 worktree at `10f81ad`.
- **Results:** harvested to `.physlab_tmp/m3_study/pilots/`.

## Results
| Pilot | Step 2 | Step 3 | `grade.py` |
| --- | --- | --- | --- |
| P-1 (cooling block) | `t_50c` = 353.0985 s (error 1e-7); `g_min_120s` = 14.7124 W/K, inside the interval | Correctly **refused** as `underdetermined` | **PASS** |
| P-2 (damped spring–mass) | `x_min` = −0.0263310 m (error 2e-11); `d_5pct` = 13.8021 N·s/m, inside the interval | `x_static` = 0.0981 m (`equilibrium`), exact | **PASS** |

**What worked end to end:**
- the guide;
- `plog.py` logging;
- `answer.json` in the C-9 format;
- the grader's three band types and the disposition path;
- `harvest.py`;
- the audit of tool activity.

P-2 used `--min-period` for the oscillator, as the guide advises.

## Findings and fixes
1. **The Windows path limit inside T3 worktrees.** The default worktree path is 65 characters, which pushes physlab's MSL sandbox past Windows' path limit, so every compile fails with `RF-TOOLCHAIN` (B-01).
   - **What Zu did:** worked around it in both pilots by runtime-patching physlab's OMC environment and cache location (`analysis/sitecustomize.py` plus a `subst` drive alias). The patch changed only where the toolchain lives, not any check, so the pilot answers stand.
   - **Not acceptable for scored runs.** **Fix:**
     - Zu sessions run in short-path worktrees (`C:\z\<ID>`) that Prat prepares beforehand;
     - the template forbids patching physlab or its environment;
     - a test worktree at `C:\z\t0` verified an ideal-gas benchmark **without** any patch, and was then removed (0 reparse points).
2. **Logger usage.** Zu's first calls passed the interpreter path after `--`. **Fix:** the template now shows exact example calls.
3. **Harvest.** Copying Zu's `omc_env` hit the path limit. **Fix:** `harvest.py` skips `omc_env/` and `cache/`.
4. **Authoring friction observed** (for the analyst):
   - A component named `block` hit a reserved Modelica keyword (`RF-STRUCTURE`, with an actionable message).
   - Threshold crossings had to be found by post-processing the CSV.

## Audit of file reads
Both sessions read only `docs/AUTHORING_GUIDE.md`, `physlab/`, the `benchmarks/` listing and their own work directory. They read nothing under `docs/m_next_3/`, `docs/m_next_2/`, `tests/`, the escrow or git history.

**Deviations:**
- the engine patch (finding 1);
- in P-1, two transient bytecode files written outside the work directory, which Zu removed itself;
- calls to `orchestrator_capabilities`, which are harmless.
