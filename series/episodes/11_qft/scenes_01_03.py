"""Video 11 - Title, Part 1 (why Fourier), Part 2 (the DFT), Part 3 (the QFT and its product form).

Render with:  bash make.sh 11 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v11_common import *
from qilib.narrated import NarratedScene

FREQS = [(1, 1.0, Z_COL), (3, 0.6, ACCENT2), (5, 0.35, ACCENT)]     # (frequency, amplitude, colour)


def wave(x0, x1, y, amp_scale, comps, color, width=4, T=2.0):
    xs = np.linspace(0, T, 400)
    ys = sum(a * np.sin(TAU * f * xs) for f, a, _ in comps)
    pts = [np.array([x0 + (x1 - x0) * t / T, y + amp_scale * v, 0]) for t, v in zip(xs, ys)]
    return VMobject().set_points_smoothly(pts).set_stroke(color, width)


def roots_circle(N, r=1.8, labels=True):
    circ = Circle(radius=r).set_stroke(GREY_B, 2)
    axes = VGroup(Line(LEFT * (r + 0.4), RIGHT * (r + 0.4)), Line(DOWN * (r + 0.4), UP * (r + 0.4))).set_stroke(GREY_D, 1.5)
    pts = VGroup(*[Dot(r * np.array([np.cos(TAU * j / N), np.sin(TAU * j / N), 0]), radius=0.1).set_fill(phase_color(j / N), 1)
                   for j in range(N)])
    labs = VGroup()
    if labels:
        for j in range(N):
            s = "1" if j == 0 else (r"\omega" if j == 1 else rf"\omega^{j}")
            d = np.array([np.cos(TAU * j / N), np.sin(TAU * j / N), 0])
            labs.add(Tex(s, font_size=30).move_to((r + 0.42) * d))
    return VGroup(axes, circ, pts, labs)


# =========================================================================== Title
class V11_00_Title(Scene):
    def construct(self):
        title = txt(r"The Quantum Fourier Transform", 76)
        sub = txt(r"phase estimation $\cdot$ order finding $\cdot$ factoring", 36, SOFT)
        clocks = VGroup(*[phase_clock(0.5, ticks=2 ** (k + 1), color=c) for k, c in enumerate((Z_COL, ACCENT2, ACCENT))]).arrange(RIGHT, buff=0.8)
        content = VGroup(title, sub, clocks).arrange(DOWN, buff=0.55)
        tag = txt(r"Qubit Ink $\cdot$ Video 11", 28, GREY_C).to_corner(DL, buff=0.35)
        logo = ImageMobject(LOGO_FILE, height=1.4) if os.path.exists(LOGO_FILE) else None
        if logo is not None:
            logo.next_to(content, UP, buff=0.35)
            Group(logo, content).center()
            self.play(FadeIn(logo, scale=0.85), run_time=0.8)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(sub, shift=0.2 * UP), FadeIn(tag), LaggedStartMap(FadeIn, clocks, lag_ratio=0.2), run_time=1.0)
        for j in range(1, 5):
            self.play(*[set_hand(c, j / 2 ** (k + 1)) for k, c in enumerate(clocks)], run_time=0.55)
        self.wait(0.4)
        out = [title, sub, clocks, tag] + ([logo] if logo is not None else [])
        self.play(*map(FadeOut, out), run_time=0.8)


# =========================================================================== Part 1
class V11_01_Intro(NarratedScene):
    AUDIO_KEY = "part1"

    def construct(self):
        add_logo(self)

        # 0 - callback to Video 10
        with self.beat() as b:
            xs = np.linspace(-4, 4, 300)
            base = Line(LEFT * 4.2, RIGHT * 4.2).set_stroke(GREY_B, 2).shift(0.6 * DOWN)
            pk = VMobject().set_points_smoothly([[x, -0.6 + 1.6 * np.exp(-(x + 1.5) ** 2), 0] for x in xs]).set_stroke(Z_COL, 3)
            pk.set_fill(Z_COL, 0.25)
            bar = Rectangle(width=0.25, height=1.3).set_fill(GREY_D, 0.9).set_stroke(GREY_B, 1).move_to([0.6, 0.05, 0])
            prev = txt(r"Video 10: a QFT switched a particle between position and momentum", 30, SOFT).to_edge(UP, buff=1.2)
            q = VGroup(gate_box(r"\mathrm{QFT}", color=ACCENT2, size=1.0, font_size=34)).move_to([3.0, 1.3, 0])
            self.play(FadeIn(prev), ShowCreation(base), FadeIn(bar), FadeIn(pk), run_time=b.fit(0.3))
            self.play(FadeIn(q, scale=0.7), run_time=0.6)
            now = txt(r"This video: the quantum Fourier transform itself", 40, ACCENT).to_edge(DOWN, buff=1.1)
            self.play(Write(now), run_time=b.fit(0.3))

        # 1 - which frequencies?
        with self.beat() as b:
            clear(self, base, pk, bar, prev, q, now)
            ax = Line(LEFT * 6, RIGHT * 6).set_stroke(GREY_D, 1.5).shift(0.3 * UP)
            sig = wave(-6, 6, 0.3, 1.0, FREQS, WHITE, 4)
            ques = txt(r"which frequencies is it made of?", 40, ACCENT).to_edge(DOWN, buff=1.2)
            self.play(FadeIn(ax), ShowCreation(sig), run_time=b.fit(0.5), rate_func=linear)
            self.play(FadeIn(ques, shift=0.1 * UP), run_time=b.fit(0.2))

        # 2 - decompose into three waves, then the spectrum
        with self.beat() as b:
            self.play(FadeOut(ques), VGroup(ax, sig).animate.scale([0.55, 0.75, 1]).move_to([-3.2, 2.2, 0]), run_time=0.8)
            comps = VGroup()
            for k, (f, a, c) in enumerate(FREQS):
                y = 0.55 - 1.35 * k
                comps.add(wave(-6.4, -0.0, y, 0.75, [(f, a, c)], c, 3.5, T=2.0))
            plus = VGroup(*[Tex("+", font_size=36).set_color(GREY_B).move_to([-6.8, 0.55 - 1.35 * k - 0.67, 0]) for k in range(2)])
            self.play(*[TransformFromCopy(sig, cmp) for cmp in comps], FadeIn(plus), run_time=b.fit(0.35))
            # spectrum
            org = np.array([1.4, -2.6, 0])
            sax = VGroup(Line(org, org + 5.4 * RIGHT), Line(org, org + 4.2 * UP)).set_stroke(GREY_B, 2)
            ticks = VGroup(*[Tex(str(f), font_size=28).set_color(SOFT).move_to(org + (0.8 * f) * RIGHT + 0.35 * DOWN) for f in range(1, 7)])
            fl = txt("frequency", 28, SOFT).next_to(sax[0], DOWN, buff=0.55)
            al = txt("strength", 28, SOFT).next_to(sax[1], UP, buff=0.15)
            bars = VGroup(*[Rectangle(width=0.45, height=3.6 * a).set_stroke(width=0).set_fill(c, 0.9)
                            .move_to(org + 0.8 * f * RIGHT + 1.8 * a * UP) for f, a, c in FREQS])
            self.play(FadeIn(sax), FadeIn(ticks), FadeIn(fl), FadeIn(al), run_time=0.6)
            self.play(*[TransformFromCopy(c, bb) for c, bb in zip(comps, bars)], run_time=b.fit(0.35))

        # 3 - where Fourier ideas appear
        with self.beat() as b:
            clear(self, ax, sig, comps, plus, sax, ticks, fl, al, bars)
            img = VGroup(*[Square(0.28).set_stroke(width=0).set_fill(GREY_B, float(o)) for o in np.random.default_rng(2).uniform(0.15, 0.9, 25)]).arrange_in_grid(5, 5, buff=0.03)
            snd = wave(-1.2, 1.2, 0, 0.35, [(2, 1, WHITE), (5, 0.4, WHITE)], Y_COL, 3, T=1.0)
            pde = Tex(r"\frac{\partial u}{\partial t} = \frac{\partial^2 u}{\partial x^2}", font_size=48)
            cards = VGroup()
            for icon, lab in ((VGroup(snd, img).arrange(RIGHT, buff=0.4), "audio \\& image compression"),
                              (wave(-1.4, 1.4, 0, 0.5, FREQS, ACCENT2, 3, T=1.0), "signal processing"),
                              (pde, "differential equations")):
                box = RoundedRectangle(width=3.9, height=3.0, corner_radius=0.18).set_stroke(GREY_D, 1.5).set_fill(GATE_FILL, 0.9)
                icon.set_max_width(3.2).move_to(box.get_center() + 0.35 * UP)
                l = txt(lab, 30).next_to(box.get_bottom(), UP, buff=0.35)
                cards.add(VGroup(box, icon, l))
            cards.arrange(RIGHT, buff=0.35)
            self.play(LaggedStartMap(FadeIn, cards, shift=0.2 * UP, lag_ratio=0.3), run_time=b.fit(0.7))

        # 4 - the quantum version drives factoring
        with self.beat() as b:
            clear(self, cards)
            q = gate_box(r"\mathrm{QFT}", color=ACCENT2, size=1.3, font_size=44).move_to(LEFT * 4)
            a1 = Arrow(LEFT * 3.1, LEFT * 0.9, thickness=4).set_color(GREY_B)
            pe = txt("phase estimation", 34).move_to(RIGHT * 0.3 + 0.0 * UP)
            a2 = Arrow(RIGHT * 2.0, RIGHT * 3.6, thickness=4).set_color(GREY_B)
            fac = Tex(r"N = p \times q", font_size=56).set_color(ACCENT).move_to(RIGHT * 5.0)
            fl = txt("factoring", 30, SOFT).next_to(fac, DOWN, buff=0.3)
            self.play(FadeIn(q, scale=0.8), run_time=b.fit(0.2))
            self.play(GrowArrow(a1), FadeIn(pe), run_time=b.fit(0.25))
            self.play(GrowArrow(a2), Write(fac), FadeIn(fl), run_time=b.fit(0.3))

        # 5 - the hook
        with self.beat() as b:
            clear(self, q, a1, pe, a2, fac, fl)
            qq = txt(r"Why should a quantum computer care about frequencies?", 44).shift(1.4 * UP)
            chain = VGroup(txt("frequencies", 40, Z_COL), Tex(r"\longrightarrow", font_size=50),
                           txt("hidden periods", 40, ACCENT2), Tex(r"\longrightarrow", font_size=50),
                           txt("factoring", 40, ACCENT)).arrange(RIGHT, buff=0.35).shift(0.5 * DOWN)
            self.play(Write(qq), run_time=b.fit(0.3))
            self.play(LaggedStartMap(FadeIn, chain, shift=0.15 * RIGHT, lag_ratio=0.35), run_time=b.fit(0.45))

        # 6 - the plan
        with self.beat() as b:
            clear(self, qq, chain)
            head = txt(r"Plan", 48).to_edge(UP, buff=0.8)
            items = [r"The discrete Fourier transform", r"The quantum Fourier transform",
                     r"Its circuit: only $\sim n^2$ gates", r"Phase estimation", r"Order finding and factoring"]
            lst = VGroup(*[txt(rf"{k + 1}.\ \ {s}", 38) for k, s in enumerate(items)]).arrange(DOWN, buff=0.36, aligned_edge=LEFT)
            lst.next_to(head, DOWN, buff=0.6)
            self.play(FadeIn(head), run_time=0.5)
            for k, it in enumerate(lst):
                self.play(FadeIn(it, shift=0.15 * RIGHT), run_time=b.fit(0.15))
        self.play(FadeOut(VGroup(head, lst)), run_time=0.6)


# =========================================================================== Part 2
class V11_02_DFT(NarratedScene):
    AUDIO_KEY = "part2"

    def construct(self):
        add_logo(self)
        N = 8

        # 0 - lists in, lists out
        with self.beat() as b:
            hd = header(self, r"1.\ The discrete Fourier transform")
            xs = boxes_row([rf"x_{j}" for j in range(N)], Z_COL).shift(1.6 * UP)
            ys = boxes_row([rf"y_{k}" for k in range(N)], ACCENT).shift(1.6 * DOWN)
            arr = Arrow(xs.get_bottom() + 0.1 * DOWN, ys.get_top() + 0.1 * UP, thickness=4).set_color(GREY_B)
            lab = txt("DFT", 34, ACCENT2).next_to(arr, RIGHT, buff=0.3)
            self.play(LaggedStartMap(FadeIn, xs, lag_ratio=0.08), run_time=b.fit(0.3))
            self.play(GrowArrow(arr), FadeIn(lab), LaggedStartMap(FadeIn, ys, lag_ratio=0.08), run_time=b.fit(0.35))

        # 1 - the formula; every input feeds every output
        with self.beat() as b:
            form = Tex(r"y_k = \frac{1}{\sqrt{N}} \sum_{j=0}^{N-1} x_j\, e^{2\pi i\, jk/N}", font_size=54).to_edge(UP, buff=0.9)
            form[r"e^{2\pi i\, jk/N}"].set_color(ACCENT2)
            self.play(FadeOut(hd), VGroup(xs, ys, arr, lab).animate.shift(0.6 * DOWN), run_time=0.5)
            self.play(Write(form), run_time=b.fit(0.35))
            fan = VGroup(*[Line(x.get_bottom(), ys[3].get_top()).set_stroke(ACCENT2, 2, opacity=0.8) for x in xs])
            self.play(FadeOut(arr), FadeOut(lab), LaggedStartMap(ShowCreation, fan, lag_ratio=0.08), Indicate(ys[3], color=ACCENT), run_time=b.fit(0.35))

        # 2 - roots of unity
        with self.beat() as b:
            clear(self, xs, ys, fan)
            rc = roots_circle(N, r=2.0).shift(2.6 * LEFT + 0.4 * DOWN)
            w = Tex(r"\omega = e^{2\pi i/8}", font_size=50).move_to([3.4, 0.6, 0])
            note = txt("one eighth of a turn apart", 32, SOFT).next_to(w, DOWN, buff=0.4)
            self.play(form.animate.scale(0.75).to_edge(UP, buff=0.5), FadeIn(rc[0]), ShowCreation(rc[1]), run_time=0.7)
            self.play(LaggedStartMap(FadeIn, rc[2], scale=0.4, lag_ratio=0.15), LaggedStartMap(FadeIn, rc[3], lag_ratio=0.15), run_time=b.fit(0.45))
            self.play(Write(w), FadeIn(note), run_time=b.fit(0.2))

        # 3 - the matrix: row k winds k times
        with self.beat() as b:
            clear(self, rc, w, note)
            cell = 0.62
            grid = VGroup()
            for k in range(N):
                for j in range(N):
                    sq = Square(cell).set_stroke(GREY_D, 1).set_fill(GATE_FILL, 1)
                    sq.move_to([(j - 3.5) * cell, (3.5 - k) * cell, 0])
                    grid.add(VGroup(sq, phase_arrow(j * k / N, 0.22).move_to(sq)))
            grid.shift(1.6 * LEFT + 0.55 * DOWN)
            rl = VGroup(*[Tex(str(k), font_size=26).set_color(SOFT).next_to(grid[k * N], LEFT, buff=0.2) for k in range(N)])
            jl = VGroup(*[Tex(str(j), font_size=26).set_color(SOFT).next_to(grid[j], UP, buff=0.15) for j in range(N)])
            rl.add(Tex(r"k", font_size=32).set_color(ACCENT).next_to(rl, LEFT, buff=0.25))
            jl.add(Tex(r"j", font_size=32).set_color(Z_COL).next_to(jl, LEFT, buff=0.3))
            self.play(LaggedStartMap(FadeIn, grid, lag_ratio=0.01), FadeIn(rl), FadeIn(jl), run_time=b.fit(0.3))
            side = VGroup(Tex(r"\omega^{jk}", font_size=56), txt(r"row $k$: $k$ turns", 34, ACCENT),
                          txt("each row: one pure frequency", 30, SOFT)).arrange(DOWN, buff=0.35).move_to([4.6, 0.0, 0])
            self.play(FadeIn(side[0]), run_time=0.4)
            for k in (1, 2):
                hl = SurroundingRectangle(VGroup(*grid[k * N:(k + 1) * N]), buff=0.04).set_stroke(ACCENT, 3)
                self.play(ShowCreation(hl), *[Indicate(g[1], scale_factor=1.3, color=ACCENT) for g in grid[k * N:(k + 1) * N]],
                          run_time=b.fit(0.2))
                self.play(FadeOut(hl), run_time=0.3)
            self.play(FadeIn(side[1:]), run_time=0.5)

        # 4 - N = 4 matrix
        with self.beat() as b:
            clear(self, grid, rl, jl, side)
            m4 = Tex(r"F_4 = \frac{1}{2}\begin{pmatrix} 1 & 1 & 1 & 1 \\ 1 & i & -1 & -i \\ 1 & -1 & 1 & -1 \\ 1 & -i & -1 & i \end{pmatrix}",
                     font_size=60).shift(0.5 * UP)
            inv = Tex(r"\text{inverse: } x_j = \frac{1}{\sqrt{N}} \sum_{k} y_k\, e^{-2\pi i\, jk/N}", font_size=42).next_to(m4, DOWN, buff=0.6)
            inv[r"-2\pi i"].set_color(X_COL)
            self.play(Write(m4), run_time=b.fit(0.45))
            self.play(FadeIn(inv, shift=0.1 * UP), run_time=b.fit(0.3))

        # 5 - a periodic input
        with self.beat() as b:
            clear(self, m4, inv, form)
            x = np.zeros(16); x[[1, 5, 9, 13]] = 0.5
            y = np.abs(qft_matrix(16) @ x)
            base_in = Line([-6.2, 0.7, 0], [-0.4, 0.7, 0]).set_stroke(GREY_B, 2)
            st_in = stems(x, -6.0, -0.6, 0.7, 2.0, Z_COL, vmax=0.5)
            ti = txt(r"input $x_j$: period 4", 32, Z_COL).next_to(base_in, UP, buff=2.4)
            jl = VGroup(*[Tex(str(j), font_size=22).set_color(SOFT).next_to(st_in[j][0].get_start(), DOWN, buff=0.12) for j in range(16)])
            self.play(ShowCreation(base_in), FadeIn(ti), FadeIn(jl), run_time=0.6)
            self.play(LaggedStartMap(FadeIn, st_in, lag_ratio=0.05), run_time=b.fit(0.4))
            br = VGroup(*[ArcBetweenPoints(st_in[a][0].get_end() + 0.15 * UP, st_in[a + 4][0].get_end() + 0.15 * UP, angle=-PI / 3)
                          .set_stroke(ACCENT, 2) for a in (1, 5, 9)])
            self.play(LaggedStartMap(ShowCreation, br, lag_ratio=0.3), run_time=b.fit(0.25))

        # 6 - comb of peaks
        with self.beat() as b:
            base_out = Line([0.6, 0.7, 0], [6.4, 0.7, 0]).set_stroke(GREY_B, 2)
            st_out = stems(y, 0.8, 6.2, 0.7, 2.0, ACCENT, vmax=0.5)
            to = txt(r"output $|y_k|$: peaks every $16/4 = 4$", 32, ACCENT).next_to(base_out, UP, buff=2.4)
            kl = VGroup(*[Tex(str(k), font_size=22).set_color(SOFT).next_to(st_out[k][0].get_start(), DOWN, buff=0.12) for k in range(16)])
            arr = Arrow([-0.4, 1.7, 0], [0.6, 1.7, 0], thickness=4, buff=0).set_color(ACCENT2)
            self.play(GrowArrow(arr), ShowCreation(base_out), FadeIn(to), FadeIn(kl), run_time=0.7)
            self.play(LaggedStartMap(FadeIn, st_out, lag_ratio=0.05), run_time=b.fit(0.35))
            msg = txt(r"a period in the input $\Rightarrow$ a comb of peaks in the output", 36).move_to([0, -1.7, 0])
            self.play(FadeIn(msg, shift=0.1 * UP), run_time=b.fit(0.25))

        # 7 - classical cost
        with self.beat() as b:
            clear(self, base_in, st_in, ti, jl, br, base_out, st_out, to, kl, arr, msg)
            fft = Tex(r"\text{FFT: } \sim N \log_2 N \;=\; n\,2^{n} \text{ operations} \qquad (N = 2^n)", font_size=48).shift(1.6 * UP)
            rows = VGroup(*[VGroup(Tex(rf"n = {n}", font_size=40).set_color(SOFT), Tex(v, font_size=40))
                            for n, v in ((10, r"\approx 1.0 \times 10^{4}"), (20, r"\approx 2.1 \times 10^{7}"), (30, r"\approx 3.2 \times 10^{10}"))])
            for r in rows:
                r.arrange(RIGHT, buff=0.8)
            rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT).next_to(fft, DOWN, buff=0.7)
            ex = txt(r"still exponential in the number of bits $n$", 36, X_COL).next_to(rows, DOWN, buff=0.6)
            self.play(Write(fft), run_time=b.fit(0.3))
            self.play(LaggedStartMap(FadeIn, rows, lag_ratio=0.3), run_time=b.fit(0.3))
            self.play(FadeIn(ex), run_time=b.fit(0.15))
        self.play(FadeOut(VGroup(fft, rows, ex)), run_time=0.6)


# =========================================================================== Part 3
class V11_03_QFT(NarratedScene):
    AUDIO_KEY = "part3"

    def construct(self):
        add_logo(self)

        # 0 - definition on a basis state
        with self.beat() as b:
            hd = header(self, r"2.\ The quantum Fourier transform")
            d = Tex(r"|j\rangle \;\longmapsto\; \frac{1}{\sqrt{N}} \sum_{k=0}^{N-1} e^{2\pi i\, jk/N}\, |k\rangle", font_size=62).shift(1.6 * UP)
            self.play(Write(d), run_time=b.fit(0.35))
            # one basis state |j=1> -> 8 amplitudes with phases
            left = VGroup(*[Rectangle(width=0.32, height=(1.6 if k == 1 else 0.02)).set_stroke(width=0).set_fill(Z_COL, 0.9) for k in range(8)])
            left.arrange(RIGHT, buff=0.12, aligned_edge=DOWN).move_to([-4.0, -1.3, 0], aligned_edge=DOWN)
            right = VGroup(*[VGroup(Rectangle(width=0.32, height=0.57).set_stroke(width=0).set_fill(phase_color(k / 8), 0.9),
                                    phase_arrow(k / 8, 0.2, color=WHITE, thickness=2)) for k in range(8)])
            for r in right:
                r[1].next_to(r[0], UP, buff=0.2)
            right.arrange(RIGHT, buff=0.12, aligned_edge=DOWN).move_to([3.0, -1.3, 0], aligned_edge=DOWN)
            ll = Tex(r"|1\rangle", font_size=40).next_to(left, DOWN, buff=0.3)
            rl = txt(r"equal size, phases $e^{2\pi i k/8}$", 30, SOFT).next_to(right, DOWN, buff=0.3)
            arr = Arrow(left.get_right() + 0.4 * RIGHT + 0.5 * UP, right.get_left() + 0.4 * LEFT + 0.5 * UP, thickness=4).set_color(ACCENT2)
            self.play(FadeIn(left), FadeIn(ll), run_time=0.5)
            self.play(GrowArrow(arr), LaggedStartMap(FadeIn, right, lag_ratio=0.1), FadeIn(rl), run_time=b.fit(0.4))

        # 1 - general state, unitarity
        with self.beat() as b:
            clear(self, left, right, ll, rl, arr)
            self.play(d.animate.scale(0.8).to_edge(UP, buff=0.9), run_time=0.5)
            g = Tex(r"\sum_{j} x_j\,|j\rangle \;\longmapsto\; \sum_{k} y_k\,|k\rangle, \qquad y = \mathrm{DFT}(x)", font_size=52).shift(0.1 * DOWN)
            u = Tex(r"F^\dagger F = I \;\Rightarrow\; \text{a valid quantum operation}", font_size=44).set_color(ACCENT2).next_to(g, DOWN, buff=0.8)
            self.play(Write(g), run_time=b.fit(0.4))
            self.play(FadeIn(u, shift=0.1 * UP), run_time=b.fit(0.25))

        # 2 - sign convention
        with self.beat() as b:
            clear(self, d, g, u)
            c1 = Tex(r"e^{+2\pi i\, jk/N}", font_size=56).set_color(ACCENT2)
            c2 = Tex(r"e^{-2\pi i\, jk/N}", font_size=56).set_color(X_COL)
            row = VGroup(VGroup(c1, txt("this video", 28, SOFT)).arrange(DOWN, buff=0.25),
                         Tex(r"\longleftrightarrow", font_size=56),
                         VGroup(c2, txt("some other fields", 28, SOFT)).arrange(DOWN, buff=0.25)).arrange(RIGHT, buff=0.8).shift(0.2 * DOWN)
            n = txt(r"only swaps the transform and its inverse", 34).next_to(row, DOWN, buff=0.7)
            self.play(FadeIn(row), run_time=b.fit(0.35))
            self.play(FadeIn(n), run_time=b.fit(0.2))

        # 3 - one qubit: the Hadamard
        with self.beat() as b:
            clear(self, row, n)
            h = Tex(r"N = 2:\quad F_2 = \frac{1}{\sqrt 2}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix} = H", font_size=64)
            h["H"][-1].set_color(ACCENT)
            self.play(Write(h), run_time=b.fit(0.55))

        # 4 - binary notation and binary fractions
        with self.beat() as b:
            self.play(h.animate.scale(0.55).to_corner(UR, buff=0.5).shift(0.25 * DOWN), run_time=0.6)
            b1 = Tex(r"j = j_1 j_2 \cdots j_n = j_1 2^{n-1} + j_2 2^{n-2} + \cdots + j_n 2^{0}", font_size=48).shift(1.3 * UP)
            b2 = Tex(r"0.j_l j_{l+1}\cdots j_m = \frac{j_l}{2} + \frac{j_{l+1}}{4} + \cdots + \frac{j_m}{2^{m-l+1}}", font_size=48).next_to(b1, DOWN, buff=0.6)
            ex = Tex(r"\text{e.g. } j = 5 = 101_2, \qquad 0.101_2 = \tfrac12 + \tfrac18 = 0.625", font_size=42).set_color(SOFT).next_to(b2, DOWN, buff=0.6)
            self.play(Write(b1), run_time=b.fit(0.3))
            self.play(Write(b2), run_time=b.fit(0.35))
            self.play(FadeIn(ex), run_time=0.6)

        # 5 - the product formula
        with self.beat() as b:
            clear(self, b1, b2, ex, h)
            pf = Tex(r"|j_1\cdots j_n\rangle \;\longmapsto\; \frac{\big(|0\rangle + e^{2\pi i\,0.j_n}|1\rangle\big)"
                     r"\big(|0\rangle + e^{2\pi i\,0.j_{n-1}j_n}|1\rangle\big)\cdots"
                     r"\big(|0\rangle + e^{2\pi i\,0.j_1 j_2\cdots j_n}|1\rangle\big)}{2^{n/2}}", font_size=42).shift(0.8 * UP)
            pf.set_max_width(13.2)
            note = txt(r"a product state: \textit{no entanglement}", 40, ACCENT).next_to(pf, DOWN, buff=0.9)
            self.play(Write(pf), run_time=b.fit(0.55))
            self.play(FadeIn(note, shift=0.1 * UP), run_time=b.fit(0.2))

        # 6 - which bits feed which qubit
        with self.beat() as b:
            self.play(FadeOut(note), run_time=0.4)
            parts = [r"e^{2\pi i\,0.j_n}", r"e^{2\pi i\,0.j_{n-1}j_n}", r"e^{2\pi i\,0.j_1 j_2\cdots j_n}"]
            cols = [Z_COL, ACCENT2, ACCENT]
            labs = ["qubit 1: last bit", "qubit 2: last two bits", r"qubit $n$: all bits"]
            braces = VGroup()
            for p, c, l in zip(parts, cols, labs):
                pf[p].set_color(c)
                br = Brace(pf[p], UP, buff=0.15).set_color(c)
                braces.add(VGroup(br, txt(l, 26, c).next_to(br, UP, buff=0.1)))
            for br in braces:
                self.play(GrowFromCenter(br[0]), FadeIn(br[1]), run_time=b.fit(0.22))

        # 7 - phase clocks: j = 0..3
        with self.beat() as b:
            self.play(FadeOut(braces), pf.animate.scale(0.8).to_edge(UP, buff=0.9), run_time=0.6)
            fr = [r"0.j_3", r"0.j_2 j_3", r"0.j_1 j_2 j_3"]
            clocks = VGroup(*[phase_clock(0.95, ticks=2 ** (k + 1), color=c, label=rf"\text{{qubit {k + 1}: }} {f}", label_size=32)
                              for k, (c, f) in enumerate(zip(cols, fr))]).arrange(RIGHT, buff=1.2).shift(0.6 * DOWN)
            step = VGroup(*[txt(s, 26, SOFT).next_to(c[0], UP, buff=0.2) for s, c in zip((r"$+\frac12$ turn", r"$+\frac14$ turn", r"$+\frac18$ turn"), clocks)])
            jt = ValueTracker(0)
            counter = always_redraw(lambda: Tex(rf"j = {int(jt.get_value())} = {format(int(jt.get_value()), '03b')}_2", font_size=48)
                                    .set_color(WHITE).move_to([0, -3.1, 0]))
            self.play(FadeIn(clocks), FadeIn(step), FadeIn(counter), run_time=0.7)
            for j in range(1, 4):
                self.play(jt.animate.set_value(j), *[set_hand(c, j / 2 ** (k + 1)) for k, c in enumerate(clocks)], run_time=b.fit(0.22))

        # 8 - j = 4..7: binary counting with angles
        with self.beat() as b:
            for j in range(4, 8):
                self.play(jt.animate.set_value(j), *[set_hand(c, j / 2 ** (k + 1)) for k, c in enumerate(clocks)], run_time=b.fit(0.17))
            msg = txt(r"counting in binary, with angles instead of bits", 34, ACCENT).move_to([0, 2.0, 0])
            self.play(FadeOut(step), FadeIn(msg), run_time=b.fit(0.2))

        # 9 - towards a circuit
        with self.beat() as b:
            self.remove(counter)
            clear(self, clocks, msg, pf)
            t1 = txt(r"give each qubit its phase, one qubit at a time", 42).shift(1.0 * UP)
            mini = build_circuit(3, [("g", 0, "H"), ("cu", {1: 1}, 0, "R_2"), ("cu", {2: 1}, 0, "R_3"), ("g", 1, "H"),
                                     ("cu", {2: 1}, 1, "R_2"), ("g", 2, "H")], step=0.95, gap=0.8, font_size=28).shift(1.4 * DOWN)
            self.play(Write(t1), run_time=b.fit(0.4))
            self.play(ShowCreation(mini[0]), LaggedStartMap(FadeIn, mini[1], lag_ratio=0.2), run_time=b.fit(0.35))
        self.play(FadeOut(VGroup(hd, t1, mini)), run_time=0.6)
