"""Video 12 - Part 7 (quantum counting), Part 8 (limits, uses, recap, next).

Render with:  bash make.sh 12 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v12_common import *
from qilib.narrated import NarratedScene


# =========================================================================== Part 7
class V12_07_Counting(NarratedScene):
    AUDIO_KEY = "part7"

    def construct(self):
        add_logo(self)
        N, M, t = 16, 3, 6
        th = 2 * half_angle(N, M)

        # 0 - the gap
        with self.beat() as b:
            hd = header(self, r"6.\ Quantum counting")
            f = Tex(r"\text{steps} \approx \frac{\pi}{4}\sqrt{\frac{N}{M}}", font_size=72).shift(0.9 * UP)
            f["M"].set_color(SOL)
            q = Tex(r"M = \; ?", font_size=84).set_color(SOL).next_to(f, DOWN, buff=0.9)
            self.play(Write(f), run_time=b.fit(0.4))
            self.play(Write(q), run_time=b.fit(0.2))

        # 1 - eigenvalues on the unit circle
        with self.beat() as b:
            self.play(FadeOut(f), FadeOut(q), run_time=0.5)
            o, r = np.array([-3.3, -0.4, 0]), 2.3
            circ = Circle(radius=r).move_to(o).set_stroke(GREY_B, 2)
            ax = VGroup(Line(o + (r + 0.5) * LEFT, o + (r + 0.5) * RIGHT), Line(o + (r + 0.5) * DOWN, o + (r + 0.5) * UP)).set_stroke(GREY_D, 2)
            a = ValueTracker(0.001)
            P = lambda s, k=1.0: o + k * r * np.array([np.cos(a.get_value()), s * np.sin(a.get_value()), 0])
            v1 = always_redraw(lambda: Arrow(o, P(1), buff=0, thickness=4).set_color(SOL))
            v2 = always_redraw(lambda: Arrow(o, P(-1), buff=0, thickness=4).set_color(ACCENT2))
            G = Tex(r"G = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}", font_size=46).move_to([3.4, 1.4, 0])
            self.play(FadeIn(ax), ShowCreation(circ), Write(G), run_time=b.fit(0.25))
            self.add(v1, v2)
            self.play(a.animate.set_value(th), run_time=b.fit(0.18))
            l1 = Tex(r"e^{i\theta}", font_size=48).set_color(SOL).move_to(P(1, 1.24))
            l2 = Tex(r"e^{-i\theta}", font_size=48).set_color(ACCENT2).move_to(P(-1, 1.26))
            self.play(FadeIn(l1), FadeIn(l2), run_time=0.5)
            s = Tex(r"M = N \sin^2\frac{\theta}{2}", font_size=54).move_to([3.4, -1.2, 0])
            sb = SurroundingRectangle(s, buff=0.25).set_stroke(SOL, 3)
            self.play(Write(s), ShowCreation(sb), run_time=b.fit(0.2))

        # 2 - phase estimation circuit
        with self.beat() as b:
            clear(self, circ, ax, v1, v2, G, l1, l2, VGroup(s, sb))
            ops = [[("g", w, "H") for w in range(4)]] + [("cu", {3 - k: 1}, 4, rf"G^{{{2 ** k}}}") for k in range(4)] + [("g", w, r"\text{QFT}^{\dagger}") for w in range(0)]
            c = build_circuit(5, ops, step=1.55, gap=0.95, pad=0.8, font_size=32, labels=[r"|0\rangle"] * 4 + [r"|\psi\rangle"]).move_to([-1.6, 0.1, 0])
            xr = c[0].get_right()[0]
            ext = VGroup(*[Line([xr, w.get_y(), 0], [xr + 3.6, w.get_y(), 0]).set_stroke(WIRE, 2) for w in c[0][:4]])
            qb = RoundedRectangle(width=1.5, height=3.6, corner_radius=0.12).set_stroke(ACCENT2, 3).set_fill(GATE_FILL, 1).move_to([xr + 0.9, c[0][1].get_y() - 0.475, 0])
            qt = Tex(r"\text{QFT}^{\dagger}", font_size=38).move_to(qb)
            ms = VGroup(*[meter(0.6).move_to([xr + 2.7, w.get_y(), 0]) for w in c[0][:4]])
            self.play(ShowCreation(c[0]), FadeIn(c[2]), ShowCreation(ext), run_time=b.fit(0.12))
            self.play(FadeIn(c[1][:4]), run_time=b.fit(0.08))
            for g in c[1][4:]:
                self.play(FadeIn(g), run_time=b.fit(0.08))
            self.play(FadeIn(qb), FadeIn(qt), run_time=b.fit(0.1))
            self.play(LaggedStartMap(FadeIn, ms, lag_ratio=0.2), run_time=b.fit(0.1))
            nm = txt("quantum counting", 40, SOL).move_to([0, -3.2, 0])
            self.play(FadeIn(nm), run_time=0.5)
            cg = VGroup(c, ext, qb, qt, ms, nm)

        # 3 - 16 items, 3 solutions
        with self.beat() as b:
            clear(self, cg)
            T, p = 2 ** t, counting_probs(N, M, t)
            hidden = VGroup(*[Square(0.42).set_stroke(GREY_D, 1).set_fill(SOL if k in (2, 7, 11) else GATE_FILL, 1) for k in range(16)]).arrange_in_grid(2, 8, buff=0.07).move_to([0, 2.35, 0])
            ht = txt(r"$N = 16$, \ $M = 3$", 34, SOFT).next_to(hidden, RIGHT, buff=0.5)
            h = AmpBars(p, [9, 55], center=[0, -2.2, 0], width=11.6, scale=6.6, gap=0.2)
            tk = VGroup(*[Tex(str(m), font_size=30).set_color(SOL if m in (9, 55) else SOFT).move_to([h.x(m), -2.5, 0]) for m in (0, 9, 16, 32, 48, 55, 63)])
            xl = txt("outcome of the six counting qubits", 28, SOFT).move_to([0, -3.1, 0])
            self.play(FadeIn(hidden), FadeIn(ht), run_time=b.fit(0.15))
            self.play(ShowCreation(h.base), FadeIn(tk), FadeIn(xl), run_time=b.fit(0.12))
            self.play(LaggedStartMap(GrowFromEdge, h.rects, edge=DOWN, lag_ratio=0.02), run_time=b.fit(0.3))
            pl = VGroup(*[Text("48%", font="DejaVu Sans", font_size=28).set_color(SOL).move_to([h.x(m), h.y(p[m]) + 0.28, 0]) for m in (9, 55)])
            self.play(FadeIn(pl), run_time=0.4)

        # 4 - the estimate
        with self.beat() as b:
            self.play(FadeOut(hidden), FadeOut(ht), run_time=0.4)
            e = Tex(r"\theta = 2\pi \cdot \frac{9}{64} \;\Rightarrow\; 16 \sin^2\frac{\theta}{2} \approx 2.9 \;\Rightarrow\; M = 3", font_size=48).move_to([0, 2.5, 0])
            e["M = 3"].set_color(SOL)
            self.play(Write(e), run_time=b.fit(0.55))
            self.play(FlashAround(e["M = 3"], color=SOL), run_time=1.0)

        # 5 - cost and existence
        with self.beat() as b:
            clear(self, h, tk, xl, pl, e)
            r1 = VGroup(txt("queries", 38, SOFT), Tex(r"\sim \sqrt{N}", font_size=56).set_color(SOL)).arrange(DOWN, buff=0.3)
            r2 = VGroup(txt("typical error", 38, SOFT), Tex(r"\sim \sqrt{M}", font_size=56).set_color(ACCENT2)).arrange(DOWN, buff=0.3)
            r3 = VGroup(txt("does a solution exist?", 38, SOFT), Tex(r"M = 0 \;\text{ or }\; M > 0", font_size=48).set_color(GOOD)).arrange(DOWN, buff=0.35)
            cs = VGroup()
            for r in (r1, r2, r3):
                bx = RoundedRectangle(width=4.2, height=2.6, corner_radius=0.18).set_stroke(GREY_D, 2).set_fill(GATE_FILL, 0.95)
                r.set_max_width(3.8).move_to(bx)
                cs.add(VGroup(bx, r))
            cs.arrange(RIGHT, buff=0.3)
            for c_ in cs:
                self.play(FadeIn(c_, shift=0.2 * UP), run_time=b.fit(0.2))
        clear(self, hd, cs)


# =========================================================================== Part 8
class V12_08_Limits(NarratedScene):
    AUDIO_KEY = "part8"

    def construct(self):
        add_logo(self)

        # 0 - sqrt(N) is a wall
        with self.beat() as b:
            hd = header(self, r"7.\ Limits and uses")
            ch = Chart([-5.4, -2.5, 0], 7.2, 4.8, 100, 100, xticks=[(25, "25"), (50, "50"), (75, "75"), (100, "100")], yticks=[(50, "50"), (100, "100")], xlabel="$N$", ylabel="queries needed (growth)")
            lin, rt = ch.curve(lambda x: x, 0, 100, BAD, 5), ch.curve(lambda x: sqrt(x), 0, 100, SOL, 5)
            forb = VMobject().set_points_as_corners([ch.c(x, sqrt(x)) for x in np.linspace(0, 100, 80)] + [ch.c(100, 0), ch.c(0, 0)]).set_stroke(width=0).set_fill(BAD, 0.3)
            lt = Tex(r"\sim N", font_size=44).set_color(BAD).next_to(ch.c(100, 100), RIGHT, buff=0.15)
            lr = Tex(r"\sim \sqrt{N}", font_size=44).set_color(SOL).next_to(ch.c(100, 10), RIGHT, buff=0.15).shift(0.2 * UP)
            self.play(FadeIn(ch), run_time=0.5)
            self.play(ShowCreation(lin), FadeIn(lt), run_time=b.fit(0.13))
            self.play(ShowCreation(rt), FadeIn(lr), run_time=b.fit(0.13))
            no = VGroup(txt("impossible", 40, BAD), txt("for any quantum algorithm", 30, SOFT), txt("without structure", 30, SOFT)).arrange(DOWN, buff=0.15).move_to([5.0, -0.1, 0])
            ar = Arrow(no.get_left() + 0.1 * LEFT, ch.c(72, 4.5), buff=0.1, thickness=3, path_arc=0.4).set_color(BAD)
            self.play(FadeIn(forb), FadeIn(no), GrowArrow(ar), run_time=b.fit(0.2))

        # 1 - why: each query pushes only a little
        with self.beat() as b:
            clear(self, ch, lin, rt, forb, lt, lr, no, ar)
            o = np.array([-3.7, -0.3, 0])
            k = ValueTracker(0.02)
            ang = np.linspace(0, TAU, 17)[:-1]
            rays = always_redraw(lambda: VGroup(*[Arrow(o, o + max(0.12, 0.42 * k.get_value()) * np.array([np.cos(x), np.sin(x), 0]), buff=0, thickness=2.5)
                                                  .set_color(interpolate_color(ITEM, ACCENT2, i / 16)) for i, x in enumerate(ang)]))
            cen = Dot(o, radius=0.1).set_fill(WHITE, 1)
            tt = txt("one direction for every possible answer", 28, SOFT).move_to([-3.7, -3.25, 0])
            c2 = Chart([1.2, -2.3, 0], 4.7, 4.4, 6, 110, xticks=[(j, str(j)) for j in range(0, 7, 2)], yticks=[(64, "N")], xlabel="queries $k$", ylabel="total push")
            par = always_redraw(lambda: c2.curve(lambda x: 4 * x * x, 0, min(k.get_value(), 5.1), SOL, 5, 60))
            need = DashedLine(c2.c(0, 64), c2.c(6, 64), dash_length=0.12).set_stroke(GOOD, 4)
            nl = txt(r"needed: $\propto N$", 28, GOOD).next_to(c2.c(1.45, 64), UP, buff=0.12)
            self.play(FadeIn(rays), FadeIn(cen), FadeIn(tt), run_time=0.6)
            self.play(FadeIn(c2), run_time=0.4)
            self.add(par)
            self.play(k.animate.set_value(2.6), run_time=b.fit(0.28), rate_func=linear)
            pq = Tex(r"\le 4k^2", font_size=40).set_color(SOL).next_to(c2.c(2.6, 27), RIGHT, buff=0.25)
            self.play(FadeIn(pq), run_time=0.4)
            self.play(ShowCreation(need), FadeIn(nl), run_time=b.fit(0.15))
            self.play(k.animate.set_value(4), run_time=b.fit(0.15), rate_func=linear)
            hit = GlowDot(c2.c(4, 64), radius=0.4, color=SOL)
            con = Tex(r"k \gtrsim \sqrt{N}", font_size=48).set_color(SOL).next_to(c2.c(4, 64), DR, buff=0.25)
            self.play(FadeIn(hit), Write(con), run_time=b.fit(0.12))

        # 2 - quadratic, not exponential
        with self.beat() as b:
            clear(self, rays, par, cen, tt, c2, need, nl, pq, hit, con)
            sw = VGroup(*[switch(int(v), None, 0.52) for v in np.random.default_rng(8).integers(0, 2, 40)]).arrange_in_grid(4, 10, buff=0.13).move_to([-3.1, 1.3, 0])
            sl = txt("40 switches", 32, SOFT).next_to(sw, DOWN, buff=0.3)
            n1 = VGroup(Tex(r"2^{40} \approx 1.1 \times 10^{12}", font_size=48).set_color(BAD), txt("combinations", 28, SOFT)).arrange(DOWN, buff=0.12).move_to([4.0, 2.2, 0])
            n2 = VGroup(Tex(r"\frac{\pi}{4}\,2^{20} \approx 8.2 \times 10^{5}", font_size=48).set_color(SOL), txt("Grover iterations", 28, SOFT)).arrange(DOWN, buff=0.12).move_to([4.0, 0.6, 0])
            self.play(LaggedStartMap(FadeIn, sw, lag_ratio=0.02), FadeIn(sl), run_time=b.fit(0.2))
            self.play(FadeIn(n1), run_time=b.fit(0.12))
            self.play(FadeIn(n2), run_time=b.fit(0.12))
            dbl = VGroup(*[Rectangle(width=0.7, height=0.15 * 2 ** j).set_stroke(width=0).set_fill(SOL, 0.85) for j in range(5)]).arrange(RIGHT, buff=0.55, aligned_edge=DOWN).move_to([-1.2, -2.7, 0], aligned_edge=DOWN)
            dl = VGroup(*[Tex(t_, font_size=28).set_color(SOFT).next_to(d, DOWN, buff=0.12) for t_, d in zip(("40", "42", "44", "46", "48"), dbl)])
            dt = VGroup(txt(r"$+2$ switches $\Rightarrow$ $\times 2$ steps", 34, SOL), txt("still exponential", 34, BAD)).arrange(DOWN, buff=0.2).move_to([4.4, -1.7, 0])
            self.play(LaggedStartMap(GrowFromEdge, dbl, edge=DOWN, lag_ratio=0.3), FadeIn(dl), FadeIn(dt), run_time=b.fit(0.25))

        # 3 - NP-complete problems
        with self.beat() as b:
            clear(self, sw, sl, n1, n2, dbl, dl, dt)
            np_ = Ellipse(width=6.4, height=5.2).set_stroke(ITEM, 3).set_fill(ITEM, 0.08).move_to([-2.9, -0.3, 0])
            npc = Ellipse(width=3.9, height=1.5).set_stroke(BAD, 3).set_fill(BAD, 0.2).move_to([-2.9, 1.25, 0])
            pp = Ellipse(width=2.5, height=1.4).set_stroke(GOOD, 3).set_fill(GOOD, 0.2).move_to([-2.9, -1.7, 0])
            la = VGroup(txt("NP", 38, ITEM).move_to([-2.9, -0.35, 0]), txt("NP-complete", 34, BAD).move_to(npc), txt("P (easy)", 32, GOOD).move_to(pp))
            wd = txt(r"(drawn assuming P $\neq$ NP)", 22, GREY_C).move_to([-2.9, -3.25, 0])
            q1 = VGroup(txt("an efficient quantum algorithm", 34), txt("for NP-complete problems?", 34)).arrange(DOWN, buff=0.12).move_to([3.8, 1.2, 0])
            q2 = VGroup(txt("not known", 46, SOL), txt("most experts believe: no", 32, SOFT)).arrange(DOWN, buff=0.25).move_to([3.8, -0.8, 0])
            self.play(FadeIn(np_), FadeIn(npc), FadeIn(pp), FadeIn(la), FadeIn(wd), run_time=b.fit(0.25))
            self.play(FadeIn(q1), run_time=b.fit(0.2))
            self.play(Write(q2[0]), FadeIn(q2[1]), run_time=b.fit(0.25))

        # 4 - cryptography
        with self.beat() as b:
            clear(self, np_, npc, pp, la, wd, q1, q2)
            ky = key_icon(SOL, (0.25, 0.4, 0.2)).scale(1.5).move_to([-5.3, 1.5, 0])

            def row(y, bits, cl, qu):
                kb = VGroup(*[Rectangle(width=0.045, height=0.6).set_stroke(width=0).set_fill(ITEM if v else GREY_D, 1) for v in np.random.default_rng(bits).integers(0, 2, bits // 4)]).arrange(RIGHT, buff=0.02).move_to([-3.7, y, 0], aligned_edge=LEFT)
                return VGroup(VGroup(kb, txt(f"{bits}-bit key", 30, SOFT).next_to(kb, DOWN, buff=0.15)),
                              VGroup(Tex(cl, font_size=52).set_color(BAD), txt("classical", 26, SOFT)).arrange(DOWN, buff=0.1).move_to([3.0, y - 0.1, 0]),
                              VGroup(Tex(qu, font_size=52).set_color(SOL), txt("quantum search", 26, SOFT)).arrange(DOWN, buff=0.1).move_to([5.4, y - 0.1, 0]))
            r1, r2 = row(1.5, 128, r"2^{128}", r"\sim 2^{64}"), row(-1.2, 256, r"2^{256}", r"\sim 2^{128}")
            self.play(FadeIn(ky), FadeIn(r1[0]), run_time=b.fit(0.15))
            self.play(FadeIn(r1[1]), run_time=b.fit(0.12))
            self.play(FadeIn(r1[2]), run_time=b.fit(0.15))
            self.wait(b.fit(0.18))
            fx = txt("the remedy: a longer key", 36, GOOD).move_to([0, -3.1, 0])
            self.play(FadeIn(r2, shift=0.2 * UP), FadeIn(fx), run_time=b.fit(0.18))

        # 5 - loading a list vs computing an answer
        with self.beat() as b:
            clear(self, ky, r1, r2, fx)
            f = DotField(cols=34, rows=26, width=3.2, height=2.6, center=[-5.0, 0.6, 0], radius=0.035)
            f.paint(slice(None), ITEM, 0.9)
            reg = RoundedRectangle(width=1.9, height=2.6, corner_radius=0.15).set_stroke(ACCENT2, 3).set_fill(GATE_FILL, 1).move_to([-0.6, 0.6, 0])
            rt = VGroup(txt("quantum", 28), txt("register", 28)).arrange(DOWN, buff=0.1).move_to(reg)
            ld = Arrow([-3.2, 0.6, 0], [-1.7, 0.6, 0], buff=0, thickness=5).set_color(BAD)
            lt = VGroup(txt("load every", 26, BAD), txt("entry: slow", 26, BAD)).arrange(DOWN, buff=0.08).next_to(ld, UP, buff=0.15)
            ft = txt("a stored list", 32, SOFT).move_to([-5.0, -1.25, 0])
            self.play(FadeIn(f), FadeIn(ft), FadeIn(reg), FadeIn(rt), run_time=b.fit(0.15))
            self.play(GrowArrow(ld), FadeIn(lt), run_time=b.fit(0.15))
            sh = f.copy()
            self.play(sh.animate.scale(0.02).move_to(reg), run_time=b.fit(0.25))
            self.remove(sh)
            dv = Line([1.1, 2.4, 0], [1.1, -2.6, 0]).set_stroke(GREY_D, 2)
            gd = VGroup(txt("a better fit", 34, GOOD), Tex(r"x \;\to\; \text{check the rules} \;\to\; \pm x", font_size=38), txt("answers computed, not stored", 30, SOFT)).arrange(DOWN, buff=0.45).move_to([4.2, 0.5, 0])
            self.play(ShowCreation(dv), FadeIn(gd), run_time=b.fit(0.2))

        # 6 - the practical crossover
        with self.beat() as b:
            clear(self, f, ft, reg, rt, ld, lt, dv, gd)
            c3 = Chart([-4.6, -2.3, 0], 8.0, 4.6, 10, 10, xlabel="problem size (log scale)", ylabel="time (log scale)")
            cl, qu = c3.curve(lambda x: 0.4 + 0.95 * x, 0, 10, BAD, 5), c3.curve(lambda x: 3.8 + 0.475 * x, 0, 10, SOL, 5)
            xc = (3.8 - 0.4) / 0.475
            lc, lq = txt("classical", 32, BAD).next_to(c3.c(10, 9.9), RIGHT, buff=0.15), txt("quantum", 32, SOL).next_to(c3.c(10, 8.4), RIGHT, buff=0.15)
            br = Brace(Line(c3.c(0, 0.4), c3.c(0, 3.8)), RIGHT, buff=0.1).set_color(GREY_B)
            bt = VGroup(txt("slow gates,", 26, SOFT), txt("error correction", 26, SOFT)).arrange(DOWN, buff=0.08, aligned_edge=LEFT).move_to(c3.c(1.75, 3.35))
            bt.set_backstroke(BG, 8)
            sc = txt("schematic", 24, GREY_C).move_to([4.8, -2.9, 0])
            self.play(FadeIn(c3), FadeIn(sc), run_time=0.5)
            self.play(ShowCreation(cl), FadeIn(lc), run_time=b.fit(0.15))
            self.play(ShowCreation(qu), FadeIn(lq), GrowFromCenter(br), FadeIn(bt), run_time=b.fit(0.25))
            gx = GlowDot(c3.c(xc, 0.4 + 0.95 * xc), radius=0.4, color=GOOD)
            vl = DashedLine(c3.c(xc, 0), c3.c(xc, 0.4 + 0.95 * xc), dash_length=0.1).set_stroke(GOOD, 3)
            ad = txt("advantage", 28, GOOD).move_to(c3.c(xc + 1.45, 1.2))
            self.play(FadeIn(gx), ShowCreation(vl), FadeIn(ad), run_time=b.fit(0.2))

        # 7 - amplitude amplification
        with self.beat() as b:
            clear(self, c3, cl, qu, lc, lq, br, bt, sc, gx, vl, ad)
            pl = Plane(o=[-5.0, -2.1, 0], r=3.7, low=0, labels=False)
            lw = txt("failure", 32, ITEM).next_to(pl.ax, DOWN, buff=0.15).shift(1.4 * RIGHT)
            ls = txt("success", 32, SOL).next_to(pl.ay, UP, buff=0.12)
            a0 = asin(sqrt(0.02))
            s = ValueTracker(0)
            v = always_redraw(lambda: pl.vec((2 * s.get_value() + 1) * a0, SOL))
            gh = VGroup(*[Line(pl.o, pl.p((2 * j + 1) * a0)).set_stroke(SOL, 2, opacity=0.35) for j in range(5)])
            sp = Tex(r"\sin\tfrac{\theta}{2} = \sqrt{p}", font_size=40).move_to([-0.2, 2.6, 0])
            r1 = VGroup(txt("repeat and hope", 34, BAD), Tex(r"\sim \frac{1}{p} \text{ runs}", font_size=50).set_color(BAD)).arrange(DOWN, buff=0.2).move_to([3.9, 1.3, 0])
            r2 = VGroup(txt("rotate toward success", 34, SOL), Tex(r"\sim \frac{1}{\sqrt p} \text{ rounds}", font_size=50).set_color(SOL)).arrange(DOWN, buff=0.2).move_to([3.9, -0.8, 0])
            nm = txt("amplitude amplification", 40, GOOD).move_to([3.4, -2.9, 0])
            self.play(FadeIn(pl), FadeIn(lw), FadeIn(ls), FadeIn(v), FadeIn(sp), run_time=b.fit(0.15))
            self.play(FadeIn(r1), run_time=b.fit(0.15))
            self.add(gh, v)
            self.play(s.animate.set_value(5), FadeIn(r2), run_time=b.fit(0.25))
            self.play(Write(nm), run_time=b.fit(0.15))

        # 8 - recap: four moving pictures
        with self.beat() as b:
            clear(self, pl, lw, ls, v, gh, sp, r1, r2, nm)
            tr = grover_trace(8, [5], 2)
            b1 = AmpBars(tr[0], [5], width=2.5, scale=1.5)
            b2 = AmpBars(tr[1], [5], width=2.5, scale=1.5)
            p0 = Plane(r=1.25, low=0, labels=False)
            c0 = Chart([0, 0, 0], 2.3, 1.5, 13, 1)
            pic = [b1, b2, p0, c0]
            ttl = ["1. mark", "2. reflect", "3. rotate", "4. stop in time"]
            X = [-5.1, -1.7, 1.7, 5.1]
            bx = VGroup(*[RoundedRectangle(width=3.15, height=3.7, corner_radius=0.18).set_stroke(GREY_D, 2).set_fill(GATE_FILL, 0.95).move_to([x, 0.5, 0]) for x in X])
            tt = VGroup(*[txt(t_, 32, SOL).move_to([x, 1.95, 0]) for t_, x in zip(ttl, X)])
            for m, x in zip(pic, X):
                m.shift(np.array([x, 0.1, 0]) - m.get_center())
            for ab in (b1, b2):
                ab.c = ab.base.get_center()
            p0.o = p0.ax.get_start(); c0.org = c0[0][0].get_start()
            self.play(FadeIn(bx[0]), FadeIn(tt[0]), FadeIn(b1), run_time=b.fit(0.07))
            self.play(b1.to(tr[1]), run_time=b.fit(0.08))
            self.play(FadeIn(bx[1]), FadeIn(tt[1]), FadeIn(b2), run_time=b.fit(0.07))
            self.play(b2.to(tr[2]), run_time=b.fit(0.1))
            v = p0.vec(half_angle(64), SOL, 4)
            self.play(FadeIn(bx[2]), FadeIn(tt[2]), FadeIn(p0), FadeIn(v), run_time=b.fit(0.06))
            self.play(Rotate(v, PI / 2 - half_angle(64), about_point=p0.o), run_time=b.fit(0.14))
            cu = c0.curve(lambda x: prob(64, 1, x), 0, 12.6, SOL, 4)
            gd = GlowDot(c0.c(6, 1), radius=0.28, color=GOOD)
            self.play(FadeIn(bx[3]), FadeIn(tt[3]), FadeIn(c0), ShowCreation(cu), run_time=b.fit(0.12))
            self.play(FadeIn(gd), run_time=0.4)
            fin = Tex(r"\text{steps} \approx \frac{\pi}{4}\sqrt{N/M} \quad \text{(provably optimal scaling)}", font_size=44).move_to([0, -2.6, 0])
            self.play(Write(fin), run_time=b.fit(0.12))

        # 9 - next video
        with self.beat() as b:
            clear(self, bx, tt, b1, b2, p0, v, c0, cu, gd, fin)
            nx = txt("Next video", 34, SOFT).move_to([0, 3.1, 0])
            qt = txt("How do you build a quantum computer?", 56, SOL).next_to(nx, DOWN, buff=0.25)
            P = [np.array([(i - 2) * 1.35, (1 - j) * 1.2 - 1.0, 0]) for j in range(3) for i in range(5)]
            chip = RoundedRectangle(width=7.6, height=4.3, corner_radius=0.25).set_stroke(GREY_B, 2.5).set_fill(GATE_FILL, 1).move_to([0, -1.0, 0])
            links = VGroup(*[Line(P[a], P[c_]).set_stroke(GREY_C, 4) for a in range(15) for c_ in range(a + 1, 15) if abs(np.linalg.norm((P[a] - P[c_]) / [1.35, 1.2, 1]) - 1) < 1e-6])
            pads = VGroup(*[VGroup(Line(LEFT, RIGHT).scale(0.16).shift(0.1 * UP), Line(LEFT, RIGHT).scale(0.16).shift(0.1 * DOWN), Line(UP, DOWN).scale(0.1)).set_stroke(WHITE, 3).move_to(p) for p in P])
            qs = VGroup(*[Circle(radius=0.36).set_stroke(ACCENT2, 3).set_fill("#0A1220", 1).move_to(p) for p in P])
            self.play(FadeIn(chip), ShowCreation(links), LaggedStartMap(FadeIn, qs, scale=0.5, lag_ratio=0.05), run_time=b.fit(0.2))
            self.play(FadeIn(pads), run_time=0.4)
            tm = ValueTracker(0)
            glow = Group(*[GlowDot(p, radius=0.75, color=SOL).set_opacity(0) for p in P])

            def pulse(g):
                for m, p in zip(g, P):
                    m.set_opacity(float(0.75 * np.exp(-((tm.get_value() - (p[0] - p[1] + 5.0)) / 1.1) ** 2)))
            glow.add_updater(pulse)
            self.add(glow)
            self.play(FadeIn(nx), Write(qt), tm.animate.set_value(6), run_time=b.fit(0.35), rate_func=linear)
            self.play(tm.animate.set_value(12), run_time=b.fit(0.25), rate_func=linear)
        self.wait(0.6)
        clear(self, hd, nx, qt, chip, links, qs, pads, glow, run_time=0.8)
