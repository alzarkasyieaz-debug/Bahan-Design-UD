# Parlimen Parit — Rekod Khidmat & Suara di Dewan Rakyat 2022–2026

Dokumentari motion grafik **175 s · 1920×1080 · 30 fps (5,250 frame) · MP4 H.264 + AAC · Bahasa Malaysia**, dibina dengan [Remotion](https://www.remotion.dev/) (React + TypeScript).
YB Ustaz Muhammad Ismi bin Mat Taib, Ahli Parlimen P069 Parit, Perak.

Gaya: dokumentari sinematik premium × korporat Islamik futuristik. Warna `#052E24` `#047857` `#D4AF37` `#F8FAFC` `#101820`. Fon: **Cinzel** (tajuk), **Montserrat** (headline), **Inter** (teks & angka).

## Babak

| # | Masa | Babak | Animasi utama |
|---|---|---|---|
| 01 | 00:00–00:10 | Pembukaan | Landskap parallax (sawah, Sungai Perak, kampung) → peta sempadan rasmi Malaysia → Perak → P069 Parit, jejak cahaya emas, pin lokasi, potret rasmi, tajuk Cinzel |
| 02 | 00:10–00:25 | Rekod Dewan Rakyat | Bangunan Parlimen isometrik 3D, kad kaca, pembilang 21 & 11, garis masa 2022→2026 |
| 03 | 00:25–00:43 | Pertanian & pesawah | Sawah isometrik + jentera + saliran, resit pembelian padi, donut 28/72, 6 kad isu |
| 04 | 00:43–00:56 | Banjir & infrastruktur | Zum peta P069 dengan 7 titik bercahaya, air banjir naik, pembilang 195 |
| 05 | 00:56–01:08 | Orang Asli | Kampung isometrik: jalan diturap, paip air mengalir, lampu jalan menyala |
| 06 | 01:08–01:20 | Kesihatan | Hospital 3D naik, ambulans bergerak, ikon doktor/warga emas/OKU, 2 panel |
| 07 | 01:20–01:32 | Nelayan darat | Sungai & perahu, bar chart RM250→RM350, 80→150, sepanduk “BUKAN KELULUSAN” |
| 08 | 01:32–01:42 | Perumahan | Pelan digital → rumah 3D, “40%”, kad SJKP/sewa-milik |
| 09 | 01:42–01:52 | Masjid Al-Ghufraniah | Blueprint → ilustrasi konsep, progress bar dana ≈29% |
| 10 | 01:52–02:08 | Belia & TVET | Latar litar + ikon teknologi mengorbit, 4 KPI, bar chart 2023–2025 |
| 11 | 02:08–02:18 | Isu nasional | Dinding berita digital 3D (kad topik Hansard), dokumen Hansard |
| 12 | 02:18–02:38 | Program kemasyarakatan | Galeri foto terapung parallax, statistik 120/40/100 |
| 13 | 02:38–02:48 | Dashboard PARIT 360 | 8 modul holografik + penjejak status 5 peringkat |
| 14 | 02:48–02:55 | Penutup | Zum perlahan, partikel emas, tipografi, fade out |

## Struktur projek

```
video-parlimen-parit/
├─ src/
│  ├─ Root.tsx               Komposisi "ParitRekodKhidmat" + pemuatan fon tempatan
│  ├─ Video.tsx              Garis masa 14 babak, peralihan, lapisan audio & ducking muzik
│  ├─ theme.ts               Warna, fon, pembantu
│  ├─ components/            Komponen boleh guna semula
│  │   IntroSequence · AnimatedMap · ParliamentaryTimeline · AnimatedCounter · DonutChart
│  │   BarChart · ProgressBar · InfographicCard · HansardDocument · NewsWall · PhotoGallery
│  │   StatusTracker · LowerThird · Subtitle · ClosingSequence
│  │   core.tsx (latar, corak Islamik, partikel, jejak cahaya, kaca, tag, slot media, kamera)
│  │   Illustrations.tsx (ilustrasi isometrik SVG)   Icons.tsx (set ikon)
│  ├─ scenes/                Scene02–Scene13 + Shell
│  ├─ player/PreviewPlayer.tsx  Pemain @remotion/player untuk dibenam dalam web
│  └─ data/
│      stats.ts             SEMUA angka, label, status & sumber  ← sunting di sini
│      narration.json       Masa babak + teks suara latar + sumber
│      vo-timing.json       (dijana) pemasaan perkataan VO
│      subtitles.json       (dijana) kiu sari kata
│      assets.json          (dijana) aset sebenar yang ditemui
│      geo.json             (dijana) sempadan DOSM yang telah diunjurkan
├─ public/
│  ├─ fonts/  audio/music.wav  audio/vo/  audio/sfx/
│  ├─ img/foto/  img/infografik/  img/media/  video/
├─ scripts/  generate_vo.py · generate_audio.py · build-srt.mjs · scan-assets.mjs · build-geo.mjs
├─ out/      parlimen-parit-rekod-khidmat.srt · *.mp4
├─ SKRIP-SUARA-LATAR.md · SUMBER-DATA.md
```

## Pemasangan

```bash
cd video-parlimen-parit
npm install
python3 -m pip install numpy scipy edge-tts     # hanya jika mahu jana semula audio/VO
```

## Pratonton (Remotion Studio)

```bash
npm run studio        # http://localhost:3000
```

## Eksport MP4

```bash
npm run render        # -> out/parlimen-parit-rekod-khidmat-2022-2026.mp4 (1080p, H.264, CRF 18, AAC)
# Pratonton pantas 540p:
npx remotion render ParitRekodKhidmat out/pratonton-540p.mp4 --scale=0.5 --codec=h264 --crf=23
```

Jika Chrome Headless Shell tidak dapat dimuat turun (rangkaian terhad), tetapkan pelayar sedia ada:
`REMOTION_BROWSER=/laluan/ke/chrome-headless-shell npm run render`.

## Aset — gantikan placeholder

Letak fail dengan nama berikut, kemudian jalankan `npm run assets` (dijalankan automatik oleh `studio` & `render`):

| Fail | Kegunaan |
|---|---|
| `public/img/foto/yb-rasmi.jpg` | Gambar rasmi YB (Babak 1 & 14) — dipaparkan tanpa sebarang pengubahsuaian wajah |
| `public/img/foto/program-01.jpg` … `program-13.jpg` | Foto dokumentasi program (Babak 12), ikut susunan dalam `S12.programs` |
| `public/img/media/keratan-01.jpg` … `keratan-10.jpg` | Keratan media **sebenar** yang disahkan (Babak 11), ikut susunan `S11.issues` |
| `public/img/infografik/siri-1.png` … `siri-8.png` | 8 infografik rujukan (simpanan) |
| `public/video/udara-parit.mp4` | Rakaman udara Parit (Babak 1 & 14) |
| `public/video/parlimen-ucapan.mp4` | Rakaman sebenar ucapan di Dewan Rakyat (Babak 2) |

Media sebenar ditag **RAKAMAN DOKUMENTASI**; visual janaan ditag **ILUSTRASI GRAFIK**; slot kosong ditag **PLACEHOLDER**.

## Suara latar & sari kata

```bash
npm run vo            # jana semula VO (edge-tts, ms-MY-OsmanNeural) + pemasaan perkataan
npm run srt           # jana src/data/subtitles.json + out/parlimen-parit-rekod-khidmat.srt
```

Rakaman narator manusia: letak `public/audio/vo/scene-01.mp3` … `scene-14.mp3`, kemudian
`npm run vo -- --timing-only && npm run srt`. Pastikan setiap klip muat dalam slot babaknya (skrip memaparkan amaran).

## Muzik

`public/audio/music.wav` disintesis oleh `scripts/generate_audio.py` (bebas royalti). Untuk menggunakan trek berlesen,
gantikan fail itu (175 s). Muzik dikecilkan secara automatik (ducking) semasa suara latar.

## Sempadan peta

`src/data/geo.json` dijana daripada GeoJSON rasmi DOSM / data.gov.my (repo `dosm-malaysia/aksara-front`):

```bash
node scripts/build-geo.mjs /laluan/ke/aksara-front/packages/datagovmy-ui/src/lib/geojson
```

## Ketepatan data

Lihat `SUMBER-DATA.md`. Semua statistik disertakan sumber, tarikh dan konteks dalam video; cadangan, jawapan kementerian
dan pelaksanaan dibezakan dengan lencana status. **Semak semula setiap angka dengan Hansard asal sebelum diterbitkan.**
