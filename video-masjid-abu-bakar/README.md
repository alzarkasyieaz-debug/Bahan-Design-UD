# Masjid Negeri Sultan Abu Bakar, Johor Bahru: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

Video akhir: `out/masjid-abu-bakar-fpv.mp4` (dengan suara Shahrul). Kapsyen mengikut cap masa perkataan sebenar.

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: rendah di atas Selat Johor, naik ke bukit, melintas atas masjid dan berpusing balik di sebelah bandar |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–37.6 s | Drone mengelilingi masjid sambil naik melepasi hujung menara |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam di atas selat |
| 46.4–60 s | Menjunam ke arah pantai, berpusing balik, dan muka selatan masjid menyala waktu malam |

Kedudukan matahari dikira untuk 23 September (ekuinoks), ketika matahari terbenam tepat di barat (azimut kira-kira 270°) dan jatuh di atas air Selat Johor.

## Skrip suara

Skrip kali ini dalam suara masjid itu sendiri ("aku"). Video sebelumnya menggunakan narasi dokumentari atau teka-teki.

> Dari bukit ini, aku memandang Selat Johor lebih seratus tahun. / Sultan Abu Bakar memulakan aku... tetapi baginda mangkat sebelum aku siap. / Tahun seribu sembilan ratus... *(gelombang cahaya)* aku berdiri. / Masjid Negeri Sultan Abu Bakar, Johor Bahru. / Menaraku mengingatkan orang pada menara jam Inggeris. / Kubahku gelap... dindingku krim. / Siang datang, siang pergi... matahari tenggelam di hujung selat. / Pandang aku semula. / Lampuku menyala... singgahlah.

## Fakta dan ukuran

| Perkara | Nilai | Sumber |
|---|---|---|
| Dibina | 1892 hingga 1900 | Wikipedia; tahun 1900 juga dalam Mosqpedia |
| Sultan Abu Bakar mangkat | 4 Jun 1895 | Wikipedia (Abu Bakar of Johor) |
| Arkitek | Tuan Haji Mohamed Arif bin Punak | Wikipedia |
| Penyelia | Dato' Yahya bin Awalluddin, jurutera kerajaan Johor | Wikipedia |
| Menara | menyerupai menara jam British abad ke-19 | Wikipedia |
| Kedudukan | atas bukit menghadap Selat Johor | Mosqpedia, Wikipedia |
| Keluasan | 1,700 m² | Mosqpedia |
| Koordinat | 1.4569° U, 103.7512° T | OpenStreetMap |
| 11,517 bangunan, jalan, garis pantai | poligon sebenar | Overture Maps 2026-12-16.0 / OpenStreetMap |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah dan air | Sentinel-2 L2A, 25 Mac 2026 | Copernicus |

- Wikipedia, masjid: https://en.wikipedia.org/wiki/Sultan_Abu_Bakar_State_Mosque
- Wikipedia, Sultan Abu Bakar: https://en.wikipedia.org/wiki/Abu_Bakar_of_Johor
- Mosqpedia (termasuk lukisan KALAM, UTM): https://mosqpedia.org/masajid/sultan-abu-bakar-state-mosque/
- Arkib MIT (foto 1986, David Mizan Hashim): https://dome.mit.edu/handle/1721.3/133265

**Diukur daripada foto, bukan ukuran rasmi:** tiada ukuran rasmi tinggi menara ditemui. Skala tegak pada keratan KALAM tidak sepadan dengan foto (kira-kira 14–20% lebih besar), jadi ketinggian diukur daripada foto 1986 dengan tapak bangunan sebagai skala. Hasilnya: menara utara dan selatan kira-kira 26.6 m, menara timur dan barat kira-kira 21.6 m, dewan 40.7 × 30 m. Model kemudian dirender dari kedudukan kamera yang sama dan dibandingkan bersebelahan dengan foto asal. Foto rujukan tidak dimasukkan ke dalam repo atau video.

