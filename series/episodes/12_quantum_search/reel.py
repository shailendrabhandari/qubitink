"""Video 12 summary reel / Short: vertical 1080x1920, ~1:45, voiced (series voice), captions, music.

One command, from series/ (after the main render has finished):

    QI_HEADLESS=1 python episodes/12_quantum_search/reel.py            # -> build/final/12_quantum_search_reel_music.mp4
    QI_HEADLESS=1 python episodes/12_quantum_search/reel.py preview    # 540x960 quick check

Screen is 4.5 x 8 units. Content stays in y in [-1.8, 3.2]; captions sit at y = -2.3,
above the area covered by Instagram / YouTube Shorts buttons. Numbers are verified in checks.py.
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
    "A million entries, in no order at all, and only one of them is the answer. A classical computer needs "
    "about half a million checks on average. A quantum computer needs about seven hundred and eighty-five "
    "steps. How?",

    "It does not simply try every answer at once. It starts with all of them in superposition, each with the "
    "same small amplitude.",

    "Step one. An oracle, which can recognize the answer, flips the sign of its amplitude. A measurement "
    "can not see that yet.",

    "Step two. Reflect every amplitude about the average. The wrong answers shrink, and the right one shoots up.",

    "Now repeat. With eight items, two rounds are enough. The chance of success climbs from twelve and a half "
    "percent to about ninety-four and a half percent.",

    "And here is the beautiful part. Two reflections make a rotation. Every round turns the state by the same "
    "angle, toward the answer.",

    "But you have to stop in time. Rotate too far, and the answer fades away again.",

    "This is Grover's algorithm. For N items, it takes about the square root of N steps. And it is proven that "
    "without extra structure, no quantum algorithm can do fundamentally better.",

    "For details, please visit Qubit Ink on YouTube, video twelve.",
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
    cmd = ["manimgl", os.path.abspath(__file__), "V12_Reel", "-w", "-r", res, "--video_dir", build]
    if shutil.which("xvfb-run") and (os.environ.get("QI_HEADLESS") or not os.environ.get("DISPLAY")
                                     or os.environ.get("WAYLAND_DISPLAY")):
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24"] + cmd
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)

    # 3) final file + subtitles, then background music
    final = os.path.join(build, "final")
    os.makedirs(final, exist_ok=True)
    out = os.path.join(final, "12_quantum_search_reel.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(build, "V12_Reel.mp4"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], check=True)
    cues = os.path.join(build, "V12_Reel_cues.json")
    if os.path.exists(cues):
        def ts(t):
            ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        with open(os.path.join(final, "12_quantum_search_reel.srt"), "w") as fh:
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
from v12_common import *


class V12_Reel(NarratedScene):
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
        if os.path.exists(LOGO_FILE):
            self.add(ImageMobject(LOGO_FILE, height=0.42).move_to([0, 3.55, 0]))
        tr = grover_trace(8, [5], 2)

        # 0 - half a million against 785
        with self.beat() as b:
            f = DotField(cols=40, rows=36, width=3.9, height=3.4, center=[0, 1.3, 0], radius=0.032)
            n, k = 1440, 18 * 40 + 27
            s = ValueTracker(0)

            def scan(m):
                i = int(s.get_value() * n)
                m.paint(slice(None), ITEM, 0.85)
                m.paint(slice(0, i), GREY_D, 0.5)
                m.paint(slice(max(0, i - 14), i), ACCENT2, 1)
                m.paint([k], SOL if i > k else ITEM, 1)
            f.add_updater(scan)
            c = counter(lambda: 1e6 * s.get_value(), [0, -0.95, 0], 38, BAD)
            l = txt("classical checks", 26, SOFT).move_to([0, -1.45, 0])
            self.play(FadeIn(f), run_time=b.fit(0.12))
            self.play(FadeIn(c), FadeIn(l), run_time=b.fit(0.08))
            self.play(s.animate.set_value((k + 1) / n), run_time=b.fit(0.36), rate_func=linear)
            g = GlowDot(f.pts[k], radius=0.45, color=SOL)
            c2 = Text("785", font="DejaVu Sans", font_size=68).set_color(SOL).move_to([0, -0.95, 0])
            l2 = txt("quantum steps", 28, SOFT).move_to([0, -1.6, 0])
            c.clear_updaters()
            self.play(FadeOut(c), FadeOut(l), FadeIn(c2, scale=1.4), FadeIn(l2), FadeIn(g, scale=3), run_time=b.fit(0.1))

        # 1 - equal superposition
        with self.beat() as b:
            clear(self, f, c2, l2, g, run_time=0.5)
            t = txt("all answers, equal amplitude", 30, ITEM).move_to([0, 2.9, 0])
            bars = AmpBars(tr[0], [5], center=[0, -0.3, 0], width=3.8, scale=2.7)
            self.play(FadeIn(t), ShowCreation(bars.base), LaggedStartMap(GrowFromEdge, bars.rects, edge=DOWN, lag_ratio=0.08), run_time=b.fit(0.4))

        # 2 - oracle
        with self.beat() as b:
            t2 = txt("1. flip the sign", 38, BAD).move_to([0, 2.9, 0])
            self.play(FadeOut(t), FadeIn(t2), run_time=0.5)
            self.play(bars.to(tr[1]), run_time=b.fit(0.25))

        # 3 - reflection
        with self.beat() as b:
            t3 = txt("2. reflect about the average", 32, ACCENT2).move_to([0, 2.9, 0])
            ml = bars.level(tr[1].mean())
            self.play(FadeOut(t2), FadeIn(t3), ShowCreation(ml), run_time=b.fit(0.25))
            self.wait(b.fit(0.15))
            self.play(bars.to(tr[2]), run_time=b.fit(0.3))

        # 4 - repeat
        with self.beat() as b:
            pv = ValueTracker(tr[0][5] ** 2)
            pn = always_redraw(lambda: Text(f"{100 * pv.get_value():.1f}%", font="DejaVu Sans", font_size=44).set_color(SOL).move_to([-0.6, 1.5, 0]))
            t4 = txt("repeat", 38, SOL).move_to([0, 2.9, 0])
            self.play(FadeOut(t3), FadeOut(ml), FadeIn(t4), bars.to(tr[0]), FadeIn(pn), run_time=b.fit(0.12))
            for j in (1, 2, 3, 4):
                an = [bars.to(tr[j])] + ([pv.animate.set_value(tr[j][5] ** 2)] if j % 2 == 0 else [])
                self.play(*an, run_time=b.fit(0.15))

        # 5 - two mirrors, one rotation
        with self.beat() as b:
            clear(self, bars, t4, pn, run_time=0.5)
            h = half_angle(8)
            pl = Plane(o=[-1.3, -0.6, 0], r=2.6, low=-PI / 7, high=0.6 * PI, labels=False)
            t5 = txt("2 reflections = 1 rotation", 32, SOL).move_to([0, 3.0, 0])
            la = txt("wrong", 24, ITEM).next_to(pl.ax, DOWN, buff=0.1).shift(1.1 * RIGHT)
            lb = txt("answer", 24, SOL).next_to(pl.ay, LEFT, buff=0.05).shift(1.2 * UP)
            v = pl.vec(h, SOL)
            m1 = DashedLine(pl.o, pl.p(0, 1.1), dash_length=0.09).set_stroke(BAD, 4)
            m2 = DashedLine(pl.o, pl.p(h, 1.12), dash_length=0.09).set_stroke(ACCENT2, 4)
            self.play(FadeIn(pl), FadeIn(la), FadeIn(lb), GrowArrow(v), run_time=b.fit(0.15))
            self.play(ShowCreation(m1), run_time=b.fit(0.06))
            self.play(pl.reflect(v, h, 0, SOL), run_time=b.fit(0.12))
            self.play(FadeOut(m1), ShowCreation(m2), run_time=b.fit(0.06))
            self.play(pl.reflect(v, -h, h, SOL), run_time=b.fit(0.12))
            self.play(FadeIn(t5), FadeOut(m2), run_time=0.5)
            self.play(Rotate(v, 2 * h, about_point=pl.o), run_time=b.fit(0.2))

        # 6 - stop in time
        with self.beat() as b:
            clear(self, pl, la, lb, v, t5, run_time=0.5)
            ch = Chart([-1.75, -0.7, 0], 3.7, 3.1, 13, 1, xticks=[(0, "0"), (6, "6"), (12, "12")], yticks=[(1, "1")], xlabel="iterations (64 items)", size=24)
            P = lambda x: prob(64, 1, x)
            q = ValueTracker(0)
            cu = always_redraw(lambda: ch.curve(P, 0, max(0.01, q.get_value()), SOL, 5, 100))
            dt = always_redraw(lambda: GlowDot(ch.c(q.get_value(), P(q.get_value())), radius=0.35, color=SOL))
            self.play(FadeIn(ch), run_time=0.4)
            self.add(cu, dt)
            self.play(q.animate.set_value(6), run_time=b.fit(0.3))
            st = txt("stop!", 40, GOOD).next_to(ch.c(6, 1), UP, buff=0.15)
            self.play(FadeIn(st, scale=1.5), run_time=0.4)
            self.play(q.animate.set_value(12), run_time=b.fit(0.35))

        # 7 - square root
        with self.beat() as b:
            clear(self, ch, cu, dt, st, run_time=0.5)
            nm = txt("Grover's algorithm", 44, SOL).move_to([0, 2.7, 0])
            rt = Tex(r"N \;\longrightarrow\; \sqrt{N}", font_size=72).move_to([0, 1.0, 0])
            op = VGroup(txt("proven: without structure,", 28, SOFT), txt("nothing scales better", 32, GOOD)).arrange(DOWN, buff=0.2).move_to([0, -0.7, 0])
            self.play(Write(nm), run_time=b.fit(0.15))
            self.play(Write(rt), run_time=b.fit(0.25))
            self.wait(b.fit(0.1))
            self.play(FadeIn(op, shift=0.1 * UP), run_time=b.fit(0.12))

        # 8 - end card
        with self.beat() as b:
            clear(self, nm, rt, op, run_time=0.5)
            items = [ImageMobject(LOGO_FILE, height=1.6).move_to([0, 2.0, 0])] if os.path.exists(LOGO_FILE) else []
            l1 = txt("For details, please visit", 32).move_to([0, 0.75, 0])
            l2 = txt("Qubit Ink YouTube", 46, SOL).next_to(l1, DOWN, buff=0.3)
            btn = RoundedRectangle(width=1.0, height=0.7, corner_radius=0.18).set_stroke(width=0).set_fill(ACCENT2, 1)
            tri = Polygon([-0.13, 0.18, 0], [-0.13, -0.18, 0], [0.2, 0, 0]).set_stroke(width=0).set_fill(BG, 1).move_to(btn)
            row = VGroup(VGroup(btn, tri), txt("Video 12", 44)).arrange(RIGHT, buff=0.3).next_to(l2, DOWN, buff=0.4)
            self.play(*[FadeIn(i, scale=0.85) for i in items], FadeIn(l1), run_time=b.fit(0.25))
            self.play(FadeIn(l2, shift=0.1 * UP), FadeIn(row, shift=0.1 * UP), run_time=b.fit(0.25))
        self.wait(1.5)
