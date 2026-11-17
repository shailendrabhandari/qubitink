"""Video 10 - numerical checks for every number in the script.   python checks.py
Needs numpy, scipy; Qiskit (optional) for the circuit cross-check."""
import numpy as np
from scipy.linalg import expm

np.set_printoptions(precision=4, suppress=True)
I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1.0, -1.0]).astype(complex)
H1 = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
S = np.diag([1, 1j])


def kron(*ops):
    out = np.array([[1.0 + 0j]])
    for o in ops:
        out = np.kron(out, o)
    return out


def on(op, k, n):
    return kron(*[op if j == k else I2 for j in range(n)])


def onorm(A):
    return np.linalg.norm(A, 2)


def bloch(psi):
    r = np.outer(psi, psi.conj())
    return np.real([np.trace(r @ P) for P in (X, Y, Z)])


print("== Part 1: cost of storing a state (complex128 = 16 bytes per amplitude)")
for n in (10, 20, 30, 40, 50, 60):
    b = 16 * 2 ** n
    print(f"  n={n:2d}  amplitudes=2^{n}={2**n:.3e}  memory={b/2**30:,.0f} GiB = {b/1e15:.3g} PB   "
          f"density matrix: 4^n-1 = {4**n-1:.3e} real numbers")

print("\n== Part 3: one qubit, A = X, B = Z, t = 1")
t = 1.0
U = expm(-1j * (X + Z) * t)
comm = X @ Z - Z @ X
print("  [X,Z] = -2iY:", np.allclose(comm, -2j * Y))
naive = expm(-1j * Z * t) @ expm(-1j * X * t)
print(f"  ||e^-i(X+Z)t - e^-iZt e^-iXt|| = {onorm(U - naive):.3f}")
axis = np.array([1, 0, 1]) / np.sqrt(2)
print(f"  exact: rotation by 2*sqrt2*t = {2*np.sqrt(2)*t:.3f} rad about (x+z)/sqrt2")

print("\n== Part 4: Trotter error vs number of steps n (t = 1)")
rows = []
for n in (1, 2, 4, 8, 16, 32, 64):
    dt = t / n
    U1 = np.linalg.matrix_power(expm(-1j * Z * dt) @ expm(-1j * X * dt), n)
    U2 = np.linalg.matrix_power(expm(-1j * X * dt / 2) @ expm(-1j * Z * dt) @ expm(-1j * X * dt / 2), n)
    rows.append((n, onorm(U - U1), onorm(U - U2)))
    print(f"  n={n:3d}  first-order error={rows[-1][1]:.2e}   symmetric error={rows[-1][2]:.2e}")
ns, e1, e2 = (np.array(c) for c in zip(*rows))
k = ns >= 4
print(f"  fitted slopes (n>=4): first order {np.polyfit(np.log(ns[k]), np.log(e1[k]), 1)[0]:.2f}, "
      f"symmetric {np.polyfit(np.log(ns[k]), np.log(e2[k]), 1)[0]:.2f}")
psi0 = np.array([1, 0], complex)
print("  Bloch: start", bloch(psi0), " exact end", bloch(U @ psi0).round(3),
      " n=3 end", bloch(np.linalg.matrix_power(expm(-1j*Z*t/3) @ expm(-1j*X*t/3), 3) @ psi0).round(3))

print("\n== Part 5a: parity circuit for exp(-i dt Z1 Z2 Z3) (N&C Fig. 4.19), qubits 1-3 + ancilla 4")
dt = 0.37
n = 4


def cnot(c, tq, n):
    P0, P1 = np.diag([1, 0]).astype(complex), np.diag([0, 1]).astype(complex)
    return kron(*[P0 if j == c else I2 for j in range(n)]) + kron(*[P1 if j == c else (X if j == tq else I2) for j in range(n)])


comp = cnot(2, 3, n) @ cnot(1, 3, n) @ cnot(0, 3, n)
circ = comp.conj().T @ expm(-1j * dt * on(Z, 3, n)) @ comp
target = expm(-1j * dt * kron(Z, Z, Z, I2))
anc0 = kron(I2, I2, I2, np.array([[1], [0]], complex))
print("  circuit == exp(-i dt ZZZ) on ancilla |0>:", np.allclose(circ @ anc0, target @ anc0))
print("  (whole circuit == exp(-i dt Z Z Z Z_anc):", np.allclose(circ, expm(-1j * dt * kron(Z, Z, Z, Z))), ")")

print("\n== Part 5b: Exercise 4.51, H = X1 Y2 Z3 via basis changes")
V = kron(H1, H1 @ S.conj().T, I2)                     # apply S^dag then H on qubit 2, H on qubit 1
print("  H X H = Z:", np.allclose(H1 @ X @ H1, Z), "  (H S^dag) Y (H S^dag)^dag = Z:",
      np.allclose((H1 @ S.conj().T) @ Y @ (H1 @ S.conj().T).conj().T, Z))
print("  V^dag exp(-i dt ZZZ) V == exp(-i dt XYZ):",
      np.allclose(V.conj().T @ expm(-1j * dt * kron(Z, Z, Z)) @ V, expm(-1j * dt * kron(X, Y, Z))))

