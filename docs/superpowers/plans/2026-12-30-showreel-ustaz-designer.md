# Showreel Ustaz Designer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Satu MP4 showreel 75 saat untuk Ustaz Designer, dibina daripada karya dan gambar sebenar pengguna.

**Architecture:** Projek Remotion baharu `showreel-ustaz-designer/`, mengikut corak `video-kekayaan-40/`. Jadual masa dan semua teks duduk dalam satu fail data; setiap babak satu komponen; muzik disintesis dengan Python supaya hentakan jatuh tepat pada sempadan babak (120 BPM = 15 bingkai sehentak).

**Tech Stack:** Remotion 4.0.542, React 19.1, Python (numpy/scipy) untuk muzik, ffmpeg.

**Spec:** `docs/superpowers/specs/2026-12-30-showreel-ustaz-designer-design.md`

## Global Constraints

- 1920x1080, 30 fps, 2250 bingkai (75 s), H.264 + AAC, yuv420p.
- Sempadan babak (saat): 0, 4, 9, 13, 28, 42, 57, 65, 75.
- Fakta hanya daripada CV dan slaid Profil Trainer pengguna.
- Tiada nombor KP, alamat, nombor telefon atau e-mel, termasuk yang tercetak dalam poster (potong bahagian itu).
- Tiada karya Darul Mubarak atau Parlimen Parit. Tiada templat Canva yang belum diubah didakwa sebagai karya.
- Tiada muzik, watak atau karya daripada video rujukan. Tiada suntingan pada wajah pengguna; hanya potong latar dan warna.
- Warna navy + emas daripada banner YouTube pengguna; fon tempatan sahaja.

## Review Focus

- Nombor telefon atau harga dalam poster terlepas ke bingkai: setiap imej poster dipotong pada peringkat aset, bukan disembunyikan dengan CSS.
- Teks terlalu pantas untuk dibaca: setiap baris fakta kekal sekurang-kurangnya 1.5 s.
- Teks terpotong di tepi 1920x1080 atau di bawah kawalan pemain: semua teks dalam jidar selamat 80 px.
- Fon tidak dimuat dan bertukar ke fon sistem: render gagal jika fon tiada.
- Audio pecah atau berhenti sebelum video tamat: puncak bawah 0 dBFS dan panjang 75.0 s.

---

### Task 1: Aset dan data

**Files:** Create `showreel-ustaz-designer/{package.json,tsconfig.json,remotion.config.ts}`, `src/data/reel.ts`, `public/{img,video,fonts}/`, `scripts/check.mjs`

**Interfaces — Produces:** `FPS`, `SCENES: {id, from, dur}[]`, `TOTAL_FRAMES`, `COPY` (semua teks skrin), `POSTERS: {src, w, h, title, kind}[]`.

- [ ] `scripts/check.mjs` menguji: babak bersambung tanpa jurang dan berjumlah 2250; setiap aset yang dirujuk wujud; `COPY` tidak mengandungi corak nombor telefon, KP atau e-mel. Jalankan, sahkan GAGAL.
- [ ] Potong potret (rembg), potong poster di atas baris harga/telefon, kecilkan klip video; isi `reel.ts`.
- [ ] `node scripts/check.mjs` LULUS. Lihat semua aset dalam satu helaian. Commit.

### Task 2: Muzik

**Files:** Create `scripts/generate_audio.py` → `public/audio/music.wav`

- [ ] Muzik 120 BPM, bar bermula semula pada setiap sempadan babak, bunyi "whoosh" pada peralihan, penamat bersih.
- [ ] Sahkan: 75.0 s, puncak ≤ -1 dBFS, tiada senyap > 1 s. Commit.

### Task 3: Komponen asas dan lapan babak

**Files:** Create `src/{index.ts,Root.tsx,Video.tsx}`, `src/components/*.tsx`, `src/scenes/Scene1..8.tsx`

**Interfaces — Consumes:** `reel.ts`. **Produces:** komposisi `Showreel`.

- [ ] Komponen: latar navy dengan motif bintang lapan (khatam), teks kinetik, kad 3D, telefon, lower third, peralihan bintang.
- [ ] Lapan babak mengikut jadual spec.
- [ ] `npx tsc --noEmit` bersih; still pada tengah dan sempadan setiap babak dilihat satu per satu. Commit.

### Task 4: Render dan semakan kualiti

- [ ] Render MP4; ffprobe sahkan 1920x1080, 30 fps, 75.0 s, h264, aac.
- [ ] Helaian bingkai setiap 1 s dilihat: teks, potongan, bingkai kosong, data peribadi.
- [ ] README ringkas, commit, push, hantar fail kepada pengguna.
