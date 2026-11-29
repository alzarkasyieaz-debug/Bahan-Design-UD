#!/usr/bin/env python3
"""
Enjin render LIQA' FIKRI — Python (NumPy + Pillow) + FFmpeg.
  python3 render.py --preview            -> out/preview_540x960.mp4 (15 fps) + storyboard
  python3 render.py --final              -> out/Liqa_Fikri_PAS_Parit_Final.mp4 (1080x1920, 30 fps)
  python3 render.py --stills 3,20,40     -> out/still_*.png pada saat tertentu
"""
import argparse, math, os, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import timeline as TL

ROOT = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(ROOT, "assets")
OUT = os.path.join(ROOT, "out")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ utils
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def env(t, t0, t1, fin=0.35, fout=0.35):
    if t < t0 or t > t1: return 0.0
    return min(ease_out((t - t0) / fin) if fin > 0 else 1, ease_out((t1 - t) / fout) if fout > 0 else 1)

def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(A, "fonts", name + ".ttf"), int(size))
    if weight:
        try: f.set_variation_by_axes([weight])
        except Exception: pass
    return f

# ------------------------------------------------------------------ grade
SH = np.array([0.008, 0.050, 0.038], np.float32)      # deep emerald-black
GOLD = np.array([1.07, 0.97, 0.80], np.float32)       # warm gold highlights
def grade(rgb_u8, dark=0.0):
    x = rgb_u8.astype(np.float32) / 255.0
    l = x @ np.array([0.299, 0.587, 0.114], np.float32)
    x = np.clip((x - 0.5) * 1.10 + 0.49, 0, 1)                          # contrast
    x = l[..., None] + (x - l[..., None]) * 0.90                         # sedikit desaturate
    ws = ((1 - l) ** 3 * 0.55)[..., None]
    x = x * (1 - ws) + ws * SH                                           # shadows -> emerald black
    wh = (np.clip(l - 0.42, 0, 1) ** 1.4 * 0.45)[..., None]
    x = x * (1 - wh) + wh * x * GOLD                                     # highlights -> gold
    wm = (4 * l * (1 - l) * 0.05)[..., None]
    x = x + wm * np.array([-0.25, 0.12, -0.02], np.float32)              # mid emerald
    if dark: x = x * (1 - dark * 0.6)
    return np.clip(x, 0, 1)

# ------------------------------------------------------------------ sources
class PhotoShot:
    def __init__(self, s, W, H):
        self.s, self.W, self.H = s, W, H
        im = Image.open(os.path.join(A, "photos", s["src"] + ".jpg")).convert("RGB")
        g = (grade(np.asarray(im), s.get("dark", 0)) * 255).astype(np.uint8)
        im = Image.fromarray(g)
        self.landscape = im.width > im.height * 0.8
        M = 1.25
        if self.landscape:
            # latar: cover + blur; depan: fit width dengan feather (2.5D parallax)
            sc = max(W / im.width, H / im.height) * M
            bg = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
            bg = bg.filter(ImageFilter.GaussianBlur(28 * W / 1080))
            self.bg = Image.fromarray((np.asarray(bg) * 0.45).astype(np.uint8))
            fw = int(W * 1.18); fh = int(im.height * fw / im.width)
            self.fg = im.resize((fw, fh), Image.LANCZOS)
            m = np.ones((fh, fw), np.float32)
            fe = int(fh * 0.12)
            ramp = np.linspace(0, 1, fe) ** 1.5
            m[:fe] *= ramp[:, None]; m[-fe:] *= ramp[::-1][:, None]
            fx = int(fw * 0.04); r2 = np.linspace(0, 1, fx)
            m[:, :fx] *= r2[None]; m[:, -fx:] *= r2[::-1][None]
            self.fgmask = Image.fromarray((m * 255).astype(np.uint8))
        else:
            sc = max(W / im.width, H / im.height) * M
            self.img = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)

    def frame(self, tl):
        s = self.s; d = s["t1"] - s["t0"]; p = ease_io(tl / d) * 0.85 + (tl / d) * 0.15
        z = s["z"][0] + (s["z"][1] - s["z"][0]) * p
        dx = s["pan"][0] + (s["pan"][2] - s["pan"][0]) * p
        dy = s["pan"][1] + (s["pan"][3] - s["pan"][1]) * p
        W, H = self.W, self.H
        if self.landscape:
            out = crop_zoom(self.bg, W, H, 1.0 + (z - 1) * 0.4, -dx * 0.5, dy)   # parallax lambat
            fw = int(self.fg.width * z / 1.0 * 0.86); fh = int(self.fg.height * z * 0.86)
            fg = self.fg.resize((fw, fh), Image.BILINEAR); mk = self.fgmask.resize((fw, fh), Image.BILINEAR)
            x = (W - fw) // 2 + int(dx * W); y = (H - fh) // 2 + int(H * 0.0)
            out.paste(fg, (x, y), mk)
            return np.asarray(out)
        return np.asarray(crop_zoom(self.img, W, H, z, dx, dy))

