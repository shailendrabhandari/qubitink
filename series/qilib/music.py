"""Original ambient background music (synthesised; no samples, no licensing) and mixing under narration.

    python -m qilib.music make --seconds 120 --out music.wav      # stand-alone track
    python -m qilib.music mix final/V9_full.mp4                    # -> final/V9_full_music.mp4

Music: slow 70 BPM progression in D minor (Dm9 - Bbmaj7 - Fmaj7 - Cadd9 - Gm9 - Bbmaj7 - Fmaj7/A - Asus4),
soft detuned pads, a sparse bell arpeggio and a sub bass, with reverb. A 32-bar loop (~110 s) is rendered
with circular reverb, so it repeats seamlessly for videos of any length.
Mixing: music at -24 dB under the voice, ducked further while the voice speaks (sidechain), then
loudness-normalised to -14 LUFS (YouTube / Instagram target).
"""
import argparse
import os
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile

SR = 44100
BPM = 70
BEAT = 60 / BPM

PROGRESSION = [  # MIDI notes
    [50, 57, 60, 64, 65],   # Dm9
    [46, 53, 57, 62, 65],   # Bbmaj7
    [45, 53, 60, 64, 69],   # Fmaj7/A
    [48, 55, 62, 64, 67],   # Cadd9
    [43, 50, 53, 57, 58],   # Gm9
    [46, 53, 57, 62, 69],   # Bbmaj7
    [45, 53, 57, 60, 64],   # Fmaj7/A
    [45, 52, 57, 62, 64],   # Asus4 (add9) -> back to Dm
]
BARS_PER_CHORD = 2
LOOPS = 2                 # 2 x 8 chords x 2 bars = 32 bars


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a))          # equal-power crossfades: no dips
    e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r))
    return e


def pad_note(f, n, rng, detune=0.004):
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for k, d in enumerate((-detune, 0.0, detune)):
        ph = rng.uniform(0, 2 * np.pi, 2)
        for ch in range(2):
            fd = f * (1 + d + (0.0012 if ch else -0.0012))
            out[:, ch] += np.sin(2 * np.pi * fd * t + ph[ch]) + 0.18 * np.sin(4 * np.pi * fd * t + ph[ch])
    trem = 1 + 0.08 * np.sin(2 * np.pi * 0.11 * t + rng.uniform(0, 6))
    return out * trem[:, None] / 3


def bell(f, n_decay, vel):
    t = np.arange(n_decay) / SR
    tone = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-t * 3)
            + 0.12 * np.sin(2 * np.pi * 3.02 * f * t) * np.exp(-t * 5))
    return vel * tone * np.exp(-t / 0.9) * np.minimum(1, t / 0.004)


def render_loop(seed=9):
    rng = np.random.default_rng(seed)
    chord_len = int(BARS_PER_CHORD * 4 * BEAT * SR)
    chords = PROGRESSION * LOOPS
    n = chord_len * len(chords)
    mix = np.zeros((n, 2))
    xfade = 1.6
    for i, ch in enumerate(chords):
        start = i * chord_len
        seg = int(chord_len + xfade * SR)
        e = env(seg, xfade, xfade)
        pad = sum(pad_note(hz(m), seg, rng) for m in ch)
        core = pad[int(xfade * SR):chord_len]
        pad *= 0.12 / np.sqrt(np.mean(core ** 2))         # every chord at the same level
        idx = (start + np.arange(seg)) % n                # wrap: the loop is seamless
        mix[idx] += pad * e[:, None]
        # sub bass on the root
        t = np.arange(seg) / SR
        bass = 0.07 * np.sin(2 * np.pi * hz(ch[0] - 12) * t) * e
        mix[(start + np.arange(seg)) % n] += bass[:, None]
        # sparse bell arpeggio in eighth notes, upper register
        upper = sorted(m + 12 for m in ch[1:])
        for k in range(BARS_PER_CHORD * 8):
            if rng.random() > (0.42 if i % 2 == 0 else 0.3):
                continue
            m = upper[rng.integers(len(upper))] + (12 if rng.random() < 0.15 else 0)
            b = bell(hz(m), int(2.5 * SR), rng.uniform(0.05, 0.11))
            pos = start + int(k * BEAT / 2 * SR)
            pan = rng.uniform(0.25, 0.75)
            idx = (pos + np.arange(len(b))) % n
            mix[idx, 0] += b * (1 - pan)
            mix[idx, 1] += b * pan
    # reverb: circular convolution with a decaying-noise impulse response
    ir_len = int(3.2 * SR)
    t = np.arange(ir_len) / SR
    wet = np.zeros_like(mix)
    for ch in range(2):
        ir = rng.normal(size=ir_len) * np.exp(-t / 1.1)
        ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
        ir /= np.sqrt(np.sum(ir ** 2))
        wet[:, ch] = np.real(np.fft.ifft(np.fft.fft(mix[:, ch]) * np.fft.fft(ir, n)))
    out = 0.7 * mix + 0.45 * wet
    # gentle low-pass (one-pole, run over two copies so the loop stays seamless) to keep it warm
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * 5000 / SR)
    for ch in range(2):
        y = lfilter([1 - a], [1, -a], np.concatenate([out[:, ch], out[:, ch]]))
        out[:, ch] = y[n:]
    return out / np.max(np.abs(out)) * 0.7


def make_track(seconds, out, seed=9, fade_in=3.0, fade_out=5.0):
    loop = render_loop(seed)
    n = int(seconds * SR)
    reps = int(np.ceil(n / len(loop)))
    track = np.tile(loop, (reps, 1))[:n]
    fi, fo = int(fade_in * SR), int(min(fade_out, seconds / 3) * SR)
    track[:fi] *= np.linspace(0, 1, fi)[:, None]
    track[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    wavfile.write(out, SR, (track * 32767).astype(np.int16))
    return out


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def mix(video, out=None, music_db=-24.0, seed=9, music=None):
    out = out or os.path.splitext(video)[0] + "_music.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        music = music or make_track(duration(video) + 1, os.path.join(tmp, "music.wav"), seed)
        gain = 10 ** (music_db / 20)
        graph = (f"[1:a]volume={gain:.4f}[m];"
                 "[m][0:a]sidechaincompress=threshold=0.015:ratio=6:attack=30:release=600[duck];"
                 "[0:a][duck]amix=inputs=2:duration=first:normalize=0,"
                 "loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", music, "-filter_complex", graph,
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                        "-ar", "48000", "-movflags", "+faststart", out], check=True)
    print("->", out)
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    mk = sub.add_parser("make"); mk.add_argument("--seconds", type=float, default=120)
    mk.add_argument("--out", default="music.wav"); mk.add_argument("--seed", type=int, default=9)
    mx = sub.add_parser("mix"); mx.add_argument("video"); mx.add_argument("--out")
    mx.add_argument("--music-db", type=float, default=-24.0); mx.add_argument("--seed", type=int, default=9)
    a = ap.parse_args()
    if a.cmd == "make":
        print("->", make_track(a.seconds, a.out, a.seed))
    else:
        mix(a.video, a.out, a.music_db, a.seed)


if __name__ == "__main__":
    main()
