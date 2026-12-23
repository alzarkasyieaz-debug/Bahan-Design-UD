"""Masjidil Haram, 13 menara dan Menara Jam daripada bahagian bangunan 3D OpenStreetMap -> tatasusunan mesh.
python -I olah_haram.py <folder_mentah> <folder_olah>      (jalankan selepas olah_bandar.py)
Setiap muka membawa warna dan 'jenis': 0 polos, 1 tingkap hotel, 2 gerbang masjid, 3 emas, 4 kaca, 5 bumbung."""
import pickle, sys
import numpy as np, shapely
from pyproj import Transformer
src, out = sys.argv[1:3]
T = Transformer.from_crs(4326, 32637, always_xy=True)
K = np.array(T.transform(39.8262, 21.4225))
nama = lambda r: (r.get('names') or {}).get('primary') or ''
lokal = lambda g: shapely.transform(g, lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])) - K)
hx = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5))
B = pickle.load(open(f'{src}/building.pkl', 'rb')); PT = pickle.load(open(f'{src}/building_part.pkl', 'rb'))
bid = {r['id']: r for r in B}


class M:
    def __init__(s):
        s.v, s.l, s.s, s.c, s.j, s.uv, s.nl = [], [], [], [], [], [], 0

    def muka(s, P, col, j, uv=None):
        o = len(s.v); s.v += [tuple(p) for p in P]; s.s.append(s.nl); s.l += range(o, o + len(P)); s.nl += len(P)
        s.c.append(col); s.j.append(j); s.uv += list(uv) if uv is not None else [(0, 0)] * len(P)

    def simpan(s, f, **k):
        np.savez(f, v=np.array(s.v, np.float32), l=np.array(s.l, np.int32), s=np.array(s.s, np.int32), c=np.array(s.c, np.float32), j=np.array(s.j, np.float32), uv=np.array(s.uv, np.float32), **k)
        print(f.split('/')[-1], 'muka', len(s.s), 'bucu', len(s.v))


def ring(a):
    a = np.array(a)[:-1]
    return a if np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]) > 0 else a[::-1]


def bahagian(m, p, z0, z1, shape, rh, cw, cr, jw, jr, pusat):
    a = ring(p.exterior.coords); n = len(a); c = np.array(p.centroid.coords[0])
    if shape in ('dome', 'pyramidal'):
        rh = min(rh or (z1 - z0), z1 - z0)
    elif shape == 'round':
        rh = min(rh or 5, z1 - z0)
    elif shape in ('skillion', 'mansard', 'gabled', 'saltbox'):
        rh = min(rh or (z1 - z0), z1 - z0)
    else:
        rh = 0
    zd = z1 - rh
    if shape == 'skillion':                                  # cerun meninggi ke arah pusat menara
        k = np.array(pusat) - c; k /= max(np.hypot(*k), 1e-6); s = a @ k; q = (s - s.min()) / max(np.ptp(s), 1e-6); zt = zd + rh * q
    elif shape in ('round', 'gabled'):
        o = shapely.minimum_rotated_rectangle(p); b = np.array(o.exterior.coords)[:4]; e1, e2 = b[1] - b[0], b[2] - b[1]
        pj = e1 if np.hypot(*e1) > np.hypot(*e2) else e2; pj = pj / np.hypot(*pj); L = max(np.hypot(*e1), np.hypot(*e2)) / 2
        pd = np.array([-pj[1], pj[0]]); W = min(np.hypot(*e1), np.hypot(*e2)) / 2; k = 14
        t = np.linspace(-1, 1, k + 1); zz = zd + rh * (np.sqrt(np.clip(1 - t * t, 0, 1)) if shape == 'round' else 1 - np.abs(t))
        for g in (-1, 1):
            f = [(*(c + pj * L * x + pd * W * g), z) for x, z in zip(t, zz)]
            bw = [(*(c + pj * L + pd * W * g), z0), (*(c - pj * L + pd * W * g), z0)]
            P = f + bw; m.muka(P if g > 0 else P[::-1], cw, jw)
        for i in range(k):
            m.muka([(*(c + pj * L * t[i] - pd * W), zz[i]), (*(c + pj * L * t[i + 1] - pd * W), zz[i + 1]), (*(c + pj * L * t[i + 1] + pd * W), zz[i + 1]), (*(c + pj * L * t[i] + pd * W), zz[i])], cr, jr)
        return
    else:
        zt = np.full(n, zd)
    u = np.concatenate([[0], np.cumsum(np.hypot(*(np.roll(a, -1, 0) - a).T))])
    for i in range(n):
        j = (i + 1) % n
        if max(zt[i], zt[j]) > z0 + .01:
            m.muka([(*a[i], z0), (*a[j], z0), (*a[j], zt[j]), (*a[i], zt[i])], cw, jw, [(u[i], z0), (u[i + 1], z0), (u[i + 1], zt[j]), (u[i], zt[i])])
    for h in p.interiors:
        b = ring(h.coords)[::-1]; uu = np.concatenate([[0], np.cumsum(np.hypot(*(np.roll(b, -1, 0) - b).T))])
        for i in range(len(b)):
            j = (i + 1) % len(b); m.muka([(*b[i], z0), (*b[j], z0), (*b[j], zd), (*b[i], zd)], cw, jw, [(uu[i], z0), (uu[i + 1], z0), (uu[i + 1], zd), (uu[i], zd)])
    if shape in ('dome', 'mansard'):
        N = 7 if shape == 'dome' else 2
        pr = [(np.cos(k / N * np.pi / 2), np.sin(k / N * np.pi / 2)) for k in range(N + 1)] if shape == 'dome' else [(1, 0), (.72, .7), (.45, 1)]
        for (r0, h0), (r1, h1) in zip(pr, pr[1:]):
            for i in range(n):
                j = (i + 1) % n; q = [(*(c + (a[i] - c) * r0), zd + rh * h0), (*(c + (a[j] - c) * r0), zd + rh * h0), (*(c + (a[j] - c) * r1), zd + rh * h1), (*(c + (a[i] - c) * r1), zd + rh * h1)]
                m.muka(q[:3] if r1 < .01 else q, cr, jr)
        if pr[-1][0] > .02:
            m.muka([(*(c + (v - c) * pr[-1][0]), z1) for v in a], cr, jr)
    elif shape == 'pyramidal':
        for i in range(n):
            m.muka([(*a[i], zd), (*a[(i + 1) % n], zd), (*c, z1)], cr, jr)
    elif p.interiors:                                        # bumbung berlubang: belah kepada segi tiga
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            q = ring(t.exterior.coords); m.muka([(*v, z1) for v in q], cr, jr)
    else:
        m.muka([(*v, z) for v, z in zip(a, zt)], cr, jr)


