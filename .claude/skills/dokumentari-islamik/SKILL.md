---
name: dokumentari-islamik
description: Use when the user names the style "Dokumentari Islamik" (gaya video yang dikunci), asks for a video "macam video Badar", or wants a 3D documentary about Islamic history or holy places with drone views, Shahrul's voice and Bahasa Melayu captions. Also use when re-mixing, captioning or checking a video made in this style.
---

# Dokumentari Islamik

Gaya yang dikunci pengguna pada 28 Disember 2026 daripada video *Badar al-Kubra* (120 saat). **Topik berubah, gaya tidak.** Salin projek acuan, tukar kandungannya, dan hantar hanya selepas `semak_gaya.py` mencetak `SEMUA LULUS`.

Buka `contoh/kad-gaya.jpg` dan `contoh/bingkai.jpg` dahulu: itulah rupa yang diluluskan.

## Yang kekal dan yang berubah

| | Kekal | Berubah mengikut topik |
|---|---|---|
| Rupa | Dunia 3D Blender daripada data peta sebenar, dron yang sentiasa bergerak, cahaya mengikut waktu | Tempat, model, laluan dron |
| Struktur | Pembuka 10 s dengan tajuk besar, babak 5-15 s, ayat al-Quran, penutup 10 s; setiap potongan pada bar (2.5 s) | Bilangan babak |
| Teks | Cinzel, Inter, Amiri Quran; emas, krim, perak di atas biru malam; kedudukan dan gerakannya | Perkataan |
| Kapsyen | Sebaris di bawah tengah, kata kunci emas, muncul bersama suara | Perkataan |
| Suara | Shahrul (ElevenLabs), nada dokumentari, kering dan dekat | Skrip |
| Muzik | Koir tanpa kata, rebana, dram bingkai, 96 BPM, 12 LU di bawah suara | Susunan lagu |
| Fail | 1920x1080, 24 fps, H.264 + AAC, -15 LUFS, bawah 95 MB | Tajuk |

Jika tidak dinyatakan: 16:9, 60 saat, suara Shahrul, kapsyen Bahasa Melayu.

Jika pengguna meminta sesuatu yang lain (tanpa suara, nisbah lain, suara lain), ikut permintaan itu dan kekalkan yang selebihnya. Gaya ini diuji pada 16:9 sahaja. Untuk nisbah lain, susun semula kedudukan teks dan tunjukkan satu bingkai sebelum render penuh.

## Langkah

`G` ialah folder kemahiran ini.

```bash
cp -r "$G/acuan" video-<topik>-3d && cd video-<topik>-3d && mkdir -p kerja out suara/rakaman data/olah
```

Acuan ialah projek Badar yang lengkap (tanpa data peta, rakaman suara dan video). Tukar kandungannya, kekalkan enjinnya. Senarai apa yang ditukar dalam setiap fail ada di hujung `rujukan/visual.md`.

1. **Fakta.** Cari sumber bagi setiap nama, tarikh, bilangan dan jarak, dan catat pautannya untuk README.
2. **Skrip.** 70-95 perkataan seminit video (60 s: kira-kira 80; 120 s: kira-kira 165). Ayat pendek, satu idea setiap ayat. Contoh yang diluluskan: `suara/skrip-elevenlabs.txt`.
3. **Suara.** Ikut `rujukan/suara-muzik.md`. Semak baki kredit sebelum menjana.
4. **Masa.** Isi `suara/narasi.json`: keratan rakaman, masa mula, kapsyen, dan `tanpa_muzik` untuk waktu ayat dipaparkan.
5. **Babak.** Tulis jadual syot dalam `blender/kamera.py`, model dalam `blender/`, dan blok `TUKAR` dalam `gabung.py`. Data peta yang sudah diolah disimpan dalam `data/olah/`. Pilih cahaya, gred dan gerakan daripada `rujukan/visual.md`.
6. **Teks skrin.** Isi `kandungan.json`, kemudian lukis. Betulkan setiap amaran `!!`.
   ```bash
   node skrip/teks_dokumentari.mjs kandungan.json suara/narasi.json kerja/teks
   ```
7. **Muzik dan adunan.** Gubah lagu dalam `suara/muzik.py`; apa yang ditukar disenaraikan di atas fail itu.
   ```bash
   python suara/muzik.py kerja/stem && python skrip/adun_dokumentari.py suara/narasi.json kerja/stem kerja/adunan.wav
   ```
8. **Gambar.** Cuba satu bingkai setiap babak dalam folder berasingan dan bandingkan dengan `contoh/bingkai.jpg`. Pilih bingkai di luar peralihan larut. Selepas rupanya betul, render semua set dalam `SHOTS`.
   ```bash
   python blender/render.py --set <set> --frames 100,400 --out kerja/cuba --w 1920 --spp 2 --threads 4 --dalam 1
   KERJA=2 python gabung.py kerja/cuba kerja/teks - - --cuba 100,400 kerja/cuba/siap

   python blender/render.py --set <set> --out kerja/kunci --w 1920 --spp 2 --threads 4 --dalam 1 --halus 0
   KERJA=4 python gabung.py kerja/kunci kerja/teks kerja/adunan.wav out/<nama>.mp4
   ```
   `render.py` melangkau bingkai yang sudah ada. Jika sesuatu babak diubah, padam kuncinya (`kerja/kunci/s<nn>_*`) sebelum merender semula.
