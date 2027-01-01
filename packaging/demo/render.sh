#!/usr/bin/env bash
# Render the screencast from its sources (REQ-T11-09, D64). Run as: bash packaging/demo/render.sh [--update]
# It writes the text record, the two cuts and the poster into ${HSCAFFOLD_DEMO_RENDER:-build/demo}, and fails when the
# record differs from the committed one. With --update, it copies the GIF and the record into assets/demo/.
# It needs uv, Playwright's chromium, and vhs, ttyd, ffmpeg, ffprobe and the storyboard's font, at the versions
# .github/workflows/demo.yml pins. It is bash, so that no Python of packaging/ starts a process (REQ-T01-10).
set -euo pipefail

update=false
case "${1-}" in
    "") ;;
    --update) update=true ;;
    *)
        echo "Usage: bash packaging/demo/render.sh [--update]" >&2
        exit 2
        ;;
esac

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
cd "$root"
for tool in uv vhs ttyd ffmpeg ffprobe; do
    if ! command -v "$tool" > /dev/null; then
        echo "The render needs $tool on the PATH." >&2
        exit 1
    fi
done

mkdir -p "${HSCAFFOLD_DEMO_RENDER:-build/demo}"
folder=$(cd "${HSCAFFOLD_DEMO_RENDER:-build/demo}" && pwd)
export HSCAFFOLD_DEMO_RENDER="$folder"
sources="$root/packaging/demo"
record="$folder/hscaffold-demo.txt"
committed="$root/assets/demo/hscaffold-demo.txt"
main="$folder/hscaffold-demo.mp4"
short="$folder/hscaffold-demo.gif"

# sample.env holds the caller's variables, so neither it nor the sample outlives the run (TKT-27).
clean() {
    rm -rf "$folder/sample" "$folder/sample.env" "$folder/tool"
}
trap clean EXIT
clean
rm -rf "$folder/card"
rm -f "$record" "$main" "$short" "$folder/poster.png" "$folder/terminal.mp4"

# 1. The text record, the sample project and its environment.
if ! uv run pytest tests/layout/documentation/demo/record -n 0; then
    # With --update, a record that was written and differs is the one failure to go past.
    if [[ "$update" != true || ! -s "$record" ]] || cmp -s "$record" "$committed"; then
        exit 1
    fi
fi
if [[ ! -s "$record" || ! -s "$folder/sample.env" ]]; then
    echo "The record test wrote no record: it was skipped, so nothing can be rendered." >&2
    exit 1
fi

