"""Komposit akhir: licin tepi, kabur gerakan, cahaya, gred, label tempat, kompas, teks dan audio -> MP4 1920x1080 24 fps 60.0 s.
python gabung.py folder_bingkai folder_teks audio.wav keluar.mp4 [--kapsyen] [--cuba 60,700 folder]
--kapsyen: versi bersuara. Kapsyen pendek segerak dengan suara (suara/narasi.json), dan blok teks kiri dinaikkan untuk memberi ruang.
Set KERJA=<bilangan proses>. Kedudukan label datang daripada data/jejak.json (blender/jejak.py)."""
import bisect
import json
import os
import subprocess
import sys
from multiprocessing import Pool
import cv2
import numpy as np

FPS, NF, W, H = 24, 1440, 1920, 1080
FR, TX, AU, OUT = sys.argv[1:5]
SINI = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(f'{SINI}/data/jejak.json'))
AYAT = json.load(open(f'{SINI}/suara/narasi.json', encoding='utf-8'))['ayat'] if '--kapsyen' in sys.argv else []
CUT = [0, 180, 300, 480, 660, 840, 1020, 1260]                # bingkai pertama setiap syot
LARUT = {180: 8, 300: 8, 480: 10, 660: 8, 840: 10, 1020: 34, 1260: 16}   # panjang peralihan larut; 1020: Makkah kini -> 610 M dari titik yang sama
# cahaya di sekitar bahagian terang: (ambang, kuat, hanya warna hangat)
SINAR = [(.94, .20, 0), (.96, .14, 0), (.94, .20, 0), (.94, .20, 0), (.94, .20, 0), (.90, .34, 0), (.62, .60, 1), (.88, .42, 0)]
E = lambda u: 1 - (1 - min(1, max(0, u))) ** 3
syot = lambda f: bisect.bisect_right(CUT, f) - 1
# lapisan: (nama, masuk, keluar, dx, dy, tempoh masuk, jenis: f pudar, v dedah menegak)
LAY = []


def bab(k, a, z, tahun=False, gelap='gelap_kiri'):
    r = [(gelap, a - .15, z + .05, 0, 0, .5, 'f'), (f'{k}_garis', a, z, 0, 0, .40, 'v')]
    if tahun:
        r.append((f'{k}_tahun', a + .08, z - .02, 0, 30, .45, 'f'))
    return r + [(f'{k}_tajuk', a + .20, z - .02, -40, 0, .45, 'f'), (f'{k}_sub', a + .44, z - .05, -40, 0, .45, 'f')]


LAY += [('gelap_kiri', .25, 7.40, 0, 0, .7, 'f'), ('s1_garis', .40, 7.35, 0, 0, .55, 'v'), ('s1_tajuk', .50, 7.33, -46, 0, .7, 'f'), ('s1_kota', .95, 7.31, -40, 0, .6, 'f'), ('s1_sub', 1.40, 7.29, -40, 0, .6, 'f')]
LAY += bab('s2', 7.95, 12.35) + bab('s3', 12.95, 19.80, gelap='gelap_atas') + bab('s4', 20.45, 27.35) + bab('s5', 27.95, 34.85) + bab('s6', 35.45, 41.90) + bab('s7', 43.90, 47.55, True)
LAY += [('gelap_ayat', 47.55, 52.42, 0, 0, .8, 'f'), ('ayat_ar', 47.95, 52.40, 0, 0, .9, 'f'), ('ayat_ms', 48.65, 52.38, 0, 0, .7, 'f'), ('ayat_ru', 49.05, 52.36, 0, 0, .7, 'f')]
LAY += [('gelap_tajuk', 52.95, 99, 0, 0, .9, 'f'), ('s8_garis', 53.15, 99, 0, 0, .6, 'v'), ('s8_tajuk', 53.20, 99, -46, 0, .8, 'f'), ('s8_sub', 53.65, 99, -40, 0, .7, 'f')]
if AYAT:                                                      # versi bersuara: ayat penutup muncul bersama suara
    LAY += [(f's8_k{i}', v['mula'] + s - v['dari'] + .1, 99, 0, 14, .5, 'f') for v in AYAT for i, (s, _) in enumerate(v.get('penutup', []), 1)]
else:
    LAY += [('s8_b1', 54.25, 99, 0, 14, .7, 'f'), ('s8_b2', 54.60, 99, 0, 14, .7, 'f')]
