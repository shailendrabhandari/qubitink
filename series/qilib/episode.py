"""Load an episode folder: its episode.py (scene list) and narration.py (spoken beats).

    python -m qilib.episode episodes/09_universal_gates     # prints "file scene" per render job
"""
import importlib.util
import os
import sys

from . import OUTRO_BEATS, SERIES_ROOT


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_episode(folder):
    return _load(os.path.join(folder, "episode.py"), "qi_episode")


def load_beats(folder):
    """Narration beats of an episode, plus the shared outro if the episode uses it."""
    beats = dict(_load(os.path.join(folder, "narration.py"), "qi_narration").BEATS)
    ep_file = os.path.join(folder, "episode.py")
    if os.path.exists(ep_file) and getattr(load_episode(folder), "OUTRO", False):
        beats.setdefault("outro", OUTRO_BEATS)
    return beats


def jobs(folder):
    """(scene file, scene class) pairs in render order, outro last."""
    ep = load_episode(folder)
    out = [(os.path.join(folder, f), s) for f, s in ep.SCENES]
    if getattr(ep, "OUTRO", False):
        out.append((os.path.join(SERIES_ROOT, "qilib", "outro.py"), "QubitInkOutro"))
    return out


if __name__ == "__main__":
    for f, s in jobs(os.path.abspath(sys.argv[1])):
        print(f, s)
