# Masjid Negeri Sultan Ahmad Shah, Kuantan: video FPV three.js

Video menegak 1080x1920, 60 saat, 30 fps. Setiap bingkai dilukis dengan three.js dan dikod (H.264) di dalam headless Chrome. **FFmpeg tidak digunakan.** Python hanya untuk data peta, muzik dan adunan audio.

Video akhir: `out/masjid-sultan-ahmad-fpv.mp4` (dengan suara Shahrul). Kapsyen mengikut cap masa perkataan sebenar.

**Nama:** video menggunakan nama yang diminta, "Sultan Ahmad Shah". Papan tanda di hadapan masjid menulis "Masjid Sultan Ahmad 1". Kedua-duanya merujuk masjid negeri yang sama, di sebelah Padang MBK 1.

## Jalan cerita

| Masa | Babak |
|---|---|
| 0–17.6 s | Imbasan 3D biru: rendah di atas Sungai Kuantan, melepasi Menara Kuantan 188, merentas bandar, melintas di antara menara dan kubah, lalu berpusing balik |
| 17.6–21 s | Gelombang cahaya bermula di masjid dan menukar semuanya kepada warna penuh, waktu pagi |
| 21–37.6 s | Drone mengelilingi masjid sambil naik melepasi hujung menara |
| 37.6–46.2 s | Masa bergerak dari pagi ke matahari terbenam |
| 46.4–60 s | Menjunam ke arah padang, berpusing balik, dan muka masjid menyala waktu malam |

Kedudukan matahari dikira untuk 23 September (ekuinoks), ketika matahari terbenam tepat di barat.

## Skrip suara

Skrip kali ini ialah kisah dua masjid pada satu tapak: masjid lama semasa imbasan biru, dan masjid hari ini muncul bersama gelombang cahaya.

> Di tapak ini dahulu, ada masjid zaman angkasa. / Kubahnya lima puluh meter, menaranya bagai roket... tapi bumbungnya selalu bocor. / Maka ia dirobohkan. / Lalu lahir yang baharu. *(gelombang cahaya)* / Masjid Negeri Pahang, Kuantan. / Empat menara setinggi lima puluh lima meter. / Kubahnya biru diraja, berjalin berlian putih. / Siang berlalu di Sungai Kuantan... dan Maghrib pun tiba. / Toleh sekali lagi. / Dahulu roket... kini cahaya.

## Fakta dan ukuran

| Perkara | Nilai | Sumber |
|---|---|---|
| Masjid lama | kubah geodesik 50 m, menara menyerupai roket, bumbung bocor, dirasmikan 28 Ogos 1964, dirobohkan 1992 | Wikipedia |
| Masjid sekarang | 1991–1993, DZJ Architect; dibuka semula 21 Oktober 1994 | Wikipedia |
| Nama | Sultan Ahmad al-Mu'azzam Shah (1836–1914), Sultan Pahang moden yang pertama | Wikipedia |
| Menara | empat, 180 kaki (kira-kira 55 m) | Mosqpedia |
| Keluasan | 20,000 m² | Mosqpedia |
| Menara Kuantan 188 | 188 m; bumbung 122 m; dek tinjau 92 m | Wikipedia |
| Koordinat | 3.8080° U, 103.3279° T | OpenStreetMap |
| 17,222 bangunan, jalan, sungai | poligon sebenar | Overture Maps / OpenStreetMap |
| Rupa bumi | DEM Terrarium | AWS Open Data |
| Warna tanah dan air | Sentinel-2 L2A, empat tarikh digabung (Jul dan Ogos 2025, Jun dan Ogos 2026) | Copernicus |

- Wikipedia, masjid: https://en.wikipedia.org/wiki/Sultan_Ahmad_Shah_Mosque
- Mosqpedia: https://mosqpedia.org/masajid/sultan-ahmad-1-state-mosque/
- Wikipedia, menara: https://en.wikipedia.org/wiki/Kuantan_188
- Foto rujukan: https://commons.wikimedia.org/wiki/Category:Sultan_Ahmad_Shah_State_Mosque

