#!/usr/bin/env bash
# Build one Qubit Ink episode:  voice -> render scenes -> join (+ subtitles)
#
#   bash make.sh 09                 # 480p preview (fast layout check)
#   bash make.sh 09 final           # 1080p
#   bash make.sh 09 4k              # 2160p
#   bash make.sh 09 audition        # voice samples; pick one with: echo en-GB-RyanNeural > voice.txt
#   bash make.sh 09 reel            # vertical 1080x1920 reel (episode.py REEL), captions burned in
#   bash make.sh 09 reel-preview    # same at 540x960, fast check
#   bash make.sh 09 thumb           # cover images (THUMBS in episode.py) -> build/thumbs/*.jpg
#   bash make.sh 09 4k V9_04_Toolbox   # re-render a single scene, then re-join
#
# Unattended:  nohup bash make.sh 09 4k > render.log 2>&1 &
set -eo pipefail
cd "$(dirname "$0")"

EP=$(ls -d episodes/"${1:?usage: bash make.sh <episode number or folder> [preview|final|4k|audition] [scene]}"* 2>/dev/null | head -1)
[[ -d "$EP" ]] || { echo "no episode folder matching episodes/$1*"; exit 1; }
MODE=${2:-preview}
ONLY=${3:-}
KIND=main

eval "$(conda shell.bash hook)"; conda activate qubitink
export QI_EPISODE="$PWD/$EP"
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"

case "$MODE" in
  audition) python -m qilib.tts "$EP" --audition; exit ;;
  preview)  RES="-l" ;;
  final)    RES="" ;;
  4k)       RES="--uhd" ;;
  reel)     RES="-r 1080x1920"; KIND=reel ;;
  reel-preview) RES="-r 540x960"; KIND=reel ;;
  thumb)    KIND=thumb ;;
  *) echo "mode must be preview | final | 4k | reel | reel-preview | thumb | audition"; exit 1 ;;
esac

# Render off-screen when there is no display (SSH, nohup); avoids X/Wayland GL errors.
RUN=(manimgl)
[[ -z "${DISPLAY:-}" || -n "${QI_HEADLESS:-}" ]] && RUN=(xvfb-run -a -s "-screen 0 1920x1080x24" manimgl)

if [[ "$KIND" == thumb ]]; then
  OUT="$EP/build/thumbs"; mkdir -p "$OUT"
  while read -r file scene res; do
    "${RUN[@]}" "$file" "$scene" -w -s -r "$res" --video_dir "$OUT" < /dev/null
    png=$(find "$OUT" -name "$scene*.png" -newer "$file" | head -1)
    ffmpeg -v error -y -i "$png" -q:v 2 "$OUT/$scene.jpg" && echo "-> $OUT/$scene.jpg ($res)"
  done < <(python -m qilib.episode "$EP" thumb)
  exit
fi

echo "== $EP  mode=$MODE  $(date +%H:%M)"
[[ -n "${QI_NO_TTS:-}" ]] && echo "(QI_NO_TTS set: silent render)" || python -m qilib.tts "$EP"
while read -r file scene; do
  [[ -n "$ONLY" && "$scene" != "$ONLY" ]] && continue
  echo "== $scene  $(date +%H:%M)"
  "${RUN[@]}" "$file" "$scene" -w $RES --video_dir "$EP/build" < /dev/null
done < <(python -m qilib.episode "$EP" "$KIND")
python -m qilib.assemble "$EP" "$KIND"
if [[ "$(python -m qilib.episode "$EP" music)" == 1 ]]; then
  NAME=$(basename "$EP"); [[ "$KIND" == reel ]] && NAME="${NAME}_reel"
  python -m qilib.music mix "$EP/build/final/$NAME.mp4"      # -> ..._music.mp4 (original kept)
fi
echo "== done $(date +%H:%M)"
