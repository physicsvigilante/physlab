# G-eq prototype — X3_rev (`GasDrivenHydraulicCylinders`)

Source: `X3/rev/rep1/att1/model.mo`

### View 3 — observable sign & alias chains (from *_init.xml + *_info.json)

- **T_gas** [K] := `gas.T`
    - `gas.T`
- **p_gas** [Pa] := `gas.p`
    - `gas.p = (gas.n * gas.R * gas.T / gas.V)`
- **s_recv** [m] := `receiver.flange.s`
    - `receiver.flange.s = +receiver.s = (receiver.m / (receiver.medium.rho * receiver.A))`
- **m_flow** [kg/s] := `receiver.flowPort.m_flow`
    - `receiver.flowPort.m_flow = +line.flowPort_a.m_flow = (line.volumeFlow * line.medium.rho)`

### View 1 — declarative component laws (from flat.mo)

**Connection sets (equal potentials):**
- donor.flange.s = gas.flange_b.s
- gas.F = gas.flange_a.f
- gas.T = gas.heatPort.T = heater.port.T = link.port_b.T
- gas.flange_a.s = ground.flange.s = ground.s0 = load.flange_a.s
- line.V_flow = line.volumeFlow
- donor.flowPort.h = line.flowPort_a.h
- donor.flowPort.p = line.flowPort_a.p
- link.Q_flow = link.port_a.Q_flow
- line.heatPort.T = link.port_a.T
- load.f = load.flange_b.f
- load.flange_b.s = preload.flange.s = receiver.flange.s
- preload.f = preload.flange.f
- line.flowPort_b.h = receiver.flowPort.h
- line.flowPort_b.p = receiver.flowPort.p

**Flow balances (Σ flow = 0 at each node):**
- `load.flange_a.f + ground.flange.f + gas.flange_a.f = 0.0`
- `donor.flange.f + gas.flange_b.f = 0.0`
- `line.flowPort_a.m_flow + donor.flowPort.m_flow = 0.0`
- `line.flowPort_a.H_flow + donor.flowPort.H_flow = 0.0`
- `line.flowPort_b.m_flow + receiver.flowPort.m_flow = 0.0`
- `line.flowPort_b.H_flow + receiver.flowPort.H_flow = 0.0`
- `link.port_a.Q_flow + line.heatPort.Q_flow = 0.0`
- `preload.flange.f + load.flange_b.f + receiver.flange.f = 0.0`
- `link.port_b.Q_flow + heater.port.Q_flow + gas.heatPort.Q_flow = 0.0`
- `donor.s_support = 0.0`
- `receiver.s_support = 0.0`
- `line.flowPort_a.m_flow + line.flowPort_b.m_flow = 0.0`
- `line.flowPort_a.H_flow + line.flowPort_b.H_flow + line.Q_flow = 0.0`
- `preload.s_support = 0.0`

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
- `gas`:
    - `gas.u = /*Real*/(gas.e) * (gas.flange_b.s - gas.flange_a.s - gas.s_0)`
    - `gas.V = gas.V_0 + gas.A * gas.u`
    - `gas.p * gas.V = gas.n * gas.R * gas.T`
    - `gas.F = /*Real*/(gas.e) * gas.A * (gas.p - gas.p_amb)`
    - `gas.flange_b.f = -gas.F`
    - `gas.n * gas.C_v * der(gas.T) = gas.heatPort.Q_flow - gas.p * der(gas.V)`
- `heater`:
    - `heater.port.Q_flow = -heater.Q_flow * (1.0 + heater.alpha * (heater.port.T - heater.T_ref))`
- `line`:
    - `line.dp = line.pressureDrop + line.medium.rho * line.g * line.h_g`
    - `line.Q_flow = line.Q_flowHeatPort + line.Q_friction`
    - `if line.volumeFlow > line.V_flowLaminar then line.pressureDrop = line.dpLaminar / line.V_flowLaminar * line.volumeFlow + line.k * (line.volumeFlow - line.V_flowLaminar) ^ 2.0; elseif line.volumeFlow < (-line.V_flowLaminar) then line.pressureDrop = line.dpLaminar / line.V_flowLaminar * line.volumeFlow - line.k * (line.volumeFlow + line.V_flowLaminar) ^ 2.0; else line.pressureDrop = line.dpLaminar / line.V_flowLaminar * line.volumeFlow; end if`
    - `line.Q_friction = line.frictionLoss * line.volumeFlow * line.pressureDrop`
    - `line.dp = line.flowPort_a.p - line.flowPort_b.p`
    - `line.V_flow = line.flowPort_a.m_flow / line.medium.rho`
    - `line.T_a = line.flowPort_a.h / line.medium.cp`
    - `line.T_b = line.flowPort_b.h / line.medium.cp`
    - `line.dT = if noEvent(line.V_flow >= 0.0) then line.T - line.T_a else line.T_b - line.T`
    - `line.h = line.medium.cp * line.T`
    - `line.T_q = line.T - /*Real*/(noEvent(sign(line.V_flow))) * (1.0 - line.tapT) * line.dT`
    - `line.flowPort_a.H_flow = semiLinear(line.flowPort_a.m_flow, line.flowPort_a.h, line.h)`
    - `line.flowPort_b.H_flow = semiLinear(line.flowPort_b.m_flow, line.flowPort_b.h, line.h)`
