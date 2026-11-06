"""Video 9 - Title, Part 1 (universality question), Part 2 (single-qubit, Z-Y decomposition of H).

Render with:  bash make.sh 09 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),                       # this episode
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]  # series/ (qilib)

import numpy as np

from qilib.style import *
from qilib.narrated import NarratedScene

CAM = (120, 72)   # Bloch view: x toward viewer, y right, z up


def fixed(*mobs):
    for m in mobs:
        m.fix_in_frame()
    return mobs[0] if len(mobs) == 1 else mobs


def hex_from_phase(phase, light=0.62, sat=0.75):
    import colorsys
    r, g, b = colorsys.hls_to_rgb((phase / TAU) % 1.0, light, sat)
    return "#%02x%02x%02x" % (int(255 * r), int(255 * g), int(255 * b))


def unitary_grid(d=8, cell=0.42, seed=9):
    """d x d grid of cells: hue = phase of the entry, opacity = magnitude."""
    rng = np.random.default_rng(seed)
    q, _ = np.linalg.qr(rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d)))
    mx = np.abs(q).max()
    cells = VGroup()
    for i in range(d):
        for j in range(d):
            a = q[i, j]
            sq = Square(cell * 0.9).set_stroke(width=0)
            sq.set_fill(hex_from_phase(np.angle(a)), 0.15 + 0.85 * abs(a) / mx)
            sq.move_to([(j - (d - 1) / 2) * cell, ((d - 1) / 2 - i) * cell, 0])
            cells.add(sq)
    h = d * cell
    def bracket(side):
        x = side * (h / 2 + 0.08)
        return VMobject().set_points_as_corners([
            [x - side * 0.15, h / 2, 0], [x, h / 2, 0], [x, -h / 2, 0], [x - side * 0.15, -h / 2, 0]
        ]).set_stroke(WHITE, 2.5)
    return VGroup(cells, VGroup(bracket(-1), bracket(1)))


def star(r=0.13, n=5):
    pts = [r * (1 if k % 2 == 0 else 0.45) * np.array([np.cos(PI / 2 + k * PI / n), np.sin(PI / 2 + k * PI / n), 0])
           for k in range(2 * n)]
    return Polygon(*pts)


def cnot_icon():
    return build_circuit(2, [("cx", 0, 1)], pad=0.45, gap=0.6)


# =========================================================================== Title
class V9_00_Title(Scene):
    def construct(self):
        title = txt(r"Universal Quantum Gates", 80)
        sub = txt(r"Building quantum computation from a small toolbox", 38, SOFT)
        tools = VGroup(gate_box("H", size=0.8), gate_box("T", size=0.8), cnot_icon()).arrange(RIGHT, buff=0.6)
        tag = txt(r"Qubit Ink $\cdot$ Video 9", 28, GREY_C)
        content = VGroup(title, sub, tools).arrange(DOWN, buff=0.45)
        if os.path.exists(LOGO_FILE):
            logo = ImageMobject(LOGO_FILE, height=1.5)
            logo.next_to(content, UP, buff=0.45)
            Group(logo, content).center()
            self.play(FadeIn(logo, scale=0.85), run_time=0.8)
        else:
            logo = None
        tag.to_corner(DL, buff=0.35)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(sub, shift=0.2 * UP), FadeIn(tag), run_time=0.8)
        self.play(LaggedStartMap(FadeIn, tools, shift=0.2 * UP, lag_ratio=0.25), run_time=1.0)
        self.wait(2.2)
        out = [title, sub, tools, tag] + ([logo] if logo else [])
        self.play(*map(FadeOut, out), run_time=0.8)


# =========================================================================== Part 1
class V9_01_Universality(NarratedScene):
    AUDIO_KEY = "part1"

    def construct(self):
        add_logo(self)

        # 0 - recap: Bell circuit
        with self.beat() as b:
            tag = caption(r"Previously: quantum circuits").to_corner(UL, buff=0.4)
            bell = build_circuit(2, [("g", 0, "H"), ("cx", 0, 1)], step=1.5, gap=1.1,
                                 labels=[r"|0\rangle", r"|0\rangle"], font_size=40)
            out = Tex(r"\tfrac{1}{\sqrt{2}}\big(|00\rangle + |11\rangle\big)", font_size=48)
            row = VGroup(bell, out).arrange(RIGHT, buff=0.6).scale(1.15)
            self.play(FadeIn(tag), ShowCreation(bell[0]), FadeIn(bell[2]), run_time=1.0)
            self.play(LaggedStartMap(FadeIn, bell[1], shift=0.2 * DOWN, lag_ratio=0.4), run_time=1.2)
            self.play(Write(out), run_time=b.fit(0.25))

        # 1 - the question
        with self.beat() as b:
            self.play(FadeOut(VGroup(tag, bell, out)), run_time=0.6)
            q = VGroup(
                txt(r"How can a small collection of gates", 52, t2c={"small": ACCENT}),
                txt(r"implement an arbitrary quantum computation?", 52, t2c={"arbitrary": ACCENT2}),
            ).arrange(DOWN, buff=0.35)
            self.play(Write(q[0]), run_time=b.fit(0.3))
            self.play(Write(q[1]), run_time=b.fit(0.3))

        # 2 - a computation is a unitary matrix
        with self.beat() as b:
            self.play(q.animate.scale(0.55).to_edge(UP, buff=0.3).set_opacity(0.55), run_time=0.8)
            grid = unitary_grid(8, 0.42).move_to(RIGHT * 2.6 + DOWN * 0.35)
            lhs = Tex(r"U =", font_size=60).next_to(grid, LEFT, buff=0.35)
            props = VGroup(
                Tex(r"n \text{ qubits}", font_size=42),
                Tex(r"U:\ 2^n \times 2^n \text{ matrix}", font_size=42),
                Tex(r"U^\dagger U = I", font_size=42),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).to_edge(LEFT, buff=0.8).shift(DOWN * 0.35)
            self.play(Write(lhs), ShowCreation(grid[1]),
                      LaggedStartMap(FadeIn, grid[0], lag_ratio=0.015), run_time=1.6)
            self.play(LaggedStartMap(FadeIn, props, shift=0.2 * RIGHT, lag_ratio=0.5), run_time=b.fit(0.4))

        # 3 - 64 complex entries
        with self.beat() as b:
            brace = Brace(grid, DOWN, buff=0.15)
            lab = Tex(r"n = 3:\ \ 8 \times 8 = 64 \text{ complex entries}", font_size=38).next_to(brace, DOWN, buff=0.15)
            self.play(GrowFromCenter(brace), Write(lab), run_time=1.0)
            self.play(LaggedStartMap(Indicate, grid[0], scale_factor=1.2, color=WHITE, lag_ratio=0.01),
                      run_time=b.fit(0.5))

        # 4 - small toolbox, need a guarantee
        with self.beat() as b:
            tools = VGroup(gate_box("H"), gate_box("T"), cnot_icon()).arrange(RIGHT, buff=0.5)
            tbox = VGroup(panel(tools, buff=0.3), tools)
            tlab = caption(r"hardware gates", 28).next_to(tbox, UP, buff=0.15)
            toolbox = VGroup(tbox, tlab).to_corner(DL, buff=0.5)
            self.play(FadeOut(props), FadeIn(toolbox, shift=0.3 * UP), run_time=1.0)
            rng = np.random.default_rng(3)
            ops = []
            for _ in range(9):
                if rng.random() < 0.35:
                    c, t = rng.choice(3, 2, replace=False)
                    ops.append(("cx", int(c), int(t)))
                else:
                    ops.append(("g", int(rng.integers(3)), str(rng.choice(["H", "T"]))))
            circ = build_circuit(3, ops, step=0.82, gap=0.95).move_to(RIGHT * 1.9 + DOWN * 0.35)
            qm = Tex(r"\overset{?}{=}", font_size=60).move_to(lhs)
            self.play(FadeOut(VGroup(brace, lab)), run_time=0.5)
            self.play(ReplacementTransform(grid, circ), Transform(lhs, qm.next_to(circ, LEFT, buff=0.4)),
                      run_time=b.fit(0.35))
            U = Tex(r"U", font_size=60).next_to(lhs, LEFT, buff=0.3)
            self.play(Write(U), run_time=0.6)

        # 5 - definition
        with self.beat() as b:
            self.play(FadeOut(VGroup(circ, lhs, U, toolbox, q)), run_time=0.7)
            d = VGroup(
                txt(r"A gate set is \textbf{universal} if any unitary $U$", 46),
                txt(r"can be approximated to arbitrary accuracy", 46, t2c={"approximated": ACCENT}),
                txt(r"by circuits built only from gates in the set.", 46),
            ).arrange(DOWN, buff=0.3)
            card = panel(d, buff=0.45)
            head = caption(r"Definition", 32).next_to(card, UP, buff=0.2, aligned_edge=LEFT)
            self.play(FadeIn(card), FadeIn(head), run_time=0.6)
            for line in d:
                self.play(Write(line), run_time=b.fit(0.22))

        # 6 - notice "approximated"
        with self.beat() as b:
            word = d[1]["approximated"]
            ul = Underline(word, buff=0.05).set_stroke(ACCENT, 4)
            self.play(ShowCreation(ul), run_time=1.0)
            defn = VGroup(head, card, d, ul)
            self.play(defn.animate.scale(0.62).to_edge(UP, buff=0.25), run_time=b.fit(0.4))

        # 7 - exact construction (continuous gate set)
        with self.beat() as b:
            lx = LEFT * 3.6
            l_title = txt(r"\textbf{Exact}", 42, ACCENT2)
            l_eq = Tex(r"\text{circuit} = U", font_size=44)
            c1 = build_circuit(1, [("g", 0, r"R_z(\theta)"), ("g", 0, r"R_y(\phi)"), ("g", 0, r"R_z(\lambda)")], step=1.55)
            dial = Circle(radius=0.42).set_stroke(GREY_B, 2)
            needle = Line(dial.get_center(), dial.get_center() + 0.42 * RIGHT).set_stroke(ACCENT2, 4)
            dial_lab = Tex(r"\theta \in \mathbb{R}", font_size=36)
            dial_g = VGroup(VGroup(dial, needle), dial_lab).arrange(RIGHT, buff=0.3)
            left = VGroup(l_title, l_eq, c1, dial_g).arrange(DOWN, buff=0.4).move_to(lx + DOWN * 0.9)
            divider = DashedLine(UP * 1.4, DOWN * 3.4).set_stroke(GREY_D, 1.5)
            self.play(FadeIn(l_title), Write(l_eq), ShowCreation(divider), run_time=1.0)
            self.play(FadeIn(c1, lag_ratio=0.2), FadeIn(dial_g), run_time=1.0)
            self.play(Rotate(needle, 2.6, about_point=dial.get_center()), run_time=b.fit(0.3))

        # 8 - approximate construction (finite set)
        with self.beat() as b:
            rx = RIGHT * 3.6
            r_title = txt(r"\textbf{Approximate}", 42, ACCENT)
            r_eq = Tex(r"\big\|\,\text{circuit} - U\,\big\| < \varepsilon", font_size=44)
            blob = Circle(radius=1.15).stretch(1.45, 0).set_stroke(ACCENT2, 1.5, 0.6).set_fill(ACCENT2, 0.12)
            right = VGroup(r_title, r_eq, blob).arrange(DOWN, buff=0.4).move_to(rx + DOWN * 0.9)
            target = star(0.14).set_fill(ACCENT, 1).set_stroke(width=0).move_to(blob.get_center() + 0.35 * RIGHT + 0.15 * UP)
            eps = DashedVMobject(Circle(radius=0.36), num_dashes=24).set_stroke(ACCENT, 2).move_to(target)
            eps_lab = Tex(r"\varepsilon", font_size=32).set_color(ACCENT).next_to(eps, UR, buff=0.0)
            near = Dot(target.get_center() + 0.2 * LEFT + 0.12 * DOWN, radius=0.05)
            self.play(FadeIn(r_title), Write(r_eq), run_time=1.0)
            self.play(FadeIn(blob), GrowFromCenter(target), run_time=0.8)
            self.play(ShowCreation(eps), FadeIn(eps_lab), FadeIn(near, scale=2), run_time=b.fit(0.25))

        # 9 - countable vs continuum
        with self.beat() as b:
            rng = np.random.default_rng(7)
            pts = []
            while len(pts) < 110:
                u = rng.uniform(-1, 1, 2)
                if u @ u < 0.92:
                    pts.append(blob.get_center() + np.array([u[0] * 1.15 * 1.45, u[1] * 1.15, 0]))
            dots = VGroup(*[Dot(p, radius=0.025).set_fill(WHITE, 0.75) for p in pts])
            notes = VGroup(
                txt(r"dots: circuits from a finite set (countable)", 26, SOFT),
                txt(r"shaded region: all unitaries (a continuum)", 26, SOFT),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(blob, DOWN, buff=0.3)
            self.play(LaggedStartMap(FadeIn, dots, lag_ratio=0.03), run_time=b.fit(0.45))
            self.play(FadeIn(notes, lag_ratio=0.3), run_time=1.0)

        # 10 - target U vs implemented V
        with self.beat() as b:
            self.play(*map(FadeOut, [left, divider, r_title, r_eq, blob, target, eps, eps_lab, near, dots, notes, defn]),
                      run_time=0.8)
            o = np.array([-6.0, -2.9, 0])
            ang_u, ang_v, L = 50 * DEG, 60 * DEG, 3.4
            tip_u = o + L * np.array([np.cos(ang_u), np.sin(ang_u), 0])
            tip_v = o + L * np.array([np.cos(ang_v), np.sin(ang_v), 0])
            vu = Arrow(o, tip_u, buff=0, thickness=4).set_color(Z_COL)
            vv = Arrow(o, tip_v, buff=0, thickness=4).set_color(ACCENT)
            lu = Tex(r"U|\psi\rangle", font_size=40).set_color(Z_COL).next_to(tip_u, RIGHT, buff=0.15)
            lv = Tex(r"V|\psi\rangle", font_size=40).set_color(ACCENT).next_to(tip_v, UP, buff=0.15)
            names = VGroup(
                txt(r"$U$: the target", 36, Z_COL),
                txt(r"$V$: what we implement", 36, ACCENT),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_corner(UL, buff=0.6)
            self.play(FadeIn(names, lag_ratio=0.4), run_time=1.0)
            self.play(GrowArrow(vu), FadeIn(lu), run_time=0.8)
            self.play(GrowArrow(vv), FadeIn(lv), run_time=0.8)

        # 11 - error = worst-case distance
        with self.beat() as b:
            diff = Line(tip_u, tip_v).set_stroke(RED_B, 5)
            dlab = Tex(r"\big\|(U - V)|\psi\rangle\big\|", font_size=34).set_color(RED_B)
            dlab.next_to(lu, DOWN, buff=0.25, aligned_edge=LEFT)
            E = Tex(r"E(U,V) \equiv \max_{|\psi\rangle} \big\| (U - V)\,|\psi\rangle \big\|", font_size=46)
            E.move_to(RIGHT * 3.3 + UP * 0.6)
            self.play(ShowCreation(diff), FadeIn(dlab), run_time=1.0)
            self.play(Write(E), run_time=b.fit(0.35))
            box = SurroundingRectangle(E[r"\max_{|\psi\rangle}"], buff=0.08).set_stroke(ACCENT, 2.5)
            self.play(ShowCreation(box), run_time=0.6)

        # 12 - measurement statistics
        with self.beat() as b:
            P = Tex(r"|P_U - P_V| \;\le\; 2\,E(U,V)", font_size=46).next_to(E, DOWN, buff=0.8)
            note = caption(r"for every measurement outcome", 30).next_to(P, DOWN, buff=0.25)
            self.play(Write(P), run_time=b.fit(0.35))
            self.play(FadeIn(note, shift=0.1 * UP), run_time=0.7)

        # 13 - roadmap header
        with self.beat() as b:
            self.play(*map(FadeOut, [names, vu, vv, lu, lv, diff, dlab, E, box, P, note]), run_time=0.7)
            head = txt(r"Three steps \ \textnormal{\small (Nielsen \& Chuang, \S 4.5)}", 46).to_edge(UP, buff=0.7)
            self.play(Write(head), run_time=b.fit(0.5))

        steps = [
            ("1", r"Split \textbf{exactly}", r"U = V_1 V_2 \cdots V_k", r"two-level pieces", ACCENT2),
            ("2", r"Build \textbf{exactly}", r"V_j \leftarrow \text{CNOT} + \text{1-qubit}", r"each piece from simple gates", ACCENT2),
            ("3", r"\textbf{Approximate}", r"\text{1-qubit} \approx H,\,T \text{ words}", r"finite toolbox, any accuracy", ACCENT),
        ]
        cards = VGroup()
        for num, title, eq, sub, col in steps:
            n = Circle(radius=0.3).set_stroke(col, 3)
            nt = Tex(num, font_size=40).set_color(col).move_to(n)
            body = VGroup(txt(title, 38), Tex(eq, font_size=36), caption(sub, 26)).arrange(DOWN, buff=0.3)
            c = VGroup(VGroup(n, nt), body).arrange(DOWN, buff=0.35)
            cards.add(VGroup(panel(c, buff=0.35, color=col), c))
        for c in cards:
            c[0].set_width(4.0, stretch=True).set_height(3.4, stretch=True).move_to(c[1])
        cards.arrange(RIGHT, buff=0.55).next_to(head, DOWN, buff=0.6)
        arrows = VGroup(*[Arrow(cards[i].get_right(), cards[i + 1].get_left(), buff=0.08, thickness=3).set_color(GREY_B)
                          for i in range(2)])

        # 14-16 - the three steps
        for i in range(3):
            with self.beat() as b:
                anims = [FadeIn(cards[i], shift=0.25 * UP)]
                if i > 0:
                    anims.append(GrowArrow(arrows[i - 1]))
                self.play(*anims, run_time=b.fit(0.5, minimum=0.8))
        self.wait(1.0)
        self.play(*map(FadeOut, [head, cards, arrows]), run_time=0.8)


# =========================================================================== Part 2
class V9_02_ZYZ_Hadamard(NarratedScene):
    AUDIO_KEY = "part2"

    def construct(self):
        frame = self.frame
        frame.reorient(*CAM)
        add_logo(self)
        R = frame.get_orientation().as_matrix()
        bloch = Bloch(frame, center=-3.4 * R[:, 0] - 0.2 * R[:, 1], r=2.1)
        c = bloch.c
        RX = 3.6  # x-centre of the right-hand text column (screen units)

        # 0 - one qubit: a unitary is a rotation
        with self.beat() as b:
            psi_dir = np.array([0.35, 0.55, 0.76]); psi_dir /= np.linalg.norm(psi_dir)
            psi = bloch.vec(psi_dir)
            psi_lab = fixed(Tex(r"|\psi\rangle", font_size=40).set_color(ACCENT))
            t1 = fixed(VGroup(txt(r"single-qubit unitary", 40),
                              txt(r"$=$ rotation of the Bloch sphere", 40)).arrange(DOWN, buff=0.25).move_to(RX * RIGHT + 1.8 * UP))
            self.play(FadeIn(bloch.body), FadeIn(bloch.labels), run_time=1.2)
            self.play(FadeIn(psi), run_time=0.6)
            self.play(Write(t1), run_time=1.2)
            self.play(Rotate(psi, 1.6, axis=np.array([1, -0.4, 0.3]), about_point=c), run_time=b.fit(0.3))

        # 1 - global phase
        with self.beat() as b:
            gp = fixed(Tex(r"e^{i\alpha}\,|\psi\rangle \;\simeq\; |\psi\rangle", font_size=50).move_to(RX * RIGHT + 0.2 * UP))
            gp_note = fixed(caption(r"global phase: no measurable effect", 32).next_to(gp, DOWN, buff=0.3))
            self.play(Write(gp), run_time=b.fit(0.3))
            self.play(FadeIn(gp_note, shift=0.1 * UP), run_time=0.8)

        # 2 - rotation gates about x, y, z
        with self.beat() as b:
            self.play(FadeOut(VGroup(gp, gp_note)), run_time=0.5)
            rows = VGroup()
            rings = []
            for ax, col, name in [(RIGHT, X_COL, "x"), (UP, Y_COL, "y"), (OUT, Z_COL, "z")]:
                rows.add(Tex(rf"R_{name}(\theta) = e^{{-i\theta\,{name.upper()}/2}}", font_size=42).set_color(col))
                rings.append((ax, bloch.ring(ax, col)))
            rows.arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(RX * RIGHT + 0.6 * DOWN)
            fixed(rows)
            each = max(0.9, (b.duration - 0.5) / 3 - 0.2)
            for (ax, ring), row in zip(rings, rows):
                self.play(ShowCreation(ring), Write(row), run_time=each * 0.45)
                self.play(Rotate(psi, 0.9, axis=ax, about_point=c), ring.animate.set_stroke(opacity=0.25), run_time=each * 0.55)

        # 3 - Z-Y decomposition
        with self.beat() as b:
            self.play(FadeOut(VGroup(t1, rows)), *[FadeOut(r) for _, r in rings], run_time=0.6)
            zy = fixed(Tex(r"U = e^{i\alpha}\,R_z(\beta)\,R_y(\gamma)\,R_z(\delta)", font_size=56,
                           t2c={r"\alpha": ACCENT, r"\beta": Z_COL, r"\gamma": Y_COL, r"\delta": Z_COL}))
            zy.move_to(RX * RIGHT + 0.8 * UP)
            self.play(Write(zy), run_time=b.fit(0.4))

        # 4 - four real numbers
        with self.beat() as b:
            brace = fixed(Brace(zy[r"e^{i\alpha}\,R_z(\beta)\,R_y(\gamma)\,R_z(\delta)"], DOWN, buff=0.15))
            four = fixed(txt(r"4 real numbers: one phase, three angles", 34, SOFT).next_to(brace, DOWN, buff=0.15))
            name = fixed(txt(r"\textbf{Z--Y decomposition} \ \textnormal{\small (N\&C Thm 4.1)}", 36).next_to(four, DOWN, buff=0.45))
            self.play(GrowFromCenter(brace), FadeIn(four), run_time=1.0)
            self.play(*[Indicate(zy[s], scale_factor=1.3) for s in (r"\alpha", r"\beta", r"\gamma", r"\delta")], run_time=1.0)
            self.play(Write(name), run_time=b.fit(0.25))

        # 5 - general matrix vs Hadamard (sphere steps aside)
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, psi)), FadeOut(VGroup(brace, four, name)),
                      zy.animate.scale(0.7).to_edge(UP, buff=0.3).set_x(0), run_time=1.0)
            gen = fixed(Tex(
                r"U = e^{i\alpha}\begin{pmatrix} e^{-i(\beta+\delta)/2}\cos\frac{\gamma}{2} & -e^{-i(\beta-\delta)/2}\sin\frac{\gamma}{2} \\[4pt] e^{i(\beta-\delta)/2}\sin\frac{\gamma}{2} & e^{i(\beta+\delta)/2}\cos\frac{\gamma}{2} \end{pmatrix}",
                font_size=38,
                isolate=[r"e^{-i(\beta+\delta)/2}", r"e^{i(\beta+\delta)/2}", r"e^{-i(\beta-\delta)/2}", r"e^{i(\beta-\delta)/2}",
                         r"\cos\frac{\gamma}{2}", r"\sin\frac{\gamma}{2}", r"e^{i\alpha}"]))
            had = fixed(Tex(r"H = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}", font_size=38))
            VGroup(gen, had).arrange(RIGHT, buff=0.8).next_to(zy, DOWN, buff=0.4).set_x(0)
            self.play(Write(gen), run_time=b.fit(0.45))
            self.play(FadeIn(had, shift=0.2 * LEFT), run_time=0.8)

        work = VGroup()
        def add_line(tex, color=WHITE):
            line = fixed(Tex(tex, font_size=36).set_color(color))
            if len(work):
                line.next_to(work[-1], DOWN, buff=0.22, aligned_edge=LEFT)
            else:
                line.next_to(VGroup(gen, had), DOWN, buff=0.45).to_edge(LEFT, buff=1.0)
            work.add(line)
            return line

        def boxes(parts, color):
            return VGroup(*[SurroundingRectangle(p, buff=0.05).set_stroke(color, 2.5) for p in parts]).fix_in_frame()

        # 6 - magnitudes -> gamma
        with self.beat() as b:
            bx = boxes(list(gen[r"\cos\frac{\gamma}{2}"]) + list(gen[r"\sin\frac{\gamma}{2}"]), Y_COL)
            self.play(ShowCreation(bx), run_time=b.fit(0.25))
            l1 = add_line(r"|\cos\tfrac{\gamma}{2}| = |\sin\tfrac{\gamma}{2}| = \tfrac{1}{\sqrt{2}} \;\Rightarrow\; \gamma = \tfrac{\pi}{2}")
            self.play(Write(l1), run_time=b.fit(0.35))
            self.play(FadeOut(bx), run_time=0.4)

        # 7 - diagonal ratio -> beta + delta
        with self.beat() as b:
            bx = boxes(list(gen[r"e^{-i(\beta+\delta)/2}"]) + list(gen[r"e^{i(\beta+\delta)/2}"]), Z_COL)
            self.play(ShowCreation(bx), run_time=b.fit(0.2))
            l2 = add_line(r"\frac{H_{11}}{H_{00}} = e^{i(\beta+\delta)} = -1 \;\Rightarrow\; \beta + \delta = \pi")
            self.play(Write(l2), run_time=b.fit(0.35))
            self.play(FadeOut(bx), run_time=0.4)

        # 8 - off-diagonal ratio -> beta - delta, solve
        with self.beat() as b:
            bx = boxes(list(gen[r"e^{-i(\beta-\delta)/2}"]) + list(gen[r"e^{i(\beta-\delta)/2}"]), Z_COL)
            self.play(ShowCreation(bx), run_time=b.fit(0.15))
            l3 = add_line(r"\frac{H_{10}}{H_{01}} = -e^{i(\beta-\delta)} = 1 \;\Rightarrow\; \beta - \delta = -\pi")
            self.play(Write(l3), run_time=b.fit(0.3))
            l4 = add_line(r"\beta = 0, \qquad \delta = \pi", Z_COL)
            self.play(FadeOut(bx), Write(l4), run_time=b.fit(0.2))

        # 9 - global phase -> final result
        with self.beat() as b:
            l5 = add_line(r"H_{00}:\ e^{i\alpha}\,e^{-i\pi/2}\,\tfrac{1}{\sqrt{2}} = \tfrac{1}{\sqrt{2}} \;\Rightarrow\; \alpha = \tfrac{\pi}{2}", ACCENT)
            self.play(Write(l5), run_time=b.fit(0.3))
            result = fixed(Tex(r"H = e^{i\pi/2}\,R_y\!\left(\tfrac{\pi}{2}\right) R_z(\pi)", font_size=50))
            result.move_to(RIGHT * 3.6).set_y(work.get_center()[1])
            rbox = fixed(SurroundingRectangle(result, buff=0.2).set_stroke(ACCENT, 3))
            self.play(Write(result), ShowCreation(rbox), run_time=b.fit(0.35))

        # 9b - check it in Qiskit
        with self.beat() as b:
            res = VGroup(result, rbox)
            self.play(FadeOut(VGroup(gen, had, work, zy)), res.animate.scale(0.8).to_edge(UP, buff=0.5).set_x(0), run_time=0.9)
            code = Text(
                "from qiskit.quantum_info import Operator\n"
                "from qiskit.synthesis import OneQubitEulerDecomposer\n"
                "from qiskit.circuit.library import HGate\n\n"
                "zyz = OneQubitEulerDecomposer(\"ZYZ\")\n"
                "zyz.angles_and_phase(Operator(HGate()).data)",
                font="DejaVu Sans Mono", font_size=24, alignment="LEFT",
                t2c={"from": BLUE_B, "import": BLUE_B, '"ZYZ"': GREEN_B})
            out = Text("(1.5708, 0.0, 3.1416, 1.5708)", font="DejaVu Sans Mono", font_size=26).set_color(ACCENT)
            meaning = Tex(r"(\gamma,\ \beta,\ \delta,\ \alpha) = \left(\tfrac{\pi}{2},\ 0,\ \pi,\ \tfrac{\pi}{2}\right)", font_size=40)
            body = VGroup(code, VGroup(Text(">>>", font="DejaVu Sans Mono", font_size=26).set_color(GREY_B), out).arrange(RIGHT, buff=0.25),
                          meaning).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            meaning.set_x(0)
            card = VGroup(panel(body, buff=0.4, color=GREY_C), body).next_to(res, DOWN, buff=0.45)
            tag = caption(r"Qiskit 2.x", 26).next_to(card, UP, buff=0.1).align_to(card, RIGHT)
            fixed(card, tag)
            self.play(FadeIn(card[0]), FadeIn(tag), Write(code, run_time=b.fit(0.35)))
            self.play(FadeIn(body[1], shift=0.1 * DOWN), run_time=0.6)
            self.play(Write(meaning), run_time=b.fit(0.25))

        # 10 - right to left = order in time: Rz(pi) first
        with self.beat() as b:
            self.play(FadeOut(VGroup(card, tag)), res.animate.scale(0.875).move_to(RX * RIGHT + 2.6 * UP), run_time=1.0)
            arrows = bloch.frame_arrows()
            circ = fixed(build_circuit(1, [("g", 0, r"R_z(\pi)"), ("g", 0, r"R_y(\pi/2)")], step=1.9, pad=0.7, font_size=36))
            circ.move_to(RX * RIGHT + 0.9 * UP)
            time_arrow = fixed(Arrow(LEFT, RIGHT, buff=0, thickness=2).set_color(GREY_B).set_width(2.5).next_to(circ, DOWN, buff=0.25))
            time_lab = fixed(caption(r"time", 26).next_to(time_arrow, RIGHT, buff=0.15))
            self.play(FadeIn(bloch.body), FadeIn(bloch.labels), FadeIn(arrows), run_time=1.0)
            self.play(FadeIn(circ), GrowArrow(time_arrow), FadeIn(time_lab), run_time=1.0)
            g1 = fixed(SurroundingRectangle(circ[1][0], buff=0.1).set_stroke(Z_COL, 3))
            self.play(ShowCreation(g1), run_time=0.5)
            self.play(Rotate(arrows, PI, axis=OUT, about_point=c), run_time=b.fit(0.35, minimum=1.5))
            m1 = fixed(Tex(r"x \to -x,\quad y \to -y", font_size=40).next_to(time_arrow, DOWN, buff=0.45))
            self.play(FadeIn(m1), run_time=0.6)

        # 11 - then a quarter turn about y
        with self.beat() as b:
            g2 = fixed(SurroundingRectangle(circ[1][1], buff=0.1).set_stroke(Y_COL, 3))
            self.play(ReplacementTransform(g1, g2), run_time=0.5)
            self.play(Rotate(arrows, PI / 2, axis=UP, about_point=c), run_time=b.fit(0.45, minimum=1.5))
            m2 = fixed(Tex(r"z \to x,\quad -x \to z", font_size=40).next_to(m1, DOWN, buff=0.25))
            self.play(FadeIn(m2), run_time=0.6)

        # 12 - compare with H itself
        with self.beat() as b:
            ghost = bloch.frame_arrows(opacity=0.35, width=0.09)
            eqH = fixed(VGroup(Tex("=", font_size=48), gate_box("H", font_size=36)).arrange(RIGHT, buff=0.3).next_to(circ, RIGHT, buff=0.3))
            self.play(FadeIn(ghost), FadeIn(eqH), FadeOut(g2), run_time=0.8)
            self.play(Rotate(ghost, PI, axis=np.array([1.0, 0, 1.0]), about_point=c), run_time=b.fit(0.35, minimum=1.5))
            net = fixed(Tex(r"\text{net: } x \leftrightarrow z,\quad y \to -y", font_size=42).set_color(ACCENT))
            net.next_to(m2, DOWN, buff=0.45)
            phase = fixed(caption(r"global phase $i$: invisible on the sphere", 30).next_to(net, DOWN, buff=0.3))
            self.play(Write(net), run_time=0.8)
            self.play(FadeIn(phase), run_time=0.6)

        # 13 - any two non-parallel axes
        with self.beat() as b:
            self.play(FadeOut(VGroup(m1, m2, net, phase, circ, time_arrow, time_lab, eqH, res)), FadeOut(ghost), run_time=0.8)
            c8, s8 = np.cos(PI / 8), np.sin(PI / 8)
            n_hat = np.array([c8, s8, c8]); n_hat /= np.linalg.norm(n_hat)
            m_hat = np.array([c8, -s8, c8]); m_hat /= np.linalg.norm(m_hat)
            ax_n = Line3D(c - 1.3 * bloch.r * n_hat, c + 1.3 * bloch.r * n_hat, width=0.04).set_color(ACCENT)
            ax_m = Line3D(c - 1.3 * bloch.r * m_hat, c + 1.3 * bloch.r * m_hat, width=0.04).set_color(ACCENT2)
            ln = bloch.label(r"\hat n", 1.42 * bloch.r * n_hat, color=ACCENT)
            lm = bloch.label(r"\hat m", 1.42 * bloch.r * m_hat, color=ACCENT2)
            rule = fixed(Tex(r"U = e^{i\alpha} R_{\hat n}(\beta)\,R_{\hat m}(\gamma)\,R_{\hat n}(\delta)", font_size=50,
                             t2c={r"\hat n": ACCENT, r"\hat m": ACCENT2}).move_to(RX * RIGHT + 0.6 * UP))
            cond = fixed(caption(r"for any two non-parallel axes $\hat n$, $\hat m$", 32).next_to(rule, DOWN, buff=0.35))
            later = fixed(caption(r"(tilted axes like these return later)", 28).next_to(cond, DOWN, buff=0.25))
            self.play(FadeOut(arrows), FadeIn(ax_n), FadeIn(ln), run_time=0.8)
            self.play(FadeIn(ax_m), FadeIn(lm), run_time=0.8)
            self.play(Write(rule), run_time=b.fit(0.3))
            self.play(FadeIn(cond), FadeIn(later), run_time=0.8)
        self.wait(0.8)
        self.play(FadeOut(Group(bloch.body, bloch.labels, ax_n, ax_m, ln, lm)), FadeOut(VGroup(rule, cond, later)), run_time=1.0)
