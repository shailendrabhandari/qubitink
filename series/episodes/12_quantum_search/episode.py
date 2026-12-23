"""Video 12 - Quantum Search (Grover's algorithm): oracle -> iteration -> geometry -> stopping -> circuit ->
counting -> limits and uses."""

TITLE = "Quantum Search"

# (scene file, scene class) in playing order
SCENES = [
    ("scenes_01_03.py", "V12_00_Title"),
    ("scenes_01_03.py", "V12_01_Problem"),
    ("scenes_01_03.py", "V12_02_Oracle"),
    ("scenes_01_03.py", "V12_03_Iteration"),
    ("scenes_01_03.py", "V12_03b_City"),
    ("scenes_04_06.py", "V12_04_Geometry"),
    ("scenes_04_06.py", "V12_05_Stopping"),
    ("scenes_04_06.py", "V12_06_Circuit"),
    ("scenes_07_08.py", "V12_07_Counting"),
    ("scenes_07_08.py", "V12_08_Limits"),
]

# YouTube chapters:  python -m qilib.chapters episodes/12_quantum_search
CHAPTERS = {
    "V12_01_Problem": "Searching without structure",
    "V12_02_Oracle": "The oracle: recognizing a solution",
    "V12_03_Iteration": "The Grover iteration",
    "V12_04_Geometry": "Why it works: two reflections make a rotation",
    "V12_05_Stopping": "When to stop",
    "V12_06_Circuit": "Building the circuit",
    "V12_07_Counting": "Quantum counting",
    "V12_08_Limits": "Limits, uses and recap",
}

# Cover images:  bash make.sh 12 thumb   -> build/thumbs/*.jpg
THUMBS = [("thumbnail.py", "V12_Thumbnail", "1920x1080"),
          ("thumbnail.py", "V12_ReelCover", "1080x1920")]

MUSIC = True    # ambient background music under the narration (qilib/music.py)

OUTRO = True    # end card: thanks for watching, email, Instagram, GitHub
