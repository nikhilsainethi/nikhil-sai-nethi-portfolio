#!/bin/bash
# Turn rendered frames into what the page loads.
#
#   ./build-film.sh forest            films and stills into public/journey/forest
#   ./build-film.sh first-signal      stills only, while that place has no film yet
#
# Render the frames first (see film.py).
set -e
cd "$(dirname "$0")"
work="${JOURNEY_WORK:-$PWD/.work}"
place=$1
quality=${2:-66}
out="../../../public/journey/$place"
python=$(ls /Applications/Blender.app/Contents/Resources/*/python/bin/python3.* | grep -v config | head -1)
export out quality

for shape in wide tall; do
  frames="$work/film/$place/$shape"
  "$python" steady.py "$frames"
  mkdir -p "$out/$shape" "$frames/sharp"
  # steadying softens the picture very slightly, so put that edge back
  ffmpeg -v error -y -framerate 24 -start_number 0 -i "$frames/steady/%03d.png" -vf "unsharp=3:3:0.45:3:3:0" -start_number 0 "$frames/sharp/%03d.png"
  if [ "$(ls "$frames/sharp" | wc -l)" -gt 1 ]; then
    export frames shape
    ls "$frames/sharp" | sed 's/.png//' | xargs -P 8 -I{} sh -c 'cwebp -quiet -q "$quality" -m 6 -sharp_yuv "$frames/sharp/{}.png" -o "$out/$shape/{}.webp"'
    rm "$out/$shape/000.webp"  # the first frame and the still are one file, downloaded once, and looked at longest
    cwebp -quiet -q 66 -m 6 -sharp_yuv "$frames/sharp/000.png" -o "$out/still-$shape.webp"
  else
    cwebp -quiet -q 80 -m 6 "$frames/sharp/000.png" -o "$out/still-$shape.webp"
    rmdir "$out/$shape"
  fi
done
if [ -s "$work/film/$place/wide.json" ] && [ "$(cat "$work/film/$place/wide.json")" != "{}" ]; then
  python3 - "$work/film/$place" "$out" <<'PY'
import json, sys
source, out = sys.argv[1:]
track = {shape: json.load(open(f"{source}/{shape}.json")) for shape in ("wide", "tall")}
json.dump(track, open(f"{out}/track.json", "w"), separators=(",", ":"))
PY
fi
du -sh "$out"/* | sed "s#$out/##"
