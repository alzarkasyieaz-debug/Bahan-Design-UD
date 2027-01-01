# Tiga Tabiat Guna Claude

Video tutorial Bahasa Malaysia oleh Zulhafeez Ahmad Zahidi, Ustaz Designer.
Landskap 1920x1080, 30 fps, 3 minit 34 saat. Hasil akhir: `out/tutorial-claude-ustaz.mp4` dan kapsyen `out/tutorial-claude-ustaz.srt`.

## Susunan
| Fail | Kegunaan |
|---|---|
| `skrip/skrip.json` | Skrip penuh; semua masa dan kapsyen datang daripada fail ini |
| `avatar/*.png` | Enam ekspresi avatar kartun 3D (dijana dalam Canva daripada gambar sendiri) |
| `scripts/bina-suara.py` | Suara AI, masa setiap perkataan dan data mulut |
| `scripts/bina-avatar.py` | Menghidupkan avatar: mulut, kelipan, gerakan kepala |
| `scripts/bina-muzik.py` | Muzik latar asli dan campuran audio |
| `src/` | Grafik setiap babak (Remotion) |

## Bina semula
```bash
npm install
pip install edge-tts numpy scipy opencv-python-headless
python scripts/bina-suara.py
python scripts/bina-avatar.py --dari 0 --hingga 6422 --ke public/video/avatar.mp4   # lama; boleh guna --bahagian i/n
python scripts/bina-muzik.py
node scripts/srt.mjs
npm run render
```

## Tukar kepada suara sendiri
Rakam ikut `skrip/skrip.md`. Masa setiap perkataan perlu dikira semula daripada rakaman itu sebelum avatar dan grafik dirender semula.

## Nota
- Paparan aplikasi dalam video ialah ilustrasi ringkas, bukan tangkapan skrin. Nama menu boleh berubah mengikut versi.
- Muzik latar dicipta dengan kod dalam projek ini. Fon: Bebas Neue dan Inter (SIL Open Font License).
- `public/video/avatar.mp4` dan `public/audio/*.wav` tidak disimpan dalam Git kerana saiznya; jana semula dengan arahan di atas.
