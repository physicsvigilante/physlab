# G-eq prototype — F4_base (`LaminarWaterPipe`)

Source: `F4/base/rep1/att1/model.mo`

### View 3 — observable sign & alias chains (from *_init.xml + *_info.json)

- **V_flow** [m3/s] := `pipe.V_flow`
    - `pipe.V_flow = +pipe.volumeFlow`
- **T_out** [K] := `pipe.T`
    - `pipe.T = (pipe.h / pipe.medium.cp)`

### View 1 — declarative component laws (from flat.mo)

**Connection sets (equal potentials):**
- inlet.constantAmbientPressure = inlet.flowPort.p = inlet.pAmbient = pipe.flowPort_a.p
- inlet.T = inlet.TAmbient = inlet.constantAmbientTemperature
- outlet.constantAmbientPressure = outlet.flowPort.p = outlet.pAmbient = pipe.flowPort_b.p
- outlet.T = outlet.TAmbient = outlet.constantAmbientTemperature
- outlet.flowPort.h = pipe.flowPort_b.h
- pipe.V_flow = pipe.volumeFlow
- inlet.flowPort.h = pipe.flowPort_a.h

**Flow balances (Σ flow = 0 at each node):**
- `pipe.flowPort_a.m_flow + inlet.flowPort.m_flow = 0.0`
- `pipe.flowPort_a.H_flow + inlet.flowPort.H_flow = 0.0`
- `outlet.flowPort.m_flow + pipe.flowPort_b.m_flow = 0.0`
- `outlet.flowPort.H_flow + pipe.flowPort_b.H_flow = 0.0`
- `pipe.Q_flowHeatPort = 0.0`
- `pipe.flowPort_a.m_flow + pipe.flowPort_b.m_flow = 0.0`
- `pipe.flowPort_a.H_flow + pipe.flowPort_b.H_flow + pipe.Q_flow = 0.0`

**Component equations:**
- `inlet`:
    - `inlet.T_port = inlet.flowPort.h / inlet.medium.cp`
    - `inlet.T = inlet.h / inlet.medium.cp`
    - `inlet.flowPort.H_flow = semiLinear(inlet.flowPort.m_flow, inlet.flowPort.h, inlet.h)`
- `outlet`:
    - `outlet.T_port = outlet.flowPort.h / outlet.medium.cp`
    - `outlet.T = outlet.h / outlet.medium.cp`
    - `outlet.flowPort.H_flow = semiLinear(outlet.flowPort.m_flow, outlet.flowPort.h, outlet.h)`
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

**Parameters referenced:** inlet.constantAmbientPressure=p_atm_fhf + p_in, inlet.constantAmbientTemperature=T_in (=296.0), inlet.flowPort.medium.cp=inlet.medium.cp (=4184.0), inlet.flowPort.medium.cv=inlet.medium.cv (=4184.0), inlet.flowPort.medium.lambda=inlet.medium.lambda (=0.6), inlet.flowPort.medium.nu=inlet.medium.nu (=1e-6), inlet.flowPort.medium.rho=inlet.medium.rho (=995.586), inlet.medium.cp=cp (=4184.0), outlet.constantAmbientPressure=p_atm_fhf + p_out, outlet.constantAmbientTemperature=T_ambient_out (=296.0), outlet.flowPort.medium.cp=outlet.medium.cp (=4184.0), outlet.flowPort.medium.cv=outlet.medium.cv (=4184.0), outlet.flowPort.medium.lambda=outlet.medium.lambda (=0.6), outlet.flowPort.medium.nu=outlet.medium.nu (=1e-6), outlet.flowPort.medium.rho=outlet.medium.rho (=995.586), outlet.medium.cp=cp (=4184.0), pipe.V_flowLaminar=V_flowLaminar (=0.002), pipe.dpLaminar=dpLaminar (=4e5), pipe.flowPort_a.medium.cp=pipe.medium.cp (=4184.0), pipe.flowPort_a.medium.cv=pipe.medium.cv (=4184.0), pipe.flowPort_a.medium.lambda=pipe.medium.lambda (=0.6), pipe.flowPort_a.medium.nu=pipe.medium.nu (=1e-6), pipe.flowPort_a.medium.rho=pipe.medium.rho (=995.586), pipe.flowPort_b.medium.cp=pipe.medium.cp (=4184.0), pipe.flowPort_b.medium.cv=pipe.medium.cv (=4184.0), pipe.flowPort_b.medium.lambda=pipe.medium.lambda (=0.6), pipe.flowPort_b.medium.nu=pipe.medium.nu (=1e-6), pipe.flowPort_b.medium.rho=pipe.medium.rho (=995.586), pipe.frictionLoss=frictionLoss (=1.0), pipe.g=g (=9.8), pipe.h_g=h_g (=0.0), pipe.k=0.0, pipe.medium.cp=cp (=4184.0), pipe.medium.rho=rho (=995.586), pipe.tapT=tapT (=1.0)

### View 2 — causal system the solver integrates (from *_info.json)

**States:**

**Causal sequence (regular section):**
- **[coupled algebraic loop, residual]** ``: `(if pipe.volumeFlow > pipe.V_flowLaminar then pipe.dpLaminar * pipe.volumeFlow / pipe.V_flowLaminar + pipe.k * (pipe.volumeFlow - pipe.V_flowLaminar) ^ 2.0 else if pipe.volumeFlow < (-pipe.V_flowLaminar) then pipe.dpLaminar * pipe.volumeFlow / pipe.V_flowLaminar - pipe.k * (pipe.volumeFlow + pipe.V_flowLaminar) ^ 2.0 else pipe.dpLaminar * pipe.volumeFlow / pipe.V_flowLaminar) - pipe.pressureDrop`
- `pipe.Q_flow := pipe.frictionLoss * pipe.volumeFlow * pipe.pressureDrop`
- `pipe.flowPort_a.m_flow := pipe.volumeFlow * pipe.medium.rho`
- **[coupled algebraic loop, torn]** `outlet.flowPort.H_flow`: `semiLinear(pipe.flowPort_a.m_flow, pipe.h, outlet.h)`
- **[coupled algebraic loop, torn]** `pipe.flowPort_a.H_flow`: `semiLinear(pipe.flowPort_a.m_flow, inlet.h, pipe.h)`
- **[coupled algebraic loop, residual]** ``: `pipe.Q_flow - outlet.flowPort.H_flow + pipe.flowPort_a.H_flow`
- `pipe.T := pipe.h / pipe.medium.cp`
- `pipe.flowPort_b.h := if noEvent(pipe.flowPort_a.m_flow >= 0.0) then pipe.h else outlet.h`
- `pipe.T_b := pipe.flowPort_b.h / pipe.medium.cp`
- `outlet.T_port := pipe.flowPort_b.h / outlet.medium.cp`
- `inlet.flowPort.h := if noEvent(pipe.flowPort_a.m_flow >= 0.0) then inlet.h else pipe.h`
- `pipe.T_a := inlet.flowPort.h / pipe.medium.cp`
- `pipe.dT := if noEvent(pipe.volumeFlow >= 0.0) then pipe.T - pipe.T_a else pipe.T_b - pipe.T`
- `pipe.T_q := pipe.T - (sign(pipe.volumeFlow)) * (1.0 - pipe.tapT) * pipe.dT`
- `inlet.T_port := inlet.flowPort.h / inlet.medium.cp`
