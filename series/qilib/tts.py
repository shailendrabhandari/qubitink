"""Narration audio with edge-tts (Microsoft neural voices; free; needs internet).

    python -m qilib.tts episodes/09_universal_gates            # all beats (cached)
    python -m qilib.tts episodes/09_universal_gates --audition # voice samples -> <episode>/audio/audition/

Output: <episode>/audio/<key>/beat_NN_<hash>.mp3 + timing.json. Unchanged beats are reused.
Voice: series/voice.txt (or <episode>/voice.txt), default en-US-AndrewMultilingualNeural.
"""
import argparse
import asyncio
import hashlib
import json
import os

import edge_tts
from pydub import AudioSegment

from . import SERIES_ROOT
from .episode import load_beats

DEFAULT_VOICE = "en-US-AndrewMultilingualNeural"
RATE, PITCH, VOLUME = "-6%", "-2Hz", "+0%"   # calm lecture pace
AUDITION = ["en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural", "en-US-ChristopherNeural",
            "en-US-GuyNeural", "en-GB-RyanNeural", "en-GB-ThomasNeural"]
AUDITION_TEXT = ("Here is the key fact. Theta is an irrational multiple of two pi. Repeating the rotation never "
                 "brings us back exactly to where we started.")


def voice_for(ep):
    for f in (os.path.join(ep, "voice.txt"), os.path.join(SERIES_ROOT, "voice.txt")):
        if os.path.exists(f) and open(f).read().strip():
            return open(f).read().strip()
    return DEFAULT_VOICE


async def synth(text, path, voice, tries=4):
    for attempt in range(1, tries + 1):
        try:
            await edge_tts.Communicate(text, voice, rate=RATE, pitch=PITCH, volume=VOLUME).save(path)
            if os.path.getsize(path) > 0:
                return
        except Exception as e:  # network hiccups are common
            print(f"   retry {attempt}/{tries}: {e}")
            await asyncio.sleep(2 * attempt)
    raise RuntimeError(f"edge-tts failed for: {text[:60]}...")


async def make_key(ep, key, texts, voice):
    out = os.path.join(ep, "audio", key)
    os.makedirs(out, exist_ok=True)
    timing, keep = [], set()
    for i, text in enumerate(texts):
        h = hashlib.sha1(f"{voice}|{RATE}|{PITCH}|{VOLUME}|{text}".encode()).hexdigest()[:10]
        name = f"beat_{i:02d}_{h}.mp3"
        path = os.path.join(out, name)
        keep.add(name)
        if not os.path.exists(path):
            print(f"[{key}] beat {i:02d}: synthesising")
            await synth(text, path, voice)
        d = AudioSegment.from_file(path).duration_seconds
        timing.append({"index": i, "file": os.path.relpath(path, ep), "duration": round(d, 3), "text": text})
    for f in os.listdir(out):
        if f.startswith("beat_") and f not in keep:
            os.remove(os.path.join(out, f))
    with open(os.path.join(out, "timing.json"), "w") as fh:
        json.dump({"voice": voice, "beats": timing}, fh, indent=1)
    print(f"[{key}] {len(timing)} beats, {sum(b['duration'] for b in timing)/60:.1f} min")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--audition", action="store_true")
    a = ap.parse_args()
    ep = os.path.abspath(a.episode)
    if a.audition:
        out = os.path.join(ep, "audio", "audition")
        os.makedirs(out, exist_ok=True)
        for v in AUDITION:
            print("audition:", v)
            asyncio.run(synth(AUDITION_TEXT, os.path.join(out, f"{v}.mp3"), v))
        print(f"Listen in {out}/, then:  echo <voice> > voice.txt")
        return
    voice = voice_for(ep)
    print("voice:", voice)
    for key, texts in load_beats(ep).items():
        asyncio.run(make_key(ep, key, texts, voice))


if __name__ == "__main__":
    main()
