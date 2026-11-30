# PhysLab comparative prototype

## I-2 at the 20 s horizon

The frozen CLI reproduced plog call #28 with OpenModelica 1.27.1, MSL 4.1.0 and DASSL. The checkout's physlab/ tree matches d358de8 byte for byte. Local Python 3.10 used a scratch-only tomllib shim backed by installed tomli. The receipt records **RF-RUNTIME in the refined run** (10,000 intervals, rtol 1e-9, 2 ms maximum step). The base run completed (1,001 intervals, rtol 1e-8) with H = 179.9999988195799 J and f_liq = 0.9999999934421105 at 20 s.


The reproduced command, run from the checkout root:

    python -m physlab.cli simulate C:\z\P2\i2\CooledRails.mo --allow-pack --stop-time 20 --intervals 1000 --rtol 1e-8 --override incline_sine=0.53103660439402522 --work-dir .physlab_tmp/zu/cli
The native diagnostic from PhaseChangeBody.mo:17:3–17:60 reads

    The following assertion has been violated at time 20.000000
    ((pcm.f_liq >= 0.0 and pcm.f_liq <= 1.0)) --> "Variable violating min/max constraint: 0.0 <= pcm.f_liq <= 1.0, has value: 1"

The generated assertion formats the value with g. The refined CSV retains **1.000000000000127** on the first, pre-switch row at t = 20 s and **1** on the second, post-switch row at the same time. Both rows have H = 180.0000000000229 J, with J = 180 J. The first row uses the plateau branch H/J while the solver still holds the H ≤ J relation true. The second uses the liquid branch with f_liq = 1 and T = 318.1500000000063 K. Generated C uses relationhysteresis for the phase relation and a separate ≤ 1.0 comparison for the bound. This is a timing and rounding artifact at the phase event. The strict bound sees a numerically extrapolated pre-switch value. OMC logs the assertion at info level and completes successfully, while the CLI refuses on LOG_ASSERT.

| Direct OMC control | Result |
| --- | --- |
| Same point, 19.99 s, refined settings | No assertion. H = 179.8813031900 J and f_liq = 0.9993405733 at stop. |
| Same point, 20.03125 s, 10,000 intervals | No assertion. The event pair near 20 s contains f_liq = 1.000000000000201 then 1. H = 180.3702596253 J at stop. |
| Same point, 25 s, 10,000 intervals | No assertion. The pair near 20 s contains 1.000000000000203 then 1. |
| Same point, 25 s, 12,500 intervals | The original 2 ms grid reproduces the assertion near 20 s, before OMC logs the phase state event. At 25 s f_liq = 1. This run isolates the assertion from the stop-time event. |
| Restart from 19.99 s and separately from 20.03125 s | Initialized H, rod displacement and rod velocity from the source trajectories. Both finished at 25 s with f_liq = 1, no assertion, and final H within 2.4e-10 J of the uninterrupted 2 ms run. |
| Neighboring inclines at the 20 s stop | No assertions for 0.53103660192111912, 0.53103660439412581 or 0.53103720108081187. The lower point ends below J. Both upper points switch before the stop and end at f_liq = 1. |
| Invalid latent heat and a sustained excursion | L_f = −120000 triggers the component's initialization assertion. The separate bounded-signal model with gain 0.98 passes. With gain 1.02 it reports f_liq = 1.00062 at 19.62 s and continues above 1 through 20 s, ending at 1.02. OMC still exits successfully for this genuine violation. |

The refusal blocks the exact frozen-CLI claim at this parameter and horizon. The controls support a transition near 20 s and a bracket from the neighboring inclines at the tested resolution. The exact ordering of the transition and the 20 s horizon at the refused point remains unresolved. The smallest current handling is to retain the refusal and attach this qualified explanation and bracket. If a later revision needs this point to pass, the local candidate for testing is event-free saturation of the reported fraction within [0,1], preserving the enthalpy law and the temperature phase events. A broad log downgrade would also admit the sustained excursion control.

## Native accounting and conditional response

