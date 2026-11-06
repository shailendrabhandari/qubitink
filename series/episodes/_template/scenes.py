"""Scenes for this episode.  Render with:  bash make.sh NN [preview|final|4k]  (from series/)"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),                       # this episode
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]  # series/ (qilib)

from qilib.style import *
from qilib.narrated import NarratedScene


class E00_Title(Scene):
    def construct(self):
        title_card(self, "Episode title", "One-line subtitle", "Video NN")


class E01_Intro(NarratedScene):
    AUDIO_KEY = "intro"            # key in narration.py

    def construct(self):
        add_logo(self)
        with self.beat() as b:                     # audio clip 0 plays during this block
            q = txt(r"One question", 60, ACCENT)
            self.play(Write(q), run_time=b.fit(0.5))
        with self.beat() as b:                     # clip 1
            circ = build_circuit(2, [("g", 0, "H"), ("cx", 0, 1)], labels=[r"|0\rangle", r"|0\rangle"])
            self.play(q.animate.to_edge(UP), FadeIn(circ, lag_ratio=0.2), run_time=b.fit(0.6))
        self.play(FadeOut(VGroup(q, circ)))
