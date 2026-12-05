#!/bin/bash
# Run inside scripts/ after base.py has produced base_9x16.mp4 and music.py produced music.wav
set -e
SRC=../src
# 1) 16:9 base: portrait panel left, blurred fill, text column on right
ffmpeg -v error -y -i base_9x16.mp4 -filter_complex "[0]split[a][b];[a]scale=1920:-2,crop=1920:1080,gblur=sigma=40,eq=brightness=-0.08:saturation=0.8[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=240:0" -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p base_16x9.mp4
# 2) audio: music + natural sound (IMG_5087) + dialogue (IMG_5145), -14 LUFS
ffmpeg -v error -y -i music.wav -ss 6.6 -t 9.6 -i $SRC/IMG_5087.MOV -ss 0 -t 15.7 -i $SRC/IMG_5145.MOV -filter_complex "
[1:a]highpass=f=90,afftdn=nf=-25,volume=0.45,afade=t=in:d=0.5,afade=t=out:st=9.0:d=0.6,aresample=48000,pan=stereo|c0=c0|c1=c0,adelay=32400|32400[a1];
[2:a]highpass=f=90,lowpass=f=9000,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,volume=1.6,afade=t=in:d=0.3,afade=t=out:st=15.2:d=0.5,aresample=48000,pan=stereo|c0=c0|c1=c0,adelay=49800|49800[a2];
[0:a][a1][a2]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]" -map "[out]" -c:a pcm_s16le mix.wav
python3 cover.py portrait cover_portrait.jpg; python3 cover.py landscape cover_landscape.jpg; python3 cover.py feed cover_feed.jpg
# 3) typography passes (parallel)
python3 overlay.py portrait base_9x16.mp4 v_9x16.mp4 > ov_p.log 2>&1 &
python3 overlay.py landscape base_16x9.mp4 v_16x9.mp4 > ov_l.log 2>&1 &
wait
# 4) mux: cover frame opens the video (0.8 s hold + 0.4 s dissolve), audio shifted to match; cover also embedded as MP4 cover art
for f in 9x16 16x9; do
  if [ $f = 9x16 ]; then C=cover_portrait.jpg; else C=cover_landscape.jpg; fi
  ffmpeg -v error -y -loop 1 -framerate 30 -t 1.2 -i $C -i v_$f.mp4 -i mix.wav -i $C -filter_complex \
   "[0:v]fps=30,format=yuv420p,setsar=1,settb=1/30[c];[1:v]fps=30,format=yuv420p,setsar=1,settb=1/30[v];[c][v]xfade=transition=fade:duration=0.4:offset=0.8[vv];[2:a]adelay=800|800[aa]" \
   -map "[vv]" -map "[aa]" -map 3:v -c:v:0 libx264 -preset:v:0 slow -crf:v:0 19 -maxrate:v:0 5M -bufsize:v:0 10M -profile:v:0 high -pix_fmt:v:0 yuv420p \
   -c:v:1 mjpeg -disposition:v:1 attached_pic -c:a aac -b:a 192k -ar 48000 -movflags +faststart KhatanBeramai_YBUstazIsmi_$f.mp4
done
echo FINISHED
