"""Video 12 - numerical checks for every number and identity in the script.   python checks.py
Needs numpy; Qiskit (optional) for the circuit cross-check. Every line should end in OK."""
from itertools import product
from math import asin, ceil, log2, pi, sin, sqrt

import numpy as np

fails = 0


def check(name, cond, detail=""):
    global fails
    fails += not cond
    print(f"  {'OK  ' if cond else 'FAIL'}  {name}  {detail}")


def grover(N, marked, k):
    """Amplitudes after k Grover iterations, by direct simulation (sign flip, then inversion about the mean)."""
    a = np.full(N, 1 / sqrt(N))
    for _ in range(k):
        a[marked] *= -1
        a = 2 * a.mean() - a
    return a


def prob(N, M, k):
    return sin((2 * k + 1) * asin(sqrt(M / N))) ** 2


print("== Part 1: the problem")
check("binary search in 10^6 sorted entries: 20 steps", ceil(log2(1e6)) == 20)
check("classical unsorted average ~ N/2", abs((1e6 + 1) / 2 - 5e5) < 1, "(N+1)/2 = 500000.5")
kbest = max(range(1500), key=lambda k: prob(10**6, 1, k) if k < 1100 else 0)
check("N=10^6: best iteration count 785", kbest == 785, f"k = {kbest}, pi/4*sqrt(N) = {pi/4*1000:.1f}, 1-P = {1-prob(10**6,1,785):.1e}")
check("N=10^6: failure probability below 1e-6", 1 - prob(10**6, 1, 785) < 1e-6)

print("== Part 2: the puzzle (a or b) and (not b) and (a -> c)")
sols = [s for s in product((0, 1), repeat=3) if (s[0] or s[1]) and not s[1] and (not s[0] or s[2])]
check("unique solution 101", sols == [(1, 0, 1)], str(sols))
f = np.array([int((a or b) and not b and ((not a) or c)) for a, b, c in product((0, 1), repeat=3)])
minus = np.array([1, -1]) / sqrt(2)
kick = True
for x in range(8):
    out = np.zeros((8, 2)); out[x] = minus[::-1] if f[x] else minus          # |x>|q> -> |x>|q xor f(x)>
    ref = np.zeros((8, 2)); ref[x] = (-1) ** f[x] * minus
    kick &= np.allclose(out, ref)
check("phase kickback: O|x>|-> = (-1)^f(x)|x>|->", kick)

print("== Part 3: Grover iteration, N=8")
a0, a1, a2 = (grover(8, [5], k) for k in (0, 1, 2))
fl = a0.copy(); fl[5] *= -1
check("start amplitude 0.354, probability 1/8", abs(a0[5] - 0.35355) < 1e-4)
check("mean after flip = 0.265 (was 0.354)", abs(fl.mean() - 0.75 * a0[0]) < 1e-12, f"{fl.mean():.4f}")
check("after 1 iteration: amplitude 0.884, P = 78.1%", abs(a1[5] - 0.8839) < 1e-4 and abs(a1[5]**2 - 0.78125) < 1e-9)
check("after 2 iterations: P = 94.5% (121/128)", abs(a2[5]**2 - 121 / 128) < 1e-12, f"others {a2[0]**2:.4%} each (1/128)")
check("N=8: third iteration is worse", grover(8, [5], 3)[5]**2 < a2[5]**2, f"P(3) = {grover(8,[5],3)[5]**2:.3f}")
N = 8; psi = np.full(N, 1 / sqrt(N)); H1 = np.array([[1, 1], [1, -1]]) / sqrt(2)
H3 = np.kron(np.kron(H1, H1), H1); P0 = -np.eye(N); P0[0, 0] = 1
check("H(2|0><0|-I)H = 2|psi><psi|-I", np.allclose(H3 @ P0 @ H3, 2 * np.outer(psi, psi) - np.eye(N)))
v = np.random.default_rng(0).normal(size=N)
check("2|psi><psi|-I is inversion about the mean", np.allclose((2 * np.outer(psi, psi) - np.eye(N)) @ v, 2 * v.mean() - v))
check("N=64: P after 6 iterations = 99.7%", abs(grover(64, [27], 6)[27]**2 - 0.9966) < 1e-4, f"{grover(64,[27],6)[27]**2:.4f}")

print("== Part 4: geometry")
O = np.eye(N); O[5, 5] = -1
G = (2 * np.outer(psi, psi) - np.eye(N)) @ O
al = np.full(N, 1 / sqrt(N - 1)); al[5] = 0; be = np.eye(N)[5]
B = np.stack([al, be], 1); th = 2 * asin(1 / sqrt(8))
R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
check("G restricted to span(alpha, beta) is a rotation by theta", np.allclose(B.T @ G @ B, R), f"theta = {np.degrees(th):.2f} deg")
check("G keeps the state in that plane", np.allclose(B @ (B.T @ (G @ psi)), G @ psi))
check("P(k) = sin^2((2k+1) theta/2) matches simulation", all(abs(prob(64, 1, k) - grover(64, [3], k)[3]**2) < 1e-12 for k in range(20)))
g = grover(10**4, [0], 1)[0] - grover(10**4, [0], 0)[0]
check("early iterations add ~ 2/sqrt(N) to the amplitude", abs(g / 0.02 - 1) < 0.01, f"N=10^4: step = {g:.5f}")

