"""Video 11 - numerical checks for every number and identity in the script.   python checks.py
Needs numpy; Qiskit (optional) for the circuit cross-check."""
from fractions import Fraction
from math import gcd, log2, ceil, pi

import numpy as np

np.set_printoptions(precision=3, suppress=True)
ok = lambda b: "OK" if b else "FAIL"


def qft_matrix(N):
    j, k = np.meshgrid(np.arange(N), np.arange(N), indexing="ij")
    return np.exp(2j * np.pi * j * k / N) / np.sqrt(N)          # F[k, j] = <k|QFT|j>  (symmetric)


def kron(*ops):
    out = np.array([[1.0 + 0j]])
    for o in ops:
        out = np.kron(out, o)
    return out


# ------------------------------------------------------------------ Part 2: the discrete Fourier transform
print("== Part 2: DFT")
F4 = qft_matrix(4) * 2
print("  N=4 matrix x sqrt(N) (powers of i):\n", F4.round(3))
F = qft_matrix(16)
x = np.zeros(16); x[[1, 5, 9, 13]] = 1; x /= np.linalg.norm(x)
y = F @ x
print("  N=16 input with period 4 (ones at 1,5,9,13): nonzero outputs at k =", np.nonzero(np.abs(y) > 1e-9)[0],
      " |y_k| =", np.abs(y[np.abs(y) > 1e-9]).round(3))
for n in (10, 20, 30):
    print(f"  n={n}: N=2^n={2**n:.3e},  FFT ~ N log2 N = n 2^n = {n * 2**n:.2e},  QFT gates n(n+1)/2 = {n*(n+1)//2}")
print("  QFT is unitary (N=16):", ok(np.allclose(F.conj().T @ F, np.eye(16))))
print("  N=2 QFT == Hadamard:", ok(np.allclose(qft_matrix(2), np.array([[1, 1], [1, -1]]) / np.sqrt(2))))

# ------------------------------------------------------------------ Part 3: product representation
print("\n== Part 3: product formula, n = 3")
n = 3; N = 2 ** n


def bits(j, n):          # j = j1 j2 ... jn, j1 most significant
    return [(j >> (n - 1 - i)) & 1 for i in range(n)]


def binfrac(bs):         # 0.b1 b2 ...
    return sum(b / 2 ** (i + 1) for i, b in enumerate(bs))


allok = True
for j in range(N):
    b = bits(j, n)
    # output qubit l (l = 1..n, top to bottom) carries phase 0.j_{n-l+1} ... j_n
    qs = [np.array([1, np.exp(2j * pi * binfrac(b[n - l:]))]) / np.sqrt(2) for l in range(1, n + 1)]
    allok &= np.allclose(kron(*[q.reshape(2, 1) for q in qs]).ravel(), qft_matrix(N)[:, j])
print("  QFT|j> == (|0>+e^{2pi i 0.j3}|1>)(|0>+e^{2pi i 0.j2j3}|1>)(|0>+e^{2pi i 0.j1j2j3}|1>)/2^{3/2} for all j:", ok(allok))
print("  phase clocks (turns) for j=0..7:  qubit1 0.j3, qubit2 0.j2j3, qubit3 0.j1j2j3")
for j in range(N):
    b = bits(j, n)
    print(f"    j={j} ({''.join(map(str, b))}): {binfrac(b[2:]):.3f} {binfrac(b[1:]):.3f} {binfrac(b):.3f}   (= j/2, j/4, j/8 mod 1)")

# ------------------------------------------------------------------ Part 4: circuit
print("\n== Part 4: circuit (H, controlled-R_k, swaps)")
Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)


def Rk(k):
    return np.diag([1, np.exp(2j * pi / 2 ** k)])


def op1(U, q, n):
    return kron(*[U if i == q else np.eye(2) for i in range(n)])


def cop(U, c, t, n):
    P0, P1 = np.diag([1, 0]), np.diag([0, 1])
    return kron(*[P0 if i == c else np.eye(2) for i in range(n)]) + kron(*[P1 if i == c else (U if i == t else np.eye(2)) for i in range(n)])


def swap(a, b, n):
    S = np.zeros((2 ** n, 2 ** n))
    for j in range(2 ** n):
        bb = bits(j, n); bb[a], bb[b] = bb[b], bb[a]
        S[int("".join(map(str, bb)), 2), j] = 1
    return S


