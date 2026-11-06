"""Shared end card: 'Thanks for watching', email, Instagram, GitHub.

Enabled per episode with  OUTRO = True  in episode.py; make.sh then renders it last.
Text lives in qilib/__init__.py (CHANNEL, OUTRO_BEATS).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from manimlib import *

from qilib import CHANNEL, LOGO_FILE
from qilib.narrated import NarratedScene
from qilib.style import ACCENT, SOFT, panel, txt


class QubitInkOutro(NarratedScene):
    AUDIO_KEY = "outro"

    def construct(self):
        thanks = txt(r"Thanks for watching", 64)
        name = txt(r"\textbf{Qubit Ink}", 72, ACCENT)
        head = VGroup(thanks, name).arrange(DOWN, buff=0.3)

        rows = VGroup()
        for i, (label, value) in enumerate((("Email", CHANNEL["email"]), ("Instagram", CHANNEL["instagram"]),
                                            ("Code", CHANNEL["github"]))):
            y = -0.65 * i
            lab = txt(label, 34, SOFT).next_to([-0.3, y, 0], LEFT, buff=0)       # right-aligned labels
            val = Text(value, font="DejaVu Sans Mono", font_size=32).next_to([0.3, y, 0], RIGHT, buff=0)
            rows.add(VGroup(lab, val))
        rows.center()
        card = VGroup(panel(rows, buff=0.4), rows)

        body = VGroup(head, card).arrange(DOWN, buff=0.7)
        logo = ImageMobject(LOGO_FILE, height=1.8) if os.path.exists(LOGO_FILE) else None
        if logo is not None:
            Group(logo, body).arrange(RIGHT, buff=0.9)

        with self.beat() as b:
            if logo is not None:
                self.play(FadeIn(logo, scale=0.85), run_time=0.8)
            self.play(Write(thanks), run_time=b.fit(0.5))
            self.play(FadeIn(name, scale=1.1), run_time=0.6)
        with self.beat() as b:
            self.play(FadeIn(card[0]), run_time=0.4)
            for r in rows:
                self.play(FadeIn(r, shift=0.15 * RIGHT), run_time=b.fit(0.2, 0.5))
        self.wait(2.0)
        self.play(*[FadeOut(m) for m in ([logo] if logo is not None else []) + [head, card]], run_time=1.0)
