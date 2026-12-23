# Masjid Muhammadi, Kota Bharu, Kelantan: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

Hasil: `out/masjid-muhammadi-fpv.mp4`

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: dari Sungai Kelantan, terbang di atas masjid, melepasi kawasan Istana Jahar dan Muzium Islam |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–36.5 s | Drone mengelilingi masjid sambil naik ke puncak |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam di atas Sungai Kelantan (kedudukan matahari dikira untuk 31 Julai, tarikh perasmian masjid) |
| 46.4–60 s | Menjunam, berpusing 180°, lampu masjid menyala bertingkat waktu malam |

## Fakta dan ukuran

| Perkara | Nilai | Sumber |
|---|---|---|
| Batu asas | 21 Ogos 1922 | Arkib Negara |
| Dirasmikan | 31 Julai 1931 | Arkib Negara |
| Nama lain | "Masjid Batu", masjid negeri | Arkib Negara |
| Empat menara | kira-kira 21 m (70 kaki) | kajian UMK (ResearchGate 352978931), disokong laman pelancongan |
| Tapak bangunan, 13,998 bangunan, jalan | poligon sebenar | Overture Maps 2026-12-16.0 / OpenStreetMap |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah | Sentinel-2 L2A, 27 Ogos 2026 | Copernicus |

- Arkib Negara: https://pustakailmu.arkib.gov.my/index.php/ms/pustaka-ilmu/mercu-tanda/masjid-al-muhammadi-kota-bharu-kelantan
- Foto rujukan 1986 (tidak dimasukkan ke dalam video): https://dome.mit.edu/handle/1721.3/133888 dan https://dome.mit.edu/handle/1721.3/133890
- Foto rujukan warna, 2006 hingga 2017 (tidak dimasukkan): https://www.penang-traveltips.com/malaysia/kelantan/kota-bharu/masjid-muhammadi.htm

**Diukur daripada foto (fotogrametri):** kedudukan kamera dua foto 1986 diselesaikan, dengan tinggi menara 70 kaki sebagai skala dan tapak OSM sebagai semakan. Lebar, aras kornis, balkoni, tingkat jam, profil kubah bertingkat dan menara kecil di sudut mengikut hasil itu. Model kemudian dirender dari kamera yang sama dan dibandingkan bersebelahan dengan foto asal.

**Warna** mengikut foto 2017 (kubah keemasan, dinding krim, jalur perang). Dalam foto 1986 kubah berwarna gelap.

**Anggaran, bukan ukuran rasmi:**

- Tiada pelan ukur rasmi yang ditemui, jadi semua ukuran selain tinggi menara datang daripada foto dan peta.
- Arah hadapan masjid disimpulkan daripada tapak OSM dan foto.
- Tinggi bangunan sambungan, sayap utara, blok selatan, wakaf dan Muzium Islam; tinggi kebanyakan bangunan bandar.
- Laman, pagar, gerbang, tiang lampu, kereta, pokok dan bunga.
- Susunan lampu malam ialah reka bentuk sinematik, bukan rakaman pencahayaan sebenar.
- Empat tapak bangunan yang hanya wujud dalam data pengesanan automatik di tempat letak kereta sebelah barat dibuang: OSM tidak merekodkannya, foto 2006 menunjukkan ruang terbuka, dan imej satelit menunjukkan turapan.

Nombor Sultan yang diabadikan pada nama masjid (II atau IV) berbeza antara sumber, jadi ia tidak disebut dalam suara atau kapsyen.

## Bina semula

```bash
npm install                       # three, mediabunny, fon
python3 python/04_masa.py         # masa suara + kapsyen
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

`src/langgar.js` menguji 7,201 kedudukan drone (120 sampel sesaat) terhadap rupa bumi, semua bangunan, pokok, dan setiap segi tiga model masjid dan kawasannya. Had lulus: 2.5 m. Keputusan: jarak terdekat 3.06 m (kawasan masjid), 5.70 m daripada masjid, 5.58 m daripada bangunan lain.

## Kredit

Data peta © penyumbang OpenStreetMap (ODbL) dan Overture Maps Foundation. Mengandungi data Copernicus Sentinel yang diubah suai (2026). Suara: ElevenLabs, "Shahrul". Muzik dan kesan bunyi disintesis dalam Python. Fon: Marcellus, Manrope, JetBrains Mono (OFL).
