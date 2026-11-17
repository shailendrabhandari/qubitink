"""YouTube chapter list from the rendered scene lengths.

    python -m qilib.chapters episodes/09_universal_gates [folder with the scene .mp4 files]
Scenes without a CHAPTERS entry (e.g. the title card) merge into the next chapter; the first starts at 0:00.
"""
import os
import subprocess
import sys

from .episode import jobs, load_episode


def length(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def stamp(t):
    t = int(t); h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def main(ep, videos=None):
    ep = os.path.abspath(ep)
    videos = videos or os.path.join(ep, "build")
    names = getattr(load_episode(ep), "CHAPTERS", {})
    t, first = 0.0, True
    for _, scene in jobs(ep):
        if scene in names:
            print(f"{stamp(0 if first else t)} {names[scene]}")
            first = False
        t += length(os.path.join(videos, f"{scene}.mp4"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
