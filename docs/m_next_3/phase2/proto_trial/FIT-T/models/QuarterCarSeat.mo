model QuarterCarSeat
  "Step 3: quarter car (wheel 40 kg, body 300 kg) with seated occupant (70 kg) on a washboard road.
   Vertical motion only; all displacements measured from static equilibrium, so gravity drops out
   of the (linear) dynamics and only sets the static position."
  import Modelica.Constants.pi;
  parameter Real mw(unit="kg") = 40 "wheel assembly (unsprung) mass";
  parameter Real mb(unit="kg") = 300 "body share of this corner";
  parameter Real mo(unit="kg") = 70 "occupant + moving seat parts";
  parameter Real kt(unit="N/m") = 180e3 "tyre stiffness (no tyre damping)";
  parameter Real ks(unit="N/m") = 18e3 "suspension spring";
  parameter Real cs(unit="N.s/m") = 1200 "suspension damper";
  parameter Real kc(unit="N/m") = 45e3 "seat cushion spring";
  parameter Real cc(unit="N.s/m") = 1000 "seat cushion damper";
  parameter Real Y0(unit="m") = 0.010 "road amplitude";
  parameter Real lambda(unit="m") = 8 "road wavelength";
  parameter Real v(unit="m/s") = 16 "forward speed";
  final parameter Real omega(unit="rad/s") = 2*pi*v/lambda "road excitation frequency";

  Real y(unit="m") "road contact point height";
  Real xw(unit="m", start=0, fixed=true) "wheel displacement";
  Real xb(unit="m", start=0, fixed=true) "body displacement";
  Real xo(unit="m", start=0, fixed=true) "occupant displacement";
  Real vw(unit="m/s", start=0, fixed=true);
  Real vb(unit="m/s", start=0, fixed=true);
  Real vo(unit="m/s", start=0, fixed=true);
  Real ao(unit="m/s2") "occupant acceleration";
  Real Ft(unit="N") "tyre force on wheel (up positive)";
  Real Fs(unit="N") "suspension force on body (spring + damper), up positive";
  Real Fsd(unit="N") "suspension damper force on body";
  Real Fc(unit="N") "seat cushion force on occupant, up positive";
  Real Fcd(unit="N") "seat damper force on occupant";
  Real P_susp(unit="W") "power dissipated in suspension damper";
  Real P_seat(unit="W") "power dissipated in seat damper";
  Real E_susp(unit="J", start=0, fixed=true) "heat rejected by suspension damper";
  Real E_seat(unit="J", start=0, fixed=true) "heat rejected by seat damper";
  Real W_road(unit="J", start=0, fixed=true) "work done by the road on the tyre";
  Real E_store(unit="J") "kinetic + elastic energy about equilibrium";
equation
  y = Y0*sin(omega*time);
  // spring/damper force laws
  Ft = kt*(y - xw);
  Fsd = cs*(vw - vb);
  Fs = ks*(xw - xb) + Fsd;
  Fcd = cc*(vb - vo);
  Fc = kc*(xb - xo) + Fcd;
  // equations of motion
  der(xw) = vw;
  der(xb) = vb;
  der(xo) = vo;
  mw*der(vw) = Ft - Fs;
  mb*der(vb) = Fs - Fc;
  mo*der(vo) = Fc;
  ao = der(vo);
  // dissipation and energy bookkeeping
  P_susp = Fsd*(vw - vb);
  P_seat = Fcd*(vb - vo);
  der(E_susp) = P_susp;
  der(E_seat) = P_seat;
  der(W_road) = Ft*der(y);
  E_store = 0.5*(mw*vw^2 + mb*vb^2 + mo*vo^2) + 0.5*(kt*(y - xw)^2 + ks*(xw - xb)^2 + kc*(xb - xo)^2);
  annotation(experiment(StopTime=40, Interval=0.005, Tolerance=1e-8));
end QuarterCarSeat;
