#!/bin/bash
# Sambung bahagian video (urutan masa) tanpa kod semula, kemudian tambah audio.
# Guna: sambung.sh <audio.wav> <keluar.mp4> <bahagian.mp4>...
set -e
AU=$1; OUT=$2; shift 2
SINI=$(cd "$(dirname "$0")" && pwd)
JUDUL=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["judul_fail"])' "$SINI/kandungan.json")
TEMPOH=$(python3 -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import kamera; print(kamera.DUR)' "$SINI/blender")
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
for f in "$@"; do echo "file '$(realpath "$f")'"; done > "$D/senarai.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$D/senarai.txt" -i "$AU" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -t "$TEMPOH" -movflags +faststart \
  -metadata title="$JUDUL" -metadata:s:a:0 language=msa "$OUT"
