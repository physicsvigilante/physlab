model I2Restart
  parameter Modelica.Units.SI.Energy H_restart = -60;
  extends CooledRails(H_0=H_restart);
end I2Restart;
