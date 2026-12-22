#!/bin/bash
# Frames (15 fps, 540x960) -> smooth 30 fps 1080x1920 MP4 with the mixed audio. Hard cut at 60.04 s.
# usage: assemble_oil.sh FRAMES_DIR MIX.wav OUT.mp4
set -e
F=$1; A=$2; O=$3
ffmpeg -y -v error -framerate 15 -i "$F/%04d.png" -i "$A" \
  -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff:scd_threshold=8,scale=1080:1920:flags=lanczos,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -t 60.04 -movflags +faststart "$O"
echo done "$O"
