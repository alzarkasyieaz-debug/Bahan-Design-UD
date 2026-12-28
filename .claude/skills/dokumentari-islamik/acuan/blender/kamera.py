"""Jadual 120 saat dan laluan dron. Python tulen (tanpa bpy) supaya Blender dan komposit memakai kamera yang sama tepat.

96 BPM, 1 bar = 2.5 s = 60 bingkai. Setiap syot memakai satu set: 'badar', 'madinah' atau 'laluan'.
Koordinat meter: +X timur, +Y utara, z = aras laut. Asalan set Badar 38.7885 T 23.7885 U."""
import math

FPS, DUR, NF = 24, 120.0, 2880
W, H = 1920, 1080

# tempat (meter, koordinat set Badar)
MALAIKAT = (-2250.0, 1880.0, 341.0)
MEDAN = (113.0, -1797.0, 111.0)
SYUHADA = (13.0, -1817.0, 108.0)
ARISH = (502.0, -1473.0, 113.0)
BANDAR = (150.0, -600.0, 115.0)


def ease_io(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def ease_out(u, p=3):
    return 1 - (1 - min(1.0, max(0.0, u))) ** p


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def lerp(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b)) if hasattr(a, '__len__') else a + (b - a) * u


def smooth(u, k=.6):
    return u + (ease_io(u) - u) * k


def brek(u, a):
    """Laju tetap hingga u = a, kemudian perlahan sehingga berhenti di hujung."""
    v = 2 / (1 + a)
    return v * u if u < a else v * (a + (1 - a) * (1 - (1 - (u - a) / (1 - a)) ** 2) / 2)


def hermite(keys, u):
    """Laluan melalui semua kunci (u, kedudukan, sasaran, lensa) dengan lengkung Hermite."""
    f = [tuple(p) + tuple(q) + (l,) for _, p, q, l in keys]
    us = [k[0] for k in keys]
    n = len(us)
    m = []
    for i in range(n):
        a, b = max(0, i - 1), min(n - 1, i + 1)
        m.append(tuple((q - p) / (us[b] - us[a]) for p, q in zip(f[a], f[b])))
    i = max(j for j in range(n - 1) if us[j] <= u or j == 0)
    h = us[i + 1] - us[i]
    s = (u - us[i]) / h
    a, b, c, d = 2 * s ** 3 - 3 * s * s + 1, s ** 3 - 2 * s * s + s, -2 * s ** 3 + 3 * s * s, s ** 3 - s * s
    v = [a * p + b * h * mp + c * q + d * h * mq for p, mp, q, mq in zip(f[i], m[i], f[i + 1], m[i + 1])]
    return v[:3], v[3:6], v[6]


def orbit(c, r, az, z):
    a = math.radians(az)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a), z)