H, J = [r for r in PT if nama(bid.get(r['building_id'], {})) == 'المسجد الحرام'], [r for r in PT if nama(bid.get(r['building_id'], {})) == 'أبراج الساعة']
gH = [lokal(shapely.from_wkb(r['geometry'])) for r in H]
# pusat setiap menara masjid = kelompok bahagian kecil yang tinggi
kecil = np.array([g.centroid.coords[0] for r, g in zip(H, gH) if (r.get('min_height') or 0) > 70])
pus = []
for q in kecil:
    if not any(np.hypot(*(q - w)) < 14 for w in pus):
        pus.append(q)
pus = np.array([kecil[np.hypot(*(kecil - q).T) < 14].mean(0) for q in pus])
print('menara masjid', len(pus)); print(pus.round(1).tolist())
utama = max(gH, key=lambda g: g.area)
print('utama luas', round(utama.area), 'lubang', [(round(shapely.Polygon(h).area), [round(v, 1) for v in shapely.Polygon(h).centroid.coords[0]]) for h in getattr(utama, 'interiors', [])])
m = M(); lub = None
for r, g in zip(H, gH):
    for p in getattr(g, 'geoms', [g]):
        z0, z1, sh = r.get('min_height') or 0, r.get('height') or 0, r.get('roof_shape')
        if z1 <= 0 or z1 <= z0:
            continue
        c = np.array(p.centroid.coords[0]); d = np.hypot(*(pus - c).T); men = d.min() < 14 and p.area < 700
        fc = hx(r.get('facade_color') or '#EEECD4'); rc = r.get('roof_color')
        if p.area > 2500 and not men:                        # badan masjid
            cr, jw, jr = (.80, .79, .75), 2, 5
            if p.contains(shapely.Point(0, 0)) or any(shapely.Polygon(h).contains(shapely.Point(0, 0)) for h in p.interiors):
                lub = p
        else:
            cr, jw, jr = hx(rc) if rc else fc, 0, 0
        if rc == '#FFCC00':
            jr, cr = 3, (.83, .56, .16)
        if rc == '#008000':                                  # hujung menara: hijau tua
            cr = (.05, .20, .11)
        bahagian(m, p, z0, z1, sh, r.get('roof_height'), fc, cr, jw, jr, pus[d.argmin()] if men else c + (0, 1))
print('badan utama mengandungi Kaabah?', lub is not None, 'lubang' if lub is None else len(lub.interiors))
m.simpan(f'{out}/haram.npz', menara=pus, matafa=np.array([h for h in lub.interiors[0].coords]) if lub is not None and lub.interiors else np.zeros((0, 2)))
m = M(); sudut = np.array([(-93, -504.4), (-39, -504.4), (-93, -465), (-39, -465)])
for r in J:
    g = lokal(shapely.from_wkb(r['geometry']))
    for p in getattr(g, 'geoms', [g]):
        z0, z1, sh = r.get('min_height') or 0, r.get('height') or 0, r.get('roof_shape')
        fc, rc = r.get('facade_color') or '#ACA392', r.get('roof_color') or r.get('facade_color') or '#ACA392'
        c = np.array(p.centroid.coords[0]); pu = np.array((-66.0, -485.0))
        if p.area < 5 and 490 < z1 < 496:
            pu = sudut[np.hypot(*(sudut - c).T).argmin()]
        em = lambda h: h == '#FFCC00'
        cw, cr = ((.80, .53, .14) if em(fc) else hx(fc)), ((.80, .53, .14) if em(rc) else hx(rc))
        jw = 3 if em(fc) else 4 if fc == '#3D696B' else 1 if z1 <= 404 and p.area > 300 else 0
        jr = 3 if em(rc) else 4 if rc == '#3D696B' else 5 if p.area > 300 else 0
        bahagian(m, p, z0, z1, sh, r.get('roof_height'), cw, cr, jw, jr, pu)
m.simpan(f'{out}/jam.npz')
k = [lokal(shapely.from_wkb(r['geometry'])) for r in B if nama(r) == 'الكعبة'][0]
hj = [lokal(shapely.from_wkb(r['geometry'])) for r in B if nama(r) == 'الحجر'][0]
kb = np.array(shapely.minimum_rotated_rectangle(k).exterior.coords)[:4]; print('Kaabah', kb.round(2).tolist(), 'sisi', np.hypot(*(np.roll(kb, -1, 0) - kb).T).round(2)); print('Hijr', shapely.simplify(hj, .3).wkt[:300])
np.savez(f'{out}/kaabah.npz', kb=kb, hj=np.array(hj.exterior.coords))
