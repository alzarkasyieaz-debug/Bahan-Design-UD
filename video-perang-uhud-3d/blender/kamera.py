"""Jadual 120 saat dan laluan dron. Python tulen (tanpa bpy) supaya Blender dan komposit memakai kamera yang sama tepat.

96 BPM, 1 bar = 2.5 s = 60 bingkai. Setiap syot memakai satu set: 'uhud_lama' (3 Hijrah), 'uhud_kini', 'madinah' atau 'laluan'.
Koordinat set Uhud dalam meter: +X timur, +Y utara, asalan puncak Bukit Pemanah, z = 0 di aras medan. Set laluan dalam km, asalan Masjid Nabawi."""
import math

FPS, DUR, NF = 24, 120.0, 2880
W, H = 1920, 1080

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
    dict(n='pembukaan', jk=4, set='uhud_lama', t=(0, 10), k=[(0, (-560, -900, 16), (260, 900, 150), 26), (.5, (-430, -720, 62), (240, 900, 135), 26), (1, (-250, -450, 150), (150, 520, 58), 27)],
         sky='pagi', s0=(82, 11, 6.2, (1, .75, .48)), s1=(78, 14, 6.0, (1, .79, .54)), ev=.42, licin=.35),
    dict(n='laluan', jk=6, set='laluan', t=(10, 20), k=[(0, (-20, -432, 62), (24, -330, 0), 28), (.45, (-92, -262, 96), (-6, -190, 0), 27), (1, (-78, -92, 74), (0, -4, 0), 27)],
         sky='angkasa', s0=(74, 30, 7.0, (1, .90, .74)), s1=(74, 30, 7.0, (1, .90, .74)), ev=.42, licin=.6, jerebu=dict(HAZE_D=.00072)),
    dict(n='madinah', jk=4, set='madinah', t=(20, 32.5), k=[(0, (-92, -182, 50), (28, 62, 0), 25), (.45, (-104, -36, 84), (92, 262, 0), 25), (1, (-72, 128, 112), (178, 520, 14), 26)],
         sky='pagi', s0=(72, 17, 6.0, (1, .80, .55)), s1=(66, 21, 5.8, (1, .84, .62)), ev=.40, licin=.5),
    dict(n='uhud kini', jk=6, set='uhud_kini', t=(32.5, 42.5), k=[(0, (-760, -2750, 700), (120, 300, 60), 26), (.58, (-440, -1250, 420), (60, 220, 20), 27), (1, (-165, -330, 135), (8, 24, 4), 27)],
         sky='cerah', s0=(62, 30, 5.6, (1, .89, .71)), s1=(58, 33, 5.6, (1, .90, .74)), ev=.16, licin=1.0, ikut=True),
    dict(n='bukit pemanah', jk=4, set='uhud_lama', t=(42.5, 52.5), k=[(0, (-165, -330, 135), (8, 24, 4), 27), (.55, (-128, -196, 66), (14, 0, 8), 27), (1, (-84, -128, 38), (20, -4, 11), 27)],
         sky='pagi', s0=(66, 20, 6.0, (1, .82, .58)), s1=(62, 23, 6.0, (1, .85, .62)), ev=.36, licin=1.0),
    dict(n='dua pasukan', jk=4, set='uhud_lama', t=(52.5, 62.5), k=[(0, (66, -46, 36), (-240, 62, 0), 27), (.42, (96, -78, 60), (-250, 52, 0), 27), (1, (124, -128, 108), (-280, 30, 0), 27)],
         sky='pagi', s0=(58, 27, 5.9, (1, .87, .67)), s1=(54, 30, 5.9, (1, .88, .70)), ev=.30, licin=.45),
    dict(n='pemanah turun', jk=4, set='uhud_lama', t=(62.5, 70), k=[(0, (-116, -74, 40), (16, -8, 9), 27), (1, (-176, -92, 66), (-14, 4, 5), 27)],
         sky='cerah', s0=(-16, 38, 6.0, (1, .89, .72)), s1=(-22, 36, 6.0, (1, .88, .71)), ev=.18, licin=.4),
    dict(n='pasukan berkuda', jk=4, set='uhud_lama', t=(70, 77.5), k=[(0, (214, 176, 20), (6, -86, -8), 29), (.5, (250, 176, 30), (-14, -50, -24), 29), (1, (290, 170, 44), (-80, 42, -40), 29)],
         sky='petang', s0=(-70, 24, 7.0, (1, .80, .55)), s1=(-76, 21, 7.2, (1, .77, .51)), ev=.10, licin=.4),
    dict(n='syuhada', jk=5, set='uhud_lama', t=(77.5, 87.5), k=[(0, (-230, 30, 30), (-10, 210, 8), 27), (1, (-330, -30, 74), (40, 420, 40), 27)],
         sky='senja', s0=(-80, 13, 7.0, (1, .70, .42)), s1=(-84, 10, 6.8, (1, .64, .36)), ev=.80, licin=.4),
    dict(n='ayat', jk=12, set='uhud_lama', t=(87.5, 100), k=[(0, (-392, -96, 58), (372, 1330, 205), 27), (1, (-306, 44, 92), (440, 1370, 205), 27)],
         sky='pagi', s0=(80, 13, 5.4, (1, .77, .51)), s1=(77, 16, 5.4, (1, .81, .57)), ev=.22, licin=.4),
    dict(n='makam syuhada', jk=4, set='uhud_kini', t=(100, 110), k=[(0, (-190, 40, 46), (10, 170, 10), 27), (.5, (-196, 6, 62), (16, 190, 14), 27), (1, (-170, -60, 86), (50, 260, 24), 28)],
         sky='cerah', s0=(-52, 28, 5.6, (1, .88, .69)), s1=(-56, 26, 5.6, (1, .87, .67)), ev=.18, licin=.5),
    dict(n='penutup', jk=8, set='uhud_kini', t=(110, 120), k=[(0, (-300, -560, 190), (110, 560, 90), 26), (1, (-620, -2350, 700), (200, 900, 130), 26)],
         sky='senja', s0=(-84, 12.0, 7.0, (1, .68, .40)), s1=(-88, 9.0, 6.8, (1, .60, .33)), ev=.95, malam=(.10, .40), licin=.3),
]


# laluan rombongan keluar dari Madinah (meter, asalan Masjid Nabawi). Dipakai oleh madinah.py (lorong tanpa rumah dan kurma) dan cahaya.py
JALAN = [(20, -215), (42, -120), (60, -40), (66, 40), (74, 120), (104, 220), (150, 330), (196, 450), (226, 580), (232, 720), (214, 880), (196, 1060), (200, 1260), (230, 1500), (280, 1900)]


def syot(t):
    return next((i for i, s in enumerate(SHOTS) if s['t'][0] <= t < s['t'][1]), len(SHOTS) - 1)


def kamera(t, i=None):
    """(nombor syot, pecahan syot 0..1, kedudukan, sasaran, lensa) pada masa t."""
    i = syot(t) if i is None else i
    sh = SHOTS[i]
    if sh.get('ikut') and t >= sh['t'][1]:                      # peralihan larut dari zaman ke zaman: kamera kedua-dua syot sama tepat
        return (i, 1.0, *kamera(t, i + 1)[2:])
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
