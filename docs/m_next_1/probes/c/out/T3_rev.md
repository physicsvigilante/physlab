# G-eq prototype — T3_rev (`ThreeGasChambers`)

Source: `T3/rev/rep1/att1/model.mo`

### View 3 — observable sign & alias chains (from *_init.xml + *_info.json)

- **p_common** [Pa] := `chamber1.p`
    - `chamber1.p = (chamber3.F / chamber1.A + chamber1.p_amb)`
- **T1** [K] := `chamber1.T`
    - `chamber1.T = (chamber1.p * chamber1.V / (chamber1.n * chamber1.R))`
- **T2** [K] := `chamber2.T`
    - `chamber2.T = (chamber2.p * chamber2.V / (chamber2.n * chamber2.R))`
- **T3** [K] := `chamber3.T`
    - `chamber3.T`
- **T_wall** [K] := `thermalWall.T`
    - `thermalWall.T`
- **V1** [m3] := `chamber1.V`
    - `chamber1.V = (chamber1.V_0 + chamber1.A * chamber1.u)`
- **V3** [m3] := `chamber3.V`
    - `chamber3.V`

### View 1 — declarative component laws (from flat.mo)

**Connection sets (equal potentials):**
- chamber1.F = chamber1.flange_a.f
- chamber1.T = chamber1.heatPort.T = wallConductor.port_a.T
- chamber2.F = chamber2.flange_a.f
- chamber2.T = chamber2.heatPort.T = insulation.port.T
- chamber1.flange_b.s = chamber2.flange_a.s
- chamber3.F = chamber3.flange_a.f
- chamber3.T = chamber3.heatPort.T = heater.port.T
- chamber2.flange_b.s = chamber3.flange_a.s
- chamber1.flange_a.s = leftWall.flange.s = leftWall.s0
- chamber3.flange_b.s = rightWall.flange.s = rightWall.s0
- thermalWall.T = thermalWall.port.T = wallConductor.port_b.T
- wallConductor.Q_flow = wallConductor.port_a.Q_flow

**Flow balances (Σ flow = 0 at each node):**
- `chamber1.flange_a.f + leftWall.flange.f = 0.0`
- `chamber2.flange_a.f + chamber1.flange_b.f = 0.0`
- `wallConductor.port_a.Q_flow + chamber1.heatPort.Q_flow = 0.0`
- `chamber3.flange_a.f + chamber2.flange_b.f = 0.0`
- `chamber3.flange_b.f + rightWall.flange.f = 0.0`
- `heater.port.Q_flow + chamber3.heatPort.Q_flow = 0.0`
- `insulation.port.Q_flow + chamber2.heatPort.Q_flow = 0.0`
- `thermalWall.port.Q_flow + wallConductor.port_b.Q_flow = 0.0`

**Component equations:**
- `chamber1`:
    - `chamber1.u = /*Real*/(chamber1.e) * (chamber1.flange_b.s - chamber1.flange_a.s - chamber1.s_0)`
    - `chamber1.V = chamber1.V_0 + chamber1.A * chamber1.u`
    - `chamber1.p * chamber1.V = chamber1.n * chamber1.R * chamber1.T`
    - `chamber1.F = /*Real*/(chamber1.e) * chamber1.A * (chamber1.p - chamber1.p_amb)`
    - `chamber1.flange_b.f = -chamber1.F`
    - `chamber1.n * chamber1.C_v * der(chamber1.T) = chamber1.heatPort.Q_flow - chamber1.p * der(chamber1.V)`
- `chamber2`:
    - `chamber2.u = /*Real*/(chamber2.e) * (chamber2.flange_b.s - chamber2.flange_a.s - chamber2.s_0)`
    - `chamber2.V = chamber2.V_0 + chamber2.A * chamber2.u`
    - `chamber2.p * chamber2.V = chamber2.n * chamber2.R * chamber2.T`
    - `chamber2.F = /*Real*/(chamber2.e) * chamber2.A * (chamber2.p - chamber2.p_amb)`
    - `chamber2.flange_b.f = -chamber2.F`
    - `chamber2.n * chamber2.C_v * der(chamber2.T) = chamber2.heatPort.Q_flow - chamber2.p * der(chamber2.V)`
- `chamber3`:
    - `chamber3.u = /*Real*/(chamber3.e) * (chamber3.flange_b.s - chamber3.flange_a.s - chamber3.s_0)`
    - `chamber3.V = chamber3.V_0 + chamber3.A * chamber3.u`
    - `chamber3.p * chamber3.V = chamber3.n * chamber3.R * chamber3.T`
    - `chamber3.F = /*Real*/(chamber3.e) * chamber3.A * (chamber3.p - chamber3.p_amb)`
    - `chamber3.flange_b.f = -chamber3.F`
    - `chamber3.n * chamber3.C_v * der(chamber3.T) = chamber3.heatPort.Q_flow - chamber3.p * der(chamber3.V)`
- `heater`:
    - `heater.port.Q_flow = -heater.Q_flow * (1.0 + heater.alpha * (heater.port.T - heater.T_ref))`
- `insulation`:
    - `insulation.port.Q_flow = -insulation.Q_flow * (1.0 + insulation.alpha * (insulation.port.T - insulation.T_ref))`
- `thermalWall`:
    - `thermalWall.der_T = der(thermalWall.T)`
    - `thermalWall.C * der(thermalWall.T) = thermalWall.port.Q_flow`
- `wallConductor`:
    - `wallConductor.Q_flow = wallConductor.G * wallConductor.dT`
    - `wallConductor.dT = wallConductor.port_a.T - wallConductor.port_b.T`
    - `wallConductor.port_b.Q_flow = -wallConductor.Q_flow`

