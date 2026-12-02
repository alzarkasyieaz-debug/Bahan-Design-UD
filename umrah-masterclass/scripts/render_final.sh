#!/usr/bin/env bash
# Render akhir 1080p secara berbahagian (boleh disambung jika satu bahagian gagal),
# audio dirender sekali, kemudian digabung + cover dibenamkan sebagai poster MP4.
set -uo pipefail
cd "$(dirname "$0")/.."
B=${REMOTION_BROWSER:-/opt/pw-browsers/chromium_headless_shell}
TOTAL=$(npx remotion compositions --browser-executable=$B 2>/dev/null | awk '/UmrahMasterclass/{print $4}')
CH=2000; mkdir -p out/chunks
COMMON="--concurrency=3 --offthreadvideo-cache-size-in-bytes=805306368 --browser-executable=$B"
i=0
for ((s=0; s<TOTAL; s+=CH)); do
  e=$((s+CH-1)); [ $e -ge $TOTAL ] && e=$((TOTAL-1))
  f=$(printf "out/chunks/part%02d.mp4" $i)
  if [ ! -s "$f.done" ]; then
    for try in 1 2 3; do
      echo "== bahagian $i ($s-$e) cubaan $try"
      npx remotion render UmrahMasterclass "$f" --frames=$s-$e --muted --codec=h264 --crf=20 --x264-preset=medium --pixel-format=yuv420p $COMMON && { echo ok > "$f.done"; break; }
    done
    [ -s "$f.done" ] || { echo "GAGAL bahagian $i"; exit 1; }
  fi
  i=$((i+1))
done
[ -s out/audio.wav ] || npx remotion render UmrahMasterclass out/audio.wav --codec=wav $COMMON || exit 1
for f in out/chunks/part*.mp4; do echo "file '$(basename "$f")'"; done > out/chunks/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/chunks/list.txt -c copy out/video_only.mp4
ffmpeg -v error -y -i out/video_only.mp4 -i out/audio.wav -i out/UMRAH_MASTERCLASS_THUMBNAIL.png \
  -map 0:v -map 1:a -map 2:v -c:v:0 copy -c:a aac -b:a 192k -c:v:1 png -disposition:v:1 attached_pic \
  -metadata title="Sharing Moment · Umrah Interaktif — Rukun & Wajib Umrah" -movflags +faststart -shortest \
  out/UMRAH_MASTERCLASS_FINAL_1080P.mp4 && echo SIAP
