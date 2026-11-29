> **Attribution correction (added by Opus at the owner's direction; the review text below is unchanged).**
> - **Who wrote this review.** It was written by a **fresh-context Claude Opus 5.5 (`claude-opus-5-5`) session** run by the owner in the *Neon role*. It was **not** written by Neon (`antigravity_agsamt` / `gemini-4-neon`). The review says so itself in §0.1.
> - **The misattribution.** The original path `GATE_B_REVIEW_NEON.md` and the commit subject of `ee7630f` ("Gate B review (Neon) …") are misattributions; that commit's `Co-Authored-By: Claude Opus 5.5` trailer is accurate. The file is renamed here; history is not rewritten.
> - **Original text.** The blob is `ee7630f:docs/m_next_2/handoff/GATE_B_REVIEW_NEON.md` = blob `00bba2dbd11dc647b743d09969a869d7e7709f61`. This file equals that blob plus this banner.
> - **Standing at Gate B.** The review counts for Gate B item 5 **only** under the owner's one-time waiver of the cross-model requirement. The waiver and its limitations are in `CONTRACT_v1.2_ADDENDUM.md` B-8 and `GATE_B_REPORT.md` §7. The general cross-model policy is unchanged (`WORKFLOW.md`).

# Gate-B exact-commit review (Neon role), M-next-2 Slice B (R3a)

- **Commit under review:** `63617aad750cd2d200271bcab5991f336e17101f` (`git rev-parse HEAD` checked before any other action; it matched).
- **Diff base:** the pinned Gate-A head `28cdad1b8dfa90faaa82a914a4552e0d6cbe17ed`.
- **Brief:** `docs/m_next_2/handoff/GATE_B_REVIEW_BRIEF.md`, followed as written, with the one disclosed deviation in §0.3.
- **Overall verdict:** **PASS with advisories** on the technical evidence. There is no blocking technical finding.
- **Independence:** the session that wrote this review does **not** meet the brief's cross-model requirement (§0.1). On that point, Gate B item 5 is the owner's decision. This verdict does not discharge it.

## 0. Disclosure

### 0.1 Who performed this review: a material independence fact
- **Model.** The brief names the recipient as `Neon` (`antigravity_agsamt` / `gemini-4-neon`). This review was run by the owner in a T3 thread on **Claude Opus 5.5 (`claude-opus-5-5`)**, under Claude Code, with the Neon role assigned in the prompt.
- **The implementation owner is the same model.** The implementation owner "Opus" is also `claude-opus-5-5`: Opus's commits `aeb9f34`, `b24e708`, `7982f9d` and `63617aa` carry `Co-Authored-By: Claude Opus 5.5`. The two Neon commits in range (`7fe851c`, `5ea5ffe`) carry no such trailer.
- **What holds.** This review is fresh-context and brief-only. I read no Opus conversation or thread, and this session authored no line in the range.
- **What does not hold.** It is **not cross-model** with respect to the implementation, which [N§5.1] and C-07 require for the Gate-B exact-commit review.
- **Weight to give it.** Treat this as a strong, executable-witness review from the implementer's own model family, not as the cross-model sign-off. **I recommend one of these:**
  - (a) the owner re-runs this brief on `gemini-4-neon`; or
  - (b) the owner explicitly records a waiver of the cross-model condition for Gate B, citing the witness evidence below.

### 0.2 Role-level disclosure required by the brief
- **What the Neon role did earlier.** It:
  - designed the R3a scope ([N§4]);
  - endorsed the frozen contract;
  - authored the Slice B oracles, the traps and `tests/r3a_oracles/compare.py` (`7fe851c`), including the D-1 fix (`5ea5ffe`).
- **What it did not author.** It is a non-author of the Slice B implementation:
  - the R3a rows in `physlab/allowlist.toml`;
  - `benchmarks/r3a/*.mo`;
  - `tests/test_r3a_electrical.py`;
  - the three test updates.
- **Basis of approval.** In line with [N§5.1], approval rests only on discriminating executable witnesses, which I re-ran myself.
- **The self-review limit, and how far this session escapes it.** At the role level, Neon cannot independently review its own oracle or comparator. This session did not write them and has no memory of writing them. I therefore added an independent check of my own: closed forms for E0a, E0b, E0c, E1 and E2 (§3, item 2). That covers 5 of the 9 cases, not the ODE- or event-based E3, E4, E5 and E5b.
- **Recommendation:** the C-09 human spot-check for **E3** (four-domain energy partition with phase change) and **E4** (diode conduction windows and transformer energy). A common-mode error in `SPEC.md` (the physics intent itself) would be reproduced by both the blind implementation and the oracle. The SHA-256 commitment and the blind protocol cannot detect that class of error.

### 0.3 Deviations from the brief
- **Clean-checkout location.**
  - The clean checkout was first placed at `.physlab_tmp/m_next_2/neon_gate_b/clone`. There, `prepare_omc_env()` failed with `FileNotFoundError` on MSL's deepest resource file, because the nested path exceeds the Windows MAX_PATH limit (260).
  - The checkout was recreated at **`.physlab_tmp/ngb`** (a local `git clone` of `63617aa`), still inside the gitignored sandbox.
  - A second scratch clone for the kernel mutation is at **`.physlab_tmp/ngm`**.
  - All other scratch work, including probes, logs and mutated registries, is under `.physlab_tmp/m_next_2/neon_gate_b/`.
- **First replay attempt.** Its 68 `RF-TOOLCHAIN` results came from the half-extracted MSL in the first clone. They were discarded, and the replay was rerun from `ngb` (§3, item 6).
- **Nothing tracked was modified.** `git status` on the main checkout is clean apart from this file.

## 1. Summary table

| # | Item | Verdict | Key evidence (re-run by me) |
| --- | --- | --- | --- |
| 1 | Zero Python | **PASS** | Empty `git diff --name-only 28cdad1 63617aa -- 'physlab/*.py'`. No test monkeypatches the kernel. A one-line kernel edit in scratch makes `test_zero_python` fail. |
| 2 | Oracle accuracy | **PASS** (spot-check recommended for E3 and E4) | 9/9 cases `verified` and within `a_z + 2e-4·S_z` in the clean clone. SHA-256 commitments hold. 5 cases match my own closed forms to about 1e-14. A 0.1% R change in E0a and a 1% R change in E3 both fail `compare()`. |
| 3 | Traps and EMF witness | **PASS** | 11/11 traps. 10 registry mutations each flip their trap. The EMF chain is in `physlab-math/1`. An EMF polarity swap fails the oracle. |
| 4 | Rows against the contract | **PASS with advisories** | 54/54 lint probes behave as expected. The moving-support witness discriminates under a kernel mutation. |
| 5 | v1.2 addendum | B-1, B-2, B-3, B-6, B-7 accepted; B-4 accepted with an amendment (new N-6); B-5 accepted with its cost reproduced; N-5 deferral accepted, plus an interim guard | §4 |
| 6 | Regression and budget | **PASS** | combined suite 99/99 (76 in the clean clone, plus `test_m2_foundations` 23/23 in the main checkout; see AD-8); mutants 6/6; R2 replay over 100 models: 0 new refusals, 0 new acceptances, 0 non-identical leaves against `head2`, `neon_rr` and Opus's `gateb`; kernel 3,193 (3,297 raw minus `review.py` 104), pack 79; protected repos and escrow unchanged. |
| 7 | Other risks | Advisories AD-1 to AD-8 | §2 |

## 2. Findings, ranked by severity

**Blocking:** none on the technical evidence. The independence fact in §0.1 is a gate-condition issue for the owner, not a defect in the commit.

### AD-1 (advisory, proposed close-out item N-6): the refinement gate's event pairing is fragile under diode chatter
- **The defect.** The event-time check in `evaluate_refinement` (`ledger.py:431-443`) requires the base and refined runs to have the **same number of events** (`ok = len(a) == len(b)`), and then pairs spans one-to-one. A diode that chatters, producing several zero-crossings within about 1 µs, yields different event counts. The spans then misalign, and the run is refused with a deviation that is an artefact of the misalignment.
- **Minimal reproducer:** E4 with `G_off = 5e-6 S`, which is inside the row's `[0, 1e-5]` bound, either authored in the source with its `Param` updated, or passed as a runtime override.
  - Result: **`RF-REFINEMENT`**, `event_time_dev = 0.2008 s`, `max_rel_dev = 0.767`.
  - The base run has 8 events. The refined run has 10, including `0.1990814554`, `0.1990814566` and `0.1990827382`: three events within 1.3 µs where the base has one.
  - The override path is not the cause: the read-back is `5e-6` in both runs, and the source-authored variant gives the identical result.
  - Also, `G_off = 0` on E4 gives `RF-RUNTIME`: an ideal diode in series with an inductive secondary is singular when the diode blocks.
- **Severity.** Both failures are **false refusals** (fail-closed). They are not false acceptances. They matter for the C-09 qualification pass rates on diode and switch circuits. B-4's `Interval` keeps the *benchmark* inside a passing window but does not remove the fragility.
- **Recommended close-out fix:** collapse events closer than the event-time floor before pairing, or compare event sets within a tolerance. This is Python, so it belongs in the close-out with N-1 to N-3 and N-5.

### AD-2 (advisory): N-5 is reproduced, and a zero-Python interim guard is cheap
- **The defect.** A `bounds` expression the Layer-A evaluator cannot parse is silently skipped: `lint.py:776-783`, where `ok = self.val(expr, env)` returns `_NA` and only `ok is False` refuses.
- **Reproducer:** in a scratch registry, change `M = "L1 * L2 > M ^ 2"` to `M ** 2`.
  - `TransformerSingularM.mo`: head gives `RF-BOUND/A-08`; mutated gives **no refusal**.
  - The same holds for my probe `xf_basic_singular_M`.
- **What currently guards this.** Only the trap battery stands between a future data typo and a silently disabled bound.
- **Recommendation.** Keep the kernel fix (validate at load, fail closed) in the close-out, as v1.2 proposes. Until then, add a *test-only* registry guard: every `bounds` and `required_values` expression of every active row must evaluate to a `bool` under its row's nominal values. That needs no change to `physlab/*.py`.

### AD-3 (advisory): the cost of B-5 is real, though not a physics false acceptance
- **Reproducer:** a primary winding shorted on itself (`connect(xf.p1, xf.n1)`) lints clean on both `Transformer` and `IdealTransformer` (`xf_basic_p1n1_self_short`, `xf_ideal_p1n1_self_short`).
  - A `SmokeTwoWaySources` variant with that short **simulates `verified`**.
- **Why it is not a physics false acceptance.** The circuit is degenerate but well-posed, and its ledger is consistent.
- **What still holds.** `IdealTwoWaySwitch` has no exemption, and its `n1`–`n2` short is still `A-10b` (`twoway_n1n2_short`). `self_short_ok` on `Resistor` would disable `SelfShortedResistor`, as the registry mutation shows, and the Resistor row correctly does not have it.
- **Endorsement:** the port-group-scoped `A-10b` in the close-out.

### AD-4 (advisory, by design): the EMF sign witness exposes the convention but does not discriminate model polarity
- **What I observed.** With `emf.p` and `emf.n` swapped in E5, `math.json` still reads:
  - `emf.f = (-emf.k) * emf.i`
  - `emf.k * emf.vel = emf.v`
  - alias `emf.fElectrical → emf.f` with sign −1

  These are class-level facts. Meanwhile, the author's convention text (`"> 0 during launch"`) becomes false.
- **Where discrimination comes from.** In the oracle cases, the oracle: E5 swapped fails with `v_rod` error 10.0 m/s and `i_loop` error 80 A; E3 swapped fails on `i_res` sign. In non-oracle models it comes from G-review (Verdict 2) against the convention.
- **Assessment.** This is what C-05 asks for. It is recorded so that nobody reads `test_emf_sign_chain_in_math` as a polarity check.

### AD-5 (nit, Neon-owned)
`benchmarks/r3a/oracles/SPEC.md:568` still writes the Transformer bound as `M ** 2`. It should be `M ^ 2`, per B-2. Correct it in the close-out.

### AD-6 (nit): an undisclosed extra on E12
- **The extra.** `PulseVoltage` adds `optional = ["nperiod"]`, and `nperiod` is in `literal_ok`. Neither is in [N§4.1] or B-6.
- **Assessment.** It is benign: an Integer pulse count (−1 means unlimited) with no energy role. Add it to the B-6 record.

### AD-7 (environment note)
- **The issue.** A clean checkout nested deeper than about 20 characters below the repository root cannot build the OMC sandbox on Windows (MAX_PATH).
- **Behaviour.** It fails closed: `FileNotFoundError` in `prepare_omc_env`, surfaced as `RF-TOOLCHAIN` in the replay.
- **Recommendation.** Future briefs should name a short clean-checkout path.

### AD-8 (environment note): a "clean isolated checkout" cannot run the whole combined suite
- **The issue.** Two `test_m2_foundations` witnesses and the R2 replay read the untracked archive `.physlab_tmp/r2_runs/` (and the mutants read `.physlab_tmp/r2_escrow/`). A bare `git clone` of any commit therefore fails those tests with `FileNotFoundError`. They fail closed, not open.
- **How this review handled it.** I ran them against the main checkout's corpus: the M2 module in place, the replay via `PHYSLAB_CORPUS_ROOT`.
- **Recommendation.** Have the C-07 "clean isolated checkout" wording, and the reproduce commands, name the corpus and escrow roots explicitly, as `m2_replay.py` already does.

## 3. Per-item evidence

### Item 1: zero Python (C-05, [N§4.4]). **PASS**
- **The diff is empty.** `git diff --name-only 28cdad1 63617aa -- 'physlab/*.py'` returns nothing. The kernel files are byte-identical to the Gate-A head.
- **No kernel patching.** `grep` over the Slice-B test diff finds no `mock`, `patch`, `monkeypatch` or `setattr`.
  - `compare.py` imports only `physlab.ledger.event_split_indices`, `physlab.omc.init_variables`, `read_csv_columns` and `physlab.registry.eval_expr`. It reads; it does not patch.
  - `test_r3a_electrical.py` calls `run_verified_simulation` and `lint_file` with the shipped registry.
- **Discrimination.** In the scratch clone `.physlab_tmp/ngm`, adding one line to `physlab/ledger.py` makes `RegistryR3a.test_zero_python` fail with `'physlab/ledger.py' != ''` (`neon_gate_b/kernel_mutation.log`).

### Item 2: oracle accuracy. **PASS**, with the C-09 spot-check recommended for E3 and E4
- **Commitments hold.** The SHA-256 of all nine `values/*.json` files at `63617aa` equals the commitment table in `SLICE_B_ORACLES_NEON.md` §2.
  - `git diff 7fe851c 63617aa` touches only `SPEC.md` (1 line) and `compare.py` (D-1) under Neon's paths. The values, `generate.py`, `cases.json` and the traps are unchanged.
  - `b24e708` (the blind candidate) touches no oracle path.
  - Commit order: `7fe851c` was committed at 18:57 and `b24e708` at 21:44. The *read* order (no read of the values before `b24e708`) is Opus's testimony; git can show only commit order and the paths touched.
- **Clean-clone run.** `OraclesR3a.test_cases_match_independent_oracles` and Neon's `test_r3a_oracles` both gave OK (`test_r3a_electrical` 8/8, `test_r3a_oracles` 2/2). All 9 cases are `verified` under `run_verified_simulation`, which covers G-lint, the 10× refinement and every listed ledger expectation, and all are within `a_z + 2e-4·S_z`.
- **Independent closed forms** (`probes/closed_form.py`, by this session; I did not use `generate.py`):

  | Case | Closed form | Oracle against closed form (max abs) |
  | --- | --- | --- |
  | E0a | `10(1-e^-t)`, `5e^-t`, `50e^-2t`, `300+0.25(1-e^-2t)` | 1.8e-15 V; 5.7e-14 K |
  | E0b | `4e^-4t`, `8e^-4t`, `32e^-8t`, `300+0.1(1-e^-8t)` | ≤ 3.6e-15 |
  | E0c | `10cos 50t`, `5 sin 50t`, `E = 0.5 J` | 1.9e-14 V; 0 J |
  | E2 | `5±5e^-(t-0.1)/0.05`, `100e^-(t-0.1)/0.05`, `300+0.25(1-e^-2(t-0.1)/0.05)`, exact pre-switch hold | ≤ 1.4e-14 |
  | E1 | 2×2 nodal solve: `v_A = 7.36`, `v_B = 4.96`, `i_bridge = 0.096`, `P_source = 8.384 W` | ≤ 1.8e-15 |

  `amb.port.Q_flow = +8.384 W` is positive into the sink, which matches the oracle.
- **Discrimination: implementation-side mutations in scratch copies** (the `Param` value was updated each time so that A-12b does not pre-empt):

  | Mutation | Physics verdict | `compare()` |
  | --- | --- | --- |
  | E0a `R_val` 2.0 → 2.002 (0.1%) | `verified` | **fails**: `v_cap` error 3.68e-3 > limit 2.00e-3 |
  | E3 `R_ref` 0.5 → 0.505 (1%) | `verified` | **fails**: `s_rod` error 0.333 > 6.5e-3 |
  | E3, EMF `p`/`n` swapped | `verified` | **fails**: `i_res` error 13.07 A |
  | E5, EMF `p`/`n` swapped | `verified` | **fails**: `v_rod` error 10 m/s, `s_rod` error 8.4 m |
  | Registry: Capacitor `E` ×1.01 (on E0a) | **`RF-LEDGER-ENERGY`** | not reached |
  | Registry: IdealClosingSwitch `D` ×0.99 (on E2) | **`RF-LEDGER-ENERGY`** | not reached |
  | E0a unmutated (control) | `verified` | passes |

### Item 3: traps and the EMF witness. **PASS**
- **Traps.** All 11 traps refuse with the expected primary refusal and rule: `TrapsR3a.test_trap_battery` in the clean clone, OK. `FloatingSecondary` and `MissingGround` give `RF-DATUM/A-09`, per C-05 Δv1 [RC-1]. Each primary refusal follows the C-06 order; in multi-finding probes the higher-priority code wins, for example `A-04` over `A-07` and `A-10`.
- **Discrimination.** Each removal or weakening of one row datum in a scratch `allowlist.toml` flips its trap or probe from refused to accepted (`probes/registry_mutations.txt`):

  | Mutation | Trap or probe | Head | Mutated |
  | --- | --- | --- | --- |
  | E13 drops `required_values.useHeatPort` | `SwitchNoHeatPort` | `RF-MODIFIER-BANNED/A-07` | accepted |
  | E13 drops the `Ron` bound | `SwitchZeroRon` | `RF-BOUND/A-08` | accepted |
  | E13 widens the `Goff` bound | `switch_Goff_literal_1e-4` | `RF-BOUND` | accepted |
  | E05 bound `^` → `**` | `TransformerSingularM` | `RF-BOUND` | accepted (N-5) |
  | E05 drops `port_groups` | `FloatingSecondary` | `RF-DATUM` | accepted |
  | Pin drops `reference_required` | `MissingGround` | `RF-DATUM` | accepted |
  | E06 drops `considerMagnetization = false` | `xf_ideal_considerMagnetization_true` | `RF-MODIFIER-BANNED` | accepted |
  | E02 gains `self_short_ok` | `SelfShortedResistor` | `RF-PORT/A-10b` | accepted |
  | `BooleanInput` gets `signal_type = "Real"` | `RealToBooleanSignal` | `RF-STRUCTURE/A-04` | accepted |

  These mutation runs used Layer A only (`run_layer_b=False`) for the data-driven traps; the B-07 init traps were run with Layer B in the suite.
- **The EMF sign chain in `physlab-math/1`.** `OraclesR3a.test_emf_sign_chain_in_math` passes for E3, E5 and E5b. In the E5 `math.json` I inspected:
  - `emf.f = (-emf.k) * emf.i`
  - `emf.k * emf.vel = emf.v`
  - `alias_chain` includes `{var: emf.fElectrical, target: emf.f, sign: -1}`, next to the author's `convention`
  - `defining_equations` includes `rod.m * rod.a = -emf.f`

  For what the witness does and does not discriminate, see AD-4.

### Item 4: the rows against [N§4.1], [N§4.2] and C-05. **PASS with advisories**
- **Static row check.** I checked all 17 rows (E01–E16, B08) against [N§4.1] and the MSL 4.1.0 sources. The ports, `exists_if`, `driven_by_tier = ["B"]` on every `control`, `mandatory`, `required_values`, `literal_ok`, `bounds` and waivers match. The deviations are the ones disclosed in B-3, B-5 and B-6, plus AD-6.
  - **Init:** `init.required = []` on E03, E04 and E05; B-07 is the authority.
  - **Pin:** `reference_required = true`, `flow_units = {i = "A"}`.
  - **Ground:** `reference_node = true`, with `potential_lock`.
  - **Transformers:** `port_groups` on both.
- **The ledger laws, read against `ledger.py` dispatch and MSL.**
  - **Capacitor, Inductor and Transformer.** Each `E` is checked against ∫Σ port `v·i`. The Transformer `E` matches `v1 = L1 i1' + M i2'`, `v2 = M i1' + L2 i2'`.
  - **Joule rows:** Resistor, the three switches and the diode.
    - `D = LossPower` is checked against the electrical port sum. For `IdealTwoWaySwitch`, MSL defines `LossPower = p.i·p.v + n1.i·n1.v + n2.i·n2.v`, which is exactly the three-pin sum.
    - The heat delivered through `heatPort` is checked separately.
    - `sigma = LossPower / heatPort.T`.
  - **IdealTransformer:** `D = 0`, and the lossless four-pin sum is checked. This is valid only with `considerMagnetization = false`, which is enforced.
  - **Sources.** `W_in = ∫ -v·i` matches the OnePort convention.
  - **TranslationalEMF.** The exchange `∫ v·i` is checked against the electrical pins and against flange plus support power.
- **Probes (`probes/lint_probes.py`, 54/54 as expected; `lint_probes_head.txt`):**
  - **Base circuits are accepted:** switch plus diode plus resistor; both transformers, including a shared ground; EMF with and without a fixed support; pulse width 50; sine `f > 0`.
  - **`useHeatPort = false`** on the diode, the switch or the resistor gives `RF-MODIFIER-BANNED`.
  - **`Goff`:**
    - `1e-4` as a literal gives `RF-BOUND`.
    - `2e-5` through a parameter, on the switch and on the diode, gives `RF-BOUND`.
    - `-1e-6` gives `RF-BOUND`.
    - **`1e-3` as a runtime override on E4 gives `RF-BOUND`**, through the override lint or B-04.
  - **Other bounds:** `Ron = 0`, `Vknee < 0`, `T_ref = 100`, `k = 0`, `n = 0`, `M = √(L1·L2)`, `M > √(L1·L2)`, pulse `width = 150` and `f = 0` each give `RF-BOUND`.
  - **`considerMagnetization = true`** gives `RF-MODIFIER-BANNED`. A missing `Lm1` gives `RF-MODIFIER-MISSING`.
  - **Excluded classes:** 12 classes, all `RF-ALLOWLIST/A-02` and none with a row. They are `VariableResistor`, `VariableInductor`, `Gyrator`, `SaturatingInductor`, rotational `EMF`, `IdealOpAmp3Pin`, `IdealThyristor`, `IdealGTOThyristor`, `ControlledIdealClosingSwitch`, `Semiconductors.Diode`, `OpAmp` and the optional, not-admitted `CurrentSensor`. The trap covers `VariableCapacitor`, and `test_wave_gate` covers it too.
  - **Floating islands:** a floating secondary *and* a floating primary on each of `Transformer` and `IdealTransformer` give `RF-DATUM/A-09` (4/4). A missing ground gives `RF-DATUM`.
  - **Signals:**
    - Real `Step` → Boolean `control` gives `RF-STRUCTURE/A-04`.
    - `BooleanStep` → a Real `Q_flow` input gives `RF-STRUCTURE/A-04`.
    - An unconnected `control` gives `RF-PORT/A-10`.
  - **EMF ports:**
    - `useSupport = true` with the support dangling gives `RF-PORT`.
    - `useSupport = false` with the support connected gives `RF-PORT` (disabled port).
    - A dangling flange gives `RF-PORT`.
    - A Pin connected to a Flange gives `RF-STRUCTURE`.
  - **`IdealTwoWaySwitch` `n1`–`n2` short** gives `RF-PORT/A-10b`. For transformer self-shorts, see AD-3.
- **The transducer with a moving support.**
  - `RowSmokeR3a.test_emf_moving_support` passes: `verified`; the electrical, mechanical and combined first laws close; momentum holds at `emf.support | stator.flange_a`; `v_rod → 1.5 m/s`. I re-ran the control separately: `emf.electrical` and `emf.mechanical` element checks are both `ok`.
  - **Discrimination 1, registry.** With the exchange sign flipped (`∫ -v·i`), the result is `RF-LEDGER-ENERGY`, and both `emf.electrical` and `emf.mechanical` fail.
  - **Discrimination 2, kernel, in scratch clone `ngm`.** With the support port dropped from the transducer's port sums (one line in `ledger.py`), `test_emf_moving_support` **fails with `RF-LEDGER-ENERGY`**. This proves that B-6(c) rests on the port sum, which is booked, and not on a `support_work` key.

### Item 5: the v1.2 addendum
See §4.

### Item 6: regression and budget. **PASS**
- **Combined suite** (clean clone `.physlab_tmp/ngb` at `63617aa`, `C:\Users\samee\miniconda3\python.exe`): **99 tests in total, all passing.**
  - **In the clean clone:**
    - `test_lint_and_registry` 32/32
    - `test_r1a_qualification` 13/13
    - `test_r1b1_phase_change` 9/9
    - `test_r1b2_ideal_gas` 12/12
    - `test_r3a_electrical` 8/8 (including `SmokeEmfSupport`)
    - `test_r3a_oracles` 2/2
    - `test_m2_foundations`: 21/23 test methods passed. The other 2 (`GeqAndReviewWitnesses.test_math_schema_consistency_and_completeness` and `CompileOnceWitnesses.test_receipt_paths_overrides_and_speed`) gave 1 FAIL and 6 ERROR results between them, all `FileNotFoundError` on `.physlab_tmp/r2_runs/submissions/R-mo/{X1,F3,X4,F4}/…/model.mo`. That archived R2 corpus is untracked, so no `git clone` contains it (AD-8).
  - **In the main checkout** (HEAD `63617aa`, tracked tree clean): `test_m2_foundations` re-run gives **23/23 OK** (154 s), including both corpus-dependent tests (`neon_gate_b/m2_main.log`).
  - **Overall:** 99/99. Logs are in `neon_gate_b/clone_suite.log` and `m2_main.log`.
- **`test_r2_mutants`**, under `envs\simheat-use\python.exe` in the main checkout: **6/6 OK** (26.4 s).
- **Track-1 R2 archive replay:**
  - **How it was run:** `scripts/m2_replay.py run neon_gb 4` from the clean clone, with `PHYSLAB_CORPUS_ROOT` set to the main checkout.
  - **Result:** **100 of 100 cases**, comprising 29 R1 benchmarks and 71 archived R2 R-mo submissions (`replay_neon_gb.json`).
  - **Against `head2`** (Opus's post-Gate-A replay): `new_refusals = []`, `new_accepts = []`, `nonidentical = []` (tolerance 1e-12 relative, every pre-existing leaf).
  - **Against `neon_rr`** (the Gate-A re-review replay): the same, all three empty.
  - **Against Opus's `gateb`:** the same, all three empty.
  - **Warnings:** recorded in all 100 cases. The diff reports no new acceptance or refusal.
  - **Wall time:** 1,279 s. This is not a speed witness: there was a cold cache in the new clone, and I ran it concurrently with probes.
  - **Conclusion:** no Wave-1 change.
- **Kernel:** `wc -l physlab/*.py` is 3,297, minus `review.py` (104, outside the cap per C-08), which gives **3,193 ≤ 3,200**. This is unchanged since `28cdad1`.
- **Pack:** 79 ≤ 300.
- **Protected checkouts** (read-only: HEAD and porcelain count): all match `GATE_B_REPORT.md` §5.
  - multiphysics `6e613f5` (0), sim_heat `f3b8842` (1), sim_heat-use `ac5f643` (0), sim_fl `b07f476` (55)
  - new_therm `7b08bf3` (0), sim_therm `f50fe26` (0), multiagent `841f857` (0)
  - snapshots `4bba3ad0cd`, `b07f4768eb` and `ac5f643cbd` (0 each)
- **Escrow:** `.physlab_tmp/r2_escrow/` has 13 files. The SHA-256 and mtime of each are identical before and after my session, and none is newer than `GATE_A_REPORT.md`.
- **Frozen paths:** `r2/`, `docs/r2_evaluation_report.md`, `docs/post_r2/` and `docs/m_next_1/` have no diff since `28cdad1`.
- **Ownership (RC-8d).** `7fe851c` and `5ea5ffe` touch only `benchmarks/r3a/oracles/**`, `tests/r3a_oracles/**` and Neon's handoff returns. No Opus commit in range touches those paths.

### Item 7: anything else
- AD-1 to AD-8 above.
- I found no false-acceptance path in the diff beyond N-5, which is already disclosed and deferred, with the interim guard recommended in AD-2.

## 4. Disposition of B-1 to B-7 and N-5

| # | Disposition | Evidence and reasoning |
| --- | --- | --- |
| **B-1** | **Accept.** | The diff is exactly the three assertions: `test_lint_and_registry.py:259` (`active_wave` 2), `:280` (Resistor admitted), and `test_m2_foundations.py:199` (only `Pin` is `reference_required`). No other R1 or M2 test changed. Wave gating is still witnessed: `test_wave_gate` refuses the same row at `active_wave = 1`. |
| **B-2** | **Accept** (clarification), plus the AD-5 nit. | Layer A evaluates bounds as Modelica, and the `^` form refuses `TransformerSingularM` and my `xf_basic_*_M` probes. The `**` form is silently skipped, which I reproduced (it is N-5). |
| **B-3** | **Accept. Mandatory `Lm1` is the right zero-Python remedy.** | **Reproduced:** with `Lm1` removed from `mandatory` and from the model, `SmokeIdealTransformer` gives `RF-WARNING` (W-PARAM-START is fatal), so the row as listed in [N§4.1] is unusable. **Alternatives are worse:** classifying W-PARAM-START as benign is a closed-world warning exemption that would also hide a genuinely unset parameter anywhere (fail-open), and the row cannot supply a default without Python. With `considerMagnetization = false` enforced, `Lm1` is provably inert: `psim1 = 0` and `im1 = 0` in MSL. The `Lm1 > 0` bound is harmless. **Cost:** friction only (a traced parameter for an inert value). Adding `Lm1` to `literal_ok` would reduce it, which is optional. |
| **B-4** | **Accept, with an amendment.** | **Reproduced:** without `Interval`, E4 gives `RF-REFINEMENT` (`event_time_dev = 2.94e-6 s`, against a limit of about 1e-6 to 2e-6 s); with it, `verified`. **Legitimate, not a mask:**<br>(i) `receipt.py:376-382` takes `count = ceil(duration / min(duration/500, min_period/100, Interval))`, so an author's `Interval` can only *refine* the grid, never coarsen it;<br>(ii) both grids are still checked, and the 10× run is still compared;<br>(iii) the oracle passes independently at the refined grid (E4 margin 5.6e-4).<br>**Amendment:** the underlying fragility is real but fail-closed (AD-1: a nearby in-bound `G_off = 5e-6` is refused through event-count mismatch). Record it as **N-6** for the close-out (event pairing tolerant to near-coincident events), and note in B-4 that `Interval` is a benchmark-specific mitigation, not the general fix. |
| **B-5** | **Accept, with the cost recorded as reproduced.** | `n1`/`n2` on one ground is the standard idiom and passes (`xf_*_shared_ground`, `SmokeTwoWaySources`). **The cost is confirmed:** a `p1`–`n1` winding short lints clean and can simulate `verified` (AD-3). The circuit is degenerate but energy-consistent, so this is not a physics false acceptance. The port-group-scoped `A-10b` in the close-out is endorsed. |
| **B-6** | **Accept (a) to (e)**, and add AD-6 (`nperiod`) to the record. | (a) The IDs match `test_rows_and_connectors`. (b) The `Ohm` floor is present. (c) is witnessed, and its witness discriminates (kernel mutation, item 4). (d) matches the OnePort sign convention. (e) is consistent with [N§4.2.5]: B-07 is the init authority, and `EmfCapDoubleInit` gives `RF-INIT/B-07`. |
| **B-7** | **Accept as a record.** | The values are unchanged (SHA-256), and E0c and E1 now evaluate and pass `compare()`. **Limit:** the role-level Neon authored this fix, so this review cannot count as an independent review of it. Opus's acceptance in `GATE_B_REPORT.md` §2 is the non-author review on record. This session's contribution is the closed-form agreement for E0c `E_elec` and E1 `P_source` (item 2). |
| **N-5** | **Accept the deferral**, with an interim guard. | Reproduced (AD-2). Keep the kernel fix (validate every bound at registry load, fail closed) in the close-out with N-1 to N-3 and the new N-6. Until then, add a test-only guard that every active row's `bounds` evaluates to a `bool` (zero Python in `physlab/`). |

## 5. Reproduce
Scratch is under `.physlab_tmp/m_next_2/neon_gate_b/` (gitignored); the clean clones are `.physlab_tmp/ngb` and `.physlab_tmp/ngm`.

```
git rev-parse HEAD   # 63617aad750cd2d200271bcab5991f336e17101f
git diff --name-only 28cdad1 HEAD -- "physlab/*.py"   # empty
python probes/lint_probes.py <repo>            # 54/54 as expected
python probes/registry_mutations.py <repo>     # 10/10 discriminate
python probes/sim_probes.py <repo> <probe...>  # oracle, ledger, B-3, B-4, B-04 and EMF-support probes
python -I probes/closed_form.py <repo>         # under simheat-use (numpy)
# clean clone .physlab_tmp/ngb: the GATE_B_REPORT.md §6 unittest line; then scripts/m2_replay.py run neon_gb 4 and diff head2 / neon_rr
# kernel mutation in .physlab_tmp/ngm: one line dropping "support" from the transducer branch -> test_emf_moving_support FAILS
```