def crop_zoom(img, W, H, z, dx, dy):
    """Ambil kawasan bersaiz (W,H)/z' dari img (yang sudah cover*1.25), resize ke W,H."""
    iw, ih = img.size
    base = min(iw / W, ih / H)           # skala img relatif output
    cw, ch = W * base / (z * 1.0) / 1.25 * 1.25 / 1.0, H * base / z
    cw = W * base / z; ch = H * base / z
    cw = min(cw, iw); ch = min(ch, ih)
    cx = iw / 2 + dx * iw; cy = ih / 2 + dy * ih
    x0 = clamp(cx - cw / 2, 0, iw - cw); y0 = clamp(cy - ch / 2, 0, ih - ch)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

class VideoShot:
    def __init__(self, s, W, H):
        self.s, self.W, self.H = s, W, H
        f = os.path.join(A, "videos", s["src"] + ".mp4")
        dur = (s["t1"] - s["t0"]) * s.get("speed", 1) + 0.3
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s["src_in"]), "-t", str(dur), "-i", f,
                              "-vf", "fps=60,scale=360:640", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        self.frames = np.frombuffer(raw, np.uint8).reshape(-1, 640, 360, 3)
        self.cache = {}

    def frame(self, tl):
        s = self.s
        i = min(int(round(tl * s.get("speed", 1) * 60)), len(self.frames) - 1)
        if i not in self.cache:
            g = (grade(self.frames[i], s.get("dark", 0)) * 255).astype(np.uint8)
            im = Image.fromarray(g).resize((int(self.W * 1.25), int(self.H * 1.25)), Image.LANCZOS)
            if self.W >= 1080: im = im.filter(ImageFilter.UnsharpMask(2, 60, 2))
            self.cache = {i: im}
        d = s["t1"] - s["t0"]; p = ease_io(tl / d)
        z = s["z"][0] + (s["z"][1] - s["z"][0]) * p
        dx = s["pan"][0] + (s["pan"][2] - s["pan"][0]) * p
        dy = s["pan"][1] + (s["pan"][3] - s["pan"][1]) * p
        return np.asarray(crop_zoom(self.cache[i], self.W, self.H, z, dx, dy))

# ------------------------------------------------------------------ text: gold 3D
GOLD_STOPS = [(0.0, (255, 246, 205)), (0.30, (238, 196, 98)), (0.50, (150, 98, 30)),
              (0.56, (196, 142, 52)), (0.78, (250, 216, 130)), (1.0, (255, 240, 190))]
def vgrad(h, stops):
    y = np.linspace(0, 1, h)
    cols = np.zeros((h, 3), np.float32)
    for c in range(3):
        cols[:, c] = np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops])
    return cols

