#!/usr/bin/env bash
# Render real Blender PNG frames, encode H.264, create a 4x3 contact sheet.
# Created 2026-10-27 by Codex. Requires Blender 5.x, ffmpeg, Python 3.
# Usage: ./render.sh town --output-dir ./renders/golden --preset golden --frames 48
#        ./render.sh turntable --glb ./model.glb --output-dir ./renders/product
# Blender arguments are passed through. --fps defaults to 24 in both producers.
# Set BLENDER_BIN, FFMPEG_BIN, FFPROBE_BIN or PYTHON_BIN for discovery.
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
mode="${1:-}"
if [[ "$mode" == "--help" || -z "$mode" ]]; then
    sed -n '2,8p' "$0"
    exit 0
fi
shift
case "$mode" in
    town) producer="$script_dir/town_scene.py" ;;
    turntable) producer="$script_dir/turntable.py" ;;
    *) echo 'First argument must be town or turntable.' >&2; exit 2 ;;
esac
args=("$@")
output=''
for ((i=0; i<${#args[@]}; i++)); do
    case "${args[i]}" in
        --output-dir) output="${args[i+1]:-}" ;;
        --output-dir=*) output="${args[i]#--output-dir=}" ;;
    esac
done
if [[ -z "$output" ]]; then
    echo '--output-dir is required; use a fresh directory for every run.' >&2
    exit 2
fi
blender="${BLENDER_BIN:-}"
if [[ -z "$blender" ]]; then
    blender="$(command -v blender || true)"
fi
if [[ -z "$blender" && -x /Applications/Blender.app/Contents/MacOS/Blender ]]; then
    blender=/Applications/Blender.app/Contents/MacOS/Blender
fi
ffmpeg="${FFMPEG_BIN:-ffmpeg}"
ffprobe="${FFPROBE_BIN:-ffprobe}"
python="${PYTHON_BIN:-python3}"
if [[ -z "$blender" ]]; then
    echo 'Blender was not found. Set BLENDER_BIN.' >&2; exit 2
fi
command -v "$blender" >/dev/null
command -v "$ffmpeg" >/dev/null
command -v "$ffprobe" >/dev/null
command -v "$python" >/dev/null
output="$($python -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).expanduser().resolve())' "$output")"
for item in frames scene.blend timing.json portal.png render.mp4 contact-sheet.jpg blender.log; do
    if [[ -e "$output/$item" ]]; then
        echo 'Output already contains a delivery; choose a fresh --output-dir.' >&2; exit 2
    fi
done
mkdir -p -- "$output"
# Normalize the output argument without shell eval or string interpolation.
for ((i=0; i<${#args[@]}; i++)); do
    case "${args[i]}" in
        --output-dir) args[i+1]="$output" ;;
        --output-dir=*) args[i]="--output-dir=$output" ;;
    esac
done
"$blender" -b --factory-startup --python-exit-code 1 -P "$producer" -- "${args[@]}" 2>&1 | tee "$output/blender.log"
fps="$($python -c 'import json,sys; print(json.load(open(sys.argv[1]))["fps"])' "$output/timing.json")"
frames="$($python -c 'import json,sys; print(json.load(open(sys.argv[1]))["frames"])' "$output/timing.json")"
"$ffmpeg" -hide_banner -loglevel warning -n -framerate "$fps" -start_number 1 \
    -i "$output/frames/frame_%04d.png" -frames:v "$frames" \
    -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p10le,colorspace=ispace=bt709:iprimaries=bt709:itrc=srgb:irange=tv:all=bt709:range=tv:format=yuv420p' \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
    -movflags +faststart "$output/render.mp4"
# Decode the real movie and keep the measured color/timing contract with it.
"$ffprobe" -v error -count_frames -select_streams v:0 \
    -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,pix_fmt,color_space,color_transfer,color_primaries,color_range:format=duration \
    -of json "$output/render.mp4" > "$output/video-metadata.json"
"$python" - "$output" <<'PY'
import json
from pathlib import Path
import sys
root = Path(sys.argv[1])
expected = json.loads((root / 'timing.json').read_text())
actual = json.loads((root / 'video-metadata.json').read_text())
stream = actual['streams'][0]
for field, value in dict(codec_name='h264', pix_fmt='yuv420p', color_space='bt709',
                         color_transfer='bt709', color_primaries='bt709', color_range='tv',
                         width=(expected['resolution'][0] + 1) // 2 * 2,
                         height=(expected['resolution'][1] + 1) // 2 * 2,
                         nb_read_frames=str(expected['frames']),
                         avg_frame_rate=str(expected['fps']) + '/1').items():
    if stream.get(field) != value:
        raise ValueError('Encoded video contract mismatch: ' + field)
if abs(float(actual['format']['duration']) - expected['duration_seconds']) > 0.001:
    raise ValueError('Encoded video duration mismatch')
PY
FFMPEG_BIN="$ffmpeg" "$python" "$script_dir/contact_sheet.py" \
    --timing "$output/timing.json" --frames-dir "$output/frames" --output-dir "$output"
echo "Delivery: $output/render.mp4"
echo "Contact sheet: $output/contact-sheet.jpg"
