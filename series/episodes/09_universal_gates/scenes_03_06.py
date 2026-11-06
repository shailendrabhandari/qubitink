"""Video 9 - Part 3 (entangling gate), Part 4 (finite toolbox), Part 5 (efficiency), Part 6 (closing).

Render with:  bash make.sh 09 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),                       # this episode
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]  # series/ (qilib)

import numpy as np

from qilib.style import *
from qilib.narrated import NarratedScene
from scenes_01_02 import fixed, cnot_icon, star, CAM

# ---------------------------------------------------------------- maths helpers
_I2 = np.eye(2, dtype=complex)
_X = np.array([[0, 1], [1, 0]], complex)
_Y = np.array([[0, -1j], [1j, 0]])
_Z = np.diag([1, -1]).astype(complex)
_H = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
_T = np.diag([1, np.exp(1j * np.pi / 4)])


def su2_rot(axis, a):
    n = np.asarray(axis, float); n = n / np.linalg.norm(n)
    return np.cos(a / 2) * _I2 - 1j * np.sin(a / 2) * (n[0] * _X + n[1] * _Y + n[2] * _Z)


def word_matrix(word):
    U = _I2
    for g in word:
        U = {"H": _H, "T": _T}[g] @ U
    return U


def so3(U):
    """Bloch-sphere rotation (3x3) of a single-qubit unitary."""
    s = (_X, _Y, _Z)
    return np.array([[0.5 * np.real(np.trace(s[i] @ U @ s[j] @ U.conj().T)) for j in range(3)] for i in range(3)])


def dist(U, V):
    l = np.angle(np.linalg.eigvals(U.conj().T @ V))
    return 2 * np.sin(abs(np.angle(np.exp(1j * (l[0] - l[1])))) / 4)


C8, S8 = np.cos(PI / 8), np.sin(PI / 8)
N_HAT = np.array([C8, S8, C8]) / np.linalg.norm([C8, S8, C8])
M_HAT = np.array([C8, -S8, C8]) / np.linalg.norm([C8, -S8, C8])
THETA = 2 * np.arccos(C8 ** 2)

RY1_WORDS = ["TTTTH", "TTHTHTTH", "THTHTTTHTHTHTHTHTHT",
             "THTHTHTHTHTHTTHTHTHTTHTHTHTTTHTT", "THTHTHTHTTTHTHTHTHTTTHTHTHTHTHTTHTHTTH"]


def frame_from_matrix(bloch, Rm, width=0.05, opacity=1.0):
    g = Group(*[arrow3d(bloch.c, bloch.c + bloch.r * Rm[:, i], col, width=width)
                for i, col in enumerate((X_COL, Y_COL, Z_COL))])
    if opacity < 1:
        g.set_opacity(opacity)
    return g


def word_strip(word, cell=0.2):
    g = VGroup()
    for k, ch in enumerate(word):
        sq = Square(cell).set_stroke(width=0).set_fill(BLUE_C if ch == "H" else TEAL_C, 0.9)
        lab = Tex(ch, font_size=14).set_color(BLACK).move_to(sq)
        g.add(VGroup(sq, lab).move_to(RIGHT * k * cell * 1.08))
    return g


def mag_grid(M, cell=0.62, color=None):
    color = color or ACCENT2
    d = M.shape[0]
    cells = VGroup()
    for i in range(d):
        for j in range(d):
            sq = Square(cell * 0.9).set_stroke(width=0).set_fill(color, 0.08 + 0.92 * min(1.0, abs(M[i, j])))
            sq.move_to([(j - (d - 1) / 2) * cell, ((d - 1) / 2 - i) * cell, 0])
            cells.add(sq)
    return cells


def elimination(Q):
    d = Q.shape[0]; U = Q.copy(); states, pairs = [U.copy()], []
    for col in range(d - 1):
        for row in range(col + 1, d):
            if abs(U[row, col]) < 1e-12:
                continue
            x, y = U[col, col], U[row, col]; r = np.hypot(abs(x), abs(y))
            V = np.eye(d, dtype=complex)
            V[col, col], V[col, row], V[row, col], V[row, row] = x.conj() / r, y.conj() / r, y / r, -x / r
            U = V @ U; states.append(U.copy()); pairs.append((col, row))
    return states, pairs


# =========================================================================== Part 3
class V9_03_Entangling(NarratedScene):
    AUDIO_KEY = "part3"

    def construct(self):
        add_logo(self)

        # 0 - two qubits, local gates
        with self.beat() as b:
            head = caption(r"Two qubits, local gates only", 32).to_corner(UL, buff=0.4)
            loc = build_circuit(2, [[("g", 0, "U_1"), ("g", 1, "U_2")]], gap=1.2, pad=1.1,
                                labels=[r"|a\rangle", r"|b\rangle"], font_size=40).scale(1.2).shift(1.2 * UP)
            q = txt(r"Is that enough?", 44, ACCENT).next_to(loc, DOWN, buff=0.7)
            self.play(FadeIn(head), ShowCreation(loc[0]), FadeIn(loc[2]), run_time=1.0)
            self.play(LaggedStartMap(FadeIn, loc[1], shift=0.2 * DOWN), run_time=1.0)
            self.play(Write(q), run_time=b.fit(0.3))

        # 1 - product in, product out
        with self.beat() as b:
            prod = Tex(r"(U_1 \otimes U_2)\,|a\rangle|b\rangle = \big(U_1|a\rangle\big)\big(U_2|b\rangle\big)", font_size=46)
            prod.next_to(loc, DOWN, buff=0.7)
            self.play(ReplacementTransform(q, prod), run_time=b.fit(0.3))
            nob = Tex(r"|00\rangle \;\nrightarrow\; \tfrac{1}{\sqrt{2}}\big(|00\rangle + |11\rangle\big)", font_size=46).set_color(RED_B)
            nob.next_to(prod, DOWN, buff=0.5)
            self.play(Write(nob), run_time=b.fit(0.3))

        # 2 - parameter count
        with self.beat() as b:
            self.play(FadeOut(VGroup(loc, prod, nob)), run_time=0.6)
            rows = VGroup(
                Tex(r"\text{general } n\text{-qubit } U:\quad 4^n - 1 \ \text{real parameters}", font_size=46),
                Tex(r"\text{local gates only}:\quad 3n", font_size=46).set_color(SOFT),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).to_edge(UP, buff=1.2)
            self.play(Write(rows[0]), run_time=b.fit(0.4))
            self.play(Write(rows[1]), run_time=b.fit(0.25))

        # 3 - 15 vs 6, then n = 10
        with self.beat() as b:
            base = Line(LEFT * 2.2, RIGHT * 2.2).set_stroke(GREY_B, 2).move_to(DOWN * 2.6 + LEFT * 2.5)
            k = 0.2
            bg = Rectangle(width=1.1, height=15 * k).set_stroke(width=0).set_fill(ACCENT2, 0.85)
            bl = Rectangle(width=1.1, height=6 * k).set_stroke(width=0).set_fill(GREY_B, 0.85)
            bg.next_to(base, UP, buff=0).shift(LEFT * 0.8)
            bl.next_to(base, UP, buff=0).shift(RIGHT * 0.8)
            vg = Tex("15", font_size=40).next_to(bg, UP, buff=0.1)
            vl = Tex("6", font_size=40).next_to(bl, UP, buff=0.1)
            ng = caption(r"general", 26).next_to(bg, DOWN, buff=0.2)
            nl = caption(r"local", 26).next_to(bl, DOWN, buff=0.2)
            n2 = Tex(r"n = 2", font_size=40).next_to(base, UP, buff=3.6)
            self.play(ShowCreation(base), FadeIn(n2), GrowFromEdge(bg, DOWN), GrowFromEdge(bl, DOWN), run_time=1.0)
            self.play(FadeIn(VGroup(vg, vl, ng, nl)), run_time=0.6)
            n10 = Tex(r"n = 10:\quad 1{,}048{,}575 \;\;\text{vs}\;\; 30", font_size=50).move_to(RIGHT * 3.3 + DOWN * 1.2)
            self.play(Write(n10), run_time=b.fit(0.35))

        # 4 - add CNOT: Bell state
        with self.beat() as b:
            self.play(FadeOut(VGroup(rows, base, bg, bl, vg, vl, ng, nl, n2, n10, head)), run_time=0.6)
            bell = build_circuit(2, [("g", 0, "H"), ("cx", 0, 1)], step=1.5, gap=1.1,
                                 labels=[r"|0\rangle", r"|0\rangle"], font_size=40)
            out = Tex(r"\tfrac{1}{\sqrt{2}}\big(|00\rangle + |11\rangle\big)", font_size=48)
            row = VGroup(bell, out).arrange(RIGHT, buff=0.6).scale(1.15).shift(UP * 0.4)
            tag = txt(r"one entangling gate", 36, ACCENT).next_to(row, UP, buff=0.6)
            self.play(ShowCreation(bell[0]), FadeIn(bell[2]), FadeIn(bell[1][0]), run_time=1.0)
            self.play(FadeIn(bell[1][1], scale=1.3), FadeIn(tag), run_time=1.0)
            self.play(Write(out), run_time=b.fit(0.3))

        # 5 - the theorem
        with self.beat() as b:
            self.play(FadeOut(VGroup(bell, out, tag)), run_time=0.6)
            stmt = txt(r"single-qubit gates $+$ CNOT \ are universal \ (\textbf{exactly})", 50)
            card = VGroup(panel(stmt, buff=0.4, color=ACCENT2), stmt).shift(UP * 1.6)
            moves = VGroup(
                txt(r"Move 1: two-level unitaries", 36, ACCENT2),
                txt(r"Move 2: Gray-code circuits", 36, ACCENT2),
            ).arrange(RIGHT, buff=1.2).next_to(card, DOWN, buff=0.8)
            self.play(FadeIn(card, shift=0.2 * UP), run_time=b.fit(0.3))
            self.play(LaggedStartMap(FadeIn, moves, shift=0.2 * UP, lag_ratio=0.5), run_time=b.fit(0.3))

        # 6 - two-level unitary
        with self.beat() as b:
            self.play(FadeOut(VGroup(card, moves[1])), moves[0].animate.to_corner(UL, buff=0.4), run_time=0.8)
            tl = Tex(r"\begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & \alpha & 0 & \gamma \\ 0 & 0 & 1 & 0 \\ 0 & \beta & 0 & \delta \end{pmatrix}",
                     font_size=56, t2c={r"\alpha": ACCENT, r"\beta": ACCENT, r"\gamma": ACCENT, r"\delta": ACCENT})
            basis = VGroup(*[Tex(s, font_size=34).set_color(SOFT) for s in
                             (r"|00\rangle", r"|01\rangle", r"|10\rangle", r"|11\rangle")])
            tl.shift(LEFT * 1.5)
            for k, lab in enumerate(basis):
                lab.move_to(tl.get_left() + LEFT * 0.7 + UP * (1.5 - k) * tl.get_height() / 4.3)
            note = VGroup(txt(r"mixes only $|01\rangle$ and $|11\rangle$", 36),
                          txt(r"every other basis state untouched", 32, SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
            note.next_to(tl, RIGHT, buff=1.0)
            self.play(Write(tl), FadeIn(basis), run_time=b.fit(0.45))
            self.play(FadeIn(note, shift=0.2 * LEFT), run_time=1.0)

        # 7 - elimination to the identity
        with self.beat() as b:
            self.play(FadeOut(VGroup(tl, basis, note)), run_time=0.6)
            rng = np.random.default_rng(4)
            Q, _ = np.linalg.qr(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))
            states, pairs = elimination(Q)
            grid = mag_grid(states[0], 0.75).shift(LEFT * 2.6 + DOWN * 0.2)
            bound = Tex(r"U = V_1 V_2 \cdots V_k,\qquad k \le \frac{d(d-1)}{2}", font_size=46).move_to(RIGHT * 3.1 + UP * 1.0)
            dd = Tex(r"n \text{ qubits}: \ d = 2^n", font_size=42).next_to(bound, DOWN, buff=0.45)
            counter = Integer(0, font_size=48).set_color(ACCENT)
            clab = VGroup(Tex(r"\text{two-level steps} =", font_size=42), counter).arrange(RIGHT, buff=0.2)
            clab.next_to(grid, DOWN, buff=0.45)
            self.play(FadeIn(grid, lag_ratio=0.05), FadeIn(clab), run_time=1.0)
            step_t = max(0.55, (b.duration - 4.5) / max(1, len(pairs)))
            for k, (col, row) in enumerate(pairs, start=1):
                hl = VGroup(*[SurroundingRectangle(VGroup(*grid[r * 4:(r + 1) * 4]), buff=0.02).set_stroke(ACCENT, 2)
                              for r in (col, row)])
                new = mag_grid(states[k], 0.75).move_to(grid)
                self.play(FadeIn(hl), run_time=step_t * 0.3)
                self.play(*[c.animate.set_fill(opacity=float(n.get_fill_opacity())) for c, n in zip(grid, new)],
                          counter.animate.set_value(k), run_time=step_t * 0.5)
                self.play(FadeOut(hl), run_time=step_t * 0.2)
            self.play(Write(bound), run_time=1.0)
            self.play(FadeIn(dd), run_time=0.6)

        # 8 - Gray code definition
        with self.beat() as b:
            self.play(FadeOut(VGroup(grid, clab, bound, dd, moves[0])), run_time=0.6)
            m2 = txt(r"Move 2: Gray-code circuits", 36, ACCENT2).to_corner(UL, buff=0.4)
            gdef = txt(r"Gray code: a path between bit strings that flips \emph{one bit} at a time", 38)
            gdef.to_edge(UP, buff=1.2)
            self.play(FadeIn(m2), Write(gdef), run_time=b.fit(0.5))

        # 9 - the example 000 -> 111
        with self.beat() as b:
            codes = ["000", "001", "011", "111"]
            flips = [None, 2, 1, 0]
            table = VGroup()
            for code, f in zip(codes, flips):
                row = VGroup(*[Tex(ch, font_size=48) for ch in code]).arrange(RIGHT, buff=0.35)
                if f is not None:
                    row[f].set_color(ACCENT)
                table.add(row)
            table.arrange(DOWN, buff=0.4)
            hdr = VGroup(*[Tex(ch, font_size=36).set_color(SOFT) for ch in "ABC"]).arrange(RIGHT, buff=0.42)
            hdr.next_to(table, UP, buff=0.3)
            tgroup = VGroup(hdr, table).move_to(LEFT * 4.8 + DOWN * 0.6)
            arrows = VGroup()
            self.play(FadeIn(hdr), FadeIn(table[0]), run_time=0.6)
            for i in range(1, 4):
                self.play(FadeIn(table[i], shift=0.15 * DOWN), run_time=b.fit(0.2, 0.5))

        # 10 - the circuit: two controlled flips
        with self.beat() as b:
            ops = [("x", {0: 0, 1: 0}, 2), ("x", {0: 0, 2: 1}, 1), ("cu", {1: 1, 2: 1}, 0, r"\tilde U"),
                   ("x", {0: 0, 2: 1}, 1), ("x", {0: 0, 1: 0}, 2)]
            circ = build_circuit(3, ops, step=1.15, gap=1.0, labels=["A", "B", "C"], font_size=36)
            circ.move_to(RIGHT * 1.9 + DOWN * 0.5)
            self.play(ShowCreation(circ[0]), FadeIn(circ[2]), run_time=0.8)
            self.play(FadeIn(circ[1][0]), Indicate(table[1]), run_time=b.fit(0.25))
            self.play(FadeIn(circ[1][1]), Indicate(table[2]), run_time=b.fit(0.25))
            note = txt(r"$|000\rangle$ now sits where $|011\rangle$ was", 32, SOFT).next_to(circ, UP, buff=0.5)
            self.play(FadeIn(note), run_time=0.8)

        # 11 - controlled block, then undo
        with self.beat() as b:
            box = SurroundingRectangle(circ[1][2], buff=0.12).set_stroke(ACCENT, 3)
            note2 = txt(r"$\tilde U$ on A, controlled on $BC = 11$", 32, ACCENT).move_to(note)
            self.play(FadeIn(circ[1][2]), ShowCreation(box), ReplacementTransform(note, note2), run_time=b.fit(0.35))
            self.play(FadeIn(circ[1][3]), FadeIn(circ[1][4]), FadeOut(box), run_time=b.fit(0.3))
            ref = caption(r"N\&C Fig.\ 4.16", 26).next_to(circ, DOWN, buff=0.35)
            self.play(FadeIn(ref), run_time=0.5)

        # 12 - multi-controlled gates reduce further
        with self.beat() as b:
            red = txt(r"multi-controlled gates $\;\to\;$ CNOTs $+$ single-qubit gates \ \textnormal{\small(N\&C \S 4.3)}", 34)
            red.to_edge(DOWN, buff=0.6)
            self.play(Write(red), run_time=b.fit(0.5))

        # 13 - the cost
        with self.beat() as b:
            self.play(FadeOut(VGroup(m2, gdef, tgroup, arrows, circ, note2, ref, red)), run_time=0.7)
            res = Tex(r"\text{any } n\text{-qubit } U \;=\; \text{single-qubit} + \mathrm{CNOT}", font_size=50)
            cost = Tex(r"O\!\left(n^2\, 4^n\right) \text{ gates}", font_size=64).set_color(ACCENT)
            VGroup(res, cost).arrange(DOWN, buff=0.6)
            cbox = SurroundingRectangle(cost, buff=0.25).set_stroke(ACCENT, 3)
            self.play(Write(res), run_time=b.fit(0.3))
            self.play(Write(cost), ShowCreation(cbox), run_time=b.fit(0.3))
            remember = caption(r"remember this number", 30).next_to(cbox, DOWN, buff=0.3)
            self.play(FadeIn(remember), run_time=0.6)
        self.wait(0.6)
        self.play(FadeOut(VGroup(res, cost, cbox, remember)), run_time=0.8)


# =========================================================================== Part 4
class V9_04_Toolbox(NarratedScene):
    AUDIO_KEY = "part4"

    def construct(self):
        frame = self.frame
        frame.reorient(*CAM)
        add_logo(self)
        R = frame.get_orientation().as_matrix()
        bloch = Bloch(frame, center=-3.4 * R[:, 0] - 0.2 * R[:, 1], r=2.1)
        c = bloch.c
        RX = 3.6

        # 0 - continuous angles vs discrete error correction
        with self.beat() as b:
            cont = fixed(Tex(r"R_z(\theta),\quad \theta \in \mathbb{R}", font_size=56)).shift(UP * 1.0)
            cross = fixed(Cross(cont).set_stroke(RED_B, 6))
            why = fixed(VGroup(txt(r"no device implements a continuum perfectly", 34, SOFT),
                               txt(r"error correction works with a \textbf{discrete} gate set", 34, SOFT))
                        .arrange(DOWN, buff=0.2).next_to(cont, DOWN, buff=0.7))
            self.play(Write(cont), run_time=b.fit(0.3))
            self.play(ShowCreation(cross), FadeIn(why, lag_ratio=0.4), run_time=b.fit(0.35))

        # 1 - the toolbox
        with self.beat() as b:
            self.play(FadeOut(VGroup(cont, cross, why)), run_time=0.6)
            tools = VGroup(gate_box("H", size=1.0, font_size=48), gate_box("T", size=1.0, font_size=48),
                           cnot_icon().scale(1.4)).arrange(RIGHT, buff=0.9)
            tbox = fixed(VGroup(panel(tools, buff=0.45, color=ACCENT), tools)).shift(UP * 0.6)
            sline = fixed(Tex(r"S = T^2 \quad (\text{nothing new for universality})", font_size=40).set_color(SOFT))
            sline.next_to(tbox, DOWN, buff=0.6)
            self.play(FadeIn(tbox, scale=0.9), run_time=b.fit(0.35))
            self.play(Write(sline), run_time=b.fit(0.3))

        # 2 - T and HTH as rotations
        with self.beat() as b:
            self.play(FadeOut(VGroup(tbox, sline)), run_time=0.6)
            self.play(FadeIn(bloch.body), FadeIn(bloch.labels), run_time=1.0)
            ringz = bloch.ring(OUT, Z_COL)
            ringx = bloch.ring(RIGHT, X_COL)
            l1 = Tex(r"T = e^{i\pi/8} R_z(\pi/4)", font_size=44).set_color(Z_COL)
            l2 = Tex(r"HTH = e^{i\pi/8} R_x(\pi/4)", font_size=44).set_color(X_COL)
            ls = fixed(VGroup(l1, l2).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(RX * RIGHT + 1.6 * UP))
            self.play(ShowCreation(ringz), Write(l1), run_time=b.fit(0.35))
            self.play(ShowCreation(ringx), Write(l2), run_time=b.fit(0.35))

        # 3 - compose: tilted axis n
        with self.beat() as b:
            comb = fixed(Tex(r"T\,(HTH) = R_{\hat n}(\theta)", font_size=48).set_color(ACCENT).next_to(ls, DOWN, buff=0.5))
            ax_n = Line3D(c - 1.3 * bloch.r * N_HAT, c + 1.3 * bloch.r * N_HAT, width=0.045).set_color(ACCENT)
            ln = bloch.label(r"\hat n", 1.45 * bloch.r * N_HAT, color=ACCENT)
            ring_n = bloch.ring(N_HAT, ACCENT)
            self.play(Write(comb), run_time=b.fit(0.3))
            self.play(ringz.animate.set_stroke(opacity=0.2), ringx.animate.set_stroke(opacity=0.2),
                      FadeIn(ax_n), FadeIn(ln), ShowCreation(ring_n), run_time=b.fit(0.35))

        # 4 - the angle
        with self.beat() as b:
            ang = fixed(VGroup(
                Tex(r"\cos\tfrac{\theta}{2} = \cos^2\tfrac{\pi}{8}", font_size=46),
                Tex(r"\theta \approx 1.096 \text{ rad} \approx 62.8^\circ", font_size=46),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).next_to(comb, DOWN, buff=0.55))
            self.play(Write(ang[0]), run_time=b.fit(0.35))
            self.play(Write(ang[1]), run_time=b.fit(0.3))

        # 5 - irrational
        with self.beat() as b:
            irr = fixed(Tex(r"\theta / 2\pi \notin \mathbb{Q}", font_size=56).set_color(ACCENT).next_to(ang, DOWN, buff=0.55))
            ib = fixed(SurroundingRectangle(irr, buff=0.18).set_stroke(ACCENT, 2.5))
            self.play(Write(irr), ShowCreation(ib), run_time=b.fit(0.3))
            psi = bloch.vec(np.array([0.2, -0.9, 0.38]) / np.linalg.norm([0.2, -0.9, 0.38]), color=WHITE, width=0.05)
            self.play(FadeIn(psi), run_time=0.5)
            self.play(Rotate(psi, 3 * THETA, axis=N_HAT, about_point=c), run_time=b.fit(0.35, 1.2))

        # 6 - the angle circle
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, ringz, ringx, ax_n, ln, ring_n, psi)),
                      FadeOut(VGroup(ls, comb, ang, irr, ib)), run_time=0.8)
            O = LEFT * 2.6 + DOWN * 0.3
            Rr = 2.5
            circle = fixed(Circle(radius=Rr).move_to(O).set_stroke(GREY_B, 2))
            zero = fixed(Line(O, O + Rr * RIGHT).set_stroke(GREY_D, 1.5))
            pts = [O + Rr * np.array([np.cos(k * THETA), np.sin(k * THETA), 0]) for k in range(1, 401)]
            dots = VGroup(*[Dot(p, radius=0.06).set_fill(ACCENT, 1) for p in pts[:12]])
            fixed(dots)
            labs = VGroup()
            for k in range(3):
                d = np.array([np.cos((k + 1) * THETA), np.sin((k + 1) * THETA), 0])
                labs.add(Tex(rf"{np.degrees((k + 1) * THETA) % 360:.1f}^\circ", font_size=30).move_to(pts[k] + 0.55 * d))
            fixed(labs)
            angle_txt = fixed(Tex(r"k\theta \bmod 2\pi", font_size=44).move_to(RIGHT * 3.6 + UP * 2.2))
            self.play(ShowCreation(circle), FadeIn(zero), Write(angle_txt), run_time=0.8)
            for k in range(3):
                self.play(FadeIn(dots[k], scale=2), FadeIn(labs[k]), run_time=b.fit(0.15, 0.5))
            self.play(LaggedStartMap(FadeIn, dots[3:], scale=2, lag_ratio=0.3), run_time=b.fit(0.25, 0.8))

        # 7 - pigeonhole: they fill the circle
        with self.beat() as b:
            many = fixed(VGroup(*[Dot(p, radius=0.035).set_fill(ACCENT, 0.8) for p in pts[12:]]))
            ph = fixed(txt(r"pigeonhole: the points get arbitrarily dense", 34, SOFT).move_to(RIGHT * 3.6 + UP * 1.3))
            self.play(FadeOut(labs), LaggedStartMap(FadeIn, many, lag_ratio=0.01), run_time=b.fit(0.6))
            self.play(FadeIn(ph), run_time=0.6)

        # 8 - demo 1: quarter turn
        with self.beat() as b:
            tgt = fixed(star(0.16).set_fill(RED_B, 1).set_stroke(width=0).move_to(O + Rr * UP))
            tlab = fixed(Tex(r"\text{target: } 90^\circ", font_size=34).set_color(RED_B).next_to(tgt, UP, buff=0.15))
            tbl = fixed(Tex(r"\begin{array}{rrl} \text{blocks} & \text{gates} & \ \ E \\ \hline "
                            r"1 & 4 & 0.237 \\ 13 & 52 & 0.056 \\ 225 & 900 & 0.0011 \end{array}", font_size=40))
            tbl.move_to(RIGHT * 3.6 + DOWN * 0.8)
            self.play(FadeIn(tgt, scale=2), FadeIn(tlab), FadeOut(ph), run_time=0.8)
            hl1 = fixed(Circle(radius=0.16).set_stroke(WHITE, 3).move_to(pts[0]))
            hl13 = fixed(Circle(radius=0.16).set_stroke(WHITE, 3).move_to(pts[12]))
            self.play(ShowCreation(hl1), run_time=0.5)
            self.play(Transform(hl1, hl13), run_time=0.8)
            self.play(FadeIn(tbl, shift=0.2 * UP), run_time=b.fit(0.25))

        # 9 - slow convergence
        with self.beat() as b:
            hl225 = fixed(Circle(radius=0.12).set_stroke(WHITE, 3).move_to(pts[224]))
            self.play(Transform(hl1, hl225), run_time=0.8)
            slow = fixed(Tex(r"\text{gates} \sim 1/E", font_size=44).set_color(ACCENT).next_to(tbl, DOWN, buff=0.45))
            self.play(Write(slow), run_time=b.fit(0.3))

        # 10 - second axis by Hadamard conjugation
        with self.beat() as b:
            self.play(FadeOut(VGroup(circle, zero, dots, many, tgt, tlab, tbl, hl1, slow, angle_txt)), run_time=0.8)
            ax_n = Line3D(c - 1.3 * bloch.r * N_HAT, c + 1.3 * bloch.r * N_HAT, width=0.045).set_color(ACCENT)
            ax_m = Line3D(c - 1.3 * bloch.r * M_HAT, c + 1.3 * bloch.r * M_HAT, width=0.045).set_color(ACCENT2)
            ln = bloch.label(r"\hat n", 1.45 * bloch.r * N_HAT, color=ACCENT)
            lm = bloch.label(r"\hat m", 1.45 * bloch.r * M_HAT, color=ACCENT2)
            conj = fixed(Tex(r"H\,R_{\hat n}(\alpha)\,H = R_{\hat m}(\alpha)", font_size=50,
                             t2c={r"\hat n": ACCENT, r"\hat m": ACCENT2}).move_to(RX * RIGHT + 1.6 * UP))
            self.play(FadeIn(bloch.body), FadeIn(bloch.labels), FadeIn(ax_n), FadeIn(ln), run_time=1.0)
            self.play(Write(conj), run_time=b.fit(0.3))
            self.play(TransformFromCopy(ax_n, ax_m), FadeIn(lm), run_time=b.fit(0.3, 1.0))

        # 11 - any single-qubit gate
        with self.beat() as b:
            anyU = fixed(Tex(r"U \approx R_{\hat n}(\theta)^{n_1}\, H\, R_{\hat n}(\theta)^{n_2}\, H\, R_{\hat n}(\theta)^{n_3}",
                             font_size=42).next_to(conj, DOWN, buff=0.6))
            ok = fixed(txt(r"H and T alone approximate \textbf{every} single-qubit gate", 32, ACCENT).set_max_width(6.6).next_to(anyU, DOWN, buff=0.45))
            self.play(Write(anyU), run_time=b.fit(0.4))
            self.play(FadeIn(ok), run_time=0.8)

        # 12 - search instead of repetition
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, ax_n, ax_m, ln, lm)), FadeOut(VGroup(conj, anyU, ok)), run_time=0.8)
            srch = txt(r"better: search \emph{all} short H, T sequences for the closest one", 40).to_edge(UP, buff=1.0)
            fixed(srch)
            self.play(Write(srch), run_time=b.fit(0.5))

        # 13 - comparison table (quarter turn about n)
        with self.beat() as b:
            cmp = fixed(Tex(
                r"\begin{array}{lrl} & \text{gates} & \ \ E \\ \hline "
                r"\text{repetition} & 52 & 0.056 \\ \text{repetition} & 212 & 0.014 \\ "
                r"\text{best search} & 10 & 0.037 \\ \text{best search} & 35 & 0.018 \end{array}", font_size=46))
            cmp.next_to(srch, DOWN, buff=0.8)
            sub = fixed(caption(r"target: quarter turn about $\hat n$", 30).next_to(cmp, DOWN, buff=0.35))
            self.play(FadeIn(cmp, shift=0.2 * UP), FadeIn(sub), run_time=b.fit(0.4))

        # 14 - new target Ry(1)
        with self.beat() as b:
            self.play(FadeOut(VGroup(srch, cmp, sub)), run_time=0.6)
            target = so3(su2_rot([0, 1, 0], 1.0))
            ghost = frame_from_matrix(bloch, target, width=0.09, opacity=0.3)
            cur = frame_from_matrix(bloch, np.eye(3))
            ttl = fixed(Tex(r"\text{target: } R_y(1 \text{ rad})", font_size=46).move_to(RX * RIGHT + 2.5 * UP))
            gl = fixed(caption(r"faint arrows: target \quad bright arrows: best circuit", 28).next_to(ttl, DOWN, buff=0.25))
            self.play(FadeIn(bloch.body), FadeIn(bloch.labels), FadeIn(ghost), FadeIn(cur), run_time=1.0)
            self.play(Write(ttl), FadeIn(gl), run_time=b.fit(0.35))

        state = {"strip": None, "err": None}

        def show_word(word, rt):
            V = word_matrix(word)
            new = frame_from_matrix(bloch, so3(V))
            strip = word_strip(word)
            strip.set_width(min(6.0, strip.get_width())).move_to(RX * RIGHT + 0.6 * UP)
            fixed(strip)
            lab = fixed(Tex(rf"{len(word)} \text{{ gates}}:\quad E = {dist(su2_rot([0, 1, 0], 1.0), V):.4f}", font_size=44))
            lab.next_to(strip, DOWN, buff=0.45)
            anims = [Transform(cur, new)]
            anims += [ReplacementTransform(state["strip"], strip)] if state["strip"] else [FadeIn(strip)]
            anims += [ReplacementTransform(state["err"], lab)] if state["err"] else [FadeIn(lab)]
            self.play(*anims, run_time=rt)
            state["strip"], state["err"] = strip, lab

        # 15 - 5, 8, 19 gates
        with self.beat() as b:
            for w in RY1_WORDS[:3]:
                show_word(w, b.fit(0.28, 0.9))

        # 16 - 32, 38 gates
        with self.beat() as b:
            for w in RY1_WORDS[3:]:
                show_word(w, b.fit(0.4, 0.9))

        # 17 - half a million operations
        with self.beat() as b:
            many = fixed(Tex(r"490{,}195 \text{ distinct operations with} \le 38 \text{ gates}", font_size=38).set_color(ACCENT).set_max_width(6.6))
            many.next_to(state["err"], DOWN, buff=0.5)
            self.play(Write(many), run_time=b.fit(0.45))

        # 18 - Solovay-Kitaev
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, ghost, cur)),
                      FadeOut(VGroup(ttl, gl, state["strip"], state["err"], many)), run_time=0.8)
            sk_t = fixed(txt(r"\textbf{Solovay--Kitaev theorem}", 44).to_edge(UP, buff=1.0))
            sk = fixed(Tex(r"\text{accuracy } \varepsilon \text{ with } O\!\left(\log^{c}(1/\varepsilon)\right) \text{ gates}, \quad c \approx 2",
                           font_size=48).next_to(sk_t, DOWN, buff=0.6))
            self.play(FadeIn(sk_t), run_time=0.6)
            self.play(Write(sk), run_time=b.fit(0.4))

        # 19 - errors add linearly
        with self.beat() as b:
            ch = fixed(Tex(r"E(U_m \cdots U_1,\; V_m \cdots V_1) \;\le\; \sum_{j=1}^{m} E(U_j, V_j)", font_size=46))
            ch.next_to(sk, DOWN, buff=0.9)
            per = fixed(Tex(r"E(U_j,V_j) \le \varepsilon/m \;\Rightarrow\; \text{circuit within } \varepsilon", font_size=42).set_color(SOFT))
            per.next_to(ch, DOWN, buff=0.4)
            self.play(Write(ch), run_time=b.fit(0.45))
            self.play(FadeIn(per), run_time=0.8)

        # 20 - conclusion
        with self.beat() as b:
            self.play(FadeOut(VGroup(sk_t, sk, ch, per)), run_time=0.6)
            tools = VGroup(gate_box("H", size=1.0, font_size=48), gate_box("T", size=1.0, font_size=48),
                           cnot_icon().scale(1.4)).arrange(RIGHT, buff=0.9)
            fin = fixed(VGroup(panel(tools, buff=0.45, color=ACCENT), tools))
            done = fixed(txt(r"$\approx$ any quantum circuit", 46, ACCENT).next_to(fin, DOWN, buff=0.5))
            self.play(FadeIn(fin, scale=0.9), run_time=0.8)
            self.play(Write(done), run_time=b.fit(0.4))
        self.wait(0.6)
        self.play(FadeOut(VGroup(fin, done)), run_time=0.8)


# =========================================================================== Part 5
class V9_05_Efficiency(NarratedScene):
    AUDIO_KEY = "part5"

    def construct(self):
        add_logo(self)

        # 0 - possible vs how many
        with self.beat() as b:
            l = txt(r"universal: \ every $U$ \textbf{can} be built", 44, ACCENT2)
            r = txt(r"but how many gates?", 44, ACCENT)
            VGroup(l, r).arrange(DOWN, buff=0.6)
            self.play(Write(l), run_time=b.fit(0.4))
            self.play(Write(r), run_time=b.fit(0.3))

        # 1 - our construction's cost
        with self.beat() as b:
            self.play(VGroup(l, r).animate.scale(0.7).to_edge(UP, buff=0.4), run_time=0.7)
            cost = Tex(r"O\!\left(n^2\,4^n\right)", font_size=72).set_color(ACCENT).shift(UP * 0.6)
            n10 = Tex(r"n = 10:\quad \text{up to } 523{,}776 \text{ two-level pieces}", font_size=46).next_to(cost, DOWN, buff=0.6)
            self.play(Write(cost), run_time=b.fit(0.25))
            self.play(Write(n10), run_time=b.fit(0.35))

        # 2 - most unitaries: no
        with self.beat() as b:
            nope = txt(r"Can we do much better? \ For \textbf{most} unitaries: no.", 42).next_to(n10, DOWN, buff=0.7)
            self.play(Write(nope), run_time=b.fit(0.6))

        # 3 - counting argument set-up
        with self.beat() as b:
            self.play(FadeOut(VGroup(l, r, cost, n10, nope)), run_time=0.6)
            head = txt(r"\textbf{Counting argument} \ \textnormal{\small(N\&C \S 4.5.4)}", 42).to_edge(UP, buff=0.6)
            hw = Tex(r"g \text{ gate types, each on} \le f \text{ qubits}", font_size=44).next_to(head, DOWN, buff=0.6)
            self.play(FadeIn(head), run_time=0.5)
            self.play(Write(hw), run_time=b.fit(0.4))

        # 4 - circuits reachable with m gates
        with self.beat() as b:
            place = Tex(r"\text{choices per gate} = O\!\left(n^{f} g\right)", font_size=44).next_to(hw, DOWN, buff=0.5)
            reach = Tex(r"\#\{\text{circuits with } m \text{ gates}\} \le \big[O(n^{f} g)\big]^{m}", font_size=48).set_color(ACCENT2)
            reach.next_to(place, DOWN, buff=0.5)
            self.play(Write(place), run_time=b.fit(0.35))
            self.play(Write(reach), run_time=b.fit(0.35))

        # 5 - state space is a sphere
        with self.beat() as b:
            self.play(FadeOut(VGroup(hw, place)), reach.animate.scale(0.75).next_to(head, DOWN, buff=0.35), run_time=0.7)
            sph = Circle(radius=2.0).set_stroke(Z_COL, 3).move_to(LEFT * 3.3 + DOWN * 0.9)
            sph_lab = Tex(r"\text{states of } n \text{ qubits} = S^{\,2^{n+1}-1}", font_size=42).move_to(RIGHT * 3.0 + UP * 1.3)
            self.play(ShowCreation(sph), Write(sph_lab), run_time=b.fit(0.5))

        # 6 - cover with epsilon patches
        with self.beat() as b:
            patches = VGroup()
            for ring in range(1, 9):
                rad = 0.24 * ring
                cnt = max(1, int(2 * PI * rad / 0.42))
                for k in range(cnt):
                    p = sph.get_center() + rad * np.array([np.cos(TAU * k / cnt), np.sin(TAU * k / cnt), 0])
                    patches.add(Circle(radius=0.21).move_to(p).set_stroke(ACCENT, 1.2, 0.8))
            patches.add(Circle(radius=0.21).move_to(sph.get_center()).set_stroke(ACCENT, 1.2, 0.8))
            pat = Tex(r"\#\{\varepsilon\text{-patches}\} = \Omega\!\left(\varepsilon^{-(2^{n+1}-1)}\right)", font_size=44).set_color(ACCENT)
            pat.next_to(sph_lab, DOWN, buff=0.5)
            self.play(LaggedStartMap(FadeIn, patches, lag_ratio=0.01), run_time=b.fit(0.4))
            self.play(Write(pat), run_time=b.fit(0.3))

        # 7 - the bound
        with self.beat() as b:
            bound = Tex(r"m = \Omega\!\left(\frac{2^{n}\,\log(1/\varepsilon)}{\log n}\right)", font_size=56).set_color(RED_B)
            bound.next_to(pat, DOWN, buff=0.55)
            bb = SurroundingRectangle(bound, buff=0.2).set_stroke(RED_B, 3)
            self.play(Write(bound), run_time=b.fit(0.4))
            self.play(ShowCreation(bb), run_time=0.6)

        # 8 - most are like this
        with self.beat() as b:
            most = txt(r"exponential in $n$ \ --- \ for \textbf{most} states and unitaries", 32, SOFT).set_max_width(6.8).next_to(bb, DOWN, buff=0.35)
            self.play(FadeIn(most), run_time=b.fit(0.4))

        # 9 - growth bars + optimality
        with self.beat() as b:
            self.play(FadeOut(VGroup(sph, patches, sph_lab, pat, reach, head, most)), VGroup(bound, bb).animate.scale(0.7).to_corner(UR, buff=0.5),
                      run_time=0.8)
            base = Line(LEFT * 5.8, RIGHT * 1.5).set_stroke(GREY_B, 2).shift(DOWN * 2.8)
            bars, labs = VGroup(), VGroup()
            for n in range(1, 11):
                val = 2 ** (n - 1) * (2 ** n - 1)
                h = 0.4 * np.log10(val) + 0.15
                bar = Rectangle(width=0.5, height=h).set_stroke(width=0).set_fill(ACCENT, 0.85)
                bar.next_to(base.get_left() + RIGHT * (0.35 + 0.7 * (n - 1)), UP, buff=0).align_to(base, DOWN)
                bars.add(bar)
                labs.add(Tex(str(n), font_size=28).next_to(bar, DOWN, buff=0.12))
            ylab = caption(r"two-level pieces (log scale)", 26).next_to(bars, UP, buff=0.3).align_to(base, LEFT)
            xlab = caption(r"qubits $n$", 26).next_to(labs, DOWN, buff=0.15)
            self.play(ShowCreation(base), LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.15), FadeIn(labs),
                      FadeIn(ylab), FadeIn(xlab), run_time=b.fit(0.5))
            opt = txt(r"our construction is optimal up to polynomial factors", 32, SOFT).next_to(VGroup(bound, bb), DOWN, buff=0.4).to_edge(RIGHT, buff=0.5)
            self.play(FadeIn(opt), run_time=0.8)

        # 10 - possible, not fast
        with self.beat() as b:
            self.play(FadeOut(VGroup(base, bars, labs, ylab, xlab, bound, bb, opt)), run_time=0.7)
            rng = np.random.default_rng(11)
            ops = []
            for _ in range(22):
                if rng.random() < 0.4:
                    c0, t0 = rng.choice(4, 2, replace=False); ops.append(("cx", int(c0), int(t0)))
                else:
                    ops.append(("g", int(rng.integers(4)), str(rng.choice(["H", "T"]))))
            big = build_circuit(4, ops, step=0.55, gap=0.65, font_size=24).scale(0.9)
            small = build_circuit(4, [("g", 0, "H"), ("cx", 0, 1), ("cx", 1, 2), ("cx", 2, 3)], step=0.8, gap=0.65, font_size=24).scale(0.9)
            big.set_width(8.0); small.set_width(2.8)
            VGroup(big, small).arrange(RIGHT, buff=1.0).move_to(UP * 0.3)
            bl_ = caption(r"generic $U$", 30).next_to(big, DOWN, buff=0.4)
            sl_ = caption(r"structured $U$", 30).next_to(small, DOWN, buff=0.4)
            msg = txt(r"universal $\neq$ efficient", 52, ACCENT).to_edge(UP, buff=0.8)
            self.play(FadeIn(big, lag_ratio=0.05), FadeIn(bl_), run_time=b.fit(0.25))
            self.play(FadeIn(small, lag_ratio=0.1), FadeIn(sl_), run_time=b.fit(0.2))
            self.play(Write(msg), run_time=b.fit(0.2))
        self.wait(0.6)
        self.play(FadeOut(VGroup(big, small, bl_, sl_, msg)), run_time=0.8)


# =========================================================================== Part 6
class V9_06_Closing(NarratedScene):
    AUDIO_KEY = "part6"

    def construct(self):
        add_logo(self)
        rungs = VGroup(
            Tex(r"U", font_size=56),
            txt(r"two-level pieces", 38),
            txt(r"CNOT $+$ single-qubit gates", 38),
            txt(r"H, T, CNOT \ ($\approx\varepsilon$)", 38, ACCENT),
        ).arrange(DOWN, buff=0.75).shift(LEFT * 4.3)
        arrows = VGroup(*[Arrow(rungs[i].get_bottom(), rungs[i + 1].get_top(), buff=0.12, thickness=3).set_color(GREY_B)
                          for i in range(3)])
        tags = VGroup(caption(r"exact (Move 1)", 26), caption(r"exact (Move 2, Gray code)", 26),
                      caption(r"approximate (Solovay--Kitaev)", 26))
        for t, a in zip(tags, arrows):
            t.next_to(a, RIGHT, buff=0.3)

        # 0
        with self.beat() as b:
            self.play(FadeIn(rungs[0]), run_time=0.6)
            self.play(GrowArrow(arrows[0]), FadeIn(rungs[1]), FadeIn(tags[0]), run_time=b.fit(0.4))
        # 1
        with self.beat() as b:
            self.play(GrowArrow(arrows[1]), FadeIn(rungs[2]), FadeIn(tags[1]), run_time=b.fit(0.35))
            self.play(GrowArrow(arrows[2]), FadeIn(rungs[3]), FadeIn(tags[2]), run_time=b.fit(0.35))
        # 2
        with self.beat() as b:
            big = txt(r"H, T and CNOT are enough", 46, ACCENT).move_to(RIGHT * 3.7 + UP * 0.3)
            sub = caption(r"errors add at most linearly", 30).next_to(big, DOWN, buff=0.3)
            self.play(Write(big), run_time=b.fit(0.4))
            self.play(FadeIn(sub), run_time=0.6)
        # 3 - circuit model
        with self.beat() as b:
            self.play(FadeOut(VGroup(rungs, arrows, tags, big, sub)), run_time=0.7)
            items = VGroup(*[txt(s, 36) for s in (
                r"1.\ \ classical resources", r"2.\ \ $n$ qubits, $2^n$-dim state space",
                r"3.\ \ prepare computational basis states", r"4.\ \ a universal gate family",
                r"5.\ \ measure in the computational basis")]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
            card = VGroup(panel(items, buff=0.45), items)
            head = txt(r"\textbf{The quantum circuit model} \ \textnormal{\small(N\&C \S 4.6)}", 40).next_to(card, UP, buff=0.35)
            self.play(FadeIn(head), FadeIn(card[0]), run_time=0.6)
            self.play(LaggedStartMap(FadeIn, items, shift=0.15 * RIGHT, lag_ratio=0.3), run_time=b.fit(0.5))
        # 4 - warning
        with self.beat() as b:
            self.play(FadeOut(VGroup(head, card)), run_time=0.6)
            warn = txt(r"most unitaries: exponentially many gates", 44, RED_B).shift(UP * 0.5)
            use = txt(r"useful ones are \textbf{structured}", 44, ACCENT2).next_to(warn, DOWN, buff=0.5)
            self.play(Write(warn), run_time=b.fit(0.4))
            self.play(Write(use), run_time=b.fit(0.3))
        # 5 - two-qubit QFT
        with self.beat() as b:
            self.play(FadeOut(VGroup(warn, use)), run_time=0.6)
            F = Tex(r"F_4 = \frac{1}{2}\begin{pmatrix} 1 & 1 & 1 & 1 \\ 1 & i & -1 & -i \\ 1 & -1 & 1 & -1 \\ 1 & -i & -1 & i \end{pmatrix}",
                    font_size=48).shift(LEFT * 3.4)
            q = build_circuit(2, [("g", 0, "H"), ("cu", {1: 1}, 0, "S"), ("g", 1, "H"), ("swap", 0, 1)],
                              step=1.25, gap=1.1, font_size=38).shift(RIGHT * 3.3)
            eq = Tex("=", font_size=60).move_to((F.get_right() + q.get_left()) / 2)
            lab = caption(r"two-qubit quantum Fourier transform: 16 entries, 4 gates", 30).to_edge(DOWN, buff=1.0)
            self.play(Write(F), run_time=b.fit(0.3))
            self.play(FadeIn(eq), ShowCreation(q[0]), LaggedStartMap(FadeIn, q[1], lag_ratio=0.4), run_time=b.fit(0.4))
            self.play(FadeIn(lab), run_time=0.6)
        # 6 - Feynman: time evolution
        with self.beat() as b:
            self.play(FadeOut(VGroup(F, q, eq, lab)), run_time=0.6)
            evo = Tex(r"|\psi(t)\rangle = e^{-i\mathcal{H}t}\,|\psi(0)\rangle", font_size=60).shift(UP * 1.3)
            spins = VGroup(*[Arrow(DOWN * 0.45, UP * 0.45, buff=0, thickness=3).set_color(Z_COL).move_to(LEFT * 3.5 + RIGHT * k)
                             for k in range(8)]).shift(DOWN * 1.2)
            self.play(Write(evo), FadeIn(spins), run_time=b.fit(0.4))
            self.play(*[Rotate(s, 0.9 * np.sin(k), about_point=s.get_center()) for k, s in enumerate(spins)], run_time=b.fit(0.3))
        # 7 - next video
        with self.beat() as b:
            nxt = txt(r"Next: \textbf{Quantum Simulation}", 56, ACCENT).next_to(spins, DOWN, buff=0.8)
            self.play(Write(nxt), *[Rotate(s, -0.7 * np.cos(k), about_point=s.get_center()) for k, s in enumerate(spins)],
                      run_time=b.fit(0.5))
        self.wait(1.0)
        self.play(FadeOut(VGroup(evo, spins, nxt)), run_time=1.0)
