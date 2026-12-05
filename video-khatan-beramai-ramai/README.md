# Video Sinematik Komuniti — Program Khatan Beramai-ramai

**Lokasi:** Masjid Bandar Universiti, Seri Iskandar
**Watak utama:** YB Ustaz Ismi, Ahli Parlimen Parit
**Durasi akhir:** 2:10.3 (0.8 s frame cover + 129.5 s edit), 30 fps
**Tajuk cadangan:** *HADIR BUKAN SEKADAR MERASMIKAN, TETAPI MENYANTUNI DENGAN HATI.*

> MP4 akhir **tidak** disimpan dalam repo ini (repo awam; video memaparkan kanak-kanak).
> Fail MP4 diserahkan terus kepada pemilik. Footage asal kekal di Google Drive.

## Deliverables

| Fail | Spesifikasi | Status |
|---|---|---|
| `KhatanBeramai_YBUstazIsmi_9x16.mp4` | 1080×1920, H.264 High, AAC 48 kHz stereo, -14 LUFS | Dirender & disemak |
| `KhatanBeramai_YBUstazIsmi_16x9.mp4` | 1920×1080, H.264 High, AAC 48 kHz stereo, -14 LUFS | Dirender & disemak |
| `cover_portrait.jpg` | 1080×1920 — cover TikTok / Reels / Shorts | Siap |
| `cover_feed.jpg` | 1080×1350 — cover FB / IG feed | Siap |
| `cover_youtube_1280x720.jpg` / `cover_landscape.jpg` | Thumbnail YouTube / FB (16:9) | Siap |
| `docs/subtitle_BM.srt` | Sari kata BM untuk dialog asal (IMG_5145) | Draf, perlu semakan telinga |
| `scripts/` | Enjin render (Python + FFmpeg): EDL, grade, tipografi 3D, muzik | Boleh dijana semula |

## 1. Inventori & analisis footage (diperiksa dengan ffprobe + transkripsi Whisper)

| Fail | Durasi | Format | Kandungan | Keputusan |
|---|---|---|---|---|
| IMG_5041.MOV | 10.0 s | 4K potret, 30 fps | Ketibaan YB di anjung masjid, bersalaman dengan jemaah | Guna 0:00–0:05.3, slow-mo 0.8×, audio mute |
| IMG_5087.MOV | 18.3 s | 4K potret, 29.97 fps | YB menyapa ibu bapa & menunduk menyantuni peserta yang berbaring | Guna 0:06.6–0:16.2, audio asal rendah (ambient) |
| IMG_5145.MOV | 15.7 s | 4K potret, 29.97 fps | YB menyerahkan beg kepada seorang ibu bagi peserta yang keluarganya tiada | **Guna penuh, audio asal + sari kata** (momen dialog terbaik) |
| IMG_5235.MOV | 1.1 s | 4K potret | Klip terlalu pendek, kabur | Ditolak |
| 34 foto JPG | — | 2066×3672 / 3024×4032 | Bersalaman, penyerahan beg galas, senyuman, YB mengusap kepala peserta | 33 digunakan |

**Penemuan penting:** rakaman **tidak mengandungi ucapan, nasihat atau ucapan penghargaan formal YB**.
Audio hanyalah perbualan spontan pendek. Oleh itu Segmen 3 tidak menggunakan petikan YB;
semua tulisan besar di dalam video ialah **mesej editorial**, bukan petikan (tiada tanda petik, tiada atribusi).
Jika ada rakaman ucapan YB, hantar dan Segmen 3 boleh diganti dengan petikan sebenar + kinetic typography disegerakkan.

### Transkrip (Whisper medium, auto — perlu disemak)
- **IMG_5145** (keyakinan tinggi): "…Ini mana keluarganya, tak ada? Keluarganya tak ada? … Ikut pergi sekali. … Saya tinggalkan… tinggalkan di sini. Sekarang takut lupa… Nanti beritahu dia orang, saya dah bagi, ya."
- **IMG_5087** (keyakinan rendah, bising): "Dah? Belum? Dah. Sudah. … Alhamdulillah…" — tidak disarikatakan; digunakan sebagai bunyi suasana.
- **IMG_5041**: hampir tiada dialog jelas — dimute.

## 2. Struktur penceritaan (masa output)

