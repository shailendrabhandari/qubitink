"""Shared physics + drawing helpers for Video 12 (same formulas as checks.py)."""
import os
import sys
from math import asin, pi, sin, sqrt

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

import numpy as np

from qilib.style import *

GOOD, BAD = Y_COL, X_COL
ITEM = Z_COL                    # ordinary items
SOL = ACCENT                    # solutions


# ------------------------------------------------------------------ physics
def grover_trace(N, marked, k):
    """[state, after oracle, after reflection, after oracle, ...]: 2k+1 amplitude vectors."""
    a = np.full(N, 1 / sqrt(N))
    out = [a.copy()]
    for _ in range(k):
        a = a.copy(); a[marked] *= -1
        out.append(a)
        a = 2 * a.mean() - a
        out.append(a)
    return out


def half_angle(N, M=1):
    return asin(sqrt(M / N))


def prob(N, M, k):
    return sin((2 * k + 1) * half_angle(N, M)) ** 2


def counting_probs(N, M, t):
    T, phi = 2 ** t, half_angle(N, M) / pi
    k = np.arange(T)
    pe = lambda f: np.array([abs(np.exp(2j * pi * (f - m / T) * k).sum() / T) ** 2 for m in range(T)])
    return (pe(phi) + pe(1 - phi)) / 2


# ------------------------------------------------------------------ scene helpers
def header(scene, s):
    h = txt(s, 30, GREY_B).to_corner(UL, buff=0.4)
    scene.play(FadeIn(h, shift=0.15 * RIGHT), run_time=0.5)
    return h


def clear(scene, *mobs, run_time=0.6):
    mobs = [m for m in mobs if m is not None]
    for m in mobs:
        m.clear_updaters()
    if mobs:
        scene.play(*[FadeOut(m) for m in mobs], run_time=run_time)


def card(title, body, width=3.9, height=3.6, color=GREY_D, size=32):
    box = RoundedRectangle(width=width, height=height, corner_radius=0.18).set_stroke(color, 2).set_fill(GATE_FILL, 0.95)
    t = txt(title, size, WHITE)
    t.set_max_width(width - 0.4).next_to(box.get_top(), DOWN, buff=0.3)
    body.set_max_width(width - 0.5)
    body.move_to(box.get_center() + 0.25 * DOWN)
    return VGroup(box, t, body)


def tick(size=0.3, color=GOOD):
    return VGroup(Line([-0.5, 0, 0], [-0.1, -0.42, 0]), Line([-0.14, -0.42, 0], [0.55, 0.45, 0])).scale(size).set_stroke(color, 5)


def cross(size=0.3, color=BAD):
    return VGroup(Line(UL, DR), Line(UR, DL)).scale(size * 0.45).set_stroke(color, 5)


def counter(getter, pos, size=44, color=WHITE, fmt="{:,.0f}", font="DejaVu Sans"):
    """Live number (Text, not LaTeX: it is rebuilt every frame)."""
    def make():
        return Text(fmt.format(getter()), font=font, font_size=size).set_color(color).move_to(pos)
    return always_redraw(make)


# ------------------------------------------------------------------ amplitude bars
class AmpBars(VGroup):
    """Signed bars on a base line. `to(values)` morphs every bar, through zero if its sign changes."""

    def __init__(self, values, marked=(), center=ORIGIN, width=7.0, scale=3.0, gap=0.28, labels=None,
                 label_size=26, color=ITEM, sol_color=SOL, **kw):
        super().__init__(**kw)
        self.marked, self.c, self.w, self.s, self.g = set(marked), np.array(center, float), width, scale, gap
        self.color_, self.sol_color, self.n = color, sol_color, len(values)
        self.base = Line(self.c + LEFT * (width / 2 + 0.15), self.c + RIGHT * (width / 2 + 0.15)).set_stroke(GREY_B, 2)
        self.rects = self.rects_for(values)
        self.add(self.rects, self.base)
        self.labels = VGroup()
        if labels:
            for i, l in enumerate(labels):
                self.labels.add(Tex(l, font_size=label_size).set_color(sol_color if i in self.marked else SOFT)
                                .move_to([self.x(i), self.c[1] - 0.3, 0]))
            self.add(self.labels)

    def x(self, i):
        return self.c[0] - self.w / 2 + (i + 0.5) * self.w / self.n

    def y(self, v):
        return self.c[1] + self.s * v

    def rects_for(self, values):
        h = self.w / self.n * (1 - self.g) / 2
        g = VGroup()
        for i, v in enumerate(values):
            v = v if abs(v) > 1e-3 else 1e-3
            x, col = self.x(i), self.sol_color if i in self.marked else self.color_
            r = Polygon([x - h, self.c[1], 0], [x + h, self.c[1], 0], [x + h, self.y(v), 0], [x - h, self.y(v), 0])
            g.add(r.set_stroke(col, 1.5).set_fill(col, 0.85))
        return g

    def to(self, values, **kw):
        return Transform(self.rects, self.rects_for(values), **kw)

    def level(self, v, color=ACCENT2, width=3):
        return DashedLine([self.c[0] - self.w / 2 - 0.15, self.y(v), 0], [self.c[0] + self.w / 2 + 0.15, self.y(v), 0],
                          dash_length=0.12).set_stroke(color, width)