LAY += [('gelap_nota', 55.6, 99, 0, 0, .8, 'f'), ('s8_nota', 55.8, 99, 0, 0, .7, 'f')]
NAIK = 60 if AYAT else 0                                       # piksel: blok teks kiri bawah, supaya tidak rapat dengan kapsyen
KAP = [[v['mula'] + s - v['dari'] - .05, v['mula'] + v['hingga'] - v['dari'] + .40] for v in AYAT for s, _ in v.get('kapsyen', [])]
for a, b in zip(KAP, KAP[1:]):
    a[1] = min(a[1], b[0])                                    # kapsyen kekal hingga frasa berikutnya bermula
LAY.sort(key=lambda v: not v[0].startswith('gelap'))           # bayang dahulu, kemudian teks (isihan stabil)
# label tempat: (nama PNG, titik jejak, masuk, keluar, anjakan sudut plat dari titik (x, y), sudut plat yang disambung garis)
LABEL = [('l_kaabah', 'kaabah', 13.35, 19.80, (112, 84), 'kiri_atas'), ('l_nur', 'nur', 17.00, 19.80, (74, 46), 'kiri_atas'),
         ('lagi', 'nur', 20.60, 27.30, (84, -78), 'kiri_bawah'), ('l_gua', 'gua', 30.55, 34.85, (-78, -70), 'kanan_bawah'),
         ('l_haram', 'haram', 38.30, 41.85, (92, -118), 'kiri_bawah'), ('l_makkah', 'kampung', 43.25, 45.45, (84, -84), 'kiri_bawah')]
JARAK = (13.90, 19.80)                                         # kiraan jarak di tengah garis
KOMPAS = (13.05, 34.85, 1792, 138)                             # masuk, keluar, pusat
EMAS, KRIM = np.array([.565, .824, .953], np.float32), np.array([.886, .957, .984], np.float32)
_T, _G = {}, {}


def tex(n):
    if n not in _T:
        im = cv2.imread(f'{TX}/{n}.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        a = im[..., 3]
        ys, xs = np.where(a > .002)
        b = (max(0, ys.min() - 2), min(a.shape[0], ys.max() + 3), max(0, xs.min() - 2), min(a.shape[1], xs.max() + 3))
        _T[n] = (im[b[0]:b[1], b[2]:b[3], :3] * a[b[0]:b[1], b[2]:b[3], None], a[b[0]:b[1], b[2]:b[3], None], b)
    return _T[n]


def lingkar(n, p=110):
    """Bayang lembut mengikut bentuk huruf, untuk tajuk yang melintasi latar pucat."""
    k = n + '*'
    if k not in _T:
        _, al, (y0, y1, x0, x1) = tex(n)
        a = cv2.GaussianBlur(cv2.copyMakeBorder(al[..., 0], p, p, p, p, cv2.BORDER_CONSTANT), (0, 0), 34)
        a = (np.clip(a * 2.2, 0, 1) * .74)[..., None]
        _T[k] = (a * np.float32([36, 16, 8]) / 255, a, (y0 - p, y1 + p, x0 - p, x1 + p))
    return _T[k]


def tampal(x, rgb, al, py, px, op):
    """Letak tampalan (warna sudah didarab alfa) pada kedudukan sub-piksel (px, py)."""
    iy, ix = int(np.floor(py)), int(np.floor(px))
    fy, fx = py - iy, px - ix
    if fx > .02 or fy > .02:
        M = np.float32([[1, 0, fx], [0, 1, fy]])
        rgb, al = (cv2.copyMakeBorder(v, 0, 1, 0, 1, cv2.BORDER_CONSTANT) for v in (rgb, al))
        sz = (rgb.shape[1], rgb.shape[0])
        rgb, al = cv2.warpAffine(rgb, M, sz), cv2.warpAffine(al, M, sz)[..., None]
    if al.ndim == 2:
        al = al[..., None]
    h, w = al.shape[:2]
    y0, y1, x0, x1 = max(0, iy), min(H, iy + h), max(0, ix), min(W, ix + w)
    if y0 < y1 and x0 < x1:
        q = np.s_[y0 - iy:y1 - iy, x0 - ix:x1 - ix]
        x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - al[q] * op) + rgb[q] * op


GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
R2 = ((GX - W / 2) / (W / 2)) ** 2 + ((GY - H / 2) / (H / 2)) ** 2
VIG = (1 - .15 * np.clip((R2 - .35) / 1.65, 0, 1) ** 1.2)[..., None].astype(np.float32)


def licin(x):
    """Purata sepanjang arah tepi sahaja: gerigi hilang, tepi kekal tajam."""
    L = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
    gx, gy = cv2.Sobel(L, cv2.CV_32F, 1, 0, scale=.25), cv2.Sobel(L, cv2.CV_32F, 0, 1, scale=.25)
    jx, jy, jc = (cv2.GaussianBlur(v, (0, 0), 1.6) for v in (gx * gx, gy * gy, gx * gy))
    th = .5 * np.arctan2(2 * jc, jx - jy) + np.pi / 2
    tx, ty = np.cos(th), np.sin(th)
    tr = jx + jy
    coh = np.sqrt((jx - jy) ** 2 + 4 * jc * jc) / (tr + 1e-6)
    w = np.clip((np.sqrt(tr) - .035) / .07, 0, 1) * np.clip((coh - .55) / .3, 0, 1)
    acc = x * .30
    for d, k in ((-1, .22), (1, .22), (-2.1, .13), (2.1, .13)):
        acc += k * cv2.remap(x, GX + tx * d, GY + ty * d, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return x + (acc - x) * w[..., None]


def aliran(im, f, g):
    """Pergerakan piksel (px/bingkai) dari bingkai f ke bingkai jiran g, dikira pada separuh saiz."""
    if g < 0 or g >= NF or syot(f) != syot(g) or not os.path.exists(f'{FR}/f{g:04d}.png'):
        return None
    k = lambda v: cv2.cvtColor(cv2.resize(v, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    d.setFinestScale(1)
    return d.calc(k(im), k(cv2.imread(f'{FR}/f{g:04d}.png')), None) * 2 * (g - f)


def kabur_gerak(x, im, f, rana=.4, n=9):
    """Kabur gerakan seperti rana 144 darjah: purata sepanjang laluan setiap piksel."""
    fl = [v for v in (aliran(im, f, f + 1), aliran(im, f, f - 1)) if v is not None]
    if not fl:
        return x
    v = sum(fl) / len(fl)
    if len(fl) == 2:                                      # dua arah tidak sepakat = kepingan baru muncul; kurangkan kabur
        v = v * np.clip(1.4 - np.linalg.norm(fl[0] - fl[1], axis=2) / (6 + np.linalg.norm(v, axis=2)), 0, 1)[..., None]
    v = cv2.GaussianBlur(v, (0, 0), 3)
    m = np.linalg.norm(v, axis=2, keepdims=True)
    v = cv2.resize((v * np.minimum(1, 64 / np.maximum(m, 1e-3))).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    acc = np.zeros_like(x)
    for s in ((np.arange(n) - (n - 1) / 2) / n * rana).astype(np.float32):
        acc += cv2.remap(x, GX + v[..., 0] * s, GY + v[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / n


def gambar(f):
    """Bingkai render yang sudah dilicinkan, dikaburkan mengikut gerakan dan digred (tanpa teks)."""
    im = cv2.imread(f'{FR}/f{f:04d}.png')
    x = kabur_gerak(licin(im.astype(np.float32) / 255), im, f)
    thr, amt, hangat = SINAR[syot(f)]
    s = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    warm = np.clip((s[..., 2:3] - s[..., 0:1]) * 3.2, 0, 1) if hangat else 1.0
    b = s * np.clip((s.max(2, keepdims=True) - thr) / (1 - thr), 0, 1) * warm
    g = .55 * cv2.GaussianBlur(b, (0, 0), 4) + .45 * cv2.GaussianBlur(b, (0, 0), 14)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * np.array([.46, .74, 1.0], np.float32)
    x = 1 - (1 - x) * (1 - np.clip(g * amt * 1.5, 0, 1))
    y = x.mean(2, keepdims=True)                          # gred: tepu + kontras S ringan
    x = np.clip(y + (x - y) * 1.12, 0, 1)
    x = x + (.24 if syot(f) < 5 else .14) * (x * x * (3 - 2 * x) - x)
    return x * VIG


def beku(f):
    """Bingkai akhir syot sebelumnya, disimpan sementara kerana dipakai sepanjang peralihan."""
    if f not in _G:
        _G.clear()
        _G[f] = gambar(f)
    return _G[f]


def garis(x, a, b, u, op, warna, jejari=0):
    """Garis penunjuk anti-alias dari titik a ke b (dilukis sebanyak u) dengan gelang kecil pada a."""
    p = np.array([a, a + (b - a) * u], float)
    y0, y1 = max(0, int(p[:, 1].min()) - 16), min(H, int(p[:, 1].max()) + 17)
    x0, x1 = max(0, int(p[:, 0].min()) - 16), min(W, int(p[:, 0].max()) + 17)
    if y0 >= y1 or x0 >= x1:
        return
    q = [tuple(int(round(v)) for v in (r - (x0, y0)) * 16) for r in p]
    for tebal, c, k in ((5, np.zeros(3, np.float32), .34), (2, warna, 1.0)):
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        if np.linalg.norm(p[1] - p[0]) > jejari + 1:
            d = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]) * jejari
            cv2.line(m, tuple(int(round(v)) for v in (p[0] + d - (x0, y0)) * 16), q[1], 255, tebal, cv2.LINE_AA, 4)
        if jejari:
            cv2.circle(m, q[0], jejari * 16, 255, tebal, cv2.LINE_AA, 4)
        m = (m.astype(np.float32) / 255 * k * op)[..., None]
        x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - m) + c * m


def label(x, f, t):
    for n, titik, a, z, (dx, dy), sudut in LABEL:
        p = J[titik][f]
        if not a <= t < z or p is None:
            continue
        if n == 'lagi':
            n = f"lagi_{int(np.clip(round(J['jarak'][f] * 10), 12, 45)):02d}"
        if titik == 'kaabah':                             # versi bersuara: naik perlahan selepas kiraan km beredar, sebelum menghampiri kapsyen
            u = min(1, max(0, (t - 14.9) / 2))
            dy -= NAIK * u * u * (3 - 2 * u)
        p, o = np.array(p), min(1, max(0, (z - t) / .28))
        rgb, al, _ = tex(n)
        h, w = al.shape[:2]
        c = p + (dx, dy)                                  # sudut plat tempat garis bertemu
        garis(x, p, c, E((t - a) / .35), min(1, (t - a) / .15) * o, EMAS, 13 if titik == 'kaabah' else 7)
        u = E((t - a - .22) / .40)
        if u > 0:
            tampal(x, rgb, al, c[1] - (h if 'bawah' in sudut else 0), c[0] - (w if 'kanan' in sudut else 0) + (10 if 'kanan' in sudut else -10) * (1 - u), u * o)
    a, z = JARAK
    p = J['tengah'][f]
    if a <= t < z and p is not None:
        g = J['garis'][f]
        rgb, al, _ = tex(f"km_{52 if g > .999 else min(51, int(g * J['km'] * 10)):02d}")
        tampal(x, rgb, al, p[1] + 34, p[0] + 46, min(1, (t - a) / .3) * min(1, max(0, (z - t) / .28)))


def kompas(x, f, t):
    """Dail berputar supaya anak panah emas sentiasa menunjuk utara sebenar; huruf kekal tegak."""
    a, z, cx, cy = KOMPAS
    if not a <= t < z:
        return
    s, h = CUT[syot(f)], J['arah'][f]
    if s > a * FPS and f - s < 16:                        # potongan syot: putar licin dari arah lama ke arah baharu
        u = (f - s + 1) / 17
        h0 = J['arah'][s - 1]
        h = h0 + ((h - h0 + 180) % 360 - 180) * u * u * (3 - 2 * u)
    op = min(1, (t - a) / .5) * min(1, max(0, (z - t) / .28))
    rgb, al, (y0, y1, x0, x1) = tex('kompas')
    pad = 12
    rgb, al = (cv2.copyMakeBorder(v, pad, pad, pad, pad, cv2.BORDER_CONSTANT) for v in (rgb, al))
    M = cv2.getRotationMatrix2D((float(150 - x0 + pad), float(150 - y0 + pad)), h, 1.0)      # sudut positif = lawan jam
    sz = (rgb.shape[1], rgb.shape[0])
    tampal(x, cv2.warpAffine(rgb, M, sz, flags=cv2.INTER_LINEAR), cv2.warpAffine(al, M, sz, flags=cv2.INTER_LINEAR), cy - (150 - y0 + pad), cx - (150 - x0 + pad), op)
    for n, b in (('U', 0), ('T', 90), ('S', 180), ('B', 270)):
        rgb, al, (y0, y1, x0, x1) = tex(f'arah_{n}')
        q = np.radians(b - h)
        tampal(x, rgb, al, cy - 50 * np.cos(q) - (y1 - y0) / 2, cx + 50 * np.sin(q) - (x1 - x0) / 2, op)


def kapsyen(x, t):
    for i, (a, z) in enumerate(KAP, 1):
        if a <= t < z:
            rgb, al, (y0, _, x0, _) = tex(f'kap_{i:02d}')
            tampal(x, rgb, al, y0 + 8 * (1 - E((t - a) / .2)), x0, min(1, (t - a + 1 / FPS) / .13) * min(1, (z - t) / .13))


def bingkai(f):
    cv2.setNumThreads(1)
    t = f / FPS
    x = gambar(f)
    c = CUT[syot(f)]
    if c and f - c < LARUT[c] and os.path.exists(f'{FR}/f{c - 1:04d}.png'):   # larut daripada bingkai akhir syot sebelumnya
        u = (f - c + 1) / (LARUT[c] + 1)
        x = x + (beku(c - 1) - x) * (1 - u * u * (3 - 2 * u))
    siap = False
    for n, a, z, dx, dy, d, kind in LAY + [('', 0, 99, 0, 0, 1, '')]:
        if not n.startswith('gelap') and not siap:        # selepas bayang, sebelum teks
            label(x, f, t)
            kompas(x, f, t)
            siap = True
        if not n or not a <= t < z:
            continue
        u, o = E((t - a) / d), min(1, max(0, (z - t) / .28))
        rgb, al, (y0, y1, x0, x1) = tex(n)
        if kind == 'v':
            m = np.arange(y1 - y0) >= (1 - u) * (y1 - y0)
            rgb, al = rgb * m[:, None, None], al * m[:, None, None]
        naik = NAIK if n[:3] in ('s1_', 's2_', 's4_', 's5_', 's6_', 's7_') else 0
        py, px, op = y0 - naik + dy * (1 - u), x0 + dx * (1 - u), min(1, (t - a) / (d * .7)) * o
        if naik and n == 's1_tajuk':                      # tajuk yang dinaikkan melintasi bumbung pucat Masjidil Haram
            b, m, (by, _, bx, _) = lingkar(n)
            tampal(x, b, m, py - y0 + by, px - x0 + bx, op)
        tampal(x, rgb, al, py, px, op)
    kapsyen(x, t)
    x *= min(1, max(0, (NF - 1 - f) / 14))                # keluar ke hitam; bingkai pertama kekal cerah untuk gambar kecil
    r = np.random.default_rng(f).normal(0, .55 / 255, (H, W, 1)).astype(np.float32)   # dither: elak jalur pada langit
    return (np.clip(x + r, 0, 1) * 255 + .5).astype(np.uint8)


def main():
    if '--cuba' in sys.argv:
        k = sys.argv.index('--cuba')
        os.makedirs(sys.argv[k + 2], exist_ok=True)
        for f in map(int, sys.argv[k + 1].split(',')):
            cv2.imwrite(f'{sys.argv[k + 2]}/g{f:04d}.png', bingkai(f))
        return
    miss = [f for f in range(NF) if not os.path.exists(f'{FR}/f{f:04d}.png')]
    if miss:
        sys.exit(f'>> bingkai belum ada: {len(miss)} (contoh {miss[:5]})')
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', AU,
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-profile:v', 'high', '-level', '4.1', '-g', '48',
           '-maxrate', '11M', '-bufsize', '22M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', '60', '-movflags', '+faststart', '-metadata', 'title=Kedudukan Jabal Nur dan Gua Hira, Makkah (ilustrasi 3D)', *(['-metadata:s:a:0', 'language=msa'] if AYAT else []), OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(int(os.environ.get('KERJA', '4'))) as pool:
        for i, fr in enumerate(pool.imap(bingkai, range(NF), chunksize=4)):
            p.stdin.write(fr.tobytes())
            if i % 120 == 119:
                print(f'>> {i + 1}/{NF}', flush=True)
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == '__main__':
    main()
