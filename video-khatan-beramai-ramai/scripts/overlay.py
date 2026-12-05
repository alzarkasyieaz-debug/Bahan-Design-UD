"""Pass C: 3D extruded / kinetic typography, lower third, chapters, subtitles, end card.
usage: overlay.py portrait|landscape base.mp4 out_video_noaudio.mp4"""
import sys, subprocess, numpy as np, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from timeline import layout, FPS

FMT, BASE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
POR = FMT == 'portrait'
W, H = (1080, 1920) if POR else (1920, 1080)
shots, TOTAL = layout()
NF = int(round(TOTAL * FPS))
F = '../fonts/'
CINZEL = {w: F + f'fontsource-cinzel-5.3.0/files/cinzel-latin-{w}-normal.woff' for w in (700, 900)}
MONT = {w: F + f'fontsource-montserrat-5.3.0/files/montserrat-latin-{w}-normal.woff' for w in (500, 600, 700)}
PLAY = {w: F + f'fontsource-playfair-display-5.3.0/files/playfair-display-latin-{w}-normal.woff' for w in (600, 800)}

GOLD = (212, 175, 55); LGOLD = (246, 226, 160); GREEN = (15, 61, 46); WHITE = (255, 255, 255)
ease_out = lambda p: 1 - (1 - p) ** 3
ease_in = lambda p: p ** 3
clamp = lambda v, a=0, b=1: max(a, min(b, v))

@functools.lru_cache(maxsize=64)
def font(path, size): return ImageFont.truetype(path, size)