# ------------------------------------------------------------------ the (alpha, beta) plane
class Plane(VGroup):
    """Unit half-disc spanned by |alpha> (right) and |beta> (up), centred at `o`."""

    def __init__(self, o=ORIGIN, r=2.6, low=-PI / 6, high=PI / 2, labels=True, size=40, **kw):
        super().__init__(**kw)
        self.o, self.r = np.array(o, float), r
        self.arc = Arc(start_angle=low, angle=high - low, radius=r, arc_center=self.o).set_stroke(GREY_C, 2)
        self.ax = Arrow(self.o, self.o + 1.2 * r * RIGHT, buff=0, thickness=2.5).set_color(GREY_B)
        self.ay = Arrow(self.o, self.o + 1.2 * r * UP, buff=0, thickness=2.5).set_color(GREY_B)
        self.add(self.arc, self.ax, self.ay)
        if labels:
            self.la = Tex(r"|\alpha\rangle", font_size=size).set_color(ITEM).next_to(self.ax, RIGHT, buff=0.12)
            self.lb = Tex(r"|\beta\rangle", font_size=size).set_color(SOL).next_to(self.ay, UP, buff=0.12)
            self.add(self.la, self.lb)

    def p(self, a, r=1.0):
        return self.o + r * self.r * np.array([np.cos(a), np.sin(a), 0])

    def vec(self, a, color=WHITE, thickness=5):
        return Arrow(self.o, self.p(a), buff=0, thickness=thickness).set_color(color)

    def wedge(self, a0, a1, r=0.35, color=ACCENT2, width=4):
        return Arc(start_angle=a0, angle=a1 - a0, radius=r * self.r, arc_center=self.o).set_stroke(color, width)

    def ang_label(self, tex, a, r=0.5, size=34, color=ACCENT2):
        return Tex(tex, font_size=size).set_color(color).move_to(self.p(a, r))

    def reflect(self, vec_mob, a_from, axis, color, **kw):
        """Mirror the arrow across the line at angle `axis`: its tip moves straight through the mirror."""
        a_to = 2 * axis - a_from
        p0, p1 = self.p(a_from), self.p(a_to)

        def upd(m, t):
            q = p0 + (p1 - p0) * t
            m.become(Arrow(self.o, q, buff=0, thickness=5).set_color(color))
        return UpdateFromAlphaFunc(vec_mob, upd, **kw)


# ------------------------------------------------------------------ small drawings
def switch(on, label=None, w=0.95):
    h = w * 0.5
    col = GOOD if on else GREY_D
    body = RoundedRectangle(width=w, height=h, corner_radius=h / 2 - 0.01).set_stroke(GREY_B, 2).set_fill(col, 0.9)
    knob = Circle(radius=h * 0.38).set_stroke(width=0).set_fill(WHITE, 1).move_to(body.get_center() + (1 if on else -1) * (w - h) / 2 * RIGHT)
    g = VGroup(body, knob)
    if label:
        g.add(Tex(label, font_size=38).next_to(body, LEFT, buff=0.22))
    return g


def key_icon(color=GREY_B, teeth=(0.25, 0.4, 0.2)):
    ring = Annulus(inner_radius=0.16, outer_radius=0.3).set_fill(color, 1).set_stroke(width=0)
    shaft = Rectangle(width=1.05, height=0.12).set_fill(color, 1).set_stroke(width=0).move_to([0.8, 0, 0])
    g = VGroup(ring, shaft)
    for k, t in enumerate(teeth):
        g.add(Rectangle(width=0.12, height=t).set_fill(color, 1).set_stroke(width=0).move_to([0.88 + 0.19 * k, -t / 2, 0]))
    return g


