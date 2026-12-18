#!/bin/sh
set -eu
cd "$(dirname "$0")"
ffmpeg -y -v error -i output/picture.mp4 -i audio/mix.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy \
  -bsf:v 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0' \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -af 'loudnorm=I=-14:TP=-3:LRA=7:measured_I=-24.10:measured_TP=-4.09:measured_LRA=6.90:measured_thresh=-34.20:offset=-0.36:linear=false' \
  -ar 48000 -ac 2 -c:a aac -b:a 192k -t 21.6 -movflags +faststart \
  -metadata title='Reel Kit — Your footage. Your ideas. Your edit.' \
  -metadata comment="Music: 'Resonance' by Scott Buckley, CC BY 4.0. https://www.scottbuckley.com.au/library/resonance/ — excerpt, fades, mix and normalization." \
  output/reel-kit-promo.mp4
