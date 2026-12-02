# Sharing Moment · Umrah Interaktif — Rukun & Wajib Umrah

Video pendidikan **landskap 1920×1080, 30 fps, H.264 + AAC** yang menggabungkan rakaman penceramah
(asal potret 4K) dengan kandungan slaid *Rukun & Wajib Umrah* (artifak kursus, slaid #12), dibina dengan
[Remotion](https://www.remotion.dev/). Projek ini juga **templat boleh guna semula** untuk episod seterusnya.

Prinsip: **SLAID = kandungan induk · AUDIO PENCERAMAH = garis masa induk · MOTION GRAFIK = penambahbaikan visual.**

## Struktur

```
src/
  data/episode.ts        Tajuk, penceramah, 7 perkara (disalin daripada slaid) — TUKAR untuk episod lain
  data/timeline.json     Smart Slide Mapping: segmen (masa sumber), susun atur A–F, babak, pencetus, bendera semakan
  data/edl.json          Edit Decision List (jump cut) — dijana
  data/subtitles.json    Cue sari kata (≤2 baris, kata kunci) — dijana
  Main.tsx               Enjin: susun atur berubah lancar, penceramah ikut EDL, HUD kemajuan, sari kata, audio
  scenes/                Bookends (pembukaan/penutup), Board, ItemDetail, MiqatInfo, Special (niat Arab, dalil, perbandingan), Thumbnail
  components/            Background (khatam, grid, partikel, light sweep), UI (kad kaca, HUD), Simulations (7 simulasi SVG), Overlays
scripts/
  prepare_media.sh       Proksi video & suara dipertingkat daripada rakaman asal
  transcribe.py          Whisper large-v3 (faster-whisper) dengan timestamp perkataan
  build_data.py          EDL + sari kata + TRANSCRIPT_WITH_TIMESTAMP.json
  export_deliverables.py SRT, SLIDE_CONTENT_MAPPING.json, MOTION_GRAPHIC_TIMELINE.json, VISUAL_STORYBOARD.html
  stills.mjs             Still untuk storyboard
  generate_audio.py      Ambien & SFX sintesis (bebas hak cipta)
```

## Susun atur

| Kod | Kegunaan |
|---|---|
| A | Penceramah penuh — potret di tengah, latar kabur daripada rakaman sama, kad kata kunci di sisi |
| B | Penceramah ~30% (bingkai kubah emas) + slaid 65% (papan 7 perkara, progressive reveal, panel fokus) |
| C | Slaid motion skrin penuh, suara penceramah sebagai voice-over |
| D | Picture-in-picture: simulasi + foto slaid, penceramah di sudut kanan |
| F | Doa & dalil: lafaz niat Arab (serlah ikut bacaan), terjemahan dalil |

## Aliran kerja

```bash
npm install
bash scripts/prepare_media.sh /path/IMG_4678.MOV
python3 scripts/transcribe.py data/audio16k.wav large-v3 data/whisper_raw.json
python3 scripts/build_data.py 352.43
python3 scripts/generate_audio.py
npm run studio                      # semak & sunting
npm run preview                     # MP4 preview 960×540
npm run render                      # MP4 akhir 1080p
npm run thumbnail
python3 scripts/export_deliverables.py
```

Dalam persekitaran tanpa internet, tetapkan `REMOTION_BROWSER=/path/ke/chrome-headless-shell` atau beri `--browser-executable`.

## Episod baharu

1. Tukar `src/data/episode.ts` (tajuk & item daripada slaid baharu) dan gambar dalam `public/img/`.
2. Jana transkrip, kemudian sunting `src/data/timeline.json` (segmen ikut ucapan sebenar, bukan selang masa tetap).
3. Tambah simulasi dalam `components/Simulations.tsx` jika topik baharu memerlukannya.
