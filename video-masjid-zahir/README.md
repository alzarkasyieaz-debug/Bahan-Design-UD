# Masjid Zahir, Alor Setar, Kedah: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

Hasil: `out/masjid-zahir-fpv.mp4`

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: menyusur Sungai Kedah, melintas atas kubah utama, kemudian melepasi Balai Nobat dan Balai Besar |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–37.6 s | Drone mengelilingi masjid sambil naik ke puncak |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam |
| 46.4–60 s | Menjunam melepasi pintu gerbang, berpusing balik, dan masjid menyala waktu malam |

Kedudukan matahari dikira untuk 21 Jun. Tarikh itu dipilih kerana matahari terbenam (azimut kira-kira 293°) hampir segaris dengan paksi masjid (295.4°), jadi ia turun tepat di belakang kubah.

## Fakta dan ukuran

| Perkara | Nilai | Sumber |
|---|---|---|
| Dibina | bermula 11 Mac 1912, siap 1915 | Qulamirulhakim\*, Wikipedia\* |
| Dirasmikan | 15 Oktober 1915, oleh Sultan Abdul Hamid Halim Shah | Qulamirulhakim\*, Arkib Negara Singapura\* |
| Tapak | makam pahlawan Kedah yang gugur menentang Siam pada 1821 | Penang Travel Tips, Qulamirulhakim\* |
| Dewan solat | 62 × 62 kaki | Tourism Malaysia\* |
| Garis pusat kubah utama | 13.7 m (tidak dapat disahkan; tidak digunakan dalam video) | kertas kajian ITJEMAST 10A12I\* |
| Arkitek | James Gorman | Aga Khan Visual Archive, MIT |
| Menara Alor Setar | 165.5 m | Penang Travel Tips |
| Balai Besar, Balai Nobat | bangunan sekarang dari 1893; diubah suai pada 1906 | Penang Travel Tips |
| Kedudukan | 6.1204° U, 100.3652° T | OpenStreetMap |
| 19,177 bangunan, jalan, tebing sungai | poligon sebenar | Overture Maps 2026-12-16.0 / OpenStreetMap |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah dan air | Sentinel-2 L2A, 30 Januari 2026 | Copernicus |

\* Dibaca melalui petikan hasil carian sahaja, bukan halaman penuh. Laman itu tidak dapat dibuka dari persekitaran binaan.

- Qulamirulhakim: http://qulamirulhakim.blogspot.com/2014/01/masjid-zahir-masjid-negeri-kedah-darul.html
- Arkib Negara Singapura: https://www.nas.gov.sg/archivesonline/photographs/record-details/af77b4bb-1162-11e3-83d5-0050568939ad
- Wikipedia: https://en.wikipedia.org/wiki/Zahir_Mosque
- Tourism Malaysia: https://www.malaysia.travel/explore/zahir-mosque
- Kajian kubah: https://tuengr.com/V10A/10A12IM.pdf
- Aga Khan Visual Archive, MIT: https://dome.mit.edu/handle/1721.3/133510 , foto pintu gerbang 1986 https://dome.mit.edu/handle/1721.3/133508
- Mosqpedia: https://mosqpedia.org/masajid/zahir-mosque/
- Penang Travel Tips: https://www.penang-traveltips.com/malaysia/kedah/alor-setar/masjid-zahir.htm (halaman lain di laman yang sama untuk Balai Besar, Balai Nobat dan Menara Alor Setar)

**Diukur daripada foto (fotogrametri):** kedudukan kamera lima foto rujukan diselesaikan dengan tapak OSM sebagai skala. Model kemudian dirender dari kamera yang sama dan dibandingkan bersebelahan dengan foto asal. Keputusan dari lantai masjid: hujung bulan sabit kubah utama 33.9 m, hujung menara 26.6 m, bahagian paling lebar kubah utama kira-kira 15 m termasuk rusuk. Label "±35 M" (dikira dari halaman) dan "LEBAR ±15 M" dalam video ialah anggaran ini. Foto rujukan tidak dimasukkan ke dalam repo atau video.

**Percanggahan sumber:**

- Tarikh rasmi: 15 Oktober 1915 (dua sumber) atau 15 Oktober 1912 (Penang Travel Tips). Video menggunakan 1915, tahun masjid siap.
- Bilangan kubah: 4, 5 atau 19 mengikut sumber. Tidak disebut dalam video. Model mempunyai empat kubah besar seperti dalam foto, serta kubah kecil di sekelilingnya.

**Anggaran, bukan ukuran rasmi:**

- Tiada lukisan ukur berdimensi atau tinggi rasmi masjid yang ditemui. Ukuran selain dalam jadual datang daripada foto dan peta.
- Corak pada dinding, kaca berwarna dan turapan halaman ialah tafsiran daripada foto. Tulisan pada menara sayap selatan tidak dapat dibaca sepenuhnya dalam foto, jadi ia tidak disalin.
- Pintu gerbang dibina daripada foto 1986 dan kedudukan OSM. Rupa sekarang mungkin berbeza.
- Tinggi kebanyakan bangunan bandar, aras halaman, pokok dan kereta.
- Tiada sumber untuk warna lampu malam. Cahaya malam dan urutan ia menyala ialah reka bentuk sinematik.

## Suara, muzik dan bunyi

Suara: ElevenLabs, "Shahrul - Resonant Documentary Narrator". Ayat khusus Masjid Zahir dirakam baharu. Enam ayat umum ("berdiri sebuah masjid", "Inilah", "Lebih seabad berlalu", "Siang berganti senja", "Dan apabila malam tiba", "ia kembali bersinar") diguna semula daripada rakaman suara yang sama dalam video masjid terdahulu, kerana baki kredit tidak mencukupi. `python/00_sambung_suara.py` menyatukannya dan menyamakan arasnya.

Muzik asal dalam D minor dengan gambus, akordion dan rebana. Bunyi drone dikira daripada pecutan laluan sebenar, dan bunyi kereta mengikut kedudukan kereta di Jalan Raja dalam adegan. Semuanya disintesis dalam Python.

## Bina semula

```bash
npm install                       # three, mediabunny, fon
python3 python/00_sambung_suara.py # satukan rakaman suara (perlu folder video masjid lain dalam repo ini)
python3 python/04_masa.py         # masa suara + kapsyen + penanda
node render.mjs laluan            # laluan drone dan kereta -> data/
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

`src/langgar.js` menguji 7,201 kedudukan drone (120 sampel sesaat) terhadap rupa bumi, semua bangunan, pokok, kereta, dan setiap segi tiga model masjid dan kawasannya. Had lulus: 2.5 m. Keputusan: jarak terdekat 2.65 m daripada muka jalan, 3.11 m daripada kabel lampu dan perabot halaman, 5.68 m daripada bangunan berhampiran, 6.23 m daripada kereta dan 13.74 m daripada masjid.

## Kredit

Data peta © penyumbang OpenStreetMap (ODbL) dan Overture Maps Foundation. Mengandungi data Copernicus Sentinel yang diubah suai (2026). Suara: ElevenLabs, "Shahrul". Muzik dan kesan bunyi disintesis dalam Python. Fon: Marcellus, Manrope, JetBrains Mono (OFL).
