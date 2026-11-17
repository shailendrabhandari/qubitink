"""Video 10 - Part 5 (circuits + Ising chain), Part 6 (particle on a line), Part 7 (limits, recap, next).

Render with:  bash make.sh 10 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v10_common import *
from qilib.narrated import NarratedScene


def header(scene, s):
    h = txt(s, 30, GREY_B).to_corner(UL, buff=0.4)
    scene.play(FadeIn(h, shift=0.15 * RIGHT), run_time=0.5)
    return h


def clear(scene, *mobs, run_time=0.6):
    mobs = [m for m in mobs if m is not None]
    if mobs:
        scene.play(*[FadeOut(m) for m in mobs], run_time=run_time)


def code_card(lines, size=24):
    kw = {"from": "#C792EA", "import": "#C792EA"}
    rows = VGroup()
    for ln in lines:
        t = Text(ln or " ", font="DejaVu Sans Mono", font_size=size, t2c=kw).set_color(WHITE)
        for name in ("PauliEvolutionGate", "LieTrotter", "SparsePauliOp"):
            for m in t.select_parts(name) if hasattr(t, "select_parts") else []:
                m.set_color(ACCENT2)
        rows.add(t)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    return VGroup(panel(rows, buff=0.35, color=GREY_D), rows)


def legend_row(color, label, dots=False):
    ln = Line(LEFT * 0.3, RIGHT * 0.3).set_stroke(color, 4)
    sample = VGroup(ln, Dot(radius=0.07).set_fill(color, 1)) if dots else ln
    return VGroup(sample, txt(label, 28)).arrange(RIGHT, buff=0.2)


# =========================================================================== Part 5
class V10_05_Circuits(NarratedScene):
    AUDIO_KEY = "part5"

    def construct(self):
        add_logo(self)

        # 0 - the hardest-looking term
        with self.beat() as b:
            hd = header(self, r"4.\ Circuits")
            term = Tex(r"H = Z_1 \otimes Z_2 \otimes Z_3", font_size=72).shift(1.0 * UP)
            qs = VGroup(*[Circle(radius=0.32).set_stroke(Z_COL, 3).set_fill(Z_COL, 0.2) for _ in range(3)])
            for q, a in zip(qs, (PI / 2, PI / 2 + TAU / 3, PI / 2 + 2 * TAU / 3)):
                q.move_to(0.95 * np.array([np.cos(a), np.sin(a), 0]))
            qs.shift(1.4 * DOWN)
            links = VGroup(*[Line(qs[i].get_center(), qs[(i + 1) % 3].get_center(), buff=0.32).set_stroke(ACCENT, 3) for i in range(3)])
            nums = VGroup(*[Tex(str(k + 1), font_size=30).move_to(q) for k, q in enumerate(qs)])
            lab = txt("all three qubits at once", 32, SOFT).next_to(qs, RIGHT, buff=0.9)
            self.play(Write(term), run_time=b.fit(0.35))
            self.play(FadeIn(qs), FadeIn(nums), ShowCreation(links), FadeIn(lab), run_time=b.fit(0.3))

        # 1 - only parity matters
        with self.beat() as b:
            clear(self, qs, nums, links, lab)
            self.play(term.animate.scale(0.7).to_edge(UP, buff=1.0), run_time=0.6)
            rule = Tex(r"e^{-i\Delta t\, Z_1Z_2Z_3}\,|x_1x_2x_3\rangle = e^{-i\Delta t\,(-1)^{x_1 \oplus x_2 \oplus x_3}}\,|x_1x_2x_3\rangle",
                       font_size=44).next_to(term, DOWN, buff=0.55)
            rows = VGroup()
            for k in range(8):
                bits = format(k, "03b")
                even = bits.count("1") % 2 == 0
                col = ACCENT2 if even else X_COL
                rows.add(VGroup(Tex(rf"|{bits}\rangle", font_size=38),
                                txt("even" if even else "odd", 30, col),
                                Tex(r"e^{-i\Delta t}" if even else r"e^{+i\Delta t}", font_size=38).set_color(col)))
            for r in rows:
                r.arrange(RIGHT, buff=0.45)
            grid = VGroup(VGroup(*rows[:4]).arrange(DOWN, buff=0.28, aligned_edge=LEFT),
                          VGroup(*rows[4:]).arrange(DOWN, buff=0.28, aligned_edge=LEFT)).arrange(RIGHT, buff=1.6)
            grid.next_to(rule, DOWN, buff=0.6)
            self.play(Write(rule), run_time=b.fit(0.35))
            self.play(LaggedStartMap(FadeIn, VGroup(*rows), shift=0.1 * RIGHT, lag_ratio=0.12), run_time=b.fit(0.45))

        # 2 - the parity circuit (N&C Fig. 4.19)
        with self.beat() as b:
            clear(self, rule, grid)
            ops = [("cx", 0, 3), ("cx", 1, 3), ("cx", 2, 3), ("g", 3, r"e^{-i\Delta t Z}"),
                   ("cx", 2, 3), ("cx", 1, 3), ("cx", 0, 3)]
            circ = build_circuit(4, ops, step=1.15, gap=0.95, font_size=34,
                                 labels=[r"|x_1\rangle", r"|x_2\rangle", r"|x_3\rangle", r"|0\rangle"])
            circ.move_to(0.3 * DOWN)
            wires, gates, labs = circ
            self.play(ShowCreation(wires), FadeIn(labs), run_time=0.7)
            self.play(LaggedStartMap(FadeIn, gates[:3], lag_ratio=0.3), run_time=b.fit(0.2))
            par = Tex(r"x_1 \oplus x_2 \oplus x_3", font_size=30).set_color(ACCENT)
            par.next_to(gates[3], DOWN, buff=0.18)
            self.play(FadeIn(par, shift=0.1 * UP), FadeIn(gates[3]), run_time=b.fit(0.2))
            self.play(LaggedStartMap(FadeIn, gates[4:], lag_ratio=0.3), run_time=b.fit(0.2))
            back = Tex(r"|0\rangle", font_size=34).set_color(ACCENT2).next_to(wires[3], RIGHT, buff=0.2)
            braces = VGroup(
                Brace(gates[:3], UP, buff=0.25), Brace(gates[4:], UP, buff=0.25))
            bl = VGroup(txt("compute parity", 26, SOFT).next_to(braces[0], UP, buff=0.1),
                        txt("uncompute", 26, SOFT).next_to(braces[1], UP, buff=0.1))
            self.play(FadeIn(back), GrowFromCenter(braces[0]), GrowFromCenter(braces[1]), FadeIn(bl), run_time=b.fit(0.15))

        # 3 - any n; basis changes for X and Y
        with self.beat() as b:
            fig = VGroup(circ, par, back, braces, bl)
            self.play(FadeOut(term), fig.animate.scale(0.68).to_edge(UP, buff=0.75), run_time=0.7)
            anyn = txt(r"$Z_1Z_2\cdots Z_n$: the same circuit, $n$ C-NOTs in and $n$ out", 32, SOFT)
            anyn.next_to(fig, DOWN, buff=0.35)
            bx = Tex(r"X = H\,Z\,H", font_size=52)
            by = Tex(r"Y = (H S^\dagger)^\dagger\; Z\; (H S^\dagger)", font_size=52)
            bc = VGroup(bx, by).arrange(DOWN, buff=0.4, aligned_edge=LEFT).next_to(anyn, DOWN, buff=0.5)
            bx[0].set_color(X_COL); by[0].set_color(Y_COL)
            self.play(FadeIn(anyn), run_time=b.fit(0.25))
            self.play(Write(bx), run_time=b.fit(0.25))
            self.play(Write(by), run_time=b.fit(0.3))

        # 4 - X1 Y2 Z3 (Exercise 4.51) and non-local terms
        with self.beat() as b:
            clear(self, fig, anyn, bc)
            ttl = Tex(r"e^{-i\Delta t\, X_1 Y_2 Z_3}", font_size=56).to_edge(UP, buff=1.0)
            ops = [[("g", 0, "H"), ("g", 1, r"S^\dagger")], ("g", 1, "H"),
                   ("cx", 0, 3), ("cx", 1, 3), ("cx", 2, 3), ("g", 3, r"e^{-i\Delta t Z}"),
                   ("cx", 2, 3), ("cx", 1, 3), ("cx", 0, 3),
                   ("g", 1, "H"), [("g", 0, "H"), ("g", 1, "S")]]
            c2 = build_circuit(4, ops, step=1.0, gap=0.85, font_size=30,
                               labels=[r"|x_1\rangle", r"|x_2\rangle", r"|x_3\rangle", r"|0\rangle"])
            c2.set_max_width(12.4).move_to(0.2 * DOWN)
            for i in (0, 1, 2, 10, 11, 12):
                c2[1][i][0].set_stroke(ACCENT2, 3)
            ex = txt(r"Exercise 4.51", 26, GREY_C).next_to(ttl, RIGHT, buff=0.5)
            nl = txt(r"no locality needed: any \textit{product} of Paulis works", 32, ACCENT).to_edge(DOWN, buff=0.9)
            self.play(Write(ttl), FadeIn(ex), ShowCreation(c2[0]), FadeIn(c2[2]), run_time=0.8)
            self.play(LaggedStartMap(FadeIn, c2[1], lag_ratio=0.08), run_time=b.fit(0.35))
            self.play(FadeIn(nl, shift=0.1 * UP), run_time=b.fit(0.2))

        # 5 - two qubits: no ancilla
        with self.beat() as b:
            clear(self, ttl, ex, c2, nl)
            c3 = build_circuit(2, [("cx", 0, 1), ("g", 1, r"R_z(2J\Delta t)"), ("cx", 0, 1)], step=1.7, gap=1.1, font_size=36)
            eq = Tex(r"= \; e^{-iJ\Delta t\, Z_1 Z_2}", font_size=56)
            row = VGroup(c3, eq).arrange(RIGHT, buff=0.6).shift(0.4 * UP)
            note = txt(r"no extra qubit: the C-NOT writes the parity onto qubit 2", 32, SOFT).next_to(row, DOWN, buff=0.9)
            self.play(ShowCreation(c3[0]), run_time=0.5)
            self.play(LaggedStartMap(FadeIn, c3[1], lag_ratio=0.4), run_time=b.fit(0.4))
            self.play(Write(eq), FadeIn(note), run_time=b.fit(0.3))

        # 6 - one Ising Trotter step
        with self.beat() as b:
            clear(self, c3, eq, note)
            rz, rx = r"R_z", r"R_x"
            ops = [[("cx", 0, 1), ("cx", 2, 3), ("cx", 4, 5)],
                   [("g", 1, rz), ("g", 3, rz), ("g", 5, rz)],
                   [("cx", 0, 1), ("cx", 2, 3), ("cx", 4, 5)],
                   [("cx", 1, 2), ("cx", 3, 4)],
                   [("g", 2, rz), ("g", 4, rz)],
                   [("cx", 1, 2), ("cx", 3, 4)],
                   [("g", k, rx) for k in range(6)]]
            c4 = build_circuit(6, ops, step=1.15, gap=0.68, font_size=28, labels=[rf"q_{k + 1}" for k in range(6)])
            c4.move_to(0.45 * DOWN + 1.3 * LEFT)
            for g in c4[1][-6:]:
                g[0].set_stroke(X_COL, 2.5)
            gl = c4[1]
            top = c4.get_top()[1] + 0.2
            br1 = Brace(VGroup(*gl[0:9]), UP, buff=0.2).set_y(top + 0.15, DOWN).set_color(ACCENT2)
            br2 = Brace(VGroup(*gl[9:15]), UP, buff=0.2).set_y(top + 0.15, DOWN).set_color(ACCENT2)
            br3 = Brace(VGroup(*gl[15:]), UP, buff=0.2).set_y(top + 0.15, DOWN).set_color(X_COL)
            l1 = Tex(r"e^{-iJ\Delta t Z Z}", font_size=28).next_to(br1, UP, buff=0.1)
            l2 = Tex(r"e^{-iJ\Delta t Z Z}", font_size=28).next_to(br2, UP, buff=0.1)
            l3 = Tex(r"e^{-ih\Delta t X}", font_size=28).next_to(br3, UP, buff=0.1)
            cnt = VGroup(txt("one Trotter step", 32, SOFT), txt(r"10 C-NOTs", 40, ACCENT),
                         txt(r"$+$ 11 rotations", 40, ACCENT)).arrange(DOWN, buff=0.3).move_to([5.3, -0.3, 0])
            self.play(ShowCreation(c4[0]), FadeIn(c4[2]), run_time=0.6)
            self.play(LaggedStartMap(FadeIn, gl, lag_ratio=0.03), run_time=b.fit(0.4))
            self.play(GrowFromCenter(br1), GrowFromCenter(br2), GrowFromCenter(br3), FadeIn(VGroup(l1, l2, l3)), run_time=0.7)
            self.play(FadeIn(cnt, shift=0.1 * LEFT), run_time=b.fit(0.2))

        # 7 - run it: axes
        with self.beat() as b:
            clear(self, c4, br1, br2, br3, l1, l2, l3, cnt)
            ts, exact, trot = ising_data()
            W, Hh = 9.6, 4.6
            org = np.array([-5.0, -0.75, 0])          # (t = 0, <Z> = 0)
            P = lambda t, z: np.array([org[0] + W * t / TMAX, org[1] + Hh / 2 * z, 0])
            axes = VGroup(Line(P(0, 0), P(8.2, 0)), Line(P(0, -1.05), P(0, 1.05))).set_stroke(GREY_B, 2)
            ticks = VGroup()
            for t in range(0, 9, 2):
                ticks.add(Line(P(t, 0), P(t, 0) + 0.1 * DOWN).set_stroke(GREY_B, 2),
                          Tex(str(t), font_size=28).set_color(SOFT).next_to(P(t, 0), DOWN, buff=0.15))
            for z in (-1, 1):
                ticks.add(Line(P(0, z), P(0, z) + 0.1 * LEFT).set_stroke(GREY_B, 2),
                          Tex(str(z), font_size=28).set_color(SOFT).next_to(P(0, z), LEFT, buff=0.15))
            ticks.add(DashedLine(P(0, 1), P(8, 1), dash_length=0.06).set_stroke(GREY_D, 1),
                      DashedLine(P(0, -1), P(8, -1), dash_length=0.06).set_stroke(GREY_D, 1))
            xl = Tex("t", font_size=34).set_color(SOFT).next_to(P(8.2, 0), RIGHT, buff=0.15)
            yl = Tex(r"\langle Z \rangle_{\mathrm{avg}}", font_size=34).set_color(SOFT).next_to(P(0, 1.05), UP, buff=0.1)
            plot = VGroup(axes, ticks, xl, yl)
            sp, bd = spin_chain(6, gap=0.62, r=0.2)
            chain = VGroup(bd, sp).move_to([3.3, 3.0, 0])
            init = Tex(r"|000000\rangle", font_size=34).next_to(chain, LEFT, buff=0.4)
            self.play(FadeIn(chain), FadeIn(init), run_time=0.6)
            self.play(FadeIn(plot), FadeIn(Dot(P(0, 1), radius=0.08).set_fill(WHITE)), run_time=b.fit(0.35))

        # 8 - exact curve
        with self.beat() as b:
            ex_curve = VMobject().set_points_smoothly([P(t, z) for t, z in zip(ts, exact)]).set_stroke(WHITE, 4)
            legend = VGroup(legend_row(WHITE, r"exact ($64 \times 64$ matrix)")).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
            legend.move_to([4.7, 1.75, 0], aligned_edge=UR)
            self.play(ShowCreation(ex_curve), FadeIn(legend), run_time=b.fit(0.5), rate_func=linear)
            imin = int(np.argmin(exact))
            rv = txt("revival (finite chain)", 26, SOFT).next_to(P(ts[imin], exact[imin]), DOWN, buff=0.2)
            self.play(FadeIn(rv), Flash(P(ts[imin], exact[imin]), color=WHITE), run_time=b.fit(0.2))

        # 9 - coarse steps
        with self.beat() as b:
            curves = {}
            for dt, col in ((0.5, X_COL), (0.25, ACCENT)):
                d = trot[dt]
                ln = VMobject().set_points_as_corners([P(t, z) for t, z in d]).set_stroke(col, 3)
                ds = VGroup(*[Dot(P(t, z), radius=0.05).set_fill(col, 1) for t, z in d])
                curves[dt] = VGroup(ln, ds)
                row = legend_row(col, rf"Trotter, $\Delta t = {dt}$", dots=True)
                legend.add(row)
                legend.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([4.7, 1.75, 0], aligned_edge=UR)
                self.play(ShowCreation(ln), FadeIn(ds, lag_ratio=0.1), FadeIn(row), run_time=b.fit(0.4), rate_func=linear)

        # 10 - fine steps
        with self.beat() as b:
            d = trot[0.1]
            ln = VMobject().set_points_as_corners([P(t, z) for t, z in d]).set_stroke(ACCENT2, 3)
            row = legend_row(ACCENT2, r"Trotter, $\Delta t = 0.1$")
            legend.add(row)
            legend.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([4.7, 1.75, 0], aligned_edge=UR)
            self.play(curves[0.5][0].animate.set_stroke(opacity=0.25), curves[0.5][1].animate.set_fill(opacity=0.25),
                      curves[0.25][0].animate.set_stroke(opacity=0.35), curves[0.25][1].animate.set_fill(opacity=0.35),
                      ShowCreation(ln), FadeIn(row), run_time=b.fit(0.45), rate_func=linear)
            err = max(abs(z - np.interp(t, ts, exact)) for t, z in d)
            stats = txt(rf"max error {err:.3f} $\cdot$ 80 steps $\cdot$ 800 C-NOTs", 30, ACCENT2).move_to([0, -3.45, 0])
            self.play(FadeIn(stats, shift=0.1 * UP), run_time=b.fit(0.2))

        # 11 - Qiskit
        with self.beat() as b:
            keep = VGroup(plot, ex_curve, curves[0.5], curves[0.25], ln, legend, rv, stats, chain, init)
            self.play(FadeOut(keep), *[FadeOut(m) for m in self.mobjects if isinstance(m, Dot)], run_time=0.6)
            card = code_card([
                "from qiskit.quantum_info import SparsePauliOp",
                "from qiskit.circuit.library import PauliEvolutionGate",
                "from qiskit.synthesis import LieTrotter",
                "",
                'H = SparsePauliOp.from_list([("IIIIZZ", 1), ..., ("XIIIII", 1)])',
                "step = PauliEvolutionGate(H, time=0.1, synthesis=LieTrotter())",
            ], size=24).move_to(0.6 * UP)
            card.set_max_width(12.4)
            ok = txt(r"decomposed circuit $=$ our hand-built step \ $\checkmark$ \ (10 C-NOT, 5 $R_z$, 6 $R_x$)", 32, ACCENT2)
            ok.next_to(card, DOWN, buff=0.6)
            ok.set_max_width(12.4)
            self.play(FadeIn(card[0]), LaggedStartMap(FadeIn, card[1], lag_ratio=0.2), run_time=b.fit(0.4))
            self.play(FadeIn(ok, shift=0.1 * UP), run_time=b.fit(0.25))
        self.play(FadeOut(VGroup(hd, card, ok)), run_time=0.6)


# =========================================================================== Part 6
class V10_06_Particle(NarratedScene):
    AUDIO_KEY = "part6"

    def construct(self):
        add_logo(self)
        x, V, frames, trans = wavepacket_frames()
        XW = 6.0                                    # screen half-width of the box
        Y0 = -2.2                                   # baseline
        PSI_SCALE = 2.6 / frames[0].max()
        V_SCALE = 1.5 / V0
        sx = lambda xx: XW * np.asarray(xx) / (LBOX / 2)

        def density(f, color=Z_COL):
            pts = [np.array([sx(a), Y0 + PSI_SCALE * p, 0]) for a, p in zip(x, f)]
            curve = VMobject().set_points_as_corners(pts + [np.array([sx(x[-1]), Y0, 0]), np.array([sx(x[0]), Y0, 0])])
            return curve.set_stroke(color, 3).set_fill(color, 0.3)

        def barrier():
            pts = [np.array([sx(a), Y0 + V_SCALE * v, 0]) for a, v in zip(x, V) if abs(a) < 3]
            m = VMobject().set_points_as_corners(pts + [pts[-1] * [1, 0, 0] + [0, Y0, 0], pts[0] * [1, 0, 0] + [0, Y0, 0]])
            return m.set_stroke(GREY_B, 2).set_fill(GREY_D, 0.8)

        # 0 - a particle in one dimension
        with self.beat() as b:
            hd = header(self, r"5.\ A particle on a line")
            ham = Tex(r"H = \frac{p^2}{2m} + V(x)", font_size=72).shift(1.4 * UP)
            base = Line([-XW, Y0, 0], [XW, Y0, 0]).set_stroke(GREY_B, 2)
            bar, psi0 = barrier(), density(frames[0])
            self.play(Write(ham), run_time=b.fit(0.35))
            self.play(ShowCreation(base), FadeIn(bar), FadeIn(psi0), run_time=b.fit(0.35))

        # 1 - grid: n qubits -> 2^n points
        with self.beat() as b:
            self.play(FadeOut(VGroup(bar, psi0)), ham.animate.scale(0.6).to_corner(UR, buff=0.6), run_time=0.6)
            M = 32
            gx = np.linspace(-XW, XW, M)
            amp = np.exp(-((gx + 2.0) / 1.6) ** 2)
            dots = VGroup(*[Dot([g, Y0, 0], radius=0.06).set_fill(GREY_B) for g in gx])
            bars = VGroup(*[Line([g, Y0, 0], [g, Y0 + 2.4 * a, 0]).set_stroke(Z_COL, 5) for g, a in zip(gx, amp)])
            k0 = Tex(r"|000000000\rangle", font_size=26).set_color(SOFT).next_to(dots[0], DOWN, buff=0.25)
            k1 = Tex(r"|111111111\rangle", font_size=26).set_color(SOFT).next_to(dots[-1], DOWN, buff=0.25)
            g1 = Tex(r"n \text{ qubits} \;\to\; 2^n \text{ grid points}", font_size=50).move_to([0, 1.5, 0])
            g2 = Tex(r"9 \text{ qubits} = 512 \text{ points}", font_size=50).set_color(ACCENT).next_to(g1, DOWN, buff=0.4)
            self.play(LaggedStartMap(FadeIn, dots, lag_ratio=0.03), FadeIn(k0), FadeIn(k1), Write(g1), run_time=b.fit(0.4))
            self.play(LaggedStartMap(ShowCreation, bars, lag_ratio=0.03), FadeIn(g2), run_time=b.fit(0.35))

        # 2 - two non-commuting parts
        with self.beat() as b:
            clear(self, dots, bars, k0, k1, g1, g2, base)
            self.play(ham.animate.scale(1 / 0.6).move_to(1.6 * UP), run_time=0.6)
            kin = Brace(ham[r"\frac{p^2}{2m}"], DOWN, buff=0.15).set_color(Z_COL)
            pot = Brace(ham["V(x)"], DOWN, buff=0.15).set_color(ACCENT)
            kl = txt("kinetic", 30, Z_COL).next_to(kin, DOWN, buff=0.1)
            pl = txt("potential", 30, ACCENT).next_to(pot, DOWN, buff=0.1)
            cm = Tex(r"\Big[\tfrac{p^2}{2m},\, V(x)\Big] \neq 0 \;\;\Rightarrow\;\; \text{Trotterize}", font_size=52).shift(1.4 * DOWN)
            self.play(GrowFromCenter(kin), GrowFromCenter(pot), FadeIn(kl), FadeIn(pl), run_time=b.fit(0.35))
            self.play(Write(cm), run_time=b.fit(0.35))

        # 3 - each part is easy in its own basis
        with self.beat() as b:
            clear(self, ham, kin, pot, kl, pl, cm)

            def mini_plot(fn, xr, col, w=4.2, h=2.0):
                xs = np.linspace(*xr, 120)
                ys = fn(xs)
                ys = (ys - ys.min()) / (ys.max() - ys.min())
                ax = VGroup(Line(ORIGIN, w * RIGHT), Line(ORIGIN, h * UP)).set_stroke(GREY_B, 2)
                cv = VMobject().set_points_smoothly([np.array([w * (a - xr[0]) / (xr[1] - xr[0]), 0.1 + 0.85 * h * y, 0]) for a, y in zip(xs, ys)])
                return VGroup(ax, cv.set_stroke(col, 4))
            lp = mini_plot(lambda a: V0 * np.exp(-4 * a ** 2), (-3, 3), ACCENT).move_to([-3.6, 0.8, 0])
            rp = mini_plot(lambda k: k ** 2, (-3, 3), Z_COL).move_to([3.6, 0.8, 0])
            lt = txt("position basis", 34).next_to(lp, UP, buff=0.4)
            rt = txt("momentum basis", 34).next_to(rp, UP, buff=0.4)
            lx = Tex("x", font_size=30).set_color(SOFT).next_to(lp[0][0], RIGHT, buff=0.1)
            rx = Tex("k", font_size=30).set_color(SOFT).next_to(rp[0][0], RIGHT, buff=0.1)
            le = Tex(r"e^{-iV(x)\Delta t}", font_size=44).set_color(ACCENT).next_to(lp, DOWN, buff=0.45)
            re = Tex(r"e^{-ik^2\Delta t/2m}", font_size=44).set_color(Z_COL).next_to(rp, DOWN, buff=0.45)
            ls = txt("a phase per grid point", 28, SOFT).next_to(le, DOWN, buff=0.2)
            rs = txt("a phase per momentum", 28, SOFT).next_to(re, DOWN, buff=0.2)
            a0, a1 = lp.get_right() + 0.3 * RIGHT, rp.get_left() + 0.3 * LEFT
            arr = VGroup(Arrow(a0, a1, buff=0, thickness=4), Arrow(a1, a0, buff=0, thickness=4)).set_color(ACCENT2)
            qft = txt("QFT", 40, ACCENT2).next_to(arr, UP, buff=0.15)
            self.play(FadeIn(VGroup(lp, lt, lx)), Write(le), FadeIn(ls), run_time=b.fit(0.3))
            self.play(FadeIn(VGroup(rp, rt, rx)), Write(re), FadeIn(rs), run_time=b.fit(0.3))
            self.play(GrowArrow(arr[0]), GrowArrow(arr[1]), FadeIn(qft), run_time=b.fit(0.2))

        # 4 - one symmetric step
        with self.beat() as b:
            clear(self, lp, rp, lt, rt, lx, rx, le, re, ls, rs, arr, qft)
            ops = [("g", 0, r"e^{-iV\Delta t/2}"), ("g", 0, r"\mathrm{QFT}"), ("g", 0, r"e^{-ik^2\Delta t/2m}"),
                   ("g", 0, r"\mathrm{QFT}^{-1}"), ("g", 0, r"e^{-iV\Delta t/2}")]
            st = build_circuit(1, ops, step=2.3, pad=1.3, font_size=36, labels=[r"|\psi\rangle"])
            st.move_to(0.4 * UP)
            for i, col in zip(range(5), (ACCENT, ACCENT2, Z_COL, ACCENT2, ACCENT)):
                st[1][i][0].set_stroke(col, 3)
            sl = Line(0.15 * (DL + 0.4 * DOWN), 0.15 * (UR + 0.4 * UP)).set_stroke(WHITE, 2).move_to(st[0][0][0].get_left() + 0.3 * RIGHT)
            nq = Tex("9", font_size=24).next_to(sl, UP, buff=0.05)
            ttl = txt("one symmetric Trotter step", 34, SOFT).next_to(st, UP, buff=0.8)
            same = txt("the same Trotter recipe, in a new costume", 34, ACCENT).next_to(st, DOWN, buff=0.9)
            self.play(FadeIn(ttl), ShowCreation(st[0]), FadeIn(st[2]), FadeIn(sl), FadeIn(nq), run_time=0.7)
            self.play(LaggedStartMap(FadeIn, st[1], shift=0.1 * UP, lag_ratio=0.35), run_time=b.fit(0.55))
            self.play(FadeIn(same), run_time=b.fit(0.15))

        # 5 - the wave packet
        with self.beat() as b:
            clear(self, st, sl, nq, ttl, same)
            base = Line([-XW, Y0, 0], [XW, Y0, 0]).set_stroke(GREY_B, 2)
            bar = barrier()
            E = K0 ** 2 / 2 + 1 / (8 * SIG ** 2)
            eline = DashedLine([-XW, Y0 + V_SCALE * E, 0], [XW, Y0 + V_SCALE * E, 0], dash_length=0.1).set_stroke(ACCENT, 2, opacity=0.8)
            el = Tex(r"\langle E\rangle \approx 2.03", font_size=30).set_color(ACCENT).next_to(eline, UP, buff=0.08).to_edge(LEFT, buff=0.6)
            vl = Tex(r"V_{\max} = 2.2", font_size=30).set_color(SOFT).next_to(bar, UP, buff=0.12)
            idx = ValueTracker(0)
            wave = always_redraw(lambda: density(frames[int(round(idx.get_value()))]))
            clock = always_redraw(lambda: Tex(rf"t = {DT * round(idx.get_value()):.1f}", font_size=34)
                                  .set_color(SOFT).to_corner(UR, buff=0.6))
            xs = VGroup(*[Tex(str(v), font_size=26).set_color(SOFT).next_to([sx(v), Y0, 0], DOWN, buff=0.15) for v in (-24, -12, 0, 12, 24)])
            self.play(FadeIn(VGroup(base, bar, eline, el, vl, xs)), FadeIn(wave), FadeIn(clock), run_time=0.7)
            self.play(idx.animate.set_value(len(frames) - 1), run_time=b.fit(0.85), rate_func=linear)

        # 6 - transmitted / reflected
        with self.beat() as b:
            wave.clear_updaters()
            right = density(np.where(x > 0, frames[-1], 0), ACCENT2)
            tl = txt(rf"transmitted $\approx {100 * trans:.0f}\%$", 36, ACCENT2).move_to([sx(12), 1.2, 0])
            rl = txt(rf"reflected $\approx {100 * (1 - trans):.0f}\%$", 36, Z_COL).move_to([sx(-12), 1.2, 0])
            self.play(FadeIn(right), FadeIn(tl), FadeIn(rl), run_time=b.fit(0.3))
            chk = txt(r"split-operator vs exact $e^{-iHt}$: difference $\approx 10^{-3}$ (240 steps)", 30, SOFT).move_to([0, 2.6, 0])
            self.play(FadeIn(chk), run_time=b.fit(0.2))
        self.play(FadeOut(Group(*self.mobjects[1:])), run_time=0.7)


# =========================================================================== Part 7
class V10_07_Outlook(NarratedScene):
    AUDIO_KEY = "part7"

    def construct(self):
        add_logo(self)

        def limit_card(title, lines, color):
            t = txt(title, 36, color)
            body = VGroup(*[txt(l, 28) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
            body.set_max_width(3.5)
            box = RoundedRectangle(width=4.0, height=4.3, corner_radius=0.18).set_stroke(color, 2).set_fill(GATE_FILL, 0.9)
            t.next_to(box.get_top(), DOWN, buff=0.35)
            body.next_to(t, DOWN, buff=0.45)
            return VGroup(box, t, body)

        # 0 - honest limits
        with self.beat() as b:
            hd = header(self, r"6.\ Limits and outlook")
            ttl = txt("Honest limits", 56).to_edge(UP, buff=0.9)
            self.play(Write(ttl), run_time=b.fit(0.5))

        cards = VGroup(
            limit_card("1. Readout", [r"$2^n$ amplitudes inside,", r"only $n$ bits per measurement",
                                      r"$\Rightarrow$ choose the measurement,", r"repeat for statistics"], ACCENT2),
            limit_card("2. Efficiency", [r"most unitaries need", r"exponentially many gates", r"(Video 9)",
                                         r"local $H$: the structured", r"exception"], ACCENT),
            limit_card("3. Open problems", [r"thermal states: efficient", r"preparation not known", r"in general",
                                            r"bosons, fermions: extra", r"care with symmetry"], X_COL),
        ).arrange(RIGHT, buff=0.35).next_to(ttl, DOWN, buff=0.5)
        cards.set_max_width(13)

        # 1-3 - three cards
        for k in range(3):
            with self.beat() as b:
                self.play(FadeIn(cards[k][0]), FadeIn(cards[k][1]), run_time=0.5)
                self.play(LaggedStartMap(FadeIn, cards[k][2], shift=0.1 * UP, lag_ratio=0.3), run_time=b.fit(0.5))

        # 4 - the core idea
        with self.beat() as b:
            clear(self, ttl, cards)
            sp, bd = spin_chain(6, gap=0.9, r=0.26)
            chain = VGroup(bd, sp).shift(1.6 * DOWN)
            idea = VGroup(txt("Break the evolution into small local steps,", 46),
                          txt("and let a controllable quantum system", 46),
                          txt("imitate nature, one step at a time.", 46, ACCENT)).arrange(DOWN, buff=0.3).shift(1.0 * UP)
            self.play(LaggedStartMap(FadeIn, idea, shift=0.1 * UP, lag_ratio=0.5), run_time=b.fit(0.45))
            self.play(FadeIn(chain), run_time=0.5)
            angles = [0.6 * np.sin(0.9 * k) + 0.3 for k in range(6)]
            self.play(*[Rotate(s[1], -a, about_point=s.get_center()) for s, a in zip(sp, angles)], run_time=b.fit(0.25))

        # 5 - recap
        with self.beat() as b:
            clear(self, idea, chain)
            rt = txt("Recap", 52).to_edge(UP, buff=0.9)
            items = VGroup(
                txt(r"Classical simulation of $n$ qubits: $\sim 2^n$ memory", 36),
                txt(r"Local Hamiltonians: $H = \sum_k H_k$, polynomially many terms", 36),
                txt(r"Trotter: $\big(e^{-iB\Delta t}e^{-iA\Delta t}\big)^n \to e^{-i(A+B)t}$, error $O(t^2/n)$", 36),
                txt(r"Each piece: a short circuit of C-NOTs and rotations", 36),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).next_to(rt, DOWN, buff=0.6)
            items.set_max_width(12.4)
            nums = VGroup(*[Tex(rf"{k + 1}.", font_size=36).set_color(ACCENT).next_to(it, LEFT, buff=0.25) for k, it in enumerate(items)])
            self.play(FadeIn(rt), run_time=0.5)
            for it, nm in zip(items, nums):
                self.play(FadeIn(nm), FadeIn(it, shift=0.1 * RIGHT), run_time=b.fit(0.2))

        # 6 - next: QFT
        with self.beat() as b:
            clear(self, rt, items, nums)
            nx = txt("Next video", 34, SOFT).shift(2.5 * UP)
            qt = txt("The Quantum Fourier Transform", 64, ACCENT).next_to(nx, DOWN, buff=0.3)
            qc = build_circuit(3, [("g", 0, "H"), ("cu", {1: 1}, 0, "R_2"), ("cu", {2: 1}, 0, "R_3"),
                                   ("g", 1, "H"), ("cu", {2: 1}, 1, "R_2"), ("g", 2, "H"), ("swap", 0, 2)],
                               step=1.15, gap=0.85, font_size=32).next_to(qt, DOWN, buff=0.8)
            self.play(FadeIn(nx), Write(qt), run_time=b.fit(0.4))
            self.play(ShowCreation(qc[0]), LaggedStartMap(FadeIn, qc[1], lag_ratio=0.2), run_time=b.fit(0.4))
        self.wait(0.8)
        self.play(FadeOut(VGroup(hd, nx, qt, qc)), run_time=0.8)
