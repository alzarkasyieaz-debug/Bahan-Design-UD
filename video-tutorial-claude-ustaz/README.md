# Tiga Tabiat Guna Claude

Video tutorial Bahasa Malaysia oleh Zulhafeez Ahmad Zahidi, Ustaz Designer.
Landskap 1920x1080, 30 fps, 3 minit 48 saat. Hasil akhir: `out/tutorial-claude-ustaz.mp4` dan kapsyen `out/tutorial-claude-ustaz.srt`.

## Susunan
| Fail | Kegunaan |
|---|---|
| `skrip/skrip.json` | Skrip penuh; semua masa dan kapsyen datang daripada fail ini |
| `narasi/<babak>.mp3`, `.json` | Suara ElevenLabs "Shahrul - Resonant Documentary Narrator" (model eleven_v4) dan masa setiap perkataan |
| `narasi/<babak>.bunyi.json` | Masa setiap bunyi (a, m, ng ...) yang diukur daripada audio itu |
| `avatar/*.png` | Enam ekspresi avatar kartun 3D (dijana dalam Canva daripada gambar sendiri) |
| `scripts/bina-suara.py` | Cantum narasi, kira garis masa dan kapsyen |
| `scripts/ukur-bunyi.py` | Ukur masa setiap bunyi; hanya perlu dijalankan jika narasi berubah |
| `scripts/bibir.py` | Bunyi kepada bentuk bibir bagi setiap bingkai |
| `scripts/mulut.py` | Lentur bibir, gigi, lidah, dagu dan janggut |
| `scripts/bina-avatar.py` | Menghidupkan avatar: mulut, kelipan, gerakan kepala |
| `scripts/bina-muzik.py` | Muzik latar asli dan campuran audio |
| `src/` | Grafik setiap babak (Remotion) |

## Bina semula
```bash
npm install
pip install numpy scipy opencv-python-headless
python scripts/bina-suara.py
python scripts/bina-avatar.py --dari 0 --hingga 6850 --ke public/video/avatar.mp4   # lama; --bahagian i/n untuk render selari
python scripts/bina-muzik.py
node scripts/srt.mjs
npm run render
```

## Tukar suara
Jana atau rakam satu fail bagi setiap babak ikut `skrip/skrip-untuk-elevenlabs.txt`. Simpan sebagai `narasi/<babak>.mp3`, dengan `narasi/<babak>.json`
yang mengandungi `{"kata": [{"w": perkataan, "t": mula, "d": tempoh}]}` (ElevenLabs memulangkan masa ini bersama audio). Kemudian jalankan
`ukur-bunyi.py` dan semua langkah di atas. Grafik, kapsyen dan gerak bibir akan ikut masa suara baharu.

## Nota
- Paparan aplikasi dalam video ialah ilustrasi ringkas, bukan tangkapan skrin. Nama menu boleh berubah mengikut versi.
- Muzik latar dicipta dengan kod dalam projek ini. Fon: Bebas Neue dan Inter (SIL Open Font License).
- `public/video/avatar.mp4` dan `public/audio/*.wav` tidak disimpan dalam Git kerana saiznya; jana semula dengan arahan di atas.