def text_mask(text, f, tracking=0):
    asc, desc = f.getmetrics()
    widths = [f.getlength(ch) for ch in text]
    W = int(sum(widths) + tracking * (len(text) - 1) + 4)
    m = Image.new("L", (max(W, 1), asc + desc + 4), 0)
    d = ImageDraw.Draw(m); x = 2
    for ch, w in zip(text, widths):
        d.text((x, 2), ch, font=f, fill=255); x += w + tracking
    bb = m.getbbox() or (0, 0, 1, 1)
    return m.crop(bb)

_gcache = {}
def gold3d(text, size, tracking, sc, fontname="Cinzel", weight=800):
    key = (text, int(size * sc), int(tracking * sc), fontname)
    if key in _gcache: return _gcache[key]
    f = font(fontname, size * sc, weight)
    m = text_mask(text, f, tracking * sc)
    depth = max(2, int(size * sc * 0.07)); pad = int(size * sc * 0.5)
    w, h = m.width + pad * 2, m.height + pad * 2
    M = np.zeros((h, w), np.float32); M[pad:pad + m.height, pad:pad + m.width] = np.asarray(m) / 255.0
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    # bayang lembut
    sh = Image.fromarray((M * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(size * sc * 0.10))
    shm = np.roll(np.asarray(sh) / 255.0, (int(depth * 1.6), int(depth * 0.6)), (0, 1)) * 0.75
    a = np.maximum(a, shm)
    # extrusion (dari belakang ke depan)
    for k in range(depth, 0, -1):
        mk = np.roll(M, (k, int(k * 0.35)), (0, 1))
        t = k / depth
        col = np.array([95, 62, 20], np.float32) * (1 - t) + np.array([38, 24, 8], np.float32) * t
        rgb = rgb * (1 - mk[..., None]) + mk[..., None] * col / 255.0
        a = np.maximum(a, mk)
    # muka emas
    face = np.repeat(vgrad(h, GOLD_STOPS)[:, None, :], w, 1) / 255.0
    rows = np.where(M.max(1) > 0)[0]
    if len(rows):
        y0, y1 = rows[0], rows[-1]
        face = np.repeat(vgrad(y1 - y0 + 1, GOLD_STOPS)[:, None, :], w, 1) / 255.0
        full = np.zeros((h, w, 3), np.float32); full[y0:y1 + 1] = face; face = full
    # bevel: tepi atas-kiri terang, bawah-kanan gelap
    hl = np.clip(M - np.roll(M, (2, 2), (0, 1)), 0, 1)
    dk = np.clip(M - np.roll(M, (-2, -2), (0, 1)), 0, 1)
    face = face + hl[..., None] * 0.45 - dk[..., None] * 0.25
    rgb = rgb * (1 - M[..., None]) + M[..., None] * np.clip(face, 0, 1)
    a = np.maximum(a, M)
    res = (rgb, a, M)
    _gcache[key] = res
    return res

def flat_text(text, size, sc, fontname="Montserrat", weight=600, color=(255, 255, 255), tracking=0, shadow=True):
    f = font(fontname, size * sc, weight)
    m = text_mask(text, f, tracking * sc)
    pad = int(size * sc * 0.4)
    w, h = m.width + pad * 2, m.height + pad * 2
    M = np.zeros((h, w), np.float32); M[pad:pad + m.height, pad:pad + m.width] = np.asarray(m) / 255.0
    rgb = np.ones((h, w, 3), np.float32) * np.array(color, np.float32) / 255.0
    a = M.copy()
    if shadow:
        sh = np.asarray(Image.fromarray((M * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(size * sc * 0.12))) / 255.0
        sh = np.roll(sh, (int(size * sc * 0.05), 0), (0, 1)) * 0.8
        rgb = rgb * M[..., None]
        a = np.maximum(M, sh)
        rgb = np.where(a[..., None] > 0, rgb / np.maximum(a[..., None], 1e-4), 0)
    return rgb, a, M

def gold_flat(text, size, sc, fontname="Montserrat", weight=700, tracking=0):
    rgb, a, M = flat_text(text, size, sc, fontname, weight, (255, 255, 255), tracking)
    h = rgb.shape[0]
    rows = np.where(M.max(1) > 0)[0]
    g = np.zeros_like(rgb)
    if len(rows):
        y0, y1 = rows[0], rows[-1]
        g[y0:y1 + 1] = vgrad(y1 - y0 + 1, [(0, (255, 236, 170)), (0.5, (222, 170, 72)), (1, (250, 212, 120))])[:, None, :] / 255.0
    rgb = rgb * (1 - M[..., None]) + g * M[..., None]
    return rgb, a, M

def ink_w(layer):
    cols = np.where(layer[2].max(0) > 0.05)[0]
    return int(cols[-1] - cols[0] + 1) if len(cols) else 1

def blit(frame, layer, cx, cy, alpha=1.0, scale=1.0, blur=0.0, sweep=None):
    rgb, a, M = layer
    if scale != 1.0 or blur > 0.3:
        h, w = a.shape
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        def rs(x, ch):
            im = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))
            im = im.resize((nw, nh), Image.BILINEAR)
            if blur > 0.3: im = im.filter(ImageFilter.GaussianBlur(blur))
            return np.asarray(im).astype(np.float32) / 255.0
        rgb = rs(rgb, 3); a = rs(a, 1); M = rs(M, 1)
    h, w = a.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    H, W = frame.shape[:2]
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0: return
    sl = (slice(fy0 - y0, fy1 - y0), slice(fx0 - x0, fx1 - x0))
    lr, la, lm = rgb[sl], a[sl] * alpha, M[sl]
    if sweep is not None:
        yy, xx = np.mgrid[sl[0], sl[1]]
        pos = (xx + yy * 0.45) / (w + h * 0.45)
        band = np.exp(-((pos - sweep) / 0.06) ** 2) * 0.85
        lr = np.clip(lr + (band * lm)[..., None] * np.array([1.0, 0.95, 0.8]), 0, 1)
    region = frame[fy0:fy1, fx0:fx1]
    region[:] = region * (1 - la[..., None]) + lr * la[..., None]

