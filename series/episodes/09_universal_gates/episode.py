"""Video 9 - Universal Quantum Gates: Building Quantum Computation from a Small Toolbox.
Source: Nielsen & Chuang, Section 4.5 (and 4.6 for the closing)."""

TITLE = "Universal Quantum Gates"

# (scene file, scene class) in playing order
SCENES = [
    ("scenes_01_02.py", "V9_00_Title"),
    ("scenes_01_02.py", "V9_01_Universality"),
    ("scenes_01_02.py", "V9_02_ZYZ_Hadamard"),
    ("scenes_03_06.py", "V9_03_Entangling"),
    ("scenes_03_06.py", "V9_04_Toolbox"),
    ("scenes_03_06.py", "V9_05_Efficiency"),
    ("scenes_03_06.py", "V9_06_Closing"),
]

# vertical 1080x1920 reel:  bash make.sh 09 reel
REEL = [("reel.py", "V9_Reel")]

# cover images:  bash make.sh 09 thumb   (file, scene, resolution)
THUMBS = [("thumbnail.py", "V9_Thumbnail", "1920x1080"),
          ("thumbnail.py", "V9_ReelCover", "1080x1920")]

# YouTube chapters:  python -m qilib.chapters episodes/09_universal_gates   (title card merges into the first)
CHAPTERS = {
    "V9_01_Universality": "What does universal mean?",
    "V9_02_ZYZ_Hadamard": "Single-qubit gates as rotations (Z-Y decomposition)",
    "V9_03_Entangling": "Adding CNOT: exact universality",
    "V9_04_Toolbox": "A finite toolbox: H, T and CNOT",
    "V9_05_Efficiency": "Universal is not efficient",
    "V9_06_Closing": "Summary and next: quantum simulation",
}

MUSIC = True    # ambient background music under the narration (qilib/music.py)

OUTRO = False   # end card "Thanks for watching Qubit Ink" starts with Video 10