- `link`:
    - `link.Q_flow = link.G * link.dT`
    - `link.dT = link.port_a.T - link.port_b.T`
    - `link.port_b.Q_flow = -link.Q_flow`
- `load`:
    - `load.f = load.c * (load.s_rel - load.s_rel0)`
    - `load.s_rel = load.flange_b.s - load.flange_a.s`
    - `load.flange_a.f = -load.f`
- `preload`:
    - `preload.f = -preload.f_constant`
    - `preload.s = preload.flange.s - preload.s_support`
- `receiver`:
    - `receiver.flowPort.p * receiver.A = -receiver.f`
    - `receiver.m = receiver.medium.rho * receiver.A * receiver.s`
    - `der(receiver.m) = receiver.flowPort.m_flow`
    - `receiver.H = receiver.m * receiver.h`
    - `der(receiver.H) = receiver.flowPort.H_flow`
    - `receiver.s = receiver.flange.s - receiver.s_support`
    - `receiver.T_port = receiver.flowPort.h / receiver.medium.cp`
    - `receiver.T = receiver.h / receiver.medium.cp`
    - `receiver.flowPort.H_flow = semiLinear(receiver.flowPort.m_flow, receiver.flowPort.h, receiver.h)`

**Parameters referenced:** donor.A=A_1 (=0.012), donor.L=L_c (=0.2), donor.flowPort.medium.cp=donor.medium.cp (=4184.0), donor.flowPort.medium.cv=donor.medium.cv (=4184.0), donor.flowPort.medium.lambda=donor.medium.lambda (=0.6), donor.flowPort.medium.nu=donor.medium.nu (=1e-6), donor.flowPort.medium.rho=donor.medium.rho (=995.586), donor.medium.cp=cp (=4184.0), donor.medium.rho=rho (=995.586), gas.A=A_1 (=0.012), gas.C_v=Cv_g (=20.785), gas.R=R_g (=8.314), gas.T_max=T_max, gas.T_min=T_min, gas.V_0=V_0 (=0.0024), gas.V_max=V_max, gas.V_min=V_min, gas.n=n_g, gas.p_amb=p_amb (=1e5), gas.s_0=s_0 (=0.08), ground.s0=s0 (=0.0), heater.Q_flow=Q_in (=25.0), heater.T_ref=293.15, heater.alpha=0.0, line.V_flowLaminar=V_flowLaminar (=0.002), line.dpLaminar=dpLaminar (=8e7), line.flowPort_a.medium.cp=line.medium.cp (=4184.0), line.flowPort_a.medium.cv=line.medium.cv (=4184.0), line.flowPort_a.medium.lambda=line.medium.lambda (=0.6), line.flowPort_a.medium.nu=line.medium.nu (=1e-6), line.flowPort_a.medium.rho=line.medium.rho (=995.586), line.flowPort_b.medium.cp=line.medium.cp (=4184.0), line.flowPort_b.medium.cv=line.medium.cv (=4184.0), line.flowPort_b.medium.lambda=line.medium.lambda (=0.6), line.flowPort_b.medium.nu=line.medium.nu (=1e-6), line.flowPort_b.medium.rho=line.medium.rho (=995.586), line.frictionLoss=frictionLoss (=1.0), line.g=g (=9.8), line.h_g=h_g (=0.0), line.k=0.0, line.medium.cp=cp (=4184.0), line.medium.rho=rho (=995.586), line.tapT=1.0, link.G=G_link (=2.5), load.c=k_load (=6000.0), load.s_rel0=springRest, preload.f_constant=f_constant, receiver.A=A_2 (=0.024), receiver.L=L_c (=0.2), receiver.flowPort.medium.cp=receiver.medium.cp (=4184.0), receiver.flowPort.medium.cv=receiver.medium.cv (=4184.0), receiver.flowPort.medium.lambda=receiver.medium.lambda (=0.6), receiver.flowPort.medium.nu=receiver.medium.nu (=1e-6), receiver.flowPort.medium.rho=receiver.medium.rho (=995.586), receiver.medium.cp=cp (=4184.0), receiver.medium.rho=rho (=995.586)

