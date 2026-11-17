"""House style for Video 9: palette, logo, text, circuits, Bloch sphere."""
import os

import numpy as np
from manimlib import *

from . import LOGO_FILE

# ---------------------------------------------------------------- palette
BG = "#0B0D13"
X_COL, Y_COL, Z_COL = "#FF6B6B", "#6BD38A", "#58A6FF"   # Bloch axes
ACCENT = YELLOW            # the thing being explained right now
ACCENT2 = TEAL_B
SOFT = GREY_B              # secondary text
GATE_FILL = "#151B2B"
GATE_STROKE = BLUE_B
WIRE = GREY_C



def add_logo(scene, height=0.55, opacity=0.9):
    """Small channel logo, bottom-right, fixed to the screen."""
    if not os.path.exists(LOGO_FILE):
        return None
    logo = ImageMobject(LOGO_FILE, height=height)
    logo.set_opacity(opacity)
    logo.to_corner(DR, buff=0.22)
    logo.fix_in_frame()
    scene.add(logo)
    return logo


def title_card(scene, title, subtitle="", label="", hold=2.2):
    """Opening card: logo, title, subtitle, small series label."""
    t = txt(title, 80)
    parts = [t] + ([txt(subtitle, 38, SOFT)] if subtitle else [])
    content = VGroup(*parts).arrange(DOWN, buff=0.45)
    logo = ImageMobject(LOGO_FILE, height=1.5) if os.path.exists(LOGO_FILE) else None
    if logo is not None:
        logo.next_to(content, UP, buff=0.45)
        Group(logo, content).center()
        scene.play(FadeIn(logo, scale=0.85), run_time=0.8)
    scene.play(Write(t), run_time=1.6)
    tag = txt(rf"Qubit Ink $\cdot$ {label}", 28, GREY_C).to_corner(DL, buff=0.35) if label else VGroup()
    scene.play(*[FadeIn(m, shift=0.2 * UP) for m in parts[1:]], FadeIn(tag), run_time=0.8)
    scene.wait(hold)
    scene.play(*[FadeOut(m) for m in [content, tag] + ([logo] if logo is not None else [])], run_time=0.8)


def txt(s, size=36, color=WHITE, **kw):
    """Running text set in LaTeX (Computer Modern, the 3b1b look)."""
    return TexText(s, font_size=size, **kw).set_color(color)


def caption(s, size=30):
    return txt(s, size, SOFT)


def panel(mob, buff=0.35, color=GREY_D, fill=GATE_FILL, opacity=0.85):
    r = RoundedRectangle(width=mob.get_width() + 2 * buff, height=mob.get_height() + 2 * buff, corner_radius=0.18)
    r.set_stroke(color, 1.5).set_fill(fill, opacity).move_to(mob)
    return r


# ---------------------------------------------------------------- circuits
def gate_box(label, color=GATE_STROKE, size=0.72, font_size=34):
    lab = Tex(label, font_size=font_size)
    w = max(size, lab.get_width() + 0.3)
    box = RoundedRectangle(width=w, height=size, corner_radius=0.08)
    box.set_stroke(color, 2.5).set_fill(GATE_FILL, 1)
    lab.move_to(box)
    return VGroup(box, lab)


