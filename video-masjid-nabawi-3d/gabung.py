"""Komposit akhir: licin tepi, kabur gerakan, cahaya lampu, gred, teks dan audio -> MP4 1920x1080 24 fps 60.0 s.
python gabung.py folder_bingkai folder_teks audio.wav keluar.mp4 [--cuba 60,700 folder]
Set KERJA=<bilangan proses>. Bingkai siap disimpan dalam strim sahaja; tiada fail perantaraan."""
import bisect
import os
import subprocess
import sys
from multiprocessing import Pool
import cv2
import numpy as np

FPS, NF, W, H = 24, 1440, 1920, 1080
FR, TX, AU, OUT = sys.argv[1:5]
CUT = [0, 180, 360, 480, 660, 840, 960, 1200, 1320]          # bingkai pertama setiap syot
LARUT = {180: 8, 360: 8, 480: 5, 660: 10, 840: 8, 960: 5, 1200: 8, 1320: 14}   # panjang peralihan larut (bingkai)
E = lambda u: 1 - (1 - min(1, max(0, u))) ** 3
syot = lambda f: bisect.bisect_right(CUT, f) - 1
# lapisan: (nama, masuk, keluar, dx, dy, tempoh masuk, jenis: f pudar, v/h dedah menegak/mendatar, m garis masa)
LAY = [('gelap_bawah', .15, 54.95, 0, 0, .8, 'f'), ('masa_dasar', .5, 54.9, 0, 0, .7, 'f'), ('masa_emas', .5, 54.9, 0, 0, .7, 'm')]


def bab(k, a, z, tahun=True):
    r = [('gelap_kiri', a - .15, z + .05, 0, 0, .5, 'f'), (f'{k}_garis', a, z, 0, 0, .40, 'v')]
    if tahun:
        r.append((f'{k}_tahun', a + .08, z - .02, 0, 30, .45, 'f'))
    return r + [(f'{k}_tajuk', a + .22, z - .02, -40, 0, .45, 'f'), (f'{k}_sub', a + .46, z - .05, -40, 0, .45, 'f')]


LAY += bab('s1', .45, 7.30) + bab('s2', 7.95, 14.80, False) + bab('s3', 15.35, 19.85) + bab('s4', 20.35, 27.30) + bab('s5a', 27.85, 30.45)
LAY += [('gelap_kiri', 30.45, 34.85, 0, 0, .3, 'f'), ('s5b_garis', 30.60, 34.80, 0, 0, .40, 'v'), ('s5b_tahun', 30.68, 32.75, 0, 30, .45, 'f'), ('s5b_tajuk', 30.82, 34.78, -40, 0, .45, 'f'), ('s5b_sub', 31.06, 32.75, -40, 0, .45, 'f'),
        ('s5c_tahun', 32.95, 34.78, 0, 30, .45, 'f'), ('s5c_sub', 33.15, 34.75, -40, 0, .45, 'f')]
LAY += bab('s6', 35.35, 39.85) + bab('s7a', 40.35, 42.75) + bab('s7b', 43.00, 49.85) + bab('s8', 50.35, 54.85)
LAY += [('gelap_atas', 55.50, 99, 0, 0, .9, 'f'), ('s9_garis', 55.85, 99, 0, 0, .55, 'v'), ('s9_tajuk', 55.95, 99, -46, 0, .8, 'f'), ('s9_sub', 57.35, 99, -40, 0, .6, 'f'),
        ('gelap_nota', 57.6, 99, 0, 0, .8, 'f'), ('s9_nota', 57.9, 99, 0, 0, .7, 'f')]
LAY.sort(key=lambda v: not v[0].startswith('gelap'))           # bayang dahulu, kemudian teks dan garis masa (isihan stabil)
MASA = ((.5, 0), (.9, 0), (14.9, .45), (15.6, 1), (19.9, 1.35), (20.6, 2), (27.4, 2.4), (28.2, 3), (32.6, 3.5), (33.6, 4), (35.6, 4.6), (36.4, 5), (40.2, 5.4), (41.2, 6), (43.0, 6.5), (45.5, 7), (50.2, 7.5), (51.4, 8), (99, 8))
_T = {}


