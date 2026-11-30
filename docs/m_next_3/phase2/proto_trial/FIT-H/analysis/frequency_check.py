"""Independent frequency-domain check of the Step 3 quarter-car + seat model (linear, sinusoidal road input).
Not the claimed values: a cross-check of the time-domain claims, and the source of the settling-time estimate."""
import numpy as np

mb, mw, mo = 300.0, 40.0, 70.0
ks, cs, kt = 18e3, 1200.0, 180e3
kc, cc = 45e3, 1000.0
Y0, lam, v = 0.01, 8.0, 16.0
w = 2 * np.pi * v / lam

# coordinates q = [zw, zb, zo]
M = np.diag([mw, mb, mo])
K = np.array([[ks + kt, -ks, 0], [-ks, ks + kc, -kc], [0, -kc, kc]])
C = np.array([[cs, -cs, 0], [-cs, cs + cc, -cc], [0, -cc, cc]])
F = np.array([kt * Y0, 0, 0])  # complex forcing amplitude, road = Y0*exp(i w t) (phase irrelevant for amplitudes)

Z = np.linalg.solve(-w**2 * M + 1j * w * C + K, F.astype(complex))
zw, zb, zo = Z
a_occ = w**2 * abs(zo)
x_body = abs(zb)
p_susp = 0.5 * cs * w**2 * abs(zw - zb) ** 2
print(f"f = {w/2/np.pi} Hz")
print(f"a_occupant = {a_occ!r}  a_rms = {a_occ/np.sqrt(2)!r}")
print(f"x_body     = {x_body!r}")
print(f"p_susp     = {p_susp!r}")
p_seat = 0.5 * cc * w**2 * abs(zb - zo) ** 2
print(f"p_seat     = {p_seat!r}")

# free-vibration eigenvalues -> slowest decay rate
A = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.linalg.solve(M, K), -np.linalg.solve(M, C)]])
ev = np.linalg.eigvals(A)
print("eigenvalues:", np.sort_complex(ev))
sig = -max(ev.real)
print(f"slowest decay rate {sig:.4f} 1/s -> time for e^-sig t < 1e-9: {np.log(1e9)/sig:.2f} s")
