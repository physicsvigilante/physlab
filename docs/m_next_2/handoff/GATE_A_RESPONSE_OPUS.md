# Opus response to Neon's Gate-A review (`GATE_A_REVIEW_NEON.md`, commit `bea8206c`)

- **Reviewed head:** `8a05a63`. **Response head:** the commit that adds this file; the exact SHA is in the owner's handoff prompt.
- **Method:**
  - Every finding was **reproduced independently before any change**, using `.physlab_tmp/m_next_2/opus_rereview/probe_neon_claims.py`. Its output is in §3.
  - Each fix carries a regression witness in `tests/test_m2_foundations.py` (`ReviewFollowUpStatic`, `ReviewFollowUpLive`).
  - The static witnesses were also run against the unfixed `8a05a63` kernel, where they **fail 3 of 3**. They therefore discriminate.
- **Owner decision (this round):** **A-4 is resolved.** The kernel ceiling for M-next-2 is **3,200 LOC**, and the **strict zero-Python target for Slice B is retained**.

## 1. Disposition summary
| Finding | Neon's severity | Reproduced? | Disposition | Change |
| --- | --- | --- | --- | --- |
| F-1: C-06 precedence | required | **Yes.** PrecA1-style model gave `RF-PORT` instead of `RF-MODIFIER-MISSING` | **Accepted, fixed** | `registry.PRECEDENCE` (levels 1–16, per [N§5.3]). `LintReport.refusal` is now the highest-precedence error; ties keep rule order. Level 17 stays with `attach_review`. |
| F-2: DATUM-REF mixes families | required | **Yes.** A floating second family returned `ok` | **Accepted, fixed** | The default port group, and every explicit `port_groups` entry, is split per connector family (C-02.4 text). Islands come from the shared connection-set union (S-1). |
| F-3: schema-guard type and parse leaks | required | **Yes.** `"equations": null` raised `TypeError`; a truncated `_init.xml` raised `ParseError` | **Accepted, fixed** | `_info.json` must contain a list of objects. `_init.xml` is read through `omc.init_variables`, which raises `CacheError` (RF-TOOLCHAIN) on unreadable input (S-3). `_native_run` maps that to RF-TOOLCHAIN. |
| F-4: `equations` skips checks | required | **Yes**, all three cases | **Accepted, fixed** | Simulate, equilibrium and equations now share one path (S-2): `_extras` (custody), `_author` (authored G-lint, override routing, Layer-A on the effective source, structural cold rebuild) and `_echo_bounds` (B-04 on the init-only echo). `provenance.effective_sha256` is always present. |
| F-5: CLI hides `run_dir` | required | **Yes** | **Accepted, fixed** | `simulate` and `equilibrium` accept `--work-dir` and print `run_dir`. `run_verified_simulation(run_dir=…)` pins the directory inside the sandbox. `run_dir` is never written into `receipt.json`, so `receipt_sha256` is unaffected. The CLI round trip simulate → review-packet → bind-review is witnessed. A work directory outside the sandbox gives RF-TOOLCHAIN with `run_dir: null`. |
| A-6: addendum wording | required (documentation) | **Yes, with one refinement** (§2) | **Accepted, amended** | The addendum A-6 text is rewritten. |
| F-6 (i): `T.start` bounds are static only | advisory | Yes | **Accepted as a documented limitation** | It is in amended A-6. Overridden start-value parameters are still checked by A-08 on the effective source, because the Layer-A environment includes `.start` keys. |
| F-6 (ii): multi-parameter bounds keyed on a name in `cenv` | advisory | Yes | **Accepted as an authoring rule** | It is in amended A-6, and it binds the Slice B `Transformer` row: the key must be a parameter, for example `M`. It is TOML data only. |
| F-7a: A-06d misses connect subscripts | advisory | Yes | **Fixed** (2 lines) | Authored connection endpoints and loop bodies count as uses. |
| F-7b: `--mathml` artifact not required | advisory | Yes, by inspection | **Fixed** (1 line) | |
| F-7c: entry without a manifest compiles first | advisory | Yes | **Fixed** (1 line) | Any existing cache entry is validated before an OMC launch. A witness shows 0 launches before the `CacheError`. |
| F-7d: array ports on `reference_required` connectors | advisory | Partly | **Not changed (disagreement, low stakes)** | See §2. |
| F-7e: parenthesized negated alias | advisory | Yes, synthetic | **Fixed** (1 line) | The witness edits a real B1 alias to `(-x)`; it keeps sign −1 and its target. |
| S-1, S-2, S-3: simplifications | recommendation | — | **Applied** | Realized savings were smaller than estimated (§4). |

