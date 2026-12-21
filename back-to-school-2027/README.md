# Back to School 2027 — Langkah Pertama Menuju Impian

Dokumentari sinematik 2:50 (1920×1080, 30 fps) untuk program Sumbangan Kembali Ke Sekolah 2027, Parlimen Parit.
Hasil akhir dan laporan ada di `output/` (lihat `output/Production_Report.md`).

## Keperluan

Python 3 (numpy, faster-whisper, pretty_midi), FFmpeg, FluidSynth + soundfont FluidR3_GM, Node 20+, Chromium.
Media sumber (7.9 GB) tidak di-commit: muat turun folder Drive dan tetapkan pembolehubah persekitaran `MEDIA_DIR` kepada folder tersebut.

## Langkah pipeline

```bash
npm install
```

```bash
python3 pipeline/timeline.py        # garis masa shot -> data/timeline_base.json
```

```bash
python3 pipeline/render_shots.py    # reframe, gred, slow-mo -> public/shots, public/photos
```

```bash
python3 pipeline/compose_music.py   # skor asal -> build/music.wav
```

```bash
python3 pipeline/build_audio.py     # campuran −14 LUFS -> build/mix.wav (salin ke public/audio/mix.wav)
```

```bash
python3 pipeline/graphics.py        # sari kata, grafik -> data/timeline.json + output/*.srt
```

```bash
python3 pipeline/export_timeline.py && python3 pipeline/analyze_media.py
```

```bash
REMOTION_BROWSER=/path/to/chrome-headless-shell npx remotion render src/index.ts BackToSchool2027 build/remotion_render.mp4
```

```bash
ffmpeg -i build/remotion_render.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -tune film -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart build/Back_To_School_2027_Final_master.mp4
```

Versi potret: `PORTRAIT=1 python3 pipeline/render_shots.py` (ke public/shots_v, public/photos_v), kemudian render komposisi `BackToSchool2027Portrait` dan gabungkan dengan `build/mix.wav`.

Fail `output/Back_To_School_2027_Final.mp4` ialah enkod 2-pass ~4.2 Mbps daripada master (supaya < 100 MB untuk GitHub).