**Percanggahan sumber (tidak disebut dalam video):**

- Kapasiti: 2,000 atau 3,000 jemaah.
- Siapa yang menitahkan pembinaan: halaman Wikipedia yang sama menyebut Sultan Abu Bakar di satu tempat dan Sultan Ibrahim di tempat lain. Skrip mengikut pembukaan halaman itu (Sultan Abu Bakar).

**Anggaran:**

- Bangunan tambahan di timur, astaka, dewan berbumbung biru dan laluan berbumbung: tapak daripada peta, rupa dan tinggi daripada foto terkini.
- Foto 1986 menunjukkan satu anjung tambahan di hadapan salah satu hujung masjid. Tidak pasti hujung timur atau barat, jadi ia tidak dimodelkan.
- Tinggi kebanyakan bangunan bandar, pokok, kereta dan tiang lampu.
- Tiada sumber untuk warna lampu malam. Cahaya malam dan urutan ia menyala ialah reka bentuk sinematik.

## Suara, muzik dan bunyi

Suara: ElevenLabs v4, "Shahrul - Resonant Documentary Narrator" (`audio/vo_shahrul.mp3`, satu penjanaan, 461 aksara). Cap masa ElevenLabs lari sehingga kira-kira 0.14 s di sempadan ayat, jadi sempadan klip dibetulkan mengikut senyap sebenar dalam rakaman (`python/03b_sempadan_suara.py`).

Muzik asal dalam D minor ke F major, 92 denyut seminit, bergaya ghazal Johor: gambus bersendirian dan detik jam mekanikal semasa imbasan, kemudian harmonium, biola, gambus dan tabla. Bunyi drone dikira daripada pecutan laluan sebenar. Bunyi ombak selat dan kereta mengikut jaraknya dari drone. Semuanya disintesis dalam Python.

## Ujian

- Perlanggaran: 7,201 sampel laluan terhadap rupa bumi, bangunan, pokok, kereta dan 491,489 segi tiga model. Jarak terdekat 3.91 m (pokok, t = 49.4 s); had yang ditetapkan 2.5 m.
- Cahaya persekitaran dikira untuk setiap bingkai. Versi awal mengira pada langkah 0.04 jam dan cahaya senja melompat setiap kira-kira 8 bingkai.

- Video akhir: 1080x1920, 60.0 s, 1,800 bingkai pada 30 fps, 0 bingkai gagal dinyahkod, tiada bingkai beku, beza audio dan gambar 0 sampel pada empat titik, audio -14 LUFS.
- Audio disahkan dengan ukuran (kekuatan, kord setiap bar, klik dan ruang senyap), bukan dengan pendengaran. Pengecaman suara luar talian menangkap kesemua ayat, dalam rakaman asal dan dalam adunan penuh.

## Bina semula

```bash
npm install                       # three, mediabunny, fon
python3 python/03b_sempadan_suara.py  # sediakan WAV suara daripada MP3
python3 python/04_masa.py         # masa suara + kapsyen + penanda
node render.mjs laluan            # laluan drone dan kereta -> data/
python3 python/05_audio.py        # muzik, drone, ambien, adunan (perlu fdkaac)
node render.mjs langgar           # ujian perlanggaran
node render.mjs bingkai           # render bingkai bersih -> out/bingkai (boleh disambung semula)
node render.mjs kod               # letak kapsyen dan tajuk, kod segmen
node render.mjs gabung            # satukan jadi MP4
node render.mjs semak             # sahkan fail akhir
```

Jika suara ditukar: ganti `audio/vo_shahrul.mp3` dan `audio/vo_kata.json` (cap masa perkataan), jalankan `03b_sempadan_suara.py --baru` sekali, kemudian `04_masa.py` hingga `05_audio.py`, kemudian `kod` dan `gabung`. Bingkai 3D tidak perlu dirender semula.
