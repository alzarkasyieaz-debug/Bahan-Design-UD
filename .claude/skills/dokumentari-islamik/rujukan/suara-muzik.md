# Suara, muzik dan adunan

## Suara Shahrul

| Tetapan | Nilai |
|---|---|
| Suara | "Shahrul - Resonant Documentary Narrator", `3wAdeKitQJn7okqCfJjb` (cari "Shahrul" dalam senarai suara untuk mengesahkan ia masih ada) |
| Model | `eleven_v4`, `{"language_code": "ms"}` |
| Bilangan | `generations_count: 1` |
| Kos | 1 kredit setiap aksara: Jabal Nur 60 s = 654, Badar 120 s = 1,368 |

1. Semak baki kredit, kemudian anggar kos (`estimate_only: true`). Jika baki tidak cukup, beritahu pengguna sebelum meneruskan.
2. Jana seluruh skrip dalam satu rakaman supaya nadanya sekata. Jangan ulang panggilan untuk "cuba lagi": setiap panggilan dikenakan kredit.
3. Dapatkan masa setiap perkataan daripada rakaman (contohnya `faster-whisper` dengan `word_timestamps=True`), dan bandingkan perkataan yang didengar dengan skrip.

**Lesen.** Pelan percuma ElevenLabs tidak membenarkan kegunaan komersial dan memerlukan kredit "ElevenLabs". Beritahu pengguna jika video itu untuk iklan, pakej atau kerja klien.

### Menulis skrip

Contoh lengkap yang diluluskan: `acuan/suara/skrip-elevenlabs.txt`.

- Nombor dieja: "tiga ratus tiga belas", "tahun kedua Hijrah".
- "sallallahu alaihi wasallam" dieja penuh.
- `[pause]` dan baris kosong antara babak.
- Tag nada: `[confident documentary tone]` pada pembuka, `[dramatically]` pada kemuncak, `[softly]` pada malam atau doa, `[solemnly]` pada terjemahan ayat (dimulakan "Firman Allah:"), `[warmly]` pada penutup.

### `suara/narasi.json`

```json
{
  "rakaman": "rakaman/shahrul.mp3",
  "tanpa_muzik": [[87.5, 100.0]],
  "ayat": [
    {"syot": 1, "mula": 1.60, "dari": 0.03, "hingga": 6.94, "aras": -15.0, "ucapan": "Di lembah inilah, tujuh belas Ramadan, ...",
     "kapsyen": [[0.03, "Di lembah inilah"], [1.34, "*17 Ramadan*, tahun kedua Hijrah"]]}
  ]
}
```

`mula` = saat dalam video. `dari`, `hingga` dan masa kapsyen = saat dalam rakaman. `aras` = -15 LUFS, atau -16 untuk ayat. Jarak antara ayat sekurang-kurangnya .5 s; ayat pertama bermula 1-1.6 s selepas video bermula.

## Muzik

Ciptaan asal setiap video, disusun dalam `suara/muzik.py`.

- Alat: koir tanpa kata (FluidR3 GM, program 52, 53 dan 91), rebana, dram bingkai. Tiada alat bertali, tiup atau dram moden.
- 96 BPM. Warna maqam Hijaz pada D untuk perjalanan dan ketegangan; D major untuk Madinah, pertolongan Allah dan penutup.
- Bentuk: pembuka terbuka, denyut vokal rendah untuk perjalanan, lapang untuk "hari ini", memuncak pada fakta terbesar, hampir kosong pada malam, senyap untuk ayat, kembali lembut, penutup luas.
- Dentuman besar diletakkan dalam celah antara ayat, bukan di atas perkataan.
- Suasana mengikut babak: angin padang pasir, burung pada waktu pagi, hujan, bunyi bandar yang jauh.

Setiap kumpulan disimpan sebagai satu WAV 48 kHz stereo sepanjang video. `latar`, `fx` dan `dentum` ialah suasana; yang lain ialah muzik.

## Adunan yang dikunci

`skrip/adun_dokumentari.py` mengerjakan semuanya. Nilainya:

| Bahagian | Nilai |
|---|---|
| Suara | Kering, mono di tengah, tiada gema. Dengung 165 Hz -4.4 dB, 320 Hz -1.6 dB, 650 Hz +2.2 dB, 3 kHz +.6 dB; mampatan 1.5:1; desis dijinakkan |
| Warna suara | Rakaman baharu dipadankan dengan suara yang diluluskan pada 18 jalur nada |
| Muzik ketika bercakap | 12 LU di bawah suara; hanya jalur pertuturan ditekan penuh |
| Muzik antara ayat | Sekitar -22 LUFS, turun 12 dB sesaat dan naik 2.4 dB sesaat |
| Suasana | -32 LUFS sepanjang babak, 6 dB lebih perlahan ketika ayat |
| Akhir | -15 LUFS, puncak -1.6 dBTP, pudar 1.6 s |

## Had `semak_gaya.py`

Had datang daripada video yang diluluskan. Versi yang ditolak pengguna gagal sembilan ujian, dan versi yang diluluskan lulus semuanya.

| Jika gagal | Semak |
|---|---|
| Gaung atau SRMR | Gema pada suara, atau rakaman yang memang bergema: jana semula |
| Warna suara | Suara selain Shahrul: ukur semula `SAH` daripada rakaman yang pengguna luluskan |
| Lonjakan atau latar kuat dalam jeda | Dentuman atau kord kuat dalam celah ayat: rendahkan dalam `muzik.py` |
| Bunyi suasana | Tiada `latar.wav`, atau `latar.wav` hampir senyap pada babak itu |
| Muzik ketika ayat | `tanpa_muzik` tidak meliputi seluruh waktu ayat dipaparkan |
| Kapsyen | Pecahkan frasa, atau panjangkan jeda |
