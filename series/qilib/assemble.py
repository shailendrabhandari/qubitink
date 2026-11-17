"""Join an episode's rendered scenes into one video + .srt subtitles.

    python -m qilib.assemble episodes/09_universal_gates [main|reel]
Output: <episode>/build/final/<episode>[_reel].mp4 and .srt
"""
import json
import os
import subprocess
import sys

from .episode import jobs


def probe(path, entries):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", path],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def has_audio(path):
    return any(s.get("codec_type") == "audio" for s in probe(path, "stream=codec_type")["streams"])


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main(ep, kind="main"):
    ep = os.path.abspath(ep)
    build, name = os.path.join(ep, "build"), os.path.basename(ep) + ("_reel" if kind == "reel" else "")
    final = os.path.join(build, "final")
    os.makedirs(final, exist_ok=True)
    parts, srt, offset, n = [], [], 0.0, 1
    for _, scene in jobs(ep, kind):
        src = os.path.join(build, f"{scene}.mp4")
        if not os.path.exists(src):
            sys.exit(f"missing {src}: render it first")
        norm = os.path.join(final, f"_{scene}.mp4")  # every part gets a 48 kHz stereo AAC track
        audio = has_audio(src)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
        if not audio:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest"]
        cmd += ["-map", "0:v:0", "-map", "0:a:0" if audio else "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", norm]
        subprocess.run(cmd, check=True)
        parts.append(norm)
        cues = os.path.join(build, f"{scene}_cues.json")
        if os.path.exists(cues):
            for c in json.load(open(cues)):
                srt.append(f"{n}\n{srt_time(offset + c['start'])} --> {srt_time(offset + c['end'])}\n{c['text']}\n")
                n += 1
        offset += float(probe(norm, "format=duration")["format"]["duration"])
    lst = os.path.join(final, "_list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    out = os.path.join(final, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    with open(os.path.join(final, f"{name}.srt"), "w") as fh:
        fh.write("\n".join(srt))
    for p in parts + [lst]:
        os.remove(p)
    print(f"{out}  ({offset/60:.1f} min) + {name}.srt ({n-1} cues)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "main")