def build_circuit(n, ops, step=1.05, gap=0.95, pad=0.55, labels=None, out_labels=None, font_size=32):
    """Simple circuit drawer.

    ops: list of columns; each item one of
        ("g", wire, "H")                          single-qubit gate
        ("cx", control, target)                   CNOT
        ("cu", {wire: 0/1, ...}, target, "U")     controlled gate (0 = open control)
        ("x", {wire: 0/1, ...}, target)           multi-controlled NOT
        ("swap", a, b)                            SWAP
    A column may also be a list of such items placed at the same x.
    Wire 0 is drawn on top.
    """
    cols = [c if isinstance(c, list) else [c] for c in ops]
    length = pad * 2 + step * max(len(cols) - 1, 0)
    ys = [(n - 1) / 2 * gap - k * gap for k in range(n)]
    gates = VGroup()
    boxes = {k: [] for k in range(n)}   # x-extent of boxes per wire: wires are drawn around them
    for j, col in enumerate(cols):
        x = -length / 2 + pad + j * step
        for op in col:
            kind = op[0]
            if kind == "g":
                g = gate_box(op[2], font_size=font_size).move_to([x, ys[op[1]], 0])
                gates.add(g)
                boxes[op[1]].append((g.get_left()[0], g.get_right()[0]))
            elif kind == "swap":
                a, b2 = op[1], op[2]
                parts = VGroup(Line([x, ys[a], 0], [x, ys[b2], 0]).set_stroke(WHITE, 2.5))
                for w in (a, b2):
                    c0 = np.array([x, ys[w], 0])
                    parts.add(VGroup(Line(c0 + 0.16 * (UL), c0 + 0.16 * (DR)), Line(c0 + 0.16 * (UR), c0 + 0.16 * (DL))).set_stroke(WHITE, 3))
                gates.add(parts)
            else:
                if kind == "cx":
                    controls, target, label = {op[1]: 1}, op[2], None
                elif kind == "x":
                    controls, target, label = op[1], op[2], None
                else:
                    controls, target, label = op[1], op[2], op[3]
                span = [ys[w] for w in list(controls) + [target]]
                vline = Line([x, min(span), 0], [x, max(span), 0]).set_stroke(WHITE, 2.5)
                parts = VGroup(vline)
                for w, v in controls.items():
                    d = Dot([x, ys[w], 0], radius=0.09)
                    if v == 0:
                        d.set_fill(BG, 1).set_stroke(WHITE, 2.5)
                    else:
                        d.set_fill(WHITE, 1)
                    parts.add(d)
                if label is None:
                    c = Circle(radius=0.22).move_to([x, ys[target], 0]).set_stroke(WHITE, 2.5).set_fill(BG, 1)
                    plus = VGroup(Line(c.get_top(), c.get_bottom()), Line(c.get_left(), c.get_right())).set_stroke(WHITE, 2.5)
                    parts.add(c, plus)
                else:
                    gb = gate_box(label, font_size=font_size).move_to([x, ys[target], 0])
                    yt, h2, cy = ys[target], gb.get_height() / 2, [ys[w] for w in controls]
                    vl = VGroup()          # control line stops at the box (strokes can draw over fills)
                    if max(cy) > yt:
                        vl.add(Line([x, yt + h2, 0], [x, max(cy), 0]))
                    if min(cy) < yt:
                        vl.add(Line([x, min(cy), 0], [x, yt - h2, 0]))
                    parts.submobjects[0] = vl.set_stroke(WHITE, 2.5)
                    parts.add(gb)
                    boxes[target].append((gb.get_left()[0], gb.get_right()[0]))
                gates.add(parts)
    # wires as segments that stop at gate boxes (a 3D-oriented camera draws strokes over fills)
    wires = VGroup()
    for k, y in enumerate(ys):
        cuts, segs, x0 = sorted(boxes[k]), VGroup(), -length / 2
        for lo, hi in cuts:
            if lo > x0:
                segs.add(Line([x0, y, 0], [lo, y, 0]))
            x0 = max(x0, hi)
        if x0 < length / 2:
            segs.add(Line([x0, y, 0], [length / 2, y, 0]))
        wires.add(segs.set_stroke(WIRE, 2))
    circ = VGroup(wires, gates)
    if labels:
        circ.add(VGroup(*[Tex(l, font_size=font_size).next_to(w, LEFT, buff=0.2) for l, w in zip(labels, wires)]))
    if out_labels:
        circ.add(VGroup(*[Tex(l, font_size=font_size).next_to(w, RIGHT, buff=0.2) for l, w in zip(out_labels, wires)]))
    return circ


