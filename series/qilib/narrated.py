"""Beat-synchronised narration for ManimGL scenes.

    class MyScene(NarratedScene):
        AUDIO_KEY = "part2"                         # key in the episode's narration.py
        def construct(self):
            with self.beat() as b:                  # starts audio clip 0 now
                self.play(Write(eq), run_time=b.fit(0.5))   # 50 % of the clip length
            with self.beat():                       # starts once clip 0 (+ pause) has ended
                ...

Leaving a `with` block waits until the clip (plus PAUSE) has finished; if the animations run
longer, the next clip starts later and a warning is printed. Without audio (tts not run yet)
durations are estimated from word count, so scenes still render, silently.
"""
import json
import os

from manimlib import Scene

from . import episode_dir
from . import glfix  # noqa: F401  (keeps frames from being saved black on some machines)
from .episode import load_beats

PAUSE = 0.45          # silence after every beat (s)
FALLBACK_WPS = 2.5    # words per second when no audio exists yet (~150 wpm)


class Beat:
    def __init__(self, scene, index, text, path, duration):
        self.scene, self.index, self.text, self.path, self.duration = scene, index, text, path, duration

    def __enter__(self):
        self.t0 = self.scene.get_time()
        if self.path:
            self.scene.add_sound(self.path)
        self.cap = self.scene._caption(self.text, self.duration) if self.scene.CAPTIONS else None
        if self.cap is not None:
            self.scene.add(self.cap)
        self.scene._cues.append({"index": self.index, "start": round(self.t0, 3),
                                 "end": round(self.t0 + self.duration, 3), "text": self.text})
        return self

    def fit(self, frac=1.0, minimum=0.4):
        """Run time equal to a fraction of this beat's clip length."""
        return max(minimum, frac * self.duration)

    def __exit__(self, exc_type, *_):
        if exc_type is not None:
            return False
        remaining = self.t0 + self.duration + PAUSE - self.scene.get_time()
        if remaining > 0.02:
            self.scene.wait(remaining)
        elif remaining < -0.3:
            print(f"  [narration] beat {self.index} animations overran the audio by {-remaining:.1f}s")
        if self.cap is not None:
            self.scene.remove(self.cap)
        return False


class NarratedScene(Scene):
    AUDIO_KEY: str = ""
    CAPTIONS = False          # burned-in subtitles (reels: most people watch muted)
    CAPTION_Y = -2.3          # screen y of the caption line
    CAPTION_SIZE = 24
    CAPTION_WIDTH = 4.0       # max caption width (screen units)
    CAPTION_WORDS = 6         # words per caption chunk

    def _caption(self, text, duration):
        """Chunks of the beat text shown one after another, timed by word count."""
        from manimlib import BLACK, WHITE, Text, VGroup
        words = text.split()
        chunks = [words[i:i + self.CAPTION_WORDS] for i in range(0, len(words), self.CAPTION_WORDS)]
        if len(chunks) > 1 and len(chunks[-1]) <= 2:      # avoid a dangling one-word chunk
            chunks[-2] += chunks.pop()
        group = VGroup()
        for c in chunks:
            t = Text(" ".join(c), font="DejaVu Sans", font_size=self.CAPTION_SIZE).set_color(WHITE)
            t.set_max_width(self.CAPTION_WIDTH).set_backstroke(BLACK, 8)
            t.move_to([0, self.CAPTION_Y, 0])
            group.add(t)
        group.fix_in_frame()
        ends, acc = [], 0
        for c in chunks:
            acc += len(c)
            ends.append(duration * acc / len(words))
        clock = {"t": 0.0}

        def show(m, dt=0.0):
            clock["t"] += dt
            k = next((i for i, e in enumerate(ends) if clock["t"] < e), None)
            for i, sub in enumerate(m):
                sub.set_opacity(1.0 if i == k else 0.0)

        show(group)
        group.add_updater(show)
        return group

    def setup(self):
        super().setup()
        ep = episode_dir()
        texts = load_beats(ep)[self.AUDIO_KEY]
        timing_path = os.path.join(ep, "audio", self.AUDIO_KEY, "timing.json")
        recorded = {}
        if os.path.exists(timing_path):
            with open(timing_path) as fh:
                recorded = {b["index"]: b for b in json.load(fh)["beats"]}
        self._beats, stale = [], 0
        for i, text in enumerate(texts):
            rec = recorded.get(i)
            path = os.path.join(ep, rec["file"]) if rec else None
            if rec and rec["text"] == text and os.path.exists(path):
                self._beats.append((text, path, rec["duration"]))
            else:
                stale += bool(recorded)
                self._beats.append((text, None, len(text.split()) / FALLBACK_WPS))
        if not recorded:
            print(f"  [narration] no audio for '{self.AUDIO_KEY}': silent render with estimated timing")
        elif stale:
            print(f"  [narration] {stale} beat(s) changed since tts ran: rerun make.sh")
        self._next_beat = 0
        self._cues = []

    def beat(self, index=None):
        i = self._next_beat if index is None else index
        self._next_beat = i + 1
        return Beat(self, i, *self._beats[i])

    def tear_down(self):
        if self._next_beat != len(self._beats):
            print(f"  [narration] used {self._next_beat}/{len(self._beats)} beats of '{self.AUDIO_KEY}'")
        out = os.path.join(episode_dir(), "build")
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, f"{type(self).__name__}_cues.json"), "w") as fh:
            json.dump(self._cues, fh, indent=1)
        super().tear_down()
