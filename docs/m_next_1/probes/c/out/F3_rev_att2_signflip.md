# G-eq prototype — F3_rev_att2_signflip (`CoupledLiquidCylinders`)

Source: `F3/rev/rep1/att2/model.mo`

### View 3 — observable sign & alias chains (from *_init.xml + *_info.json)

- **s_recv** [m] := `recv.s`
    - `recv.s = (recv.m / (recv.medium.rho * recv.A))`
- **p_donor** [Pa] := `donor.flowPort.p`
    - `donor.flowPort.p = (pipe.flowPort_b.p + pipe.dp)`
- **p_recv** [Pa] := `recv.flowPort.p`
    - `recv.flowPort.p = +pipe.flowPort_b.p = ((-recv.f) / recv.A)`
- **F_drive** [N] := `drive.flange.f`
    - `drive.flange.f = −donor.f = −((-donor.flowPort.p) * donor.A)`
- **T_recv** [K] := `recv.T`
    - `recv.T = (recv.h / recv.medium.cp)`

### View 1 — declarative component laws (from flat.mo)

**Connection sets (equal potentials):**
- donor.flange.s = drive.flange.s
- drive.s = drive.s_ref = stroke.y
- ground.flange.s = ground.s0 = load.flange_a.s
- load.f = load.flange_b.f
- pipe.V_flow = pipe.volumeFlow
- donor.flowPort.h = pipe.flowPort_a.h
- donor.flowPort.p = pipe.flowPort_a.p
- load.flange_b.s = recv.flange.s
- pipe.flowPort_b.h = recv.flowPort.h
- pipe.flowPort_b.p = recv.flowPort.p

**Flow balances (Σ flow = 0 at each node):**
- `pipe.flowPort_a.m_flow + donor.flowPort.m_flow = 0.0`
- `pipe.flowPort_a.H_flow + donor.flowPort.H_flow = 0.0`
- `drive.flange.f + donor.flange.f = 0.0`
- `pipe.flowPort_b.m_flow + recv.flowPort.m_flow = 0.0`
- `pipe.flowPort_b.H_flow + recv.flowPort.H_flow = 0.0`
- `load.flange_b.f + recv.flange.f = 0.0`
- `ground.flange.f + load.flange_a.f = 0.0`
- `donor.s_support = 0.0`
- `recv.s_support = 0.0`
- `drive.v = 0.0`
- `drive.a = 0.0`
- `drive.s_support = 0.0`
- `pipe.Q_flowHeatPort = 0.0`
- `pipe.flowPort_a.m_flow + pipe.flowPort_b.m_flow = 0.0`
- `pipe.flowPort_a.H_flow + pipe.flowPort_b.H_flow + pipe.Q_flow = 0.0`

**Component equations:**
- `donor`:
    - `donor.flowPort.p * donor.A = -donor.f`
    - `donor.m = donor.medium.rho * donor.A * donor.s`
    - `der(donor.m) = donor.flowPort.m_flow`
    - `donor.H = donor.m * donor.h`
    - `der(donor.H) = donor.flowPort.H_flow`
    - `donor.s = donor.flange.s - donor.s_support`
    - `donor.T_port = donor.flowPort.h / donor.medium.cp`
    - `donor.T = donor.h / donor.medium.cp`
    - `donor.flowPort.H_flow = semiLinear(donor.flowPort.m_flow, donor.flowPort.h, donor.h)`
- `drive`:
    - `drive.s = drive.flange.s - drive.s_support`
- `load`:
    - `load.f = load.c * (load.s_rel - load.s_rel0)`
    - `load.s_rel = load.flange_b.s - load.flange_a.s`
    - `load.flange_a.f = -load.f`
