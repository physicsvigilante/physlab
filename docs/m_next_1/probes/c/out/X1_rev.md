# G-eq prototype — X1_rev (`SpringLoadedGasWallPhaseChange`)

Source: `X1/rev/rep1/att1/model.mo`

### View 3 — observable sign & alias chains (from *_init.xml + *_info.json)

- **T_gas** [K] := `gas.T`
    - `gas.T = (gas.p * gas.V / (gas.n * gas.R))`
- **T_wall** [K] := `wall.T`
    - `wall.T`
- **T_pcm** [K] := `pcm.T`
    - `pcm.T = (if pcm.H < 0.0 then pcm.T_m + pcm.H / pcm.C_s else if pcm.H <= pcm.J then pcm.T_m else pcm.T_m + (pcm.H - pcm.J) / pcm.C_l)`
- **H_pcm** [J] := `pcm.H`
    - `pcm.H`
- **V_gas** [m3] := `gas.V`
    - `gas.V`

### View 1 — declarative component laws (from flat.mo)

**Connection sets (equal potentials):**
- gas.F = gas.flange_a.f
- gas.T = gas.heatPort.T = gasWall.port_a.T
- gasWall.Q_flow = gasWall.port_a.Q_flow
- gasWall.port_b.T = wall.T = wall.port.T = wallPcm.port_a.T
- gas.flange_a.s = housing.flange.s = housing.s0 = spring.flange_a.s
- load.f = load.flange.f
- gas.flange_b.s = load.flange.s = spring.flange_b.s
- pcm.T = pcm.port.T = wallPcm.port_b.T
- spring.f = spring.flange_b.f
- wallPcm.Q_flow = wallPcm.port_a.Q_flow

**Flow balances (Σ flow = 0 at each node):**
- `spring.flange_a.f + housing.flange.f + gas.flange_a.f = 0.0`
- `gasWall.port_a.Q_flow + gas.heatPort.Q_flow = 0.0`
- `spring.flange_b.f + load.flange.f + gas.flange_b.f = 0.0`
- `wallPcm.port_a.Q_flow + wall.port.Q_flow + gasWall.port_b.Q_flow = 0.0`
- `pcm.port.Q_flow + wallPcm.port_b.Q_flow = 0.0`
- `load.s_support = 0.0`

**Component equations:**
- `gas`:
    - `gas.u = /*Real*/(gas.e) * (gas.flange_b.s - gas.flange_a.s - gas.s_0)`
    - `gas.V = gas.V_0 + gas.A * gas.u`
    - `gas.p * gas.V = gas.n * gas.R * gas.T`
    - `gas.F = /*Real*/(gas.e) * gas.A * (gas.p - gas.p_amb)`
    - `gas.flange_b.f = -gas.F`
    - `gas.n * gas.C_v * der(gas.T) = gas.heatPort.Q_flow - gas.p * der(gas.V)`
- `gasWall`:
    - `gasWall.Q_flow = gasWall.G * gasWall.dT`
    - `gasWall.dT = gasWall.port_a.T - gasWall.port_b.T`
    - `gasWall.port_b.Q_flow = -gasWall.Q_flow`
- `load`:
    - `load.f = -load.f_constant`
    - `load.s = load.flange.s - load.s_support`
- `pcm`:
    - `der(pcm.H) = pcm.port.Q_flow`
    - `pcm.T = if pcm.H < 0.0 then pcm.T_m + pcm.H / pcm.C_s else if pcm.H <= pcm.J then pcm.T_m else pcm.T_m + (pcm.H - pcm.J) / pcm.C_l`
    - `pcm.f_liq = if pcm.H < 0.0 then 0.0 else if pcm.H <= pcm.J then pcm.H / pcm.J else 1.0`
- `spring`:
    - `spring.f = spring.c * (spring.s_rel - spring.s_rel0)`
    - `spring.s_rel = spring.flange_b.s - spring.flange_a.s`
    - `spring.flange_a.f = -spring.f`
- `wall`:
    - `wall.der_T = der(wall.T)`
    - `wall.C * der(wall.T) = wall.port.Q_flow`
