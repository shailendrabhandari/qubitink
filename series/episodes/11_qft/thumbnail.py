"""Video 11 cover images: YouTube thumbnail (16:9) and reel cover (9:16).

    bash make.sh 11 thumb      ->  build/thumbs/V11_Thumbnail.jpg (1920x1080), V11_ReelCover.jpg (1080x1920)

The art is the video's central picture: the QFT writes a number into phases that turn like clock hands
(half, quarter and eighth turns), and a hidden period becomes a comb of peaks.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v11_common import *

BOLD_FONT = "DejaVu Sans"
COLS = (Z_COL, ACCENT2, ACCENT)


def bold(s, size, color=WHITE):
    return Text(s, font=BOLD_FONT, weight=BOLD, font_size=size).set_color(color)


def glow(center, radius, color=BLUE_E, rings=14):
    return VGroup(*[Circle(radius=radius * (1 + 0.09 * k)).set_stroke(width=0).set_fill(color, 0.05).move_to(center)
                    for k in range(rings)])


def clock(r, ticks, color, turns):
    circ = Circle(radius=r).set_stroke(GREY_B, 3).set_fill(GATE_FILL, 1)
    tk = VGroup(*[Line(ORIGIN, 0.16 * r * RIGHT).set_stroke(GREY_C, 3)
                  .move_to((r - 0.1 * r) * np.array([np.cos(TAU * i / ticks), np.sin(TAU * i / ticks), 0])).rotate(TAU * i / ticks)
                  for i in range(ticks)])
    a = TAU * turns
    tip = (r - 0.16 * r) * np.array([np.cos(a), np.sin(a), 0])
    hand = Group(Line(ORIGIN, tip).set_stroke(color, 10 * r), Dot(radius=0.08 * r).set_fill(color, 1),
                  GlowDot(tip, radius=0.5 * r, color=color))
    return Group(circ, tk, hand)


def comb(width, height, color=ACCENT2):
    p = order_finding_probs(2, 21, 11)
    keep = [(i, v) for i, v in enumerate(p) if v > 2e-4]
    x0 = -width / 2
    return VGroup(*[Line([x0 + width * (i + 0.5) / 2048, 0, 0], [x0 + width * (i + 0.5) / 2048, height * v / p.max(), 0])
                    .set_stroke(color, 5) for i, v in keep])


class V11_Thumbnail(Scene):
    """1920x1080: claim on the left, phase clocks + spectral comb on the right; bottom-right kept clear."""

    def construct(self):
        j = 5                                              # |101>: hands at 1/2, 1/4 (mod 1), 5/8 turns
        halo = glow(RIGHT * 3.7 + UP * 0.6, 2.7)
        clocks = Group(*[clock(0.9, 2 ** (k + 1), c, j / 2 ** (k + 1)) for k, c in enumerate(COLS)])
        for k, c in enumerate(clocks):
            c.shift(np.array([1.75 + 2.0 * k, 1.3, 0]) - c[0].get_center())
        cb = comb(5.4, 1.5).move_to([3.75, -1.7, 0], aligned_edge=DOWN)
        base = Line([1.0, -1.7, 0], [6.5, -1.7, 0]).set_stroke(GREY_B, 2)

        badge_txt = bold("QUBIT INK  #11", 30, BG)
        badge = VGroup(RoundedRectangle(width=badge_txt.get_width() + 0.5, height=0.62, corner_radius=0.12)
                       .set_stroke(width=0).set_fill(ACCENT2, 1), badge_txt)
        l1 = bold("QUANTUM", 104, ACCENT)
        l2 = bold("FOURIER", 104)
        l3 = bold("TRANSFORM", 88)
        l4 = bold("from phases to factoring", 42, SOFT)
        left = VGroup(badge, l1, l2, l3, l4).arrange(DOWN, aligned_edge=LEFT, buff=0.26).to_edge(LEFT, buff=0.6).shift(0.25 * UP)
        eq = Tex(r"|j\rangle \mapsto \frac{1}{\sqrt N}\sum_k e^{2\pi i jk/N}|k\rangle", font_size=50).next_to(left, DOWN, buff=0.35, aligned_edge=LEFT)

        items = [halo, base, cb, clocks, left, eq]
        if os.path.exists(LOGO_FILE):
            items.append(ImageMobject(LOGO_FILE, height=1.0).to_corner(UR, buff=0.35))
        self.add(*items)


class V11_ReelCover(Scene):
    """1080x1920 (screen 4.5 x 8). Key content inside the middle 4:5 band (Instagram grid crop)."""

    def construct(self):
        j = 5
        halo = glow(DOWN * 0.3, 1.8)
        top = VGroup(bold("QUANTUM", 62, ACCENT), bold("FOURIER", 62), bold("TRANSFORM", 54),
                     bold("from phases to factoring", 24, SOFT)).arrange(DOWN, buff=0.16).move_to(UP * 2.35)
        clocks = Group(*[clock(0.6, 2 ** (k + 1), c, j / 2 ** (k + 1)) for k, c in enumerate(COLS)])
        for k, c in enumerate(clocks):
            c.shift(np.array([1.45 * (k - 1), 0.1, 0]) - c[0].get_center())
        cb = comb(3.9, 1.2).move_to([0, -2.1, 0], aligned_edge=DOWN)
        base = Line([-2.0, -2.1, 0], [2.0, -2.1, 0]).set_stroke(GREY_B, 2)
        foot = bold("QUBIT INK  ·  VIDEO 11", 22, SOFT)
        items = [halo, base, cb, clocks, top]
        if os.path.exists(LOGO_FILE):
            logo = ImageMobject(LOGO_FILE, height=0.55)
            Group(logo, foot).arrange(RIGHT, buff=0.2).move_to(DOWN * 3.2)
            items.append(logo)
        else:
            foot.move_to(DOWN * 3.2)
        items.append(foot)
        self.add(*items)