# ------------------------------------------------------------------ FX
class FX:
    def __init__(self, W, H, fps):
        self.W, self.H = W, H
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2)
        self.vig = (1 - 0.62 * np.clip(r / 1.25, 0, 1) ** 2.4)[..., None].astype(np.float32)
        rng = np.random.default_rng(7)
        self.grain = [rng.normal(0, 0.022, (H, W, 1)).astype(np.float32) for _ in range(6)]
        # partikel emas
        self.parts = [dict(x=rng.uniform(0, 1), y=rng.uniform(0, 1), r=rng.uniform(1.5, 5.5), vy=rng.uniform(-0.035, -0.012),
                           vx=rng.uniform(-0.006, 0.006), ph=rng.uniform(0, 6.28), sp=rng.uniform(0.6, 2.0)) for _ in range(70)]
        s = int(48 * W / 1080) | 1
        g = np.mgrid[-s:s + 1, -s:s + 1].astype(np.float32)
        d = np.sqrt(g[0] ** 2 + g[1] ** 2) / s
        self.sprite = (np.exp(-(d * 4.5) ** 2) + 0.35 * np.exp(-(d * 1.6) ** 2)).astype(np.float32)
        self.spr_s = s
        # light leak (jingga-emas)
        ly, lx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        self.leak_base = (lx / (W / 4), ly / (H / 4))

    def particles(self, frame, t, amt):
        if amt <= 0: return
        W, H, sc = self.W, self.H, self.W / 1080
        col = np.array([1.0, 0.80, 0.42], np.float32)
        for p in self.parts:
            x = ((p["x"] + p["vx"] * t + 0.01 * math.sin(t * 0.7 + p["ph"])) % 1) * W
            y = ((p["y"] + p["vy"] * t) % 1) * H
            tw = 0.55 + 0.45 * math.sin(t * p["sp"] + p["ph"])
            rs = p["r"] * sc / 5.5
            s = max(2, int(self.spr_s * rs))
            spr = self.sprite if s == self.spr_s else np.asarray(Image.fromarray((self.sprite * 255).astype(np.uint8)).resize((2 * s + 1, 2 * s + 1))) / 255.0
            x0, y0 = int(x) - s, int(y) - s
            fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + 2 * s + 1), min(H, y0 + 2 * s + 1)
            if fx1 <= fx0 or fy1 <= fy0: continue
            sp = spr[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
            frame[fy0:fy1, fx0:fx1] += sp[..., None] * col * (0.55 * tw * amt)

    def leak(self, frame, k, seed):
        if k <= 0.01: return
        lx, ly = self.leak_base
        cx = 0.15 + 0.7 * ((seed * 0.37) % 1); cy = 0.2 + 0.5 * ((seed * 0.61) % 1)
        d = np.exp(-(((lx - cx) / 0.55) ** 2 + ((ly - cy) / 0.35) ** 2))
        im = Image.fromarray((d * 255).astype(np.uint8)).resize((self.W, self.H), Image.BILINEAR)
        d = np.asarray(im).astype(np.float32)[..., None] / 255.0
        frame += d * np.array([1.0, 0.62, 0.22], np.float32) * k * 0.9

    def volumetric(self, frame, t, amt):
        """sinar cahaya lembut dari atas (god rays) untuk babak tajuk"""
        if amt <= 0: return
        if not hasattr(self, "rays"):
            W, H = self.W // 4, self.H // 4
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            ang = np.arctan2(xx - W * 0.5, yy + H * 0.15)
            self.ray_ang = ang; self.ray_fall = np.exp(-(yy / (H * 0.75)) ** 2) * np.exp(-((xx - W / 2) / (W * 0.6)) ** 2)
            self.rays = True
        r = (0.5 + 0.5 * np.sin(self.ray_ang * 22 + t * 0.6)) * (0.5 + 0.5 * np.sin(self.ray_ang * 9 - t * 0.4))
        r = r * self.ray_fall
        im = Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).resize((self.W, self.H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
        frame += (np.asarray(im).astype(np.float32) / 255.0)[..., None] * np.array([1.0, 0.78, 0.4], np.float32) * 0.22 * amt

    def finish(self, frame, fi):
        frame *= self.vig
        frame += self.grain[fi % 6]
        # bar letterbox nipis atas/bawah (cinematic)
        return frame

# ------------------------------------------------------------------ text renderers
class Texts:
    def __init__(self, W, H, preview_flags=False):
        self.W, self.H, self.sc = W, H, W / 1080
        self.flags = preview_flags

    def draw(self, f, t):
        sc, W, H = self.sc, self.W, self.H
        for tx in TL.TEXTS:
            k = tx["kind"]
            t0 = tx.get("t0", tx.get("words", [[0, 0]])[0][1]); t1 = tx["t1"]
            if t < t0 - 0.01 or t > t1: continue
            if k in ("gold3d", "kinetic"):
                lt = t - t0; dur = t1 - t0
                a = env(t, t0, t1, 0.5 if k == "gold3d" else 0.25, 0.45)
                trk0 = tx["size"] * (0.9 if k == "gold3d" else 0.5)
                trk = tx["size"] * 0.04 + (trk0 - tx["size"] * 0.04) * (1 - ease_out(lt / (1.6 if k == "gold3d" else 0.6)))
                trk += tx["size"] * 0.03 * (lt / dur)                       # drift tracking perlahan
                layer = gold3d(tx["text"], tx["size"], round(trk / 4) * 4, sc)
                fit = min(1.0, W * 0.86 / max(1, ink_w(layer) * 1.05))
                scale = fit * (1.12 - 0.12 * ease_out(lt / 0.7)) * (1 + 0.04 * lt / dur)   # push-in
                blur = 10 * sc * (1 - ease_out(lt / 0.45))
                sweep = -0.3 + 1.6 * clamp((lt - (0.9 if k == "gold3d" else 0.25)) / 1.3)
                blit(f, layer, W / 2, H * tx["y"], a, scale, blur, sweep)
            elif k == "subtitle_gold":
                lt = t - t0; a = env(t, t0, t1, 0.6, 0.45)
                trk = 26 - 14 * ease_out(lt / 1.8)
                layer = gold_flat(tx["text"], tx["size"], sc, "Montserrat", 600, round(trk))
                blit(f, layer, W / 2, H * tx["y"] + 18 * sc * (1 - ease_out(lt / 0.8)), a)
                # garis emas halus
                lw = int(W * 0.30 * ease_out((lt - 0.3) / 1.0)); y = int(H * tx["y"] + tx["size"] * sc * 0.95)
                if lw > 2:
                    f[y:y + max(1, int(2 * sc)), W // 2 - lw // 2:W // 2 + lw // 2] = f[y:y + max(1, int(2 * sc)), W // 2 - lw // 2:W // 2 + lw // 2] * (1 - a * 0.9) + np.array([0.95, 0.78, 0.4]) * a * 0.9
            elif k == "editorial":
                words = tx["words"]
                fn = "Cormorant"; wt = 600
                layers = [gold_flat(w, tx["size"], sc, fn, 700) if tx.get("gold") else flat_text(w, tx["size"], sc, fn, wt) for w, _ in words]
                gap = tx["size"] * sc * 0.26
                widths = [ink_w(l) for l in layers]
                total = sum(widths) + gap * (len(words) - 1)
                if total > W * 0.9:   # pecah 1 perkataan/baris
                    for i, ((w, wt0), l) in enumerate(zip(words, layers)):
                        a = env(t, wt0, t1, 0.5, 0.5); lt = t - wt0
                        blit(f, l, W / 2, H * tx["y"] + i * tx["size"] * sc * 1.05 + 30 * sc * (1 - ease_out(lt / 0.6)), a, 1.0, 6 * sc * (1 - ease_out(lt / 0.4)))
                else:
                    x = W / 2 - total / 2
                    for (w, wt0), l, wd in zip(words, layers, widths):
                        a = env(t, wt0, t1, 0.5, 0.5); lt = t - wt0
                        blit(f, l, x + wd / 2, H * tx["y"] + 24 * sc * (1 - ease_out(lt / 0.6)), a, 1.0, 6 * sc * (1 - ease_out(lt / 0.4)))
                        x += wd + gap
            elif k == "lower":
                self.lower(f, t, t0, t1, tx["who"])
            elif k == "card":
                self.card(f, t, t0, t1)
            elif k == "footer":
                a = env(t, t0, t1, 0.6, 0.5)
                I = TL.INFO
                for i, line in enumerate([I["tarikh"], I["tempat_1"] + ", " + I["tempat_2"]]):
                    blit(f, flat_text(line, 30, sc, "Montserrat", 500, (235, 228, 210)), W / 2, H * (0.80 + i * 0.026), a)
        self.subs(f, t)

    def panel(self, f, x0, y0, x1, y1, a):
        x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        reg = f[y0:y1, x0:x1]
        reg[:] = reg * (1 - 0.62 * a) + np.array([0.01, 0.07, 0.05]) * 0.62 * a
        g = np.array([0.93, 0.76, 0.38])
        t = max(1, int(3 * self.sc))
        f[y0:y0 + t, x0:x1] = f[y0:y0 + t, x0:x1] * (1 - a) + g * a

    def lower(self, f, t, t0, t1, who):
        W, H, sc = self.W, self.H, self.sc
        I = TL.INFO
        a = env(t, t0, t1, 0.5, 0.4); lt = t - t0
        name, role = I[f"pen{who}_nama"], I[f"pen{who}_jawatan"]
        y = H * 0.575
        slide = (1 - ease_out(lt / 0.6))
        x0 = W * 0.07 - 80 * sc * slide
        bw = W * 0.86 * ease_out(lt / 0.5)
        if bw > 4:
            self.panel(f, x0, y, x0 + bw, y + 130 * sc, a)
            bar = f[int(y):int(y + 130 * sc), int(x0):int(x0 + 8 * sc)]
            bar[:] = bar * (1 - a) + np.array([0.93, 0.76, 0.38]) * a
        n = gold_flat(name, 33, sc, "Montserrat", 700)
        r = flat_text(role, 27, sc, "Montserrat", 500, (240, 240, 235))
        nf = min(1.0, W * 0.78 / ink_w(n))
        a2 = env(t, t0 + 0.2, t1, 0.4, 0.3)
        blit(f, n, x0 + 34 * sc + ink_w(n) * nf / 2, y + 44 * sc, a2, nf)
        blit(f, r, x0 + 34 * sc + ink_w(r) / 2, y + 94 * sc, env(t, t0 + 0.35, t1, 0.4, 0.3))

    def card(self, f, t, t0, t1):
        W, H, sc = self.W, self.H, self.sc
        I = TL.INFO
        a = env(t, t0, t1, 0.6, 0.5); lt = t - t0
        y0 = H * 0.30; y1 = H * 0.62
        self.panel(f, W * 0.06, y0, W * 0.94, y1, a * ease_out(lt / 0.5))
        items = [
            (flat_text("TAJUK", 26, sc, "Montserrat", 700, (225, 190, 110), tracking=10), 0.045, 0.2),
            (gold3d(I["tajuk_1"].upper(), 66, 4, sc, "Cinzel", 800), 0.105, 0.35),
            (flat_text(I["tajuk_2"], 70, sc, "Cormorant", 700, (255, 255, 255)), 0.17, 0.55),
            (flat_text(I["tarikh"], 30, sc, "Montserrat", 500, (240, 236, 225)), 0.235, 0.85),
            (flat_text(I["tempat_1"], 32, sc, "Montserrat", 600, (240, 236, 225)), 0.27, 1.0),
            (flat_text(I["tempat_2"], 30, sc, "Montserrat", 500, (225, 190, 110)), 0.297, 1.1),
        ]
        for layer, yy, d in items:
            aa = env(t, t0 + d, t1, 0.45, 0.45)
            blit(f, layer, W / 2, y0 - H * 0.30 + H * yy + H * 0.30 + 20 * sc * (1 - ease_out((lt - d) / 0.5)), aa,
                 sweep=(-0.3 + 1.6 * clamp((lt - d - 0.4) / 1.2)) if layer[0].shape[0] > 100 * sc and d == 0.35 else None)

    def subs(self, f, t):
        W, H, sc = self.W, self.H, self.sc
        for li, line in enumerate(TL.SUBS):
            ls, le = line[0][0], line[-1][1]
            nxt = TL.SUBS[li + 1][0][0] if li + 1 < len(TL.SUBS) else 1e9
            le = min(le + 0.45, nxt - 0.02) if nxt > le - 0.01 else le + 0.45
            if not (ls - 0.05 <= t <= le): continue
            a_line = env(t, ls - 0.05, le, 0.1, 0.12)
            # susun perkataan; maksimum 2 baris
            layers = []
            for (ws, we, w) in line:
                key = w.startswith("*"); txt = w.lstrip("*")
                l = gold3d(txt, 52, 1, sc, "Montserrat", 800) if key else flat_text(txt, 50, sc, "Montserrat", 700)
                layers.append((ws, l, key))
            ws_ = [ink_w(l) for _, l, _ in layers]
            space = 16 * sc; maxw = W * 0.84
            rows, cur, cw = [], [], 0
            for i, w in enumerate(ws_):
                if cur and cw + space + w > maxw: rows.append(cur); cur, cw = [], 0
                cur.append(i); cw += (space if len(cur) > 1 else 0) + w
            rows.append(cur)
            base = H * 0.735
            for ri, row in enumerate(rows[:2]):
                tw = sum(ws_[i] for i in row) + space * (len(row) - 1)
                x = W / 2 - tw / 2; y = base + ri * 72 * sc
                for i in row:
                    st, l, key = layers[i]
                    a = a_line * ease_out((t - st + 0.05) / 0.15)
                    if a <= 0: x += ws_[i] + space; continue
                    sc_ = 1.0 + (0.25 if key else 0.0) * (1 - ease_out((t - st) / 0.3))
                    blit(f, l, x + ws_[i] / 2, y + 10 * sc * (1 - ease_out((t - st) / 0.2)), a, sc_)
                    x += ws_[i] + space

# ------------------------------------------------------------------ compositor
def active_shots(t):
    return [s for s in TL.SHOTS if s["t0"] - 1e-6 <= t < s["t1"]]

def render(W, H, fps, out, t_start=0, t_end=None, stills=None, preview=False):
    t_end = t_end or TL.DURATION
    fx = FX(W, H, fps); tx = Texts(W, H, preview)
    loaded = {}
    def get(s):
        k = id(s)
        if k not in loaded:
            loaded[k] = None if s["kind"] == "black" else (PhotoShot if s["kind"] == "photo" else VideoShot)(s, W, H)
        return loaded[k]
    proc = None
    if out:
        proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                 "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium" if not preview else "veryfast",
                                 "-crf", "17" if not preview else "23", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    times = stills if stills else [t_start + i / fps for i in range(int((t_end - t_start) * fps))]
    for fi, t in enumerate(times):
        # bebaskan shot lama
        for s in TL.SHOTS:
            if id(s) in loaded and t > s["t1"] + 0.1: del loaded[id(s)]
        act = active_shots(t)
        frame = np.zeros((H, W, 3), np.float32)
        for idx, s in enumerate(act):
            lt = t - s["t0"]
            img = np.zeros((H, W, 3), np.float32) if s["kind"] == "black" else get(s).frame(lt).astype(np.float32) / 255.0
            if idx == 0:
                frame = img.copy(); continue
            xf = s.get("xf", TL.XF); tr = s.get("tr", "fade")
            k = 1.0 if tr == "cut" else ease_io(lt / xf)
            if tr == "mask":   # wipe diagonal lembut
                yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
                pos = (xx * 0.6 + yy * 0.4)
                m = np.clip((k * 1.4 - pos) / 0.25, 0, 1)[..., None]
                frame = frame * (1 - m) + img * m
            else:
                frame = frame * (1 - k) + img * k
            if tr == "leak":
                fx.leak(frame, math.sin(math.pi * clamp(lt / (xf * 2.2))) * 0.8, s["t0"])
        # partikel & cahaya volumetrik: kuat pada pembukaan & penutup
        p_amt = 0.35 + 0.65 * max(env(t, 0.0, 7.4, 1.0, 0.8), env(t, 71.0, 80.0, 1.0, 1.5))
        fx.particles(frame, t, p_amt)
        fx.volumetric(frame, t, max(env(t, 1.0, 7.4, 1.5, 0.8), env(t, 72.0, 80.0, 1.5, 1.5)))
        # kegelapan teks belakang tajuk
        tx.draw(frame, t)
        frame = fx.finish(frame, fi)
        # fade masuk/keluar global
        g = clamp(t / 0.6) * clamp((TL.DURATION - t) / 1.4)
        frame *= g
        u8 = (np.clip(frame, 0, 1) * 255).astype(np.uint8)
        if stills:
            Image.fromarray(u8).save(os.path.join(OUT, f"still_{t:05.2f}.png"))
        else:
            proc.stdin.write(u8.tobytes())
        if fi % (fps * 5) == 0: print(f"  {t:6.2f}s", flush=True)
    if proc:
        proc.stdin.close(); proc.wait()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--final", action="store_true")
    ap.add_argument("--stills"); ap.add_argument("--w", type=int, default=None)
    ap.add_argument("--start", type=float, default=0); ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.stills:
        W = a.w or 540
        render(W, W * 16 // 9, 30, None, stills=[float(x) for x in a.stills.split(",")])
    elif a.preview:
        render(540, 960, 15, a.out or os.path.join(OUT, "_preview_video.mp4"), a.start, a.end, preview=True)
    elif a.final:
        render(1080, 1920, 30, a.out or os.path.join(OUT, "_final_video.mp4"), a.start, a.end)
