"""Schrödinger's cat in phase space - a ~2 min vertical reel (1080x1920, 30 fps) with ambient music.

Physics (exact, no approximations; checked against QuTiP mesolve, see check_physics.py):
  harmonic oscillator, even cat state |psi> ~ |alpha> + |-alpha>, alpha = 3,
  free rotation H = w a^dag a and photon loss (Lindblad operator sqrt(kappa) a).
  Under loss |b><g| -> <g|b>^(1 - e^{-G}) |b e^{-G/2}><g e^{-G/2}|,  G = integral of kappa dt,
  so the cat's coherence decays as exp(-2|alpha|^2 (1 - e^{-G})): about 2|alpha|^2 = 18 times faster
  than the energy (which decays as e^{-G}).
  Wigner function of |b><g| with z = (x + i p)/sqrt2:
      W = (1/pi) exp(-2 (z - b)(z* - g*) - |b|^2/2 - |g|^2/2 + b g*)

    python cat_reel.py              # full: build/cat_phase_space.mp4 (+ _music.mp4)
    python cat_reel.py --preview    # 540x960, 15 fps, quick check
"""
import argparse
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SERIES = os.path.dirname(os.path.dirname(HERE))
LOGO = os.path.join(os.path.dirname(SERIES), "generated_images", "qubitink_avatar_vibrant_1440_circle.png")

# ------------------------------------------------------------------ physics
ALPHA = 3.0
PERIOD = 10.0                    # one phase-space rotation per 10 s of video
OMEGA = 2 * np.pi / PERIOD
T_TOTAL = 120.0
LOSS_START, LOSS_RAMP, G_FINAL, LOSS_END = 46.0, 6.0, 0.30, 100.0   # damping switched on smoothly
XMAX = 6.2                       # phase-space window: x, p in [-XMAX, XMAX]
N0 = 1 / (2 + 2 * np.exp(-2 * ALPHA ** 2))


def G_of(t):
    """Accumulated damping G(t) = integral of kappa: smooth ramp-up, constant rate, then frozen."""
    rate = G_FINAL / (LOSS_END - LOSS_START - LOSS_RAMP / 2)
    if t <= LOSS_START:
        return 0.0
    if t <= LOSS_START + LOSS_RAMP:
        s = t - LOSS_START
        return rate * s * s / (2 * LOSS_RAMP)
    return rate * (min(t, LOSS_END) - LOSS_START - LOSS_RAMP / 2)


def wigner(t, Z):
    G = G_of(t)
    b = ALPHA * np.exp(-G / 2 - 1j * OMEGA * t)
    c = np.exp(-2 * ALPHA ** 2 * (1 - np.exp(-G)))
    zc = np.conj(Z)

    def term(b_, g_):
        return np.exp(-2 * (Z - b_) * (zc - np.conj(g_)) - abs(b_) ** 2 / 2 - abs(g_) ** 2 / 2 + b_ * np.conj(g_))

    return (N0 / np.pi) * np.real(term(b, b) + term(-b, -b) + c * (term(b, -b) + term(-b, b)))


def negativity(t, n=241):
    x = np.linspace(-XMAX, XMAX, n)
    X, P = np.meshgrid(x, x)
    W = wigner(t, (X + 1j * P) / np.sqrt(2))
    return (np.abs(W).sum() * (x[1] - x[0]) ** 2 - 1) / 2


# ------------------------------------------------------------------ look
BG = np.array([8, 10, 16], np.float32)
GOLD = [(0.0, (0, 0, 0)), (0.25, (90, 30, 0)), (0.55, (255, 130, 0)), (0.8, (255, 210, 80)), (1.0, (255, 250, 220))]
CYAN = [(0.0, (0, 0, 0)), (0.25, (0, 45, 70)), (0.55, (0, 170, 230)), (0.8, (90, 225, 255)), (1.0, (220, 250, 255))]
W_REF = 1 / np.pi                # colour scale: |W| = 1/pi maps to the brightest colour