- `pipe`:
    - `pipe.dp = pipe.pressureDrop + pipe.medium.rho * pipe.g * pipe.h_g`
    - `pipe.Q_flow = pipe.Q_flowHeatPort + pipe.Q_friction`
    - `if pipe.volumeFlow > pipe.V_flowLaminar then pipe.pressureDrop = pipe.dpLaminar / pipe.V_flowLaminar * pipe.volumeFlow + pipe.k * (pipe.volumeFlow - pipe.V_flowLaminar) ^ 2.0; elseif pipe.volumeFlow < (-pipe.V_flowLaminar) then pipe.pressureDrop = pipe.dpLaminar / pipe.V_flowLaminar * pipe.volumeFlow - pipe.k * (pipe.volumeFlow + pipe.V_flowLaminar) ^ 2.0; else pipe.pressureDrop = pipe.dpLaminar / pipe.V_flowLaminar * pipe.volumeFlow; end if`
    - `pipe.Q_friction = pipe.frictionLoss * pipe.volumeFlow * pipe.pressureDrop`
    - `pipe.dp = pipe.flowPort_a.p - pipe.flowPort_b.p`
    - `pipe.V_flow = pipe.flowPort_a.m_flow / pipe.medium.rho`
    - `pipe.T_a = pipe.flowPort_a.h / pipe.medium.cp`
    - `pipe.T_b = pipe.flowPort_b.h / pipe.medium.cp`
    - `pipe.dT = if noEvent(pipe.V_flow >= 0.0) then pipe.T - pipe.T_a else pipe.T_b - pipe.T`
    - `pipe.h = pipe.medium.cp * pipe.T`
    - `pipe.T_q = pipe.T - /*Real*/(noEvent(sign(pipe.V_flow))) * (1.0 - pipe.tapT) * pipe.dT`
    - `pipe.flowPort_a.H_flow = semiLinear(pipe.flowPort_a.m_flow, pipe.flowPort_a.h, pipe.h)`
    - `pipe.flowPort_b.H_flow = semiLinear(pipe.flowPort_b.m_flow, pipe.flowPort_b.h, pipe.h)`
- `recv`:
    - `recv.flowPort.p * recv.A = -recv.f`
    - `recv.m = recv.medium.rho * recv.A * recv.s`
    - `der(recv.m) = recv.flowPort.m_flow`
    - `recv.H = recv.m * recv.h`
    - `der(recv.H) = recv.flowPort.H_flow`
    - `recv.s = recv.flange.s - recv.s_support`
    - `recv.T_port = recv.flowPort.h / recv.medium.cp`
    - `recv.T = recv.h / recv.medium.cp`
    - `recv.flowPort.H_flow = semiLinear(recv.flowPort.m_flow, recv.flowPort.h, recv.h)`
- `stroke`:
    - `stroke.y = stroke.offset + (if time < stroke.startTime then 0.0 else if time < stroke.startTime + stroke.duration then (time - stroke.startTime) * stroke.height / stroke.duration else stroke.height)`

**Parameters referenced:** donor.A=A_1 (=0.012), donor.L=L_c (=0.25), donor.flowPort.medium.cp=donor.medium.cp (=4184.0), donor.flowPort.medium.cv=donor.medium.cv (=4184.0), donor.flowPort.medium.lambda=donor.medium.lambda (=0.6), donor.flowPort.medium.nu=donor.medium.nu (=1e-6), donor.flowPort.medium.rho=donor.medium.rho (=995.586), donor.medium.cp=cp (=4184.0), donor.medium.rho=rho (=995.586), ground.s0=s0 (=0.0), load.c=k_load (=1.2e5), load.s_rel0=s_rel0 (=0.035), pipe.V_flowLaminar=V_flowLaminar (=0.002), pipe.dpLaminar=dpLaminar (=2e7), pipe.flowPort_a.medium.cp=pipe.medium.cp (=4184.0), pipe.flowPort_a.medium.cv=pipe.medium.cv (=4184.0), pipe.flowPort_a.medium.lambda=pipe.medium.lambda (=0.6), pipe.flowPort_a.medium.nu=pipe.medium.nu (=1e-6), pipe.flowPort_a.medium.rho=pipe.medium.rho (=995.586), pipe.flowPort_b.medium.cp=pipe.medium.cp (=4184.0), pipe.flowPort_b.medium.cv=pipe.medium.cv (=4184.0), pipe.flowPort_b.medium.lambda=pipe.medium.lambda (=0.6), pipe.flowPort_b.medium.nu=pipe.medium.nu (=1e-6), pipe.flowPort_b.medium.rho=pipe.medium.rho (=995.586), pipe.frictionLoss=frictionLoss (=1.0), pipe.g=g (=9.8), pipe.h_g=h_g (=0.0), pipe.k=0.0, pipe.medium.cp=cp (=4184.0), pipe.medium.rho=rho (=995.586), pipe.tapT=tapT (=1.0), recv.A=A_2 (=0.03), recv.L=L_c (=0.25), recv.flowPort.medium.cp=recv.medium.cp (=4184.0), recv.flowPort.medium.cv=recv.medium.cv (=4184.0), recv.flowPort.medium.lambda=recv.medium.lambda (=0.6), recv.flowPort.medium.nu=recv.medium.nu (=1e-6), recv.flowPort.medium.rho=recv.medium.rho (=995.586), recv.medium.cp=cp (=4184.0), recv.medium.rho=rho (=995.586), stroke.duration=ramp_duration (=10.0), stroke.height=ramp_height, stroke.offset=s1_i (=0.1), stroke.startTime=ramp_start (=0.0)

