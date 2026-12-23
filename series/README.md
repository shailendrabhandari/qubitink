# Qubit Ink video series

Narrated, 3Blue1Brown-style explainer videos on quantum computation, following
Nielsen & Chuang, *Quantum Computation and Quantum Information*.
Animations: [ManimGL](https://github.com/3b1b/manim) 1.7.2 · Voice: [edge-tts](https://github.com/rany2/edge-tts) · Assembly: ffmpeg.

| # | Episode | Book |
|---|---------|------|
| 09 | [Universal Quantum Gates](episodes/09_universal_gates/SCRIPT.md) | §4.5–4.6 |
| 10 | [Quantum Simulation](episodes/10_quantum_simulation/SCRIPT.md) | §4.7 |
| 11 | [The Quantum Fourier Transform](episodes/11_qft/SCRIPT.md) | Ch. 5 |
| 12 | [Quantum Search](episodes/12_quantum_search/SCRIPT.md) | Ch. 6 |

## Quick start (Ubuntu)

```bash
bash setup.sh                    # conda env "qubitink", checks LaTeX + xvfb
conda activate qubitink
bash make.sh 09 preview          # 480p check   -> episodes/09_universal_gates/build/final/
bash make.sh 09 4k               # 3840x2160, CRF 16 master + .srt subtitles
```

Vertical reel for Instagram / YouTube Shorts (1080x1920, burned-in captions, ends with "watch the full video"):
`bash make.sh 09 reel` -> `episodes/09_universal_gates/build/final/09_universal_gates_reel.mp4`

Cover images (YouTube thumbnail 1920x1080 + reel cover 1080x1920): `bash make.sh 09 thumb` -> `build/thumbs/*.jpg`
YouTube chapters from the rendered scene lengths: `python -m qilib.chapters episodes/09_universal_gates`

Background music (original, synthesised; mixed 24 dB under the voice, ducked while speaking, -14 LUFS):
added automatically when `MUSIC = True` in episode.py -> `build/final/<name>_music.mp4`.
For any existing video: `python -m qilib.music mix path/to/video.mp4 [--music-db -28]`

Long renders: `nohup bash make.sh 09 4k > render.log 2>&1 &` then `tail -3 render.log`.
Re-render one scene and re-join: `bash make.sh 09 4k V9_04_Toolbox`.

## How it works

```
series/
├── make.sh              voice -> render every scene -> join (+ .srt)
├── setup.sh             one-time environment setup
├── custom_config.yml    ManimGL: 25 fps, dark background, LaTeX template
├── voice.txt            narrator voice for all episodes (edge-tts name)
├── qilib/               shared code
│   ├── style.py         palette, logo, title card, circuit drawer, Bloch sphere
│   ├── narrated.py      NarratedScene: each `with self.beat():` block is timed to one audio clip
│   │                    (CAPTIONS = True burns in subtitles, used for reels)
│   ├── tts.py           narration.py -> audio clips (cached; only changed lines are re-voiced)
│   ├── assemble.py      joins scenes, writes subtitles from the narration timing
│   ├── outro.py         end card: thanks for watching, email, Instagram, GitHub
│   ├── music.py         original ambient music + mixing under the narration
│   ├── chapters.py      YouTube chapter timestamps
│   └── episode.py       reads an episode folder
└── episodes/
    ├── _template/       copy this to start a new episode
    └── 09_universal_gates/
        ├── episode.py   scene list (+ OUTRO on/off)
        ├── narration.py spoken text, one entry per beat
        ├── scenes_*.py  animations
        ├── reel.py      vertical reel (REEL in episode.py)
        ├── thumbnail.py cover images (THUMBS in episode.py)
        ├── SCRIPT.md    readable script
        └── checks.py    numerical checks of every number in the script
```

## New episode

```bash
cp -r episodes/_template episodes/10_quantum_simulation
# edit episode.py (scene list), narration.py (text), scenes.py (animations)
bash make.sh 10 preview
```

Narration and animation stay in sync automatically: write one narration line per idea, and animate it inside
one `with self.beat() as b:` block (`run_time=b.fit(0.5)` = half the clip length).
Without internet the scenes still render silently with estimated timing.

## Shorts (music-only reels)

| Reel | Topic |
|---|---|
| [01](shorts/01_cat_phase_space/) | Schrödinger's cat in phase space: Wigner function and decoherence |

## Requirements

Ubuntu, conda, TinyTeX (LaTeX + dvisvgm), ffmpeg (installed in the env), xvfb for off-screen rendering.
`setup.sh` installs or checks all of these.

Contact: thequbitink@gmail.com · Instagram [@qubitink](https://www.instagram.com/qubitink/)