print("\n== Part 5c: transverse-field Ising chain, n = 6, J = h = 1, start |000000>, observable <Z> averaged")
n, J, h, T = 6, 1.0, 1.0, 8.0
HZZ = sum(J * on(Z, k, n) @ on(Z, k + 1, n) for k in range(n - 1))
HX = sum(h * on(X, k, n) for k in range(n))
Hc = HZZ + HX
Zavg = sum(on(Z, k, n) for k in range(n)) / n
psi0 = np.zeros(2 ** n, complex); psi0[0] = 1
ts = np.linspace(0, T, 321)
exact = np.array([np.real(np.vdot(p, Zavg @ p)) for p in (expm(-1j * Hc * s) @ psi0 for s in ts)])
print(f"  exact <Z>(t): min {exact.min():.3f} at t={ts[exact.argmin()]:.2f}, <Z>(8) = {exact[-1]:.3f}")
for dts in (0.5, 0.25, 0.1):
    step1 = expm(-1j * HX * dts) @ expm(-1j * HZZ * dts)
    step2 = expm(-1j * HX * dts / 2) @ expm(-1j * HZZ * dts) @ expm(-1j * HX * dts / 2)
    for name, step in (("1st", step1),):
        p, devs = psi0.copy(), []
        for j in range(int(round(T / dts)) + 1):
            devs.append(abs(np.real(np.vdot(p, Zavg @ p)) - np.interp(j * dts, ts, exact)))
            p = step @ p
        print(f"  dt={dts:4.2f} {name}-order: steps to t=8: {int(round(T/dts)):3d}, max |<Z> error| = {max(devs):.4f}")
print(f"  gates per first-order step: {2*(n-1)} CNOT + {n-1} Rz + {n} Rx")

try:
    from qiskit.circuit.library import PauliEvolutionGate
    from qiskit.quantum_info import Operator, SparsePauliOp
    from qiskit.synthesis import LieTrotter, SuzukiTrotter
    from qiskit import QuantumCircuit, transpile

    def label(ops):  # qiskit labels are little-endian: rightmost character = qubit 0
        return "".join(reversed(ops))
    terms = [(label(["Z" if j in (k, k + 1) else "I" for j in range(n)]), J) for k in range(n - 1)] + \
            [(label(["X" if j == k else "I" for j in range(n)]), h) for k in range(n)]
    Hq = SparsePauliOp.from_list(terms)
    # Operator() of a bare PauliEvolutionGate is the exact exponential; decompose() applies the Trotter synthesis.
    # (This chain is mirror-symmetric, so qiskit's little-endian qubit order gives the same matrices.)
    dts = 0.25
    qc = QuantumCircuit(n); qc.append(PauliEvolutionGate(Hq, time=dts, synthesis=LieTrotter(reps=1)), range(n))
    ours = expm(-1j * HX * dts) @ expm(-1j * HZZ * dts)
    print("\n== Qiskit (decomposed) LieTrotter step == our first-order step:", np.allclose(Operator(qc.decompose()).data, ours))
    qc2 = QuantumCircuit(n); qc2.append(PauliEvolutionGate(Hq, time=dts, synthesis=SuzukiTrotter(order=2, reps=1)), range(n))
    ours2 = expm(-1j * HZZ * dts / 2) @ expm(-1j * HX * dts) @ expm(-1j * HZZ * dts / 2)
    print("   SuzukiTrotter(order=2) step == symmetric step:", np.allclose(Operator(qc2.decompose()).data, ours2))
    tq = transpile(qc, basis_gates=["cx", "rz", "rx", "sx", "x"], optimization_level=1)
    print("   transpiled 1 step:", dict(tq.count_ops()))
except ImportError:
    print("(qiskit not installed: skipped circuit cross-check)")

print("\n== Part 6: Box 4.2 split-operator, particle on a line, 9 qubits = 512 grid points")
nq = 9; N = 2 ** nq; Lbox = 60.0
x = np.linspace(-Lbox / 2, Lbox / 2, N, endpoint=False); dx = x[1] - x[0]
k = 2 * np.pi * np.fft.fftfreq(N, dx)
V0, w, k0, x0, sig = 2.2, 1.0, 2.0, -12.0, 2.0
V = V0 * np.exp(-(x / w) ** 2 * 4)              # smooth barrier
psi = np.exp(-(x - x0) ** 2 / (4 * sig ** 2) + 1j * k0 * x); psi /= np.linalg.norm(psi)
F = np.fft.fft(np.eye(N), axis=0, norm="ortho")
Hgrid = F.conj().T @ np.diag(k ** 2 / 2) @ F + np.diag(V)
tf, dtt = 12.0, 0.05
ex = expm(-1j * Hgrid * tf) @ psi
p = psi.copy()
half = np.exp(-1j * V * dtt / 2)
kin = np.exp(-1j * k ** 2 / 2 * dtt)
for _ in range(int(round(tf / dtt))):
    p = half * np.fft.ifft(kin * np.fft.fft(half * p))
print(f"  energy <p^2/2> = {k0**2/2 + 1/(8*sig**2):.3f}  vs barrier peak V0 = {V0}")
print(f"  split-operator vs exact after t={tf}: |psi - psi_exact| = {np.linalg.norm(p - ex):.2e}  ({int(tf/dtt)} steps)")
print(f"  transmitted probability (x>0) = {np.sum(abs(ex[x > 0])**2):.3f},  reflected = {np.sum(abs(ex[x < 0])**2):.3f}")