def lock_icon(color=ACCENT, opened=False):
    body = RoundedRectangle(width=1.5, height=1.2, corner_radius=0.14).set_stroke(color, 3).set_fill(GATE_FILL, 1)
    sh = VGroup(Arc(start_angle=0, angle=PI, radius=0.45).set_stroke(color, 7), Line([-0.45, 0, 0], [-0.45, -0.25, 0]).set_stroke(color, 7),
                Line([0.45, 0, 0], [0.45, -0.25, 0]).set_stroke(color, 7))
    sh.move_to(body.get_top() + (0.5 if opened else 0.3) * UP)
    hole = VGroup(Dot(radius=0.13).set_fill(color, 1), Rectangle(width=0.1, height=0.3).set_fill(color, 1).set_stroke(width=0).shift(0.17 * DOWN))
    hole.move_to(body)
    return VGroup(sh, body, hole)


def meter(size=0.6):
    b = RoundedRectangle(width=size * 1.25, height=size, corner_radius=0.07).set_stroke(GREY_B, 2).set_fill(GATE_FILL, 1)
    a = Arc(start_angle=PI * 0.85, angle=-PI * 0.7, radius=size * 0.42).set_stroke(WHITE, 2).move_to(b.get_center() + 0.02 * UP)
    n = Line(b.get_center() + size * 0.22 * DOWN, b.get_center() + size * np.array([0.26, 0.28, 0])).set_stroke(WHITE, 2)
    return VGroup(b, a, n)


def code_card(lines, size=22):
    kw = {"from": "#C792EA", "import": "#C792EA", "for": "#C792EA", "in ": "#C792EA"}
    rows = VGroup()
    for ln in lines:
        t = Text(ln or " ", font="DejaVu Sans Mono", font_size=size, t2c=kw if not ln.strip().startswith("#") else {})
        if ln.strip().startswith("#"):
            t.set_color(GREY_B)
        if ln.startswith("    "):
            t.indent = 1
        rows.add(t)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
    for ln, t in zip(lines, rows):
        if ln.startswith("    "):
            t.shift(0.55 * RIGHT)
    return VGroup(panel(rows, buff=0.3, color=GREY_D), rows)


class DotField(DotCloud):
    """A large field of entries drawn as one point cloud; recolour cheaply with `paint`."""

    def __init__(self, cols=100, rows=36, width=11.6, height=4.1, center=ORIGIN, radius=0.04, **kw):
        xs = np.linspace(-width / 2, width / 2, cols) + center[0]
        ys = np.linspace(height / 2, -height / 2, rows) + center[1]
        X, Y = np.meshgrid(xs, ys)
        pts = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
        super().__init__(points=pts, radius=radius, **kw)
        self.set_color(GREY_C)
        self.pts, self.nx, self.ny = pts, cols, rows

    def paint(self, mask, color, opacity=1.0):
        self.data["rgba"][mask] = [*color_to_rgb(color), opacity]
        return self


# axes with explicit coordinate map (no LaTeX-heavy Axes object)
class Chart(VGroup):
    def __init__(self, org, w, h, xmax, ymax, xticks=(), yticks=(), xlabel="", ylabel="", size=26, **kw):
        super().__init__(**kw)
        self.org, self.w, self.h, self.xm, self.ym = np.array(org, float), w, h, xmax, ymax
        self.add(VGroup(Line(self.c(0, 0), self.c(xmax, 0) + 0.2 * RIGHT), Line(self.c(0, 0), self.c(0, ymax) + 0.2 * UP)).set_stroke(GREY_B, 2))
        for v, l in xticks:
            self.add(Line(self.c(v, 0), self.c(v, 0) + 0.1 * DOWN).set_stroke(GREY_B, 2),
                     Tex(l, font_size=size).set_color(SOFT).move_to(self.c(v, 0) + 0.32 * DOWN))
        for v, l in yticks:
            self.add(Line(self.c(0, v), self.c(0, v) + 0.1 * LEFT).set_stroke(GREY_B, 2),
                     Tex(l, font_size=size).set_color(SOFT).next_to(self.c(0, v), LEFT, buff=0.2))
        if xlabel:
            self.add(txt(xlabel, size, SOFT).move_to(self.c(xmax / 2, 0) + 0.75 * DOWN))
        if ylabel:
            self.add(txt(ylabel, size, SOFT).next_to(self.c(0, ymax), UP, buff=0.3))

    def c(self, x, y):
        return self.org + np.array([self.w * x / self.xm, self.h * y / self.ym, 0])

    def curve(self, f, a, b, color, width=4, n=200):
        return VMobject().set_points_as_corners([self.c(x, f(x)) for x in np.linspace(a, b, n)]).set_stroke(color, width)
