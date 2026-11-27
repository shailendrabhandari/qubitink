"""Video 11 - Part 6 (order finding and factoring) and Part 7 (hidden subgroups, recap, next).

Render with:  bash make.sh 11 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v11_common import *
from qilib.narrated import NarratedScene

CYC = [1, 7, 4, 13]
VAL_COL = {1: ACCENT, 7: Z_COL, 4: ACCENT2, 13: X_COL}


def sparse_hist(probs, x0, x1, y0, height, color=ACCENT2, vmax=None, thr=1e-5, width=2.5):
    vmax = vmax or max(probs)
    n = len(probs)
    w = (x1 - x0) / n
    return VGroup(*[Line([x0 + (i + 0.5) * w, y0, 0], [x0 + (i + 0.5) * w, y0 + height * p / vmax, 0]).set_stroke(color, width)
                    for i, p in enumerate(probs) if p > thr])


def cycle_diagram(r=1.6, font=40):
    nodes = VGroup()
    for k, v in enumerate(CYC):
        a = PI / 2 - TAU * k / 4
        c = Circle(radius=0.42).set_stroke(VAL_COL[v], 3).set_fill(GATE_FILL, 1).move_to(r * np.array([np.cos(a), np.sin(a), 0]))
        nodes.add(VGroup(c, Tex(str(v), font_size=font).move_to(c)))
    arrows = VGroup(*[Arrow(nodes[k].get_center(), nodes[(k + 1) % 4].get_center(), buff=0.5, path_arc=-PI / 2.2, thickness=3)
                      .set_color(GREY_B) for k in range(4)])
    return VGroup(arrows, nodes)


# =========================================================================== Part 6
class V11_06_Factoring(NarratedScene):
    AUDIO_KEY = "part6"

    def construct(self):
        add_logo(self)

        # 0 - the order
        with self.beat() as b:
            hd = header(self, r"5.\ Order finding and factoring")
            d = Tex(r"r = \min\{\, r > 0 \;:\; x^r \equiv 1 \pmod N \,\}", font_size=62).shift(0.8 * UP)
            c = txt(r"$x, N$ positive integers with no common factor: \ $\gcd(x, N) = 1$", 32, SOFT).next_to(d, DOWN, buff=0.7)
            self.play(FadeIn(c), run_time=b.fit(0.25))
            self.play(Write(d), run_time=b.fit(0.45))

        # 1 - powers of 7 mod 15
        with self.beat() as b:
            clear(self, d, c)
            ex = Tex(r"x = 7, \quad N = 15", font_size=50).to_edge(UP, buff=1.1)
            ks = VGroup(*[Tex(str(k), font_size=32).set_color(SOFT) for k in range(9)])
            vals = []
            for k in range(9):
                v = pow(7, k, 15)
                sq = Square(0.85).set_stroke(VAL_COL[v], 3).set_fill(GATE_FILL, 1)
                vals.append(VGroup(sq, Tex(str(v), font_size=40).move_to(sq)))
            vals = VGroup(*vals).arrange(RIGHT, buff=0.22).shift(0.1 * DOWN)
            for k, v in zip(ks, vals):
                k.next_to(v, UP, buff=0.25)
            kl = Tex(r"k", font_size=34).set_color(SOFT).next_to(ks, LEFT, buff=0.5)
            vl = Tex(r"7^k \bmod 15", font_size=34).next_to(vals, LEFT, buff=0.3)
            self.play(FadeIn(ex), FadeIn(kl), FadeIn(vl), run_time=0.6)
            for k in range(5):
                self.play(FadeIn(ks[k]), FadeIn(vals[k], shift=0.2 * DOWN), run_time=b.fit(0.08))
            self.play(LaggedStartMap(FadeIn, VGroup(*ks[5:], *vals[5:]), lag_ratio=0.1), run_time=b.fit(0.15))
            br = Brace(VGroup(vals[0], vals[3]), DOWN, buff=0.2).set_color(ACCENT)
            rl = Tex(r"\text{period } r = 4", font_size=44).set_color(ACCENT).next_to(br, DOWN, buff=0.15)
            self.play(GrowFromCenter(br), FadeIn(rl), run_time=b.fit(0.2))

        # 2 - hard classically
        with self.beat() as b:
            clear(self, ex, ks, vals, kl, vl, br, rl)
            h1 = txt(r"small $N$: easy", 40, Y_COL).shift(1.4 * UP)
            h2 = txt(r"a 2048-bit $N$ has 617 decimal digits", 40).next_to(h1, DOWN, buff=0.6)
            h3 = txt(r"no efficient classical algorithm for the order is known", 40, X_COL).next_to(h2, DOWN, buff=0.6)
            self.play(FadeIn(h1), run_time=b.fit(0.2))
            self.play(FadeIn(h2), run_time=b.fit(0.25))
            self.play(FadeIn(h3), run_time=b.fit(0.25))

        # 3 - the unitary U: a cycle
        with self.beat() as b:
            clear(self, h1, h2, h3)
            ud = Tex(r"U|y\rangle = |x y \bmod N\rangle", font_size=56).move_to([3.6, 1.6, 0])
            cy = cycle_diagram().move_to([-3.2, -0.2, 0])
            ex2 = Tex(r"x = 7,\ N = 15", font_size=40).set_color(SOFT).next_to(ud, DOWN, buff=0.5)
            self.play(Write(ud), FadeIn(ex2), run_time=b.fit(0.3))
            self.play(FadeIn(cy[1][0]), run_time=0.4)
            for k in range(4):
                self.play(ShowCreation(cy[0][k]), FadeIn(cy[1][(k + 1) % 4]) if k < 3 else Indicate(cy[1][0]), run_time=b.fit(0.1))

        # 4 - eigenstates and eigenvalues
        with self.beat() as b:
            es = Tex(r"|u_s\rangle = \frac{1}{\sqrt r}\sum_{k=0}^{r-1} e^{-2\pi i\, sk/r}\,|x^k \bmod N\rangle", font_size=40).move_to([3.4, 0.0, 0])
            ev = Tex(r"U|u_s\rangle = e^{2\pi i\, s/r}\,|u_s\rangle", font_size=46).next_to(es, DOWN, buff=0.6)
            ev[r"s/r"].set_color(ACCENT)
            self.play(FadeOut(ex2), Write(es), run_time=b.fit(0.35))
            arrs = VGroup(*[phase_arrow(-k / 4, 0.28, color=WHITE) for k in range(4)])
            for k, a in enumerate(arrs):
                p = cy[1][k].get_center() - cy.get_center()
                a.move_to(cy[1][k].get_center() + 0.85 * p / np.linalg.norm(p))
            sl = txt(r"$s = 1$: phases $e^{-2\pi i k/4}$", 26, SOFT).next_to(cy, DOWN, buff=0.8)
            self.play(LaggedStartMap(FadeIn, arrs, lag_ratio=0.2), FadeIn(sl), run_time=b.fit(0.25))
            self.play(Write(ev), run_time=b.fit(0.25))

        # 5 - start from |1>
        with self.beat() as b:
            clear(self, es, arrs, sl, ev)
            sm = Tex(r"\frac{1}{\sqrt r}\sum_{s=0}^{r-1} |u_s\rangle = |1\rangle", font_size=56).move_to([3.4, 0.0, 0])
            sm[r"|1\rangle"].set_color(ACCENT)
            out = txt(r"phase estimation returns $s/r$ for a random $s$", 32, ACCENT).next_to(sm, DOWN, buff=0.6)
            out.set_max_width(6.6)
            self.play(Write(sm), Indicate(cy[1][0], color=ACCENT), run_time=b.fit(0.4))
            self.play(FadeIn(out), run_time=b.fit(0.25))

        # 6 - modular exponentiation
        with self.beat() as b:
            clear(self, cy, ud, sm, out)
            me = Tex(r"|z\rangle|y\rangle \;\longmapsto\; |z\rangle\,|x^{z} y \bmod N\rangle", font_size=56).shift(1.5 * UP)
            sq = Tex(r"x,\; x^2,\; x^4,\; x^8,\; \ldots \pmod N \qquad (7,\ 4,\ 1,\ 1 \text{ for } N = 15)", font_size=40).next_to(me, DOWN, buff=0.7)
            sql = txt("repeated squaring", 30, SOFT).next_to(sq, DOWN, buff=0.3)
            cost = Tex(r"\text{cost} \sim L^3 \text{ gates} \qquad (L = \text{number of bits of } N)", font_size=44).set_color(ACCENT).next_to(sql, DOWN, buff=0.7)
            self.play(Write(me), run_time=b.fit(0.3))
            self.play(FadeIn(sq), FadeIn(sql), run_time=b.fit(0.3))
            self.play(FadeIn(cost), run_time=b.fit(0.2))

        # 7 - N = 15 outcome histogram
        with self.beat() as b:
            clear(self, me, sq, sql, cost)
            p15 = order_finding_probs(7, 15, 8)
            X0, X1, Y0 = -5.8, 5.8, -2.4
            top = txt(r"$x = 7,\ N = 15$: \ 8 counting qubits, 256 outcomes", 32, SOFT).to_edge(UP, buff=1.0)
            base = hist_line = Line([X0, Y0, 0], [X1, Y0, 0]).set_stroke(GREY_B, 2)
            bars = sparse_hist(p15, X0, X1, Y0, 3.6, ACCENT2, vmax=0.25, width=7)
            w = (X1 - X0) / 256
            labs = VGroup(*[VGroup(Tex(str(m), font_size=30).set_color(SOFT).move_to([X0 + (m + 0.5) * w, Y0 - 0.3, 0]),
                                   Tex(rf"\tfrac{{{s}}}{{4}}", font_size=34).set_color(ACCENT).move_to([X0 + (m + 0.5) * w, Y0 + 4.0, 0]))
                            for s, m in enumerate((0, 64, 128, 192))])
            pl = Tex(r"P = \tfrac14 \text{ each}", font_size=36).set_color(ACCENT2).move_to([4.6, 0.4, 0])
            self.play(FadeIn(top), ShowCreation(base), run_time=0.6)
            self.play(LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.2), FadeIn(VGroup(*[l[0] for l in labs])), run_time=b.fit(0.4))
            self.play(FadeIn(VGroup(*[l[1] for l in labs])), FadeIn(pl), run_time=b.fit(0.3))

        # 8 - N = 21: peaks near multiples of 2048/6
        with self.beat() as b:
            clear(self, top, base, bars, labs, pl)
            p21 = order_finding_probs(2, 21, 11)
            top = txt(r"$x = 2,\ N = 21$: \ order 6, \ 11 counting qubits, 2048 outcomes", 32, SOFT).to_edge(UP, buff=1.0)
            base = Line([X0, Y0, 0], [X1, Y0, 0]).set_stroke(GREY_B, 2)
            bars = sparse_hist(p21, X0, X1, Y0, 3.6, ACCENT2, vmax=p21.max(), width=3)
            w = (X1 - X0) / 2048
            ticks = VGroup(*[Tex(str(m), font_size=26).set_color(SOFT).move_to([X0 + (m + 0.5) * w, Y0 - 0.3, 0]) for m in (0, 341, 683, 1024, 1365, 1707)])
            guides = VGroup(*[DashedLine([X0 + s * 2048 / 6 * w + 0.5 * w, Y0, 0], [X0 + s * 2048 / 6 * w + 0.5 * w, Y0 + 3.9, 0], dash_length=0.07)
                              .set_stroke(ACCENT, 1.5, opacity=0.7) for s in range(6)])
            gl = Tex(r"s \cdot \tfrac{2048}{6}", font_size=32).set_color(ACCENT).move_to([X0 + 2.5 * 2048 / 6 * w, Y0 + 4.2, 0])
            self.play(FadeIn(top), ShowCreation(base), run_time=0.6)
            self.play(ShowCreation(guides), FadeIn(gl), run_time=b.fit(0.25))
            self.play(LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.002), FadeIn(ticks), run_time=b.fit(0.4))

        # 9 - continued fractions
        with self.beat() as b:
            clear(self, top, base, bars, ticks, guides, gl)
            cf = Tex(r"\frac{341}{2048} = \cfrac{1}{6 + \cfrac{1}{170 + \cfrac{1}{2}}}", font_size=54).move_to([-3.2, 0.6, 0])
            cv = Tex(r"\text{convergents: } \; 0,\;\; \frac{1}{6},\;\; \frac{170}{1021},\;\; \frac{341}{2048}", font_size=40).move_to([2.8, 1.3, 0])
            cv[r"\frac{1}{6}"].set_color(ACCENT)
            chk = Tex(r"2^6 = 64 \equiv 1 \pmod{21} \;\Rightarrow\; r = 6 \;\checkmark", font_size=44).set_color(ACCENT2).move_to([0, -2.5, 0])
            self.play(Write(cf), run_time=b.fit(0.35))
            self.play(FadeIn(cv), run_time=b.fit(0.25))
            self.play(Write(chk), run_time=b.fit(0.25))

        # 10 - divisors of r
        with self.beat() as b:
            clear(self, cf, cv, chk)
            rows = VGroup(
                Tex(r"m = 1024: \;\; \tfrac{1024}{2048} = \tfrac12 \;\to\; 2^2 = 4 \not\equiv 1", font_size=42),
                Tex(r"m = 683: \;\; \tfrac{683}{2048} \approx \tfrac13 \;\to\; 2^3 = 8 \not\equiv 1", font_size=42),
            ).arrange(DOWN, buff=0.5, aligned_edge=LEFT).shift(0.6 * UP)
            why = txt(r"$s$ and $r$ share a factor: only a divisor of $r$ \ $\Rightarrow$ \ check and repeat", 32, ACCENT).next_to(rows, DOWN, buff=0.8)
            self.play(LaggedStartMap(FadeIn, rows, lag_ratio=0.4), run_time=b.fit(0.45))
            self.play(FadeIn(why), run_time=b.fit(0.25))

        # 11 - from the order to factors
        with self.beat() as b:
            clear(self, rows, why)
            idn = Tex(r"x^{r} - 1 = \big(x^{r/2} - 1\big)\big(x^{r/2} + 1\big) \equiv 0 \pmod N", font_size=54).shift(1.2 * UP)
            cond = txt(r"$r$ even \ and \ $x^{r/2} \not\equiv -1 \pmod N$", 36, SOFT).next_to(idn, DOWN, buff=0.6)
            res = Tex(r"\Rightarrow\;\; \gcd\!\big(x^{r/2} \pm 1,\ N\big) \text{ are non-trivial factors of } N", font_size=46).set_color(ACCENT).next_to(cond, DOWN, buff=0.6)
            self.play(Write(idn), run_time=b.fit(0.35))
            self.play(FadeIn(cond), run_time=b.fit(0.2))
            self.play(FadeIn(res), run_time=b.fit(0.25))

        # 12 - factoring 15
        with self.beat() as b:
            clear(self, idn, cond, res)
            st = VGroup(Tex(r"r = 4: \quad 7^{2} = 49 \equiv 4 \pmod{15}", font_size=48),
                        Tex(r"\gcd(4 - 1,\ 15) = 3, \qquad \gcd(4 + 1,\ 15) = 5", font_size=48)).arrange(DOWN, buff=0.5).shift(1.0 * UP)
            fin = Tex(r"15 = 3 \times 5", font_size=96).set_color(ACCENT).next_to(st, DOWN, buff=0.8)
            self.play(FadeIn(st[0]), run_time=b.fit(0.3))
            self.play(FadeIn(st[1]), run_time=b.fit(0.3))
            self.play(Write(fin), run_time=b.fit(0.2))

        # 13 - success probability
        with self.beat() as b:
            clear(self, st, fin)
            xs = [a for a in range(1, 15) if gcd(a, 15) == 1]
            cells = VGroup()
            for a in xs:
                r = order(a, 15)
                good = r % 2 == 0 and pow(a, r // 2, 15) != 14
                col = Y_COL if good else X_COL
                box = RoundedRectangle(width=1.35, height=1.5, corner_radius=0.12).set_stroke(col, 3).set_fill(GATE_FILL, 1)
                cells.add(VGroup(box, Tex(rf"x = {a}", font_size=32).move_to(box.get_center() + 0.3 * UP),
                                 Tex(rf"r = {r}", font_size=28).set_color(SOFT).move_to(box.get_center() + 0.25 * DOWN)))
            cells.arrange(RIGHT, buff=0.2).shift(0.4 * UP)
            note = VGroup(txt(r"$x = 1$: $r$ odd", 26, X_COL), txt(r"$x = 14$: $x^{r/2} \equiv -1$", 26, X_COL)).arrange(RIGHT, buff=0.8).next_to(cells, DOWN, buff=0.4)
            sc = txt(r"6 of 8 work \ (guarantee: at least $\tfrac12$ for odd $N$ with $\ge 2$ distinct prime factors)", 30, ACCENT).next_to(note, DOWN, buff=0.5)
            sc.set_max_width(12.8)
            self.play(LaggedStartMap(FadeIn, cells, shift=0.1 * UP, lag_ratio=0.1), run_time=b.fit(0.35))
            self.play(FadeIn(note), FadeIn(sc), run_time=b.fit(0.3))

        # 14 - the whole recipe
        with self.beat() as b:
            clear(self, cells, note, sc)
            steps = [r"$N$ even? \ $\Rightarrow$ \ 2 is a factor",
                     r"$N = a^{b}$ for a prime $a$? \ $\Rightarrow$ \ classical check finds $a$",
                     r"pick random $x$; \ $\gcd(x, N) > 1$? \ $\Rightarrow$ \ done",
                     r"\textbf{quantum:} find the order $r$ of $x$ modulo $N$",
                     r"$r$ even and $x^{r/2} \not\equiv -1$? \ $\Rightarrow$ \ $\gcd(x^{r/2} \pm 1, N)$"]
            lst = VGroup(*[VGroup(Tex(rf"{k + 1}.", font_size=36).set_color(ACCENT), txt(s, 34, ACCENT2 if k == 3 else WHITE)).arrange(RIGHT, buff=0.3)
                           for k, s in enumerate(steps)]).arrange(DOWN, buff=0.38, aligned_edge=LEFT).shift(0.2 * DOWN)
            lst.set_max_width(12.6)
            for it in lst:
                self.play(FadeIn(it, shift=0.1 * RIGHT), run_time=b.fit(0.17))

        # 15 - Shor's algorithm: complexity
        with self.beat() as b:
            clear(self, lst)
            nm = txt(r"Shor's algorithm", 56, ACCENT).shift(2.0 * UP)
            q = VGroup(txt("quantum", 34, ACCENT2), Tex(r"\sim L^{3}", font_size=60).set_color(ACCENT2)).arrange(DOWN, buff=0.3).move_to([-3.4, -0.3, 0])
            c = VGroup(txt("best known classical (number field sieve)", 30, X_COL),
                       Tex(r"\exp\!\Big(\Theta\big(L^{1/3}(\log L)^{2/3}\big)\Big)", font_size=48).set_color(X_COL)).arrange(DOWN, buff=0.3).move_to([3.0, -0.3, 0])
            sp = txt(r"faster than any polynomial in $L$", 28, SOFT).next_to(c, DOWN, buff=0.3)
            self.play(Write(nm), run_time=b.fit(0.25))
            self.play(FadeIn(q), run_time=b.fit(0.25))
            self.play(FadeIn(c), FadeIn(sp), run_time=b.fit(0.3))

        # 16 - RSA and today's hardware
        with self.beat() as b:
            clear(self, nm, q, c, sp)
            body = RoundedRectangle(width=1.6, height=1.3, corner_radius=0.15).set_stroke(ACCENT, 3).set_fill(GATE_FILL, 1)
            shackle = Arc(start_angle=0, angle=PI, radius=0.5).set_stroke(ACCENT, 6).next_to(body, UP, buff=-0.05)
            lock = VGroup(shackle, body, Tex(r"\mathrm{RSA}", font_size=34).move_to(body)).move_to([-4.2, 0.4, 0])
            t1 = txt(r"RSA security relies on factoring being hard", 36).move_to([1.6, 1.0, 0])
            t2 = txt(r"practical sizes need a large, error-corrected", 34, SOFT).next_to(t1, DOWN, buff=0.6)
            t3 = txt(r"quantum computer, which has not been built yet", 34, SOFT).next_to(t2, DOWN, buff=0.15)
            self.play(FadeIn(lock, scale=0.8), FadeIn(t1), run_time=b.fit(0.35))
            self.play(FadeIn(t2), FadeIn(t3), run_time=b.fit(0.35))
        self.play(FadeOut(VGroup(hd, lock, t1, t2, t3)), run_time=0.6)


# =========================================================================== Part 7
class V11_07_Outlook(NarratedScene):
    AUDIO_KEY = "part7"

    def construct(self):
        add_logo(self)

        # 0 - period finding
        with self.beat() as b:
            hd = header(self, r"6.\ The bigger picture")
            pattern = [ACCENT, Z_COL, X_COL, ACCENT2, Y_COL]
            dots = VGroup(*[Dot(radius=0.17).set_fill(pattern[k % 5], 1) for k in range(20)]).arrange(RIGHT, buff=0.38).shift(0.6 * UP)
            fl = Tex(r"f(x + r) = f(x)", font_size=50).next_to(dots, UP, buff=0.6)
            br = Brace(VGroup(dots[0], dots[4]), DOWN, buff=0.2).set_color(ACCENT)
            rl = Tex(r"r = \,?", font_size=40).set_color(ACCENT).next_to(br, DOWN, buff=0.1)
            q = txt(r"the QFT reveals the hidden period", 36, ACCENT2).to_edge(DOWN, buff=1.2)
            self.play(Write(fl), LaggedStartMap(FadeIn, dots, lag_ratio=0.05), run_time=b.fit(0.4))
            self.play(GrowFromCenter(br), FadeIn(rl), FadeIn(q), run_time=b.fit(0.3))

        # 1 - discrete logarithm
        with self.beat() as b:
            clear(self, dots, fl, br, rl, q)
            dl = Tex(r"\text{given } a \text{ and } b = a^{s} \pmod N, \quad \text{find } s", font_size=54).shift(0.8 * UP)
            nm = txt("the discrete logarithm problem", 36, ACCENT).next_to(dl, UP, buff=0.6)
            us = txt(r"underlies other public-key cryptosystems, including elliptic-curve cryptography", 30, SOFT).next_to(dl, DOWN, buff=0.7)
            us.set_max_width(12.6)
            self.play(FadeIn(nm), Write(dl), run_time=b.fit(0.45))
            self.play(FadeIn(us), run_time=b.fit(0.3))

        # 2 - the hidden subgroup problem
        with self.beat() as b:
            clear(self, dl, nm, us)
            cols = [ACCENT, Z_COL, X_COL, ACCENT2]
            R0 = 1.9
            ring = VGroup()
            for g in range(12):
                a = PI / 2 - TAU * g / 12
                p = R0 * np.array([np.cos(a), np.sin(a), 0])
                d = Circle(radius=0.3).set_stroke(cols[g % 4], 3).set_fill(GATE_FILL, 1).move_to(p)
                ring.add(VGroup(d, Tex(str(g), font_size=28).move_to(d)))
            ring.move_to([-3.4, -0.3, 0])
            gl = Tex(r"\mathbb{Z}_{12}", font_size=44).move_to(ring.get_center())
            H = Tex(r"H = \{0, 4, 8\}", font_size=44).set_color(ACCENT).move_to([2.9, 2.0, 0])
            txt1 = txt(r"$f$ is constant on each coset of $H$,", 32).next_to(H, DOWN, buff=0.5)
            txt2 = txt(r"and different on different cosets", 32).next_to(txt1, DOWN, buff=0.15)
            task = txt(r"task: find $H$", 34, ACCENT).next_to(txt2, DOWN, buff=0.45)
            ab = txt(r"finite abelian groups: the QFT solves it efficiently", 30, ACCENT2).next_to(task, DOWN, buff=0.5)
            ab.set_max_width(6.6)
            self.play(LaggedStartMap(FadeIn, ring, lag_ratio=0.05), FadeIn(gl), run_time=b.fit(0.25))
            self.play(FadeIn(H), *[Indicate(ring[g], color=ACCENT) for g in (0, 4, 8)], run_time=b.fit(0.2))
            self.play(FadeIn(txt1), FadeIn(txt2), FadeIn(task), run_time=b.fit(0.25))
            self.play(FadeIn(ab), run_time=b.fit(0.15))

        # 3 - non-abelian: graph isomorphism
        with self.beat() as b:
            clear(self, ring, gl, H, txt1, txt2, task, ab)

            def graph(pos, edges, col):
                vs = VGroup(*[Dot(np.array(p + (0,)), radius=0.11).set_fill(col, 1) for p in pos])
                es = VGroup(*[Line(vs[i].get_center(), vs[j].get_center()).set_stroke(GREY_B, 3) for i, j in edges])
                return VGroup(es, vs)
            g1 = graph([(0, 1), (1, 0.3), (0.6, -0.9), (-0.6, -0.9), (-1, 0.3)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)], Z_COL)
            g2 = graph([(0, 1.1), (-0.8, 0.3), (0.8, 0.3), (0.8, -0.9), (-0.8, -0.9)], [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (4, 1)], ACCENT2)
            gs = VGroup(g1, Tex(r"\overset{?}{\cong}", font_size=60), g2).arrange(RIGHT, buff=0.9).scale(1.1).shift(1.0 * UP)
            t1 = txt(r"graph isomorphism: a hidden subgroup problem in a non-abelian group", 32).next_to(gs, DOWN, buff=0.8)
            t2 = txt(r"no efficient quantum algorithm is known", 36, X_COL).next_to(t1, DOWN, buff=0.4)
            self.play(FadeIn(gs), run_time=b.fit(0.3))
            self.play(FadeIn(t1), run_time=b.fit(0.25))
            self.play(FadeIn(t2), run_time=b.fit(0.2))

        # 4 - recap
        with self.beat() as b:
            clear(self, gs, t1, t2)
            rt = txt("Recap", 52).to_edge(UP, buff=0.9)
            items = VGroup(
                txt(r"DFT: periodic structure $\Rightarrow$ sharp peaks", 36),
                txt(r"QFT: the same map on $2^n$ amplitudes, with $\sim n^2$ gates", 36),
                txt(r"Phase estimation: QFT$^\dagger$ reads out an eigenvalue's phase", 36),
                txt(r"Order finding $+$ continued fractions $\Rightarrow$ efficient factoring", 36),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).next_to(rt, DOWN, buff=0.6)
            items.set_max_width(12.4)
            nums = VGroup(*[Tex(rf"{k + 1}.", font_size=36).set_color(ACCENT).next_to(it, LEFT, buff=0.25) for k, it in enumerate(items)])
            self.play(FadeIn(rt), run_time=0.5)
            for it, nmb in zip(items, nums):
                self.play(FadeIn(nmb), FadeIn(it, shift=0.1 * RIGHT), run_time=b.fit(0.2))

        # 5 - next: quantum search
        with self.beat() as b:
            clear(self, rt, items, nums)
            nx = txt("Next video", 34, SOFT).shift(2.5 * UP)
            qt = txt("Quantum Search", 68, ACCENT).next_to(nx, DOWN, buff=0.3)
            row = VGroup(*[Square(0.55).set_stroke(GREY_B, 2).set_fill(GATE_FILL, 1) for _ in range(16)]).arrange(RIGHT, buff=0.12).next_to(qt, DOWN, buff=0.9)
            sub = txt("searching without any structure at all", 32, SOFT).next_to(row, DOWN, buff=0.5)
            self.play(FadeIn(nx), Write(qt), run_time=b.fit(0.35))
            self.play(LaggedStartMap(FadeIn, row, lag_ratio=0.04), FadeIn(sub), run_time=b.fit(0.3))
            self.play(row[11].animate.set_fill(ACCENT, 0.9), run_time=0.6)
        self.wait(0.8)
        self.play(FadeOut(VGroup(hd, nx, qt, row, sub)), run_time=0.8)
