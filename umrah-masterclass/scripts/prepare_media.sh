#!/usr/bin/env bash
# Sediakan media penceramah daripada rakaman asal (potret 4K, 2160×3840 selepas putaran).
# Guna: bash scripts/prepare_media.sh /path/IMG_4678.MOV
set -euo pipefail
SRC="$1"; OUT="$(dirname "$0")/../public/video"; mkdir -p "$OUT"
# 1) proksi potret 1080×1920 untuk panel penceramah (tiada ubahan wajah)
ffmpeg -y -i "$SRC" -map 0:v:0 -an -vf "scale=1080:1920,fps=30" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -movflags +faststart "$OUT/speaker_port.mp4"
# 2) suara dipertingkat: high-pass, pengurangan hingar, kompresi ringan, loudness -16 LUFS / -1.5 dBTP
ffmpeg -y -i "$SRC" -vn -af "highpass=f=80,lowpass=f=14000,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -ac 2 "$OUT/speaker_voice.wav"
# 3) audio 16 kHz untuk Whisper
ffmpeg -y -i "$SRC" -vn -ac 1 -ar 16000 "$OUT/../../data/audio16k.wav"
