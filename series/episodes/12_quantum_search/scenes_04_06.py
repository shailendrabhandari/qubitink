"""Video 12 - Part 4 (geometry), Part 5 (when to stop), Part 6 (the circuit).

Render with:  bash make.sh 12 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v12_common import *
from qilib.narrated import NarratedScene

BITS = [format(k, "03b") for k in range(8)]


# =========================================================================== Part 4
class V12_04_Geometry(NarratedScene):
    AUDIO_KEY = "part4"

    def construct(self):
        add_logo(self)
        N, h = 8, half_angle(8)
        tr = grover_trace(8, [5], 2)

        # 0 - millions of dimensions, but only two matter
        with self.beat() as b:
            hd = header(self, r"3.\ The geometry")
            rng = np.random.default_rng(3)
            dirs = [d / np.linalg.norm(d) for d in rng.normal(size=(70, 3))]
            ang = ValueTracker(0)

            def star():
                c, s = np.cos(ang.get_value()), np.sin(ang.get_value())
                g = VGroup()
                for k, (x, y, z) in enumerate(dirs):
                    X, Z = c * x + s * z, -s * x + c * z
                    g.add(Line(ORIGIN, 2.9 * np.array([X, y, 0])).set_stroke(interpolate_color(GREY_D, ITEM, (Z + 1) / 2), 1.5 + 1.2 * (Z + 1)))
                return g
            st = always_redraw(star)
            t1 = txt(r"$N$ dimensions, one for every item", 34, SOFT).move_to([0, -3.4, 0])
            self.play(FadeIn(st), FadeIn(t1), run_time=0.6)
            self.play(ang.animate.set_value(1.6), run_time=b.fit(0.5), rate_func=linear)
            st.clear_updaters()
            pl0 = Plane(o=[-1.4, -1.6, 0], r=3.0, low=0, labels=False)
            t2 = txt("only two of them matter", 38, SOL).move_to([0, -3.4, 0])
            self.play(ReplacementTransform(st, VGroup(pl0.ax, pl0.ay)), FadeOut(t1), FadeIn(t2), run_time=b.fit(0.2))

        # bars on the left, plane on the right: always the same state
        bars = AmpBars(tr[0], [5], center=[-3.9, -0.6, 0], width=5.2, scale=2.75)
        pl = Plane(o=[1.9, -1.5, 0], r=3.6, low=-PI / 7, high=0.62 * PI)

        # 1 - alpha and beta
        with self.beat() as b:
            self.play(FadeOut(t2), ReplacementTransform(VGroup(pl0.ax, pl0.ay), VGroup(pl.ax, pl.ay)), run_time=0.7)
            va = np.full(8, 1 / sqrt(7)); va[5] = 0
            vb = np.eye(8)[5]
            ba = AmpBars(va, [5], center=[-3.9, 1.2, 0], width=4.2, scale=2.6)
            bb = AmpBars(vb, [5], center=[-3.9, -2.6, 0], width=4.2, scale=2.2)
            ea = Tex(r"|\alpha\rangle = \text{all wrong answers}", font_size=36).set_color(ITEM).next_to(ba.base, DOWN, buff=0.2)
            eb = Tex(r"|\beta\rangle = \text{all solutions}", font_size=36).set_color(SOL).next_to(bb.base, DOWN, buff=0.2)
            self.play(FadeIn(ba), FadeIn(ea), run_time=b.fit(0.15))
            self.play(FadeIn(pl.la), pl.ax.animate.set_color(ITEM), run_time=b.fit(0.12))
            self.play(FadeIn(bb), FadeIn(eb), run_time=b.fit(0.15))
            self.play(FadeIn(pl.lb), pl.ay.animate.set_color(SOL), run_time=b.fit(0.12))
            ra = VGroup(Line(pl.o + 0.35 * UP, pl.o + 0.35 * UR), Line(pl.o + 0.35 * RIGHT, pl.o + 0.35 * UR)).set_stroke(GREY_B, 2)
            self.play(ShowCreation(pl.arc), ShowCreation(ra), run_time=b.fit(0.12))

        # 2 - psi
        with self.beat() as b:
            clear(self, ba, bb, ea, eb, ra)
            psi = pl.vec(h, WHITE)
            lpsi = pl.ang_label(r"|\psi\rangle", h, 1.13, 38, WHITE)
            self.play(FadeIn(bars), GrowArrow(psi), FadeIn(lpsi), run_time=b.fit(0.2))
            w = pl.wedge(0, h, 0.42)
            lw = pl.ang_label(r"\theta/2", h / 2, 0.56, 32)
            self.play(ShowCreation(w), FadeIn(lw), run_time=b.fit(0.2))
            sn = Tex(r"\sin\frac{\theta}{2} = \sqrt{\frac{M}{N}}", font_size=46).move_to([-3.9, -2.4, 0])
            sn[r"\frac{\theta}{2}"].set_color(ACCENT2)
            self.play(Write(sn), run_time=b.fit(0.25))

        # 3 - oracle: mirror across alpha
        with self.beat() as b:
            v = pl.vec(h, SOL)
            mir = DashedLine(pl.p(0, 0), pl.p(0, 1.12), dash_length=0.1).set_stroke(BAD, 5)
            cap = txt(r"oracle: mirror across $|\alpha\rangle$", 36, BAD).move_to([-3.9, 2.8, 0])
            self.play(FadeIn(cap), ShowCreation(mir), run_time=b.fit(0.25))
            self.add(v)
            tail = DashedLine(pl.p(h), pl.p(-h), dash_length=0.07).set_stroke(BAD, 2.5)
            self.play(pl.reflect(v, h, 0, SOL), bars.to(tr[1]), ShowCreation(tail), run_time=b.fit(0.35))

        # 4 - second reflection across psi
        with self.beat() as b:
            cap2 = txt(r"then: mirror across $|\psi\rangle$", 36, ACCENT2).move_to([-3.9, 2.8, 0])
            mir2 = DashedLine(pl.p(h, 0), pl.p(h, 1.2), dash_length=0.1).set_stroke(ACCENT2, 5)
            self.play(FadeOut(cap), FadeOut(mir), FadeIn(cap2), ShowCreation(mir2), FadeOut(lpsi), run_time=b.fit(0.25))
            tail2 = DashedLine(pl.p(-h), pl.p(3 * h), dash_length=0.07).set_stroke(ACCENT2, 2.5)
            self.play(pl.reflect(v, -h, h, SOL), bars.to(tr[2]), ShowCreation(tail2), run_time=b.fit(0.35))

        # 5 - two mirrors = one rotation
        with self.beat() as b:
            cap3 = txt("two reflections $=$ one rotation", 40, SOL).move_to([-3.7, 2.8, 0])
            self.play(FadeOut(cap2), FadeOut(mir2), FadeIn(cap3), run_time=b.fit(0.15))
            rot = pl.wedge(h, 3 * h, 0.8, SOL, 6)
            lr = pl.ang_label(r"\theta", 2 * h, 0.92, 44, SOL)
            self.play(FadeOut(tail), FadeOut(tail2), ShowCreation(rot), FadeIn(lr), run_time=b.fit(0.25))
            v0 = pl.vec(h, SOL).set_opacity(0.6)
            self.play(TransformFromCopy(psi, v0), run_time=0.4)
            self.play(Rotate(v0, 2 * h, about_point=pl.o), run_time=b.fit(0.25))
            self.remove(v0)

        # 6 - after k iterations
        with self.beat() as b:
            self.play(FadeOut(sn), FadeOut(rot), FadeOut(lr), FadeOut(cap3), run_time=0.5)
            f1 = Tex(r"\text{angle after } k \text{ steps} = (2k+1)\,\frac{\theta}{2}", font_size=40).move_to([-3.6, 2.75, 0])
            f2 = Tex(r"P_{\text{success}} = \sin^2\!\Big((2k+1)\,\frac{\theta}{2}\Big)", font_size=44).set_color(SOL).move_to([-3.7, -2.7, 0])
            self.play(Rotate(v, 2 * h, about_point=pl.o), bars.to(tr[4]), run_time=b.fit(0.2))
            ghosts = VGroup(*[pl.vec((2 * k + 1) * h, SOL, 3).set_opacity(0.35) for k in (0, 1)])
            ks = VGroup(*[Tex(rf"k={k}", font_size=30).set_color(SOFT).move_to(pl.p((2 * k + 1) * h, 1.13)) for k in range(3)])
            self.play(FadeIn(ghosts), FadeIn(ks), run_time=0.5)
            self.play(Write(f1), run_time=b.fit(0.2))
            self.play(Write(f2), run_time=b.fit(0.25))

        # 7 - how many steps
        with self.beat() as b:
            clear(self, bars, pl, v, ghosts, ks, psi, w, lw, f1, f2)
            q = Plane(o=[1.6, -2.2, 0], r=3.8, low=0)
            H = 0.05
            fan = VGroup(*[Line(q.o, q.p((2 * k + 1) * H)).set_stroke(interpolate_color(ITEM, SOL, k / 15), 3) for k in range(16)])
            tot = q.wedge(0, PI / 2, 1.06, GREY_B, 3)
            l1 = Tex(r"\text{to go: } \approx \frac{\pi}{2}", font_size=44).move_to([-3.6, 2.2, 0])
            l2 = Tex(r"\text{each step: } \theta \approx 2\sqrt{\frac{M}{N}}", font_size=44).move_to([-3.6, 0.7, 0])
            l3 = Tex(r"\text{steps} \approx \frac{\pi}{4}\sqrt{\frac{N}{M}}", font_size=60).set_color(SOL).move_to([-3.6, -1.5, 0])
            bx = SurroundingRectangle(l3, buff=0.25).set_stroke(SOL, 3)
            self.play(FadeIn(q), run_time=0.5)
            self.play(ShowCreation(tot), FadeIn(l1), run_time=b.fit(0.18))
            self.play(LaggedStartMap(ShowCreation, fan, lag_ratio=0.25), FadeIn(l2), run_time=b.fit(0.32))
            self.play(Write(l3), run_time=b.fit(0.2))
            self.play(ShowCreation(bx), run_time=0.5)

        # 8 - probability is amplitude squared
        with self.beat() as b:
            clear(self, q, fan, tot, l1, l2, l3, bx)
            Nn, T = 400, 16
            ch = Chart([-5.6, -2.3, 0], 6.6, 4.3, T, 1.0, xticks=[(4, "4"), (8, "8"), (12, "12"), (16, "16")], yticks=[(0.5, "0.5"), (1, "1")],
                       xlabel=r"queries \ ($N = 400$)", ylabel="probability of success")
            cl = ch.curve(lambda k: k / Nn, 0, T, BAD, 5)
            qu = ch.curve(lambda k: sin((2 * k + 1) * half_angle(Nn)) ** 2, 0, 15, SOL, 5)
            self.play(FadeIn(ch), run_time=0.6)
            tc = VGroup(txt("classical", 34, BAD), txt(r"each check adds $\tfrac1N$", 32), txt("to the probability", 32)).arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to([4.3, -1.5, 0])
            tq = VGroup(txt("quantum", 34, SOL), txt(r"each step adds $\approx \tfrac{2}{\sqrt N}$", 32), txt(r"to the \textit{amplitude}, then square", 32)).arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to([4.5, 1.4, 0])
            self.play(ShowCreation(cl), FadeIn(tc), run_time=b.fit(0.25))
            self.play(ShowCreation(qu), FadeIn(tq), run_time=b.fit(0.35))
        clear(self, hd, ch, cl, qu, tc, tq)


# =========================================================================== Part 5
class V12_05_Stopping(NarratedScene):
    AUDIO_KEY = "part5"

    def construct(self):
        add_logo(self)
        h = half_angle(64)
        pl = Plane(o=[-4.0, -1.6, 0], r=2.45, low=0, high=PI, size=38)
        ch = Chart([0.6, -1.9, 0], 5.7, 4.0, 13, 1.0, xticks=[(k, str(k)) for k in (0, 3, 6, 9, 12)], yticks=[(0.5, "50\\%"), (1, "100\\%")],
                   xlabel="iterations", ylabel="probability of success")
        k = ValueTracker(0)
        vec = always_redraw(lambda: pl.vec((2 * k.get_value() + 1) * h, SOL))
        P = lambda x: sin((2 * x + 1) * h) ** 2
        dot = always_redraw(lambda: GlowDot(ch.c(k.get_value(), P(k.get_value())), radius=0.32, color=SOL))
        trail = always_redraw(lambda: ch.curve(P, 0, max(0.01, k.get_value()), SOL, 4, 120))
        pts = VGroup(*[Dot(ch.c(j, P(j)), radius=0.07).set_fill(WHITE, 1) for j in range(13)])

        def upto(j0, j1, T):
            for j in range(j0, j1):
                self.play(k.animate.set_value(j + 1), FadeIn(pts[j + 1]), run_time=T / (j1 - j0), rate_func=smooth)

        # 0 - the set-up
        with self.beat() as b:
            hd = header(self, r"4.\ When to stop")
            nm = Tex(r"N = 64,\; M = 1", font_size=40).set_color(SOFT).to_edge(UP, buff=0.5)
            self.play(FadeIn(pl), FadeIn(nm), run_time=b.fit(0.2))
            self.play(FadeIn(vec), run_time=b.fit(0.12))
            self.play(FadeIn(ch), FadeIn(dot), FadeIn(pts[0]), run_time=b.fit(0.2))
            self.add(trail)

        # 1 - up to the maximum
        with self.beat() as b:
            upto(0, 6, b.fit(0.7))
            mx = Text("99.7%", font="DejaVu Sans", font_size=32).set_color(SOL).next_to(ch.c(6, 1), UP, buff=0.18)
            self.play(FadeIn(mx), run_time=0.5)

        # 2 - and past it
        with self.beat() as b:
            upto(6, 12, b.fit(0.65))
            z = Text("0.007%", font="DejaVu Sans", font_size=30).set_color(BAD).next_to(ch.c(12, 0), UP, buff=0.35).shift(0.2 * RIGHT)
            self.play(FadeIn(z), run_time=0.5)

        # 3 - open the oven in time
        with self.beat() as b:
            band = Rectangle(width=5.7 / 13 * 1.4, height=4.0).set_stroke(GOOD, 2).set_fill(GOOD, 0.18).move_to(ch.c(6, 0.5))
            stp = txt("stop here", 32, GOOD).next_to(band, DOWN, buff=1.05)
            cls = ch.curve(lambda x: x / 64, 0, 13, BAD, 4)
            lc = txt("classical search", 28, BAD).move_to(ch.c(10.3, 0.29))
            lc.set_backstroke(BG, 10)
            self.play(k.animate.set_value(6), FadeOut(pts[7:]), FadeOut(z), run_time=b.fit(0.2))
            self.play(ShowCreation(cls), FadeIn(lc), run_time=b.fit(0.3))
            self.play(FadeIn(band), FadeIn(stp), run_time=b.fit(0.15))

        # 4 - N = 4: exactly one step
        with self.beat() as b:
            clear(self, pl, vec, ch, dot, trail, pts[:7], mx, band, stp, cls, lc, nm)
            q = Plane(o=[-4.6, -2.0, 0], r=3.4, low=0)
            tr = grover_trace(4, [2], 1)
            br = AmpBars(tr[0], [2], center=[3.4, -1.6, 0], width=4.6, scale=3.4)
            nm = Tex(r"N = 4,\; M = 1", font_size=44).set_color(SOFT).to_edge(UP, buff=0.6)
            u = q.vec(PI / 6, SOL)
            w1, a1 = q.wedge(0, PI / 6, 0.4), q.ang_label(r"30^\circ", PI / 12, 0.55, 36)
            self.play(FadeIn(q), FadeIn(br), FadeIn(nm), run_time=0.6)
            self.play(GrowArrow(u), ShowCreation(w1), FadeIn(a1), run_time=b.fit(0.18))
            self.play(br.to(tr[1]), q.reflect(u, PI / 6, 0, SOL), run_time=b.fit(0.12))
            self.play(br.to(tr[2]), q.reflect(u, -PI / 6, PI / 6, SOL), run_time=b.fit(0.14))
            w2, a2 = q.wedge(0, PI / 2, 0.72, SOL), q.ang_label(r"90^\circ", PI / 4, 0.86, 38, SOL)
            one = Text("100%", font="DejaVu Sans", font_size=40).set_color(SOL).move_to([br.x(2) + 1.35, 1.5, 0])
            self.play(ShowCreation(w2), FadeIn(a2), FadeIn(one), run_time=b.fit(0.12))
            cm = txt(r"1 query \ (classical average: 2.25)", 34, SOFT).move_to([3.4, -2.6, 0])
            self.play(FadeIn(cm), run_time=0.5)

        # 5 - a million
        with self.beat() as b:
            clear(self, q, br, nm, u, w1, a1, w2, a2, one, cm)
            s = ValueTracker(0)
            q = Plane(o=[-5.6, -2.7, 0], r=4.1, low=0)
            hh = half_angle(10 ** 6)
            fan = always_redraw(lambda: VGroup(*[Line(q.o, q.p((2 * j + 1) * hh)).set_stroke(interpolate_color(ITEM, SOL, j / 785), 1.6, opacity=0.6)
                                                 for j in range(0, int(s.get_value()) + 1, 9)]))
            uu = always_redraw(lambda: q.vec((2 * s.get_value() + 1) * hh, SOL))
            n1 = counter(lambda: s.get_value(), [3.4, 1.2, 0], 90, SOL)
            n2 = txt(r"iterations for $N = 1{,}000{,}000$", 36, SOFT).move_to([3.4, 0.1, 0])
            self.play(FadeIn(q), FadeIn(n1), FadeIn(n2), run_time=0.6)
            self.add(fan, uu)
            self.play(s.animate.set_value(785), run_time=b.fit(0.5), rate_func=smooth)
            er = Tex(r"P_{\text{fail}} \approx 4 \times 10^{-8}", font_size=46).set_color(GOOD).move_to([3.4, -1.3, 0])
            self.play(Write(er), run_time=b.fit(0.18))

        # 6 - more solutions
        with self.beat() as b:
            clear(self, q, fan, uu, n1, n2, er)
            c2 = Chart([-5.2, -2.2, 0], 7.4, 4.4, 7, 1.0, xticks=[(j, str(j)) for j in range(8)], yticks=[(0.5, "50\\%"), (1, "100\\%")], xlabel="iterations", ylabel="probability of success")
            f1, f4 = (lambda x: prob(64, 1, x)), (lambda x: prob(64, 4, x))
            a, d = c2.curve(f1, 0, 7, ITEM, 4), c2.curve(f4, 0, 7, SOL, 5)
            da = VGroup(*[Dot(c2.c(j, f1(j)), radius=0.07).set_fill(ITEM, 1) for j in range(8)])
            dd = VGroup(*[Dot(c2.c(j, f4(j)), radius=0.08).set_fill(SOL, 1) for j in range(8)])
            grid = VGroup(*[Square(0.4).set_stroke(GREY_D, 1).set_fill(SOL if j in (10, 21, 44, 55) else GATE_FILL, 1) for j in range(64)]).arrange_in_grid(8, 8, buff=0.05).move_to([4.9, 0.4, 0])
            gl = txt("4 solutions among 64", 32, SOL).next_to(grid, DOWN, buff=0.3)
            self.play(FadeIn(c2), ShowCreation(a), FadeIn(da), run_time=b.fit(0.18))
            self.play(FadeIn(grid), FadeIn(gl), run_time=b.fit(0.12))
            self.play(ShowCreation(d), FadeIn(dd), run_time=b.fit(0.25))
            pk = GlowDot(c2.c(3, f4(3)), radius=0.4, color=SOL)
            pt = Tex(r"k = 3:\; 96\%", font_size=38).set_color(SOL).next_to(c2.c(3, 1), UP, buff=0.2)
            self.play(FadeIn(pk), FadeIn(pt), run_time=0.6)
        clear(self, hd, c2, a, d, da, dd, grid, gl, pk, pt)


# =========================================================================== Part 6
class V12_06_Circuit(NarratedScene):
    AUDIO_KEY = "part6"

    def construct(self):
        add_logo(self)
        tr = grover_trace(8, [5], 2)
        Hs, Xs = [("g", w, "H") for w in range(3)], [("g", w, "X") for w in range(3)]
        ccz = ("cu", {0: 1, 1: 1}, 2, "Z")
        ops = [Hs, ("g", 1, "X"), ccz, ("g", 1, "X"), Hs, Xs, ccz, Xs, Hs]
        c = build_circuit(3, ops, step=1.12, gap=0.92, pad=0.8, font_size=32, labels=["a", "b", "c"]).move_to([0.3, 1.1, 0])
        g = c[1]
        sec = {"prep": g[0:3], "orac": g[3:6], "diff": g[6:]}
        # full wires while gates are still hidden (wires are cut at boxes)
        x0, x1 = c[0].get_left()[0], c[0].get_right()[0]
        full = VGroup(*[Line([x0, w.get_y(), 0], [x1, w.get_y(), 0]).set_stroke(WIRE, 2) for w in c[0]])
        bars = AmpBars(np.eye(8)[0], [5], center=[-0.2, -2.55, 0], width=7.6, scale=2.0)
        lb = VGroup(*[Tex(s, font_size=26).set_color(SOL if k == 5 else SOFT).move_to([bars.x(k), -3.55, 0]) for k, s in enumerate(BITS)])
        scan = Line([0, 2.6, 0], [0, -0.4, 0]).set_stroke(SOL, 3, opacity=0.9)
        nst = txt("state", 26, SOFT).move_to([-4.9, -2.4, 0])

        def group_box(mobs, label, col):
            r = RoundedRectangle(width=mobs.get_width() + 0.26, height=3.05, corner_radius=0.12).set_stroke(col, 2).set_fill(col, 0.06)
            r.move_to([mobs.get_x(), 1.1, 0])
            return VGroup(r, txt(label, 28, col).next_to(r, UP, buff=0.12))

        # 0 - three qubits
        with self.beat() as b:
            hd = header(self, r"5.\ The circuit")
            sw = VGroup(*[switch(v, None, 0.75).move_to([x0 - 1.05, w.get_y(), 0]) for v, w in zip((1, 0, 1), c[0])])
            self.play(ShowCreation(full), FadeIn(c[2]), run_time=b.fit(0.25))
            self.play(LaggedStartMap(FadeIn, sw, lag_ratio=0.3), run_time=b.fit(0.15))
            self.play(ShowCreation(bars.base), FadeIn(bars.rects), FadeIn(lb), FadeIn(nst), run_time=b.fit(0.2))

        # 1 - Hadamards
        with self.beat() as b:
            scan.set_x(x0)
            gp = group_box(sec["prep"], "superposition", ITEM)
            self.play(FadeIn(sec["prep"]), FadeIn(gp), run_time=b.fit(0.25))
            self.play(FadeIn(scan), run_time=0.2)
            self.play(scan.animate.set_x(gp[0].get_right()[0] + 0.05), bars.to(tr[0]), run_time=b.fit(0.35))

        # 2 - the oracle
        with self.beat() as b:
            go = group_box(sec["orac"], "oracle", BAD)
            self.play(FadeIn(g[4]), FadeIn(go), run_time=b.fit(0.2))
            wrong = tr[0].copy(); wrong[7] *= -1
            fl = Tex(r"|111\rangle \to -|111\rangle", font_size=34).set_color(BAD).move_to([4.9, -1.3, 0])
            self.play(FadeIn(fl), bars.to(wrong), run_time=b.fit(0.14))
            self.wait(b.fit(0.12))
            fl2 = Tex(r"|101\rangle \to -|101\rangle", font_size=34).set_color(SOL).move_to([4.9, -1.3, 0])
            self.play(FadeIn(g[3]), FadeIn(g[5]), run_time=b.fit(0.12))
            self.play(FadeOut(fl), FadeIn(fl2), bars.to(tr[1]), scan.animate.set_x(go[0].get_right()[0] + 0.05), run_time=b.fit(0.18))

        # 3 - a real oracle computes the rules
        with self.beat() as b:
            allc = VGroup(full, c[2], sec["prep"], sec["orac"], gp, go, bars.base, bars.rects, lb)
            self.play(FadeOut(allc), FadeOut(sw), FadeOut(scan), FadeOut(nst), FadeOut(fl2), run_time=0.6)
            ttl = txt("an oracle built only from the rules", 38, SOL).to_edge(UP, buff=0.75)
            yy = [1.7, 1.0, 0.3, -0.7, -1.4]
            wl = VGroup(*[Line([-5.6, y, 0], [5.6, y, 0]).set_stroke(WIRE, 2) for y in yy])
            wn = VGroup(*[Tex(s, font_size=36).next_to(w, LEFT, buff=0.2) for s, w in zip(("a", "b", "c", r"|0\rangle", r"|0\rangle"), wl)])
            ex = txt("extra qubits", 24, SOFT).move_to([-6.2, -1.95, 0])

            def blk(x, label, col, w=2.5, lo=-1.75, hi=2.05):
                r = RoundedRectangle(width=w, height=hi - lo, corner_radius=0.12).set_stroke(col, 3).set_fill(GATE_FILL, 1).move_to([x, (lo + hi) / 2, 0])
                return VGroup(r, VGroup(*[txt(t, 28) for t in label]).arrange(DOWN, buff=0.15).move_to(r))
            k1 = blk(-3.5, ("compute", "the rules"), ITEM)
            k2 = blk(0, ("flip the sign", "if all hold"), BAD)
            k3 = blk(3.5, ("uncompute", "the rules"), ITEM)
            chk = txt(r"checked: the same action on $a, b, c$ as our small circuit \ $\checkmark$", 32, GOOD).move_to([0, -2.75, 0])
            self.play(FadeIn(ttl), ShowCreation(wl), FadeIn(wn), FadeIn(ex), run_time=b.fit(0.15))
            self.wait(b.fit(0.15))
            for kk in (k1, k2, k3):
                self.play(FadeIn(kk, shift=0.15 * UP), run_time=b.fit(0.1))
            self.wait(b.fit(0.08))
            self.play(FadeIn(chk), run_time=0.6)

        # 4 - the reflection
        with self.beat() as b:
            self.play(FadeOut(VGroup(ttl, wl, wn, ex, k1, k2, k3, chk)), run_time=0.5)
            self.play(FadeIn(allc), FadeIn(scan), FadeIn(nst), run_time=0.5)
            gd = group_box(sec["diff"], "reflect about the average", ACCENT2)
            self.play(FadeIn(gd), run_time=0.4)
            for part in (g[6:9], g[9:12], g[12:13], g[13:16], g[16:19]):
                self.play(FadeIn(part), run_time=b.fit(0.07))
            self.play(scan.animate.set_x(gd[0].get_right()[0] + 0.05), bars.to(tr[2]), run_time=b.fit(0.25))

        # 5 - twice, then measure
        with self.beat() as b:
            self.play(FadeOut(VGroup(allc, sec["diff"], gd)), FadeOut(scan), FadeOut(nst), run_time=0.5)
            ys = [1.9, 1.0, 0.1]
            wl = VGroup(*[Line([-5.2, y, 0], [5.2, y, 0]).set_stroke(WIRE, 2) for y in ys])
            wn = VGroup(*[Tex(r"|0\rangle", font_size=36).next_to(w, LEFT, buff=0.2) for w in wl])
            hh = VGroup(*[gate_box("H", font_size=34).move_to([-4.3, y, 0]) for y in ys])

            def G(x):
                o = RoundedRectangle(width=1.35, height=2.6, corner_radius=0.1).set_stroke(BAD, 3).set_fill(GATE_FILL, 1).move_to([x - 0.78, 1.0, 0])
                r = RoundedRectangle(width=1.35, height=2.6, corner_radius=0.1).set_stroke(ACCENT2, 3).set_fill(GATE_FILL, 1).move_to([x + 0.78, 1.0, 0])
                return VGroup(o, txt("oracle", 28).move_to(o), r, txt("reflect", 28).move_to(r))
            g1, g2 = G(-1.9), G(1.7)
            ms = VGroup(*[meter(0.62).move_to([4.4, y, 0]) for y in ys])
            b2 = AmpBars(tr[0], [5], center=[-0.2, -2.55, 0], width=7.6, scale=2.0)
            self.play(ShowCreation(wl), FadeIn(wn), FadeIn(hh), FadeIn(b2), FadeIn(lb), run_time=b.fit(0.2))
            self.play(FadeIn(g1), b2.to(tr[2]), run_time=b.fit(0.18))
            self.play(FadeIn(g2), b2.to(tr[4]), run_time=b.fit(0.18))
            self.play(LaggedStartMap(FadeIn, ms, lag_ratio=0.2), run_time=b.fit(0.15))

        # 6 - Qiskit
        with self.beat() as b:
            clear(self, wl, wn, hh, g1, g2, ms, b2, lb)
            code = code_card(["from qiskit import QuantumCircuit", "", "qc = QuantumCircuit(3)", "qc.h(range(3))", "for _ in range(2):",
                              "    qc.x(1); qc.ccz(0, 1, 2); qc.x(1)", "    qc.h(range(3)); qc.x(range(3))", "    qc.ccz(0, 1, 2)", "    qc.x(range(3)); qc.h(range(3))"], 21)
            code.set_max_width(6.3).move_to([-3.6, 0.1, 0])
            pr = tr[4] ** 2
            hb = AmpBars(pr, [5], center=[3.4, -1.9, 0], width=5.6, scale=4.2)
            hl = VGroup(*[Tex(s, font_size=26).set_color(SOL if k == 5 else SOFT).move_to([hb.x(k), -2.2, 0]) for k, s in enumerate(BITS)])
            ht = txt("measured outcome", 28, SOFT).move_to([3.4, -2.7, 0])
            self.play(FadeIn(code[0]), LaggedStartMap(FadeIn, code[1], lag_ratio=0.12), run_time=b.fit(0.25))
            self.play(ShowCreation(hb.base), FadeIn(hl), FadeIn(ht), LaggedStartMap(GrowFromEdge, hb.rects, edge=DOWN, lag_ratio=0.05), run_time=b.fit(0.25))
            big = Text("94.5%", font="DejaVu Sans", font_size=36).set_color(SOL).move_to([hb.x(5), hb.y(pr[5]) + 0.35, 0])
            sm = Text("0.8% each", font="DejaVu Sans", font_size=24).set_color(ITEM).move_to([hb.x(1) + 0.3, -1.4, 0])
            self.play(FadeIn(big), run_time=0.4)
            self.play(FadeIn(sm), run_time=0.4)

        # 7 - wrong answers do no harm
        with self.beat() as b:
            clear(self, code, hb, hl, ht, big, sm)

            def node(s, x, y, col, w=2.7):
                r = RoundedRectangle(width=w, height=1.1, corner_radius=0.15).set_stroke(col, 3).set_fill(GATE_FILL, 1).move_to([x, y, 0])
                return VGroup(r, txt(s, 32).move_to(r))
            n1, n2, n3 = node("run the search", -4.6, 0.6, ITEM, 3.2), node("ask the oracle", 0, 0.6, ACCENT2, 3.2), node("done", 4.6, 0.6, GOOD)
            a12 = Arrow(n1.get_right(), n2.get_left(), buff=0.1, thickness=4).set_color(GREY_B)
            a23 = Arrow(n2.get_right(), n3.get_left(), buff=0.1, thickness=4).set_color(GOOD)
            back = Arrow(n2.get_bottom(), n1.get_bottom(), buff=0.1, path_arc=-PI / 2.2, thickness=4).set_color(BAD)
            ty, tn = txt("yes", 28, GOOD).next_to(a23, UP, buff=0.12), txt("no: run again", 28, BAD).next_to(back, DOWN, buff=0.12)
            self.play(FadeIn(n1), GrowArrow(a12), FadeIn(n2), run_time=b.fit(0.25))
            self.play(ShowCreation(back), FadeIn(tn), run_time=b.fit(0.25))
            self.play(GrowArrow(a23), FadeIn(ty), FadeIn(n3), run_time=b.fit(0.2))
        clear(self, hd, n1, n2, n3, a12, a23, back, ty, tn)
