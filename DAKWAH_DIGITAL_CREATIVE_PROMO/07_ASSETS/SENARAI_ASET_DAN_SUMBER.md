# Senarai Aset & Sumber Video

## Bahan daripada Google Drive (folder pemilik projek) — semua 7 fail diakses
| Fail | Jenis | Diperiksa | Digunakan untuk |
|---|---|---|---|
| `Proposal_Dakwah_Digital_Creative.pdf` | PDF 16 ms. | Dibaca penuh | Mesej utama asal (kini ditukar atas arahan pemilik), SOP 2 bahan, skop, skop & bilangan video pakej (harga kini mengikut kemas kini pemilik: RM250/RM450/RM750/RM1,000, Percubaan RM150), had link/jam, tagline “Ilmu disampaikan. Dakwah diperluaskan.”, “Anda berdakwah. Kami uruskan kandungan digital.” |
| `Poster Dakwah Digital Hijau Emas.png` | PNG 1024×1536 | Dilihat | **Logo rasmi** (diekstrak tanpa latar → `img/ud-logo.png`), slogan korporat, palet warna zamrud–emas (poster tidak dipaparkan dalam video kerana harga/mesej lama) |
| `7499c446-ca58-4ffc-b201-c096a5f1e426.MP4` (ditambah kemudian) | 720×1280, 30 fps, 114.1 s | ffprobe + semakan bingkai | **Pembukaan/hook** (00:02.4–00:04.6 & 00:13.3–00:15.7, di-upscale ke 1080×1920), thumbnail, dan **Showcase 07 — Social Media Branding** (00:18.5–00:22.9) |
| `Kuliah Dhuha .mp4` (folder Drive lain, dipilih pemilik) | 432×768, 29.97 fps, 61:17 | ffprobe + semakan bingkai | **Showcase 07 — skrin kanan** (45:56.0–46:00.4, crop & upscale ke 1080×1920, tanpa audio) |
| `nakseeheart-ketenangan-termahal-v4.mp4` (ditambah kemudian) | 1080×1920, 30 fps, 48.4 s | ffprobe + semakan bingkai | **Showcase 06 — Motion Infografik** (00:09.0–00:13.4); **Showcase 07 — Social Media Branding** (kad penutup 00:41.0–00:45.4) |
| `KULIAH_27_BERHALA_SUWA_DIRUNTUH_PENJAGANYA_MASUK_ISLAM.mp4` | 1080×1920, 30 fps, 102.7 s | ffprobe + transkripsi + semakan bingkai | Showcase 05 (01:27.4–01:32.4), Showcase 06 (00:00.2–00:05.2 & 01:38.0–01:42.5), thumbnail |
| `KULIAH_36_ZIARAH_MALAIKAT_DOAKAN_SEPANJANG_JALAN.mp4` | 1080×1920, 30 fps, 113.1 s | ffprobe + transkripsi + semakan bingkai | Penutup (00:30–00:35), Showcase 01 (01:00.3–01:05.2), Showcase 06 (00:01–00:05.5), thumbnail |
| `UMRAH_MASTERCLASS_FINAL_1080P.mp4` | 1920×1080, 30 fps, 386.1 s | ffprobe + transkripsi + semakan bingkai | Babak 2 (00:40–00:46), Showcase 02 (00:04.5–00:09.2), 03 (00:17.8–00:22.5), 04 (03:23.8–03:29.0) |

Semua petikan dipaparkan **tanpa audio** (mengikut arahan pemilik). Wajah, teks dan suntingan asal tidak diubah; hanya
dipotong, diskala dan dipaparkan dalam bingkai mockup. Nama penceramah yang kelihatan hanyalah yang sudah ada dalam video asal.
**Tiada** testimoni, statistik tontonan, nama pelanggan atau pencapaian direka.

## Tiada dalam Google Drive (tidak direka)
- Nombor WhatsApp, laman web, QR code, e-mel → **tidak dimasukkan**. End card hanya “HUBUNGI KAMI SEKARANG”.
  Tambah dalam `src/scenes/S8Closing.tsx` (komponen `EndCard`) apabila maklumat disahkan.
- Fail logo vektor/PNG resolusi tinggi → logo diekstrak daripada poster (resolusi terhad, ±1780 px lebar). Gantikan `public/img/ud-logo.png` dengan fail rasmi jika ada.
- Rakaman mentah (sebelum suntingan) → perbandingan *before/after* sebenar tidak dapat dibuat; babak 1–2 menggunakan rakaman sebenar yang digelapkan + grafik timeline sebagai gambaran.
- Contoh khusus B-roll sinematik / podcast / 3D typography tidak tersedia secara berasingan → 7 showcase dipetakan kepada 4 video hasil kerja sedia ada (lihat storyboard).
- Muzik yang diluluskan pemilik → tiada; muzik disintesis sendiri.

## Aset yang dijana dalam projek ini
| Aset | Sumber / lesen |
|---|---|
| `public/audio/music.wav` | Disintesis 100% oleh `scripts/generate_audio.py` (pad, piano, sub bass, dram lembut; tiada vokal; tiada sampel luar) |
| `public/audio/sfx.wav` | Disintesis 100% (impact, whoosh, klik, notifikasi, pop, riser, shimmer) |
| `public/audio/vo/*.wav` | Microsoft Edge TTS `ms-MY-OsmanNeural` (suara sintetik, bukan klon). **Semak terma penggunaan komersial**; untuk iklan berbayar disyorkan rakaman pelakon suara atau Azure AI Speech berlesen |
| Fon Montserrat (teks grafik), **Cinzel (subtitle sahaja, atas arahan pemilik)**, Amiri (teks Arab) | SIL Open Font License 1.1 (pakej `@fontsource`) |
| Ikon | Dilukis sendiri dalam SVG (`src/components/Icons.tsx`) |
| Mockup telefon/skrin, corak geometri, partikel | Dilukis dalam kod (tiada aset pihak ketiga) |
