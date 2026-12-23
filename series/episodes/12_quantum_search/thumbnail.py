"""Video 12 cover images: YouTube thumbnail (16:9) and reel cover (9:16).

    bash make.sh 12 thumb      ->  build/thumbs/V12_Thumbnail.jpg (1920x1080), V12_ReelCover.jpg (1080x1920)

The art is the video's central picture: a city of 64 equal towers in which one answer rises.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v12_common import *


def bold(s, size, color=WHITE):
    return Text(s, font="DejaVu Sans", weight=BOLD, font_size=size).set_color(color).fix_in_frame()


def glow(center, radius, color=BLUE_E, rings=14):
    return VGroup(*[Circle(radius=radius * (1 + 0.09 * k)).set_stroke(width=0).set_fill(color, 0.05).move_to(center)
                    for k in range(rings)]).fix_in_frame()


def city(k=3, H=5.2, mark=27):
    a = np.abs(grover_trace(64, [mark], 6)[2 * k])
    g = Group(Square(7.6).set_stroke(ITEM, 2, opacity=0.6).set_fill("#0E1730", 1))
    for i in range(64):
        x, y, h = (i % 8 - 3.5) * 0.92, (i // 8 - 3.5) * 0.92, max(0.05, H * a[i])
        c = Cube(side_length=0.62, color=SOL if i == mark else ITEM)
        c.set_shading(0.45, 0.3, 0.3)
        c.stretch_to_fit_depth(h)
        c.move_to([x, y, h / 2])
        g.add(c)
    g.add(GlowDot([(mark % 8 - 3.5) * 0.92, (mark // 8 - 3.5) * 0.92, H * a[mark]], radius=2.0, color=SOL))
    return g


class V12_Thumbnail(Scene):
    """1920x1080: claim on the left, the city on the right; bottom-right corner kept clear."""

    def construct(self):
        f = self.frame
        f.reorient(24, 64, 0).set_height(11.5)
        R = f.get_orientation().as_matrix()
        f.move_to(np.array([0, 0, 1.7]) - 4.0 * R[:, 0])
        bt = bold("QUBIT INK  #12", 30, BG)
        badge = VGroup(RoundedRectangle(width=bt.get_width() + 0.5, height=0.62, corner_radius=0.12)
                       .set_stroke(width=0).set_fill(ACCENT2, 1), bt).fix_in_frame()
        left = VGroup(badge, bold("QUANTUM", 100, SOL), bold("SEARCH", 100), bold("500,000 checks", 46, BAD),
                      bold("or 785 steps?", 54)).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        left.to_edge(LEFT, buff=0.6).shift(0.45 * UP).fix_in_frame()
        eq = Tex(r"\text{steps} \approx \frac{\pi}{4}\sqrt{N}", font_size=58).next_to(left, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(glow(RIGHT * 3.0 + UP * 0.3, 2.7), city(), left, eq.fix_in_frame())
        if os.path.exists(LOGO_FILE):
            lg = ImageMobject(LOGO_FILE, height=1.0).to_corner(UR, buff=0.35)
            lg.fix_in_frame()
            self.add(lg)


class V12_ReelCover(Scene):
    """1080x1920 (screen 4.5 x 8). Key content inside the middle 4:5 band (Instagram grid crop)."""

    def construct(self):
        f = self.frame
        f.reorient(24, 64, 0).set_height(20)
        R = f.get_orientation().as_matrix()
        f.move_to(np.array([0, 0, 1.5]) + 2.4 * R[:, 1])
        top = VGroup(bold("QUANTUM", 62, SOL), bold("SEARCH", 62), bold("500,000 checks", 28, BAD), bold("or 785 steps?", 32)).arrange(DOWN, buff=0.18)
        top.move_to([0, 2.05, 0]).fix_in_frame()
        foot = bold("QUBIT INK  ·  VIDEO 12", 22, SOFT)
        self.add(glow(DOWN * 0.8, 1.7), city(), top)
        if os.path.exists(LOGO_FILE):
            lg = ImageMobject(LOGO_FILE, height=0.55)
            Group(lg, foot).arrange(RIGHT, buff=0.2).move_to([0, -3.2, 0])
            lg.fix_in_frame()
            self.add(lg)
        self.add(foot)
