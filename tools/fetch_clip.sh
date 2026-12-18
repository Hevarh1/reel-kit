#!/bin/sh
# Download a clip you have the right to use (your own upload, a licensed or permitted reference) with yt-dlp, as a plain mp4.
#   sh tools/fetch_clip.sh <url> [output_name_without_extension]
# Needs yt-dlp (brew install yt-dlp) and ffmpeg. Nothing else in the kit calls this: use it to pull a reference reel to study,
# or your own long video to cut shorts from. Respect the platform's terms and the owner's rights.
set -e
[ -n "$1" ] || { echo "usage: sh tools/fetch_clip.sh <url> [name]"; exit 1; }
command -v yt-dlp >/dev/null || { echo "yt-dlp is not installed (brew install yt-dlp)"; exit 1; }
OUT="${2:-clip}"
yt-dlp --no-playlist -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b" --merge-output-format mp4 -o "$OUT.%(ext)s" "$1"
echo "saved $OUT.mp4"; ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,duration -of default=nw=1 "$OUT.mp4"
