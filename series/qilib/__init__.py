"""qilib - shared building blocks for Qubit Ink videos (ManimGL 1.7.2)."""
import os
import subprocess as _sp
import sys

SERIES_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(SERIES_ROOT)
LOGO_FILE = os.path.join(REPO_ROOT, "generated_images", "qubitink_avatar_vibrant_1440_circle.png")

CHANNEL = {
    "name": "Qubit Ink",
    "email": "thequbitink@gmail.com",
    "instagram": "@qubitink",
    "github": "github.com/shailendrabhandari/qubitink",
}


# Spoken end card (rendered by qilib/outro.py when an episode sets OUTRO = True)
OUTRO_BEATS = [
    "Thanks for watching Qubit Ink.",
    "If you have a question, or an idea for a future video, write to the qubit ink at gmail dot com, "
    "or follow Qubit Ink on Instagram. The code for this video is on GitHub.",
]


def episode_dir():
    """Folder of the episode being rendered (set by make.sh as QI_EPISODE)."""
    return os.path.abspath(os.environ.get("QI_EPISODE", os.getcwd()))


# ---- encoding quality ---------------------------------------------------------
# ManimGL passes no quality setting to ffmpeg (x264 default CRF 23 softens thin lines).
# Encode at CRF 16 / preset slow; override with QI_CRF / QI_PRESET.
if "manimlib" in sys.modules:  # only inside a manimgl render (tts/assemble never import manim)
    import manimlib.scene.scene_file_writer as _sfw

    _X264 = ["-crf", os.environ.get("QI_CRF", "16"), "-preset", os.environ.get("QI_PRESET", "slow")]

    class _SP:
        def __getattr__(self, name):
            return getattr(_sp, name)

        @staticmethod
        def Popen(cmd, *args, **kwargs):
            if isinstance(cmd, list) and "rawvideo" in cmd and "-vcodec" in cmd:
                cmd = cmd[:-1] + _X264 + cmd[-1:]
            return _sp.Popen(cmd, *args, **kwargs)

    _sfw.sp = _SP()
