# Kempen Moh Solat — siri "10 Ayat al-Quran Tentang Solat"

| Poster | Tajuk | Ayat | Komposisi | Hasil render |
|---|---|---|---|---|
| 1/10 | Perintah mendirikan solat dan rukuk bersama | al-Baqarah 43 | `MohSolat01` | `out/moh-solat-01-albaqarah-43.mp4` |
| 2/10 | Memohon pertolongan dengan sabar dan solat | al-Baqarah 45 | `MohSolat02` | `out/moh-solat-02-albaqarah-45.mp4` |

**Menambah poster baharu:** tambah satu objek `Poster` dalam `src/content.ts` (tajuk, rujukan, ayat mengikut perkataan,
maksud, 4 nasihat bersumber) dan masukkan ke `POSTERS`; tambah bilangan perkataan ayat dalam `WORDS` di
`scripts/generate_audio.py`, jalankan `npm run audio`, kemudian render komposisi `MohSolatNN`.

Nasihat Poster 2/10: Surah al-Mu'minun 1–2 (khusyuk), hadis riwayat Abu Daud ("Wahai Bilal, dirikanlah solat…"),
Surah al-Baqarah 153 (sabar & solat), Surah ar-Ra'd 28 (hati tenang).

---

## Poster 1/10: Perintah mendirikan solat dan rukuk bersama

Video animasi + motion graphics, **65 saat, 1080×1920 (9:16), 30 fps, H.264 + AAC**, dibina dengan [Remotion](https://www.remotion.dev/).
Sumber: poster *Kempen Moh Solat – 10 Ayat al-Quran Tentang Solat (Poster 1/10)*, Surah al-Baqarah ayat 43.
Hasil render: `out/moh-solat-01-albaqarah-43.mp4`

| Babak | Masa | Kandungan | Animasi utama |
|---|---|---|---|
| 0 | 00:00–00:05 | Watak hos di kampung: "Assalamualaikum, warga Parit!" | Watak 2.5D (bernafas, bergoyang), belon dialog menaip, Ken Burns, kilatan peralihan |
| 1 | 00:05–00:11 | Logo Moh Solat + "KEMPEN MOH SOLAT" + tagline | Logo spring + putaran, cincin cahaya, huruf naik satu persatu |
| 2 | 00:11–00:16 | "10 Ayat al-Quran Tentang Solat" · Poster 1/10 · tajuk | Pil meluncur, lencana pop, banner melebar, perkataan naik |
| 3 | 00:16–00:29 | Ayat al-Baqarah 43 (rasm Uthmani) | Kad gerbang, perkataan muncul satu persatu (kanan→kiri), cahaya emas, garisan & rujukan |
| 4 | 00:29–00:37 | Maksud ayat | Kinetic typography + sapuan penanda emas pada kata kunci |
| 5 | 00:37–00:55 | 4 nasihat solat (4.5 s setiap satu) | Kad meluncur, nombor pop, ikon beranimasi, penunjuk kemajuan |
| 6 | 00:55–01:01 | "Hayati ayat, jaga solat, hidupkan jemaah." + ajakan ke masjid | Teks 3D (extrusion), watak masuk dari bawah: "Jom ke masjid!" |
| 7 | 01:01–01:05 | End card logo + watak | Logo spring, tagline, Kawasan Parit · Poster 1/10 |

Latar kekal: corak bintang 8 Islamik, sinar cahaya berputar, siluet masjid parallax, tanglung berayun, partikel emas.
Logo kecil + nama kempen kekal di atas (babak 2–6).

## Nasihat & sumber

1. **Jaga Waktu**: "Amalan yang paling dicintai Allah ialah solat pada waktunya." (HR al-Bukhari & Muslim)
2. **Hidupkan Jemaah**: "Solat berjemaah lebih afdal 27 darjat berbanding solat bersendirian." (HR al-Bukhari & Muslim)
3. **Ajak Keluarga**: Surah Taha, ayat 132
4. **Benteng Diri**: Surah al-'Ankabut, ayat 45

Semua teks (setiap poster) dalam `src/content.ts`; pemasaan dalam `src/timeline.ts`.

## Render

```bash
cd video-moh-solat-01
npm install
python3 -m pip install numpy scipy        # untuk audio sahaja
npm run audio                             # jana semula latar.wav & sfx.wav (pilihan)
npm run render:01                         # -> out/moh-solat-01-albaqarah-43.mp4
npm run render:02                         # -> out/moh-solat-02-albaqarah-45.mp4
# Tanpa internet untuk Chrome Headless Shell: tambah --browser-executable=/path/ke/chromium
```

## Aset

- **Logo Moh Solat**: dipotong daripada poster asal (`public/img/poster-asal.png` → `logo-moh-solat.png`).
- **Watak hos**: imej yang dibekalkan pengguna (`watak-asal.png`); watak dipisahkan daripada latar dengan rembg (`watak-hos.png`),
  latar kampung (`latar-kampung.jpg`) dipotong pada bahagian rumah kayu.
- **Audio**: pad ambien lembut (tanpa melodi/perkusi) + whoosh/chime, disintesis 100 % oleh `scripts/generate_audio.py`.
  Boleh dibisukan atau diganti dengan suara latar/bacaan ayat.
- **Fon** (SIL OFL): Amiri Quran (teks al-Quran), Playfair Display, Inter.
- Tiada suara latar (VO) disertakan.
