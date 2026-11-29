"""Jana tekstur prosedural: kertas manuskrip antik (tepi koyak, kesan usia) dan butiran filem."""
import os
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(3)

def fbm(h, w, octaves=6, base=4):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = base * 2 ** o
        g = rng.random((s + 1, int(s * w / h) + 2))
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(img, np.float64) / 255 * amp
        tot += amp
        amp *= 0.55
    return out / tot

# kertas manuskrip 960x1100 dengan tepi tidak sekata
H, W = 1100, 960
n = fbm(H, W)
fib = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), np.float64) / 255
ivory = np.array([244, 236, 216], np.float64)
stain = np.array([196, 160, 104], np.float64)
yy, xx = np.mgrid[0:H, 0:W]
dx = np.minimum(xx, W - 1 - xx) / W
dy = np.minimum(yy, H - 1 - yy) / H
edge = np.clip(1 - np.minimum(dx, dy) * 9, 0, 1) ** 2
age = np.clip((n - 0.45) * 2.2, 0, 1) * 0.35 + edge * 0.55
col = ivory[None, None] * (1 - age[..., None]) + stain[None, None] * age[..., None]
col *= (0.94 + 0.08 * fib)[..., None]
# tompok usia
for _ in range(14):
    cy, cx, r = rng.integers(0, H), rng.integers(0, W), rng.integers(20, 90)
    d = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2) / r
    col *= (1 - 0.08 * np.clip(1 - d, 0, 1) ** 2)[..., None]
# tepi koyak (alpha)
m = fbm(H, W, 5, 16)
border = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)).astype(np.float64)
alpha = np.clip((border - 6 - m * 26) / 3, 0, 1)
rgba = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8)
Image.fromarray(rgba, "RGBA").save(os.path.join(ROOT, "public/img/manuskrip.png"))

# butiran filem (tile 512)
g = rng.normal(128, 38, (512, 512)).clip(0, 255).astype(np.uint8)
Image.fromarray(g, "L").save(os.path.join(ROOT, "public/img/grain.png"))
print("ok")
