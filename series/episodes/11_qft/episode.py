"""Video 11 - The Quantum Fourier Transform and its Applications.
Structure follows the standard presentation: DFT -> QFT -> circuit -> phase estimation -> order finding,
factoring -> hidden subgroup problem."""

TITLE = "The Quantum Fourier Transform"

# (scene file, scene class) in playing order
SCENES = [
    ("scenes_01_03.py", "V11_00_Title"),
    ("scenes_01_03.py", "V11_01_Intro"),
    ("scenes_01_03.py", "V11_02_DFT"),
    ("scenes_01_03.py", "V11_03_QFT"),
    ("scenes_04_05.py", "V11_04_Circuit"),
    ("scenes_04_05.py", "V11_05_PhaseEst"),
    ("scenes_06_07.py", "V11_06_Factoring"),
    ("scenes_06_07.py", "V11_07_Outlook"),
]

# YouTube chapters:  python -m qilib.chapters episodes/11_qft
CHAPTERS = {
    "V11_01_Intro": "Why the Fourier transform?",
    "V11_02_DFT": "The discrete Fourier transform",
    "V11_03_QFT": "The quantum Fourier transform",
    "V11_04_Circuit": "Building the QFT circuit",
    "V11_05_PhaseEst": "Phase estimation",
    "V11_06_Factoring": "Order finding and factoring",
    "V11_07_Outlook": "Hidden subgroups, recap and what's next",
}

# Cover images:  bash make.sh 11 thumb   -> build/thumbs/*.jpg
THUMBS = [("thumbnail.py", "V11_Thumbnail", "1920x1080"),
          ("thumbnail.py", "V11_ReelCover", "1080x1920")]

MUSIC = True    # ambient background music under the narration (qilib/music.py)

OUTRO = True    # end card: thanks for watching, email, Instagram, GitHub
