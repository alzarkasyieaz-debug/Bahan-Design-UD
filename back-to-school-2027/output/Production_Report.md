# Laporan Produksi — Langkah Pertama Menuju Impian

**Sumbangan Kembali Ke Sekolah 2027** · Pondok Darul Mubarak, Kampung Selboh · DUN Belanja, Parlimen Parit · 20 Disember 2026

## 1. Hasil akhir

| Fail | Keterangan |
|---|---|
| `Back_To_School_2027_Final.mp4` | 2:50 (170.0 s), 1920×1080, 16:9, 30 fps, H.264 High (2-pass, ~4.2 Mbps, 95.7 MB) + AAC 48 kHz stereo 192 kbps, faststart |
| `Back_To_School_2027_Final_Portrait.mp4` | Versi potret 9:16 (1080×1920, 30 fps) untuk Reels/TikTok/Shorts: suntingan, audio dan sari kata yang sama |
| `Back_To_School_2027_Subtitles.srt` | 30 sari kata Bahasa Malaysia; baris orang ramai diberi label `[Hadirin]` |
| `Speech_Transcription.txt` | Transkrip penuh ucapan YB bertanda masa, dengan penanda `►` pada petikan yang digunakan |
| `Media_Analysis.json` | Inventori 108 fail sumber (21 video, 87 foto): teknikal, kestabilan, ketajaman, kenyaringan, nota editor, penggunaan |
| `Editing_Timeline.json` | Garis masa penuh: 46 shot dengan sumber in/out, kelajuan, reframe, transisi; trek audio; sari kata; grafik |

Master berkadar bit tinggi (~8.8 Mbps, 187 MB) disimpan setempat di `build/Back_To_School_2027_Final_master.mp4` (tidak di-commit kerana had 100 MB GitHub). Fail di `output/` dienkod semula daripada master itu.

## 2. Struktur

| Masa | Bahagian | Isi |
|---|---|---|
| 0:00–0:10 | Opening Hook | Rakaman asal laungan "Terima kasih YB!" sahaja (0–2.4 s, kiraan dibuang), kemudian dua baris editorial |
| 0:10–0:19.6 | Cinematic Title | LANGKAH PERTAMA / Menuju Impian / tajuk program / DUN Belanja · Parlimen Parit / tarikh / lokasi — emerald + emas champagne, corak geometri Islam, partikel |
| 0:19.9–1:10 | Ucapan I | Pembukaan, kasih sayang, adab & akhlak, hadis (terjemahan dipaparkan sebagai petikan YB) |
| 1:10–1:18 | Counter | "SEKITAR 100 PENERIMA" (dilabel anggaran) |
| 1:18–2:22 | Ucapan II | Sasaran pencapaian, kerjaya (Doktor/Pakar/Engineer/Lawyer/Cikgu — perkataan YB sendiri), "kita pun boleh berjaya", harapan, pecahkan tradisi |
| 2:22–2:31 | Klimaks editorial | "Setiap anak berhak…" / "Kerana pendidikan…" — gaya serif italik, berbeza daripada sari kata ucapan |
| 2:31–2:39 | Penutup ucapan | "…kemudahan, keselesaan, kejayaan dan kecemerlangan kepada anak-anak." |
| 2:39–2:45 | Closing | LANGKAH PERTAMA MENUJU IMPIAN / Menyemai Harapan. Membuka Peluang. Membina Masa Depan. / SUMBANGAN KEMBALI KE SEKOLAH 2027 / PARLIMEN PARIT |
| 2:45–2:50 | End card | Reprise "Terima kasih YB!" → fade to black (169.0–170.0 s) |

Lower third "YB USTAZ MUHAMMAD ISMI MAT TAIB — Ahli Parlimen Parit" dipaparkan 20.2–25.0 s (4.8 s).

## 3. Kaedah

