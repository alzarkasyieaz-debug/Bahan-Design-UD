#!/bin/bash
# Sambung bahagian video (urutan masa) tanpa kod semula, kemudian tambah audio.
# Guna: sambung.sh <audio.wav> <keluar.mp4> <bahagian.mp4>...
set -e
AU=$1; OUT=$2; shift 2
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
for f in "$@"; do echo "file '$(realpath "$f")'"; done > "$D/senarai.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$D/senarai.txt" -i "$AU" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -t 120 -movflags +faststart \
  -metadata title="Badar al-Kubra: Jabal Malaikat, Medan Badar dan Madinah (ilustrasi 3D)" -metadata:s:a:0 language=msa "$OUT"
