#!/usr/bin/env bash
# One-time setup on a new Ubuntu machine:  bash setup.sh
# Creates the conda env "qubitink" (ManimGL 1.7.2 + edge-tts) and checks LaTeX / xvfb.
set -eo pipefail
eval "$(conda shell.bash hook)"

echo "== conda env qubitink"
if ! conda env list | awk '{print $1}' | grep -qx qubitink; then
  # ManimPango (text rendering) and ffmpeg come from conda-forge; pip cannot build ManimPango on Linux.
  conda create -y -n qubitink --override-channels -c conda-forge python=3.11 manimpango ffmpeg
fi
conda activate qubitink
# setuptools<81: ManimGL 1.7.2 still imports pkg_resources
python -m pip install "manimgl==1.7.2" "setuptools<81" edge-tts

echo "== LaTeX (TinyTeX, no sudo needed)"
if ! command -v latex >/dev/null || ! kpsewhich standalone.cls >/dev/null 2>&1; then
  cat <<'EOF'
  Install TinyTeX and the packages ManimGL needs, then re-run this script:
    wget -qO- "https://yihui.org/tinytex/install-bin-unix.sh" | sh
    echo 'export PATH="$HOME/.TinyTeX/bin/x86_64-linux:$PATH"' >> ~/.bashrc && source ~/.bashrc
    tlmgr update --self
    tlmgr install standalone preview dvisvgm babel-english amsfonts xcolor
EOF
  exit 1
fi
case "$(command -v dvisvgm)" in
  *TinyTeX*|"$HOME"/bin/*) ;;
  *) echo "  dvisvgm must come from TinyTeX (the apt one cannot find TinyTeX fonts): tlmgr install dvisvgm"; exit 1 ;;
esac

echo "== xvfb (off-screen rendering)"
command -v xvfb-run >/dev/null || echo "  optional but recommended: sudo apt install xvfb"

echo "== OK"
echo "Next:  bash make.sh 09 preview"
