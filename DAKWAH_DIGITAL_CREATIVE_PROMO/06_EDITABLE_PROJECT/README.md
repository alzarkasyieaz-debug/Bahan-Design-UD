# Projek Boleh Sunting — Remotion (React)

Folder `remotion/` mengandungi kod sumber penuh video. Semua masa, babak, cue VO, showcase dan SFX dikawal dari
**`remotion/src/data/timeline.json`** (satu sumber kebenaran).

```
remotion/
  src/data/timeline.json      Babak, cue VO, senarai showcase, cue SFX
  src/data/vo-lines.json      Skrip VO (frasa + jeda + tempo/nada)
  src/data/vo-timing.json     Pemasaan perkataan VO (dijana)
  src/data/subtitles.json     Kad subtitle (dijana)
  src/Video.tsx               Komposisi utama + audio ducking
  src/Thumbnail.tsx           Thumbnail 9:16
  src/components/             core (warna, teks 3D, latar), Devices (telefon/skrin/klip), Icons, Subtitles
  src/scenes/S1…S8            Satu fail setiap babak
  scripts/generate_vo.py      Jana VO natural (edge-tts + rantaian studio FFmpeg)
  scripts/make_subtitles.py   Jana subtitles.json + SRT
  scripts/generate_audio.py   Jana muzik & SFX asli
  scripts/prep_media.sh       Potong klip showcase daripada video sumber Google Drive
  scripts/preview-stills.mjs  Pratonton bingkai pegun
  public/clips/               Petikan video sumber (tanpa audio)
```

## Render
```bash
cd remotion
npm install
pip install edge-tts numpy scipy        # hanya jika mahu jana semula VO/audio
npm run vo && python3 scripts/make_subtitles.py   # (pilihan) jana semula VO + subtitle
npm run audio                                      # (pilihan) jana semula muzik & SFX
npm run studio                                     # pratonton & sunting di pelayar
npm run render        # -> out/DAKWAH_DIGITAL_CREATIVE_PROMO_120s.mp4 (dengan VO + subtitle)
npm run render:novo   # -> out/..._TANPA_VO.mp4 (tanpa VO & subtitle VO; muzik + SFX + teks skrin)
npm run thumbnail     # -> out/THUMBNAIL_1080x1920.png
```
Tanpa internet untuk memuat turun Chrome Headless: tambah `--browser-executable=/path/ke/chrome-headless-shell`.

## Suntingan biasa
- **Tukar harga/teks pakej:** `src/scenes/S7Pricing.tsx` (tatasusunan `PKG`).
- **Tambah WhatsApp/laman web/QR:** `src/scenes/S8Closing.tsx` → `EndCard`.
- **Tukar klip showcase:** letak MP4 dalam `public/clips/`, kemas kini `showcase` dalam `timeline.json`.
- **Suara manusia:** gantikan `public/audio/vo/<id>.wav`, kemas kini `vo-timing.json` (atau biarkan; subtitle mengikut pemasaan lama), jalankan `make_subtitles.py`.
