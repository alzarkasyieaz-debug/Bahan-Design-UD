# Peringatan Diri — Episod 02: Hakikat Rezeki

Video 9:16 (1080×1920, 30 fps, **125 s / 2:05**), dibina dengan Remotion.

| Fail | Keterangan |
|---|---|
| `MASTER-PROMPT-v2.md` | Prompt induk selepas QC (babak demi babak) |
| `LAPORAN-QC.md` | Laporan semakan kualiti |
| `ayat-overlay.txt` | Teks Arab az-Zariyat 51:56–58 (Rasm Uthmani, disahkan) |
| `sarikata-bm.srt` | Sari kata BM, masa tepat ikut suara |
| `audio/vo-master.wav` | Trek suara induk 125.08 s (ElevenLabs, suara "Imran – Malay Calm Narrator") |
| `video/out/cover-ep02-hakikat-rezeki.png` | Cover 9:16 |
| `hasil/avatar-lipsync-mentah.mp4` | Avatar lip-sync mentah 1:1 (HeyGen Avatar 4 via Artlist) |
| `hasil/peringatan-diri-ep02-hakikat-rezeki.mp4` | Video akhir 9:16 |

## Babak 06
Ayat 56–58 dipaparkan **senyap** (tiada bacaan, tiada muzik). Hanya terjemahan BM dibacakan. Muzik latar dimatikan dari 63 s hingga 108 s.

## Render semula dengan avatar lip-sync
1. Muat turun video avatar HeyGen Avatar 4 (1:1, 125 s) dari Artlist, folder **Peringatan Diri Ep02**.
2. Simpan sebagai `video/public/media/avatar.mp4`.
3. Render:
```bash
cd video && npm install
REMOTION_HAS_AVATAR=1 npm run render
```
Jika tiada Chrome, tetapkan `REMOTION_BROWSER=/path/ke/chrome`.

Cover: `npm run cover`.