# The storyboard's values: the style, the short cut, one line per scene, then the captions' libass style.
values=$(uv run python -c '
from pathlib import Path

from tests.layout.documentation.demo.storyboard.storyboard import Storyboard

board = Storyboard.read(Path("packaging/demo/storyboard.yaml"))
style = board.style


def colour(value):
    return "&H00" + (value[5:7] + value[3:5] + value[1:3]).upper()


# libass reads the sizes of a WebVTT track on a canvas 288 pixels high.
size = round(style.font_size_px * 288 / style.height_px, 2)
box = colour(style.caption_background)
print(style.width_px, style.height_px, style.frame_rate)
print(board.short_start_s, board.short_end_s - board.short_start_s)
for scene in board.scenes:
    print(scene.kind, scene.duration_s, Path(scene.card or "none").stem)
print(
    f"style FontName={style.font},FontSize={size},PrimaryColour={colour(style.caption_foreground)},"
    f"OutlineColour={box},BackColour={box},BorderStyle=3,Outline=2,Shadow=0,Alignment=2"
)
')
mapfile -t lines <<< "$values"
read -r width height rate <<< "${lines[0]}"
read -r short_start short_duration <<< "${lines[1]}"
caption_style="${lines[-1]#style }"
scenes=("${lines[@]:2:${#lines[@]}-3}")

# 2. The title cards, the first of which is the poster.
mkdir -p "$folder/card"
poster=""
for scene in "${scenes[@]}"; do
    read -r kind _ name <<< "$scene"
    [[ "$kind" == card ]] || continue
    uv run playwright screenshot --viewport-size "$width, $height" \
        "file://$sources/card/$name.svg" "$folder/card/$name.png"
    if [[ -z "$poster" ]]; then
        poster="$folder/card/$name.png"
        cp "$poster" "$folder/poster.png"
    fi
done

# 3. The terminal, in a new sample: the record ran every command in the first one.
rm -rf "$folder/sample"
uv run python -c '
import sys
from pathlib import Path

from tests.layout.documentation.manual.sandbox.sandbox import ManualSandbox

ManualSandbox(Path(sys.argv[1])).create()
' "$folder/sample"
# The sample's PATH holds no tool of the render: vhs, ttyd and ffmpeg are linked alone into a folder added to it.
mkdir -p "$folder/tool"
for tool in vhs ttyd ffmpeg ffprobe; do
    ln -s "$(command -v "$tool")" "$folder/tool/$tool"
done
env -i "$BASH" -c '
    . "$1/sample.env"
    # Chrome refuses a socket path over 107 characters, which a deep TMPDIR gives.
    unset TMPDIR
    export PATH="$PATH:$1/tool"
    cd "$1/sample/demo-project"
    exec "$1/tool/vhs" "$2" --output "$1/terminal.mp4"
' render "$folder" "$sources/hscaffold-demo.tape"
[[ -s "$folder/terminal.mp4" ]]

# 4. The main cut: each card for its duration, each run of terminal scenes cut from the recording, then the captions.
inputs=()
filters=""
joined=""
count=0
offset=0
block=0
add_terminal() {
    inputs+=(-i "$folder/terminal.mp4")
    # The last frame is held when the recording is a little shorter than the storyboard.
    filters+="[$count:v]fps=$rate,scale=$width:$height,setsar=1,tpad=stop_mode=clone:stop_duration=$block,"
    filters+="trim=start=$offset:duration=$block,setpts=PTS-STARTPTS,format=yuv420p[v$count];"
    joined+="[v$count]"
    count=$((count + 1))
    offset=$(awk -v a="$offset" -v b="$block" 'BEGIN { print a + b }')
    block=0
}
for scene in "${scenes[@]}"; do
    read -r kind duration name <<< "$scene"
    if [[ "$kind" == terminal ]]; then
        block=$(awk -v a="$block" -v b="$duration" 'BEGIN { print a + b }')
        continue
    fi
    [[ "$block" == 0 ]] || add_terminal
    inputs+=(-loop 1 -framerate "$rate" -t "$duration" -i "$folder/card/$name.png")
    filters+="[$count:v]scale=$width:$height,setsar=1,format=yuv420p[v$count];"
    joined+="[v$count]"
    count=$((count + 1))
done
[[ "$block" == 0 ]] || add_terminal
# The captions' path is relative to the root, so that the filter needs no escaping.
filters+="${joined}concat=n=$count:v=1:a=0[joined];"
filters+="[joined]subtitles=filename=packaging/demo/hscaffold-demo.vtt:force_style='$caption_style'[out]"
ffmpeg -v error -y "${inputs[@]}" -filter_complex "$filters" -map "[out]" \
    -c:v libx264 -pix_fmt yuv420p -r "$rate" -movflags +faststart -an "$main"

# 5. The short cut, at 10 frames a second to keep the GIF light.
ffmpeg -v error -y -ss "$short_start" -t "$short_duration" -i "$main" -filter_complex \
    "fps=10,scale='min(1200,iw)':-2:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
    -loop 0 "$short"

# 6. The probe of the two cuts. Only the render's tests: the other ones of the folder read the committed GIF, which the
# first --update has yet to write.
uv run pytest tests/layout/documentation/demo/probe/test_render.py -n 0

# 7. The two committed files.
if [[ "$update" == true ]]; then
    mkdir -p "$root/assets/demo"
    cp "$short" "$record" "$root/assets/demo/"
fi