# ---------------------------------------------------------------- Bloch sphere
def face_camera(mob, frame):
    """Rotate a flat mobject so it faces the (fixed) camera."""
    mob.apply_matrix(frame.get_orientation().as_matrix(), about_point=mob.get_center())
    return mob


def arrow3d(start, end, color, width=0.05, tip_len=0.28, tip_r=0.11):
    start, end = np.array(start, float), np.array(end, float)
    v = end - start
    u = v / np.linalg.norm(v)
    shaft = Line3D(start, end - tip_len * u, width=width, resolution=(12, 2))
    tip = Cone(height=tip_len, radius=tip_r, axis=u, resolution=(16, 2))
    tip.shift(end - tip_len * u - tip.get_center() + tip_len / 2 * u)
    g = Group(shaft, tip)
    g.set_color(color)
    return g


class Bloch:
    """Bloch sphere centred at `center`, radius r."""

    def __init__(self, frame, center=ORIGIN, r=2.0, label_size=34):
        self.frame, self.c, self.r, self.ls = frame, np.array(center, float), r, label_size
        sphere = Sphere(radius=r, resolution=(61, 31)).set_color(BLUE_E, opacity=0.10)
        sphere.set_shading(0.25, 0.15, 0.0)
        sphere.deactivate_depth_test()       # never hide the arrows inside the sphere
        mesh = SurfaceMesh(sphere, resolution=(13, 7)).set_stroke(WHITE, 0.6, opacity=0.12)
        equator = Circle(radius=r).set_stroke(WHITE, 1.2, opacity=0.4)
        meridian = Circle(radius=r).rotate(PI / 2, RIGHT).set_stroke(WHITE, 1.0, opacity=0.25)
        axes = VGroup(*[
            DashedLine(-1.25 * r * v, 1.25 * r * v, dash_length=0.08).set_stroke(GREY_B, 1.5, opacity=0.6)
            for v in (RIGHT, UP, OUT)
        ])
        self.body = Group(sphere, mesh, equator, meridian, axes).shift(self.c)
        self.labels = Group(
            self.label(r"|0\rangle", r * OUT, screen=(-0.22 * r, 0.12 * r)),
            self.label(r"|1\rangle", -r * OUT, screen=(-0.22 * r, -0.12 * r)),
            self.label(r"x", 1.38 * r * RIGHT, color=X_COL),
            self.label(r"y", 1.38 * r * UP, color=Y_COL),
            self.label(r"z", 1.38 * r * OUT, color=Z_COL),
        )
        self.group = Group(self.body, self.labels)

    def p(self, v):
        """World point of Bloch vector v (unit vector -> sphere surface)."""
        return self.c + self.r * np.array(v, float)

    def screen_vec(self, dx, dy):
        """World vector that appears as (dx, dy) on screen."""
        R = self.frame.get_orientation().as_matrix()
        return dx * R[:, 0] + dy * R[:, 1]

    def label(self, tex, offset, color=WHITE, size=None, screen=(0, 0)):
        m = Tex(tex, font_size=size or self.ls).set_color(color)
        face_camera(m, self.frame)
        m.move_to(self.c + np.array(offset, float) + self.screen_vec(*screen))
        return m

    def vec(self, v, color=ACCENT, width=0.06):
        return arrow3d(self.c, self.p(v), color, width=width)

    def frame_arrows(self, colors=(X_COL, Y_COL, Z_COL), width=0.05, opacity=1.0):
        g = Group(*[arrow3d(self.c, self.p(v), col, width=width) for v, col in zip((RIGHT, UP, OUT), colors)])
        if opacity < 1:
            g.set_opacity(opacity)
        return g

    def ring(self, axis, color, opacity=0.9, width=4):
        """Great circle perpendicular to `axis`, i.e. the path of a rotation about it."""
        axis = np.array(axis, float) / np.linalg.norm(axis)
        circ = Circle(radius=self.r * 1.02).set_stroke(color, width, opacity=opacity)
        circ.apply_matrix(z_to_vector(axis))
        return circ.shift(self.c)
