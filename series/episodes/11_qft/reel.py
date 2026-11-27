"""Video 11 reel / Short: vertical 1080x1920, ~1:45, voiced (series voice), burned-in captions, music.

One command, from series/ (after the Video 11 render has finished, so the two don't compete for the CPU):

    python episodes/11_qft/reel.py              # 1080x1920  -> episodes/11_qft/build/final/11_qft_reel_music.mp4
    python episodes/11_qft/reel.py preview      # 540x960 quick check

Screen is 4.5 x 8 units. Content stays in y in [-1.8, 3.2]; captions sit at y = -2.3,
above the area covered by Instagram / YouTube Shorts buttons. Numbers are the ones verified in checks.py.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERIES = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, SERIES]

REEL_BEATS = [
    "Fifteen is three times five. Easy. But for a number with hundreds of digits, factoring is so hard "
    "that widely used encryption relies on it. A large quantum computer could do it efficiently, thanks "
    "to one tool: the quantum Fourier transform.",

    "A Fourier transform finds the frequencies hidden in a signal. If the input repeats with a period, "
    "the output becomes a sharp comb of peaks.",

    "The quantum version does this to the amplitudes of n qubits. Each qubit gets a phase, like the hand "
    "of a clock. Count up by one, and the hands turn by a half, a quarter, and an eighth of a turn.",

    "Building it takes only about n squared gates. The classical fast Fourier transform needs about n "
    "times two to the n operations.",

    "Its first big use is phase estimation. Controlled operations kick a hidden phase back onto a register, "
    "and the inverse transform reads it out, bit by bit.",

    "Factoring then becomes order finding. Powers of seven, modulo fifteen, go seven, four, thirteen, one, "
    "and repeat. The period is four.",

    "Phase estimation finds that period. Then a little number theory: seven squared is forty-nine, which "
    "is four, modulo fifteen. Greatest common divisors then reveal the factors: fifteen is three times five.",

    "That is Shor's algorithm. For numbers used in real encryption, it needs a large, error-corrected "
    "quantum computer, which has not been built yet.",

    "For details, please visit Qubit Ink on YouTube, video eleven.",
]


# ---------------------------------------------------------------------------------- one-command driver
def _drive(mode):
    import asyncio
    os.environ["QI_EPISODE"] = HERE
    os.chdir(SERIES)
    from qilib import tts, music

    # 1) voice (cached, same voice and settings as the episode)
    asyncio.run(tts.make_key(HERE, "reel", REEL_BEATS, tts.voice_for(HERE)))

    # 2) render
    res = "540x960" if mode == "preview" else "1080x1920"
    build = os.path.join(HERE, "build")
    cmd = ["manimgl", os.path.abspath(__file__), "V11_Reel", "-w", "-r", res, "--video_dir", build]
    if shutil.which("xvfb-run") and (os.environ.get("QI_HEADLESS") or not os.environ.get("DISPLAY")
                                     or os.environ.get("WAYLAND_DISPLAY")):
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24"] + cmd
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)

    # 3) final file + subtitles, then background music
    final = os.path.join(build, "final")
    os.makedirs(final, exist_ok=True)
    out = os.path.join(final, "11_qft_reel.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(build, "V11_Reel.mp4"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], check=True)
    cues = os.path.join(build, "V11_Reel_cues.json")
    if os.path.exists(cues):
        def ts(t):
            ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        with open(os.path.join(final, "11_qft_reel.srt"), "w") as fh:
            for n, c in enumerate(json.load(open(cues)), 1):
                fh.write(f"{n}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n\n")
    music.mix(out)
    print("== reel ready:", os.path.splitext(out)[0] + "_music.mp4")


if __name__ == "__main__":
    _drive(sys.argv[1] if len(sys.argv) > 1 else "final")
    sys.exit(0)


# ---------------------------------------------------------------------------------- the scene
import qilib.narrated as _narrated
from qilib.narrated import NarratedScene
from v11_common import *
from scenes_06_07 import cycle_diagram


class V11_Reel(NarratedScene):
    AUDIO_KEY = "reel"
    CAPTIONS = True
    CAPTION_WORDS = 5

    def setup(self):                      # beats live in this file, not in narration.py
        orig = _narrated.load_beats
        _narrated.load_beats = lambda ep: {"reel": REEL_BEATS}
        try:
            super().setup()
        finally:
            _narrated.load_beats = orig

    def construct(self):
        head = txt(r"Qubit Ink $\cdot$ Video 11", 24, SOFT).to_edge(UP, buff=0.45)
        if os.path.exists(LOGO_FILE):
            self.add(ImageMobject(LOGO_FILE, height=0.42).next_to(head, LEFT, buff=0.15))
        self.add(head)

        # 0 - hook
        with self.beat() as b:
            eq = Tex(r"15 = 3 \times 5", font_size=80).move_to(UP * 2.5)
            big = txt(r"hundreds of digits?", 40, X_COL).next_to(eq, DOWN, buff=0.6)
            body = RoundedRectangle(width=1.1, height=0.9, corner_radius=0.12).set_stroke(ACCENT, 3).set_fill(GATE_FILL, 1)
            shackle = Arc(start_angle=0, angle=PI, radius=0.34).set_stroke(ACCENT, 5).next_to(body, UP, buff=-0.04)
            lock = VGroup(shackle, body, txt("RSA", 22).move_to(body)).move_to([-1.0, -0.2, 0])
            q = gate_box(r"\mathrm{QFT}", color=ACCENT2, size=1.0, font_size=40).move_to([1.0, -0.3, 0])
            self.play(Write(eq), run_time=b.fit(0.12))
            self.play(FadeIn(big, shift=0.1 * UP), run_time=b.fit(0.15))
            self.play(FadeIn(lock, scale=0.8), run_time=b.fit(0.2))
            self.play(FadeIn(q, scale=0.6), Flash(q.get_center(), color=ACCENT2, flash_radius=0.9), run_time=b.fit(0.2))
            hook = VGroup(eq, big, lock, q)

        # 1 - Fourier: period -> comb
        with self.beat() as b:
            self.play(FadeOut(hook), run_time=0.5)
            x = np.zeros(16); x[[1, 5, 9, 13]] = 0.5
            y = np.abs(qft_matrix(16) @ x)
            b1 = Line([-2.0, 1.5, 0], [2.0, 1.5, 0]).set_stroke(GREY_B, 2)
            s1 = stems(x, -1.9, 1.9, 1.5, 1.1, Z_COL, vmax=0.5)
            l1 = txt(r"input: period 4", 26, Z_COL).next_to(b1, UP, buff=1.3)
            arr = Arrow(UP * 1.3, UP * 0.35, thickness=4).set_color(ACCENT2)
            ft = txt("Fourier", 24, ACCENT2).next_to(arr, RIGHT, buff=0.15)
            b2 = Line([-2.0, -1.6, 0], [2.0, -1.6, 0]).set_stroke(GREY_B, 2)
            s2 = stems(y, -1.9, 1.9, -1.6, 1.1, ACCENT, vmax=0.5)
            l2 = txt(r"output: comb of peaks", 26, ACCENT).next_to(b2, UP, buff=1.25)
            self.play(ShowCreation(b1), FadeIn(l1), LaggedStartMap(FadeIn, s1, lag_ratio=0.05), run_time=b.fit(0.35))
            self.play(GrowArrow(arr), FadeIn(ft), ShowCreation(b2), FadeIn(l2), LaggedStartMap(FadeIn, s2, lag_ratio=0.05), run_time=b.fit(0.4))
            p1 = VGroup(b1, s1, l1, arr, ft, b2, s2, l2)

        # 2 - phase clocks
        with self.beat() as b:
            self.play(FadeOut(p1), run_time=0.5)
            cols = (Z_COL, ACCENT2, ACCENT)
            clocks = VGroup(*[phase_clock(0.6, ticks=2 ** (k + 1), color=c, label=s, label_size=24)
                              for k, (c, s) in enumerate(zip(cols, (r"\tfrac12", r"\tfrac14", r"\tfrac18")))]).arrange(RIGHT, buff=0.3)
            clocks.move_to(UP * 0.7)
            top = txt(r"each qubit: a phase", 32).move_to(UP * 2.5)
            jt = ValueTracker(0)
            ctr = always_redraw(lambda: Tex(rf"j = {int(jt.get_value())} = {format(int(jt.get_value()), '03b')}_2", font_size=40).move_to(DOWN * 1.1))
            self.play(FadeIn(top), FadeIn(clocks), FadeIn(ctr), run_time=b.fit(0.15))
            for j in range(1, 8):
                self.play(jt.animate.set_value(j), *[set_hand(c, j / 2 ** (k + 1)) for k, c in enumerate(clocks)], run_time=b.fit(0.1))
            self.remove(ctr)
            p2 = VGroup(top, clocks)

        # 3 - the circuit and its cost
        with self.beat() as b:
            self.play(FadeOut(p2), run_time=0.5)
            ops = [("g", 0, "H"), ("cu", {1: 1}, 0, "R_2"), ("cu", {2: 1}, 0, "R_3"), ("g", 1, "H"),
                   ("cu", {2: 1}, 1, "R_2"), ("g", 2, "H"), ("swap", 0, 2)]
            circ = build_circuit(3, ops, step=1.0, gap=0.9, font_size=30)
            circ.set_max_width(4.1).move_to(UP * 1.9)
            q = VGroup(txt("QFT", 30, ACCENT2), Tex(r"\sim n^2", font_size=56).set_color(ACCENT2)).arrange(DOWN, buff=0.15)
            c = VGroup(txt("classical FFT", 30, X_COL), Tex(r"\sim n\,2^n", font_size=56).set_color(X_COL)).arrange(DOWN, buff=0.15)
            cmp_ = VGroup(q, c).arrange(RIGHT, buff=0.9).move_to(DOWN * 0.5)
            ex = Tex(r"n = 30:\ 465 \text{ vs } 3.2\times10^{10}", font_size=30).set_color(SOFT).next_to(cmp_, DOWN, buff=0.35)
            self.play(ShowCreation(circ[0]), LaggedStartMap(FadeIn, circ[1], lag_ratio=0.2), run_time=b.fit(0.35))
            self.play(FadeIn(cmp_), run_time=b.fit(0.25))
            self.play(FadeIn(ex), run_time=b.fit(0.15))
            p3 = VGroup(circ, cmp_, ex)

        # 4 - phase estimation
        with self.beat() as b:
            self.play(FadeOut(p3), run_time=0.5)
            ev = Tex(r"U|u\rangle = e^{2\pi i\varphi}|u\rangle", font_size=44).move_to(UP * 2.6)
            ev[r"\varphi"].set_color(ACCENT)
            p = pe_probs(0.3, 5)
            base = Line([-2.0, -1.4, 0], [2.0, -1.4, 0]).set_stroke(GREY_B, 2)
            hx = histogram(p, -2.0, 2.0, -1.4, 2.6, ACCENT2, vmax=0.6)
            lab = Tex(r"\varphi = 0.3 \to \tfrac{10}{32},\ P \approx 0.57", font_size=30).next_to(ev, DOWN, buff=0.45)
            self.play(Write(ev), run_time=b.fit(0.25))
            self.play(ShowCreation(base), LaggedStartMap(GrowFromEdge, hx, edge=DOWN, lag_ratio=0.02), run_time=b.fit(0.35))
            self.play(FadeIn(lab), Indicate(hx[10], color=ACCENT), run_time=b.fit(0.2))
            p4 = VGroup(ev, base, hx, lab)

        # 5 - order finding: 7^k mod 15
        with self.beat() as b:
            self.play(FadeOut(p4), run_time=0.5)
            cy = cycle_diagram(r=1.25, font=34).move_to(UP * 0.8)
            t = Tex(r"7^k \bmod 15", font_size=44).move_to(UP * 2.9)
            per = Tex(r"\text{period } r = 4", font_size=44).set_color(ACCENT).move_to(DOWN * 1.3)
            self.play(FadeIn(t), FadeIn(cy[1][0]), run_time=b.fit(0.15))
            for k in range(4):
                self.play(ShowCreation(cy[0][k]), FadeIn(cy[1][(k + 1) % 4]) if k < 3 else Indicate(cy[1][0]), run_time=b.fit(0.12))
            self.play(FadeIn(per), run_time=b.fit(0.15))
            p5 = VGroup(cy, t, per)

        # 6 - from the period to factors
        with self.beat() as b:
            self.play(FadeOut(p5), run_time=0.5)
            l1 = Tex(r"7^{2} = 49 \equiv 4 \pmod{15}", font_size=40).move_to(UP * 2.3)
            l2 = Tex(r"\gcd(4-1,\ 15) = 3", font_size=40).next_to(l1, DOWN, buff=0.5)
            l3 = Tex(r"\gcd(4+1,\ 15) = 5", font_size=40).next_to(l2, DOWN, buff=0.3)
            fin = Tex(r"15 = 3 \times 5", font_size=76).set_color(ACCENT).next_to(l3, DOWN, buff=0.6)
            self.play(Write(l1), run_time=b.fit(0.3))
            self.play(FadeIn(l2), FadeIn(l3), run_time=b.fit(0.3))
            self.play(Write(fin), run_time=b.fit(0.2))
            p6 = VGroup(l1, l2, l3, fin)

        # 7 - Shor's algorithm, honest status
        with self.beat() as b:
            self.play(FadeOut(p6), run_time=0.5)
            nm = txt(r"Shor's algorithm", 46, ACCENT).move_to(UP * 2.4)
            st = VGroup(txt(r"real encryption sizes need a", 28, SOFT), txt(r"large, error-corrected", 28, SOFT),
                        txt(r"quantum computer:", 28, SOFT), txt(r"not built yet", 34, X_COL)).arrange(DOWN, buff=0.18).move_to(UP * 0.3)
            self.play(Write(nm), run_time=b.fit(0.35))
            self.play(LaggedStartMap(FadeIn, st, lag_ratio=0.3), run_time=b.fit(0.45))
            p7 = VGroup(nm, st)

        # 8 - end card
        with self.beat() as b:
            self.play(FadeOut(p7), run_time=0.5)
            items = []
            if os.path.exists(LOGO_FILE):
                logo = ImageMobject(LOGO_FILE, height=1.5).move_to(UP * 2.2)
                items.append(logo)
            l1 = txt("For details, please visit", 32).move_to(UP * 0.9)
            l2 = txt("Qubit Ink YouTube", 46, ACCENT).next_to(l1, DOWN, buff=0.3)
            play_btn = VGroup(RoundedRectangle(width=1.0, height=0.7, corner_radius=0.18).set_stroke(width=0).set_fill(ACCENT2, 1),
                              Triangle().scale(0.17).rotate(-PI / 2).set_stroke(width=0).set_fill(BG, 1))
            l3 = txt("Video 11", 44).next_to(l2, DOWN, buff=0.35)
            row = VGroup(play_btn, l3).arrange(RIGHT, buff=0.3).next_to(l2, DOWN, buff=0.35)
            self.play(*[FadeIn(i, scale=0.85) for i in items], FadeIn(l1), run_time=b.fit(0.3))
            self.play(FadeIn(l2, shift=0.1 * UP), FadeIn(row, shift=0.1 * UP), run_time=b.fit(0.35))
        self.wait(1.5)