All cases use native Modelica trajectories on 1,000 and 4,000 output intervals, DASSL rtol 1e-9 and maximum step equal to grid spacing. The Python check takes the inventory difference from time zero and subtracts the trapezoidal integral of signed supplies at every row. The refined check uses a 1e-4 J tolerance for this experiment. The maximum absolute residuals below cover the full window.

| Case | 1,000 intervals (J) | 4,000 intervals (J) | Disposition |
| --- | ---: | ---: | --- |
| Gas U with explicit ambient work | 2.27e-7 | 1.44e-8 | Closes |
| Gas E′ with flange work | 2.27e-7 | 1.44e-8 | Closes |
| Gas U with ambient work omitted | 30.00000023 | 30.00000001 | Fails |
| Integral-defined circular inventory | 2.27e-7 | 1.44e-8 | Numerically closes. Reject its storage provenance. |
| Reciprocal motor, reversed or reference | 4.28e-4 | 2.68e-5 | Both close on refinement. The reversed case fails intent review. |
| Prescribed actuator's spring-damper load | 5.00e-7 | 3.13e-8 | Closes for the load boundary. |

- **Gas and massless piston, 0–4 s.** Heat and work are positive into the declared boundary, and positive piston velocity increases V. The flange sees P_f = −(p−p_a) dV/dt. Ambient contributes P_a = −p_a dV/dt. For the gas's internal energy U = Cv T, use Q_in + P_f + P_a. With constant p_a = 100000 Pa, E′ = U + p_a V books the ambient term in the inventory, and its supply is Q_in + P_f. The independently state-derived inventory changes are 58.7351 and 88.7351 J. Omitting ambient work from U gives a signed residual of −30 J, as predicted by −p_a ΔV. The circular case evolves der(circular) = Q_in + P_f. The same supply defines its storage, so closure follows by construction.
- **DC motor, 0–4 s.** The inventory is L i²/2 + J w²/2. Positive electrical input is V i and the outward losses are R i² and b w². Taking e = σ k w and τ = σ k i makes e i = τ w for either polarity. The stipulated orientation is positive torque and speed for positive drive from rest. Both runs finish at +4.29266 A with equal energy residuals, but the reversed run gives −1.71706 N·m and −8.55138 rad/s versus +1.71706 N·m and +8.55138 rad/s for the reference. The direction comparison is an intent check against the stipulated convention.
- **Conditional actuator claim, 0–2 s.** If the custom PrescribedStroke exactly imposes x = 0.1 m × (t/2 s)² on a grounded, initially unstrained linear spring-damper (100 N/m, 5 N·s/m), the load needs +10.5 N into its driven flange at 2 s. The independent expression 100 x + 5 v gives that force at x = 0.1 m and v = 0.1 m/s. Native OMC gives the same result. The spring gains 0.500 J and the damper dissipates about 0.03333 J, with load input load.flange_b.f × v. The prescribed-motion idealization fixes the trajectory. Drive supply, force limits and efficiency are outside the scope of this claim. The custom component runs directly with the standard library and the external check.

## Evidence record and reproduction

For each case, retain the exact claim, time window, states and initial conditions, parameter bindings and units, source and effective inputs, toolchain identities, solver settings and trajectory hashes. Record the boundary, orientation, supply signals, inventory provenance, quadrature, tolerance, signed end residual and maximum residual on both grids. Record whether numerical closure, physical accounting and intent support the claim. For I-2 additionally retain the raw diagnostic, base/refined identity, the paired event rows in order, and the distinction between the observed refusal and the qualified phase bracket. For the actuator retain the prescribed law, tested load response, required flange effort, and the drive properties outside the scope of the result.

Run **python run_native.py --repo <frozen-checkout>** to build and simulate all cases. It prints the scratch output directory and writes native logs, CSVs and run records there. Run **python check_balances.py <scratch-output>** to recompute the accounting checks. I2_CLI_RECEIPT.json, I2_NATIVE_LOGS.txt, I2_NATIVE_RUNS.json, ACCOUNTING_RUNS.json and ACCOUNTING_RESIDUALS.json preserve the run references and results.

