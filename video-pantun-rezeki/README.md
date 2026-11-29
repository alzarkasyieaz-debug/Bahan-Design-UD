# Bicara Pantun Melayu — Siri Pantun Rezeki

Siri **3 video pantun** bertema *Cinematic Malay Heritage*. Setiap video memaparkan satu rangkap pantun.

| Spesifikasi | Nilai |
|---|---|
| Nisbah / resolusi | 9:16, 1080 × 1920 |
| Durasi | 36 saat setiap video |
| Frame rate | 30 fps |
| Format | MP4 (H.264 + AAC 48 kHz, yuv420p) |
| Audio | Muzik latar instrumental sahaja (tanpa suara latar), ±−14 LUFS |
| Platform | TikTok, Facebook Reels, Instagram Reels |

Fail akhir:

- `out/pantun-1-merpati.mp4` — *Terbang merpati di waktu senja…*
- `out/pantun-2-tempua.mp4` — *Burung tempua terbang ke hulu…*
- `out/pantun-3-sena.mp4` — *Singgah berteduh di pohon sena…*

## Struktur babak

| Babak | Masa | Kandungan | Teknik |
|---|---|---|---|
| 01 | 00–05 s | Pagi di kampung: sawah, rumah Melayu, kabus, sinar matahari. Bingkai awan larat keemasan berkembang. Tajuk **BICARA PANTUN MELAYU** dan subtajuk *Warisan Bahasa, Cerminan Jiwa*. | Slow cinematic zoom, 3D parallax, animated ornament, gold foil, light sweep |
| 02 | 05–11 s | Baris 1 pada manuskrip klasik. Latar mengikut pembayang. | Ink spread, perkataan muncul satu demi satu, mask reveal |
| 03 | 11–17 s | Baris 2. Manuskrip dibuka seperti gulungan. | Scroll-unroll mask, pergerakan kamera |
| 04 | 17–23 s | Baris 3. Suasana lebih emosional. | Tipografi kinetik 3D, foil emas pada kata kunci |
| 05 | 23–29 s | Baris 4 sebagai kemuncak. | Dramatic text reveal, golden light sweep, slow zoom, letusan partikel |
| 06 | 29–36 s | Keempat-empat baris dalam panel songket + ukiran, kemudian **Indah Bahasa, Tinggi Budi.** | Songket shimmer, ukiran timbul, fade-out sinematik |

Peralihan antara babak menggunakan *mask reveal* bulat yang lembut. Setiap pertukaran babak jatuh tepat pada bar muzik (80 bpm, 1 bar = 3 s) dan ditandai oleh pukulan gong.

### Visual mengikut rangkap

| Babak | Rangkap I (merpati) | Rangkap II (tempua) | Rangkap III (sena) |
|---|---|---|---|
| 02 | Sekawan merpati terbang ketika senja | Burung tempua terbang menyusuri sungai ke hulu | Berteduh di bawah pohon sena yang berbunga kuning |
| 03 | Merpati hinggap di dahan pohon ara | Pohon jati dengan sarang tempua tergantung | Matahari terbit di atas kampung |
| 04 | Tangkai padi keemasan dalam gelap (DOF) | Pintu kayu berukir yang semakin tertutup | Seorang lelaki berjalan sendirian dalam kabus |
| 05 | Sinar cahaya dari langit, sawah masak | Pintu ukiran emas terbuka luas, cahaya melimpah | Sawah keemasan, lelaki mendongak ke langit |

## Palet dan tipografi

- **Warna:** Emerald Green `#0E5A43`, Antique Gold `#C9A227`, Dark Brown `#3B2416`, Ivory Cream `#F4ECD8`, Midnight Black `#0A0B10`
- **Fon (SIL OFL, melalui @fontsource):** Cinzel (tajuk/label), Cormorant Garamond (pantun), Playfair Display (tipografi 3D/dramatik), Great Vibes (kaligrafi penutup)
- Teks pantun dibaca terus daripada `src/data/pantun.json`, jadi perkataan tidak diubah. Kata kunci falsafah (`emphasis`) ditonjolkan dengan warna emerald/emas.

## Muzik

Muzik disintesis sepenuhnya dalam kod (`scripts/generate_audio.py`), jadi ia bebas hak cipta dan bukan sampel. Gaya irama asli dalam D minor harmonik, 80 bpm:

- **Seruling** dengan vibrato, nafas dan ornamen gelinciran (cengkok)
- **Gambus** dipetik menggunakan sintesis Karplus-Strong
- **Rebab** digesek, masuk pada babak 04 dan memuncak pada babak 05
- **Gamelan**: gong pada setiap pertukaran babak dan bonang
- **Gendang Melayu** dengan pola asli (dum · tak · dum dum tak)
- **Kompang lembut** semasa kemuncak
- **Bunyi alam**: angin dan burung, ditambah dekuan merpati (I), aliran sungai (II) dan desiran daun (III)

## Struktur projek

```
src/
  data/pantun.json          Teks pantun, kata kunci, garis masa babak
  Root.tsx                  3 komposisi: Pantun1, Pantun2, Pantun3
  Video.tsx                 Susunan babak, teks kinetik, peralihan, audio
  theme.ts / fonts.ts       Palet, easing, pemuatan fon
  components/
    Ornaments.tsx           Awan larat (lukisan garis), bingkai, songket, ukiran kayu, pembahagi
    Nature.tsx              Langit, matahari, banjaran, sawah, kelapa, pokok (ara/jati/sena), burung, sarang, padi, sungai
    Architecture.tsx        Rumah Melayu, pintu berukir 3D, siluet lelaki berbaju Melayu
    Effects.tsx             Partikel emas, kabus, god rays, bunga melur & tanjung, grain, vignette, light sweep
    Camera.tsx              Kamera 2.5D: parallax mengikut kedalaman + depth of field
    Text.tsx                Tipografi kinetik (ink / mask / 3d / dramatic), label, tompok dakwat
  scenes/Backgrounds.tsx    Latar setiap babak bagi setiap rangkap
scripts/
  generate_audio.py         Muzik + bunyi alam -> public/audio/mix-{1,2,3}.wav
  generate_textures.py      Tekstur kertas manuskrip & butiran filem
  contact-sheet.mjs         Pratonton bingkai pegun
```

## Cara render

```bash
cd video-pantun-rezeki
npm install
pip install numpy scipy pillow           # untuk skrip audio/tekstur (pilihan — fail sudah disertakan)
npm run audio                            # jana semula muzik (pilihan)
npm run studio                           # pratonton di pelayar
npm run render                           # render ketiga-tiga MP4 ke out/
# atau satu-satu: npm run render:1 | render:2 | render:3
```

Jika persekitaran tiada akses internet untuk memuat turun Chrome Headless Shell, guna pelayar sedia ada:
`REMOTION_BROWSER=/path/ke/chrome-headless-shell npm run render`.

Untuk menukar pantun, sunting `src/data/pantun.json` (`lines` dan `emphasis`). Latar setiap babak ditetapkan dalam `SCENES` di `src/scenes/Backgrounds.tsx`.