9. **Semak.** Mesti `SEMUA LULUS`. Lihat juga sekurang-kurangnya satu bingkai setiap babak dengan mata.
   ```bash
   python skrip/semak_gaya.py suara/narasi.json kerja/adunan.wav out/<nama>.mp4
   ```
10. **Serah.** Hantar MP4 dan simpan projek (`kerja/` dan `data/olah/` tidak disimpan). README mengandungi: jadual syot, narasi, ayat dan sumbernya, fakta dan sumber, tafsiran kreatif, kredit data, lesen suara, cara bina semula.

Untuk video tanpa suara, langkau langkah 3 dan kosongkan `suara/narasi.json`; arahan lain sama. Tulis masa terus sebagai nombor (tiada `saat(...)`), dan letak pesanan penutup dalam `khas`.

```json
{"rakaman": "", "ayat": [], "tanpa_muzik": [[47.9, 52.4]]}
```

Untuk membaiki audio video lama sahaja, adun semula stemnya (langkah 7), gantikan audio dalam MP4 tanpa mengekod semula gambar (`-c:v copy`), kemudian semak (langkah 9).

Keperluan: Python 3.13, Node.js dengan Playwright, ffmpeg, FluidSynth (`apt install fluidsynth fluid-soundfont-gm`), dan
`pip install bpy==5.3.1 numpy scipy shapely opencv-python-headless scikit-image mido pyproj rasterio pyarrow numba`. Badar (120 s) mengambil 75 minit render dan 20 minit penggabungan pada CPU 4 teras.

## Adab

- Rasulullah ﷺ, para sahabat dan malaikat tidak digambarkan dalam apa-apa bentuk. Manusia diwakili penanda cahaya, angka atau kesan seperti pelita dan garis laluan.
- Setiap kali Rasulullah disebut: ﷺ pada teks, "sallallahu alaihi wasallam" dalam suara.
- Ayat al-Quran dan terjemahannya disalin daripada sumber (Quran.com, terjemahan Abdullah Muhammad Basmeih) dan disemak huruf demi huruf, bukan ditulis daripada ingatan. Paparkan surah dan nombor ayat.
- Suara AI membaca terjemahan sahaja. Bacaan Arab, azan dan bacaan al-Quran tidak dijana dan tidak dijadikan muzik.
- Muzik senyap sepenuhnya ketika ayat dipaparkan; hanya angin perlahan yang tinggal.
- Riwayat yang berbeza ditulis "kira-kira" atau "±". Bahagian yang ditafsirkan dinyatakan pada nota penutup dan dalam README.
- Cadangkan ustaz atau pihak berautoriti menyemak sebelum video diterbitkan.

## Kesilapan yang pernah berlaku

| Kesilapan | Akibat | Cara yang betul |
|---|---|---|
| Menambah gema pada suara supaya terdengar megah | Pengguna menolak video itu: "bergaung, tak blend" | Suara kekal kering; adun dengan `adun_dokumentari.py` |
| Muzik melompat naik setiap kali suara berhenti | Suara terasa ditampal di atas video | Muzik antara ayat kekal pada -22 LUFS dan naik 2.4 dB sesaat |
| Mematikan angin dan burung ketika narasi | Suara terpisah daripada gambar | Suasana kekal kira-kira 17 LU di bawah suara |
| Memakai pelaras nada lama pada rakaman baharu | Warna suara berubah antara video | Skrip memadankan setiap rakaman dengan suara yang diluluskan |
| Menganggap paras bunyi yang betul bermakna audio sudah elok | Gema terlepas ke tangan pengguna | Jalankan semua ujian dalam `semak_gaya.py` |

## Fail

| Fail | Kegunaan |
|---|---|
| `rujukan/visual.md` | Cahaya, gred, kamera, kedudukan teks, gerakan, dan bahagian kod yang perlu ditukar |
| `rujukan/suara-muzik.md` | Tetapan Shahrul, lesen, penulisan skrip, muzik, nilai adunan |
| `contoh/kad-gaya.jpg`, `contoh/bingkai.jpg` | Kad gaya, dan 12 bingkai daripada video yang diluluskan |
| `acuan/` | Projek permulaan. Tanpa perubahan, ia menghasilkan semula video Badar yang diluluskan: 152 bingkai sampel, semua teks dan semua audio diuji sama tepat |

Jika pengguna mengubah gaya ini, ubah acuan dan rujukannya, jalankan semula semakan, dan catat tarikhnya di atas.
