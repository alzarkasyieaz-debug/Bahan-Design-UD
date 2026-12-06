#!/usr/bin/env bash
# Hasilkan MP4 penghantaran: yuv420p (julat TV standard), H.264 High, AAC 48 kHz 192k,
# kenyaringan -15 LUFS / -1.5 dBTP (selamat selepas AAC) (dua laluan loudnorm), faststart.
# Guna: bash scripts/finalize.sh input.mp4 output.mp4
set -euo pipefail
IN="$1"; OUT="$2"
M=$(ffmpeg -hide_banner -nostats -i "$IN" -af loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=I=-15:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
ffmpeg -v error -y -i "$IN" -vf "scale=in_range=full:out_range=tv,format=yuv420p" -color_range tv \
  -c:v libx264 -profile:v high -preset slow -crf 17 -r 30 -af "$AF" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$OUT"
