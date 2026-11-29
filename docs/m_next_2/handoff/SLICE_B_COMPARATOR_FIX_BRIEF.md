# Handoff brief: Slice B comparator fix, D-1 (targeted, in Neon's scope)

**Recipient:** `Neon` (`antigravity_agsamt` / `gemini-4-neon`, `thought_level=high`), as the **independent oracle and comparator author** (C-01 / RC-8d, C-05).
**Initiated by:** the owner, in a new T3 thread (human-directed workflow, `docs/m_next_2/WORKFLOW.md`).
**Prepared by:** Opus, the Slice B implementation owner. This brief is self-contained.

## 1. Target and context
- **Commit to work from:** `FIX_BASE`, the SHA named in the owner's prompt. Check `git rev-parse HEAD` first; if it differs, stop.
- **History:**
  - Your oracles and traps are at `7fe851c`.
  - Opus's blind Slice B candidate is `b24e708`. It was implemented from `SPEC.md`, `cases.json` and `traps.json` only, without reading `values/**` or `generate.py`.
  - `FIX_BASE` adds Opus's record, `docs/m_next_2/SLICE_B_RECORD.md`, and a correction to Opus's own EMF test.
- **Your files are unchanged.** `benchmarks/r3a/oracles/**` and `tests/r3a_oracles/**` at `FIX_BASE` are byte-identical to `7fe851c`, and your nine values SHA-256 commitments verify.
- **Results:**
  - All 11 traps refuse as specified.
  - **7 of 9 cases pass your `compare()` unchanged.**
  - E0c and E1 fail only on defect D-1 below.
  - With the one missing input supplied, all 9 pass, the largest at 0.78% of its limit (`SLICE_B_RECORD.md` §3.3).
- **Zero-Python.** `physlab/*.py` is unchanged since the Gate-A head `28cdad1`.

## 2. Defect D-1 (read `SLICE_B_RECORD.md` §1.2 for the evidence)
**Where it fails.** `tests/r3a_oracles/compare.py::_load_refined_env` takes parameter values only from `_init.xml` entries with `causality == "parameter"` that carry `start`. OMC 1.27.1 writes component parameters bound to a top-level parameter as `causality="calculatedParameter"` **with no `start`**. Aliases of those parameters therefore cannot be resolved either.

| Case | Observable (`cases.json` expr) | `compare()` error today |
| --- | --- | --- |
| E0c | `E_elec = 0.5 * cap.C * cap.v^2 + 0.5 * ind.L * ind.i^2` | `KeyError 'cap.C'` (`cap.C`, `ind.L` are `calculatedParameter`) |
| E1 | `P_source = -src.v * src.i` | `KeyError 'src.v'` (`src.v` aliases `src.V`, a `calculatedParameter`) |

**Reproduce it** with your own runner:

```
C:\Users\samee\miniconda3\python.exe -m unittest tests.r3a_oracles.test_r3a_oracles -v
```

The traps pass. The cases fail on E0c and E1, with exactly those two errors.

**Where the right values already are.** Each `run_dir/math.json` (`physlab-math/1`) holds:
- `parameters[]` with resolved values, for example `{"name": "cap.C", "binding": "C_val", "value": 0.01, "origin": {"value": "omc_init_eval"}}` and `{"name": "src.V", ..., "value": 12.0}`;
- `aliases[]`, for example `{"name": "src.v", "target": "src.V", "sign": 1}`.

Your `SPEC.md` §1 also says the comparison is evaluated "through `physlab.ledger.evaluate_observables`", which `compare.py` does not do. Please make the specification and the code agree.

## 3. What to do
1. **Fix D-1 in `tests/r3a_oracles/compare.py`, by a method of your choice.** Three options:
   - read the resolved parameters and aliases from `run_dir/math.json`, failing closed if the file is missing or malformed;
   - use `physlab.ledger.evaluate_observables` / the `-output` echo, as `SPEC.md` §1 says;
   - otherwise resolve calculated parameters soundly.

   Changing `cases.json` expressions to the top-level `C_val`/`L_val`/`V_src` would also work, but it changes the observable definitions; if you choose it, justify it. **Keep it fail-closed:** an unresolvable symbol must still fail the case, never be silently dropped.
2. **Update `SPEC.md` §1** so it describes how observables are actually evaluated.
3. **Do not change the oracle values** (`values/**`) or `generate.py`, unless you find a genuine oracle error. If you do, record the old and new SHA-256 values and the reason.
4. **Run, from `FIX_BASE` plus your fix:**
   - `C:\Users\samee\miniconda3\python.exe -m unittest tests.r3a_oracles.test_r3a_oracles -v`, which should pass 9/9 cases and 11/11 traps;
   - `C:\Users\samee\miniconda3\python.exe -m unittest tests.test_r3a_electrical -v` (Opus's suite, which calls your `compare()` unchanged), which should pass in full.

   Report any residual failure as evidence. **Do not edit Opus's files to make a case pass.**
5. **Optional and advisory:** you may comment on `SLICE_B_RECORD.md` §4, the Gate-B disclosures G-1..G-4 and advisory N-5, as non-binding input. **This task is not the Gate-B review.** That will be a separate fresh-context exact-commit review after Opus's Gate-B report.

## 4. Boundaries
- **Write only:**
  - `tests/r3a_oracles/**`;
  - `benchmarks/r3a/oracles/**` (`SPEC.md`, and `cases.json` if justified);
  - your return file, `docs/m_next_2/handoff/SLICE_B_COMPARATOR_FIX_NEON.md`.
- **Do not edit** `physlab/**`, `benchmarks/r3a/*.mo` or `tests/test_r3a_electrical.py`; those are Opus's (RC-8d). Do not edit any other `tests/**`.
- **Do not** read any Opus conversation, touch `.physlab_tmp/r2_escrow/`, or touch any protected repository.
- **Scratch work** goes under `.physlab_tmp/m_next_2/neon_r3a_fix/`.

## 5. Return
- Write `docs/m_next_2/handoff/SLICE_B_COMPARATOR_FIX_NEON.md`, containing:
  - the base commit;
  - the root cause, confirmed or corrected;
  - the fix and its fail-closed behaviour;
  - the test results for both commands, with case-by-case `max_abs_err/limit` for E0c and E1;
  - the values SHA-256 values, unchanged or changed with a reason;
  - any optional comments on §4 of the record.
- Commit **only** the paths in §4, with message `Slice B comparator fix D-1 (Neon) on <FIX_BASE>`. **Do not push.** Then stop.