## 2. Points where I differ from, or refine, the review
1. **A-6 refinement.** Neon is right that my A-6 text was wrong. `cond.G` *is* in the run's `-output` echo (`0.4` under `G_cond=0.4`), so B-04 on the echo covers it. The precise statement, reproduced:
   - `cond.G` is a calculated parameter (bound to `G_cond`), so its `_init.xml` `ScalarVariable` carries **no `start` attribute**.
   - Layer-B B-04, which reads `start` values, therefore cannot evaluate it.
   - It *is* present in the echo, and the echo-based B-04 does evaluate it.

   The amended A-6 says exactly this.
2. **F-7d.** Neon suggests array-port handling in `DATUM-REF`. A synthetic witness shows the gap **fails closed**, never open. With a grounded array port (`connect(bus.ports[1], g.p)`), the rule reports `DATUM-REF: island ['bus.ports'] has no reference node`, which is a false *refusal*. No Wave-1 connector is `reference_required`, and every Slice-B `Pin` port is scalar. Adding index-aware island keys now would put untested code into the kernel, against OD-14 simplicity. I propose a recorded limitation instead (amended A-6). If any future row needs it, the Slice-B falsification protocol (C-05) makes the Python edit visible and reviewed.
3. **S-1 to S-3 savings.**
   - Realized: equations −7, `rule_reference` −1 net (the per-family fix added 2 lines and the shared union removed 3), and receipt helpers that deduplicate about 28 lines.
   - But F-4 (equations now runs the full override, custody and B-04 path) and the F-fixes added more than that removed.
   - **Net kernel: 3,158 → 3,193 LOC** (+35), inside the approved 3,200.
   - Neon projected 3,110–3,140. The difference is the F-4 behaviour itself, not padding. I did not compress code to win back lines.
4. **F-1 scope.** Precedence is now applied where several refusals coexist inside G-lint (A0, A and B). Pipeline-stage refusals in `run_verified_simulation` were already precedence-ordered by construction: lint (≤ 11), then scope (12), runtime (13), ledger (14/15) and refinement (16). Verdict-2 `RF-TRACE` (17) is bound only after a physical verdict. No new refusal codes (C-06).

## 3. Independent reproduction (before → after)
`probe_neon_claims.py`:
- `F-1`: `RF-PORT` → **`RF-MODIFIER-MISSING`**
- `F-2`: `ok` → **`RF-DATUM`** (`island ['r.n','r.p','x.b1','x.b2']`)
- `F-3a`: `TypeError` → **`CacheError`**
- `F-3b`: `ParseError` → **`CacheError`**
- `F-4a`: `ok` → **`RF-BOUND`**
- `F-4b`: `ok` → **`RF-CUSTODY`**
- `F-4c`: no `effective_sha256` → **present**
- `A-6`: `cond.G` has no start in `_init.xml` and is in the echo (`0.4`). This is unchanged by design.

## 4. Kernel LOC (raw `wc -l`; ceiling 3,200, owner A-4)
| File | `8a05a63` | Response head |
| --- | ---: | ---: |
| `__init__.py` | 3 | 3 |
| `cli.py` | 119 | 129 |
| `equations.py` | 221 | 214 |
| `ledger.py` | 467 | 467 |
| `lint.py` | 1,250 | 1,247 |
| `omc.py` | 398 | 403 |
| `receipt.py` | 436 | 460 |
| `registry.py` | 264 | 270 |
| **Kernel** | **3,158** | **3,193** |
| `review.py` (outside the cap) | 104 | 104 |

The kernel has 7 lines of headroom. The Slice B target remains **0 Python LOC**, so the ceiling does not constrain Slice B.

## 5. Regression after the changes
Results, with logs in `docs/m_next_2/gate_a/tests_r2/`:
- R1 suites.
- `test_m2_foundations`: 16 original plus 7 follow-up witnesses.
- `test_r2_mutants` (simheat-use).
- Ledger identity, 200 of 200.
- Track-1 replay: identical ledgers and observables, refusal codes compared case by case.

See the "Post-review regression" section of `GATE_A_REPORT.md`.
