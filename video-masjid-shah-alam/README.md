# Masjid Sultan Salahuddin Abdul Aziz Shah (Masjid Biru), Shah Alam: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

**Status suara:** skrip sudah siap, tetapi suara Shahrul belum dirakam kerana kredit ElevenLabs tidak mencukupi (skrip 459 aksara). Versi pratonton (gambar, kapsyen, muzik dan bunyi lengkap, tanpa narator) dihantar terus dan tidak disimpan dalam repo kerana saiznya. Masa kapsyen dalam pratonton ialah anggaran.

**Kecacatan yang diketahui dalam pratonton:** cahaya melompat sedikit (kira-kira 2/255) setiap ~8 bingkai antara 45.6 dan 48.5 s, kerana cahaya persekitaran dikira pada langkah 0.04 jam. Kod sudah dibetulkan; bingkai 3D perlu dirender semula untuk versi akhir.

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: datang dari arah Taman Tasik, melilit menara barat daya, melintas atas bulan sabit kubah, menjunam di antara dua menara hadapan |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–37.6 s | Drone mengelilingi masjid sambil naik melepasi hujung menara |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam |
| 46.4–60 s | Menjunam melepasi air pancut, berpusing balik, dan masjid menyala waktu malam |

Kedudukan matahari dikira untuk 21 Jun. Tarikh itu dipilih kerana matahari terbenam (azimut kira-kira 293°) hampir segaris dengan paksi masjid (293.6°), jadi ia turun tepat di belakang kubah.

## Skrip suara

Lima video sebelumnya menggunakan narasi dokumentari ("Di jantung..., berdiri sebuah masjid"). Skrip ini berbual terus dengan penonton: teka-teki di awal, jawapan ketika gelombang cahaya, arahan yang sepadan dengan gerakan drone, dan soalan di hujung.

> Pada hari yang cerah, kubah ini boleh dilihat dari Kuala Lumpur. / Empat menara. Setiap satu, seratus empat puluh dua meter. / Boleh teka... masjid mana? / *(gelombang cahaya)* Ya. Masjid Biru. / Nama penuhnya, Masjid Sultan Salahuddin Abdul Aziz Shah. / Masjid terbesar di Malaysia. / Lebar kubahnya sahaja, lima puluh satu meter. / Sekarang, tunggu matahari turun... betul-betul di belakangnya. / Cuba toleh semula. / Siang atau malam... mana pilihan anda?

## Fakta dan ukuran

| Perkara | Nilai | Sumber |
|---|---|---|
| Masjid terbesar di Malaysia | ya, dan kedua terbesar di Asia Tenggara mengikut kapasiti | Mosqpedia |
| Kelihatan dari Kuala Lumpur | dari tempat tinggi, pada hari cerah | Mosqpedia |
| Kubah | garis pusat 51.2 m, tinggi 106.7 m, kebanyakannya aluminium | Mosqpedia |
| Empat menara | 142.3 m setiap satu | Mosqpedia |
| Tahun | 1988 (dirasmikan 11 Mac 1988: Wikipedia\*) | Mosqpedia |
| Arkitek | Baharuddin Abu Kassim | Mosqpedia, arkib MIT |
| Khat | Sheikh Abdel Moneim Mohamed Ali El Sharkawi (Mesir) | Mosqpedia |
| Kedudukan | 3.0787° U, 101.5206° T | OpenStreetMap |
| 10,134 bangunan, jalan, tasik | poligon sebenar | Overture Maps 2026-12-16.0 / OpenStreetMap |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah dan air | Sentinel-2 L2A, 31 Oktober 2025 | Copernicus |

\* Dibaca melalui petikan hasil carian sahaja, bukan halaman penuh.

- Mosqpedia: https://mosqpedia.org/masajid/sultan-salahuddin-abdul-aziz-shah/
- Arkib MIT (foto 1986): https://dome.mit.edu/handle/1721.3/133347
- Wikipedia: https://en.wikipedia.org/wiki/Sultan_Salahuddin_Abdul_Aziz_Mosque
- The Star: https://www.thestar.com.my/metro/focus/2015/07/03/shah-alams-iconic-landmark-citys-grand-mosque-can-accommodate-up-to-24000-worshippers-for-raya-praye
- Archnet: https://archnet.org/sites/709

**Diukur daripada foto (fotogrametri):** kedudukan kamera foto rujukan diselesaikan dengan ukuran rasmi dan tapak OSM sebagai skala (ralat purata 0.84 piksel). Model kemudian dirender dari kamera yang sama dan dibandingkan bersebelahan dengan foto asal. Dari situ datang balkoni menara (52.3, 72.8 dan 93.3 m), pangkal kon (112.9 m), 32 lajur wajik pada kubah, cerun bumbung dan jarak tiang 6.6 m. Foto rujukan tidak dimasukkan ke dalam repo atau video.

**Percanggahan sumber (tidak disebut dalam video):**

- Kapasiti: 24,000 atau 12,600 jemaah.
- Mula dibina: 1982 atau Oktober 1983.

**Anggaran, bukan ukuran rasmi:**

- Khat pada gelang kubah: ayatnya (at-Taubah 9:18) dikenal pasti daripada foto 1986 dan ditulis dengan fon Amiri tanpa baris. Susunan huruf dan pingat tidak menyalin khat thuluth asal.
- Air pancut, kanopi masuk, pondok, lampu taman, pokok hiasan dan corak turapan: daripada foto dan peta, tanpa ukuran rasmi.
- Tinggi kebanyakan bangunan bandar, pokok, kereta, dan bilangan kereta di petak letak kereta.
- Tiada sumber untuk warna lampu malam. Cahaya malam dan urutan ia menyala ialah reka bentuk sinematik.

## Suara, muzik dan bunyi

Suara yang dirancang: ElevenLabs, "Shahrul - Resonant Documentary Narrator".

Muzik asal dalam C minor ke E-flat major, meter 12/8: synth digital semasa imbasan, kemudian gesekan bertali, piano, seruling dan marwas gaya zapin. Bunyi drone dikira daripada pecutan laluan sebenar. Bunyi air pancut dan kereta mengikut jaraknya dari drone. Semuanya disintesis dalam Python.

## Bina semula

```bash
npm install                       # three, mediabunny, fon
python3 python/04_masa.py         # masa suara + kapsyen + penanda
node render.mjs laluan            # laluan drone dan kereta -> data/
python3 python/05_audio.py        # muzik, drone, ambien, adunan (perlu fdkaac)
node render.mjs langgar           # ujian perlanggaran
node render.mjs bingkai           # render bingkai bersih -> out/bingkai (boleh disambung semula)
node render.mjs kod               # letak kapsyen dan tajuk, kod segmen
node render.mjs gabung            # satukan jadi MP4
node render.mjs semak             # sahkan fail akhir
```

Untuk masukkan suara: letak `audio/vo_shahrul.wav` dan `audio/vo_kata.json` (cap masa perkataan), jalankan semula `04_masa.py`, `05_audio.py`, `kod` dan `gabung`. Bingkai 3D perlu dirender semula sekali (lihat kecacatan pratonton di atas).