**Diukur daripada foto, bukan ukuran rasmi:** dua foto udara diselesaikan sebagai kamera terhadap tapak bangunan OSM. Hasilnya: dewan 45.3 m persegi, jejari kubah utama 9.1 m, puncak kubah kira-kira 40 m dari laman, empat kubah kecil berjejari 2.9 m. Garis luar kubah dipadankan pada 23 titik dengan baki paling besar 0.11 m. Tinggi menara yang diukur sepadan dengan 180 kaki dalam Mosqpedia. Model kemudian dirender dari kedudukan kamera yang sama dan dibandingkan bersebelahan dengan foto. Foto rujukan tidak dimasukkan ke dalam repo atau video.

**Percanggahan sumber (tidak disebut dalam video):**

- Wikipedia menyebut masjid lama dirobohkan pada 1992 tetapi masjid baharu dibina 1991–1993.
- Kapasiti: 8,000 dalam petikan carian, sekurang-kurangnya 10,000 dalam Mosqpedia.
- Rencana Wikipedia untuk Menara Kuantan 188 ditanda sebagai mungkin dijana AI.

**Anggaran:**

- Menara Kuantan 188 ialah bentuk ringkas berdasarkan ketinggian yang diterbitkan, kerana foto rujukannya tidak dapat dimuat turun.
- Merdeka Residensi ditunjukkan separuh siap (kira-kira 36 m), seperti dalam foto Mei 2024.
- Tinggi kebanyakan bangunan bandar, pokok, kereta dan tiang lampu. Wisma TM (16.5 m) juga anggaran.
- Model yang kelihatan semasa cerita masjid lama ialah masjid hari ini. Masjid lama tidak dimodelkan.
- Urutan lampu malam menyala ialah reka bentuk sinematik. Warna tingkap dan kubah waktu malam mengikut foto senja.

## Suara, muzik dan bunyi

Suara: ElevenLabs v4, "Shahrul - Resonant Documentary Narrator" (`audio/vo_shahrul.mp3`, satu penjanaan, 435 aksara). Cap masa ElevenLabs lari sedikit di sempadan ayat, jadi sempadan klip dibetulkan mengikut senyap sebenar dalam rakaman (`python/03b_sempadan_suara.py`).

Muzik asal dalam G minor ke B-flat major, 92 denyut seminit. Semasa imbasan: synth analog dan theremin gaya 1960-an, mengikut zaman masjid lama. Selepas gelombang cahaya, tema yang sama dimainkan gesekan bertali, koir dan vibrafon bersama rebana joget. Ada bunyi kecil yang mengikut kata: deruan roket, titisan air selepas "bocor" dan dentum rendah selepas "dirobohkan". Bunyi drone dikira daripada pecutan laluan sebenar. Bunyi sungai dan kereta mengikut jaraknya dari drone. Semuanya disintesis dalam Python.

## Ujian

- Perlanggaran: 7,201 sampel laluan terhadap rupa bumi, bangunan, pokok, kereta, Menara Kuantan 188 dan 494,512 segi tiga model. Jarak terdekat 4.55 m (bumbung bangunan, t = 5.8 s); had yang ditetapkan 2.5 m.
- Cahaya persekitaran berubah licin dari siang ke malam; tiada lompatan kecerahan antara bingkai.
- Video akhir: 1080x1920, 60.0 s, 1,800 bingkai pada 30 fps, 0 bingkai gagal dinyahkod, tiada bingkai beku (kecuali bingkai hitam terakhir), beza audio dan gambar 0 sampel pada empat titik, audio -14 LUFS.
- Audio disahkan dengan ukuran, bukan dengan pendengaran. Pengecaman suara luar talian menangkap kesemua ayat dalam rakaman asal dan dalam adunan penuh; "berjalin" dibaca "berjalan" dan "Sungai" dibaca "Sumai" oleh alat itu.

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
