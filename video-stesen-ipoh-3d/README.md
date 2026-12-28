# Pembinaan Stesen Keretapi Ipoh (animasi 3D)

Video 3D **30 saat, 1920×1080 (16:9), 24 fps, H.264 + AAC**: dari tapak kosong pada 1914 hingga stesen siap pada 1917.

| Fail | Kandungan |
|---|---|
| `out/stesen-keretapi-ipoh-30s-suara.mp4` | Dengan suara latar Bahasa Melayu |
| `out/stesen-keretapi-ipoh-30s.mp4` | Muzik dan bunyi sahaja |

Gambar kedua-dua fail sama; hanya trek audio berbeza.

Semua bentuk dimodelkan dan dianimasikan dengan kod Python dalam [Blender](https://www.blender.org/) (Cycles). Tiada rakaman, gambar stok atau video AI digunakan.

| Syot | Masa | Teks skrin | Apa yang berlaku |
|---|---|---|---|
| 1 | 00–05 | IPOH, PERAK · 1914 | Fajar. Pelan ditanda dengan kapur, kereta api wap melintas, bahan sampai, asas dituang |
| 2 | 05–10 | 01 Asas & arked | Dinding bata dan gerbang naik, kren kayu mengangkat bahan |
| 3 | 10–15 | 02 Beranda & hotel | Tingkat atas, pedimen dan kekuda bumbung, perancah di keliling |
| 4 | 15–20 | 03 Kubah utama | Gendang lapan segi, cucur, rusuk kayu, cengkerang bata, kemudian kubah siap |
| 5 | 20–25 | 04 Kemasan putih | Sapuan putih bergerak dari tengah ke tepi, perancah dibuka, taman ditanam |
| 6 | 25–30 | STESEN KERETAPI IPOH | Senja. Lampu menyala satu demi satu mengikut nota muzik |

## Suara latar

| Syot | Mula | Narasi |
|---|---|---|
| 1 | 0.4 s | Ipoh, 1914. / 3.37 s: Stesen baharu mula dibina. |
| 2 | 5.6 s | Bata demi bata, gerbang demi gerbang, dindingnya kian meninggi. |
| 3 | 10.75 s | Di tingkat atasnya, sebuah hotel menanti para pengembara. |
| 4 | 15.6 s | Kemudian kubah utama, mahkota bangunan ini. |
| 5 | 21.2 s | Serba putih, ia digelar Taj Mahal Ipoh. |
| 6 | 25.15 s | Siap pada 1917. / 27.80 s: Stesen Keretapi Ipoh. |

Suara: AI, `ms-MY-OsmanNeural` (Microsoft), direkod melalui alat tidak rasmi [edge-tts](https://github.com/rany2/edge-tts).

**Adunan:** suara dikekalkan kering seperti rakaman asal, tanpa gema tambahan: hanya pelarasan nada ringan dan mampatan lembut 1.5:1. Muzik dan bunyi suasana berada 10–14 LU di bawah suara dan bergerak perlahan antara ayat; angin, burung, tukul dan bata kekal di bawah suara sepanjang babak supaya narasi sebati dengan gambar. Kelantangan akhir −15 LUFS. Audio ini diadun semula pada 28 Disember 2026; gambar tidak diubah.

**Lesen suara: semak sebelum guna komersial.** Tiada dokumen Microsoft yang jelas membenarkan suara baca-kuat Edge untuk kegunaan komersial
([perbincangan Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/2088770/are-opensource-edge-tts-free-for-commercial-use)).
Untuk iklan atau video berbayar, ganti dengan rakaman suara sendiri atau suara daripada pelan berbayar.

**Ganti suara:** letakkan `ayat-1` hingga `ayat-6` (mp3, wav atau m4a) dalam `suara/rakaman/`, buang fail lama, kemudian ulang langkah 4 di bawah.
Untuk menukar ayat atau masa mula, ubah `suara/narasi.json`.

## Fakta dan tafsiran

**Fakta yang digunakan pada skrin:** pembinaan bermula 1914, siap 1917, arkitek A.B. Hubback, hotel stesen di tingkat atas, gelaran "Taj Mahal Ipoh".

Sumber: [Wikipedia](https://en.wikipedia.org/wiki/Ipoh_railway_station) ·
[abhubback.com](https://www.abhubback.com/railwaystationhotelipoh) ·
[Ipohpedia](https://www.ipohpedia.com.my/?p=655) ·
[EdQuest](https://edquest.edu.my/blogs/ipoh-stories/ipoh-railway-station-history) ·
[Building Conservation](http://buildingconservation.blogspot.com/2008/08/refurbishment-of-ipoh-railway-station.html)

**Tafsiran kreatif:** urutan pembinaan, rupa bata sebelum disapu putih, perancah, kren, pekerja dan kereta api ialah ilustrasi. Tiada rekod foto pembinaan ditemui semasa video ini dibuat. Bentuk bangunan ditafsir daripada foto umum; ukurannya anggaran, bukan pelan ukur.

## Struktur projek

```
blender/
  geo.py         Alat bina bentuk dan cara setiap kepingan masuk (jatuh, naik, tumbuh)
  materials.py   Bata, batu, plaster putih, genting, tanah, langit, jerebu
  station.py     Model bangunan stesen
  tapak.py       Tapak, pokok, rel, kereta api, perancah, pekerja, taman, lampu
  anim.py        Kamera, cahaya dan masa setiap syot
  render.py      Render bingkai (boleh disambung semula jika terhenti)
  acara.py       Eksport saat setiap kepingan mendarat, untuk kesan bunyi
  audio.py       Muzik asal dan kesan bunyi, diadun pada −14 LUFS
teks.mjs         Lapisan teks (PNG lutsinar)
suara/
  narasi.json    Skrip, suara dan masa mula setiap frasa
  rakam.py       Rakam setiap ayat (edge-tts)
  adun.py        Cari masa setiap frasa dalam rakaman, kemudian adun
  adun_dokumentari.py  Enjin adunan: suara kering, muzik dan bunyi suasana di bawahnya (-15 LUFS)
  rakaman/       Enam fail suara
gabung.py        Kabur gerakan, gred warna, cahaya lampu, teks dan audio -> MP4
fon/             Cinzel dan Inter
out/             Video akhir
```

## Bina semula

Perlu: Python 3.13, Node.js dengan Playwright, ffmpeg, dan FluidSynth (`apt install fluidsynth fluid-soundfont-gm`).

```bash
cd video-stesen-ipoh-3d
python3.13 -m venv .venv
.venv/bin/pip install bpy==5.3.1 numpy scipy shapely pillow mido opencv-python-headless

# 1. Bingkai 3D (kira-kira sejam pada CPU 4 teras; tiga proses serentak paling laju)
for i in 0 1 2; do
  .venv/bin/python blender/render.py --out kerja/bingkai --w 1920 --spp 2 --threads 2 --mod $i --of 3 &
done
wait

# 2. Muzik dan bunyi
.venv/bin/python blender/acara.py kerja/acara.json
.venv/bin/python blender/audio.py kerja/acara.json kerja/audio.wav kerja/stem

# 3. Teks dan gabungan akhir
node teks.mjs kerja/teks
.venv/bin/python gabung.py kerja/bingkai kerja/teks kerja/audio.wav out/stesen-keretapi-ipoh-30s.mp4

# 4. Versi bersuara (gambar disalin terus, tidak dimampat semula)
.venv/bin/pip install edge-tts && .venv/bin/python suara/rakam.py     # hanya jika skrip atau suara ditukar
.venv/bin/python suara/adun.py kerja/stem kerja/audio-suara.wav
ffmpeg -i out/stesen-keretapi-ipoh-30s.mp4 -i kerja/audio-suara.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -t 30 \
  -metadata:s:a:0 language=msa -movflags +faststart out/stesen-keretapi-ipoh-30s-suara.mp4
```

Pratonton pantas beberapa bingkai: `.venv/bin/python blender/render.py --out kerja/cuba --w 640 --spp 2 --frames 60,345,585,712`

- **Tukar teks:** `teks.mjs`, kemudian ulang langkah 3 dan 4 (kira-kira 4 minit).
- **Tukar muzik:** `blender/audio.py`, kemudian ulang langkah 2, 3 dan 4.
- **Tukar masa pembinaan atau kamera:** `blender/station.py`, `blender/tapak.py`, `blender/anim.py`, kemudian ulang semua langkah.

## Lesen

- Fon [Cinzel](https://github.com/NDISCOVER/Cinzel) dan [Inter](https://github.com/rsms/inter): SIL Open Font License 1.1 (salinan dalam `fon/`).
- Muzik digubah khas untuk video ini. Bunyi alat muzik: FluidR3 GM, lesen MIT. Kesan bunyi disintesis dengan kod.