CAPTIONS = [  # (start, end, title, subtitle)
    (0.8, 7.5, "Schrödinger's cat", "seen in phase space"),
    (8.5, 19.5, "One oscillator, two places at once", "a cat state:  |α⟩ + |−α⟩"),
    (20.5, 32.5, "The stripes are quantum interference", "gold: W > 0      cyan: W < 0"),
    (33.5, 45.0, "Negative values", "no classical probability can do this"),
    (46.5, 61.5, "Now it leaks photons to its environment", "photon loss (decoherence)"),
    (62.5, 79.5, "The stripes fade first …", "interference decays 2|α|² = 18× faster than the energy"),
    (80.5, 97.5, "… the two blobs survive", "a classical mixture: alive OR dead"),
    (98.5, 109.0, "Decoherence", "why the everyday world looks classical"),
]
END_START = 109.5


def ramp(cmap, v):
    v = np.clip(v, 0, 1)
    xs = np.array([p for p, _ in cmap]); cols = np.array([c for _, c in cmap], np.float32)
    return np.stack([np.interp(v, xs, cols[:, k]) for k in range(3)], -1)


def font(size, bold=False):
    for f in (f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf",):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def fade(t, a, b, f=0.7):
    return float(np.clip(min((t - a) / f, (b - t) / f), 0, 1))


class Renderer:
    def __init__(self, W_, H_, fps):
        self.W, self.H, self.fps = W_, H_, fps
        s = W_ / 1080
        self.s = s
        self.side = int(960 * s)                       # phase-space square
        self.top = int(430 * s)
        x = np.linspace(-XMAX, XMAX, self.side)
        X, P = np.meshgrid(x, -x)                      # p increases upwards
        self.Z = (X + 1j * P) / np.sqrt(2)
        self.f_title, self.f_sub, self.f_small = font(int(52 * s), True), font(int(34 * s)), font(int(29 * s))
        self.f_head = font(int(30 * s), True)
        times = np.linspace(0, T_TOTAL, 241)
        self.neg_t, self.neg = times, np.array([negativity(t) for t in times])
        self.logo = Image.open(LOGO).convert("RGBA") if os.path.exists(LOGO) else None

    def phase_space(self, t):
        Wv = wigner(t, self.Z) / W_REF
        img = ramp(GOLD, np.maximum(Wv, 0) ** 0.75) + ramp(CYAN, np.maximum(-Wv, 0) ** 0.75)
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        glow = im.filter(ImageFilter.GaussianBlur(14 * self.s))
        out = np.asarray(im, np.float32) + 0.9 * np.asarray(glow, np.float32)
        return out

    def frame(self, i):
        t = i / self.fps
        s, W_, H_ = self.s, self.W, self.H
        canvas = np.empty((H_, W_, 3), np.float32); canvas[:] = BG
        # vignette
        yy, xx = np.mgrid[0:H_, 0:W_]
        r = np.hypot((xx - W_ / 2) / W_, (yy - H_ * 0.48) / H_)
        canvas *= (1.15 - 0.6 * r)[..., None]
        ps_alpha = 1.0 - fade(t, END_START, 1e9, 1.2) if t > END_START else min(1.0, t / 1.5)
        ps = self.phase_space(t) * ps_alpha
        x0 = (W_ - self.side) // 2
        canvas[self.top:self.top + self.side, x0:x0 + self.side] += ps
        base = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).convert("RGBA")
        im = Image.new("RGBA", base.size, (0, 0, 0, 0))     # overlay: text/lines with real transparency
        d = ImageDraw.Draw(im)

        # axes + labels
        cx, cy = x0 + self.side // 2, self.top + self.side // 2
        ax_a = int(70 * ps_alpha)
        d.line([(x0, cy), (x0 + self.side, cy)], fill=(200, 210, 230, ax_a), width=max(1, int(2 * s)))
        d.line([(cx, self.top), (cx, self.top + self.side)], fill=(200, 210, 230, ax_a), width=max(1, int(2 * s)))
        d.text((x0 + self.side - int(36 * s), cy + int(8 * s)), "x", font=self.f_sub, fill=(200, 210, 230, int(160 * ps_alpha)))
        d.text((cx + int(12 * s), self.top + int(4 * s)), "p", font=self.f_sub, fill=(200, 210, 230, int(160 * ps_alpha)))

        # header
        hx = W_ // 2
        label = "QUBIT INK"
        tw = d.textlength(label, font=self.f_head)
        if self.logo is not None:
            lg = self.logo.resize((int(46 * s), int(46 * s)))
            im.alpha_composite(lg, (int(hx - tw / 2 - 58 * s), int(92 * s)))
        d.text((hx - tw / 2, int(100 * s)), label, font=self.f_head, fill=(170, 180, 200, 255))

        # captions
        for a, b, title, sub in CAPTIONS:
            al = fade(t, a, b)
            if al <= 0:
                continue
            for txt, f, y, col in ((title, self.f_title, 205, (255, 255, 255)), (sub, self.f_sub, 280, (175, 185, 205))):
                w = d.textlength(txt, font=f)
                if w > W_ - 80 * s:      # shrink long lines to fit
                    f = font(int(f.size * (W_ - 80 * s) / w), f is self.f_title)
                    w = d.textlength(txt, font=f)
                d.text(((W_ - w) / 2, int(y * s)), txt, font=f, fill=col + (int(255 * al),))

        # negativity graph
        g_al = ps_alpha * min(1.0, max(0.0, (t - 20) / 1.5))
        if g_al > 0:
            gx0, gx1, gy0, gy1 = int(110 * s), int(970 * s), int(1440 * s), int(1580 * s)
            d.line([(gx0, gy1), (gx1, gy1)], fill=(150, 160, 180, int(120 * g_al)), width=max(1, int(2 * s)))
            k = int(np.searchsorted(self.neg_t, t)) + 1
            pts = [(gx0 + (gx1 - gx0) * tt / T_TOTAL, gy1 - (gy1 - gy0) * v / self.neg[0])
                   for tt, v in zip(self.neg_t[:k], self.neg[:k])]
            if len(pts) > 1:
                d.line(pts, fill=(0, 200, 255, int(240 * g_al)), width=max(2, int(5 * s)))
                px, py = pts[-1]
                rr = 7 * s
                d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(220, 250, 255, int(255 * g_al)))
            d.text((gx0, gy1 + int(10 * s)), "quantum interference (Wigner negativity)", font=self.f_small,
                   fill=(160, 170, 190, int(230 * g_al)))

        # end card
        if t > END_START:
            al = fade(t, END_START + 0.5, 1e9, 1.0)
            if self.logo is not None:
                size = int(260 * s)
                lg = self.logo.resize((size, size))
                lg.putalpha(lg.getchannel("A").point(lambda v: int(v * al)))
                im.alpha_composite(lg, ((W_ - size) // 2, int(640 * s)))
            for txt, f, y, col in (("Qubit Ink", font(int(84 * s), True), 950, (255, 213, 74)),
                                   ("@qubitink", font(int(44 * s)), 1065, (230, 235, 245)),
                                   ("Full videos on YouTube", font(int(38 * s)), 1135, (175, 185, 205))):
                w = d.textlength(txt, font=f)
                d.text(((W_ - w) / 2, int(y * s)), txt, font=f, fill=col + (int(255 * al),))
        im = Image.alpha_composite(base, im)
        # global fade out
        if t > T_TOTAL - 1.0:
            arr = np.asarray(im, np.float32) * max(0.0, (T_TOTAL - t) / 1.0)
            im = Image.fromarray(arr.astype(np.uint8))
        return np.asarray(im.convert("RGB"), np.uint8).tobytes()


_R = None


def _init(w, h, fps):
    global _R
    _R = Renderer(w, h, fps)


def _frame(i):
    return _R.frame(i)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="540x960 at 15 fps")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--no-music", action="store_true")
    a = ap.parse_args()
    w, h, fps = (540, 960, 15) if a.preview else (1080, 1920, 30)
    out_dir = os.path.join(HERE, "build"); os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "cat_phase_space" + ("_preview" if a.preview else "") + ".mp4")
    n = int(T_TOTAL * fps)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(a.jobs, initializer=_init, initargs=(w, h, fps)) as pool:
        for k, buf in enumerate(pool.imap(_frame, range(n), chunksize=4)):
            ff.stdin.write(buf)
            if k % (fps * 10) == 0:
                print(f"  {k / fps:5.0f} s / {T_TOTAL:.0f} s", flush=True)
    ff.stdin.close(); ff.wait()
    print("->", out)
    if not a.no_music:
        sys.path.insert(0, SERIES)
        from qilib.music import make_track
        wav = os.path.join(out_dir, "music.wav")
        make_track(T_TOTAL, wav, seed=21, fade_in=2.5, fade_out=6.0)
        final = out.replace(".mp4", "_music.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                        "-ar", "48000", "-shortest", "-movflags", "+faststart", final], check=True)
        print("->", final)


if __name__ == "__main__":
    main()