### View 2 — causal system the solver integrates (from *_info.json)

**States:**
- `donor.H` [J] — Enthalpy of medium
- `recv.H` [J] — Enthalpy of medium
- `recv.m` [kg] — Mass of medium

**Causal sequence (regular section):**
- `recv.s := recv.m / (recv.medium.rho * recv.A)`
- `load.s_rel := recv.s - ground.s0`
- `recv.f := load.c * (load.s_rel0 - load.s_rel)`
- `pipe.flowPort_b.p := (-recv.f) / recv.A`
- `recv.h := recv.H / recv.m`
- `recv.T := recv.h / recv.medium.cp`
- `der(donor.s) := if time < stroke.startTime then 0.0 else if time < stroke.startTime + stroke.duration then stroke.height * stroke.duration / stroke.duration ^ 2.0 else 0.0`
- `pipe.flowPort_a.m_flow := (-donor.medium.rho) * donor.A * der(donor.s)`
- `der(recv.m) := pipe.flowPort_a.m_flow`
- `pipe.volumeFlow := pipe.flowPort_a.m_flow / pipe.medium.rho`
- `pipe.pressureDrop := if pipe.volumeFlow > pipe.V_flowLaminar then pipe.dpLaminar * pipe.volumeFlow / pipe.V_flowLaminar + pipe.k * (pipe.volumeFlow - pipe.V_flowLaminar) ^ 2.0 else if pipe.volumeFlow < (-pipe.V_flowLaminar) then pipe.dpLaminar * pipe.volumeFlow / pipe.V_flowLaminar - pipe.k * (pipe.volumeFlow + pipe.V_flowLaminar) ^ 2.0 else pipe.dpLaminar * pipe.volumeFlow / pipe.V_flowLaminar`
- `pipe.dp := pipe.pressureDrop + pipe.medium.rho * pipe.g * pipe.h_g`
- `donor.flowPort.p := pipe.flowPort_b.p + pipe.dp`
- `donor.f := (-donor.flowPort.p) * donor.A`
- `pipe.Q_flow := pipe.frictionLoss * pipe.volumeFlow * pipe.pressureDrop`
- `der(donor.m) := -pipe.flowPort_a.m_flow`
- `donor.s := stroke.offset + (if time < stroke.startTime then 0.0 else if time < stroke.startTime + stroke.duration then (time - stroke.startTime) * stroke.height / stroke.duration else stroke.height)`
- `donor.m := donor.medium.rho * donor.A * donor.s`
- `donor.h := donor.H / donor.m`
- `donor.T := donor.h / donor.medium.cp`
- **[coupled algebraic loop, torn]** `pipe.flowPort_a.H_flow`: `semiLinear(pipe.flowPort_a.m_flow, donor.h, pipe.h)`
- **[coupled algebraic loop, torn]** `pipe.flowPort_b.H_flow`: `-semiLinear(pipe.flowPort_a.m_flow, pipe.h, recv.h)`
- **[coupled algebraic loop, residual]** ``: `pipe.Q_flow + pipe.flowPort_b.H_flow + pipe.flowPort_a.H_flow`
- `der(donor.H) := -pipe.flowPort_a.H_flow`
- `der(recv.H) := -pipe.flowPort_b.H_flow`
- `pipe.T := pipe.h / pipe.medium.cp`
- `pipe.flowPort_b.h := if noEvent(pipe.flowPort_a.m_flow >= 0.0) then pipe.h else recv.h`
- `recv.T_port := pipe.flowPort_b.h / recv.medium.cp`
- `pipe.T_b := pipe.flowPort_b.h / pipe.medium.cp`
- `donor.flowPort.h := if noEvent(pipe.flowPort_a.m_flow >= 0.0) then donor.h else pipe.h`
- `donor.T_port := donor.flowPort.h / donor.medium.cp`
- `pipe.T_a := donor.flowPort.h / pipe.medium.cp`
- `pipe.dT := if noEvent(pipe.volumeFlow >= 0.0) then pipe.T - pipe.T_a else pipe.T_b - pipe.T`
- `pipe.T_q := pipe.T - (sign(pipe.volumeFlow)) * (1.0 - pipe.tapT) * pipe.dT`
