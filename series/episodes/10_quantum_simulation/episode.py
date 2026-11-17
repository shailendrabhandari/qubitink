"""Video 10 - Quantum Simulation: Teaching a Quantum Computer to Imitate Nature.
Source: Nielsen & Chuang, Section 4.7 (pp. 204-212)."""

TITLE = "Quantum Simulation"

# (scene file, scene class) in playing order
SCENES = [
    ("scenes_01_04.py", "V10_00_Title"),
    ("scenes_01_04.py", "V10_01_Why"),
    ("scenes_01_04.py", "V10_02_Task"),
    ("scenes_01_04.py", "V10_03_Obstacle"),
    ("scenes_01_04.py", "V10_04_Trotter"),
    ("scenes_05_07.py", "V10_05_Circuits"),
    ("scenes_05_07.py", "V10_06_Particle"),
    ("scenes_05_07.py", "V10_07_Outlook"),
]

# YouTube chapters:  python -m qilib.chapters episodes/10_quantum_simulation
CHAPTERS = {
    "V10_01_Why": "Why simulate quantum systems?",
    "V10_02_Task": "The task: e^(-iHt) for local Hamiltonians",
    "V10_03_Obstacle": "The obstacle: non-commuting terms",
    "V10_04_Trotter": "The Trotter formula",
    "V10_05_Circuits": "Circuits and a simulated Ising chain",
    "V10_06_Particle": "A particle on a line (split-operator)",
    "V10_07_Outlook": "Limits, recap and what's next",
}

MUSIC = True    # ambient background music under the narration (qilib/music.py)

OUTRO = True    # end card: thanks for watching, email, Instagram, GitHub
