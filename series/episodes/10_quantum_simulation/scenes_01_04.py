"""Video 10 - Title, Part 1 (why), Part 2 (the task), Part 3 (non-commuting terms), Part 4 (Trotter).

Render with:  bash make.sh 10 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v10_common import *
from qilib.narrated import NarratedScene

N_HAT = np.array([1.0, 0.0, 1.0]) / np.sqrt(2)


def header(scene, s):
    h = fixed(txt(s, 30, GREY_B).to_corner(UL, buff=0.4))
    scene.play(FadeIn(h, shift=0.15 * RIGHT), run_time=0.5)
    return h


def clear(scene, *mobs, run_time=0.6):
    mobs = [m for m in mobs if m is not None]
    if mobs:
        scene.play(*[FadeOut(m) for m in mobs], run_time=run_time)


def hex_from_phase(phase, light=0.62, sat=0.75):
    import colorsys
    r, g, b = colorsys.hls_to_rgb((phase / TAU) % 1.0, light, sat)
    return "#%02x%02x%02x" % (int(255 * r), int(255 * g), int(255 * b))


def matrix_grid(d, size=3.2, seed=4, hermitian=True):
    """d x d grid; hue = phase, opacity = magnitude (a random Hermitian matrix)."""
    rng = np.random.default_rng(seed + d)
    m = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    if hermitian:
        m = m + m.conj().T
    mx, cell = np.abs(m).max(), size / d
    cells = VGroup()
    for i in range(d):
        for j in range(d):
            sq = Square(cell * (0.88 if d < 16 else 0.8)).set_stroke(width=0)
            sq.set_fill(hex_from_phase(np.angle(m[i, j])), float(0.15 + 0.85 * abs(m[i, j]) / mx))
            sq.move_to([(j - (d - 1) / 2) * cell, ((d - 1) / 2 - i) * cell, 0])
            cells.add(sq)
    h = size / 2 + 0.06

    def bracket(side):
        x = side * h
        return VMobject().set_points_as_corners([
            [x - side * 0.15, h, 0], [x, h, 0], [x, -h, 0], [x - side * 0.15, -h, 0]]).set_stroke(WHITE, 2.5)
    return VGroup(cells, VGroup(bracket(-1), bracket(1)))


def chip(size=1.6):
    body = RoundedRectangle(width=size, height=size, corner_radius=0.12).set_stroke(GREY_B, 2.5).set_fill(GATE_FILL, 1)
    pins = VGroup()
    for k in range(4):
        o = (k - 1.5) * size / 5
        for d in (UP, DOWN, LEFT, RIGHT):
            perp = np.array([d[1], d[0], 0])
            a = body.get_center() + d * size / 2 + perp * o
            pins.add(Line(a, a + d * 0.18).set_stroke(GREY_B, 3))
    core = Text("0110\n1011", font="DejaVu Sans Mono", font_size=22).set_color(SOFT)
    return VGroup(pins, body, core.move_to(body))


def methane():
    c = Circle(radius=0.42).set_fill(GREY_D, 1).set_stroke(GREY_B, 2)
    dirs = [np.array(v) for v in ((-1.0, 1.0), (1.0, 1.0), (-0.5, -1.1), (1.1, -0.55))]
    g = VGroup()
    for d in dirs:
        d = np.array([d[0], d[1], 0]) / np.linalg.norm(d)
        hcirc = Circle(radius=0.26).set_fill(WHITE, 0.9).set_stroke(WHITE, 1).move_to(1.45 * d)
        g.add(Line(0.42 * d, 1.2 * d).set_stroke(GREY_B, 5), hcirc, Tex("H", font_size=26).set_color(BG).move_to(hcirc))
    return VGroup(g, c, Tex("C", font_size=34).move_to(c))


def card(title, body, use, width=3.9, height=4.2):
    t = txt(title, 34, ACCENT)
    u = txt(use, 26, SOFT)
    u.set_max_width(width - 0.4)
    body.set_max_width(width - 0.5)
    box = RoundedRectangle(width=width, height=height, corner_radius=0.18).set_stroke(GREY_D, 1.5).set_fill(GATE_FILL, 0.9)
    t.next_to(box.get_top(), DOWN, buff=0.35)
    body.move_to(box.get_center() + 0.1 * DOWN)
    u.next_to(box.get_bottom(), UP, buff=0.35)
    return VGroup(box, t, body, u)


def slices(n, width=9.0, height=0.5, pattern=("A", "B")):
    """Time bar cut into n slices; each slice split per `pattern` (A = X red, B = Z blue)."""
    cols = {"A": X_COL, "B": Z_COL}
    frac = {"A": 1.0, "B": 1.0}
    if pattern == ("a", "B", "a"):
        cols, frac = {"a": X_COL, "B": Z_COL}, {"a": 0.5, "B": 1.0}
    w = width / n
    g = VGroup()
    for k in range(n):
        x0 = -width / 2 + k * w
        tot = sum(frac[p] for p in pattern)
        for p in pattern:
            ww = w * frac[p] / tot
            r = Rectangle(width=ww, height=height).set_stroke(BG, 1.5).set_fill(cols[p], 0.85)
            r.move_to([x0 + ww / 2, 0, 0])
            g.add(r)
            x0 += ww
    return g


def rot_path(axis, v0, angle, m=120):
    axis = np.array(axis, float) / np.linalg.norm(axis)
    v0 = np.array(v0, float)
    out = []
    for th in np.linspace(0, angle, m):
        out.append(v0 * np.cos(th) + np.cross(axis, v0) * np.sin(th) + axis * np.dot(axis, v0) * (1 - np.cos(th)))
    return np.array(out)


def bloch_curve(bloch, vecs, color, width=4, opacity=1.0):
    c = VMobject().set_points_as_corners([bloch.p(v) for v in vecs])
    return c.set_stroke(color, width, opacity=opacity)


def tracer(bloch, color=WHITE):
    dot = GlowDot(bloch.p(OUT), radius=0.28, color=color)
    vec = always_redraw(lambda: Line(bloch.c, dot.get_center()).set_stroke(color, 4))
    return dot, vec


# =========================================================================== Title
class V10_00_Title(Scene):
    def construct(self):
        title = txt(r"Quantum Simulation", 80)
        sub = txt(r"Teaching a quantum computer to imitate nature", 38, SOFT)
        spins, bonds = spin_chain(6, gap=1.0, r=0.28)
        chain = VGroup(bonds, spins)
        content = VGroup(title, sub, chain).arrange(DOWN, buff=0.5)
        tag = txt(r"Qubit Ink $\cdot$ Video 10", 28, GREY_C).to_corner(DL, buff=0.35)
        logo = ImageMobject(LOGO_FILE, height=1.5) if os.path.exists(LOGO_FILE) else None
        if logo is not None:
            logo.next_to(content, UP, buff=0.4)
            Group(logo, content).center()
            self.play(FadeIn(logo, scale=0.85), run_time=0.8)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(sub, shift=0.2 * UP), FadeIn(tag), run_time=0.8)
        self.play(ShowCreation(bonds), LaggedStartMap(FadeIn, spins, shift=0.2 * UP, lag_ratio=0.15), run_time=1.0)
        angles = [0.5 * np.sin(1.1 * k + 0.4) + 0.35 for k in range(6)]
        self.play(*[Rotate(s[1], -a, about_point=s.get_center()) for s, a in zip(spins, angles)], run_time=1.2)
        self.play(*[Rotate(s[1], a, about_point=s.get_center()) for s, a in zip(spins, angles)], run_time=1.2)
        self.wait(0.6)
        out = [title, sub, chain, tag] + ([logo] if logo is not None else [])
        self.play(*map(FadeOut, out), run_time=0.8)


# =========================================================================== Part 1
class V10_01_Why(NarratedScene):
    AUDIO_KEY = "part1"

    def construct(self):
        add_logo(self)

        # 0 - Feynman's question
        with self.beat() as b:
            q = VGroup(txt(r"Can physics be simulated", 64), txt(r"by a universal computer?", 64)).arrange(DOWN, buff=0.3)
            q.shift(0.6 * UP)
            who = txt(r"R.\,P. Feynman, \textit{Simulating Physics with Computers} (1982)", 30, SOFT).next_to(q, DOWN, buff=0.7)
            self.play(Write(q[0]), run_time=b.fit(0.3))
            self.play(Write(q[1]), FadeIn(who, shift=0.1 * UP), run_time=b.fit(0.35))

        # 1 - not efficiently, if classical
        with self.beat() as b:
            self.play(FadeOut(who), q.animate.scale(0.5).to_edge(UP, buff=0.35).set_opacity(0.6), run_time=0.7)
            cpu = chip(1.8)
            spins, bonds = spin_chain(5, gap=0.8, r=0.24)
            qsys = VGroup(bonds, spins)
            cpu.move_to(LEFT * 4 + 0.2 * DOWN)
            qsys.move_to(RIGHT * 4 + 0.2 * DOWN)
            l1 = txt("classical computer", 32, SOFT).next_to(cpu, DOWN, buff=0.4)
            l2 = txt("quantum system", 32, SOFT).next_to(qsys, DOWN, buff=0.75)
            arr = Arrow(cpu.get_right() + 0.3 * RIGHT, qsys.get_left() + 0.3 * LEFT, buff=0, thickness=4).set_color(GREY_B)
            sim = txt("simulate", 30).next_to(arr, UP, buff=0.15)
            cost = txt(r"not efficiently", 38, X_COL).next_to(arr, DOWN, buff=0.3)
            self.play(FadeIn(cpu), FadeIn(l1), FadeIn(qsys), FadeIn(l2), run_time=0.8)
            self.play(GrowArrow(arr), FadeIn(sim), run_time=0.7)
            self.play(Write(cost), run_time=b.fit(0.3))

        # 2 - amplitudes double
        with self.beat() as b:
            clear(self, q, cpu, l1, qsys, l2, arr, sim, cost)
            rows = VGroup()
            rng = np.random.default_rng(3)
            for k in range(1, 5):
                boxes = VGroup(*[Square(0.42).set_stroke(Z_COL, 1.5).set_fill(Z_COL, float(rng.uniform(0.15, 0.8)))
                                 for _ in range(2 ** k)]).arrange(RIGHT, buff=0.06)
                lab = Tex(rf"n = {k}", font_size=40).set_color(SOFT)
                cnt = Tex(rf"2^{k} = {2 ** k}", font_size=40)
                rows.add(VGroup(lab, boxes, cnt))
            rows.arrange(DOWN, buff=0.55)
            for r in rows:
                r[0].move_to([-5.4, r.get_y(), 0])
                r[1].move_to([0, r.get_y(), 0])
                r[2].move_to([5.0, r.get_y(), 0])
            title = txt(r"complex amplitudes needed to describe $n$ qubits", 34, SOFT).to_edge(UP, buff=0.6)
            self.play(FadeIn(title), run_time=0.5)
            for k, r in enumerate(rows):
                self.play(FadeIn(r[0]), LaggedStartMap(FadeIn, r[1], scale=0.6, lag_ratio=0.05), FadeIn(r[2]),
                          run_time=b.fit(0.17) if k else b.fit(0.12))

        # 3 - memory chart: 10, 20, 30 qubits
        with self.beat() as b:
            clear(self, rows, title)
            title = txt(r"memory to store one state (16 bytes per amplitude)", 34, SOFT).to_edge(UP, buff=0.6)
            data = [(10, "16 KB"), (20, "17 MB"), (30, "17 GB"), (40, "18 TB"), (50, "18 PB")]
            bars = VGroup()
            for k, (n, lab) in enumerate(data):
                y = 1.9 - 1.0 * k
                L = np.log10(16 * 2.0 ** n) / 16.3 * 8.6
                bar = Rectangle(width=L, height=0.55).set_stroke(width=0).set_fill(ACCENT2, 0.8)
                bar.move_to([-4.3 + L / 2, y - 0.3, 0])
                nl = Tex(rf"n = {n}", font_size=40).set_color(SOFT).move_to([-5.4, y - 0.3, 0])
                vl = txt(lab, 36).next_to(bar, RIGHT, buff=0.25)
                bars.add(VGroup(nl, bar, vl))
            note = txt(r"(bar length: logarithmic scale)", 24, GREY_C).to_corner(DL, buff=0.4).shift(0.2 * UP)
            self.play(FadeIn(title), FadeIn(note), run_time=0.5)
            for k in range(3):
                bk = bars[k]
                self.play(FadeIn(bk[0]), GrowFromEdge(bk[1], LEFT), FadeIn(bk[2]), run_time=b.fit(0.13))
            bars[2][1].set_fill(ACCENT, 0.9)
            amp = Tex(r"2^{30} \approx 1.07 \times 10^{9} \text{ amplitudes}", font_size=34).set_color(ACCENT)
            amp.next_to(bars[2][2], RIGHT, buff=0.5)
            self.play(Indicate(bars[2][2], color=ACCENT), FadeIn(amp, shift=0.1 * LEFT), run_time=b.fit(0.25))

        # 4 - 40 and 50 qubits
        with self.beat() as b:
            for k in (3, 4):
                bk = bars[k]
                self.play(FadeIn(bk[0]), GrowFromEdge(bk[1], LEFT), FadeIn(bk[2]), run_time=b.fit(0.22))
            dbl = txt(r"each extra qubit: memory $\times 2$", 34, ACCENT).move_to([3.4, -3.25, 0])
            self.play(Write(dbl), run_time=b.fit(0.2))

        # 5 - mixed states: 4^n - 1
        with self.beat() as b:
            clear(self, title, note, bars, amp, dbl)
            l1 = Tex(r"\text{pure state } |\psi\rangle:\quad 2^n \text{ complex amplitudes}", font_size=46)
            l2 = Tex(r"\text{mixed state } \rho:\quad 4^n - 1 \text{ real numbers}", font_size=46)
            l3 = Tex(r"n = 50:\quad 4^{50} - 1 \approx 1.3 \times 10^{30}", font_size=40).set_color(SOFT)
            ls = VGroup(l1, l2, l3).arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to(0.2 * UP)
            l2["4^n - 1"].set_color(ACCENT)
            self.play(FadeIn(l1), run_time=0.6)
            self.play(Write(l2), run_time=b.fit(0.4))
            self.play(FadeIn(l3, shift=0.1 * UP), run_time=b.fit(0.2))

        # 6 - Poplavskii: methane
        with self.beat() as b:
            clear(self, ls)
            mol = methane().scale(1.1).move_to(LEFT * 3.6)
            big = Tex(r"\approx 10^{42}", font_size=110).set_color(ACCENT)
            lab = txt(r"grid points for one methane molecule", 36)
            ref = txt(r"Poplavskii (1975), cited in Nielsen \& Chuang \S4.7", 26, SOFT)
            right = VGroup(big, lab, ref).arrange(DOWN, buff=0.4).move_to(RIGHT * 2.6)
            self.play(FadeIn(mol, scale=0.8), run_time=b.fit(0.25))
            self.play(Write(big), FadeIn(lab), run_time=b.fit(0.3))
            self.play(FadeIn(ref), run_time=0.5)

        # 7 - approximations
        with self.beat() as b:
            clear(self, mol, right)
            r1 = txt(r"$\checkmark$\ \ clever approximations: \textit{sometimes} enough", 42).set_color(Y_COL)
            r2 = txt(r"$\times$\ \ many important systems: no such approximation known", 42).set_color(X_COL)
            rr = VGroup(r1, r2).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
            rr.set_max_width(12.5)
            self.play(FadeIn(r1, shift=0.2 * RIGHT), run_time=b.fit(0.35))
            self.play(FadeIn(r2, shift=0.2 * RIGHT), run_time=b.fit(0.35))

        # 8 - systems that matter
        with self.beat() as b:
            clear(self, rr)
            # Hubbard lattice
            sites = [np.array([(i - 1) * 1.0, (0.5 - j) * 1.0, 0]) for j in range(2) for i in range(3)]
            lat = VGroup()
            for a in range(6):
                for c2 in range(a + 1, 6):
                    if abs(np.linalg.norm(sites[a] - sites[c2]) - 1.0) < 1e-6:
                        lat.add(Line(sites[a], sites[c2]).set_stroke(GREY_D, 2))
            occ = ["u", "d", "ud", "", "u", "d"]
            for p, o in zip(sites, occ):
                lat.add(Circle(radius=0.3).move_to(p).set_stroke(GREY_B, 1.5).set_fill(GATE_FILL, 1))
                if "u" in o:
                    lat.add(Arrow(p + 0.2 * DOWN, p + 0.2 * UP, buff=0, thickness=2.5).set_color(Z_COL).shift((0.08 if o == "ud" else 0) * LEFT))
                if "d" in o:
                    lat.add(Arrow(p + 0.2 * UP, p + 0.2 * DOWN, buff=0, thickness=2.5).set_color(X_COL).shift((0.08 if o == "ud" else 0) * RIGHT))
            hub = VGroup(lat, Tex(r"-t\!\sum c^\dagger_{i\sigma}c_{j\sigma} + U\!\sum n_{i\uparrow}n_{i\downarrow}", font_size=28)).arrange(DOWN, buff=0.35)
            sp, bd = spin_chain(5, gap=0.62, r=0.2)
            isi = VGroup(VGroup(bd, sp), Tex(r"J\!\sum Z_k Z_{k+1} + h\!\sum X_k", font_size=30)).arrange(DOWN, buff=0.45)
            proton = Circle(radius=0.75).set_stroke(GREY_B, 2).set_fill(GATE_FILL, 1)
            qk = VGroup(*[Dot(0.38 * np.array([np.cos(a), np.sin(a), 0]), radius=0.13).set_fill(c, 1)
                          for a, c in zip((PI / 2, PI / 2 + TAU / 3, PI / 2 + 2 * TAU / 3), (X_COL, Y_COL, Z_COL))])
            glue = VGroup(*[Line(qk[i].get_center(), qk[(i + 1) % 3].get_center()).set_stroke(GREY_B, 2) for i in range(3)])
            qcd = VGroup(VGroup(proton, glue, qk), txt(r"proton $=$ quarks $+$ gluons", 26, SOFT)).arrange(DOWN, buff=0.35)
            cards = VGroup(
                card("Hubbard model", hub, "superconductivity, magnetism"),
                card("Ising model", isi, "magnetic materials"),
                card("Quantum chromodynamics", qcd, "e.g.\ the mass of the proton"),
            ).arrange(RIGHT, buff=0.35).move_to(0.15 * DOWN)
            cards.set_max_width(13.2)
            for c in cards:
                self.play(FadeIn(c, shift=0.2 * UP), run_time=b.fit(0.22))

        # 9 - Feynman's way out
        with self.beat() as b:
            clear(self, cards)
            top = txt(r"use quantum systems to simulate quantum systems", 40, ACCENT).to_edge(UP, buff=0.8)
            qubits = VGroup(*[Circle(radius=0.25).set_stroke(Z_COL, 3).set_fill(Z_COL, 0.25) for _ in range(6)]).arrange(DOWN, buff=0.18)
            qubits.move_to(LEFT * 4.2 + 0.3 * DOWN)
            ql = Tex(r"n \text{ qubits}", font_size=40).next_to(qubits, DOWN, buff=0.3)
            grid = matrix_grid(8, size=3.6, seed=1, hermitian=False).move_to(RIGHT * 3.2 + 0.3 * DOWN)
            gl = Tex(r"2^n \text{ amplitudes}", font_size=40).next_to(grid, DOWN, buff=0.3)
            arr = Arrow(qubits.get_right() + 0.4 * RIGHT, grid.get_left() + 0.4 * LEFT, thickness=4).set_color(ACCENT)
            hold = txt("hold", 32).next_to(arr, UP, buff=0.15)
            self.play(Write(top), run_time=b.fit(0.3))
            self.play(LaggedStartMap(FadeIn, qubits, lag_ratio=0.1), FadeIn(ql), run_time=0.8)
            self.play(GrowArrow(arr), FadeIn(hold), LaggedStartMap(FadeIn, grid[0], lag_ratio=0.01),
                      ShowCreation(grid[1]), FadeIn(gl), run_time=b.fit(0.35))

        # 10 - roadmap
        with self.beat() as b:
            clear(self, top, qubits, ql, grid, gl, arr, hold)
            head = txt(r"Nielsen \& Chuang, \S4.7: quantum simulation", 44).to_edge(UP, buff=0.7)
            items = [r"The task: build $e^{-iHt}$", r"The obstacle: terms that do not commute",
                     r"The Trotter formula", r"Circuits, and a simulated Ising chain",
                     r"A particle on a line", r"Limits and outlook"]
            lst = VGroup(*[txt(rf"{k + 1}.\ \ {s}", 36) for k, s in enumerate(items)]).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
            lst.next_to(head, DOWN, buff=0.6)
            self.play(FadeIn(head), run_time=0.6)
            self.play(LaggedStartMap(FadeIn, lst, shift=0.15 * RIGHT, lag_ratio=0.25), run_time=b.fit(0.6))
        self.play(FadeOut(VGroup(head, lst)), run_time=0.6)


# =========================================================================== Part 2
class V10_02_Task(NarratedScene):
    AUDIO_KEY = "part2"

    def construct(self):
        add_logo(self)
        hd = None

        # 0 - simulation = solving differential equations
        with self.beat() as b:
            hd = header(self, r"1.\ The task")
            ode = Tex(r"\frac{d\vec x}{dt} = f(\vec x)", font_size=64).shift(1.3 * UP)
            line = Arrow(LEFT * 5, RIGHT * 5, buff=0, thickness=3).set_color(GREY_B).shift(1.2 * DOWN)
            d0 = Dot([-3.5, -1.2, 0], radius=0.12).set_fill(ACCENT2)
            d1 = Dot([3.0, -1.2, 0], radius=0.12).set_fill(ACCENT)
            l0 = txt("state now", 32).next_to(d0, DOWN, buff=0.3)
            l1 = txt("state later?", 32, ACCENT).next_to(d1, DOWN, buff=0.3)
            self.play(Write(ode), run_time=b.fit(0.3))
            self.play(GrowArrow(line), FadeIn(d0), FadeIn(l0), run_time=0.6)
            path = ArcBetweenPoints(d0.get_center(), d1.get_center(), angle=-PI / 3).set_stroke(ACCENT, 3)
            self.play(ShowCreation(path), FadeIn(d1), FadeIn(l1), run_time=b.fit(0.3))

        # 1 - Schrödinger equation
        with self.beat() as b:
            clear(self, ode, line, d0, d1, l0, l1, path)
            se = Tex(r"i\,\frac{d}{dt}|\psi\rangle = H\,|\psi\rangle", font_size=78).shift(0.4 * UP)
            hb = Tex(r"(\hbar = 1)", font_size=36).set_color(SOFT).next_to(se, DOWN, buff=0.5)
            self.play(Write(se), run_time=b.fit(0.45))
            self.play(FadeIn(hb), run_time=0.6)

        # 2 - solution e^{-iHt}
        with self.beat() as b:
            sol = Tex(r"|\psi(t)\rangle = e^{-iHt}\,|\psi(0)\rangle", font_size=78).shift(0.4 * UP)
            sol["e^{-iHt}"].set_color(ACCENT)
            self.play(FadeOut(hb), TransformMatchingTex(se, sol), run_time=b.fit(0.35))
            box = SurroundingRectangle(sol["e^{-iHt}"], buff=0.12).set_stroke(ACCENT, 2.5)
            task = txt(r"the whole task: build this one unitary", 36, ACCENT).next_to(sol, DOWN, buff=0.8)
            self.play(ShowCreation(box), FadeIn(task, shift=0.1 * UP), run_time=b.fit(0.3))

        # 3 - the size of H
        with self.beat() as b:
            self.play(VGroup(sol, box).animate.scale(0.6).to_edge(UP, buff=1.0), FadeOut(task), run_time=0.7)
            grids = [matrix_grid(2 ** n, size=3.6).move_to(LEFT * 2.6 + 0.7 * DOWN) for n in range(1, 6)]
            labs = [Tex(rf"n = {n}:\ \ {2 ** n} \times {2 ** n}", font_size=44).move_to(RIGHT * 3.2 + 0.1 * UP) for n in range(1, 6)]
            Hl = Tex("H =", font_size=50).next_to(grids[0], LEFT, buff=0.3)
            self.play(FadeIn(Hl), FadeIn(grids[0]), FadeIn(labs[0]), run_time=0.6)
            for k in range(1, 5):
                self.play(FadeTransform(grids[k - 1], grids[k]), FadeTransform(labs[k - 1], labs[k]), run_time=b.fit(0.1))
            cost = txt(r"direct exponentiation: exponential work", 34, X_COL).next_to(labs[-1], DOWN, buff=0.6)
            self.play(FadeIn(cost), run_time=b.fit(0.2))

        # 4 - first-order (Euler) step
        with self.beat() as b:
            clear(self, sol, box, grids[-1], labs[-1], Hl, cost)
            e1 = Tex(r"\vec x(t + \Delta t) \approx \vec x(t) + f(\vec x)\,\Delta t", font_size=54)
            e2 = Tex(r"|\psi(t + \Delta t)\rangle \approx (I - iH\Delta t)\,|\psi(t)\rangle", font_size=54)
            VGroup(e1, e2).arrange(DOWN, buff=0.8).shift(0.2 * UP)
            e2["(I - iH\\Delta t)"].set_color(ACCENT)
            l1 = txt("classical", 28, SOFT).next_to(e1, LEFT, buff=0.5)
            l2 = txt("quantum", 28, SOFT).next_to(e2, LEFT, buff=0.5)
            self.play(Write(e1), FadeIn(l1), run_time=b.fit(0.35))
            self.play(Write(e2), FadeIn(l2), run_time=b.fit(0.35))

        # 5 - not unitary
        with self.beat() as b:
            self.play(FadeOut(VGroup(e1, l1)), VGroup(e2, l2).animate.shift(1.6 * UP), run_time=0.6)
            nu = Tex(r"\big\|(I - iH\Delta t)|\psi\rangle\big\|^2 = 1 + \Delta t^2 \langle H^2\rangle", font_size=50)
            nu.next_to(e2, DOWN, buff=0.7).set_x(0)
            no = txt(r"$> 1$: not unitary, the norm drifts", 36, X_COL).next_to(nu, DOWN, buff=0.5)
            self.play(Write(nu), run_time=b.fit(0.35))
            self.play(FadeIn(no, shift=0.1 * UP), run_time=0.6)
            better = txt(r"first-order solutions: \textit{not very satisfactory}", 32, SOFT).next_to(no, DOWN, buff=0.6)
            self.play(FadeIn(better), run_time=b.fit(0.2))

        # 6 - locality: H = sum H_k
        with self.beat() as b:
            clear(self, e2, l2, nu, no, better)
            hs = Tex(r"H = \sum_{k=1}^{L} H_k", font_size=72).shift(1.3 * UP)
            dots = VGroup(*[Dot(radius=0.13).set_fill(GREY_B) for _ in range(9)]).arrange(RIGHT, buff=0.65).shift(1.0 * DOWN)
            cols = [ACCENT2, X_COL, Z_COL, ACCENT, Y_COL]
            brs = VGroup()
            for k, (i, j) in enumerate([(0, 1), (2, 4), (4, 5), (6, 7), (7, 8)]):
                br = Brace(VGroup(dots[i], dots[j]), UP if k % 2 == 0 else DOWN, buff=0.15).set_color(cols[k])
                brs.add(br)
            lab = txt(r"each $H_k$ touches only a few particles", 34, SOFT).to_edge(DOWN, buff=1.0)
            self.play(Write(hs), run_time=b.fit(0.3))
            self.play(FadeIn(dots), LaggedStartMap(GrowFromCenter, brs, lag_ratio=0.2), FadeIn(lab), run_time=b.fit(0.4))

        # 7 - the transverse-field Ising chain
        with self.beat() as b:
            clear(self, hs, dots, brs, lab)
            spins, bonds = spin_chain(6, gap=1.6, r=0.36)
            chain = VGroup(bonds, spins).shift(0.6 * DOWN)
            fields = VGroup(*[Arrow(s.get_top() + 0.25 * UP + 0.35 * LEFT, s.get_top() + 0.25 * UP + 0.35 * RIGHT,
                                    buff=0, thickness=3).set_color(X_COL) for s in spins])
            ham = Tex(r"H = J\sum_{k=1}^{5} Z_k Z_{k+1} \;+\; h\sum_{k=1}^{6} X_k", font_size=56).to_edge(UP, buff=1.2)
            ham["J\\sum_{k=1}^{5} Z_k Z_{k+1}"].set_color(ACCENT2)
            ham["h\\sum_{k=1}^{6} X_k"].set_color(X_COL)
            name = txt("transverse-field Ising chain", 32, SOFT).next_to(chain, DOWN, buff=0.6)
            self.play(LaggedStartMap(FadeIn, spins, lag_ratio=0.1), FadeIn(name), run_time=0.8)
            self.play(Write(ham), run_time=b.fit(0.3))
            self.play(ShowCreation(bonds), run_time=b.fit(0.15))
            self.play(LaggedStartMap(GrowArrow, fields, lag_ratio=0.1), run_time=b.fit(0.15))

        # 8 - counting terms
        with self.beat() as b:
            c1 = txt(r"5 bonds $+$ 6 fields $=$ 11 terms", 40, ACCENT).next_to(name, DOWN, buff=0.4)
            gen = txt(r"$n$ spins: $2n - 1$ terms (polynomial, not exponential)", 30, SOFT).next_to(c1, DOWN, buff=0.25)
            self.play(LaggedStartMap(Indicate, bonds, color=WHITE, lag_ratio=0.15), run_time=b.fit(0.2))
            self.play(LaggedStartMap(Indicate, fields, color=WHITE, lag_ratio=0.15), run_time=b.fit(0.2))
            self.play(FadeIn(c1), FadeIn(gen), run_time=b.fit(0.25))

        # 9 - why not one at a time?
        with self.beat() as b:
            clear(self, chain, fields, name, c1, gen)
            self.play(ham.animate.scale(0.75).to_edge(UP, buff=1.0), run_time=0.6)
            qn = Tex(r"e^{-iHt} \;\stackrel{?}{=}\; e^{-iH_1 t}\, e^{-iH_2 t} \cdots e^{-iH_L t}", font_size=64).shift(0.2 * DOWN)
            qn[r"\stackrel{?}{=}"].set_color(ACCENT)
            sub = txt(r"each factor: only a few gates", 32, SOFT).next_to(qn, DOWN, buff=0.7)
            self.play(Write(qn), run_time=b.fit(0.45))
            self.play(FadeIn(sub), run_time=0.6)
        self.play(FadeOut(VGroup(hd, ham, qn, sub)), run_time=0.6)


# =========================================================================== Part 3
class V10_03_Obstacle(NarratedScene):
    AUDIO_KEY = "part3"

    def construct(self):
        frame = self.frame
        frame.reorient(*CAM)
        add_logo(self)
        R = frame.get_orientation().as_matrix()
        RX = 3.7

        # 0 - the pieces do not commute
        with self.beat() as b:
            hd = header(self, r"2.\ The obstacle")
            cm = fixed(Tex(r"[H_j, H_k] = H_jH_k - H_kH_j \neq 0", font_size=70))
            self.play(Write(cm), run_time=b.fit(0.6))

        # 1 - product only if commuting
        with self.beat() as b:
            self.play(cm.animate.scale(0.6).shift(2.3 * UP), run_time=0.6)
            rule = fixed(Tex(r"e^{-i(A + B)t} = e^{-iAt}\,e^{-iBt} \quad \text{only if } [A, B] = 0", font_size=50)).shift(0.5 * UP)
            ex = fixed(Tex(r"\text{Ising: } [Z_1Z_2,\ X_2] = 2i\,Z_1Y_2 \neq 0", font_size=46)).next_to(rule, DOWN, buff=0.9)
            ex.set_color(SOFT)
            self.play(Write(rule), run_time=b.fit(0.4))
            self.play(FadeIn(ex, shift=0.1 * UP), run_time=b.fit(0.25))

        # 2 - book analogy
        with self.beat() as b:
            clear(self, cm, rule, ex)

            def book(center):
                pr = Prism(width=1.9, height=2.6, depth=0.45)
                pr.set_color(GREY_C)
                pr[0].set_color(ACCENT)          # front cover
                pr[5].set_color(GREY_D)          # back cover
                pr.set_shading(0.4, 0.2, 0.2)
                spine = Prism(width=0.06, height=2.6, depth=0.47).set_color(ACCENT2).move_to(0.95 * LEFT)
                g = Group(pr, spine)
                g.apply_matrix(R)
                g.move_to(center)
                return g
            c1 = -3.3 * R[:, 0] - 0.4 * R[:, 1]
            c2 = 3.3 * R[:, 0] - 0.4 * R[:, 1]
            b1, b2 = book(c1), book(c2)
            t1 = fixed(txt(r"about $z$, then about $y$", 34).move_to([-3.3, 2.6, 0]))
            t2 = fixed(txt(r"about $y$, then about $z$", 34).move_to([3.3, 2.6, 0]))
            self.play(FadeIn(b1), FadeIn(b2), FadeIn(t1), FadeIn(t2), run_time=0.8)
            self.play(Rotate(b1, PI / 2, axis=OUT, about_point=c1), Rotate(b2, PI / 2, axis=UP, about_point=c2), run_time=b.fit(0.25))
            self.play(Rotate(b1, PI / 2, axis=UP, about_point=c1), Rotate(b2, PI / 2, axis=OUT, about_point=c2), run_time=b.fit(0.25))
            diff = fixed(txt(r"different final orientations", 36, X_COL).move_to([0, -3.0, 0]))
            self.play(FadeIn(diff), run_time=0.5)

        # 3 - single qubit: A = X, B = Z
        with self.beat() as b:
            clear(self, b1, b2, t1, t2, diff)
            bloch = Bloch(frame, center=-3.3 * R[:, 0] - 0.3 * R[:, 1], r=2.1)
            c = bloch.c
            self.play(FadeIn(bloch.body), FadeIn(bloch.labels), run_time=0.8)
            ab = fixed(Tex(r"A = X, \quad B = Z", font_size=50).move_to([RX, 2.3, 0]))
            ab[0:3].set_color(X_COL)
            cz = fixed(Tex(r"[X, Z] = XZ - ZX = -2iY \neq 0", font_size=40).next_to(ab, DOWN, buff=0.45))
            self.play(Write(ab), run_time=b.fit(0.25))
            self.play(Write(cz), run_time=b.fit(0.35))

        # 4 - exact evolution: one rotation about a tilted axis
        with self.beat() as b:
            axis = Line(c - 1.3 * bloch.r * N_HAT, c + 1.3 * bloch.r * N_HAT).set_stroke(ACCENT, 3)
            nl = bloch.label(r"\hat n", 1.42 * bloch.r * N_HAT, color=ACCENT)
            orbit = bloch_curve(bloch, rot_path(N_HAT, OUT, TAU, 160), GREY_B, 2, 0.35)
            exact = bloch_curve(bloch, path_exact(160), WHITE, 5)
            dot, vec = tracer(bloch, WHITE)
            ex = fixed(VGroup(
                Tex(r"e^{-i(X + Z)t}", font_size=46),
                txt(r"one rotation about $\hat n = (\hat x + \hat z)/\sqrt{2}$", 32, SOFT),
                txt(r"by the angle $2\sqrt{2}\,t$", 32, SOFT)).arrange(DOWN, buff=0.25).next_to(cz, DOWN, buff=0.6))
            self.play(ShowCreation(axis), FadeIn(nl), ShowCreation(orbit), FadeIn(ex[0]), run_time=b.fit(0.3))
            self.add(vec, dot)
            self.play(MoveAlongPath(dot, exact), ShowCreation(exact), FadeIn(ex[1:]), run_time=b.fit(0.5))
            end_exact = bloch.p(path_exact(160)[-1])

        # 5 - the shortcut: full x, then full z
        with self.beat() as b:
            self.remove(vec, dot)
            pts = path_split(1, per=80)
            segx = bloch_curve(bloch, pts[:80], X_COL, 5)
            segz = bloch_curve(bloch, pts[79:], Z_COL, 5)
            d2, v2 = tracer(bloch, ACCENT)
            sc = fixed(VGroup(Tex(r"e^{-iZt}\,e^{-iXt}", font_size=46).set_color(ACCENT),
                              txt(r"full $x$ rotation, then full $z$ rotation", 32, SOFT)).arrange(DOWN, buff=0.25))
            sc.next_to(ex, DOWN, buff=0.5)
            self.play(FadeIn(sc), exact.animate.set_stroke(opacity=0.6), run_time=0.6)
            self.add(v2, d2)
            self.play(MoveAlongPath(d2, segx), ShowCreation(segx), run_time=b.fit(0.25))
            self.play(MoveAlongPath(d2, segz), ShowCreation(segz), run_time=b.fit(0.25))
            gap = DashedLine(end_exact, bloch.p(pts[-1]), dash_length=0.08).set_stroke(X_COL, 4)
            e1 = GlowDot(end_exact, radius=0.25, color=WHITE)
            self.add(e1)
            self.play(ShowCreation(gap), run_time=0.6)

        # 6 - the error: 0.80 of max 2
        with self.beat() as b:
            self.play(FadeOut(VGroup(ex, sc)), run_time=0.5)
            err = fixed(Tex(r"\big\| e^{-i(X+Z)} - e^{-iZ}e^{-iX} \big\| \approx 0.80", font_size=42).move_to([RX, 0.3, 0]))
            mx = fixed(txt(r"(largest possible value: 2)", 30, SOFT).next_to(err, DOWN, buff=0.35))
            om = fixed(txt(r"the order of operations matters", 36, ACCENT).next_to(mx, DOWN, buff=0.6))
            self.play(Write(err), run_time=b.fit(0.35))
            self.play(FadeIn(mx), run_time=0.5)
            self.play(FadeIn(om), run_time=b.fit(0.2))

        # 7 - BCH
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, axis, nl, orbit, exact, segx, segz, gap, e1, d2, v2)),
                      FadeOut(VGroup(ab, cz, err, mx, om)), run_time=0.8)
            self.remove(v2)
            bch = fixed(Tex(r"e^{A}\,e^{B} = \exp\!\Big(A + B + \tfrac{1}{2}[A, B] + \cdots\Big)", font_size=64)).shift(0.5 * UP)
            bch[r"\tfrac{1}{2}[A, B]"].set_color(ACCENT)
            name = fixed(txt("Baker--Campbell--Hausdorff", 34, SOFT).next_to(bch, UP, buff=0.7))
            note = fixed(txt(r"the commutator is the error", 40, ACCENT).next_to(bch, DOWN, buff=0.8))
            self.play(FadeIn(name), Write(bch), run_time=b.fit(0.45))
            br = fixed(Brace(bch[r"\tfrac{1}{2}[A, B] + \cdots"], DOWN, buff=0.1).set_color(ACCENT))
            self.play(GrowFromCenter(br), FadeIn(note), run_time=b.fit(0.25))
        self.play(FadeOut(VGroup(hd, bch, name, note, br)), run_time=0.6)


# =========================================================================== Part 4
class V10_04_Trotter(NarratedScene):
    AUDIO_KEY = "part4"

    def construct(self):
        frame = self.frame
        frame.reorient(*CAM)
        add_logo(self)
        R = frame.get_orientation().as_matrix()
        RX = 3.6

        # 0 - split time into n slices
        with self.beat() as b:
            hd = header(self, r"3.\ The Trotter formula")
            bar = fixed(Rectangle(width=10, height=0.5).set_stroke(GREY_B, 2).set_fill(GREY_D, 0.4).shift(1.2 * UP))
            t0 = fixed(Tex("0", font_size=36).next_to(bar, DOWN, buff=0.2).align_to(bar, LEFT))
            t1 = fixed(Tex("t", font_size=36).next_to(bar, DOWN, buff=0.2).align_to(bar, RIGHT))
            self.play(FadeIn(bar), FadeIn(t0), FadeIn(t1), run_time=0.6)
            cuts = fixed(VGroup(*[Line(UP * 0.25, DOWN * 0.25).set_stroke(WHITE, 2).move_to(bar.get_left() + RIGHT * 10 * k / 8)
                                  for k in range(1, 8)]))
            br = fixed(Brace(Line(bar.get_left(), bar.get_left() + RIGHT * 10 / 8), UP, buff=0.35))
            dl = fixed(Tex(r"\Delta t = t/n", font_size=38).next_to(br, UP, buff=0.1))
            self.play(LaggedStartMap(ShowCreation, cuts, lag_ratio=0.1), GrowFromCenter(br), FadeIn(dl), run_time=b.fit(0.4))

        # 1 - alternate small x and z rotations
        with self.beat() as b:
            sl = fixed(slices(8, width=10).move_to(bar))
            self.play(FadeOut(cuts), LaggedStartMap(FadeIn, sl, lag_ratio=0.04), run_time=b.fit(0.35))
            key = fixed(VGroup(
                VGroup(Square(0.3).set_fill(X_COL, 0.85).set_stroke(width=0), Tex(r"e^{-iA\Delta t}", font_size=36)).arrange(RIGHT, buff=0.2),
                VGroup(Square(0.3).set_fill(Z_COL, 0.85).set_stroke(width=0), Tex(r"e^{-iB\Delta t}", font_size=36)).arrange(RIGHT, buff=0.2),
            ).arrange(RIGHT, buff=1.0).next_to(bar, DOWN, buff=0.9))
            prod = fixed(Tex(r"\Big(e^{-iB\Delta t}\, e^{-iA\Delta t}\Big)^{n}", font_size=60).next_to(key, DOWN, buff=0.7))
            self.play(FadeIn(key), Write(prod), run_time=b.fit(0.35))

        # 2 - Theorem 4.3
        with self.beat() as b:
            clear(self, bar, t0, t1, br, dl, sl, key, prod)
            th = fixed(Tex(r"\lim_{n\to\infty} \Big(e^{iAt/n}\, e^{iBt/n}\Big)^{n} = e^{i(A+B)t}", font_size=66)).shift(0.3 * UP)
            nm = fixed(txt(r"Theorem 4.3 (Trotter formula)", 36, ACCENT).next_to(th, UP, buff=0.7))
            cond = fixed(txt(r"$A, B$ Hermitian, \textit{even if} $[A, B] \neq 0$", 34, SOFT).next_to(th, DOWN, buff=0.7))
            box = fixed(SurroundingRectangle(th, buff=0.3).set_stroke(ACCENT, 2.5))
            self.play(FadeIn(nm), Write(th), run_time=b.fit(0.4))
            self.play(ShowCreation(box), FadeIn(cond), run_time=b.fit(0.25))

        # 3 - proof sketch
        with self.beat() as b:
            self.play(VGroup(nm, th, box, cond).animate.scale(0.6).to_edge(UP, buff=0.55).set_x(0), run_time=0.7)
            pf = fixed(VGroup(
                Tex(r"e^{iAt/n}\, e^{iBt/n} = I + \frac{i(A+B)t}{n} + O\!\left(\frac{1}{n^2}\right)", font_size=44),
                Tex(r"\Big(e^{iAt/n}\, e^{iBt/n}\Big)^{n} = \sum_{k=0}^{n} \binom{n}{k}\frac{1}{n^k}\big[i(A+B)t\big]^k + O\!\left(\frac{1}{n}\right)", font_size=44),
                Tex(r"\binom{n}{k}\frac{1}{n^k} \;\to\; \frac{1}{k!} \quad\Rightarrow\quad e^{i(A+B)t}", font_size=44),
            ).arrange(DOWN, buff=0.5).shift(0.9 * DOWN))
            for k, l in enumerate(pf):
                self.play(Write(l), run_time=b.fit(0.22))

        # 4 - Bloch: 3 steps
        with self.beat() as b:
            clear(self, nm, th, box, cond, pf)
            bloch = Bloch(frame, center=-3.3 * R[:, 0] - 0.3 * R[:, 1], r=2.1)
            exact = bloch_curve(bloch, path_exact(160), WHITE, 4)
            self.play(FadeIn(bloch.body), FadeIn(bloch.labels), ShowCreation(exact), run_time=0.9)
            el = fixed(VGroup(Line(LEFT * 0.3, RIGHT * 0.3).set_stroke(WHITE, 4), txt("exact", 30)).arrange(RIGHT, buff=0.2))
            zl = fixed(VGroup(Line(LEFT * 0.3, RIGHT * 0.3).set_stroke(ACCENT, 4), txt("Trotter steps", 30)).arrange(RIGHT, buff=0.2))
            legend = VGroup(el, zl).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([RX, 2.2, 0])
            self.play(FadeIn(legend), run_time=0.4)
            nlab = fixed(Tex(r"n = 3", font_size=60).set_color(ACCENT).move_to([RX, 0.4, 0]))
            zz = bloch_curve(bloch, path_split(3, per=40), ACCENT, 4)
            self.play(FadeIn(nlab), ShowCreation(zz), run_time=b.fit(0.6))

        # 5 - 10 and 50 steps
        with self.beat() as b:
            for n, per in ((10, 16), (50, 5)):
                new = bloch_curve(bloch, path_split(n, per=per), ACCENT, 4 if n == 10 else 3)
                nl2 = fixed(Tex(rf"n = {n}", font_size=60).set_color(ACCENT).move_to(nlab))
                self.play(FadeOut(zz), FadeTransform(nlab, nl2), run_time=0.4)
                self.play(ShowCreation(new), run_time=b.fit(0.33))
                zz, nlab = new, nl2

        # 6 - error per step: O(dt^2) from the commutator
        with self.beat() as b:
            self.play(FadeOut(Group(bloch.body, bloch.labels, exact, zz)), FadeOut(VGroup(legend, nlab)), run_time=0.7)
            st = fixed(Tex(r"e^{-iB\Delta t}\, e^{-iA\Delta t} = e^{-i(A+B)\Delta t} + \tfrac{1}{2}[A, B]\,\Delta t^2 + O(\Delta t^3)", font_size=50))
            st.shift(1.0 * UP)
            st[r"\tfrac{1}{2}[A, B]\,\Delta t^2"].set_color(ACCENT)
            lb = fixed(txt("one step", 30, SOFT).next_to(st, UP, buff=0.5))
            self.play(FadeIn(lb), Write(st), run_time=b.fit(0.5))

        # 7 - n steps: O(t^2/n)
        with self.beat() as b:
            tot = fixed(Tex(r"n \times O(\Delta t^2) = O\!\left(\frac{t^2}{n}\right)", font_size=58).next_to(st, DOWN, buff=0.9))
            hl = fixed(txt(r"double $n$ $\Rightarrow$ error halves", 36, ACCENT).next_to(tot, DOWN, buff=0.6))
            self.play(Write(tot), run_time=b.fit(0.4))
            self.play(FadeIn(hl, shift=0.1 * UP), run_time=b.fit(0.2))

        # 8 - symmetric step
        with self.beat() as b:
            clear(self, lb, st, tot, hl)
            sym = fixed(Tex(r"e^{-iA\Delta t/2}\, e^{-iB\Delta t}\, e^{-iA\Delta t/2} = e^{-i(A+B)\Delta t} + O(\Delta t^3)", font_size=50).shift(0.2 * DOWN))
            sym[r"O(\Delta t^3)"].set_color(ACCENT)
            ssl = fixed(slices(6, width=9, pattern=("a", "B", "a")).shift(1.6 * UP))
            sl_lab = fixed(txt("symmetric splitting", 32, SOFT).next_to(ssl, UP, buff=0.35))
            self.play(FadeIn(sl_lab), LaggedStartMap(FadeIn, ssl, lag_ratio=0.03), run_time=b.fit(0.3))
            self.play(Write(sym), run_time=b.fit(0.4))

        # 9 - log-log plot
        with self.beat() as b:
            clear(self, sym, ssl, sl_lab)
            rows = trotter_errors()
            W, Hh = 7.6, 4.6
            org = np.array([-3.6, -2.5, 0])
            X = lambda n: org[0] + W * np.log2(n) / 6
            Y = lambda e: org[1] + Hh * (np.log10(e) + 5) / 5
            axes = VGroup(Line(org, org + W * RIGHT), Line(org, org + Hh * UP)).set_stroke(GREY_B, 2)
            ticks = VGroup()
            for n in (1, 2, 4, 8, 16, 32, 64):
                ticks.add(Line([X(n), org[1], 0], [X(n), org[1] - 0.1, 0]).set_stroke(GREY_B, 2),
                          Tex(str(n), font_size=28).set_color(SOFT).move_to([X(n), org[1] - 0.35, 0]))
            for p in range(-5, 1):
                ticks.add(Line([org[0], Y(10.0 ** p), 0], [org[0] - 0.1, Y(10.0 ** p), 0]).set_stroke(GREY_B, 2),
                          Tex(rf"10^{{{p}}}", font_size=28).set_color(SOFT).move_to([org[0] - 0.55, Y(10.0 ** p), 0]))
            xl = txt(r"steps $n$", 30, SOFT).move_to([org[0] + W / 2, org[1] - 0.85, 0])
            yl = txt(r"error", 30, SOFT).move_to([org[0], org[1] + Hh + 0.4, 0])
            plot = fixed(VGroup(axes, ticks, xl, yl))

            def series(idx, col):
                pts = [np.array([X(r[0]), Y(r[idx]), 0]) for r in rows]
                ln = VMobject().set_points_as_corners(pts).set_stroke(col, 4)
                ds = VGroup(*[Dot(p, radius=0.08).set_fill(col, 1) for p in pts])
                return fixed(VGroup(ln, ds))
            s1, s2 = series(1, X_COL), series(2, ACCENT2)
            k1 = fixed(txt(r"simple: slope $-1$", 32, X_COL).move_to([X(8), Y(rows[3][1]) + 0.55, 0]))
            k2 = fixed(txt(r"symmetric: slope $-2$", 32, ACCENT2).move_to([X(8) - 0.9, Y(rows[3][2]) - 0.75, 0]))
            self.play(FadeIn(plot), run_time=0.8)
            self.play(ShowCreation(s1[0]), FadeIn(s1[1]), FadeIn(k1), run_time=b.fit(0.3))
            self.play(ShowCreation(s2[0]), FadeIn(s2[1]), FadeIn(k2), run_time=b.fit(0.3))

        # 10 - n = 64
        with self.beat() as b:
            r64 = rows[-1]
            h1 = fixed(Circle(radius=0.22).set_stroke(X_COL, 3).move_to([X(64), Y(r64[1]), 0]))
            h2 = fixed(Circle(radius=0.22).set_stroke(ACCENT2, 3).move_to([X(64), Y(r64[2]), 0]))
            v = fixed(VGroup(Tex(rf"n = 64:", font_size=36),
                             Tex(rf"{r64[1]:.3f} \approx 1\%", font_size=36).set_color(X_COL),
                             Tex(rf"{r64[2]:.1e}".replace("e-05", r"\times 10^{-5}") + r" < 10^{-4}", font_size=36).set_color(ACCENT2))
                      .arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([X(16) + 0.6, Y(1.0) - 0.2, 0]))
            self.play(ShowCreation(h1), ShowCreation(h2), run_time=b.fit(0.3))
            self.play(FadeIn(v), run_time=b.fit(0.3))

        # 11 - budget
        with self.beat() as b:
            clear(self, plot, s1, s2, k1, k2, h1, h2, v)
            bud = fixed(VGroup(
                txt(r"steps needed for accuracy $\epsilon$:", 36, SOFT),
                Tex(r"\text{simple:}\quad n \propto \frac{1}{\epsilon}", font_size=56).set_color(X_COL),
                Tex(r"\text{symmetric:}\quad n \propto \frac{1}{\sqrt{\epsilon}}", font_size=56).set_color(ACCENT2),
            ).arrange(DOWN, buff=0.55).shift(0.1 * DOWN))
            ex = fixed(txt(r"$\epsilon = 10^{-4}$: $\sim 10^4$ vs $\sim 10^2$ steps (up to constants)", 30, SOFT).next_to(bud, DOWN, buff=0.6))
            self.play(FadeIn(bud[0]), run_time=0.5)
            self.play(Write(bud[1]), run_time=b.fit(0.25))
            self.play(Write(bud[2]), run_time=b.fit(0.25))
            self.play(FadeIn(ex), run_time=0.5)

        # 12 - the algorithm
        with self.beat() as b:
            clear(self, bud, ex)
            ttl = txt(r"\textbf{Algorithm: quantum simulation}", 38, ACCENT)
            ins = VGroup(
                txt(r"\textbf{Inputs:}\ \ $H = \sum_k H_k$ (local terms),\ \ $|\psi_0\rangle$,\ \ time $t_f$,\ \ accuracy $\delta$", 30),
                txt(r"\textbf{Procedure:}\ \ choose $\Delta t$ for accuracy $\delta$;\ build a circuit $U_{\Delta t}$ for one step", 30),
                txt(r"\qquad $|\tilde\psi_{j+1}\rangle = U_{\Delta t}\,|\tilde\psi_j\rangle$,\ \ repeat until $j\,\Delta t = t_f$", 30),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            outs = VGroup(
                txt(r"\textbf{Output:}\ \ $|\tilde\psi(t_f)\rangle$ with\ \ $\big|\langle\tilde\psi(t_f)|\,e^{-iHt_f}|\psi_0\rangle\big|^2 \geq 1 - \delta$", 30),
                txt(r"\textbf{Cost:}\ \ $\mathrm{poly}(1/\delta)$ operations", 30),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            body = VGroup(ttl, ins, outs).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
            body.set_max_width(12.2).move_to(0.1 * DOWN)
            pan = panel(body, buff=0.4, color=ACCENT)
            ref = txt(r"after Nielsen \& Chuang, \S4.7.2", 24, GREY_C).next_to(pan, DOWN, buff=0.2).align_to(pan, RIGHT)
            fixed(ttl, ins, outs, pan, ref)
            self.play(FadeIn(pan), FadeIn(ttl), FadeIn(ref), run_time=0.7)
            self.play(LaggedStartMap(FadeIn, ins, shift=0.1 * RIGHT, lag_ratio=0.5), run_time=b.fit(0.6))

        # 13 - output and cost
        with self.beat() as b:
            self.play(LaggedStartMap(FadeIn, outs, shift=0.1 * RIGHT, lag_ratio=0.5), run_time=b.fit(0.5))
        self.play(FadeOut(VGroup(hd, pan, ttl, ins, outs, ref)), run_time=0.6)