def qft_circuit(n):
    U, nh, nr = np.eye(2 ** n, dtype=complex), 0, 0
    for q in range(n):
        U = op1(Hd, q, n) @ U; nh += 1
        for k in range(2, n - q + 1):
            U = cop(Rk(k), q + k - 1, q, n) @ U; nr += 1
    for a in range(n // 2):
        U = swap(a, n - 1 - a, n) @ U
    return U, nh, nr


for n in (1, 2, 3, 4, 5):
    U, nh, nr = qft_circuit(n)
    print(f"  n={n}: circuit == QFT matrix: {ok(np.allclose(U, qft_matrix(2 ** n)))}   H={nh}, controlled-R={nr}, total={nh + nr} = n(n+1)/2={n*(n+1)//2}, swaps={n//2}")
print("  R_2 = S:", ok(np.allclose(Rk(2), np.diag([1, 1j]))), "  R_3 = T:", ok(np.allclose(Rk(3), np.diag([1, np.exp(1j * pi / 4)]))))

try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator
    try:
        from qiskit.circuit.library import QFTGate
        gate = QFTGate(3)
    except ImportError:
        from qiskit.circuit.library import QFT
        gate = QFT(3)
    qc = QuantumCircuit(3); qc.append(gate, range(3))
    M = Operator(qc).data
    # qiskit is little-endian (qubit 0 = least significant); our matrix is defined on integers, so they agree directly
    print("  Qiskit QFTGate(3) == our QFT matrix:", ok(np.allclose(M, qft_matrix(8))))
except ImportError:
    print("  (qiskit not installed: skipped)")

# ------------------------------------------------------------------ Part 5: phase estimation
print("\n== Part 5: phase estimation")


def pe_probs(phi, t):
    T = 2 ** t
    k = np.arange(T)
    amps = np.array([np.sum(np.exp(2j * pi * (phi - m / T) * k)) / T for m in range(T)])
    return np.abs(amps) ** 2


p = pe_probs(5 / 8, 3)
print(f"  phi = 5/8 = 0.101 (binary), t=3: P(m=5 -> 101) = {p[5]:.3f}")
p = pe_probs(0.3, 5)
top = np.argsort(p)[::-1][:4]
print(f"  phi = 0.3, t=5 (32 outcomes): most likely m =", top, " P =", p[top].round(3), f" sum(P(9)+P(10)) = {p[9] + p[10]:.3f}")
print(f"  best estimate 10/32 = {10/32}; P(best) = {p[10]:.3f} >= 4/pi^2 = {4/pi**2:.3f}: {ok(p[10] >= 4/pi**2)}")
# worst case of P(closest outcome) over phi
worst = min(pe_probs(ph, 5)[int(round(ph * 32)) % 32] for ph in np.linspace(0, 1, 2001))
print(f"  min over phi of P(nearest t-bit estimate), t=5: {worst:.4f}  (bound 4/pi^2 = {4/pi**2:.4f})")
# accuracy formula: t = n + ceil(log2(2 + 1/(2 eps))) gives n correct bits (|m/2^t - phi| < 2^-n) with prob >= 1 - eps
nb, eps = 3, 0.1
t = nb + ceil(log2(2 + 1 / (2 * eps)))
worst = 1.0
for ph in np.linspace(0, 1, 1601, endpoint=False):
    P = pe_probs(ph, t)
    m = np.arange(2 ** t)
    d = np.abs(((m / 2 ** t - ph) + 0.5) % 1 - 0.5)
    worst = min(worst, P[d < 2 ** -nb].sum())
print(f"  n={nb} bits, eps={eps}: t = {t}; worst-case P(|estimate - phi| < 2^-n) = {worst:.4f} >= {1-eps}: {ok(worst >= 1 - eps)}")
# kickback
phi = 0.3
u = np.array([0, 1]); U = np.diag([1, np.exp(2j * pi * phi)])
ctrl = np.array([1, 1]) / np.sqrt(2)
st = cop(U, 0, 1, 2) @ np.kron(ctrl, u)
print("  kickback: C-U (|+>|u>) == (|0> + e^{2pi i phi}|1>)/sqrt2 |u>:",
      ok(np.allclose(st, np.kron(np.array([1, np.exp(2j * pi * phi)]) / np.sqrt(2), u))))

# ------------------------------------------------------------------ Part 6: order finding and factoring
print("\n== Part 6: order finding")


def order(x, N):
    r, y = 1, x % N
    while y != 1:
        y = y * x % N; r += 1
    return r


print("  7^k mod 15, k=0..8:", [pow(7, k, 15) for k in range(9)], " order r =", order(7, 15))
print("  2^k mod 21, k=0..12:", [pow(2, k, 21) for k in range(13)], " order r =", order(2, 21))
# eigenstates of U|y> = |xy mod N>
x, Nn, r = 7, 15, 4
L = 4
cyc = [pow(x, k, Nn) for k in range(r)]
Umat = np.zeros((2 ** L, 2 ** L))
for y_ in range(2 ** L):
    Umat[(x * y_) % Nn if y_ < Nn else y_, y_] = 1
good = True
tot = np.zeros(2 ** L, complex)
for s in range(r):
    us = np.zeros(2 ** L, complex)
    for k in range(r):
        us[cyc[k]] += np.exp(-2j * pi * s * k / r) / np.sqrt(r)
    good &= np.allclose(Umat @ us, np.exp(2j * pi * s / r) * us)
    tot += us / np.sqrt(r)
one = np.zeros(2 ** L); one[1] = 1
print("  U|u_s> = e^{2 pi i s/r}|u_s> for s=0..3:", ok(good), "   (1/sqrt r) sum_s |u_s> == |1>:", ok(np.allclose(tot, one)))


def order_finding_probs(x, N, t):
    r = order(x, N)
    T = 2 ** t
    probs = np.zeros(T)
    for s in range(r):
        probs += pe_probs(s / r, t) / r
    return probs


P = order_finding_probs(7, 15, 8)
print("  N=15, x=7, t=8: outcomes with P>1e-9:", np.nonzero(P > 1e-9)[0], " P =", P[P > 1e-9].round(3))
for m in (64, 128, 192):
    f = Fraction(m, 256)
    print(f"    m={m}: m/2^t = {f}  -> denominator {f.denominator}, 7^{f.denominator} mod 15 = {pow(7, f.denominator, 15)}")


def convergents(m, T):
    a, b, cf = m, T, []
    while b:
        q = a // b; cf.append(q); a, b = b, a - q * b
    convs, h0, h1, k0, k1 = [], 0, 1, 1, 0
    for q in cf:
        h0, h1 = h1, q * h1 + h0
        k0, k1 = k1, q * k1 + k0
        convs.append(Fraction(h1, k1))
    return cf, convs


L21 = ceil(log2(21)); t21 = 2 * L21 + 1
P = order_finding_probs(2, 21, t21)
peaks = sorted(np.argsort(P)[::-1][:12])
print(f"  N=21, x=2: L={L21}, t=2L+1={t21} (2^t={2**t21}); twelve most likely outcomes: {peaks}")
print(f"    total probability within +/-1 of s*2^t/6: "
      f"{sum(P[int(round(s * 2**t21 / 6)) + d] for s in range(6) for d in (-1, 0, 1) if 0 <= int(round(s*2**t21/6)) + d < 2**t21):.3f}")
for m in (341, 683, 1024, 1365):
    cf, cv = convergents(m, 2 ** t21)
    print(f"    m={m}: P={P[m]:.3f}, {m}/{2**t21} = {m/2**t21:.5f}, cf={cf}, convergents={[str(c) for c in cv]}")

print("\n== Part 6b: factoring 15 with x = 7")
r = order(7, 15); h = pow(7, r // 2, 15)
print(f"  r = {r} (even), 7^(r/2) mod 15 = {h} (not 14 = -1); gcd({h}-1,15) = {gcd(h-1, 15)}, gcd({h}+1,15) = {gcd(h+1, 15)}")
co = [a for a in range(1, 15) if gcd(a, 15) == 1]
good = [a for a in co if order(a, 15) % 2 == 0 and pow(a, order(a, 15) // 2, 15) != 14]
print(f"  x coprime to 15: {co}; orders {[order(a, 15) for a in co]}; usable: {good} -> {len(good)}/{len(co)} = {len(good)/len(co):.0%}"
      f"  (bound 1 - 1/2^(m-1) = 50% for m = 2 prime factors)")
co = [a for a in range(1, 21) if gcd(a, 21) == 1]
good = [a for a in co if order(a, 21) % 2 == 0 and pow(a, order(a, 21) // 2, 21) != 20]
print(f"  N=21: usable x: {good} -> {len(good)}/{len(co)} = {len(good)/len(co):.0%};  x=2: r=6, 2^3 mod 21 = {pow(2,3,21)}, "
      f"gcd(7,21)={gcd(7,21)}, gcd(9,21)={gcd(9,21)}")

