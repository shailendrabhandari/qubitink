"""Video 12 - Title, Part 1 (the problem), Part 2 (the oracle), Part 3 (the Grover iteration, 3D city).

Render with:  bash make.sh 12 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v12_common import *
from qilib.narrated import NarratedScene

BITS = [format(k, "03b") for k in range(8)]
RULES = [lambda a, b, c: a or b, lambda a, b, c: not b, lambda a, b, c: (not a) or c]


# =========================================================================== Title
class V12_00_Title(Scene):
    def construct(self):
        field = DotField(cols=64, rows=36, width=14.4, height=8.2, radius=0.035)
        field.paint(slice(None), GREY_C, 0.6)
        k = 6 * 64 + 53
        d = np.linalg.norm(field.pts - field.pts[k], axis=1)
        title = txt(r"Quantum Search", 92)
        sub = txt(r"finding one answer among millions", 38, SOFT)
        logo = ImageMobject(LOGO_FILE, height=1.4) if os.path.exists(LOGO_FILE) else None
        grp = Group(*([logo] if logo is not None else []), title, sub).arrange(DOWN, buff=0.4)
        back = Rectangle(width=11.0, height=grp.get_height() + 0.9).set_stroke(width=0).set_fill(BG, 0.88).move_to(grp)
        tag = txt(r"Qubit Ink $\cdot$ Video 12", 28, GREY_C).to_corner(DL, buff=0.35).set_backstroke(BG, 12)
        t = ValueTracker(0)

        def ripple(m):
            m.paint(slice(None), GREY_C, 0.6)
            r = t.get_value()
            m.paint(np.abs(d - r) < 0.35, ACCENT2, 0.9)
            m.paint(np.abs(d - r + 1.1) < 0.2, ITEM, 0.7)
            m.paint([k], SOL, 1)
        self.add(field)
        field.add_updater(ripple)
        self.play(t.animate.set_value(3.5), FadeIn(back), *([FadeIn(logo, scale=0.85)] if logo is not None else []), run_time=0.9, rate_func=linear)
        self.play(t.animate.set_value(9), Write(title), run_time=1.6, rate_func=linear)
        self.play(t.animate.set_value(13), FadeIn(sub, shift=0.2 * UP), FadeIn(tag), run_time=1.0, rate_func=linear)
        star = GlowDot(field.pts[k], radius=0.5, color=SOL)
        self.play(FadeIn(star, scale=3), run_time=0.7)
        self.wait(1.6)
        field.clear_updaters()
        self.play(*map(FadeOut, [field, back, title, sub, tag, star] + ([logo] if logo is not None else [])), run_time=0.8)


# =========================================================================== Part 1
class V12_01_Problem(NarratedScene):
    AUDIO_KEY = "part1"

    def construct(self):
        add_logo(self)

        # 0 - structure, then no structure
        with self.beat() as b:
            pal = [ITEM, ACCENT2, SOL, BAD]
            dots = VGroup(*[Dot(radius=0.17).set_fill(pal[k % 4], 1) for k in range(28)]).arrange(RIGHT, buff=0.12)
            t1 = txt("Video 11: hidden periods", 36, SOFT).shift(1.6 * UP)
            arcs = VGroup(*[ArcBetweenPoints(dots[k].get_top() + 0.05 * UP, dots[k + 4].get_top() + 0.05 * UP, angle=-PI / 2).set_stroke(GREY_B, 2)
                            for k in range(2, 24, 4)])
            self.play(LaggedStartMap(FadeIn, dots, scale=0.3, lag_ratio=0.03), FadeIn(t1), run_time=b.fit(0.25))
            self.play(LaggedStartMap(ShowCreation, arcs, lag_ratio=0.12), run_time=b.fit(0.25))
            rng = np.random.default_rng(5)
            tgt = VGroup(*[Dot([rng.uniform(-6, 6), rng.uniform(-2.6, 2.2), 0], radius=0.17).set_fill(GREY_C, 1) for _ in dots])
            t2 = txt("now: no structure at all", 44, ACCENT).to_edge(UP, buff=0.8)
            self.play(FadeOut(arcs), FadeOut(t1), Transform(dots, tgt, path_arc=1.0), FadeIn(t2), run_time=b.fit(0.3))

        # 1 - binary search in a sorted list
        with self.beat() as b:
            clear(self, dots, t2)
            ttl = txt("sorted by name: halve, and halve again", 38).to_edge(UP, buff=0.8)
            W, x0, y = 11.0, -5.5, 2.0
            full = Rectangle(width=W, height=0.5).set_stroke(GREY_B, 2).set_fill(ITEM, 0.75).move_to([0, y, 0])
            cnt = Text("1,000,000", font="DejaVu Sans", font_size=28).set_color(SOFT).next_to(full, DOWN, buff=0.12)
            self.play(FadeIn(ttl), GrowFromEdge(full, LEFT), FadeIn(cnt), run_time=b.fit(0.22))
            lo, hi, rows = 0.0, 1.0, VGroup(full, cnt)
            target = 0.6357
            for s in range(5):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if target > mid else (lo, mid)
                yy = y - 0.8 * (s + 1) - 0.1
                ghost = Rectangle(width=W, height=0.34).set_stroke(GREY_D, 1).set_fill(GREY_E, 0.35).move_to([0, yy, 0])
                bar = Rectangle(width=W * (hi - lo), height=0.34).set_stroke(width=0).set_fill(interpolate_color(ITEM, SOL, (s + 1) / 5), 0.95)
                bar.move_to([x0 + W * (lo + hi) / 2, yy, 0])
                self.play(FadeIn(ghost), FadeIn(bar, shift=0.3 * DOWN), run_time=b.fit(0.07))
                rows.add(ghost, bar)
            res = Tex(r"2^{20} > 1{,}000{,}000 \;\Rightarrow\; \text{about } 20 \text{ steps}", font_size=46).set_color(SOL).move_to([0, -3.0, 0])
            self.play(Write(res), run_time=b.fit(0.2))

        # 2 - unsorted: the reverse lookup
        with self.beat() as b:
            clear(self, ttl, rows, res)
            field = DotField(center=[0, -0.6, 0])
            q = VGroup(txt(r"number: \texttt{555-0142}", 38), Tex(r"\longrightarrow", font_size=44).set_color(GREY_B), txt("name: ?", 38, SOL)).arrange(RIGHT, buff=0.5).to_edge(UP, buff=0.75)
            note = txt("each dot: about 280 entries", 24, GREY_C).move_to([0, -3.05, 0])
            self.play(FadeIn(q), FadeIn(field), FadeIn(note), run_time=b.fit(0.3))
            tr = ValueTracker(0)
            n = field.nx * field.ny
            tgt_i = n // 2 + 27

            def scan(m):
                i = int(tr.get_value() * n)
                m.paint(slice(None), ITEM, 0.85)
                m.paint(slice(0, i), GREY_D, 0.6)
                m.paint(slice(max(0, i - 40), i), ACCENT2, 1)
                if i > tgt_i:
                    m.paint([tgt_i], SOL, 1)
            field.add_updater(scan)
            self.play(tr.animate.set_value(0.06), run_time=b.fit(0.5), rate_func=linear)

        # 3 - half a million checks
        with self.beat() as b:
            num = counter(lambda: tr.get_value() * 1e6, [0, 2.35, 0], 46, ACCENT2)
            lab = txt("entries checked", 28, SOFT).move_to([0, 1.8, 0])
            self.play(FadeOut(q), FadeIn(num), FadeIn(lab), run_time=0.5)
            self.play(tr.animate.set_value(0.5 + 27.8 / n), run_time=b.fit(0.45), rate_func=linear)
            star = GlowDot(field.pts[tgt_i], radius=0.45, color=SOL)
            ring = Circle(radius=0.22).set_stroke(SOL, 3).move_to(field.pts[tgt_i])
            avg = Tex(r"\text{average} \approx \tfrac{N}{2}", font_size=42).set_color(SOL).move_to([4.6, 2.2, 0])
            self.play(FadeIn(star), ShowCreation(ring), FadeIn(avg), run_time=b.fit(0.15))

        # 4 - 785
        with self.beat() as b:
            clear(self, num, lab, field, star, ring, avg, note)
            tr2 = ValueTracker(0)
            L = 10.5
            r1 = always_redraw(lambda: Rectangle(width=max(0.01, L * tr2.get_value()), height=0.7).set_stroke(width=0).set_fill(BAD, 0.85)
                               .move_to([-5.4 + L * tr2.get_value() / 2, 1.2, 0]))
            c1 = counter(lambda: 5e5 * tr2.get_value(), [-4.0, 2.05, 0], 40, BAD)
            l1 = txt("classical checks (average)", 32, SOFT).move_to([-0.3, 2.05, 0])
            self.play(FadeIn(l1), run_time=0.4)
            self.add(r1, c1)
            self.play(tr2.animate.set_value(1), run_time=b.fit(0.3))
            r2 = Rectangle(width=L * 785 / 5e5, height=0.7).set_stroke(SOL, 2).set_fill(SOL, 1).move_to([-5.4 + L * 785 / 1e6, -1.4, 0])
            c2 = Text("785", font="DejaVu Sans", font_size=72).set_color(SOL).move_to([-3.9, -1.4, 0])
            l2 = txt("quantum search steps", 32, SOFT).next_to(c2, RIGHT, buff=0.5)
            self.play(FadeIn(r2, scale=3), FadeIn(c2, shift=0.2 * RIGHT), FadeIn(l2), Flash(r2.get_center(), color=SOL), run_time=b.fit(0.2))
            sc = txt(r"same scale, $N = 1{,}000{,}000$", 26, GREY_C).move_to([0, -2.9, 0])
            self.play(FadeIn(sc), run_time=0.4)

        # 5 - the myth, and the real story
        with self.beat() as b:
            clear(self, r1, c1, l1, r2, c2, l2, sc)
            myth = txt("``it tries all the answers at the same time''", 46).shift(1.8 * UP)
            self.play(Write(myth), run_time=b.fit(0.25))
            strike = Line(myth.get_left() + 0.15 * LEFT, myth.get_right() + 0.15 * RIGHT).set_stroke(BAD, 6)
            self.play(ShowCreation(strike), myth.animate.set_opacity(0.45), run_time=0.6)
            ph = ValueTracker(0)
            xs = np.linspace(-5.8, -0.9, 160)

            def wv(y0, f, col):
                return VMobject().set_points_as_corners([[x, y0 + f(x), 0] for x in xs]).set_stroke(col, 4)
            w1 = always_redraw(lambda: wv(-0.2, lambda x: 0.32 * np.sin(4 * x - ph.get_value()), ITEM))
            w2 = always_redraw(lambda: wv(-1.1, lambda x: 0.32 * np.sin(4 * x + ph.get_value()), ACCENT2))
            w3 = always_redraw(lambda: wv(-2.3, lambda x: 0.32 * (np.sin(4 * x - ph.get_value()) + np.sin(4 * x + ph.get_value())), SOL))
            li = txt("interference", 34, SOFT).move_to([-3.35, -3.35, 0])
            pl = Plane(o=[2.6, -2.7, 0], r=2.3, low=0, labels=False)
            v = always_redraw(lambda: pl.vec(0.15 + 0.17 * ph.get_value(), SOL))
            lr = txt("a steady rotation", 34, SOFT).move_to([4.0, -3.35, 0])
            self.play(FadeIn(w1), FadeIn(w2), FadeIn(w3), FadeIn(li), run_time=0.6)
            self.play(FadeIn(pl), FadeIn(v), FadeIn(lr), run_time=0.6)
            self.play(ph.animate.set_value(8), run_time=b.fit(0.42), rate_func=linear)

        # 6 - the plan
        with self.beat() as b:
            clear(self, myth, strike, w1, w2, w3, li, pl, v, lr)
            ic1 = Tex(r"f(x) \in \{0, 1\}", font_size=44)
            ic2 = AmpBars(grover_trace(8, [5], 1)[2], [5], width=2.6, scale=1.4)
            p0 = Plane(r=1.2, low=0, labels=False); ic3 = VGroup(p0, p0.vec(1.1, SOL))
            ic4 = build_circuit(3, [[("g", w, "H") for w in range(3)], ("cu", {0: 1, 1: 1}, 2, "Z"), [("g", w, "H") for w in range(3)]], step=0.9, gap=0.6, font_size=26)
            ic5 = Tex(r"\sqrt{N}", font_size=80).set_color(SOL)
            cs = VGroup(*[card(t, i, width=2.55, height=3.5, size=27) for t, i in
                          (("the problem", ic1), ("the algorithm", ic2), ("the geometry", ic3), ("the circuit", ic4), ("the limits", ic5))]).arrange(RIGHT, buff=0.18)
            for k, c in enumerate(cs):
                self.play(FadeIn(c, shift=0.25 * UP), run_time=b.fit(0.14))
        clear(self, cs)


# =========================================================================== Part 2
class V12_02_Oracle(NarratedScene):
    AUDIO_KEY = "part2"

    def construct(self):
        add_logo(self)

        # 0 - N items, n bits
        with self.beat() as b:
            hd = header(self, r"1.\ The oracle")
            boxes = VGroup(*[Square(1.05).set_stroke(ITEM, 2.5).set_fill(GATE_FILL, 1) for _ in range(8)]).arrange(RIGHT, buff=0.3).shift(0.8 * UP)
            nums = VGroup(*[Tex(str(k), font_size=46).move_to(bx) for k, bx in enumerate(boxes)])
            bits = VGroup(*[Tex(s, font_size=34).set_color(ACCENT2).next_to(bx, DOWN, buff=0.2) for s, bx in zip(BITS, boxes)])
            eq = Tex(r"N = 2^n \qquad (n = 3:\; N = 8)", font_size=50).move_to([0, -1.9, 0])
            self.play(LaggedStart(*[FadeIn(VGroup(x, y), shift=0.2 * UP) for x, y in zip(boxes, nums)], lag_ratio=0.12), run_time=b.fit(0.35))
            self.play(LaggedStartMap(FadeIn, bits, lag_ratio=0.1), Write(eq), run_time=b.fit(0.35))

        # 1 - the function f
        with self.beat() as b:
            fd = Tex(r"f(x) = \begin{cases} 1 & x \text{ is a solution} \\ 0 & \text{otherwise} \end{cases}", font_size=46).move_to([-2.2, -2.0, 0])
            m = Tex(r"M = \text{number of solutions}", font_size=40).set_color(SOL).move_to([4.0, -2.0, 0])
            self.play(FadeOut(eq), Write(fd), run_time=b.fit(0.3))
            fv = VGroup(*[Tex("1" if k == 5 else "0", font_size=44).set_color(SOL if k == 5 else GREY_C).next_to(bx, UP, buff=0.22) for k, bx in enumerate(boxes)])
            fl = Tex("f(x)", font_size=36).set_color(SOFT).next_to(fv, LEFT, buff=0.35)
            self.play(LaggedStartMap(FadeIn, fv, lag_ratio=0.1), FadeIn(fl), boxes[5].animate.set_stroke(SOL, 5), run_time=b.fit(0.25))
            self.play(FadeIn(m), run_time=b.fit(0.15))

        # 2 - a black box, counted in queries
        with self.beat() as b:
            clear(self, boxes, nums, bits, fv, fl, fd, m)
            box = RoundedRectangle(width=3.2, height=2.2, corner_radius=0.2).set_stroke(ACCENT2, 4).set_fill("#05070B", 1)
            ol = txt("oracle", 44).move_to(box)
            q = ValueTracker(0)
            qn = always_redraw(lambda: Text(f"queries: {int(q.get_value() + 1e-6)}", font="DejaVu Sans", font_size=36).set_color(SOL).move_to([0, -2.6, 0]))
            self.play(FadeIn(box), FadeIn(ol), FadeIn(qn), run_time=0.6)
            for x in (2, 6, 5):
                tk = VGroup(Circle(radius=0.42).set_stroke(ITEM, 3).set_fill(GATE_FILL, 1), Tex(str(x), font_size=42)).move_to([-5.5, 0, 0])
                good = x == 5
                an = VGroup(txt("yes" if good else "no", 46, GOOD if good else BAD)).move_to([2.4, 0, 0])
                self.play(FadeIn(tk), run_time=0.25)
                self.play(tk.animate.move_to([-1.0, 0, 0]).set_opacity(0), box.animate.set_stroke(SOL, 7), run_time=b.fit(0.11))
                self.play(q.animate.increment_value(1), FadeIn(an, shift=1.2 * RIGHT), box.animate.set_stroke(ACCENT2, 4), run_time=b.fit(0.09))
                self.play(FadeOut(an, shift=0.8 * RIGHT), run_time=0.3)

        # 3 - recognizing is not knowing: a lock and its keys
        with self.beat() as b:
            clear(self, box, ol, qn)
            lk = lock_icon().scale(1.5).move_to([3.0, 0.2, 0])
            t = VGroup(txt("recognizing a solution", 40, GOOD), Tex(r"\neq", font_size=56), txt("knowing a solution", 40, BAD)).arrange(RIGHT, buff=0.5).to_edge(UP, buff=1.0)
            self.play(FadeIn(lk), run_time=0.5)
            keys = [key_icon(GREY_B, (0.2, 0.2, 0.42)), key_icon(GREY_B, (0.42, 0.2, 0.2)), key_icon(GREY_B, (0.25, 0.42, 0.2))]
            for k, ky in enumerate(keys):
                ky.scale(1.1).move_to([-4.4, 1.0 - 1.2 * k, 0])
            self.play(LaggedStart(*[FadeIn(ky, shift=0.3 * RIGHT) for ky in keys], lag_ratio=0.2), run_time=b.fit(0.15))
            for k, ky in enumerate(keys):
                home = ky.get_center().copy()
                self.play(ky.animate.move_to([1.0, 0.0, 0]), run_time=b.fit(0.08))
                if k < 2:
                    c = cross(0.8).next_to(ky, UP, buff=0.3)
                    self.play(FadeIn(c), ky.animate.set_opacity(0.3), run_time=0.25)
                    self.play(FadeOut(c), ky.animate.move_to(home), run_time=0.35)
                else:
                    lo = lock_icon(GOOD, opened=True).scale(1.5).move_to(lk, aligned_edge=DOWN)
                    self.play(Transform(lk, lo), ky.animate.set_color(SOL), FadeIn(tick(0.8).next_to(ky, UP, buff=0.3)), run_time=0.5)
            self.play(Write(t), run_time=b.fit(0.2))

        # 4 - three switches, three rules
        with self.beat() as b:
            clear(self, *[m for m in self.mobjects if isinstance(m, VMobject) and m is not hd])
            sws = VGroup(*[switch(False, l, 1.3) for l in "abc"]).arrange(DOWN, buff=0.6).move_to([-4.6, 0.1, 0])
            rl = VGroup(txt(r"1.\ \ $a$ or $b$ is on", 40), txt(r"2.\ \ $b$ is off", 40), txt(r"3.\ \ if $a$ is on, then $c$ is on", 40)).arrange(DOWN, buff=0.75, aligned_edge=LEFT).move_to([1.7, 0.1, 0])
            pn = panel(rl, buff=0.5)
            self.play(LaggedStartMap(FadeIn, sws, shift=0.2 * RIGHT, lag_ratio=0.3), run_time=b.fit(0.3))
            self.play(FadeIn(pn), run_time=0.3)
            for r in rl:
                self.play(FadeIn(r, shift=0.15 * RIGHT), run_time=b.fit(0.14))

        # 5 - checking one guess
        with self.beat() as b:
            def setsw(vals, rt):
                self.play(*[Transform(s[:2], switch(v, None, 1.3).move_to(s[0])) for s, v in zip(sws, vals)], run_time=rt)

            def marks(vals):
                return VGroup(*[(tick(0.6) if f(*vals) else cross(0.7)).next_to(pn, RIGHT, buff=0.45).set_y(r.get_y()) for f, r in zip(RULES, rl)])
            old = None
            for vals in ((1, 1, 0), (0, 0, 1), (1, 0, 0)):
                setsw(vals, b.fit(0.09))
                mk = marks(vals)
                self.play(*([FadeOut(old)] if old else []), LaggedStartMap(FadeIn, mk, scale=0.4, lag_ratio=0.3), run_time=b.fit(0.13))
                old = mk

        # 6 - the whole table
        with self.beat() as b:
            clear(self, sws, rl, pn, old)
            col = [-4.2, -1.6, 0.4, 2.4, 4.6]
            hdr = VGroup(*[t.move_to([x, 2.75, 0]) for t, x in zip((Tex("a\\,b\\,c", font_size=38), txt("rule 1", 30, SOFT), txt("rule 2", 30, SOFT), txt("rule 3", 30, SOFT), txt("solution?", 30, SOFT)), col)])
            self.play(FadeIn(hdr), run_time=0.4)
            rows = VGroup()
            for k in range(8):
                v, y = [int(c) for c in BITS[k]], 2.1 - 0.68 * k
                r = VGroup(Tex(BITS[k], font_size=40).move_to([col[0], y, 0]))
                ok = [bool(f(*v)) for f in RULES]
                for o, x in zip(ok + [all(ok)], col[1:]):
                    r.add((tick(0.38) if o else cross(0.42)).move_to([x, y, 0]))
                rows.add(r)
                self.play(FadeIn(r, shift=0.1 * DOWN), run_time=b.fit(0.065))
            hl = RoundedRectangle(width=10.6, height=0.62, corner_radius=0.12).set_stroke(SOL, 4).move_to([0.2, 2.1 - 0.68 * 5, 0])
            self.play(ShowCreation(hl), *[r.animate.set_opacity(0.3) for k, r in enumerate(rows) if k != 5], run_time=b.fit(0.15))

        # 7 - the quantum oracle flips a sign
        with self.beat() as b:
            clear(self, hdr, rows, hl)
            tr = grover_trace(8, [5], 1)
            bars = AmpBars(tr[0], [5], center=[0, -0.9, 0], width=8.5, scale=4.0)
            lb = VGroup(*[Tex(rf"|{s}\rangle", font_size=30).set_color(SOL if k == 5 else SOFT).move_to([bars.x(k), -2.85, 0]) for k, s in enumerate(BITS)])
            fo = Tex(r"O\,|x\rangle = (-1)^{f(x)}\,|x\rangle", font_size=56).to_edge(UP, buff=0.9)
            fo["(-1)^{f(x)}"].set_color(SOL)
            self.play(LaggedStartMap(GrowFromEdge, bars.rects, edge=DOWN, lag_ratio=0.05), ShowCreation(bars.base), FadeIn(lb), run_time=b.fit(0.2))
            self.play(Write(fo), run_time=b.fit(0.25))
            sweep = Rectangle(width=0.5, height=3.6).set_stroke(width=0).set_fill(ACCENT2, 0.25).move_to([-4.6, -0.7, 0])
            self.play(sweep.animate.move_to([4.6, -0.7, 0]), bars.to(tr[1]), run_time=b.fit(0.25))
            self.play(FadeOut(sweep), run_time=0.3)

        # 8 - but a sign is invisible
        with self.beat() as b:
            clear(self, fo, lb, bars, run_time=0.5)
            L = AmpBars(tr[1], [5], center=[-3.6, 0, 0], width=5.4, scale=3.6)
            Rb = AmpBars(tr[1] ** 2, [5], center=[3.6, 0, 0], width=5.4, scale=10)
            tl, trr = txt("amplitudes", 36).move_to([-3.6, 2.3, 0]), txt("measured probabilities", 36).move_to([3.6, 2.3, 0])
            sq = VGroup(Arrow([-0.65, 0.6, 0], [0.65, 0.6, 0], buff=0, thickness=4).set_color(ACCENT2), Tex(r"|\cdot|^2", font_size=36).set_color(ACCENT2).move_to([0, 1.05, 0]))
            Rb.rects[5].set_fill(ITEM).set_stroke(ITEM)
            self.play(FadeIn(L), FadeIn(tl), run_time=b.fit(0.12))
            self.play(GrowArrow(sq[0]), FadeIn(sq[1]), FadeIn(trr), TransformFromCopy(L.rects, Rb.rects), ShowCreation(Rb.base), run_time=b.fit(0.2))
            e = txt("all equal: the mark is invisible", 34, BAD).move_to([3.6, -1.2, 0])
            self.play(FadeIn(e), run_time=0.5)
            n = txt(r"needed: hidden sign $\longrightarrow$ visible probability", 42, SOL).move_to([0, -2.75, 0])
            self.play(Write(n), run_time=b.fit(0.22))
        clear(self, hd, L, Rb, tl, trr, sq, e, n)


# =========================================================================== Part 3
class V12_03_Iteration(NarratedScene):
    AUDIO_KEY = "part3"

    def construct(self):
        add_logo(self)
        tr = grover_trace(8, [5], 2)

        def pct(a):
            return a[5] ** 2

        # 0 - Hadamards
        with self.beat() as b:
            hd = header(self, r"2.\ The Grover iteration")
            c = build_circuit(3, [[("g", w, "H") for w in range(3)]], step=1.0, gap=1.1, pad=1.4, labels=[r"|0\rangle"] * 3, font_size=40).move_to([0, 0.2, 0])
            self.play(ShowCreation(c[0]), FadeIn(c[2]), run_time=b.fit(0.25))
            self.play(LaggedStartMap(FadeIn, c[1], scale=0.5, lag_ratio=0.3), run_time=b.fit(0.3))

        # 1 - uniform amplitudes
        bars = AmpBars(tr[0], [5], center=[-2.2, -1.0, 0], width=8.0, scale=3.3)
        lb = VGroup(*[Tex(s, font_size=30).set_color(SOL if k == 5 else SOFT).move_to([bars.x(k), -3.1, 0]) for k, s in enumerate(BITS)])
        pv = ValueTracker(1 / 8)
        gx, gy0, gh = 5.0, -2.5, 4.4
        gframe = RoundedRectangle(width=0.9, height=gh, corner_radius=0.1).set_stroke(GREY_B, 2).move_to([gx, gy0 + gh / 2, 0])
        gfill = always_redraw(lambda: Rectangle(width=0.78, height=max(0.01, (gh - 0.12) * pv.get_value())).set_stroke(width=0).set_fill(SOL, 0.9)
                              .move_to([gx, gy0 + 0.06, 0], aligned_edge=DOWN))
        gnum = always_redraw(lambda: Text(f"{100 * pv.get_value():.1f}%", font="DejaVu Sans", font_size=34).set_color(SOL).move_to([gx, gy0 + gh + 0.4, 0]))
        glab = txt("chance of success", 26, SOFT).move_to([gx, gy0 - 0.35, 0])
        with self.beat() as b:
            clear(self, c)
            self.play(ShowCreation(bars.base), LaggedStartMap(GrowFromEdge, bars.rects, edge=DOWN, lag_ratio=0.06), FadeIn(lb), run_time=b.fit(0.25))
            al = Tex(r"\frac{1}{\sqrt 8} \approx 0.35", font_size=40).move_to([-2.2, 1.5, 0])
            self.play(FadeIn(al), run_time=b.fit(0.12))
            self.play(FadeIn(gframe), FadeIn(gfill), FadeIn(gnum), FadeIn(glab), run_time=b.fit(0.15))

        step = lambda s, col: txt(s, 40, col).move_to([-2.2, 2.85, 0])
        # 2 - oracle
        with self.beat() as b:
            s1 = step("step 1: the oracle flips the sign", BAD)
            self.play(FadeOut(al), FadeIn(s1), run_time=0.5)
            self.play(bars.to(tr[1]), run_time=b.fit(0.4))

        # 3 - the mean
        with self.beat() as b:
            old = bars.level(tr[0].mean(), GREY_C, 2)
            ml = bars.level(tr[0].mean())
            self.play(ShowCreation(ml), run_time=b.fit(0.2))
            self.add(old, ml)
            mt = txt("average", 30, ACCENT2).move_to([2.95, bars.y(tr[1].mean()), 0])
            self.play(Transform(ml, bars.level(tr[1].mean())), FadeIn(mt), run_time=b.fit(0.3))

        # 4 - reflection about the mean
        with self.beat() as b:
            s2 = step("step 2: reflect about the average", ACCENT2)
            self.play(FadeOut(s1), FadeOut(old), FadeIn(s2), run_time=0.5)
            m = tr[1].mean()
            arrs = VGroup(*[Arrow([bars.x(k) + 0.0, bars.y(tr[1][k]), 0], [bars.x(k), bars.y(2 * m - tr[1][k]), 0], buff=0, thickness=3).set_color(WHITE) for k in (1, 5)])
            ghost = bars.rects.copy().set_fill(opacity=0.15).set_stroke(opacity=0.35)
            self.play(LaggedStartMap(GrowArrow, arrs, lag_ratio=0.5), run_time=b.fit(0.3))
            self.add(ghost, bars.rects, arrs)
            self.play(bars.to(tr[2]), run_time=b.fit(0.35))
            self.play(FadeOut(ghost), FadeOut(arrs), run_time=0.4)

        # 5 - the gain
        with self.beat() as b:
            nm = Tex(r"0.35 \to 0.88", font_size=40).set_color(SOL).move_to([bars.x(5) - 2.0, bars.y(tr[2][5]) - 0.1, 0])
            self.play(FadeIn(nm, shift=0.1 * RIGHT), run_time=b.fit(0.2))
            self.play(pv.animate.set_value(pct(tr[2])), run_time=b.fit(0.35))

        # 6 - second round
        with self.beat() as b:
            s3 = step("Grover iteration $=$ flip $+$ reflect", SOL)
            self.play(FadeOut(s2), FadeOut(nm), FadeIn(s3), run_time=b.fit(0.12))
            self.wait(b.fit(0.1))
            self.play(bars.to(tr[3]), run_time=b.fit(0.12))
            self.play(Transform(ml, bars.level(tr[3].mean())), mt.animate.set_y(bars.y(tr[3].mean())), run_time=b.fit(0.1))
            self.play(bars.to(tr[4]), run_time=b.fit(0.14))
            self.play(pv.animate.set_value(pct(tr[4])), run_time=b.fit(0.15))

        # 7 - interference: new amplitude = 2 mean - old
        with self.beat() as b:
            clear(self, bars, lb, ml, mt, s3, gframe, gfill, gnum, glab)
            a, mean = tr[0][0], tr[1].mean()
            f = Tex(r"\text{new amplitude} = 2 \times \text{average} - \text{old amplitude}", font_size=42).to_edge(UP, buff=0.95)
            S, y0 = 4.2, -2.3

            def blk(x, lo, hi, col, op=0.85):
                return Rectangle(width=1.0, height=S * abs(hi - lo)).set_stroke(col, 2).set_fill(col, op).move_to([x, y0 + S * (lo + hi) / 2, 0])
            base = Line([-6, y0, 0], [6, y0, 0]).set_stroke(GREY_B, 2)
            tw, ts = txt("a wrong answer", 34, ITEM).move_to([-3.2, y0 - 0.45, 0]), txt("the solution", 34, SOL).move_to([3.2, y0 - 0.45, 0])
            self.play(Write(f), ShowCreation(base), FadeIn(tw), FadeIn(ts), run_time=b.fit(0.2))
            w1, s1_ = blk(-4.6, 0, 2 * mean, ACCENT2), blk(1.8, 0, 2 * mean, ACCENT2)
            self.play(GrowFromEdge(w1, DOWN), GrowFromEdge(s1_, DOWN), run_time=b.fit(0.12))
            w2 = blk(-3.2, 2 * mean - a, 2 * mean, BAD, 0.35)
            s2_ = blk(3.2, 2 * mean, 2 * mean + a, GOOD, 0.85)
            lw, ls = Tex(r"-\,0.35", font_size=32).next_to(w2, UP, buff=0.1).set_color(BAD), Tex(r"+\,0.35", font_size=32).next_to(s2_, UP, buff=0.1).set_color(GOOD)
            self.play(FadeIn(w2, shift=0.4 * DOWN), FadeIn(s2_, shift=0.4 * UP), FadeIn(lw), FadeIn(ls), run_time=b.fit(0.15))
            w3, s3_ = blk(-1.8, 0, 2 * mean - a, ITEM), blk(4.6, 0, 2 * mean + a, SOL)
            nw, ns = Tex("0.18", font_size=36).next_to(w3, UP, buff=0.1).set_color(ITEM), Tex("0.88", font_size=36).next_to(s3_, UP, buff=0.1).set_color(SOL)
            self.play(GrowFromEdge(w3, DOWN), GrowFromEdge(s3_, DOWN), FadeIn(nw), FadeIn(ns), run_time=b.fit(0.15))
            g7 = VGroup(f, base, tw, ts, w1, s1_, w2, s2_, lw, ls, w3, s3_, nw, ns)

        # 8 - the reflection as a circuit
        with self.beat() as b:
            clear(self, g7)
            H = lambda: [("g", w, "H") for w in range(3)]
            cc = build_circuit(3, [H(), [("g", w, r"\text{unless } |000\rangle") for w in range(3)], H()], step=2.3, gap=1.0, pad=0.9, font_size=36).move_to([0, 0.7, 0])
            mid = VGroup(*cc[1][3:6])
            bx = RoundedRectangle(width=mid.get_width(), height=mid.get_height(), corner_radius=0.12).set_stroke(ACCENT2, 3).set_fill(GATE_FILL, 1).move_to(mid)
            bt = VGroup(txt("flip the sign", 30), txt(r"unless $|000\rangle$", 30)).arrange(DOWN, buff=0.15).move_to(bx)
            for i in (3, 4, 5):
                cc[1][i].set_opacity(0)
            eq = Tex(r"H^{\otimes n}\,\big(2|0\rangle\langle 0| - I\big)\,H^{\otimes n} \;=\; 2|\psi\rangle\langle\psi| - I", font_size=48).move_to([0, -2.1, 0])
            eq[r"2|\psi\rangle\langle\psi| - I"].set_color(ACCENT2)
            self.play(ShowCreation(cc[0]), run_time=b.fit(0.12))
            self.play(FadeIn(VGroup(*cc[1][:3])), run_time=b.fit(0.12))
            self.play(FadeIn(bx), FadeIn(bt), run_time=b.fit(0.15))
            self.play(FadeIn(VGroup(*cc[1][6:9])), run_time=b.fit(0.12))
            self.play(Write(eq), run_time=b.fit(0.25))
        clear(self, hd, cc[0], VGroup(*cc[1][:3]), VGroup(*cc[1][6:9]), bx, bt, eq)


class V12_03b_City(NarratedScene):
    """64 items as towers (height = amplitude); six Grover iterations while the camera circles."""
    AUDIO_KEY = "part3b"

    def construct(self):
        add_logo(self)
        frame, N, mark = self.frame, 64, 27
        P = np.abs(np.array(grover_trace(N, [mark], 6)[::2]))            # |amplitudes| after k iterations
        frame.reorient(-38, 62, 0).move_to([0, 0, 1.1]).set_height(9.8)
        floor = Square(7.4).set_stroke(GREY_D, 1.5).set_fill("#0E1424", 1)
        lines = VGroup(*[Line([-3.7, y, 0], [3.7, y, 0]) for y in np.linspace(-3.7, 3.7, 9)],
                       *[Line([x, -3.7, 0], [x, 3.7, 0]) for x in np.linspace(-3.7, 3.7, 9)]).set_stroke(GREY_D, 1, opacity=0.6)
        H = 4.2
        pos = [((i % 8 - 3.5) * 0.9, (i // 8 - 3.5) * 0.9) for i in range(N)]
        k = ValueTracker(0)

        def height(i):
            v = min(max(k.get_value(), 0), 6)
            j = min(int(v), 5)
            return max(0.03, H * ((1 - v + j) * P[j][i] + (v - j) * P[j + 1][i]))
        towers = Group()
        for i, (x, y) in enumerate(pos):
            t = Cube(side_length=0.56, color=SOL if i == mark else ITEM)
            t.set_shading(0.35, 0.25, 0.25)
            t.x, t.y, t.i = x, y, i
            towers.add(t)

        def grow(g):
            for t in g:
                h = height(t.i)
                t.stretch_to_fit_depth(h)
                t.move_to([t.x, t.y, h / 2])
        grow(towers)
        ttl = txt(r"$N = 64$ items: tower height $=$ amplitude", 34).to_corner(UL, buff=0.45)
        ttl.fix_in_frame()
        info = always_redraw(lambda: VGroup(
            Text(f"iteration {int(k.get_value() + 0.02)}", font="DejaVu Sans", font_size=34).set_color(WHITE),
            Text(f"{100 * P[int(k.get_value() + 0.02), mark] ** 2:.1f}%", font="DejaVu Sans", font_size=54).set_color(SOL),
            Text("chance of success", font="DejaVu Sans", font_size=22).set_color(SOFT),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([-5.1, 0.9, 0]).fix_in_frame())
        with self.beat() as b:
            self.play(FadeIn(floor), ShowCreation(lines), FadeIn(ttl), run_time=0.8)
            self.play(FadeIn(towers), FadeIn(info), run_time=0.8)
            towers.add_updater(grow)
            T = b.duration
            self.play(frame.animate.reorient(-15, 60, 0), run_time=0.2 * T, rate_func=linear)
            dt = 0.52 * T / 6
            for s in range(1, 7):
                self.play(k.animate.set_value(s), frame.animate.reorient(-15 + 11 * s, 60, 0), run_time=dt, rate_func=linear)
            self.play(frame.animate.reorient(62, 60, 0), run_time=max(0.6, 0.12 * T), rate_func=linear)
        towers.clear_updaters(); info.clear_updaters()
        self.play(*map(FadeOut, (floor, lines, towers, ttl, info)), run_time=0.8)