# n nama, set, t masa, k kunci kamera, sky langit, s0/s1 matahari (azimut 0 = selatan, + = timur; dongakan; tenaga; warna), ev dedahan
SHOTS = [
    dict(n='pembukaan', jk=4, set='badar_lama', t=(0, 10), k=[(0, (-2182, 2200, 330), (-2215, 1700, 316), 26), (.45, (-2150, 1990, 366), (-1960, 1200, 262), 26), (1, (-2040, 1700, 398), (-1330, 60, 118), 27)],
         sky='pagi', s0=(80, 11, 6.2, (1, .75, .48)), s1=(77, 14, 6.0, (1, .79, .54)), ev=.42, licin=.35),
    dict(n='madinah', jk=4, set='madinah', t=(10, 22.5), k=[(0, (52, -26, 13), (6, 52, 3.5), 25), (.42, (44, -92, 40), (4, 72, 2), 25), (1, (-22, -250, 100), (-22, 340, 32), 27)],
         sky='pagi', s0=(68, 18, 6.0, (1, .80, .55)), s1=(62, 22, 5.8, (1, .84, .62)), ev=.40, licin=.5),
    dict(n='laluan', jk=8, set='laluan', t=(22.5, 37.5), k=[(0, (124, 110, 38), (62, 55, 0), 28), (.40, (140, 52, 58), (52, 44, 0), 27), (.75, (118, -6, 78), (45, 37, 0), 26.5), (1, (94, -20, 86), (43, 34, 0), 26)],
         sky='angkasa', s0=(32, 30, 7.0, (1, .90, .74)), s1=(32, 30, 7.0, (1, .90, .74)), ev=.38, licin=.7),
    dict(n='badar kini', jk=8, set='badar_kini', t=(37.5, 52.5), k=[(0, (2350, -3750, 980), (300, -700, 110), 26), (.55, (1120, -3420, 720), (-520, 100, 100), 27), (1, (430, -2560, 330), (-60, -1500, 108), 27)],
         sky='cerah', s0=(66, 30, 5.6, (1, .89, .71)), s1=(60, 33, 5.6, (1, .90, .74)), ev=.16, licin=.6),
    dict(n='dua pasukan', jk=5, padat=((1350, 1358), (1414, 1480)), set='badar_lama', t=(52.5, 67.5), k=[(0, (160, -1610, 125), (292, -1676, 110), 27), (.24, (150, -1500, 164), (290, -1700, 104), 27), (.62, (96, -1822, 172), (352, -1990, 102), 27), (.86, (-150, -1834, 232), (340, -1840, 106), 27), (1, (-206, -1832, 262), (352, -1838, 104), 27)],
         sky='petang', s0=(-72, 17, 8.4, (1, .77, .51)), s1=(-76, 14, 8.8, (1, .73, .46)), ev=.80, licin=.45),
    dict(n='malam hujan', jk=9, set='badar_lama', t=(67.5, 75), k=[(0, (478, -1505.5, 120.6), (502, -1473, 116.6), 27), (1, (487, -1493.5, 118.2), (502.2, -1472.6, 116.75), 29)],
         sky='hujan', s0=(-40, 46, .16, (.56, .68, 1)), s1=(-40, 46, .16, (.56, .68, 1)), ev=.75, basah=1, api=1, licin=.5),
    dict(n='fajar', jk=9, set='badar_lama', t=(75, 82.5), k=[(0, (118, -1884, 121), (372, -1822, 116), 27), (1, (84, -1896, 142), (352, -1826, 112), 27)],
         sky='fajar', s0=(84, 7.2, 7.5, (1, .58, .31)), s1=(82, 9.0, 8.0, (1, .64, .38)), ev=.70, licin=.4),
    dict(n='langit fajar', jk=10, set='badar_lama', t=(82.5, 87.5), k=[(0, (-420, -260, 190), (-2050, 1560, 300), 30), (1, (-520, -120, 236), (-2060, 1600, 470), 29)],
         sky='fajar2', s0=(86, 7.0, 6.0, (1, .68, .42)), s1=(84, 9.5, 6.4, (1, .74, .48)), ev=.55, licin=.4),
    dict(n='ayat', jk=12, set='badar_lama', t=(87.5, 100), k=[(0, (-1430, 1330, 262), (-2240, 1800, 258), 27), (1, (-1560, 1010, 306), (-2230, 1760, 262), 27)],
         sky='pagi', s0=(80, 13, 5.4, (1, .77, .51)), s1=(77, 16, 5.4, (1, .81, .57)), ev=.22, licin=.4),
    dict(n='makam syuhada', jk=4, set='badar_kini', t=(100, 110), k=[(0, (-250, -2110, 172), (40, -1800, 108), 27), (.55, (-10, -2030, 158), (180, -1690, 110), 27), (1, (330, -1735, 150), (492, -1478, 116), 28)],
         sky='cerah', s0=(66, 27, 5.6, (1, .88, .69)), s1=(62, 30, 5.6, (1, .89, .72)), ev=.18, licin=.5),
    dict(n='penutup', jk=8, set='badar_kini', t=(110, 120), k=[(0, (820, -2500, 330), (-420, -500, 130), 26), (1, (1650, -3900, 800), (-560, 180, 140), 26)],
         sky='senja', s0=(-84, 12.0, 7.0, (1, .68, .40)), s1=(-88, 9.0, 6.8, (1, .60, .33)), ev=.95, malam=(.10, .40), licin=.3),
]


def syot(t):
    return next((i for i, s in enumerate(SHOTS) if s['t'][0] <= t < s['t'][1]), len(SHOTS) - 1)


def kamera(t, i=None):
    """(nombor syot, pecahan syot 0..1, kedudukan, sasaran, lensa) pada masa t."""
    i = syot(t) if i is None else i
    sh = SHOTS[i]
    u = (t - sh['t'][0]) / (sh['t'][1] - sh['t'][0])
    k = ease_out(min(1, max(0, u) / .98), 1.7) if i == len(SHOTS) - 1 else brek(u, sh['brek']) if 'brek' in sh else smooth(u, sh.get('licin', .45))
    return (i, u, *hermite(sh['k'], k))


def paksi(loc, tgt, lensa):
    """Matriks pandangan 3x4 (baris: kanan, atas, depan) dan panjang fokus dalam piksel pada lebar 1920."""
    f = [b - a for a, b in zip(loc, tgt)]
    n = math.sqrt(sum(a * a for a in f)); f = [a / n for a in f]
    r = [f[1], -f[0], 0.0]
    n = math.hypot(r[0], r[1]); r = [a / n for a in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    return r, u, f, lensa / 36 * W


def kunci(i):
    """Masa (nombor bingkai) kunci syot i. Dianjak setengah bingkai supaya tiada bingkai video bertepatan dengan kunci (ketajaman sekata)."""
    a, b = (int(round(x * FPS)) for x in SHOTS[i]['t'])
    j = SHOTS[i]['jk']
    n = math.ceil((b - .5 - (a - .5)) / j)
    return [a - .5 + j * k for k in range(n + 1)]


def giliran(nama, halus=1):
    """Semua kunci satu set, kasar dahulu kemudian halus, supaya seluruh filem boleh disemak awal.
    halus=0 berhenti pada jarak 2 x jk (cukup untuk filem penuh), kecuali bingkai dalam julat 'padat' (dron paling laju); halus=1 menambah kunci di tengah."""
    o, ada = [], set()
    for lang, mula in ((8, 0), (8, 4), (4, 2), (2, 1)):
        for i, s in enumerate(SHOTS):
            if s['set'] == nama:
                K, p = kunci(i), s.get('padat', ()) if lang == 2 and not halus else ((-1, 1e9),)
                for f in K[mula::lang] + ([K[-1]] if mula == 0 else []):
                    if (i, f) not in ada and any(a <= f <= b for a, b in p):
                        ada.add((i, f))
                        o.append((i, f))
    return o