print("== Part 5: when to stop")
check("N=64: k=6 is the first maximum", max(range(13), key=lambda k: prob(64, 1, k)) == 6)
check("N=64: k=12 gives almost zero", prob(64, 1, 12) < 1e-3, f"P = {prob(64,1,12):.1e}")
check("N=4: one iteration succeeds with certainty", abs(prob(4, 1, 1) - 1) < 1e-12)
check("N=4 classical: 2.25 checks on average, 3 at worst", (1 + 2 + 3 + 3) / 4 == 2.25)
check("N=64, M=4: best k = 3, P = 96%", max(range(6), key=lambda k: prob(64, 4, k)) == 3, f"P = {prob(64,4,3):.4f}")

print("== Part 6: circuit for |101>, 2 iterations")
try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator, Statevector
    ora = QuantumCircuit(3); ora.x(1); ora.ccz(0, 1, 2); ora.x(1)
    dif = QuantumCircuit(3); dif.h(range(3)); dif.x(range(3)); dif.ccz(0, 1, 2); dif.x(range(3)); dif.h(range(3))
    check("X-CCZ-X flips only |101>", np.allclose(Operator(ora).data, O))
    check("H X CCZ X H = -(2|psi><psi|-I)", np.allclose(Operator(dif).data, -(2 * np.outer(psi, psi) - np.eye(8))))
    qc = QuantumCircuit(3); qc.h(range(3))
    for _ in range(2):
        qc.compose(ora, inplace=True); qc.compose(dif, inplace=True)
    p = Statevector(qc).probabilities_dict()
    check("Qiskit: P(101) = 0.945, others 0.0078", abs(p["101"] - 121 / 128) < 1e-9 and abs(p["000"] - 1 / 128) < 1e-9)
    # oracle built from the clauses themselves, without knowing the answer: a,b,c = q0,q1,q2; work q3,q4; phase via CCZ
    cl = QuantumCircuit(5)
    cl.x(3); cl.x([0, 1]); cl.ccx(0, 1, 3); cl.x([0, 1])          # q3 = a or b
    cl.x(4); cl.x(2); cl.ccx(0, 2, 4); cl.x(2)                    # q4 = (not a) or c
    full = cl.copy(); full.x(1); full.ccz(1, 3, 4); full.x(1); full.compose(cl.inverse(), inplace=True)
    U = Operator(full).data[:8, :8]                               # work qubits start and end in |0>
    diag = [(-1) ** int((x & 1 or x >> 1 & 1) and not x >> 1 & 1 and (not x & 1 or x >> 2 & 1)) for x in range(8)]
    check("clause-based oracle (compute, flip, uncompute) = same phase oracle", np.allclose(U, np.diag(diag)))
except ImportError:
    print("  (qiskit not installed: skipped)")

print("== Part 7: counting, N=16, M=3, t=6")
N, M, t = 16, 3, 6; T = 2 ** t; th = 2 * asin(sqrt(M / N))


def pe(phi):
    k = np.arange(T)
    return np.array([abs(np.exp(2j * pi * (phi - m / T) * k).sum() / T) ** 2 for m in range(T)])


P = (pe(th / (2 * pi)) + pe(1 - th / (2 * pi))) / 2          # |psi> is an equal mix of the two eigenvectors
# full simulation of the counting circuit, as an independent check
psi = np.full(N, 1 / sqrt(N)); O = np.eye(N); O[[2, 7, 11], [2, 7, 11]] = -1
G = (2 * np.outer(psi, psi) - np.eye(N)) @ O
S = np.zeros((T, N), complex); w = psi.copy()
for k in range(T):
    S[k] = w / sqrt(T); w = G @ w
S = np.fft.fft(S, axis=0) / sqrt(T)
Pfull = (abs(S) ** 2).sum(1)
check("eigenvalue formula == full simulation of the circuit", np.allclose(P, Pfull, atol=1e-12))
top = sorted(np.argsort(P)[::-1][:2])
est = lambda m: N * sin(pi * m / T) ** 2
check("most likely outcomes 9 and 55", top == [9, 55], f"P = {P[9]:.3f}, {P[55]:.3f};  2^t theta/2pi = {T*th/2/pi:.2f}")
check("outcome 9 -> M estimate 2.9", abs(est(9) - 2.92) < 0.01, f"{est(9):.3f}, outcome 55 -> {est(55):.3f}")
pr = sum(P[m] for m in range(T) if round(est(m)) == 3)
print(f"        P(estimate rounds to 3) = {pr:.3f}")

print("== Part 8: limits")
check("4k^2 >= c N gives k = Omega(sqrt N); Grover's k for N=64 obeys it", 4 * 6**2 >= 64)
check("40 variables: 2^40 = 1.1e12 -> pi/4*2^20 = 8.2e5", abs(pi / 4 * 2**20 - 823550) < 1, f"{2**40:.2e}, {pi/4*2**20:.0f}")
check("128-bit key: pi/4*2^64 = 1.4e19 ~ 2^63.7", abs(log2(pi / 4 * 2**64) - 63.65) < 0.01)
check("amplitude amplification p=1/10000: ~79 rounds vs ~10000", abs(pi / 4 * 100 - 78.5) < 0.1)

print("== all checks passed" if not fails else f"== {fails} CHECK(S) FAILED")
