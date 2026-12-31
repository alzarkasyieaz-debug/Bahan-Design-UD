#!/usr/bin/env bash
# Gabung 10 klip karya menjadi satu video "dinding" (1800x1640, 30 s) supaya panel 3D hanya perlu membaca satu fail.
set -euo pipefail
cd "$(dirname "$0")/.."
masuk=(); for c in caption empat-a empat-b empat-c gugup tenang terapung-siang terapung-senja terapung-malam jawi; do masuk+=(-stream_loop -1 -i "public/video/$c.mp4"); done
t=""; for i in 0 1 2 3 4 5; do t+="[$i:v]fps=30,scale=360:640,setsar=1[a$i];"; done
for i in 6 7 8; do t+="[$i:v]fps=30,crop=540:960,scale=360:640,setsar=1[a$i];"; done
t+="[9:v]fps=30,scale=640:360,pad=1800:360:0:0,setsar=1[j];color=black:s=360x640:r=30[k];[a0][a1][a2][a3][a4]hstack=5[r0];[a5][a6][a7][a8][k]hstack=5[r1];[r0][r1][j]vstack=3"
ffmpeg -v error -y "${masuk[@]}" -filter_complex "$t" -frames:v 900 -c:v libx264 -crf 20 -preset veryfast -g 15 -pix_fmt yuv420p \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 public/studio/dinding.mp4