| Masa | Segmen | Visual | Audio | Teks / grafik |
|---|---|---|---|---|
| 0:00–0:11 | Opening Hook | 5191 (YB ketawa bersama peserta berkaca mata), 5208, 5101, 5099 | Piano lembut masuk | Tajuk 3D: DEKAT DENGAN RAKYAT, / MESRA DENGAN / GENERASI MASA DEPAN + Program & lokasi |
| 0:11–0:33 | 01 Menyantuni Masyarakat | Video ketibaan 5041 (slow-mo), bersalaman 5042/5044/5043, bersama keluarga 5054/5057/5058 | Strings masuk | Label bab, lower third YB USTAZ ISMI · Ahli Parlimen Parit |
| 0:32–1:10 | 02 Momen Mesra & Spontan | Video 5087 (menyantuni peserta berbaring), siri 5088–5091 (peserta melutut menerima beg), **video 5145 dengan dialog asal**, 5188/5189 | Muzik di-duck: −5 dB (5087), −15 dB (5145) | Sari kata BM 0:53–1:05 |
| 1:09–1:39 | 03 Nilai Sebuah Kehadiran | 5179 & 5178 (YB mengusap kepala peserta), bapa & anak 5203/5205/5206, 5224–5226 | Puncak emosi muzik + melodi | Kinetic editorial 3D: HADIR / BUKAN SEKADAR MERASMIKAN, → TETAPI / MENYANTUNI / DENGAN HATI. |
| 1:39–2:09 | 04 Penghargaan & Penutup | Penyerahan beg 5093/5096/5098, bersalaman 5214/5215, 5204, **5192 (YB tersenyum bersama peserta)**, 5207 | Resolve, fade out | Mesej penutup editorial + kad identiti YB USTAZ ISMI · Ahli Parlimen Parit |

EDL lengkap (frame-accurate) ada dalam `scripts/timeline.py`.

## 3. Cover / thumbnail

Foto terpilih: **IMG_5191** — YB ketawa mesra sambil menyerahkan beg kepada peserta berkaca mata (ekspresi paling spontan & hangat).
Teks cover: **HADIR** / BUKAN SEKADAR MERASMIKAN, / TETAPI MENYANTUNI / DENGAN HATI + badge YB USTAZ ISMI · Ahli Parlimen Parit + program & lokasi.
Cover juga dimasukkan ke dalam video: dipaparkan 0.8 s pada permulaan (dissolve 0.4 s ke edit) supaya platform boleh memilihnya sebagai thumbnail, dan dibenam sebagai cover art MP4. Audio dianjak 0.8 s mengikutnya — sari kata SRT perlu dianjak +0.8 s jika dimuat naik berasingan (fail SRT dalam repo sudah dianjak).

## 4. Gaya teknikal

- **Grade:** warm cinematic LUT (R↑, B↓, hijau lampu pendarfluor dikurangkan), S-curve lembut, saturasi +6%, vignette halus. Tiada perubahan pada wajah.
- **Gerakan:** Ken Burns sub-piksel pada foto, push-in 4% pada video, dissolve 0.25–0.8 s, potongan pantas (0.25 s) pada siri 5088–5091.
- **Jarak baris:** diukur dari bentuk huruf sebenar (ink bounding box), jurang seragam ≈ 24% saiz huruf + ruang untuk extrusion 3D — padat, selaras, tidak bertindih.
- **Tipografi:** Cinzel Black (3D extruded: lapisan hijau gelap→emas, bevel highlight, drop shadow kabur), Montserrat (sokongan). Animasi: smooth text tracking, rise + scale, motion blur pada masuk/keluar, gold light sweep. Scrim gelap lembut di belakang teks (kesan depth).
- **Warna:** putih, emas (#D4AF37 / #F6E2A0), hijau gelap (#0F3D2E).
- **Landskap 16:9:** semua sumber potret, jadi tiada crop memaksa — panel potret di kiri, latar kabur, kolum teks di kanan (tidak menutup wajah).
- **Audio:** muzik orkestra-piano disintesis sendiri (`scripts/music.py`, D major, 72 BPM — 100% bebas royalti), high-pass + noise reduction (afftdn) + kompresor pada dialog, loudness −14 LUFS, true peak −1.5 dBTP.

## 5. Pematuhan etika

- Tiada rakaman prosedur khatan atau aurat; peserta yang berbaring berselimut kain.
- Tiada ucapan direka; sari kata hanya dari perkataan berkeyakinan tinggi dan ditanda draf.
- Wajah asal dikekalkan; tiada AI face edit.

## 6. Batasan / belum dibuat

- **Text Behind Subject** tidak dilaksanakan (perlukan rotoscoping/segmentasi subjek) — boleh ditambah di After Effects/CapCut.
- Nasihat/ucapan penghargaan YB: tiada dalam footage.
- Sari kata perlu disemak dengan telinga oleh pasukan sebelum terbit.

## Jana semula

```sh
# letak footage dalam ../src (MOV) dan ../src/photos (JPG); fon Cinzel/Montserrat (fontsource) dalam ../fonts
cd scripts
python3 music.py music.wav 129.5 '[[32.7,41.7,0.55],[50.1,65.2,0.18]]'
python3 base.py                                # -> base_9x16.mp4 (visual asas, tanpa teks)
./finish.sh   # 16:9 base, audio mix -14 LUFS, overlay kedua-dua format, mux MP4
```
