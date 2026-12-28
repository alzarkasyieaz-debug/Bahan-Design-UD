# Masjid Terapung (Masjid Tengku Tengah Zaharah), Kuala Ibai, Terengganu: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

Hasil: `out/masjid-terapung-fpv.mp4`

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: dari hujung selatan Pantai Batu Buruk, menyusur pantai ke selatan, melintas di atas masjid dan turun ke muka lagun |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–36.5 s | Drone mengelilingi masjid sambil naik ke puncak |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam. Kedudukan matahari dikira untuk pertengahan Julai, bulan perasmian masjid |
| 46.4–60 s | Menjunam ke lagun, berpusing 180°, lampu masjid menyala bertingkat waktu malam |

**Lokasi:** Masjid Terapung berada di lagun Kuala Ibai, bukan di Pantai Batu Buruk. Dalam OpenStreetMap, hujung selatan Pantai Batu Buruk ialah kira-kira 0.93 km di utara kubah masjid (way 584341836). Sebab itu video bermula di pantai dan terbang ke masjid.

## Fakta dan ukuran

| Perkara | Nilai | Sumber |
|---|---|---|
| Dirasmikan | Julai 1995, oleh Sultan Mahmud Al-Muktafi Billah Shah | Wikipedia |
| Nama | sempena bonda Sultan Mahmud | Wikipedia, Mosqpedia |
| Arkitek | Raja Kamarul Bahrin | Mosqpedia |
| Tapak | 5 ekar, sehingga 2,000 jemaah | Mosqpedia |
| Tinggi menara | kira-kira 38 m (125 kaki) | blog setempat, disahkan dengan ukuran foto di bawah |
| Kedudukan | 5.2838° U, 103.1706° T | OpenStreetMap |
| Tapak masjid dan jambatan, 9,427 bangunan, jalan, tebing air | poligon sebenar | Overture Maps 2026-12-16.0 / OpenStreetMap |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah dan air | Sentinel-2 L2A, 7 Ogos 2025 | Copernicus |

- Mosqpedia (pelan, elevasi, foto): https://mosqpedia.org/masajid/tengku-tengah-zaharah-mosque/
- Wikipedia: https://en.wikipedia.org/wiki/Tengku_Tengah_Zaharah_Mosque
- Penang Travel Tips: https://www.penang-traveltips.com/malaysia/terengganu/kuala-terengganu/tengku-tengah-zaharah-mosque.htm
- Tinggi menara 125 kaki: http://mattaclass.blogspot.com/2005/10/tengku-tengah-zaharah-mosque.html

**Diukur daripada foto (fotogrametri):** kedudukan kamera empat foto (dari timur, tenggara dan barat laut, siang dan malam) diselesaikan dengan tapak OSM sebagai skala. Tinggi menara yang diperoleh ialah 36.6 ± 0.9 m dari dek, iaitu kira-kira 38 m dari paras air. Model dirender dari kamera yang sama dan dibandingkan bersebelahan dengan foto asal. Foto rujukan tidak dimasukkan ke dalam repo atau video.

**Percanggahan sumber:**

- Tinggi menara ditulis 38 m di satu tempat dan 30 m di tempat lain. Ukuran foto menyokong 38 m.
- Bar skala bercetak pada lukisan elevasi Mosqpedia memberi menara kira-kira 62 m, jadi ia tidak digunakan. Lukisan itu dipakai untuk bentuk dan nisbah sahaja.
- Tahun pembinaan: 1993–1995 (Wikipedia) atau siap 1994 (Mosqpedia, ITC). Suara hanya menyebut perasmian Julai 1995.
- Wikipedia menyebut "masjid terapung pertama di Malaysia", sumber ITC menyebut "antara yang pertama". Suara menggunakan "antara".

**Anggaran, bukan ukuran rasmi:**

- Tiada lukisan ukur berdimensi yang ditemui, jadi ukuran selain tinggi menara datang daripada foto dan peta.
- Teres dimodelkan terbuka mengikut pelan arkitek dan foto lama. Imej udara baharu menunjukkan bumbung krim tambahan di atas sebahagian teres.
- Tinggi kebanyakan bangunan bandar, spesies, tinggi dan kedudukan sebahagian pokok (rhu, nyiur, pokok teduhan), kereta, bunga dan tiang lampu jalan.
- Lampu malam mengikut warna dalam foto malam (menara dan kubah keemasan, dinding putih), tetapi urutan ia menyala ialah reka bentuk sinematik.

## Muzik dan bunyi

Muzik asal dalam F major dengan warna gamelan Melayu Terengganu (gambang, keromong, gong agung), seruling dan rebana. Bunyi drone dikira daripada pecutan laluan sebenar. Deburan ombak dan kocakan lagun mengikut jarak drone ke air. Semuanya disintesis dalam Python. Suara: ElevenLabs, "Shahrul - Resonant Documentary Narrator".

## Bina semula

```bash
npm install                       # three, mediabunny, fon
python3 python/04_masa.py         # masa suara + kapsyen + penanda
node render.mjs laluan            # laluan drone -> data/laluan.json
python3 python/05_audio.py        # muzik, drone, ambien, adunan (perlu fdkaac)
node render.mjs langgar           # ujian perlanggaran
node render.mjs video             # render + kod segmen (boleh disambung semula)
node render.mjs gabung            # satukan jadi MP4
node render.mjs semak             # sahkan fail akhir
```

Render lebih pantas dengan beberapa proses serentak: `node render.mjs video --langkah=3 --mula=0`, kemudian `--mula=1` dan `--mula=2`.

Perlu juga Playwright dengan Chromium (dipasang secara global dalam persekitaran asal), Python 3 dengan numpy, scipy, soundfile, pillow dan pyloudnorm, dan `fdkaac` untuk AAC.

Bingkai ujian: `node render.mjs still 20 33 57 --sc=0.5`. Data peta sudah disertakan dalam `data/`; skrip 01–03 hanya perlu jika mahu memuat turun semula.

## Perlanggaran

`src/langgar.js` menguji 7,201 kedudukan drone (120 sampel sesaat) terhadap rupa bumi, paras air, semua bangunan, pokok, dan setiap segi tiga model masjid dan kawasannya. Had lulus: 2.5 m. Keputusan: jarak terdekat 4.65 m (air), 8.96 m daripada masjid, 9.78 m daripada pokok, 13.13 m daripada bangunan lain.

## Kredit

Data peta © penyumbang OpenStreetMap (ODbL) dan Overture Maps Foundation. Mengandungi data Copernicus Sentinel yang diubah suai (2025). Suara: ElevenLabs, "Shahrul". Muzik dan kesan bunyi disintesis dalam Python. Fon: Marcellus, Manrope, JetBrains Mono (OFL).