### View 2 — causal system the solver integrates (from *_info.json)

**States:**
- `donor.H` [J] — Enthalpy of medium
- `gas.T` [K] — 
- `gas.V` [m3] — 
- `receiver.H` [J] — Enthalpy of medium
- `receiver.m` [kg] — Mass of medium

**Causal sequence (regular section):**
- `gas.p := gas.n * gas.R * gas.T / gas.V`
- `donor.f := (gas.e) * gas.A * (gas.p - gas.p_amb)`
- `donor.flowPort.p := (-donor.f) / donor.A`
- `receiver.s := receiver.m / (receiver.medium.rho * receiver.A)`
- `load.s_rel := receiver.s - ground.s0`
- `load.f := load.c * (load.s_rel - load.s_rel0)`
- `receiver.f := preload.f_constant - load.f`
- `line.flowPort_b.p := (-receiver.f) / receiver.A`
- `line.dp := donor.flowPort.p - line.flowPort_b.p`
- `line.pressureDrop := line.dp - line.medium.rho * line.g * line.h_g`
- **[coupled algebraic loop, residual]** ``: `(if line.volumeFlow > line.V_flowLaminar then line.dpLaminar * line.volumeFlow / line.V_flowLaminar + line.k * (line.volumeFlow - line.V_flowLaminar) ^ 2.0 else if line.volumeFlow < (-line.V_flowLaminar) then line.dpLaminar * line.volumeFlow / line.V_flowLaminar - line.k * (line.volumeFlow + line.V_flowLaminar) ^ 2.0 else line.dpLaminar * line.volumeFlow / line.V_flowLaminar) - line.pressureDrop`
- `line.flowPort_a.m_flow := line.volumeFlow * line.medium.rho`
- `der(donor.s) := (-line.flowPort_a.m_flow) / (donor.medium.rho * donor.A)`
- `der(gas.u) := (gas.e) * der(donor.s)`
- `der(gas.V) := gas.A * der(gas.u)`
- `der(receiver.m) := line.flowPort_a.m_flow`
- `der(donor.m) := -line.flowPort_a.m_flow`
- `line.Q_friction := line.frictionLoss * line.volumeFlow * line.pressureDrop`
- `ground.flange.f := load.f - donor.f`
- `receiver.h := receiver.H / receiver.m`
- `receiver.T := receiver.h / receiver.medium.cp`
- `heater.port.Q_flow := (-heater.Q_flow) * (1.0 + heater.alpha * (gas.T - heater.T_ref))`
- `gas.u := (gas.V - gas.V_0) / gas.A`
- `donor.s := gas.u / (gas.e) - ((-ground.s0) - gas.s_0)`
- `donor.m := donor.medium.rho * donor.A * donor.s`
- `donor.h := donor.H / donor.m`
- `donor.T := donor.h / donor.medium.cp`
- **[coupled algebraic loop, torn]** `line.flowPort_a.H_flow`: `semiLinear(line.flowPort_a.m_flow, donor.h, line.h)`
- **[coupled algebraic loop, torn]** `line.flowPort_b.H_flow`: `-semiLinear(line.flowPort_a.m_flow, line.h, receiver.h)`
- **[coupled algebraic loop, torn]** `line.T_q`: `line.h / line.medium.cp`
- **[coupled algebraic loop, torn]** `line.Q_flow`: `(-line.flowPort_a.H_flow) - line.flowPort_b.H_flow`
- **[coupled algebraic loop, torn]** `link.dT`: `line.T_q - gas.T`
- **[coupled algebraic loop, torn]** `link.Q_flow`: `link.G * link.dT`
- **[coupled algebraic loop, residual]** ``: `line.Q_friction + (-link.Q_flow) - line.Q_flow`
- `gas.heatPort.Q_flow := link.Q_flow - heater.port.Q_flow`
- `der(gas.T) := (gas.heatPort.Q_flow - gas.p * der(gas.V)) / (gas.n * gas.C_v)`
- `line.flowPort_b.h := if noEvent(line.flowPort_a.m_flow >= 0.0) then line.h else receiver.h`
- `receiver.T_port := line.flowPort_b.h / receiver.medium.cp`
- `line.T_b := line.flowPort_b.h / line.medium.cp`
- `der(receiver.H) := -line.flowPort_b.H_flow`
- `der(donor.H) := -line.flowPort_a.H_flow`
- `donor.flowPort.h := if noEvent(line.flowPort_a.m_flow >= 0.0) then donor.h else line.h`
- `donor.T_port := donor.flowPort.h / donor.medium.cp`
- `line.T_a := donor.flowPort.h / line.medium.cp`
- `line.dT := if noEvent(line.volumeFlow >= 0.0) then line.T_q - line.T_a else line.T_b - line.T_q`
