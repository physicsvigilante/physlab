model Jump "y steps from 0 to 1 at t = 0.5 (a recorded event)"
  discrete Real y(start=0, fixed=true);
equation
  when time >= 0.5 then
    y = 1;
  end when;
end Jump;
