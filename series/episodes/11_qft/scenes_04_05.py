"""Video 11 - Part 4 (the QFT circuit) and Part 5 (phase estimation).

Render with:  bash make.sh 11 [preview|final|4k]   (from series/)
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]

from v11_common import *
from qilib.narrated import NarratedScene


def code_card(lines, size=24):
    kw = {"from": "#C792EA", "import": "#C792EA"}
    rows = VGroup()
    for ln in lines:
        t = Text(ln or " ", font="DejaVu Sans Mono", font_size=size, t2c=kw).set_color(WHITE)
        if ln.strip().startswith("#"):
            t.set_color(GREY_B)
        rows.add(t)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    return VGroup(panel(rows, buff=0.3, color=GREY_D), rows)


def hist_axes(x0, x1, y0, ticks, n, size=24):
    """Baseline with integer tick labels at the given outcome indices (outcomes 0..n-1)."""
    w = (x1 - x0) / n
    g = VGroup(Line([x0, y0, 0], [x1, y0, 0]).set_stroke(GREY_B, 2))
    for t in ticks:
        g.add(Tex(str(t), font_size=size).set_color(SOFT).move_to([x0 + (t + 0.5) * w, y0 - 0.25, 0]))
    return g


# =========================================================================== Part 4
class V11_04_Circuit(NarratedScene):
    AUDIO_KEY = "part4"

    def construct(self):
        add_logo(self)

        # 0 - ingredients
        with self.beat() as b:
            hd = header(self, r"3.\ The circuit")
            hm = Tex(r"H = \frac{1}{\sqrt2}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}", font_size=52).move_to([-3.6, 0.9, 0])
            rk = Tex(r"R_k = \begin{pmatrix} 1 & 0 \\ 0 & e^{2\pi i/2^k} \end{pmatrix}", font_size=52).move_to([3.0, 0.9, 0])
            rk[r"e^{2\pi i/2^k}"].set_color(ACCENT)
            st = Tex(r"R_2 = S, \qquad R_3 = T", font_size=46).set_color(SOFT).move_to([3.0, -1.0, 0])
            clk = VGroup(*[phase_clock(0.55, ticks=2 ** k, color=ACCENT, label=rf"R_{k}", label_size=28) for k in (1, 2, 3)]).arrange(RIGHT, buff=0.5)
            clk.move_to([-3.6, -1.6, 0])
            self.play(Write(hm), run_time=b.fit(0.2))
            self.play(Write(rk), FadeIn(clk), *[set_hand(c, 1 / 2 ** k) for k, c in zip((1, 2, 3), clk)], run_time=b.fit(0.35))
            self.play(FadeIn(st), run_time=b.fit(0.15))

        # circuit used in beats 1-6
        ops = [("g", 0, "H"), ("cu", {1: 1}, 0, "R_2"), ("cu", {2: 1}, 0, "R_3"),
               ("g", 1, "H"), ("cu", {2: 1}, 1, "R_2"), ("g", 2, "H"), ("swap", 0, 2)]
        circ = build_circuit(3, ops, step=1.05, gap=1.25, pad=0.6, font_size=32,
                             labels=[r"|j_1\rangle", r"|j_2\rangle", r"|j_3\rangle"]).move_to([-2.6, -0.2, 0])
        wires, gates, labs = circ
        fill = wire_fillers(circ)
        ys = [w.get_y() for w in wires]
        AX = 3.9

        def show(*idx, rt=0.5):
            self.play(*[FadeIn(gates[i]) for i in idx], run_time=rt)
            self.remove(*[fill[i] for i in idx])

        def ann(s, k, color=WHITE):
            return Tex(s, font_size=34).set_color(color).move_to([AX, ys[k], 0])

        # 1 - Hadamard on qubit 1
        with self.beat() as b:
            clear(self, hm, rk, st, clk)
            self.play(ShowCreation(VGroup(wires, *fill)), FadeIn(labs), run_time=0.7)
            a0 = ann(r"|0\rangle + e^{2\pi i\, 0.j_1}|1\rangle", 0, Z_COL)
            show(0, rt=b.fit(0.15))
            self.play(TransformFromCopy(gates[0], a0), run_time=b.fit(0.25))
            note = txt(r"$0.j_1 = \tfrac12$ if $j_1 = 1$: \ $e^{i\pi} = -1$", 30, SOFT).move_to([AX, 2.6, 0])
            self.play(FadeIn(note), run_time=b.fit(0.2))

        # 2 - controlled R_2
        with self.beat() as b:
            a1 = ann(r"|0\rangle + e^{2\pi i\, 0.j_1 j_2}|1\rangle", 0, Z_COL)
            self.play(FadeOut(note), run_time=0.3)
            show(1, rt=b.fit(0.2))
            self.play(TransformMatchingTex(a0, a1), Flash(gates[1][1].get_center(), color=ACCENT), run_time=b.fit(0.3))

        # 3 - controlled R_3 ... up to R_n
        with self.beat() as b:
            a2 = ann(r"|0\rangle + e^{2\pi i\, 0.j_1 j_2 j_3}|1\rangle", 0, Z_COL)
            show(2, rt=b.fit(0.2))
            self.play(TransformMatchingTex(a1, a2), run_time=b.fit(0.25))
            gen = txt(r"$n$ qubits: continue up to $R_n$", 30, SOFT).move_to([AX, 2.6, 0])
            self.play(FadeIn(gen), run_time=b.fit(0.15))

        # 4 - qubits 2 and 3
        with self.beat() as b:
            b1 = ann(r"|0\rangle + e^{2\pi i\, 0.j_2 j_3}|1\rangle", 1, ACCENT2)
            b2 = ann(r"|0\rangle + e^{2\pi i\, 0.j_3}|1\rangle", 2, ACCENT)
            self.play(FadeOut(gen), run_time=0.3)
            show(3, 4, rt=b.fit(0.22))
            self.play(FadeIn(b1, shift=0.1 * LEFT), run_time=b.fit(0.2))
            show(5, rt=b.fit(0.15))
            self.play(FadeIn(b2, shift=0.1 * LEFT), run_time=b.fit(0.1))

        # 5 - swaps reverse the order
        with self.beat() as b:
            self.play(FadeIn(gates[6]), run_time=b.fit(0.2))
            self.play(a2.animate(path_arc=PI / 2).move_to([AX, ys[2], 0]), b2.animate(path_arc=PI / 2).move_to([AX, ys[0], 0]), run_time=b.fit(0.4))
            nrm = txt(r"(each factor divided by $\sqrt2$)", 24, GREY_C).move_to([AX, ys[2] - 0.75, 0])
            self.play(FadeIn(nrm), run_time=0.4)

        # 6 - complete circuit = F_8, Qiskit
        with self.beat() as b:
            self.play(FadeOut(VGroup(a2, b1, b2, nrm)), circ.animate.scale(0.85).move_to([-2.6, 1.35, 0]), run_time=0.7)
            eq = Tex(r"= F_8 \;\; (8 \times 8 \text{ Fourier matrix}) \;\checkmark", font_size=38).next_to(circ, RIGHT, buff=0.4).shift(0.35 * UP)
            cnt = txt(r"3 Hadamards $\cdot$ 3 controlled rotations $\cdot$ 1 swap", 26, SOFT).next_to(eq, DOWN, buff=0.35)
            self.play(Write(eq), FadeIn(cnt), run_time=b.fit(0.35))
            card = code_card([
                "from qiskit import QuantumCircuit",
                "from qiskit.circuit.library import QFTGate",
                "from qiskit.quantum_info import Operator",
                "",
                "qc = QuantumCircuit(3)",
                "qc.append(QFTGate(3), range(3))",
                "Operator(qc)   # == the 8x8 Fourier matrix",
            ], size=22).move_to([0, -2.1, 0])
            self.play(FadeIn(card[0]), LaggedStartMap(FadeIn, card[1], lag_ratio=0.12), run_time=b.fit(0.4))

        # 7 - gate count
        with self.beat() as b:
            clear(self, circ, eq, cnt, card)
            ops5 = []
            for q in range(5):
                ops5.append(("g", q, "H"))
                for k in range(2, 5 - q + 1):
                    ops5.append(("cu", {q + k - 1: 1}, q, rf"R_{k}"))
            ops5 += [[("swap", 0, 4)], [("swap", 1, 3)]]
            c5 = build_circuit(5, ops5, step=0.82, gap=0.62, pad=0.45, font_size=22)
            c5.set_max_width(12.6).move_to([0, 1.2, 0])
            self.play(ShowCreation(c5[0]), LaggedStartMap(FadeIn, c5[1], lag_ratio=0.06), run_time=b.fit(0.35))
            f = Tex(r"\underbrace{n}_{H} + \underbrace{\tfrac{n(n-1)}{2}}_{\text{controlled } R_k} = \frac{n(n+1)}{2}"
                    r"\;\text{ gates}, \quad \le \tfrac{n}{2} \text{ swaps}", font_size=42).move_to([0, -1.6, 0])
            o = txt(r"cost $\sim n^2$", 40, ACCENT).next_to(f, DOWN, buff=0.45)
            self.play(Write(f), run_time=b.fit(0.35))
            self.play(FadeIn(o), run_time=b.fit(0.15))

        # 8 - compare with the FFT (log scale)
        with self.beat() as b:
            clear(self, c5, f, o)
            title = txt(r"operations, logarithmic scale", 30, SOFT).to_edge(UP, buff=1.0)
            rows = VGroup()
            for k, (n, fft) in enumerate(((10, 10 * 2 ** 10), (20, 20 * 2 ** 20), (30, 30 * 2 ** 30))):
                qft = n * (n + 1) // 2
                y = 1.4 - 1.6 * k
                L = lambda v: 9.0 * np.log10(v) / 11
                b1 = Rectangle(width=L(fft), height=0.42).set_stroke(width=0).set_fill(X_COL, 0.85).move_to([-4.4 + L(fft) / 2, y + 0.25, 0])
                b2 = Rectangle(width=L(qft), height=0.42).set_stroke(width=0).set_fill(ACCENT2, 0.85).move_to([-4.4 + L(qft) / 2, y - 0.25, 0])
                l0 = Tex(rf"n = {n}", font_size=36).set_color(SOFT).move_to([-5.5, y, 0])
                e = int(np.floor(np.log10(fft)))
                v1 = Tex(rf"{fft / 10 ** e:.1f} \times 10^{{{e}}}", font_size=30).set_color(X_COL).next_to(b1, RIGHT, buff=0.2)
                v2 = Tex(str(qft), font_size=30).set_color(ACCENT2).next_to(b2, RIGHT, buff=0.2)
                rows.add(VGroup(l0, b1, b2, v1, v2))
            key = VGroup(txt("classical FFT", 28, X_COL), txt("QFT gates", 28, ACCENT2)).arrange(RIGHT, buff=0.8).to_edge(DOWN, buff=0.9)
            self.play(FadeIn(title), FadeIn(key), run_time=0.5)
            for r in rows:
                self.play(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), GrowFromEdge(r[2], LEFT), FadeIn(r[3]), FadeIn(r[4]), run_time=b.fit(0.22))
            self.play(Indicate(rows[2][3], color=X_COL), Indicate(rows[2][4], color=ACCENT2), run_time=0.6)

        # 9 - the catch
        with self.beat() as b:
            clear(self, title, rows, key)
            amps = VGroup(*[Rectangle(width=0.4, height=1.4).set_stroke(width=0).set_fill(phase_color(k * 3 / 8), 0.85) for k in range(8)])
            amps.arrange(RIGHT, buff=0.1).move_to([-3.6, 0.3, 0])
            al = txt(r"$2^n$ Fourier coefficients in the amplitudes", 28, SOFT).next_to(amps, DOWN, buff=0.35)
            meter = VGroup(RoundedRectangle(width=1.3, height=0.95, corner_radius=0.1).set_stroke(GREY_B, 2).set_fill(GATE_FILL, 1),
                           Arc(start_angle=PI * 0.85, angle=-PI * 0.7, radius=0.42).set_stroke(WHITE, 2).shift(0.2 * DOWN),
                           Line(ORIGIN, 0.4 * np.array([0.6, 0.8, 0])).set_stroke(WHITE, 2.5).shift(0.2 * DOWN)).move_to([0.4, 0.3, 0])
            a1 = Arrow(amps.get_right() + 0.2 * RIGHT, meter.get_left() + 0.15 * LEFT, thickness=3).set_color(GREY_B)
            out = Tex(r"\text{one outcome } k", font_size=40).move_to([3.6, 0.3, 0])
            a2 = Arrow(meter.get_right() + 0.15 * RIGHT, out.get_left() + 0.15 * LEFT, thickness=3).set_color(GREY_B)
            self.play(FadeIn(amps), FadeIn(al), run_time=b.fit(0.2))
            self.play(GrowArrow(a1), FadeIn(meter), GrowArrow(a2), FadeIn(out), run_time=b.fit(0.25))
            msg = txt(r"no speed-up for ordinary signal processing: the QFT is a tool \textit{inside} algorithms", 32, ACCENT).to_edge(DOWN, buff=1.1)
            msg.set_max_width(12.8)
            self.play(FadeIn(msg, shift=0.1 * UP), run_time=b.fit(0.25))
        self.play(FadeOut(VGroup(hd, amps, al, meter, a1, a2, out, msg)), run_time=0.6)


# =========================================================================== Part 5
class V11_05_PhaseEst(NarratedScene):
    AUDIO_KEY = "part5"

    def construct(self):
        add_logo(self)

        # 0 - the problem
        with self.beat() as b:
            hd = header(self, r"4.\ Phase estimation")
            eq = Tex(r"U|u\rangle = e^{2\pi i\varphi}\,|u\rangle", font_size=66).shift(1.3 * UP)
            eq[r"\varphi"].set_color(ACCENT)
            giv = VGroup(txt(r"given: \ $|u\rangle$, \ controlled-$U^{2^k}$", 36, SOFT),
                         txt(r"goal: \ estimate $\varphi \in [0, 1)$", 36, ACCENT)).arrange(DOWN, buff=0.35, aligned_edge=LEFT).next_to(eq, DOWN, buff=0.8)
            self.play(Write(eq), run_time=b.fit(0.35))
            self.play(LaggedStartMap(FadeIn, giv, shift=0.1 * UP, lag_ratio=0.4), run_time=b.fit(0.4))

        # circuit (t = 3 shown)
        ops = [[("g", 0, "H"), ("g", 1, "H"), ("g", 2, "H")],
               ("cu", {2: 1}, 3, r"U^{2^0}"), ("cu", {1: 1}, 3, r"U^{2^1}"), ("cu", {0: 1}, 3, r"U^{2^2}"),
               [("g", w, r"\mathrm{QFT}^{\dagger}") for w in range(3)]]
        circ = build_circuit(4, ops, step=1.55, gap=0.95, pad=0.7, font_size=28,
                             labels=[r"|0\rangle", r"|0\rangle", r"|0\rangle", r"|u\rangle"]).move_to([-0.6, -0.3, 0])
        wires, gates, labs = circ
        fill = wire_fillers(circ)
        qft_boxes = VGroup(*gates[6:9])
        br1 = Brace(VGroup(labs[0], labs[2]), LEFT, buff=0.2).set_color(ACCENT2)
        br2 = Brace(labs[3], LEFT, buff=0.2).set_color(Z_COL)
        l1 = txt(r"$t$ qubits", 28, ACCENT2).next_to(br1, LEFT, buff=0.15)
        l2 = txt(r"second register", 28, Z_COL).next_to(br2, LEFT, buff=0.15)

        # 1 - two registers
        with self.beat() as b:
            self.play(FadeOut(giv), eq.animate.scale(0.6).to_edge(UP, buff=0.9), run_time=0.6)
            self.play(ShowCreation(VGroup(wires, *fill)), FadeIn(labs), run_time=b.fit(0.3))
            self.play(GrowFromCenter(br1), FadeIn(l1), GrowFromCenter(br2), FadeIn(l2), run_time=b.fit(0.3))

        # 2 - Hadamards and controlled powers
        with self.beat() as b:
            self.play(FadeIn(gates[0:3]), run_time=b.fit(0.2))
            self.remove(*fill[0:3])
            for i in range(3, 6):
                self.play(FadeIn(gates[i]), run_time=b.fit(0.17))
                self.remove(fill[i])

        # 3 - phase kickback
        with self.beat() as b:
            self.play(FadeOut(VGroup(wires, labs, *gates[0:6], *fill[6:9], br1, br2, l1, l2)), run_time=0.6)
            kb = build_circuit(2, [("cu", {0: 1}, 1, "U")], step=1.0, gap=1.4, pad=1.2, font_size=36,
                               labels=[r"|0\rangle + |1\rangle", r"|u\rangle"]).move_to([-2.8, -0.2, 0])
            self.play(ShowCreation(kb[0]), FadeIn(kb[2]), FadeIn(kb[1]), run_time=b.fit(0.25))
            gl = txt(r"$U|u\rangle = e^{2\pi i\varphi}|u\rangle$: only a phase", 32, SOFT).move_to([3.2, 1.4, 0])
            self.play(FadeIn(gl), run_time=b.fit(0.2))
            box = kb[1][0][-1]
            spark = GlowDot(box.get_center(), radius=0.35, color=ACCENT)
            self.play(FadeIn(spark), run_time=0.3)
            self.play(spark.animate.move_to(kb[0][0].get_right() + 0.2 * LEFT), run_time=b.fit(0.25))
            self.play(FadeOut(spark), run_time=0.3)

        # 4 - the control qubit carries the phase
        with self.beat() as b:
            res = Tex(r"\big(|0\rangle + |1\rangle\big)|u\rangle \;\longmapsto\; \big(|0\rangle + e^{2\pi i\varphi}|1\rangle\big)|u\rangle", font_size=42)
            res.move_to([0, -2.6, 0])
            res[r"e^{2\pi i\varphi}"].set_color(ACCENT)
            ck = phase_clock(0.7, ticks=8, color=ACCENT, label=r"\varphi = 0.3", label_size=30).move_to([3.4, -0.4, 0])
            self.play(Write(res), FadeIn(ck), run_time=b.fit(0.4))
            self.play(set_hand(ck, 0.3), run_time=b.fit(0.3))

        # 5 - powers: 2^k phi
        with self.beat() as b:
            clear(self, kb, gl, res, ck)
            prod = Tex(r"\frac{1}{2^{t/2}}\big(|0\rangle + e^{2\pi i\, 2^{t-1}\varphi}|1\rangle\big)\cdots"
                       r"\big(|0\rangle + e^{2\pi i\, 2\varphi}|1\rangle\big)\big(|0\rangle + e^{2\pi i\,\varphi}|1\rangle\big)", font_size=42).shift(0.8 * UP)
            pw = txt(r"controlled-$U^{2^k}$ kicks back the phase $2^k\varphi$", 34, SOFT).next_to(prod, UP, buff=0.7)
            self.play(FadeIn(pw), run_time=0.5)
            self.play(Write(prod), run_time=b.fit(0.55))

        # 6 - it is a QFT product state
        with self.beat() as b:
            phib = Tex(r"\text{if } \varphi = 0.\varphi_1\varphi_2\cdots\varphi_t: \qquad 2^{k}\varphi \equiv 0.\varphi_{k+1}\cdots\varphi_t \pmod 1", font_size=40)
            phib.next_to(prod, DOWN, buff=0.6)
            qf = Tex(r"= \mathrm{QFT}\,|\varphi_1\varphi_2\cdots\varphi_t\rangle", font_size=54).set_color(ACCENT2).next_to(phib, DOWN, buff=0.6)
            self.play(FadeIn(phib), run_time=b.fit(0.35))
            self.play(Write(qf), run_time=b.fit(0.35))

        # 7 - inverse QFT, exact case phi = 5/8
        with self.beat() as b:
            clear(self, pw, prod, phib, qf)
            circ.move_to([-2.4, 0.9, 0]).scale(0.8)
            gates.remove(*qft_boxes)
            self.play(FadeIn(circ), run_time=0.6)
            iq = multi_box(circ, [0, 1, 2], qft_boxes[0].get_x(), r"\mathrm{QFT}^{\dagger}", width=qft_boxes[0][0].get_width(), font_size=24)
            rev = txt(r"= the QFT circuit run backwards, every rotation reversed", 26, SOFT).next_to(circ, DOWN, buff=0.35)
            self.play(FadeIn(iq, scale=0.8), FadeIn(rev), run_time=b.fit(0.3))
            p = pe_probs(5 / 8, 3)
            hx = histogram(p, 2.2, 6.2, -2.6, 2.2, ACCENT2)
            ha = hist_axes(2.2, 6.2, -2.6, range(8), 8, 22)
            bl = VGroup(*[Tex(format(m, "03b"), font_size=20).set_color(GREY_B).move_to([2.2 + (m + 0.5) * 0.5, -3.15, 0]) for m in range(8)])
            hl = Tex(r"\varphi = \tfrac58 = 0.101_2", font_size=36).move_to([4.2, 0.4, 0])
            self.play(FadeIn(ha), FadeIn(bl), FadeIn(hl), run_time=0.5)
            self.play(GrowFromEdge(hx, DOWN), run_time=b.fit(0.3))
            cert = Tex(r"P(101) = 1", font_size=34).set_color(ACCENT2).next_to(hx[5], UP, buff=0.15)
            self.play(FadeIn(cert), run_time=0.4)

        # 8 - phi = 0.3 with five qubits
        with self.beat() as b:
            clear(self, circ, iq, rev, hx, ha, bl, hl, cert)
            p = pe_probs(0.3, 5)
            X0, X1, Y0 = -5.6, 5.6, -2.3
            hx = histogram(p, X0, X1, Y0, 3.4, ACCENT2, vmax=0.6)
            ha = hist_axes(X0, X1, Y0, (0, 8, 16, 24, 31), 32, 26)
            w = (X1 - X0) / 32
            tv = DashedLine([X0 + 9.6 * w + 0.5 * w, Y0, 0], [X0 + 9.6 * w + 0.5 * w, Y0 + 3.6, 0], dash_length=0.08).set_stroke(ACCENT, 3)
            tl = Tex(r"2^5 \varphi = 9.6", font_size=32).set_color(ACCENT).next_to(tv, UP, buff=0.1)
            top = txt(r"$\varphi = 0.3$, \ $t = 5$ qubits: 32 possible outcomes $m$", 32, SOFT).move_to([0, 2.45, 0])
            self.play(FadeIn(top), FadeIn(ha), run_time=0.6)
            self.play(LaggedStartMap(GrowFromEdge, hx, edge=DOWN, lag_ratio=0.02), run_time=b.fit(0.35))
            self.play(ShowCreation(tv), FadeIn(tl), run_time=b.fit(0.15))
            lab = VGroup(Tex(r"m = 10:\ \ \tfrac{10}{32} = 0.3125", font_size=34), Tex(r"P \approx 0.57", font_size=34).set_color(ACCENT2))
            lab.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([3.0, 0.9, 0])
            self.play(Indicate(hx[10], color=ACCENT), FadeIn(lab), run_time=b.fit(0.25))

        # 9 - general guarantees
        with self.beat() as b:
            clear(self, hx, ha, tv, tl, top, lab)
            g1 = Tex(r"P(\text{closest } t\text{-bit estimate}) \;\ge\; \frac{4}{\pi^2} \approx 0.405", font_size=50).shift(1.0 * UP)
            g2 = Tex(r"t = n + \Big\lceil \log_2\!\Big(2 + \frac{1}{2\epsilon}\Big) \Big\rceil \;\Rightarrow\; n \text{ accurate bits with } P \ge 1 - \epsilon",
                     font_size=42).next_to(g1, DOWN, buff=0.9)
            g2.set_max_width(13)
            self.play(Write(g1), run_time=b.fit(0.4))
            self.play(FadeIn(g2, shift=0.1 * UP), run_time=b.fit(0.35))

        # 10 - next: put it to work
        with self.beat() as b:
            clear(self, g1, g2)
            nxt = VGroup(txt("phase estimation", 44, ACCENT2), Tex(r"\longrightarrow", font_size=56),
                         txt("order finding", 44, ACCENT), Tex(r"\longrightarrow", font_size=56), txt("factoring", 44)).arrange(RIGHT, buff=0.4)
            self.play(LaggedStartMap(FadeIn, nxt, shift=0.15 * RIGHT, lag_ratio=0.3), run_time=b.fit(0.6))
        self.play(FadeOut(VGroup(hd, eq, nxt)), run_time=0.6)
