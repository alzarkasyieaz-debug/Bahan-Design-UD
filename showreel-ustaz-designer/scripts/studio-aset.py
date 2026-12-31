#!/usr/bin/env python3
"""Gred warna watak + lapisan cahaya tepi untuk video Studio 2027.
Guna: python3 scripts/studio-aset.py <potongan-depan.png> <potongan-tangan.png>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

def proses(src, nama, arah):
    im = np.asarray(Image.open(src).convert('RGBA'), dtype=np.float32) / 255
    c, a = im[..., :3], im[..., 3]
    h, w = a.shape
    lum = c @ np.array([.299, .587, .114], np.float32)
    # Bayang ke arah biru gelap, cerah kekal hangat. Bentuk wajah tidak diubah.
    s = np.clip((lum - .02) / .5, 0, 1)[..., None]
    c = c * (np.array([.80, .88, 1.06], np.float32) * (1 - s) + np.array([1.05, 1.0, .95], np.float32) * s)
    c = np.clip(c, 0, 1) ** 1.04 * 1.06
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    c *= (1 - .55 * np.clip((y - .55) / .45, 0, 1) ** 1.3)[..., None]
    a = a * np.clip((1 - y) / .035, 0, 1)
    out = np.dstack([np.clip(c, 0, 1), a])
    Image.fromarray((out * 255 + .5).astype('uint8'), 'RGBA').save(f'public/studio/{nama}.webp', quality=93)
    # Cahaya tepi: kawasan dalam siluet yang menghadap sumber cahaya
    for sisi, ar in arah.items():
        g = nd.gaussian_filter(a, 9)
        gx, gy = nd.sobel(g, 1), nd.sobel(g, 0)
        n = np.clip(gx * ar[0] + gy * ar[1], 0, None)
        n = n / max(np.percentile(n[a > .5], 99.6), 1e-5)
        r = np.clip(n, 0, 1) ** 1.5 * a
        r = nd.gaussian_filter(r, 1.2) * a
        rgb = np.ones((h, w, 3), np.float32)
        Image.fromarray((np.dstack([rgb, r]) * 255 + .5).astype('uint8'), 'RGBA').save(f'public/studio/{nama}-{sisi}.webp', quality=88)
    print(nama, w, h)

proses(sys.argv[1], 'watak-depan', {'biru': (-.9, .5)})
proses(sys.argv[2], 'watak-tangan', {'biru': (-.9, .5), 'emas': (.9, .5)})
