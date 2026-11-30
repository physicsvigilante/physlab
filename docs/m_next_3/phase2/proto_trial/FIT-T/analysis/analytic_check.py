"""Independent frequency-domain check of the Step 3 steady state (3-DOF linear quarter car + seat)."""
import numpy as np

mw, mb, mo = 40.0, 300.0, 70.0
kt, ks, cs, kc, cc = 180e3, 18e3, 1200.0, 45e3, 1000.0
Y0, lam, v = 0.010, 8.0, 16.0
w = 2 * np.pi * v / lam

M = np.diag([mw, mb, mo])
K = np.array([[kt + ks, -ks, 0], [-ks, ks + kc, -kc], [0, -kc, kc]])
C = np.array([[cs, -cs, 0], [-cs, cs + cc, -cc], [0, -cc, cc]])
F = np.array([kt * Y0, 0, 0])  # road forcing on the wheel through the tyre spring (complex amplitude, Y = Y0)
X = np.linalg.solve(-w**2 * M + 1j * w * C + K, F)
xw, xb, xo = X
A = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.linalg.solve(M, K), -np.linalg.solve(M, C)]])
ev = np.linalg.eigvals(A)
if __name__ == "__main__":
    print("omega", w, "period", 2 * np.pi / w)
    print("eigenvalues", ev, "slowest decay time const", 1 / min(-ev.real))
    print("a_occ amp", w**2 * abs(xo), "rms", w**2 * abs(xo) / np.sqrt(2))
    print("x_body amp", abs(xb))
    print("P_susp", 0.5 * cs * w**2 * abs(xw - xb) ** 2)
