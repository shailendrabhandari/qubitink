"""Video 9 (Universal Quantum Gates) - numerical checks for every number in the script.
Run: python3 v9_checks.py   (numpy only; the H/T search to length 38 takes ~30 s)
Word convention: circuit order, leftmost gate acts first.
"""
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
T = np.diag([1, np.exp(1j * np.pi / 4)])
S = np.diag([1, 1j])


def R(axis, a):
    n = np.asarray(axis, float); n = n / np.linalg.norm(n)
    return np.cos(a / 2) * I2 - 1j * np.sin(a / 2) * (n[0] * X + n[1] * Y + n[2] * Z)


Rx = lambda a: R([1, 0, 0], a)
Ry = lambda a: R([0, 1, 0], a)
Rz = lambda a: R([0, 0, 1], a)


def dist(U, V):
    """Phase-invariant operator distance min_phi ||U - e^{i phi} V||."""
    l = np.angle(np.linalg.eigvals(U.conj().T @ V))
    w = np.angle(np.exp(1j * (l[0] - l[1])))
    return 2 * np.sin(abs(w) / 4)


def word_matrix(word):
    U = I2
    for g in word:
        U = {"H": H, "T": T}[g] @ U
    return U


def bloch(psi):
    r = np.outer(psi, psi.conj())
    return np.real([np.trace(r @ P) for P in (X, Y, Z)])


print("== Part 2: Z-Y decomposition of H ==")
print("H == e^{i pi/2} Ry(pi/2) Rz(pi):", np.allclose(np.exp(1j * np.pi / 2) * Ry(np.pi / 2) @ Rz(np.pi), H))

print("\n== Part 4: toolbox identities ==")
print("T   == e^{i pi/8} Rz(pi/4):", np.allclose(np.exp(1j * np.pi / 8) * Rz(np.pi / 4), T))
print("HTH == e^{i pi/8} Rx(pi/4):", np.allclose(np.exp(1j * np.pi / 8) * Rx(np.pi / 4), H @ T @ H))
print("S == T^2:", np.allclose(T @ T, S))
c8, s8 = np.cos(np.pi / 8), np.sin(np.pi / 8)
theta = 2 * np.arccos(c8 ** 2)
n_hat = np.array([c8, s8, c8]); m_hat = np.array([c8, -s8, c8])
print("theta = %.5f rad = %.3f deg" % (theta, np.degrees(theta)))
print("n_hat (normalised) =", np.round(n_hat / np.linalg.norm(n_hat), 4))
print("circuit H,T,H,T == R_n(theta) up to phase:", dist(word_matrix("HTHT"), R(n_hat, theta)) < 1e-12)
print("H R_n(a) H == R_m(a):", np.allclose(H @ R(n_hat, 0.7) @ H, R(m_hat, 0.7)))
print("first 12 angles (deg):", [round(float(np.degrees(k * theta % (2 * np.pi))), 1) for k in range(1, 13)])

print("\n-- Demo 1: R_n(theta)^k approximating a quarter turn about n_hat --")
target = R(n_hat, np.pi / 2); best = 9.0; P = I2
for k in range(1, 1001):
    P = R(n_hat, theta) @ P
    e = dist(target, P)
    if e < best - 1e-12:
        best = e; print("k=%4d gates=%5d E=%.5f" % (k, 4 * k, e))

print("\n-- Demo 2: exhaustive H/T search, target Ry(1) --")
target = Ry(1.0)
def key(U):
    f = U.flatten(); i = np.argmax(np.abs(f) > 1e-9)
    return tuple(np.round(f / (f[i] / abs(f[i])), 7).view(float))
seen = {key(I2)}; frontier = [(I2, "")]; bestE = dist(target, I2); total = 1
tb = bloch(target @ np.array([1, 0]))
for L in range(1, 39):
    nxt = []
    for U, w in frontier:
        for g, G in (("H", H), ("T", T)):
            if (g == "H" and w.endswith("H")) or (g == "T" and w.endswith("T" * 7)):
                continue  # HH = I and T^8 = I give nothing new
            V = G @ U; k = key(V)
            if k in seen:
                continue
            seen.add(k); nxt.append((V, w + g))
            e = dist(target, V)
            if e < bestE - 1e-12:
                bestE = e
                ang = np.degrees(np.arccos(np.clip(bloch(V @ np.array([1, 0])) @ tb, -1, 1)))
                print("L=%2d E=%.5f |0>-angle=%5.2f deg  %s" % (L, e, ang, w + g))
    frontier = nxt; total += len(nxt)
print("distinct operations with <= 38 gates (mod global phase):", total)

print("\n== Part 3: Gray-code circuit (N&C Fig. 4.16) ==")
def ctrl(n, gate, target, controls):
    D = 2 ** n; M = np.zeros((D, D), complex)
    for x in range(D):
        bits = [(x >> (n - 1 - q)) & 1 for q in range(n)]
        if all(bits[q] == v for q, v in controls.items()):
            for b in (0, 1):
                nb = bits.copy(); nb[target] = b
                M[sum(bb << (n - 1 - q) for q, bb in enumerate(nb)), x] += gate[b, bits[target]]
        else:
            M[x, x] = 1
    return M
rng = np.random.default_rng(1)
Ut, _ = np.linalg.qr(rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)))
U = np.eye(8, dtype=complex); U[0, 0], U[0, 7], U[7, 0], U[7, 7] = Ut[0, 0], Ut[0, 1], Ut[1, 0], Ut[1, 1]
g1 = ctrl(3, X, 2, {0: 0, 1: 0}); g2 = ctrl(3, X, 1, {0: 0, 2: 1}); g3 = ctrl(3, Ut, 0, {1: 1, 2: 1})
print("circuit == two-level U:", np.allclose(g1 @ g2 @ g3 @ g2 @ g1, U))

print("\n== Part 5: counts ==")
for n in (1, 2, 3, 5, 10, 20):
    print("n=%2d  dim=%d  two-level<=%d  params=%d  local=%d" % (n, 2 ** n, 2 ** (n - 1) * (2 ** n - 1), 4 ** n - 1, 3 * n))

print("\n== Part 6: two-qubit QFT ==")
F = 0.5 * np.array([[1, 1, 1, 1], [1, 1j, -1, -1j], [1, -1, 1, -1], [1, -1j, -1, 1j]])
SW = np.eye(4)[[0, 2, 1, 3]]
print("SWAP (I x H) CS (H x I) == eq. 4.52:",
      np.allclose(SW @ np.kron(I2, H) @ np.diag([1, 1, 1, 1j]) @ np.kron(H, I2), F))
