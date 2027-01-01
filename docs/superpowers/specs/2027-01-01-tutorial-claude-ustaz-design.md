# Video tutorial Claude oleh Ustaz Designer: reka bentuk ringkas

**Status:** arah tuju diluluskan pengguna pada 1 Januari 2027. Avatar Canva diluluskan; skrip dan suara boleh diubah selepas semakan video pertama.

## Tujuan
Video tutorial BM dengan gaya seperti reel rujukan (avatar kartun 3D bercakap, panel grafik, kapsyen),
tetapi dengan watak dan nama Zulhafeez Ahmad Zahidi, Ustaz Designer.
Andaian: untuk menonjolkan beliau sebagai trainer AI.

## Hasil
- MP4 1920x1080, 30 fps, 3 hingga 4 minit, H.264 + AAC, kapsyen BM.
- Warna navy dan emas. Nama penuh di awal, @UstazDesigner di penutup.
- Babak: pengenalan, tetapan, arahan, skill, sambungan, penutup (`video-tutorial-claude-ustaz/skrip/skrip.json`).

## Kekangan
- Skrip, contoh, grafik dan avatar video rujukan tidak disalin. Tiada dakwaan "lebih hebat daripada 99% pengguna".
- Langkah dalam Claude ikut code.claude.com/docs. Nama menu pada skrin mesti disemak dalam aplikasi sebelum render akhir.
- Avatar kartun sahaja; gambar sebenar tidak diubah.
- Tiada nombor telefon, e-mel atau alamat.
- Hasil Artlist pelan percuma tidak boleh dimuat turun, jadi tidak digunakan dalam video.

## Pendekatan
1. **Remotion + avatar animasi setempat (dipilih):** tiada kos setiap minit; gerakan mulut lebih ringkas.
   Satu imej asas, lima bentuk mulut yang dilentur (bibir, gigi, lidah, rahang) dan kelipan mata, dipacu masa sebenar setiap bunyi dalam suara.
2. Lip-sync AI berbayar (HeyGen atau setara): paling hampir dengan rujukan, perlukan kredit.
3. Gambar statik tanpa gerakan mulut: paling mudah, tetapi hilang gaya rujukan.

## Suara
ElevenLabs "Shahrul - Resonant Documentary Narrator" (`eleven_v4`, dipilih pengguna), disimpan dalam `narasi/`. Versi pertama menggunakan Edge TTS `ms-MY-OsmanNeural`.

Lip-sync AI ElevenLabs disemak atas permintaan pengguna supaya bibir nampak lebih nyata: seluruh video perlukan kira-kira 61,000 kredit, melebihi pelan Starter.
Jadi gerak bibir dibina sendiri: masa setiap bunyi diukur daripada audio, kemudian mulut dilentur mengikut bunyi itu.

## Avatar
Dijana semula dalam Canva (diluluskan pengguna pada 1 Januari 2027): satu imej asas dan lima suntingan ekspresi.
