# G-eq prototype — H1_base (`LumpedBodyHeating`)

Source: `H1/base/rep1/att1/model.mo`

### View 3 — observable sign & alias chains (from *_init.xml + *_info.json)

- **T_body** [K] := `body.T`
    - `body.T`
- **Q_in** [W] := `body.port.Q_flow`
    - `body.port.Q_flow = +conductor.Q_flow = (conductor.G * conductor.dT)`

### View 1 — declarative component laws (from flat.mo)

**Connection sets (equal potentials):**
- body.T = body.port.T = conductor.port_b.T
- conductor.Q_flow = conductor.port_a.Q_flow
- conductor.port_a.T = reservoir.T = reservoir.port.T

**Flow balances (Σ flow = 0 at each node):**
- `conductor.port_a.Q_flow + reservoir.port.Q_flow = 0.0`
- `body.port.Q_flow + conductor.port_b.Q_flow = 0.0`

**Component equations:**
- `body`:
    - `body.der_T = der(body.T)`
    - `body.C * der(body.T) = body.port.Q_flow`
- `conductor`:
    - `conductor.Q_flow = conductor.G * conductor.dT`
    - `conductor.dT = conductor.port_a.T - conductor.port_b.T`
    - `conductor.port_b.Q_flow = -conductor.Q_flow`

**Parameters referenced:** body.C=C1 (=420.0), conductor.G=G1 (=0.35), reservoir.T=T_hot (=360.0)

### View 2 — causal system the solver integrates (from *_info.json)

**States:**
- `body.T` [K] — Temperature of element

**Causal sequence (regular section):**
- `conductor.dT := reservoir.T - body.T`
- `conductor.Q_flow := conductor.G * conductor.dT`
- `body.der_T := conductor.Q_flow / body.C`
- `der(body.T) := body.der_T`
