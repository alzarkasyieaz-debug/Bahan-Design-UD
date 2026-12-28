# Masjid Kristal, Kuala Terengganu, Terengganu: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

Hasil: `out/masjid-kristal-fpv.mp4`

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: menyusur Sungai Terengganu, melintas Jambatan Sultan Mahmud dan kubah masjid, kemudian turun ke muka air |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–36.5 s | Drone mengelilingi masjid sambil naik ke puncak |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam. Kedudukan matahari dikira untuk 8 Februari, tarikh perasmian masjid |
| 46.4–60 s | Menjunam ke sungai, berpusing balik, dan kaca masjid menyala waktu malam |

## Fakta dan ukuran

| Perkara | Nilai | Sumber |
|---|---|---|
| Dirasmikan | 8 Februari 2008, oleh Yang di-Pertuan Agong ke-13, Sultan Mizan Zainal Abidin | Wikipedia |
| Dibina | 2006–2008 | Wikipedia, Penang Travel Tips |
| Lokasi | Pulau Wan Man, Taman Tamadun Islam | Wikipedia |
| Menara | 4 menara utama 35 m, menara sekunder 12.37 m | Explorasa (satu sumber sahaja, dibaca melalui petikan carian) |
| Kubah | 1 besar dan 8 sederhana, serta kubah-kubah kecil | Explorasa, Wikipedia |
| Struktur | rangka keluli pasang siap, kaca berlapis | Mosqpedia |
| Kedudukan | 5.3223° U, 103.1207° T | OpenStreetMap |
| Pelantar masjid 72.5 × 56 m, 22,010 bangunan, jalan, tebing sungai | poligon sebenar | Overture Maps 2026-12-16.0 / OpenStreetMap |
| Jambatan Sultan Mahmud | 0.48 km dari kubah utama | dikira daripada OpenStreetMap (way 1466842781) |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah dan air | Sentinel-2 L2A, 7 Ogos 2025 | Copernicus |

- Mosqpedia (pelan, elevasi, foto): https://mosqpedia.org/masajid/crystal-mosque/
- Wikipedia: https://en.wikipedia.org/wiki/Crystal_Mosque
- Explorasa: https://explorasa.my/2023/09/masjid-kristal-kuala-terengganu/
- Penang Travel Tips: https://www.penang-traveltips.com/malaysia/terengganu/kuala-terengganu/taman-tamadun-islam/crystal-mosque.htm

**Diukur daripada foto (fotogrametri):** kedudukan kamera lima foto rujukan diselesaikan dengan tapak OSM sebagai skala. Model kemudian dirender dari kamera yang sama dan dibandingkan bersebelahan dengan foto asal. Keputusan dari paras dek: hujung bulan sabit menara utama 36.5 m, hujung menara portal 13.0 m, hujung kubah utama 28 m. Dua angka pertama termasuk hiasan puncak dan dekat dengan 35 m serta 12.37 m yang diterbitkan. Foto rujukan tidak dimasukkan ke dalam repo atau video.

**Percanggahan sumber:**

- Muatan: lebih 1,500 orang (Wikipedia) atau 700 orang (Penang Travel Tips dan beberapa laman tempatan). Tidak disebut dalam video.
- Kubah: 9 besar dan 51 kecil (Wikipedia) atau 51 semuanya, iaitu 1 besar, 8 sederhana dan 42 kecil (Explorasa). Tidak disebut dalam video. Model mempunyai 1 + 8 kubah besar, 40 kubah kecil di galeri dan laluan, serta kubah di puncak menara kecil.
- Pada pelan Mosqpedia, anak panah utara tersasar 90° dan bar skala tidak konsisten. Lukisan itu diselaraskan semula dengan tapak OSM.

**Anggaran, bukan ukuran rasmi:**

- Tiada lukisan ukur berdimensi yang ditemui. Ukuran selain menara dan pelantar datang daripada foto dan peta.
- Corak renda pada dinding, susunan panel kaca dan warna setiap panel ialah tafsiran daripada foto.
- Tinggi kebanyakan bangunan bandar, spesies dan kedudukan sebahagian pokok, kereta, bot, dan bentuk jambatan angkat di kuala.
- Lampu malam mengikut warna dalam foto malam (ungu, merah jambu, biru dan hijau), tetapi pergerakan warna dan urutan ia menyala ialah reka bentuk sinematik.

## Muzik dan bunyi

Muzik asal dalam A major dengan warna kaca (harmonika kaca dan loceng kristal), gambang, seruling dan rebana. Bunyi drone dikira daripada pecutan laluan sebenar. Kocakan sungai mengikut jarak drone ke air, dan enjin bot mengikut kedudukan bot dalam adegan. Semuanya disintesis dalam Python. Suara: ElevenLabs, "Shahrul - Resonant Documentary Narrator".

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

`src/langgar.js` menguji 7,201 kedudukan drone (120 sampel sesaat) terhadap rupa bumi, paras air, semua bangunan, pokok, bot, dan setiap segi tiga model masjid dan kawasannya. Had lulus: 2.5 m. Keputusan: jarak terdekat 3.03 m daripada pokok, 4.65 m daripada air, 16.64 m daripada bangunan lain, 21.69 m daripada masjid dan 32.03 m daripada bot.

## Kredit

Data peta © penyumbang OpenStreetMap (ODbL) dan Overture Maps Foundation. Mengandungi data Copernicus Sentinel yang diubah suai (2025). Suara: ElevenLabs, "Shahrul". Muzik dan kesan bunyi disintesis dalam Python. Fon: Marcellus, Manrope, JetBrains Mono (OFL).
