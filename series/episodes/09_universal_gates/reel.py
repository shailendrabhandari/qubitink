"""Video 9 reel: vertical 1080x1920, ~100 s, burned-in captions, ends with a pointer to the full video.

Render:  bash make.sh 09 reel          (bash make.sh 09 reel-preview  for a quick 540x960 check)
Screen is 4.5 x 8 units. Content stays in y in [-1.8, 3.2]; captions sit at y = -2.3,
above the area covered by Instagram / YouTube Shorts buttons.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

import numpy as np

from qilib.style import *
from qilib.narrated import NarratedScene
from scenes_01_02 import CAM, cnot_icon, fixed, unitary_grid
from scenes_03_06 import RY1_WORDS, dist, frame_from_matrix, so3, su2_rot, word_matrix, word_strip


class V9_Reel(NarratedScene):
    AUDIO_KEY = "reel"
    CAPTIONS = True
    CAPTION_WORDS = 5

    def construct(self):
        frame = self.frame
        frame.reorient(*CAM)                     # only the Bloch sphere lives in 3D; all else is fixed
        R = frame.get_orientation().as_matrix()

        head = fixed(txt(r"Qubit Ink $\cdot$ Video 9", 24, SOFT).to_edge(UP, buff=0.45))
        if os.path.exists(LOGO_FILE):
            logo = ImageMobject(LOGO_FILE, height=0.42).next_to(head, LEFT, buff=0.15)
            logo.fix_in_frame()
            self.add(logo)
        self.add(head)

        # 0 - hook
        with self.beat() as b:
            big = txt(r"3 gates", 72, ACCENT)
            sub = txt(r"$\to$ any quantum computation?", 30)
            tools = VGroup(gate_box("H", size=0.6, font_size=30), gate_box("T", size=0.6, font_size=30),
                           cnot_icon().scale(0.75)).arrange(RIGHT, buff=0.4)
            hook = fixed(VGroup(big, sub, tools).arrange(DOWN, buff=0.45).move_to(UP * 0.9))
            self.play(FadeIn(big, scale=1.3), run_time=0.7)
            self.play(Write(sub), run_time=b.fit(0.3))
            self.play(LaggedStartMap(FadeIn, tools, shift=0.2 * UP, lag_ratio=0.3), run_time=0.9)

        # 1 - a computation is a unitary matrix
        with self.beat() as b:
            self.play(FadeOut(hook), run_time=0.5)
            grid = unitary_grid(8, 0.34)
            U = Tex(r"U =", font_size=40).next_to(grid, LEFT, buff=0.2)
            g = fixed(VGroup(U, grid).move_to(UP * 1.2))
            cap = fixed(Tex(r"3 \text{ qubits}:\ 8 \times 8 = 64 \text{ complex numbers}", font_size=26).next_to(g, DOWN, buff=0.4))
            self.play(Write(U), ShowCreation(grid[1]), LaggedStartMap(FadeIn, grid[0], lag_ratio=0.015), run_time=b.fit(0.45))
            self.play(Write(cap), run_time=b.fit(0.3))

        # Bloch sphere (upper half of the screen)
        bloch = Bloch(frame, center=0.7 * R[:, 1], r=1.2, label_size=22)
        c = bloch.c

        # 2 - step one: rotations, two axes suffice
        with self.beat() as b:
            self.play(FadeOut(VGroup(g, cap)), run_time=0.5)
            step = fixed(txt(r"\textbf{1}\ \ one qubit $=$ a rotation", 30, ACCENT2).move_to(UP * 3.0))
            zy = fixed(Tex(r"U = e^{i\alpha} R_z(\beta)\,R_y(\gamma)\,R_z(\delta)", font_size=30,
                           t2c={r"R_z": Z_COL, r"R_y": Y_COL}).set_max_width(4.1).move_to(DOWN * 1.3))
            rz, ry = bloch.ring(OUT, Z_COL, width=3), bloch.ring(UP, Y_COL, width=3)
            self.play(FadeIn(step), FadeIn(bloch.body), FadeIn(bloch.labels), run_time=1.0)
            self.play(ShowCreation(rz), ShowCreation(ry), run_time=b.fit(0.25))
            self.play(Write(zy), run_time=b.fit(0.3))

        # 3 - Hadamard = Rz(pi) then Ry(pi/2)
        with self.beat() as b:
            arrows = bloch.frame_arrows(width=0.035)
            circ = fixed(build_circuit(1, [("g", 0, r"R_z(\pi)"), ("g", 0, r"R_y(\pi/2)")], step=1.5, pad=0.55,
                                       font_size=26).set_width(2.7))
            eqH = fixed(VGroup(Tex("=", font_size=30), gate_box("H", size=0.5, font_size=26)).arrange(RIGHT, buff=0.15))
            eqH.next_to(circ, RIGHT, buff=0.12)
            VGroup(circ, eqH).set_max_width(4.1).move_to(DOWN * 1.3)
            self.play(FadeOut(VGroup(zy)), FadeOut(Group(rz, ry)), FadeIn(arrows), FadeIn(circ), FadeIn(eqH), run_time=0.8)
            self.play(Rotate(arrows, PI, axis=OUT, about_point=c), run_time=b.fit(0.3, 1.2))
            self.play(Rotate(arrows, PI / 2, axis=UP, about_point=c), run_time=b.fit(0.3, 1.2))

        # 4 - step two: add CNOT, exact
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, arrows)), FadeOut(VGroup(circ, eqH, step)), run_time=0.6)
            step2 = fixed(txt(r"\textbf{2}\ \ add one CNOT", 30, ACCENT2).move_to(UP * 3.0))
            bell = build_circuit(2, [("g", 0, "H"), ("cx", 0, 1)], step=1.2, gap=0.9,
                                 labels=[r"|0\rangle", r"|0\rangle"], font_size=32)
            out = Tex(r"\tfrac{1}{\sqrt{2}}\big(|00\rangle+|11\rangle\big)", font_size=30)
            res = txt(r"$+$ single-qubit gates $=$ \textbf{any} $n$-qubit $U$, exactly", 24)
            blk = fixed(VGroup(bell, out, res).arrange(DOWN, buff=0.45).move_to(UP * 0.9))
            self.play(FadeIn(step2), ShowCreation(bell[0]), FadeIn(bell[1]), FadeIn(bell[2]), run_time=b.fit(0.3))
            self.play(Write(out), run_time=0.8)
            self.play(FadeIn(res, shift=0.1 * UP), run_time=b.fit(0.25))

        # 5 - step three: finite toolbox, search
        with self.beat() as b:
            self.play(FadeOut(VGroup(blk, step2)), run_time=0.5)
            step3 = fixed(txt(r"\textbf{3}\ \ only H and T", 30, ACCENT).move_to(UP * 3.0))
            tools = fixed(VGroup(gate_box("H", size=0.8, font_size=40), gate_box("T", size=0.8, font_size=40))
                          .arrange(RIGHT, buff=0.6).move_to(UP * 1.6))
            srch = fixed(txt(r"search the best short sequence", 26, SOFT).next_to(tools, DOWN, buff=0.45))
            demo = fixed(word_strip(RY1_WORDS[2], cell=0.17).move_to(DOWN * 0.3))
            self.play(FadeIn(step3), FadeIn(tools, scale=0.9), run_time=b.fit(0.25))
            self.play(FadeIn(srch), LaggedStartMap(FadeIn, demo, lag_ratio=0.08), run_time=b.fit(0.4))

        # 6 - approximating Ry(1)
        with self.beat() as b:
            self.play(FadeOut(VGroup(step3, tools, srch, demo)), run_time=0.5)
            ttl = fixed(Tex(r"\text{target: } R_y(1\,\text{rad})", font_size=32).move_to(UP * 3.0))
            ghost = frame_from_matrix(bloch, so3(su2_rot([0, 1, 0], 1.0)), width=0.07, opacity=0.3)
            cur = frame_from_matrix(bloch, np.eye(3), width=0.035)
            self.play(FadeIn(ttl), FadeIn(bloch.body), FadeIn(bloch.labels), FadeIn(ghost), FadeIn(cur), run_time=0.8)
            lab = None
            for w in (RY1_WORDS[0], RY1_WORDS[2], RY1_WORDS[4]):
                V = word_matrix(w)
                new = frame_from_matrix(bloch, so3(V), width=0.035)
                e = dist(su2_rot([0, 1, 0], 1.0), V)
                nl = fixed(Tex(rf"{len(w)} \text{{ gates}}:\ \ E = {e:.3f}", font_size=34).set_color(ACCENT).move_to(DOWN * 1.2))
                anims = [Transform(cur, new), ReplacementTransform(lab, nl) if lab is not None else FadeIn(nl)]
                self.play(*anims, run_time=b.fit(0.25, 0.8))
                lab = nl

        # 7 - toolbox approximates anything
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, ghost, cur)), FadeOut(VGroup(ttl, lab)), run_time=0.6)
            tools = VGroup(gate_box("H", size=0.7, font_size=34), gate_box("T", size=0.7, font_size=34),
                           cnot_icon().scale(0.9)).arrange(RIGHT, buff=0.45)
            box = fixed(VGroup(panel(tools, buff=0.3, color=ACCENT), tools).move_to(UP * 1.5))
            approx = fixed(txt(r"$\approx$ any quantum computation", 30, ACCENT).next_to(box, DOWN, buff=0.45))
            self.play(FadeIn(box, scale=0.9), run_time=0.7)
            self.play(Write(approx), run_time=b.fit(0.4))

        # 8 - universal != efficient
        with self.beat() as b:
            self.play(FadeOut(VGroup(box, approx)), run_time=0.5)
            ne = fixed(txt(r"universal $\neq$ efficient", 38, RED_B).move_to(UP * 2.9))
            base = Line(LEFT * 1.9, RIGHT * 1.9).set_stroke(GREY_B, 2).move_to(DOWN * 0.9)
            bars = VGroup()
            for n in range(1, 11):
                h = 0.22 * np.log10(2 ** (n - 1) * (2 ** n - 1)) + 0.08
                bars.add(Rectangle(width=0.26, height=h).set_stroke(width=0).set_fill(ACCENT, 0.85)
                         .move_to(base.get_left() + RIGHT * (0.2 + 0.38 * (n - 1)) + UP * h / 2))
            blab = txt(r"gates needed vs.\ qubits (log scale)", 20, SOFT).next_to(base, DOWN, buff=0.15)
            chart = fixed(VGroup(base, bars, blab))
            self.play(Write(ne), run_time=0.8)
            self.play(ShowCreation(base), LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.15), FadeIn(blab),
                      run_time=b.fit(0.5))

        # 9 - call to action
        with self.beat() as b:
            self.play(FadeOut(VGroup(ne, chart)), run_time=0.5)
            parts = [txt(r"Full explanation", 34),
                     txt(r"\textbf{YouTube $\cdot$ Qubit Ink}", 40, ACCENT),
                     txt(r"Video 9: Universal Quantum Gates", 26, SOFT),
                     Text("@qubitink", font="DejaVu Sans Mono", font_size=28)]
            cta = VGroup(*parts).arrange(DOWN, buff=0.35)
            if os.path.exists(LOGO_FILE):
                big_logo = ImageMobject(LOGO_FILE, height=1.5)
                Group(big_logo, cta).arrange(DOWN, buff=0.5).move_to(UP * 0.7)
                big_logo.fix_in_frame()
                self.play(FadeIn(big_logo, scale=0.85), run_time=0.7)
            else:
                cta.move_to(UP * 0.7)
            fixed(cta)
            self.play(LaggedStartMap(FadeIn, cta, shift=0.15 * UP, lag_ratio=0.35), run_time=b.fit(0.5))
        self.wait(3.0)