def text_mask(text, path, size, tracking):
    f = font(path, size)
    asc, desc = f.getmetrics()
    widths = [f.getlength(c) for c in text]
    tw = sum(widths) + tracking * size * (len(text) - 1)
    pad = int(size * 0.6)
    m = Image.new('L', (int(tw) + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(m); x = pad
    for c, w in zip(text, widths):
        d.text((x, pad), c, font=f, fill=255); x += w + tracking * size
    return m, pad

def gradient(size, top, bottom, mid=None):
    w, h = size
    t = np.linspace(0, 1, h)[:, None, None]
    top, bottom = np.array(top, np.float32), np.array(bottom, np.float32)
    if mid is not None:
        mid = np.array(mid, np.float32)
        g = np.where(t < .5, top + (mid - top) * (t / .5), mid + (bottom - mid) * ((t - .5) / .5))
    else: g = top + (bottom - top) * t
    return np.broadcast_to(g, (h, w, 3)).astype(np.uint8)

@functools.lru_cache(maxsize=256)
def render_line(text, path, size, style, tracking):
    """returns (RGBA image, face mask np.float32, pad) for one line of text"""
    m, pad = text_mask(text, path, size, tracking)
    is3d = style.endswith('3d')
    depth = max(3, int(size * 0.09)) if is3d else 0
    W_, H_ = m.size[0] + depth + 8, m.size[1] + depth + 8
    out = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    # soft drop shadow (depth of field feel)
    sh = Image.new('L', (W_, H_), 0); sh.paste(m, (depth + 4, depth + 6))
    sh = sh.filter(ImageFilter.GaussianBlur(size * 0.09))
    out.paste(Image.new('RGBA', (W_, H_), (0, 0, 0, 255)), (0, 0), sh.point(lambda v: int(v * .65)))
    if is3d:  # extrusion: stacked layers dark-green -> deep gold
        for i in range(depth, 0, -1):
            k = i / depth
            col = tuple(int(a * k + b * (1 - k)) for a, b in zip((20, 40, 28), (120, 92, 25)))
            out.paste(Image.new('RGBA', (W_, H_), col + (255,)), (0, 0), _shift(m, i * 0.7, i, W_, H_))
    face = gradient(m.size, (255, 247, 214), (176, 128, 30), (236, 196, 92)) if style.startswith('gold') else \
           gradient(m.size, (255, 255, 255), (222, 216, 200))
    fimg = Image.fromarray(face, 'RGB').convert('RGBA'); fimg.putalpha(m)
    out.alpha_composite(fimg, (0, 0))
    # top bevel highlight
    if is3d:
        hl = Image.fromarray(np.clip(np.asarray(m, np.int16) - np.asarray(_shift(m, 0, 2, *m.size), np.int16), 0, 255).astype(np.uint8))
        out.paste(Image.new('RGBA', m.size, (255, 255, 240, 255)), (0, 0), hl.point(lambda v: int(v * .5)))
    fm = np.zeros((H_, W_), np.float32); fm[:m.size[1], :m.size[0]] = np.asarray(m, np.float32) / 255
    return out, fm, pad

def _shift(m, dx, dy, W_, H_):
    c = Image.new('L', (W_, H_), 0); c.paste(m, (int(round(dx)), int(round(dy)))); return c

@functools.lru_cache(maxsize=256)
def vbox(text, path, size):
    m, pad = text_mask(text, path, size, 0.04)
    b = m.getbbox(); return b[1], b[3]

def fit_size(text, path, size, tracking, maxw):
    while size > 12:
        m, pad = text_mask(text, path, size, tracking)
        if m.size[0] - 2 * pad <= maxw: return size
        size -= 2
    return size

def sweep(img, fm, p):
    """gold light sweep across face (p 0..1)"""
    a = np.asarray(img).astype(np.float32)
    h, w = fm.shape
    xx = np.arange(w)[None, :] + np.arange(h)[:, None] * 0.35
    c = -0.3 * w + p * 1.6 * w
    band = np.exp(-((xx - c) / (w * 0.07)) ** 2) * fm * 0.75
    a[..., :3] += band[..., None] * (255 - a[..., :3]) * np.array([1, .95, .8])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

# ---------------- element definitions ----------------
CX = W // 2 if POR else 1390          # text column centre (landscape: right column, beside picture panel)
COLW = 940 if POR else 860
S = 1.0 if POR else 0.86

def Y(py, ly): return int((py if POR else ly) * H)

class Block:
    """lines: list of (text, fontpath, size, style, delay). Lines stacked & centred at (cx, cy)."""
    def __init__(s, t0, t1, cy, lines, cx=None, gap=0.24, scrim=True, sweep_at=1.0, colw=None, track_in=0.35):
        s.t0, s.t1, s.cy, s.cx = t0, t1, cy, cx or CX
        s.gap, s.scrim, s.sweep_at, s.track_in = gap, scrim, sweep_at, track_in
        cw = colw or COLW
        s.lines = []
        for text, path, size, style, delay in lines:
            sz = fit_size(text, path, int(size * S), 0.04, cw)
            s.lines.append((text, path, sz, style, delay))
    def draw(s, fr, t):
        if not (s.t0 <= t < s.t1): return
        out_p = clamp((t - (s.t1 - 0.5)) / 0.5)
        # stacked heights
        vb = [vbox(tx, pa, sz) for tx, pa, sz, st, _ in s.lines]      # visual (ink) top/bottom
        hs = [b - a for a, b in vb]
        gaps = [0] + [s.gap * (p[2] + c[2]) / 2 + (0.1 * p[2] if p[3].endswith('3d') else 0) + (0.55 * c[2] if p[3].endswith('3d') and not c[3].endswith('3d') else 0)
                      for p, c in zip(s.lines, s.lines[1:])]
        total_h = sum(hs) + sum(gaps)
        y = s.cy - total_h / 2
        if s.scrim:
            a = clamp((t - s.t0) / 0.6) * (1 - out_p)
            scrim(fr, s.cx, s.cy, COLW * 0.75 + 120, total_h * 0.9 + 140, 0.5 * a)
        for (tx, pa, sz, st, dl), hh, (vtop, _), gp in zip(s.lines, hs, vb, gaps):
            y += gp
            lt = t - s.t0 - dl
            if lt >= 0:
                p = ease_out(clamp(lt / 0.75))
                track = 0.04 + s.track_in * (1 - p)           # smooth text tracking
                img, fm, pad = render_line(tx, pa, sz, st, round(track, 3) if p < 1 else 0.04)
                if p >= 1 and s.sweep_at is not None and 0 <= lt - s.sweep_at <= 1.3 and st.startswith('gold'):
                    img = sweep(img, fm, (lt - s.sweep_at) / 1.3)
                alpha = p * (1 - out_p)
                dy = 45 * (1 - p) - 25 * ease_in(out_p)
                blur = 6 * (1 - p) + 4 * out_p            # motion blur on entry/exit
                if blur > 0.4: img = img.filter(ImageFilter.GaussianBlur(blur))
                if p < 1: img = img.resize((int(img.size[0] * (1 + .06 * (1 - p))), int(img.size[1] * (1 + .06 * (1 - p)))), Image.BILINEAR)
                sc = img.size[1] / render_line(tx, pa, sz, st, 0.04)[0].size[1]
                paste(fr, img, s.cx - img.size[0] / 2, y - vtop * sc + dy, alpha)
            y += hh
        return

def paste(fr, img, x, y, alpha):
    if alpha <= 0.003: return
    if alpha < 1:
        a = img.getchannel('A').point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
    fr.alpha_composite(img, (int(x), int(y)))

_scrim_cache = {}
def scrim(fr, cx, cy, w, h, a):
    if a <= 0.01: return
    key = (int(w), int(h))
    if key not in _scrim_cache:
        sw, sh = int(w * 1.6), int(h * 1.8)
        yy, xx = np.mgrid[0:sh, 0:sw]
        d = ((xx - sw / 2) / (sw / 2)) ** 2 + ((yy - sh / 2) / (sh / 2)) ** 2
        m = np.clip(1 - d, 0, 1) ** 1.4
        _scrim_cache[key] = (m, sw, sh)
    m, sw, sh = _scrim_cache[key]
    im = Image.new('RGBA', (sw, sh), (6, 22, 16, 0)); im.putalpha(Image.fromarray((m * 255 * a).astype(np.uint8)))
    fr.alpha_composite(im, (int(cx - sw / 2), int(cy - sh / 2)))

class Chapter:
    def __init__(s, t0, t1, num, label): s.t0, s.t1, s.num, s.label = t0, t1, num, label
    def draw(s, fr, t):
        if not (s.t0 <= t < s.t1): return
        p = ease_out(clamp((t - s.t0) / 0.6)); o = clamp((t - (s.t1 - .4)) / .4)
        a = p * (1 - o)
        x = (80 if POR else 1000) ; y = (230 if POR else 120)
        d = ImageDraw.Draw(fr)
        lw = int(90 * p)
        lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rectangle([x, y + 30, x + lw, y + 33], fill=GOLD + (int(255 * a),))
        dl.text((x, y - 18), s.num, font=font(MONT[700], 30), fill=GOLD + (int(255 * a),))
        dl.text((x + 110 * p, y + 14), s.label, font=font(MONT[600], 34), fill=WHITE + (int(240 * a),),
                stroke_width=2, stroke_fill=(0, 0, 0, int(120 * a)))
        fr.alpha_composite(lay)

class LowerThird:
    def __init__(s, t0, t1, name, role): s.t0, s.t1, s.name, s.role = t0, t1, name, role
    def draw(s, fr, t):
        if not (s.t0 <= t < s.t1): return
        p = ease_out(clamp((t - s.t0) / 0.7)); o = clamp((t - (s.t1 - .5)) / .5); a = p * (1 - o)
        x = 70 if POR else 1000; y = 1330 if POR else 820
        lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        bw = int(640 * p)
        d.rounded_rectangle([x, y, x + bw, y + 150], 10, fill=GREEN + (int(215 * a),))
        d.rectangle([x, y, x + 9, y + 150], fill=GOLD + (int(255 * a),))
        if p > .3:
            ta = clamp((p - .3) / .7) * (1 - o)
            d.text((x + 34, y + 20), s.name, font=font(CINZEL[900], 58), fill=LGOLD + (int(255 * ta),))
            d.text((x + 36, y + 92), s.role, font=font(MONT[500], 34), fill=WHITE + (int(235 * ta),))
        fr.alpha_composite(lay)

class Sub:
    def __init__(s, t0, t1, text): s.t0, s.t1, s.text = t0, t1, text
    def draw(s, fr, t):
        if not (s.t0 <= t < s.t1): return
        a = clamp((t - s.t0) / .12) * clamp((s.t1 - t) / .12)
        f = font(MONT[600], 46 if POR else 42)
        maxw = 900 if POR else 1500
        words, lines, cur = s.text.split(), [], ''
        for w in words:
            tt = (cur + ' ' + w).strip()
            if f.getlength(tt) > maxw and cur: lines.append(cur); cur = w
            else: cur = tt
        lines.append(cur)
        lh = 60 if POR else 54
        y0 = (1480 if POR else 960) - lh * (len(lines) - 1)
        lay = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i, ln in enumerate(lines):
            lw = f.getlength(ln); cx = W / 2
            d.rounded_rectangle([cx - lw / 2 - 22, y0 + i * lh - 8, cx + lw / 2 + 22, y0 + i * lh + lh - 4], 12, fill=(0, 0, 0, int(150 * a)))
            d.text((cx - lw / 2, y0 + i * lh), ln, font=f, fill=(255, 255, 255, int(255 * a)))
        fr.alpha_composite(lay)

class EndCard:
    def __init__(s, t0): s.t0 = t0
    def draw(s, fr, t):
        if t < s.t0: return
        p = ease_out(clamp((t - s.t0) / 1.0))
        bl = fr.filter(ImageFilter.GaussianBlur(14 * p))
        dark = Image.new('RGBA', fr.size, (5, 25, 18, int(170 * p)))
        bl.alpha_composite(dark); fr.paste(bl)
        cx = W // 2
        sub = [Block(s.t0 + .5, TOTAL + 1, (900 if POR else 470), [
            ('YB USTAZ ISMI', CINZEL[900], 112, 'gold3d', 0),
            ('Ahli Parlimen Parit', MONT[600], 48, 'white', .45)], cx=cx, scrim=False, sweep_at=.9, colw=900 if POR else 1300)]
        for b in sub: b.draw(fr, t)
        # gold rules + programme line
        a = clamp((t - s.t0 - 1.1) / .8)
        d = ImageDraw.Draw(fr)
        y1 = 1110 if POR else 640
        lw = 260 * a
        d.rectangle([cx - lw, y1, cx + lw, y1 + 2], fill=GOLD + (int(255 * a),))
        for i, ln in enumerate(['Program Khatan Beramai-ramai', 'Masjid Bandar Universiti, Seri Iskandar']):
            f = font(MONT[500], 34 if POR else 30)
            d.text((cx - f.getlength(ln) / 2, y1 + 30 + i * 46), ln, font=f, fill=(235, 230, 215, int(230 * a)))

ELS = []
# --- Opening hook title (editorial)
ELS.append(Block(1.6, 10.9, Y(.70, .5), [
    ('DEKAT DENGAN RAKYAT,', CINZEL[900], 86, 'white3d', 0),
    ('MESRA DENGAN', CINZEL[900], 92, 'gold3d', .55),
    ('GENERASI MASA DEPAN', CINZEL[900], 92, 'gold3d', .85),
    ('Program Khatan Beramai-ramai', MONT[600], 40, 'white', 1.6),
    ('Masjid Bandar Universiti, Seri Iskandar', MONT[500], 34, 'gold', 1.85)]))
# --- Chapters
ELS += [Chapter(11.8, 15.4, '01', 'MENYANTUNI MASYARAKAT'), Chapter(33.0, 36.6, '02', 'MOMEN MESRA & SPONTAN'),
        Chapter(69.6, 73.2, '03', 'NILAI SEBUAH KEHADIRAN'), Chapter(99.3, 102.9, '04', 'PENGHARGAAN')]
# --- Lower third on arrival
ELS.append(LowerThird(14.2, 18.8, 'YB USTAZ ISMI', 'Ahli Parlimen Parit'))
# --- Segment 3 kinetic editorial (NOT a quote)
ELS.append(Block(74.2, 81.2, Y(.74, .5), [
    ('HADIR', CINZEL[900], 190, 'gold3d', 0),
    ('BUKAN SEKADAR', CINZEL[700], 70, 'white3d', .7),
    ('MERASMIKAN,', CINZEL[700], 70, 'white3d', 1.0)]))
ELS.append(Block(81.6, 88.6, Y(.74, .5), [
    ('TETAPI', CINZEL[700], 70, 'white3d', 0),
    ('MENYANTUNI', CINZEL[900], 128, 'gold3d', .45),
    ('DENGAN HATI.', CINZEL[900], 104, 'gold3d', 1.1)]))
# --- Closing editorial message (on IMG_5192)
ELS.append(Block(114.4, 122.9, Y(.76, .5), [
    ('KEPIMPINAN BUKAN SEKADAR', CINZEL[900], 64, 'white3d', 0),
    ('TENTANG JAWATAN,', CINZEL[900], 64, 'white3d', .35),
    ('TETAPI TENTANG KESEDIAAN', CINZEL[900], 64, 'gold3d', 1.6),
    ('UNTUK HADIR DAN MENYANTUNI.', CINZEL[900], 64, 'gold3d', 1.95)], gap=.3))
# --- Subtitles: IMG_5145 original dialogue (auto-transcribed, words p>=0.5 only)
S0 = [s for s, d, sh in shots if sh[1] == 'IMG_5145'][0]
for a, b, tx in [(3.35, 4.7, 'Ini mana keluarganya, tak ada?'), (5.05, 6.5, 'Keluarganya tak ada?'),
                 (6.7, 8.9, 'Ikut pergi sekali...'), (9.8, 12.05, 'Saya tinggalkan... tinggalkan di sini.'),
                 (12.1, 13.6, 'Sekarang takut lupa...'), (13.9, 15.6, 'Nanti beritahu dia orang, saya dah bagi, ya.')]:
    ELS.append(Sub(S0 + a, S0 + b, tx))
ELS.append(EndCard([s for s, d, sh in shots if sh[1] == 'IMG_5207'][0] + 0.3))

def run():
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', BASE, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '5M', '-bufsize', '10M', '-profile:v', 'high', '-r', '30', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    only = [float(x) for x in sys.argv[4:]]  # optional: preview times
    f = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = f / FPS
        if only and not any(abs(t - o) < .5 / FPS for o in only): f += 1; continue
        fr = Image.frombuffer('RGB', (W, H), b).convert('RGBA')
        for e in ELS: e.draw(fr, t)
        if only: fr.convert('RGB').save(f'preview_{FMT}_{t:06.2f}.jpg', quality=88)
        else: enc.stdin.write(fr.convert('RGB').tobytes())
        f += 1
        if f % 300 == 0: print(FMT, f, '/', NF, flush=True)
    enc.stdin.close(); enc.wait(); print('done', f)

import os
if __name__ != '__main__': pass
elif os.environ.get('STILLS'):
    # preview: STILLS="t:photo,t:photo" draws overlays on a quick still
    for item in os.environ['STILLS'].split(','):
        t, ph = item.split(':'); t = float(t)
        im = Image.open('../src/photos/' + ph + '.JPG').convert('RGB')
        if POR: im = im.resize((W, int(im.size[1] * W / im.size[0]))).crop((0, 0, W, H))
        else:
            bg = im.resize((W, int(im.size[1] * W / im.size[0]))).crop((0, 400, W, 400 + H)).filter(ImageFilter.GaussianBlur(30))
            fg = im.resize((int(im.size[0] * H / im.size[1]), H)); bg.paste(fg, (240, 0)); im = bg
        fr = im.convert('RGBA')
        for e in ELS: e.draw(fr, t)
        fr.convert('RGB').save(f'still_{FMT}_{t:06.2f}.jpg', quality=85)
else:
    run()
