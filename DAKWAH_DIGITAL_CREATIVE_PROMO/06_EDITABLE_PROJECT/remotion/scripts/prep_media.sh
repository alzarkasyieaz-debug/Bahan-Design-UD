#!/usr/bin/env bash
# Potong petikan showcase (TANPA audio) daripada video sumber Google Drive.
# Guna: bash scripts/prep_media.sh /path/ke/folder_sumber
# Folder sumber mesti mengandungi: kuliah27.mp4 kuliah36.mp4 umrah.mp4
#   kuliah27 = KULIAH_27_BERHALA_SUWA_DIRUNTUH_PENJAGANYA_MASUK_ISLAM.mp4
#   kuliah36 = KULIAH_36_ZIARAH_MALAIKAT_DOAKAN_SEPANJANG_JALAN.mp4
#   umrah    = UMRAH_MASTERCLASS_FINAL_1080P.mp4
set -euo pipefail
SRC="${1:?folder sumber diperlukan}"
C="$(dirname "$0")/../public/clips"; mkdir -p "$C"
cut(){ ffmpeg -v error -y -ss "$2" -i "$SRC/$1.mp4" -t "$3" -an -vf "$4" -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -r 30 -movflags +faststart "$C/$5.mp4"; }
cut kuliah36 60.3 4.9 "scale=1080:1920" sc01_subtitle_kuliah36
cut umrah 4.5 4.7 "scale=1920:1080" sc02_cinematic_umrah
cut umrah 17.8 4.7 "scale=1920:1080" sc03_typography_umrah
cut umrah 203.8 5.2 "scale=1920:1080" sc04_edu_umrah_saie
cut kuliah27 87.4 5.0 "scale=1080:1920" sc05_highlight_kuliah27
cut kuliah36 1.0 4.5 "scale=1080:1920" sc06_branding_kuliah36
cut kuliah27 98.0 4.5 "scale=1080:1920" sc06_branding_kuliah27
cut kuliah27 0.2 5 "scale=1080:1920" hook_kuliah27
cut kuliah36 30 5 "scale=1080:1920" hook_kuliah36
cut umrah 40 6 "scale=1920:1080" hook_umrah
ffmpeg -v error -y -ss 64.5 -i "$SRC/kuliah36.mp4" -frames:v 1 -q:v 3 "$C/../img/thumb-kuliah36.jpg"
ffmpeg -v error -y -ss 90.6 -i "$SRC/kuliah27.mp4" -frames:v 1 -q:v 3 "$C/../img/thumb-kuliah27.jpg"
echo "Klip siap dalam $C"
