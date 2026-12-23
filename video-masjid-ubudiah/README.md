# Masjid Ubudiah, Kuala Kangsar: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

Hasil: `out/masjid-ubudiah-fpv.mp4`

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: Sungai Perak, Istana Iskandariah, menuju masjid |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–36.5 s | Drone mengelilingi masjid sambil naik ke puncak kubah |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam (kedudukan matahari dikira untuk 26 September) |
| 46.4–60 s | Menjunam, berpusing 180°, lampu masjid menyala bertingkat waktu malam |

## Ukuran dan rujukan

| Perkara | Nilai | Sumber |
|---|---|---|
| Kubah utama | tinggi 140 kaki (42.7 m), garis pusat 60 kaki (18.3 m) | Arkib Negara |
| Empat menara | 126 kaki (38.4 m) | Arkib Negara |
| Oktagon asal dengan beranda | 96 kaki (29.3 m) | Arkib Negara |
| Tapak masjid, istana, 4,363 bangunan, jalan | poligon sebenar | Overture Maps / OpenStreetMap |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah | Sentinel-2 L2A, 28 Januari 2024 | Copernicus |

- Arkib Negara: https://pustakailmu.arkib.gov.my/index.php/ms/pustaka-ilmu/mercu-tanda/masjid-ubudiah
- Foto rujukan bentuk (tidak dimasukkan ke dalam video): https://www.penang-traveltips.com/malaysia/perak/kuala-kangsar/ubudiah-mosque.htm
- Istana: https://www.orangperak.com/istana-iskandariah-lambang-kebanggaan-negeri-perak.html

**Diukur daripada foto (fotogrametri):** profil kubah. Kedudukan kamera lima foto rujukan diselesaikan dengan menara 38.4 m dan garis pusat kubah 18.3 m sebagai skala; ralat purata kira-kira 1 piksel. Hujung puncak yang terhasil ialah 43.1 m, berbanding 42.7 m ukuran rasmi (model mengikut ukuran rasmi).

| Bahagian | Hasil ukuran |
|---|---|
| Kubah utama | paling lebar pada 23.2 m, bulatan tamat pada kira-kira 32 m, puncak menara kira-kira 10.5 m, 48 panel, sambungan melintang pada 18.5, 22.2 dan 26.1 m |
| Kubah anjung | jejari 4.6 m, dua kolar bertingkat, hujung 20.1 m, 24 panel |
| Kubah menara | jejari 1.5 m, bahagian atas kubah 36.4 m |

**Anggaran, bukan ukuran rasmi:** tinggi serambi dan tingkat dinding, saiz kubah kecil dan menara hiasan (dianggar daripada foto); kedudukan kubah anjung (dalam foto ia kira-kira 5 m lebih ke hadapan) dan kubah kecil di sisi (dalam foto kira-kira 4 m lebih ke luar); arah hadapan masjid (disimpulkan daripada unjuran tapak bangunan); laman, laluan berjubin, pagar, tiang lampu dan palma; bentuk Makam Al-Ghufran; fasad istana (hanya tapak, bilangan tingkat dan susunan kubah mengikut sumber).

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

Perlu juga Playwright dengan Chromium (dipasang secara global dalam persekitaran asal), Python 3 dengan numpy, scipy, soundfile dan pyloudnorm, dan `fdkaac` untuk AAC.

Bingkai ujian: `node render.mjs still 24 33 56 --sc=0.5`. Data peta sudah disertakan dalam `data/`; skrip 01–03 hanya perlu jika mahu memuat turun semula.

## Perlanggaran

`src/langgar.js` menguji 7,201 kedudukan drone (120 sampel sesaat) terhadap rupa bumi, semua bangunan, pokok, dan setiap segi tiga model masjid, istana dan kawasan. Had lulus: 2.5 m.

## Kredit

Data peta © penyumbang OpenStreetMap (ODbL) dan Overture Maps Foundation. Mengandungi data Copernicus Sentinel yang diubah suai (2024). Suara: ElevenLabs, "Shahrul". Muzik dan kesan bunyi disintesis dalam Python. Fon: Marcellus, Manrope, JetBrains Mono (OFL).
