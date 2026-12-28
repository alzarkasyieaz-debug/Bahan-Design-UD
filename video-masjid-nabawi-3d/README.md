# Pembinaan Masjid Nabawi, 622 hingga kini (animasi 3D)

Video 3D **60 saat, 1920×1080 (16:9), 24 fps, H.264 + AAC**: daripada binaan bata lumpur pada 622 Masihi hingga masjid hari ini.

| Fail | Kandungan |
|---|---|
| `out/masjid-nabawi-60s-suara.mp4` | Dengan suara latar Bahasa Melayu |
| `out/masjid-nabawi-60s.mp4` | Muzik dan bunyi sahaja |

Gambar kedua-dua fail sama; hanya trek audio berbeza.

Semua bentuk dimodelkan dan dianimasikan dengan kod Python dalam [Blender](https://www.blender.org/) (Cycles). Tiada rakaman, gambar stok atau video AI digunakan.

**Adab:** video ini hanya menunjukkan bangunan. Rasulullah ﷺ dan para sahabat tidak digambarkan. Orang yang kelihatan dalam dua syot terakhir ialah jemaah masa kini, dilihat dari jauh dan tanpa wajah. Tiada azan atau bacaan al-Quran dijadikan muzik, dan tiada ayat al-Quran ditulis pada bangunan.

| Syot | Masa | Teks skrin | Apa yang berlaku |
|---|---|---|---|
| 1 | 00.0–07.5 | 622 M · Madinah, 1 Hijrah | Fajar. Asas batu, kemudian dinding bata lumpur naik baris demi baris |
| 2 | 07.5–15.0 | Bentuk asal | Tiang batang kurma, rasuk dan bumbung pelepah |
| 3 | 15.0–20.0 | 7 H · Pembesaran pertama | Tapak lama dibesarkan selepas Khaibar |
| 4 | 20.0–27.5 | 707 · Empat menara pertama | Dinding batu, gerbang, empat menara di setiap penjuru |
| 5 | 27.5–35.0 | 1279 · 1818 · 1837 | Kubah kayu pertama, kubah bata, kemudian dicat hijau |
| 6 | 35.0–40.0 | 1848–1860 · Dewan solat Uthmaniyah | Batu merah, gerbang dan deretan kubah kecil |
| 7 | 40.0–50.0 | 1955 dan 1994 · Pembesaran Saudi | Enam menara baharu, 27 kubah gelongsor terbuka |
| 8 | 50.0–55.0 | 2010 · 250 payung gergasi | Payung terbuka di dataran, kamera naik melepasi kanopi |
| 9 | 55.0–60.0 | MASJID NABAWI | Lampu menyala pada waktu senja |

## Suara latar

| Syot | Mula | Narasi |
|---|---|---|
| 1 | 0.35 s | Madinah, tahun pertama Hijrah. / 3.07 s: Rasulullah ﷺ membina masjid ini bersama para sahabat. |
| 2 | 9.02 s | Dindingnya bata lumpur, tiangnya batang kurma, bumbungnya pelepah. |
| 3 | 15.45 s | Tahun ketujuh Hijrah, masjid ini diperluas. |
| 4 | 20.55 s | Tahun 707, ia dibina semula dengan batu, bersama empat menara pertama. |
| 5 | 27.85 s | Kurun ketiga belas, kubah pertama didirikan. / 31.30 s: Kurun kesembilan belas, kubah ini dicat hijau. |
| 6 | 35.40 s | Sultan Abdul Majid membina semula dewan solat, dengan deretan kubah. |
| 7 | 40.55 s | Pembesaran demi pembesaran menyusul. / 43.35 s: Enam menara baharu menjulang. / 46.75 s: Dua puluh tujuh kubah boleh digerakkan. |
| 8 | 49.90 s | Di dataran, dua ratus lima puluh payung. |
| 9 | 55.95 s | Masjid Nabawi. / 57.60 s: Madinah al-Munawwarah. |

Suara: AI, `ms-MY-OsmanNeural` (Microsoft), direkod melalui alat tidak rasmi [edge-tts](https://github.com/rany2/edge-tts).

**Adunan:** suara dikekalkan kering seperti rakaman asal, tanpa gema tambahan: hanya pelarasan nada ringan dan mampatan lembut 1.5:1. Koir, rebana dan bunyi suasana berada 10–12 LU di bawah suara dan bergerak perlahan antara ayat; angin, burung dan bunyi pembinaan kekal di bawah suara sepanjang babak supaya narasi sebati dengan gambar. Kelantangan akhir −15 LUFS. Audio ini diadun semula pada 28 Disember 2026; gambar tidak diubah.

**Lesen suara: semak sebelum guna komersial.** Tiada dokumen Microsoft yang jelas membenarkan suara baca-kuat Edge untuk kegunaan komersial
([perbincangan Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/2088770/are-opensource-edge-tts-free-for-commercial-use)).
Untuk iklan atau video berbayar, guna versi tanpa suara, rakaman suara sendiri, atau suara daripada pelan berbayar.

**Ganti suara:** letakkan `ayat-1` hingga `ayat-9` (mp3, wav atau m4a) dalam `suara/rakaman/`, buang fail lama, kemudian ulang langkah 5 dan 6 di bawah.
Untuk menukar ayat atau masa mula, ubah `suara/narasi.json`.

**Muzik:** ciptaan asal untuk video ini. Hanya vokal koir tanpa kata, rebana dan dram bingkai. Koir memakai bunyi FluidR3 GM (lesen MIT).

## Fakta dan tafsiran

| Zaman | Fakta yang digunakan | Sumber |
|---|---|---|
| 622 | Kira-kira 30.5 × 35.6 m (±1,060 m²); bata lumpur, tiang batang kurma, bumbung pelepah; tiga pintu | [Wikipedia](https://en.wikipedia.org/wiki/Prophet%27s_Mosque) · [Islamweb](https://islamweb.net/en/article/154991/the-prophets-mosque-al-masjid-an-nabawi) · [Archnet](https://next.archnet.org/sites/3789) |
| 7 H | Dibesarkan selepas Khaibar kepada ±50 × 50 m (2,475 m²) | [Madain Project](https://madainproject.com/expansion_chronology_of_masjid_al_nabawi) · [Saudi Gazette](https://saudigazette.com.sa/article/22623) |
| 707 | Al-Walid I: dibina semula dengan batu, empat menara pertama | [Arab News](https://www.arabnews.com/node/1356691) |
| 1279, 1818, 1837 | Kubah kayu pertama (Qalawun), kubah semasa (Mahmud II), dicat hijau | [Wikipedia: Green Dome](https://en.wikipedia.org/wiki/Green_Dome) · [IslamQA](https://islamqa.info/en/answers/110061/the-green-dome-in-madeenah-its-history-and-the-ruling-on-its-construction-and-on-leaving-it-as-it-is) · [Madain Project](https://madainproject.com/green_dome) |
| 1848–1860 | Abdulmajid I: batu merah, dewan solat berkubah | [Arab News](https://www.arabnews.pk/saudi-arabia/domes-of-prophets-mosque-unite-islamic-artistry-and-modern-engineering-3009050) · [Saudipedia](https://saudipedia.com/en/the-prophet%22s-mosque) |
| 1955 | Luas menjadi 16,327 m² | [Saudipedia](https://saudipedia.com/en/article/416/religion/the-prophet-mosque/the-first-saudi-expansion-of-the-prophets-mosque) |
| 1994 | Enam menara baharu (jumlah 10), 27 kubah gelongsor, ±98,000 m² | [Saudipedia](https://saudipedia.com/en/article/435/religion/the-prophet-mosque/the-second-saudi-expansion-of-the-prophets-mosque) · [Arab News](https://www.arabnews.com/node/270914) · [Al Arabiya](https://www.alarabiya.net/saudi-today/2017/07/05/%D9%82%D8%B5%D8%A9-14-%D9%85%D8%B1%D8%AD%D9%84%D8%A9-%D8%B9%D8%A7%D8%B4%D9%87%D8%A7-%D8%A7%D9%84%D9%85%D8%B3%D8%AC%D8%AF-%D8%A7%D9%84%D9%86%D8%A8%D9%88%D9%8A-%D9%85%D9%86%D8%B0-1500-%D8%B9%D8%A7%D9%85) |
| 2010 | 250 payung automatik di dataran | [SL Rasch](https://www.sl-rasch.com/en/projects/u-26-piazza/) · [Gulf News](https://gulfnews.com/world/gulf/saudi/250-automated-umbrellas-shade-228000-worshippers-at-prophets-mosque-in-medina-1.500061597) |

**Tafsiran kreatif:** tiada gambar atau pelan ukur bagi masjid sebelum abad ke-19. Rupa binaan 622 hingga 1279, kedudukan tepat tiang dan gerbang, susunan kota lama dan urutan pembinaan ialah ilustrasi.
Masa dipadatkan: 1,400 tahun dalam 60 saat. Beberapa pembesaran lain (antaranya zaman Umar, Uthman, al-Mahdi, Qaitbay dan pembesaran selepas 1994) tidak ditunjukkan. Jarak pada garis masa di skrin sama rata, bukan mengikut skala tahun.
Payung sebenar mengambil kira-kira tiga minit untuk terbuka; di sini dipercepat.

**Data sebenar:** tapak masjid semasa, kedudukan 10 menara, 27 kubah, dataran, jalan dan bangunan sekeliling daripada data peta © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL) melalui [Overture Maps](https://overturemaps.org/).
Bentuk Gunung Uhud dan bukit sekitar daripada [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen, SRTM). Ketinggian kebanyakan bangunan kota ialah anggaran.

## Struktur projek

```
blender/
  geo.py         Alat bina bentuk dan cara setiap kepingan masuk (jatuh, naik, tumbuh)
  bahan.py       Bata lumpur, batu, kayu, plumbum, marmar, langit, jerebu, lampu
  zaman.py       Masjid 622, 7 H, 707 dan dewan Uthmaniyah
  kubah.py       Kubah kayu, Kubah Hijau, menara
  moden.py       Pembesaran Saudi, payung, kota, bukit, jemaah, merpati
  adegan.py      Kamera, cahaya dan masa setiap syot
  render.py      Render bingkai (boleh disambung semula jika terhenti)
  acara.py       Eksport saat setiap kepingan mendarat, untuk kesan bunyi
data/            Peta dan rupa bumi, serta skrip untuk memuat turunnya semula
teks.mjs         Lapisan teks (PNG lutsinar)
suara/
  narasi.json    Skrip, suara dan masa mula setiap frasa
  rakam.py       Rakam setiap ayat (edge-tts)
  muzik.py       Koir, rebana dan kesan bunyi
  adun.py        Adunan akhir, dengan suara latar atau tanpa suara (-14 LUFS)
  adun_dokumentari.py  Enjin adunan: suara kering, muzik dan bunyi suasana di bawahnya (-15 LUFS)
  rakaman/       Sembilan fail suara
gabung.py        Kabur gerakan, gred warna, cahaya lampu, teks dan audio -> MP4
fon/             Cinzel, Inter dan Amiri (OFL)
out/             Video akhir
```

## Bina semula

Perlu: Python 3.13, Node.js dengan Playwright, ffmpeg, dan FluidSynth (`apt install fluidsynth fluid-soundfont-gm`).

```bash
pip install bpy==5.3.1 numpy scipy shapely pillow opencv-python-headless mido edge-tts

# 1. Render 1,440 bingkai (3 proses serentak; CPU 4 teras mengambil 2 hingga 2.5 jam)
for m in 0 1 2; do python blender/render.py --out kerja/bingkai --w 1920 --spp 2 --threads 2 --mod $m --of 3 & done; wait
# 2. Teks skrin
node teks.mjs kerja/teks
# 3. Muzik dan kesan bunyi
python blender/acara.py kerja/acara.json
python suara/muzik.py kerja/acara.json kerja/stem
# 4. Rakam suara (perlu internet; langkau jika guna rakaman sedia ada)
python suara/rakam.py
# 5. Adunan akhir
python suara/adun.py kerja/stem kerja/suara.wav
python suara/adun.py kerja/stem kerja/muzik.wav --tanpa-suara
# 6. Gabung (kira-kira 15 minit)
python gabung.py kerja/bingkai kerja/teks kerja/suara.wav out/masjid-nabawi-60s-suara.mp4
ffmpeg -i out/masjid-nabawi-60s-suara.mp4 -i kerja/muzik.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -t 60 -movflags +faststart out/masjid-nabawi-60s.mp4
```