**Parameters referenced:** chamber1.A=A_p (=0.04), chamber1.C_v=Cv1 (=20.785), chamber1.R=R_g (=8.314), chamber1.T_max=T_max, chamber1.T_min=T_min, chamber1.V_0=V1_0, chamber1.V_max=V_total, chamber1.V_min=V1_min, chamber1.n=n1 (=1.5), chamber1.p_amb=p_amb (=1e5), chamber1.s_0=L1_0, chamber2.A=A_p (=0.04), chamber2.C_v=Cv2 (=12.471), chamber2.R=R_g (=8.314), chamber2.T_max=T_max, chamber2.T_min=T_min, chamber2.V_0=V2_0, chamber2.V_max=V_total, chamber2.V_min=V2_min, chamber2.n=n2 (=2.5), chamber2.p_amb=p_amb (=1e5), chamber2.s_0=L2_0, chamber3.A=A_p (=0.04), chamber3.C_v=Cv3 (=24.942), chamber3.R=R_g (=8.314), chamber3.T_max=T_max, chamber3.T_min=T_min, chamber3.V_0=V3_0, chamber3.V_max=V_total, chamber3.V_min=V3_min, chamber3.n=n3 (=2.0), chamber3.p_amb=p_amb (=1e5), chamber3.s_0=L3_0, heater.Q_flow=Q_in (=850.0), heater.T_ref=293.15, heater.alpha=0.0, insulation.Q_flow=0.0, insulation.T_ref=293.15, insulation.alpha=0.0, leftWall.s0=0.0, rightWall.s0=s_right, thermalWall.C=C_w (=60.0), wallConductor.G=G_w (=8.0)

### View 2 — causal system the solver integrates (from *_info.json)

**States:**
- `chamber2.V` [m3] — 
- `chamber3.T` [K] — 
- `chamber3.V` [m3] — 
- `thermalWall.T` [K] — Temperature of element

**Causal sequence (regular section):**
- `heater.port.Q_flow := (-heater.Q_flow) * (1.0 + heater.alpha * (chamber3.T - heater.T_ref))`
- `chamber2.u := (chamber2.V - chamber2.V_0) / chamber2.A`
- `chamber3.u := (chamber3.V - chamber3.V_0) / chamber3.A`
- `chamber2.flange_b.s := rightWall.s0 - chamber3.s_0 - chamber3.u`
- `chamber1.flange_b.s := chamber2.flange_b.s - chamber2.s_0 - chamber2.u`
- `chamber1.u := chamber1.flange_b.s - chamber1.s_0`
- `chamber1.V := chamber1.V_0 + chamber1.A * chamber1.u`
- `chamber3.p := chamber3.n * chamber3.R * chamber3.T / chamber3.V`
- `chamber3.F := chamber3.A * (chamber3.p - chamber3.p_amb)`
- `chamber2.p := chamber3.F / chamber2.A + chamber2.p_amb`
- `chamber2.T := chamber2.p * chamber2.V / (chamber2.n * chamber2.R)`
- `chamber1.p := chamber3.F / chamber1.A + chamber1.p_amb`
- `chamber1.T := chamber1.p * chamber1.V / (chamber1.n * chamber1.R)`
- `wallConductor.dT := chamber1.T - thermalWall.T`
- `wallConductor.Q_flow := wallConductor.G * wallConductor.dT`
- `thermalWall.der_T := wallConductor.Q_flow / thermalWall.C`
- `der(thermalWall.T) := thermalWall.der_T`
- **[coupled algebraic loop, torn]** `der(chamber1.T)`: `((-wallConductor.Q_flow) - chamber1.p * der(chamber1.V)) / (chamber1.n * chamber1.C_v)`
- **[coupled algebraic loop, torn]** `der(chamber1.u)`: `der(chamber1.V) / chamber1.A`
- **[coupled algebraic loop, torn]** `der(chamber3.T)`: `((-heater.port.Q_flow) - chamber3.p * der(chamber3.V)) / (chamber3.n * chamber3.C_v)`
- **[coupled algebraic loop, torn]** `der(chamber3.u)`: `der(chamber3.V) / chamber3.A`
- **[coupled algebraic loop, torn]** `der(chamber2.u)`: `(-der(chamber3.u)) - der(chamber1.u)`
- **[coupled algebraic loop, torn]** `der(chamber2.V)`: `chamber2.A * der(chamber2.u)`
- **[coupled algebraic loop, torn]** `der(chamber2.T)`: `(-chamber2.p) * der(chamber2.V) / (chamber2.n * chamber2.C_v)`
- **[coupled algebraic loop, torn]** `der(chamber3.p)`: `der(chamber3.F) / chamber3.A`
- **[coupled algebraic loop, torn]** `der(chamber1.p)`: `der(chamber3.F) / chamber1.A`
- **[coupled algebraic loop, torn]** `der(chamber2.p)`: `der(chamber3.F) / chamber2.A`
- **[coupled algebraic loop, residual]** ``: `der(chamber3.p) * chamber3.V + chamber3.p * der(chamber3.V) - chamber3.n * chamber3.R * der(chamber3.T)`
- **[coupled algebraic loop, residual]** ``: `der(chamber1.p) * chamber1.V + chamber1.p * der(chamber1.V) - chamber1.n * chamber1.R * der(chamber1.T)`
- **[coupled algebraic loop, residual]** ``: `der(chamber2.p) * chamber2.V + chamber2.p * der(chamber2.V) - chamber2.n * chamber2.R * der(chamber2.T)`
- `der(chamber2.flange_b.s) := -der(chamber3.u)`
- `der(chamber1.flange_b.s) := der(chamber1.u)`
