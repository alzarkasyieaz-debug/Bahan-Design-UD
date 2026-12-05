"""Cover / thumbnail generator: cover.py portrait|landscape|feed out.jpg"""
import sys, os
fmt, out = sys.argv[1], sys.argv[2]
sys.argv = ['overlay.py', 'portrait' if fmt != 'landscape' else 'landscape', 'x', 'y']
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import overlay as O
_b = open('base.py').read(); _ns = {}
exec(_b[_b.index('x = np.arange(256)'):_b.index('yy, xx = np.mgrid')], {'np': np}, _ns); LUT = _ns['LUT']

def warm(im):
    a = np.asarray(im.convert('RGB'))
    a = np.stack([LUT[:, 0][a[..., 0]], LUT[:, 1][a[..., 1]], LUT[:, 2][a[..., 2]]], -1).astype(np.float32)
    l = a.mean(-1, keepdims=True); a = l + (a - l) * 1.08
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

src = warm(Image.open('../src/photos/IMG_5191.JPG'))   # 2066x3672
sw, sh = src.size

def vignette(fr, strength=.45):
    w, h = fr.size; yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    m = (np.clip(d - .5, 0, 1) ** 1.5 * strength * 255).astype(np.uint8)
    v = Image.new('RGBA', (w, h), (4, 20, 14, 0)); v.putalpha(Image.fromarray(m)); fr.alpha_composite(v)

def grad_band(fr, y0, y1, a0, a1, col=(6, 30, 21)):
    w, h = fr.size
    g = np.linspace(a0, a1, y1 - y0)[:, None].repeat(w, 1)
    b = Image.new('RGBA', (w, y1 - y0), col + (0,)); b.putalpha(Image.fromarray((g * 255).astype(np.uint8)))
    fr.alpha_composite(b, (0, y0))

def badge(fr, x, y, cx_center=False):
    d = ImageDraw.Draw(fr)
    f1, f2 = O.font(O.CINZEL[900], 46), O.font(O.MONT[600], 28)
    w = max(f1.getlength('YB USTAZ ISMI'), f2.getlength('AHLI PARLIMEN PARIT')) + 70
    if cx_center: x = x - w / 2
    d.rounded_rectangle([x, y, x + w, y + 116], 10, fill=O.GREEN + (225,))
    d.rectangle([x, y, x + 8, y + 116], fill=O.GOLD + (255,))
    d.text((x + 34, y + 14), 'YB USTAZ ISMI', font=f1, fill=O.LGOLD)
    d.text((x + 36, y + 72), 'AHLI PARLIMEN PARIT', font=f2, fill=(255, 255, 255))

def title_block(fr, cx, cy, colw, scale=1.0):
    O.COLW = colw; O.S = scale
    b = O.Block(0, 99, cy, [
        ('HADIR', O.CINZEL[900], 200, 'gold3d', 0),
        ('BUKAN SEKADAR MERASMIKAN,', O.CINZEL[900], 64, 'white3d', 0),
        ('TETAPI MENYANTUNI', O.CINZEL[900], 92, 'gold3d', 0),
        ('DENGAN HATI', O.CINZEL[900], 92, 'gold3d', 0)], cx=cx, scrim=False, sweep_at=None, colw=colw, track_in=0)
    b.draw(fr, 5.0)

def foot(fr, cx, y, size=30, split=False):
    d = ImageDraw.Draw(fr); f = O.font(O.MONT[600], size)
    t = 'PROGRAM KHATAN BERAMAI-RAMAI  •  MASJID BANDAR UNIVERSITI, SERI ISKANDAR'
    if split or f.getlength(t) > fr.size[0] - 80:
        for i, ln in enumerate(['PROGRAM KHATAN BERAMAI-RAMAI', 'MASJID BANDAR UNIVERSITI, SERI ISKANDAR']):
            d.text((cx - f.getlength(ln) / 2, y + i * (size + 14)), ln, font=f, fill=(240, 232, 205) if i == 0 else O.GOLD)
    else:
        d.text((cx - f.getlength(t) / 2, y), t, font=f, fill=(240, 232, 205))

if fmt in ('portrait', 'feed'):
    W, H = (1080, 1920) if fmt == 'portrait' else (1080, 1350)
    # crop: faces in upper part of photo
    h = sw * H / W
    y0 = 0.02 * sh if fmt == 'portrait' else 0.06 * sh
    fr = src.crop((0, y0, sw, y0 + h)).resize((W, H), Image.LANCZOS).convert('RGBA')
    vignette(fr)
    if fmt == 'portrait':
        grad_band(fr, 980, 1920, 0, .92)
        title_block(fr, 540, 1390, 960)
        badge(fr, 540, 1640, cx_center=True)
        foot(fr, 540, 1790, 28)
    else:
        grad_band(fr, 640, 1350, 0, .93)
        title_block(fr, 540, 990, 960, .82)
        foot(fr, 540, 1250, 26)
        badge(fr, 60, 60)
else:
    W, H = 1920, 1080
    # right: photo (both faces); left: deep green editorial panel
    pw = 1040; ph_h = sw / pw * H                       # crop height in src px for full width
    cw = sw * 0.98; ch = cw * H / pw
    crop = src.crop((sw * 0.02, sh * 0.02, sw * 0.02 + cw, sh * 0.02 + ch)).resize((pw, H), Image.LANCZOS)
    fr = Image.new('RGBA', (W, H), (8, 36, 26, 255))
    bg = src.resize((W, int(sh * W / sw))).crop((0, 300, W, 300 + H)).filter(ImageFilter.GaussianBlur(40))
    fr.paste(bg, (0, 0)); fr.alpha_composite(Image.new('RGBA', (W, H), (6, 30, 21, 215)))
    fr.paste(crop, (W - pw, 0))
    # feather edge between panel and photo
    m = np.zeros((H, 260), np.float32) + np.linspace(1, 0, 260)[None, :]
    e = Image.new('RGBA', (260, H), (6, 30, 21, 0)); e.putalpha(Image.fromarray((m * 235).astype(np.uint8)))
    fr.alpha_composite(e, (W - pw, 0))
    title_block(fr, 500, 440, 740, 1.0)
    badge(fr, 500, 750, cx_center=True)
    foot(fr, 500, 920, 26, split=True)
    d = ImageDraw.Draw(fr); d.rectangle([56, 60, 63, 1020], fill=O.GOLD)
fr.convert('RGB').save(out, quality=94)
print('saved', out, fr.size)