def tex(n):
    if n not in _T:
        im = cv2.imread(f'{TX}/{n}.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        a = im[..., 3]
        ys, xs = np.where(a > .002)
        b = (max(0, ys.min() - 2), min(H, ys.max() + 3), max(0, xs.min() - 2), min(W, xs.max() + 3))
        _T[n] = (im[b[0]:b[1], b[2]:b[3], :3] * a[b[0]:b[1], b[2]:b[3], None], a[b[0]:b[1], b[2]:b[3], None], b)
    return _T[n]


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
    malam = f >= CUT[-1]
    thr, amt = (.80, .50) if malam else (.94, .20)         # cahaya lembut di sekitar lampu / bahagian terang
    s = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    l = s.max(2, keepdims=True)
    warm = np.clip((s[..., 2:3] - s[..., 0:1]) * 3.2, 0, 1) if malam else 1.0
    b = s * np.clip((l - thr) / (1 - thr), 0, 1) * warm
    g = .55 * cv2.GaussianBlur(b, (0, 0), 4) + .45 * cv2.GaussianBlur(b, (0, 0), 14)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * np.array([.46, .74, 1.0], np.float32)
    x = 1 - (1 - x) * (1 - np.clip(g * amt * 1.5, 0, 1))
    y = x.mean(2, keepdims=True)                          # gred: tepu + kontras S ringan
    x = np.clip(y + (x - y) * (1.10 if not malam else 1.08), 0, 1)
    x = x + .15 * (x * x * (3 - 2 * x) - x)
    return x * VIG


def bingkai(f):
    cv2.setNumThreads(1)
    t = f / FPS
    x = gambar(f)
    c = CUT[syot(f)]
    if c and f - c < LARUT[c] and os.path.exists(f'{FR}/f{c - 1:04d}.png'):   # larut daripada bingkai akhir syot sebelumnya
        u = (f - c + 1) / (LARUT[c] + 1)
        x = x + (gambar(c - 1) - x) * (1 - u * u * (3 - 2 * u))
    for n, a, z, dx, dy, d, kind in LAY:
        if not a <= t < z:
            continue
        u, o = E((t - a) / d), min(1, max(0, (z - t) / .28))
        rgb, al, (y0, y1, x0, x1) = tex(n)
        op = min(1, (t - a) / (d * .7)) * o
        if kind == 'm':                                   # garis masa emas bergerak ke zaman semasa
            hujung = 120 + 1680 * np.interp(t, *zip(*MASA)) / 8 + 7.5
            m = np.clip(hujung - np.arange(x0, x1), 0, 1).astype(np.float32)
            rgb, al = rgb * m[None, :, None], al * m[None, :, None]
        elif kind == 'h':
            m = np.abs(np.arange(x1 - x0) - (x1 - x0) / 2) <= u * (x1 - x0) / 2
            rgb, al = rgb * m[None, :, None], al * m[None, :, None]
        elif kind == 'v':
            m = np.arange(y1 - y0) >= (1 - u) * (y1 - y0)
            rgb, al = rgb * m[:, None, None], al * m[:, None, None]
        sx, sy = dx * (1 - u), dy * (1 - u)
        if abs(sx) > .05 or abs(sy) > .05:                # anjakan sub-piksel
            M = np.float32([[1, 0, sx], [0, 1, sy]])
            pad = 44
            rgb, al = (cv2.copyMakeBorder(v, pad, pad, pad, pad, cv2.BORDER_CONSTANT) for v in (rgb, al))
            sz = (rgb.shape[1], rgb.shape[0])
            rgb, al = cv2.warpAffine(rgb, M, sz), cv2.warpAffine(al, M, sz)[..., None]
            y0, y1, x0, x1 = y0 - pad, y1 + pad, x0 - pad, x1 + pad
            cy0, cx0, cy1, cx1 = max(0, -y0), max(0, -x0), max(0, y1 - H), max(0, x1 - W)
            rgb, al = rgb[cy0:rgb.shape[0] - cy1, cx0:rgb.shape[1] - cx1], al[cy0:al.shape[0] - cy1, cx0:al.shape[1] - cx1]
            y0, y1, x0, x1 = y0 + cy0, y1 - cy1, x0 + cx0, x1 - cx1
        x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - al * op) + rgb * op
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
           '-maxrate', '10M', '-bufsize', '20M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', '60', '-movflags', '+faststart', '-metadata', 'title=Pembinaan Masjid Nabawi, 622 hingga kini (ilustrasi 3D)', OUT]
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