1. **Muat turun** folder Drive (gdown); fail sumber tidak diubah.
2. **Transkripsi**: faster-whisper large-v3-turbo (bahasa `ms`, word timestamps), disemak semula dengan large-v3 dan secara manual. Perkataan tidak pasti ditanda `[?]`; nama yang belum disahkan ditanda `[nama belum disahkan]`.
3. **Sync**: IMG_6270 diselaraskan dengan rakaman ucapan melalui korelasi silang audio (offset 61.59 s) untuk sudut kamera kedua.
4. **Penyuntingan ucapan**: 8 blok, 21 kepingan ucapan. Petikan hanya dipendekkan dengan memotong pada sempadan ayat/frasa; tiada perkataan disusun semula untuk mengubah maksud, tiada suara disintesis atau diklon. Sari kata mengikut kata-kata sebenar (dibetulkan secara manual).
5. **Visual**: rakaman potret di-reframe ke 16:9 (crop medium close-up untuk A-roll; mod "fill" dengan latar kabur untuk klip penyampaian supaya wajah kanak-kanak tidak terpotong). Gred warna ringan (eq/colorbalance/curves), vignette, grain halus; slow motion melalui interpolasi gerakan (minterpolate). Wajah tidak diubah.
6. **Pemilihan momen**: atas permintaan, shot yang menunjukkan orang membelakangi kamera (meja pendaftaran, sudut belakang penceramah, beberapa klip dewan) digantikan dengan sudut berhadapan.
7. **Grafik**: Remotion 4 + React + TypeScript (komponen OpeningHook, CinematicTitle, SpeechSequence, BRollSequence, LowerThird, AnimatedTypography, AnimatedCounter, IslamicMotionBackground, SubtitleSystem, EmotionalMontage, ClosingSequence, AudioMixer). Kata kunci kinetik hanya untuk perkataan yang benar-benar diucapkan YB.
8. **Audio**: rantaian suara (HPF, denoise, EQ kejelasan, kompresor, de-esser), ambien dewan asal, skor muzik asal, ducking automatik di bawah ucapan, loudnorm 2-pass.

## 4. Spesifikasi audio (diukur pada fail akhir)

- Integrated loudness: **−14.0 LUFS** (sasaran −14)
- Peak: **−1.5 dBFS** (sasaran ≤ −1 dBTP)
- LRA ≈ 5.4 LU

## 5. QC

- ffprobe: H.264 1920×1080 30 fps, AAC 48 kHz stereo, tempoh 170.000 s ✔
- blackdetect: satu-satunya bingkai hitam ialah 169.0–170.0 s (fade to black yang dirancang) ✔
- freezedetect: tiada bingkai beku ≥ 1.5 s ✔
- Contact sheet setiap 2.5 s disemak: sari kata ≤ 2 baris, tiada grafik bertindih dengan lower third, tiada shot membelakangi kamera dalam momen utama ✔
- Transkripsi semula trek suara akhir digunakan untuk mengesan potongan perkataan di hujung kepingan (diperbaiki: "Untuk", "seni", "Yang").

## 6. Versi potret (9:16)

- Garis masa, audio dan petikan sama dengan versi 16:9. Hanya framing dan susun atur grafik yang berubah.
- Rakaman telefon (potret) digunakan penuh frame, jadi tiada orang terpotong. A-roll YB diberi push-in 1.3× ke arah wajah. Rakaman landskap (dewan, "Terima kasih YB!") dipotong 9:16 di tengah, dan foto dipotong 9:16 di tengah.
- Sari kata diletakkan 330 px dari bawah supaya tidak dilindungi butang aplikasi. Setiap sari kata dua baris dipecah kepada dua paparan berturut-turut supaya tidak melebihi dua baris di skrin sempit. Perkataan dan urutannya kekal sama.
- Tajuk dan penutup "LANGKAH / PERTAMA" dipaparkan dalam dua baris. Kata kunci kinetik diletakkan di paras dada dengan jalur gelap lembut supaya jelas di atas dinding kuning.

## 7. Had & perkara untuk disahkan

- **Muzik**: tiada muzik berlesen dibekalkan dalam folder. Skor yang digunakan ialah gubahan asal (MIDI → FluidSynth, soundfont FluidR3_GM, lesen MIT). Boleh diganti dengan trek berlesen anda — `pipeline/build_audio.py` akan mengimbang semula paras dan ducking.
- **Logo**: tiada fail logo dibekalkan, jadi tiada logo dipaparkan.
- **"SEKITAR 100 PENERIMA"**: angka anggaran seperti dalam brief, dilabel "sekitar". Tiada statistik lain dicipta.
- **"Terima kasih YB!"**: perkataan "YB" dalam laungan hadirin disimpulkan daripada nama fail/konteks; audio agak bising.
- **Nama orang**: beberapa nama yang disebut dalam ucapan tidak dapat disahkan dan tidak dipaparkan di skrin.
- **Privasi kanak-kanak**: audio daripada klip penyampaian yang menyebut nama kanak-kanak tidak digunakan. Tiada nama kanak-kanak dipaparkan.
- **Kandungan politik**: bahagian ucapan 08:09–09:02 (berkaitan politik) tidak digunakan, supaya video kekal berfokus pada program pendidikan.
- **Baris editorial** (pembuka & klimaks) adalah teks editorial, bukan petikan YB, dan dibezakan secara visual (serif italik, tanpa label penutur).
- Sari kata hadis ialah terjemahan maksud seperti yang disampaikan YB, bukan teks hadis rasmi.
