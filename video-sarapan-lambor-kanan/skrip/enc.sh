#!/bin/bash
# enc.sh v|h output
cd /tmp/claude-0/s/731392810342/scratchpad/build
for i in 0 1 2 3 4 5 6 7; do echo "file 'final/$1_$i.mp4'"; done > list_$1.txt
ffmpeg -v error -y -f concat -safe 0 -i list_$1.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -profile:v high -level 4.1 -crf 18 -maxrate 9500k -bufsize 19000k -g 60 -bf 2 -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart -metadata title="Santai Sarapan Bersama YB Ustaz Ismi" -metadata comment="Gerai Lambor Kanan, Parit" "final/tmp_$2" && mv "final/tmp_$2" "final/$2" && echo "SIAP $2"
