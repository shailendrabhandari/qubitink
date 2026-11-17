# Schrödinger's cat in phase space (reel, ~2 min, 1080x1920)

An even cat state |α⟩ + |−α⟩ (α = 3) of a harmonic oscillator, shown as its Wigner function:
two coherent "blobs" plus interference fringes where W < 0 (cyan). Photon loss is then switched on;
the fringes vanish ~2|α|² = 18× faster than the energy, leaving a classical mixture.

The evolution is exact (closed form for amplitude damping) and is checked against a full
master-equation solution with QuTiP:  `python check_physics.py`  (needs `pip install qutip`).

```bash
conda activate qubitink
python cat_reel.py --preview     # 540x960, 15 fps (quick look)
python cat_reel.py               # 1080x1920, 30 fps -> build/cat_phase_space_music.mp4
```
Music: original ambient track from `qilib/music.py` (seed 21), normalised to -16 LUFS.
Edit captions/timing in `CAPTIONS` at the top of `cat_reel.py`.
