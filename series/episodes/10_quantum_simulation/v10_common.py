"""Shared physics + drawing helpers for Video 10 (same formulas as checks.py)."""
import os
import sys
from functools import lru_cache

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

import numpy as np
from scipy.linalg import expm

from qilib.style import *

CAM = (120, 72)      # Bloch view: x toward viewer, y right, z up

# ------------------------------------------------------------------ linear algebra
I2 = np.eye(2, dtype=complex)
PX = np.array([[0, 1], [1, 0]], complex)
PY = np.array([[0, -1j], [1j, 0]])
PZ = np.diag([1.0, -1.0]).astype(complex)


def kron(*ops):
    out = np.array([[1.0 + 0j]])
    for o in ops:
        out = np.kron(out, o)
    return out


def on(op, k, n):
    return kron(*[op if j == k else I2 for j in range(n)])


def bloch_vec(psi):
    r = np.outer(psi, psi.conj())
    return np.real([np.trace(r @ P) for P in (PX, PY, PZ)])


# ------------------------------------------------------------------ one qubit, A = X, B = Z, t = 1
T1 = 1.0
PSI0 = np.array([1, 0], complex)


def path_exact(m=120):
    return np.array([bloch_vec(expm(-1j * (PX + PZ) * s) @ PSI0) for s in np.linspace(0, T1, m)])


def path_split(n, per=24):
    """Bloch path of (e^{-iZ dt} e^{-iX dt})^n |0>: alternate x then z rotations."""
    dt, psi, pts = T1 / n, PSI0.copy(), [bloch_vec(PSI0)]
    for _ in range(n):
        for P in (PX, PZ):
            for s in np.linspace(0, dt, per)[1:]:
                pts.append(bloch_vec(expm(-1j * P * s) @ psi))
            psi = expm(-1j * P * dt) @ psi
    return np.array(pts)


def trotter_errors():
    U = expm(-1j * (PX + PZ) * T1)
    rows = []
    for n in (1, 2, 4, 8, 16, 32, 64):
        dt = T1 / n
        U1 = np.linalg.matrix_power(expm(-1j * PZ * dt) @ expm(-1j * PX * dt), n)
        U2 = np.linalg.matrix_power(expm(-1j * PX * dt / 2) @ expm(-1j * PZ * dt) @ expm(-1j * PX * dt / 2), n)
        rows.append((n, np.linalg.norm(U - U1, 2), np.linalg.norm(U - U2, 2)))
    return rows


# ------------------------------------------------------------------ Ising chain, n = 6, J = h = 1
NQ, JJ, HH, TMAX = 6, 1.0, 1.0, 8.0


@lru_cache(None)
def ising_data():
    HZZ = sum(JJ * on(PZ, k, NQ) @ on(PZ, k + 1, NQ) for k in range(NQ - 1))
    HX = sum(HH * on(PX, k, NQ) for k in range(NQ))
    Zavg = sum(on(PZ, k, NQ) for k in range(NQ)) / NQ
    psi0 = np.zeros(2 ** NQ, complex); psi0[0] = 1
    ts = np.linspace(0, TMAX, 321)
    U = expm(-1j * (HZZ + HX) * (ts[1] - ts[0]))
    p, exact = psi0.copy(), []
    for _ in ts:
        exact.append(np.real(np.vdot(p, Zavg @ p))); p = U @ p
    trot = {}
    for dt in (0.5, 0.25, 0.1):
        step = expm(-1j * HX * dt) @ expm(-1j * HZZ * dt)
        p, vals = psi0.copy(), []
        for j in range(int(round(TMAX / dt)) + 1):
            vals.append((j * dt, np.real(np.vdot(p, Zavg @ p)))); p = step @ p
        trot[dt] = np.array(vals)
    return ts, np.array(exact), trot


# ------------------------------------------------------------------ Box 4.2: particle on a line
NGRID, LBOX = 512, 60.0
V0, BW, K0, X0, SIG = 2.2, 1.0, 2.0, -12.0, 2.0
TF, DT = 12.0, 0.05


@lru_cache(None)
def wavepacket_frames():
    x = np.linspace(-LBOX / 2, LBOX / 2, NGRID, endpoint=False)
    k = 2 * np.pi * np.fft.fftfreq(NGRID, x[1] - x[0])
    V = V0 * np.exp(-(x / BW) ** 2 * 4)
    psi = np.exp(-(x - X0) ** 2 / (4 * SIG ** 2) + 1j * K0 * x); psi /= np.linalg.norm(psi)
    half, kin = np.exp(-1j * V * DT / 2), np.exp(-1j * k ** 2 / 2 * DT)
    frames = [np.abs(psi) ** 2]
    for _ in range(int(round(TF / DT))):
        psi = half * np.fft.ifft(kin * np.fft.fft(half * psi))
        frames.append(np.abs(psi) ** 2)
    trans = float(np.sum(frames[-1][x > 0]))
    return x, V, np.array(frames), trans


# ------------------------------------------------------------------ drawing helpers
def fixed(*mobs):
    for m in mobs:
        m.fix_in_frame()
    return mobs[0] if len(mobs) == 1 else mobs


def curve3d(points, color, width=4, opacity=1.0):
    c = VMobject().set_points_smoothly([np.array(p) for p in points])
    return c.set_stroke(color, width, opacity=opacity)


def spin(up=True, r=0.32, color=Z_COL):
    ring = Circle(radius=r).set_stroke(GREY_B, 2).set_fill(GATE_FILL, 1)
    arr = Arrow(DOWN * r * 0.75, UP * r * 0.75, buff=0, thickness=3).set_color(color)
    if not up:
        arr.rotate(PI)
    return VGroup(ring, arr)


def spin_chain(n=6, gap=1.25, r=0.32):
    spins = VGroup(*[spin(r=r).move_to(RIGHT * (k - (n - 1) / 2) * gap) for k in range(n)])
    bonds = VGroup(*[Line(spins[k].get_right(), spins[k + 1].get_left()).set_stroke(ACCENT2, 4)
                     for k in range(n - 1)])
    return spins, bonds


def plot_axes(x_range, y_range, width, height, x_label="", y_label="", font_size=26):
    ax = Axes(x_range=x_range, y_range=y_range, width=width, height=height,
              axis_config={"stroke_color": GREY_B, "stroke_width": 2, "include_tip": False})
    labs = VGroup()
    if x_label:
        labs.add(Tex(x_label, font_size=font_size).set_color(SOFT).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax.x_axis, RIGHT))
    if y_label:
        labs.add(Tex(y_label, font_size=font_size).set_color(SOFT).next_to(ax.y_axis, UP, buff=0.15))
    return VGroup(ax, labs)


def polyline(ax, xs, ys, color, width=4, smooth=False):
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    m = VMobject()
    (m.set_points_smoothly if smooth else m.set_points_as_corners)(pts)
    return m.set_stroke(color, width)
