# Qubit Ink video series

Narrated, 3Blue1Brown-style explainer videos on quantum computation, following
Nielsen & Chuang, *Quantum Computation and Quantum Information*.
Animations: [ManimGL](https://github.com/3b1b/manim) 1.7.2 · Voice: [edge-tts](https://github.com/rany2/edge-tts) · Assembly: ffmpeg.

| # | Episode | Book |
|---|---------|------|
| 09 | [Universal Quantum Gates](episodes/09_universal_gates/SCRIPT.md) | §4.5–4.6 |

## Quick start (Ubuntu)

```bash
bash setup.sh                    # conda env "qubitink", checks LaTeX + xvfb
conda activate qubitink
bash make.sh 09 preview          # 480p check   -> episodes/09_universal_gates/build/final/
bash make.sh 09 4k               # 3840x2160, CRF 16 master + .srt subtitles
```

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
│   ├── tts.py           narration.py -> audio clips (cached; only changed lines are re-voiced)
│   ├── assemble.py      joins scenes, writes subtitles from the narration timing
│   ├── outro.py         end card: thanks for watching, email, Instagram, GitHub
│   └── episode.py       reads an episode folder
└── episodes/
    ├── _template/       copy this to start a new episode
    └── 09_universal_gates/
        ├── episode.py   scene list (+ OUTRO on/off)
        ├── narration.py spoken text, one entry per beat
        ├── scenes_*.py  animations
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

## Requirements

Ubuntu, conda, TinyTeX (LaTeX + dvisvgm), ffmpeg (installed in the env), xvfb for off-screen rendering.
`setup.sh` installs or checks all of these.

Contact: thequbitink@gmail.com · Instagram [@qubitink](https://www.instagram.com/qubitink/)
