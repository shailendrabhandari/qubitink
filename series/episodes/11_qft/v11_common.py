"""Shared physics + drawing helpers for Video 11 (same formulas as checks.py)."""
import colorsys
import os
import sys
from fractions import Fraction
from math import gcd, pi

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

import numpy as np

from qilib.style import *


# ------------------------------------------------------------------ maths
def qft_matrix(N):
    j, k = np.meshgrid(np.arange(N), np.arange(N), indexing="ij")
    return np.exp(2j * np.pi * j * k / N) / np.sqrt(N)


def pe_probs(phi, t):
    T = 2 ** t
    k = np.arange(T)
    return np.array([abs(np.sum(np.exp(2j * pi * (phi - m / T) * k)) / T) ** 2 for m in range(T)])


def order(x, N):
    r, y = 1, x % N
    while y != 1:
        y = y * x % N
        r += 1
    return r


def order_finding_probs(x, N, t):
    r = order(x, N)
    p = np.zeros(2 ** t)
    for s in range(r):
        p += pe_probs(s / r, t) / r
    return p


def continued_fraction(m, T):
    a, b, cf = m, T, []
    while b:
        q = a // b
        cf.append(q)
        a, b = b, a - q * b
    convs, h0, h1, k0, k1 = [], 0, 1, 1, 0
    for q in cf:
        h0, h1 = h1, q * h1 + h0
        k0, k1 = k1, q * k1 + k0
        convs.append(Fraction(h1, k1))
    return cf, convs


# ------------------------------------------------------------------ drawing
def header(scene, s):
    h = txt(s, 30, GREY_B).to_corner(UL, buff=0.4)
    scene.play(FadeIn(h, shift=0.15 * RIGHT), run_time=0.5)
    return h


def clear(scene, *mobs, run_time=0.6):
    mobs = [m for m in mobs if m is not None]
    if mobs:
        scene.play(*[FadeOut(m) for m in mobs], run_time=run_time)


def phase_color(turns, light=0.62, sat=0.8):
    r, g, b = colorsys.hls_to_rgb(turns % 1.0, light, sat)
    return "#%02x%02x%02x" % (int(255 * r), int(255 * g), int(255 * b))


def phase_arrow(turns, length=0.32, color=None, thickness=2.5):
    """Unit-circle arrow for the complex number e^{2 pi i turns}, centred on the origin."""
    a = TAU * turns
    v = length * np.array([np.cos(a), np.sin(a), 0])
    return Arrow(-v, v, buff=0, thickness=thickness).set_color(color or phase_color(turns))


def phase_clock(r=0.75, ticks=8, color=ACCENT, label=None, label_size=30):
    """Circle with `ticks` marks; returns VGroup(circle, ticks, hand[, label]).  Hand starts at angle 0."""
    circ = Circle(radius=r).set_stroke(GREY_B, 2).set_fill(GATE_FILL, 1)
    tk = VGroup(*[Line(ORIGIN, 0.12 * RIGHT).set_stroke(GREY_C, 2).move_to(
        (r - 0.08) * np.array([np.cos(TAU * i / ticks), np.sin(TAU * i / ticks), 0])).rotate(TAU * i / ticks)
        for i in range(ticks)])
    hand = Line(ORIGIN, (r - 0.12) * RIGHT).set_stroke(color, 6)
    dot = Dot(radius=0.06).set_fill(color, 1)
    g = VGroup(circ, tk, VGroup(hand, dot))
    if label:
        g.add(Tex(label, font_size=label_size).next_to(circ, DOWN, buff=0.25))
    return g


def set_hand(clock, turns):
    """Return an animation turning the clock hand to `turns` (absolute) from its current angle."""
    hand = clock[2][0]
    c = clock[0].get_center()
    cur = np.arctan2(*(hand.get_end() - c)[[1, 0]])
    target = TAU * turns
    delta = (target - cur + PI) % TAU - PI
    if abs(delta) < 1e-6 and abs(turns % 1 - 0.5) < 1e-6:
        delta = 0
    if delta <= 1e-6 and (turns % 1) != (cur / TAU) % 1:
        delta += TAU
    return Rotate(clock[2][0], delta, about_point=c)


def stems(values, x0, x1, y0, height, color=ACCENT, width=4, vmax=None, dots=True):
    vmax = vmax or max(values)
    n = len(values)
    xs = np.linspace(x0, x1, n)
    g = VGroup()
    for x, v in zip(xs, values):
        top = y0 + height * v / vmax
        ln = Line([x, y0, 0], [x, top, 0]).set_stroke(color, width)
        g.add(VGroup(ln, Dot([x, top, 0], radius=0.06).set_fill(color, 1)) if dots and v > 1e-9 else VGroup(ln))
    return g


def histogram(probs, x0, x1, y0, height, color=ACCENT2, vmax=None, gap=0.15, stroke_only=False):
    vmax = vmax or max(probs)
    n = len(probs)
    w = (x1 - x0) / n
    g = VGroup()
    for i, p in enumerate(probs):
        h = max(height * p / vmax, 0.001)
        if stroke_only:
            g.add(Line([x0 + (i + 0.5) * w, y0, 0], [x0 + (i + 0.5) * w, y0 + h, 0]).set_stroke(color, 2))
        else:
            g.add(Rectangle(width=w * (1 - gap), height=h).set_stroke(width=0).set_fill(color, 0.9)
                  .move_to([x0 + (i + 0.5) * w, y0 + h / 2, 0]))
    return g


def boxes_row(labels, color=Z_COL, size=0.62, font_size=30, buff=0.12):
    g = VGroup()
    for lab in labels:
        sq = Square(size).set_stroke(color, 2).set_fill(GATE_FILL, 1)
        g.add(VGroup(sq, Tex(lab, font_size=font_size).move_to(sq)))
    return g.arrange(RIGHT, buff=buff)


def multi_box(circ, wires, x, label, width=1.4, color=ACCENT2, font_size=34):
    """Gate box spanning several wires of a build_circuit circuit at horizontal position x."""
    ys = [circ[0][w].get_y() for w in wires]
    h = max(ys) - min(ys) + 0.7
    box = Rectangle(width=width, height=h).set_stroke(color, 2.5).set_fill(GATE_FILL, 1).move_to([x, np.mean(ys), 0])
    return VGroup(box, Tex(label, font_size=font_size).move_to(box))


def wire_fillers(circ):
    """For a build_circuit circuit: per gate, a short wire piece filling the gap its box cuts in the wire.
    Show these while a gate is still hidden (ManimGL draws strokes over fills, so wires are cut at boxes)."""
    out = []
    for g in circ[1]:
        box = None
        if isinstance(g[0], RoundedRectangle):
            box = g[0]
        elif isinstance(g[-1], VGroup) and len(g[-1]) and isinstance(g[-1][0], RoundedRectangle):
            box = g[-1][0]
        if box is None:
            out.append(VGroup())
        else:
            y = box.get_y()
            out.append(VGroup(Line([box.get_left()[0], y, 0], [box.get_right()[0], y, 0]).set_stroke(WIRE, 2)))
    return out
