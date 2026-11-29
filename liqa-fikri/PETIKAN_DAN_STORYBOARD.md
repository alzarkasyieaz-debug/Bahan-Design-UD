# LIQA' FIKRI — PAS KAWASAN PARIT · Petikan & Storyboard (PREVIEW)

**Maklumat program (daripada poster `assets/photos/p26.jpg`)**
- Tajuk: *Penyatuan Ummah: Apa Peranan Kita?*
- Penceramah: YB Tuan Hj Muhammad Fawwaz Bin Mohamad Jan (Ahli Parlimen Permatang Pauh, Pulau Pinang) · YB Ustaz Muhammad Ismi Mat Taib (YDP PAS Kawasan Parit)
- 29/11/2026 (Ahad), 7.00 malam · Pondok Pengajian Safinatunnaja, Kg Pendiat, Bota

## Inventori bahan (37 fail)
| Jenis | Bil | Catatan |
|---|---|---|
| Gambar | 26 (p01–p26) | p06 & p07 pendua (satu dibuang); p26 = poster |
| Video | 11 (v01–v11) | Semua 360×640 (resolusi rendah), 30–60 fps, audio stereo 48 kHz, jumlah ±101 s |

Klip yang mengandungi **ucapan jelas**: v02, v04, v07, v09 (penceramah); v08, v10 (pengacara: tidak digunakan). Klip lain hanya bunyi suasana/nyanyian.

## Petikan ucapan sebenar (transkrip Whisper large-v3)
| # | Sumber | Timecode sumber | Masa dalam video | Petikan | Status |
|---|---|---|---|---|---|
| 1 | v02.mp4 | 00:00.64 – 00:03.20 | 00:17.3 – 00:20.0 | "Ini adalah satu program yang sangat mustahak." | Jelas |
| 2 | v09.mp4 | 00:00.00 – 00:09.36 | 00:20.0 – 00:29.5 | "…yang sangat perlu dan penting ketika ini, kerana sekarang kita sedang berhadapan dengan satu daripada perkara besar." | Jelas (bermula pertengahan ayat) |
| 3 | v07.mp4 | 00:02.76 – 00:05.98 | 00:33.2 – 00:36.5 | "Allah Ta'ala beritahu kepada kita: Taatlah pada Allah dan Rasul-Nya." | Jelas |
| 4 | v04.mp4 | 00:00.00 – 00:05.56 | 01:02.0 – 01:07.8 | "Bahawa matlamat perjuangan kita ni bukan yang lain, hanya …" | **Perkataan terakhir tidak jelas** (rakaman terpotong) — perlu disahkan |

**Pengenalan penceramah dalam lower third** dibuat melalui padanan visual dengan poster (v02 = kopiah putih, jubah coklat → YB Tuan Hj Muhammad Fawwaz; v04 = songkok hitam → YB Ustaz Muhammad Ismi). **Perlu disahkan.**

## Storyboard
| Masa | Visual | Audio | Teks / Motion |
|---|---|---|---|
| 0–7 | Hitam → v05 (dewan, slow-mo 0.75×) | Impact, riser, pad, ambient | "LIQA' FIKRI" emas 3D + light sweep · "PAS KAWASAN PARIT" · sinar volumetrik + partikel |
| 7–17 | p23 (2.5D parallax), v08, p01, v03, p08 | Piano + strings | "Ilmu. Tarbiyyah. Muhasabah." · Kad maklumat: Tajuk, tarikh, tempat |
| 17–32 | v02 (Fawwaz) → v09 → p13 → p06 → v01 | Petikan 1 & 2 (J-cut ke b-roll), muzik di-duck −13 dB | Lower third · MUSTAHAK · PENTING · PERKARA BESAR · subtitle perkataan-demi-perkataan |
| 32–48 | v07 → p03 (L-cut) → p17 → v10 → p21 | Petikan 3, kemudian muzik reflektif | TAATLAH · "Penyatuan Ummah — Apa peranan kita?" |
| 48–62 | v06, v11, p11, p24 | Ambient lokasi + muzik | UKHUWAH · "Bersatu dalam fikrah, bersaudara kerana Allah." (teks editorial, bukan petikan) |
| 62–80 | v04 (Ismi) → p25 → p12 wide | Petikan 4, impact, resolve | Lower third · MATLAMAT PERJUANGAN · tajuk penutup · "Sebuah Ruang Ilmu dan Muhasabah" · tarikh & tempat · fade out |

## Audio
- Muzik latar: **asli, disintesis dalam kod** (`audio.py`): ambient piano, strings, pad, deep bass, D minor. Tiada isu hak cipta.
- SFX: impact, whoosh, riser, soft hit, juga disintesis.
- Ucapan: highpass/lowpass, `afftdn` noise reduction, EQ kejelasan, compressor, normalisasi. Ducking −13 dB. Master −14 LUFS / −1.5 dBTP.
- Suara MC (v08, v10) dimatikan.

## Batasan
- Video sumber 360×640: dalam render 1080×1920 ia di-upscale (Lanczos + sharpen), jadi kurang tajam berbanding gambar.
- Teks 3D ialah simulasi 2.5D (extrusion berlapis + bevel + light sweep), bukan enjin 3D.
- Logo rasmi tidak dibekalkan sebagai fail berasingan, jadi tiada logo reveal.
