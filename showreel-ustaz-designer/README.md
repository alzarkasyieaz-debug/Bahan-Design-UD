# Showreel Ustaz Designer

Video profil 90 saat, 30 fps, dalam dua versi: landskap 1920×1080 dan potret 1080×1920. Dibina dengan Remotion daripada bahan sendiri Ustaz Designer.

**Hasil:**

- Landskap (YouTube, laman web, skrin besar): `out/showreel-ustaz-designer.mp4`
- Potret (Reels, TikTok, Shorts, status WhatsApp): `out/showreel-ustaz-designer-potret.mp4`

| Masa | Babak | Fail |
|---|---|---|
| 0–4 s | Karya terapung, CREATIVE SHOWREEL | `src/scenes/Scene1.tsx` |
| 4–9 s | Potret dan nama | `Scene2.tsx` |
| 9–13 s | Karusel lima bidang | `Scene3.tsx` |
| 13–28 s | Latihan dan ceramah | `Scene4.tsx` |
| 28–42 s | Reka grafik | `Scene5.tsx` |
| 42–54 s | Kursus Umrah, Darul Mubarak Travel & Tours | `SceneUmrah.tsx` |
| 54–72 s | Video, animasi Masjid Terapung dan AI | `Scene6.tsx` |
| 72–80 s | Buku dan ebook | `Scene7.tsx` |
| 80–90 s | Penutup, @UstazDesigner | `Scene8.tsx` |

## Ubah

- Nama, peranan, topik, buku dan masa babak: `src/data/reel.ts`.
- Gambar dan poster: ganti fail dalam `public/img/` dengan nama yang sama.
- Klip video: `public/video/` (30 fps, tanpa audio).
- Susun atur dua versi: `v(landskap, potret)` daripada `src/components/layout.ts`. Dalam versi potret, teks utama diletak antara y 200 dan 1580 supaya tidak ditutup butang aplikasi.

## Render

```bash
npm install
npm run check      # masa babak, aset, dan tiada nombor telefon, e-mel atau KP
npm run studio     # pratonton
npm run render     # hasilkan MP4 landskap
npm run render:potret
```

Jika Chromium sudah ada: `REMOTION_BROWSER=/laluan/ke/chromium npm run render`.

Semak bingkai tertentu: `node scripts/stills.mjs out/semak 60 480 1240` (tambah `COMP=ShowreelPotret` di depan untuk versi potret).

## Sumber

- Muzik dijana oleh `scripts/generate_audio.py` (numpy dan scipy), tiada muzik pihak lain.
- Fon: Bebas Neue dan Inter (SIL Open Font License).
- Karya Darul Mubarak (slaid Kursus Umrah, bunting, kalendar, poster kursus) dimasukkan atas arahan pemilik showreel. Nombor telefon pada bunting sudah dipotong daripada fail imej.
- Klip Masjid Terapung dipotong daripada `video-masjid-terapung` pada cawangan `claude/zen-hopper-56k83j`.
- Tiada karya Media Parit atau MyFix dimasukkan, atas permintaan pemilik.
