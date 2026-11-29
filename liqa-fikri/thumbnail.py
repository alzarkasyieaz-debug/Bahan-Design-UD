#!/usr/bin/env python3
"""Thumbnail / cover 9:16 (1080x1920) untuk Reels, TikTok & Facebook — guna gaya yang sama dengan video."""
import os, math, numpy as np
from PIL import Image, ImageFilter
import render as R
import timeline as TL

W, H = 1080, 1920
I = TL.INFO
OUT = os.path.join(R.OUT, "Liqa_Fikri_Thumbnail_9x16.png")

# 1. Foto asal (p17: kedua-dua penceramah) — cover crop, tanpa ubah wajah
im = Image.open(os.path.join(R.A, "photos", "p17.jpg")).convert("RGB")
s = 2.0
im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
im = im.crop((0, 60, W, 60 + H))
f = R.grade(np.asarray(im)).astype(np.float32)

# 2. Gradien gelap atas & bawah untuk ruang teks
y = np.linspace(0, 1, H)[:, None, None]
top = np.clip(1 - y / 0.30, 0, 1) ** 1.6 * 0.80
bot = np.clip((y - 0.50) / 0.17, 0, 1) ** 1.2 * 0.93
dark = np.array([0.008, 0.045, 0.034], np.float32)
f = f * (1 - top) + dark * top
f = f * (1 - bot) + dark * bot

# 3. Cahaya volumetrik + partikel emas
fx = R.FX(W, H, 30)
fx.volumetric(f, 2.0, 0.8)
fx.particles(f, 3.0, 0.5)
f *= fx.vig

# 4. Tipografi
R.blit(f, R.gold3d("LIQA' FIKRI", 150, 8, 1.0), W / 2, 330, sweep=0.35)
R.blit(f, R.gold_flat("PAS KAWASAN PARIT", 50, 1.0, "Montserrat", 600, 14), W / 2, 445)

R.blit(f, R.flat_text("TAJUK", 28, 1.0, "Montserrat", 700, (225, 190, 110), tracking=12), W / 2, 1215)
hl = R.gold3d("PENYATUAN UMMAH", 104, 4, 1.0)
fit = min(1.0, W * 0.88 / R.ink_w(hl))
R.blit(f, hl, W / 2, 1300, 1.0, fit, sweep=0.55)
R.blit(f, R.flat_text("Apa Peranan Kita?", 100, 1.0, "Cormorant", 700), W / 2, 1425)
# garis emas
lw = 360; yl = 1500
f[yl:yl + 3, W // 2 - lw // 2:W // 2 + lw // 2] = np.array([0.93, 0.76, 0.38])
R.blit(f, R.flat_text("Bersama YB Tuan Hj Muhammad Fawwaz", 34, 1.0, "Montserrat", 600, (245, 242, 235)), W / 2, 1560)
R.blit(f, R.flat_text("& YB Ustaz Muhammad Ismi Mat Taib", 34, 1.0, "Montserrat", 600, (245, 242, 235)), W / 2, 1610)

f += np.random.default_rng(3).normal(0, 0.012, (H, W, 1)).astype(np.float32)
Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).save(OUT)
# pratonton potongan grid Instagram (3:4 tengah)
Image.open(OUT).crop((0, 240, 1080, 1680)).save(os.path.join(R.OUT, "Liqa_Fikri_Thumbnail_IG_grid_3x4_preview.png"))
print(OUT)