- `wallPcm`:
    - `wallPcm.Q_flow = wallPcm.G * wallPcm.dT`
    - `wallPcm.dT = wallPcm.port_a.T - wallPcm.port_b.T`
    - `wallPcm.port_b.Q_flow = -wallPcm.Q_flow`

**Parameters referenced:** gas.A=A_p (=0.05), gas.C_v=Cv_g (=20.785), gas.R=R_g (=8.314), gas.T_max=T_g_max, gas.T_min=T_g_min, gas.V_0=V_0, gas.V_max=V_max, gas.V_min=V_min, gas.n=n_g (=18.0), gas.p_amb=p_amb (=1e5), gas.s_0=s_0 (=0.0), gasWall.G=G_gw (=10.0), housing.s0=s_0 (=0.0), load.f_constant=f_load, pcm.C_l=pcm.m * pcm.c_l, pcm.C_s=pcm.m * pcm.c_s, pcm.J=pcm.m * pcm.L, pcm.L=L_f (=334000.0), pcm.T_m=T_m (=273.15), pcm.T_max=T_max (=450.0), pcm.T_min=T_min (=250.0), pcm.c_l=c_l (=4200.0), pcm.c_s=c_s (=2100.0), pcm.m=m_pcm (=0.06), spring.c=k_s (=4e4), spring.s_rel0=s_0 (=0.0), wall.C=C_w (=150.0), wallPcm.G=G_wp (=8.0)

### View 2 — causal system the solver integrates (from *_info.json)

**States:**
- `gas.V` [m3] — 
- `pcm.H` [J] — Enthalpy relative to pure solid at T_m; initialized by the author
- `wall.T` [K] — Temperature of element

**Causal sequence (regular section):**
- `housing.flange.f := load.f_constant`
- `pcm.T := if pcm.H < 0.0 then pcm.T_m + pcm.H / pcm.C_s else if pcm.H <= pcm.J then pcm.T_m else pcm.T_m + (pcm.H - pcm.J) / pcm.C_l`
- `wallPcm.dT := wall.T - pcm.T`
- `wallPcm.Q_flow := wallPcm.G * wallPcm.dT`
- `der(pcm.H) := wallPcm.Q_flow`
- `pcm.f_liq := if pcm.H < 0.0 then 0.0 else if pcm.H <= pcm.J then pcm.H / pcm.J else 1.0`
- `gas.u := (gas.V - gas.V_0) / gas.A`
- `load.s := gas.u / (gas.e) - ((-housing.s0) - gas.s_0)`
- `spring.s_rel := load.s - housing.s0`
- `spring.f := spring.c * (spring.s_rel - spring.s_rel0)`
- `gas.F := spring.f - load.f_constant`
- `gas.p := (gas.F - (-gas.p_amb) * gas.A * (gas.e)) / ((gas.e) * gas.A)`
- `gas.T := gas.p * gas.V / (gas.n * gas.R)`
- `gasWall.dT := gas.T - wall.T`
- `gasWall.Q_flow := gasWall.G * gasWall.dT`
- `wall.port.Q_flow := gasWall.Q_flow - wallPcm.Q_flow`
- `wall.der_T := wall.port.Q_flow / wall.C`
- `der(wall.T) := wall.der_T`
- **[coupled algebraic loop, torn]** `der(gas.T)`: `((-gasWall.Q_flow) - gas.p * der(gas.V)) / (gas.n * gas.C_v)`
- **[coupled algebraic loop, torn]** `der(gas.u)`: `der(gas.V) / gas.A`
- **[coupled algebraic loop, torn]** `der(spring.s_rel)`: `der(gas.u) / (gas.e)`
- **[coupled algebraic loop, torn]** `der(spring.f)`: `spring.c * der(spring.s_rel)`
- **[coupled algebraic loop, torn]** `der(gas.p)`: `der(spring.f) / ((gas.e) * gas.A)`
- **[coupled algebraic loop, residual]** ``: `der(gas.p) * gas.V + gas.p * der(gas.V) - gas.n * gas.R * der(gas.T)`
- `der(gas.F) := der(spring.f)`
- `der(load.s) := der(spring.s_rel)`
