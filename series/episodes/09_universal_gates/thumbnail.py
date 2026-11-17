"""Video 9 cover images: YouTube thumbnail (16:9) and reel cover (9:16).

    bash make.sh 09 thumb      ->  build/thumbs/V9_Thumbnail.jpg (1920x1080), V9_ReelCover.jpg (1080x1920)

The sphere is covered with the states |psi> = V|0> reachable by short H/T circuits (up to 16 gates):
the picture *is* the episode's message - a tiny toolbox already fills the Bloch sphere.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

import numpy as np

from qilib.style import *
from scenes_01_02 import CAM, cnot_icon, fixed
from scenes_03_06 import _H, _T, RY1_WORDS, frame_from_matrix, so3, su2_rot, word_matrix

BOLD_FONT = "DejaVu Sans"


def reachable_bloch_points(max_len=16):
    """Bloch vectors of V|0> for all H/T words up to max_len (deduplicated)."""
    seen, frontier, pts = set(), [(np.eye(2, dtype=complex), "")], []
    for _ in range(max_len):
        nxt = []
        for U, w in frontier:
            for g, G in (("H", _H), ("T", _T)):
                if (g == "H" and w.endswith("H")) or (g == "T" and w.endswith("T" * 7)):
                    continue
                V = G @ U
                psi = V[:, 0]
                b = np.real([2 * (psi[0].conjugate() * psi[1]).real,
                             2 * (psi[0].conjugate() * psi[1]).imag,
                             abs(psi[0]) ** 2 - abs(psi[1]) ** 2])
                key = tuple(np.round(b, 4))
                if key in seen:
                    continue
                seen.add(key)
                pts.append(b)
                nxt.append((V, w + g))
        frontier = nxt
    return np.array(pts)


def bold(s, size, color=WHITE):
    return Text(s, font=BOLD_FONT, weight=BOLD, font_size=size).set_color(color)


def glow_backdrop(center, radius, color=BLUE_E, rings=14):
    """Soft halo behind the sphere (stacked translucent discs)."""
    g = VGroup()
    for k in range(rings):
        r = radius * (1 + 0.09 * k)
        g.add(Circle(radius=r).set_stroke(width=0).set_fill(color, 0.05).move_to(center))
    return g


def sphere_art(frame, center, r, n_dots=16):
    bloch = Bloch(frame, center=center, r=r, label_size=int(26 * r / 2))
    pts = reachable_bloch_points(n_dots)
    cloud = GlowDots(bloch.c + r * pts, radius=0.03 * r, glow_factor=1.5, color=ACCENT)
    ghost = frame_from_matrix(bloch, so3(su2_rot([0, 1, 0], 1.0)), width=0.06 * r / 2, opacity=0.35)
    best = frame_from_matrix(bloch, so3(word_matrix(RY1_WORDS[-1])), width=0.05 * r / 2)
    return Group(bloch.body, cloud, ghost, best), bloch


class V9_Thumbnail(Scene):
    """1920x1080. Left: the claim. Right: the Bloch sphere filled by H/T circuits.
    Bottom-right stays empty (YouTube draws the duration there)."""

    def construct(self):
        frame = self.frame
        frame.reorient(*CAM)
        R = frame.get_orientation().as_matrix()

        center = 3.5 * R[:, 0] + 0.1 * R[:, 1]
        halo = fixed(glow_backdrop(RIGHT * 3.5 + UP * 0.1, 2.6))
        art, _ = sphere_art(frame, center, 2.45)

        badge_txt = bold("QUBIT INK  #9", 30, BG)
        badge = VGroup(RoundedRectangle(width=badge_txt.get_width() + 0.5, height=0.62, corner_radius=0.12)
                       .set_stroke(width=0).set_fill(ACCENT2, 1), badge_txt)
        big = bold("3 GATES", 150, ACCENT)
        arrow_line = VGroup(bold("\u2192", 92), bold("ANY", 92)).arrange(RIGHT, buff=0.3)
        rest = bold("quantum computation", 54)
        tools = VGroup(gate_box("H", size=1.05, font_size=56), gate_box("T", size=1.05, font_size=56),
                       cnot_icon().scale(1.45)).arrange(RIGHT, buff=0.55)
        left = VGroup(badge, big, arrow_line, rest, tools).arrange(DOWN, aligned_edge=LEFT, buff=0.38)
        tools.shift(0.15 * DOWN)
        left.to_edge(LEFT, buff=0.6)
        fixed(left)

        items = [halo, art, left]
        if os.path.exists(LOGO_FILE):
            logo = ImageMobject(LOGO_FILE, height=1.0).to_corner(UR, buff=0.35)
            logo.fix_in_frame()
            items.append(logo)
        self.add(*items)


class V9_ReelCover(Scene):
    """1080x1920 (screen 4.5 x 8). Key content sits in the middle 4:5 band, which Instagram's grid shows."""

    def construct(self):
        frame = self.frame
        frame.reorient(*CAM)
        R = frame.get_orientation().as_matrix()

        center = -0.55 * R[:, 1]
        halo = fixed(glow_backdrop(DOWN * 0.55, 1.6))
        art, _ = sphere_art(frame, center, 1.5)

        big = bold("3 GATES", 84, ACCENT)
        line = VGroup(bold("\u2192", 50), bold("ANY", 50)).arrange(RIGHT, buff=0.18)
        rest = bold("quantum computation", 30)
        top = fixed(VGroup(big, line, rest).arrange(DOWN, buff=0.22).move_to(UP * 2.0))
        foot = fixed(bold("QUBIT INK  ·  VIDEO 9", 22, SOFT).move_to(DOWN * 3.15))

        items = [halo, art, top, foot]
        if os.path.exists(LOGO_FILE):
            logo = ImageMobject(LOGO_FILE, height=0.55)
            Group(logo, foot).arrange(RIGHT, buff=0.2).move_to(DOWN * 3.2)
            logo.fix_in_frame()
            items.append(logo)
        self.add(*items)
