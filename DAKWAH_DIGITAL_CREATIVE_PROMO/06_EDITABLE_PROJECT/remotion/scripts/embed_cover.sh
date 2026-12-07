#!/usr/bin/env bash
# Masukkan thumbnail sebagai gambar muka depan (cover art) dalam fail MP4, tanpa encode semula video/audio.
# Guna: bash scripts/embed_cover.sh <video.mp4> <thumbnail.jpg>
set -euo pipefail
V="$1"; T="$2"; TMP="${V%.mp4}.cover_tmp.mp4"
ffmpeg -v error -y -i "$V" -i "$T" -map 0:v:0 -map 0:a:0 -map 1:0 -c copy -c:v:1 mjpeg -disposition:v:1 attached_pic -movflags +faststart "$TMP"
mv "$TMP" "$V"
