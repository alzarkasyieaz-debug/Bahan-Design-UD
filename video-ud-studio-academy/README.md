# UD Studio Academy: video promosi "Akan Datang"

Video **16 saat, 30 fps, H.264 + AAC**, dibina dengan [Remotion](https://www.remotion.dev/). Dua saiz, muzik tanpa suara:

- 1:1 (1080×1080), suapan: `out/ud-studio-academy-1x1.mp4`
- 9:16 (1080×1920), TikTok/Reels/Story: `out/ud-studio-academy-9x16.mp4`

| Babak | Masa | Kandungan |
|---|---|---|
| 1 | 0–5 s | Tajuk "Belajar AI. Bina Kemahiran Digital.", telefon + komputer riba di atas podium |
| 2 | 5–11 s | Empat ciri (30 hari akses, modul tersusun, prompt eksklusif, pantau kemajuan), 1.5 s setiap satu |
| 3 | 11–16 s | Kad penutup: logo, 3 langkah, butang "Nantikan pelancaran" |

## Ubah kandungan

- Tajuk, sub-tajuk dan lencana: `src/Scene1.tsx`
- Teks empat kad ciri: `CARDS` dalam `src/Scene2.tsx`
- Butang CTA dan baris bawahnya (contoh: tukar kepada URL atau tarikh pelancaran): hujung `src/Scene3.tsx`
- Skrin app dalam telefon dan komputer riba: `src/screens.tsx`
- Warna dan pemasaan: `src/theme.ts`
- Kedudukan dan saiz: objek `SQUARE` (1:1) dan `PORTRAIT` (9:16) dalam setiap fail babak

## Render

```bash
npm install
npm run audio     # pilihan: jana semula muzik (python3 + numpy)
npm run studio    # pratonton
npm run render         # 1:1
npm run render:potret  # 9:16
```

Jika Chrome tidak dapat dimuat turun, tetapkan `REMOTION_BROWSER=/laluan/ke/chrome-headless-shell`.

## Suara latar

Suara: "Shahrul – Energetic Social Media Creator" (ElevenLabs, model Eleven v4).

| Masa | Teks yang dihantar | Fail dalam `public/audio/vo/` |
|---|---|---|
| 0–5 s | `[excited] Nak belajar A.I., tapi tak tahu nak mula? Jom kenali U.D. Studio Academy!` | `1-hook.wav` |
| 5–11 s | `[excited] Tiga puluh hari akses! Modul tersusun! Prompt eksklusif! Pantau kemajuan!` | `2-ciri.wav` |
| 11–16 s | `[excited] Belajar A.I., bina kemahiran digital. Nantikan pelancarannya!` | `3-tutup.wav` |

`npm run suara` mengadun suara dengan muzik dan menghasilkan `out/ud-studio-academy-{1x1,9x16}-suara.mp4` (render kedua-dua saiz dahulu).
Klip mesti WAV mono 48 kHz. Jika klip dijana semula, laraskan titik potong dalam senarai `VO` di `scripts/generate_audio.py`.

Klip suara dan video bersuara **tidak dimuat naik ke repo**: ia dijana dengan pelan percuma ElevenLabs, yang tiada lesen komersial.

## Aset

- Muzik dan kesan bunyi disintesis sepenuhnya oleh `scripts/generate_audio.py` (tiada sampel luar).
- Fon Montserrat: SIL Open Font License.
- Logo UDC dan motif geometri: aset jenama UD Creative Empire.
- Nama, e-mel, nombor dan peratus dalam skrin ialah data contoh.
