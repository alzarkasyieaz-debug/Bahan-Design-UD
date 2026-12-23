"""Eksport kedudukan skrin tempat-tempat penting, arah kompas dan jarak bagi setiap bingkai (untuk label dalam gabung.py).
python blender/jejak.py data/jejak.json"""
import json
import math
import os
import sys
SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
os.environ.setdefault('NUR_OLAH', os.path.join(SINI, '..', 'data', 'olah'))
import numpy as np
import adegan
from asas import ease_io, ramp

A, B = np.array([-1.8, 1.9, 60.0]), adegan.PUNCAK + np.array([0, 0, 24.0])


def garis(t):
    return A + (B - A) * t + np.array([0, 0, 4 * 130 * t * (1 - t)])


def unjur(loc, tgt, lensa, p):
    f = np.array(tgt, float) - loc
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    d = np.array(p, float) - loc
    z = d @ f
    if z < 1:
        return None
    k = lensa / 36 * 1920 / z
    return [round(960 + d @ r * k, 2), round(540 - d @ np.cross(r, f) * k, 2)]


TITIK = dict(kaabah=(-1.8, 1.9, 13.0), haram=(0, 0, 30.0), nur=tuple(adegan.PUNCAK + (0, 0, 2.0)), gua=tuple(adegan.GUA + (0, 0, 4.4)), kampung=(0, 0, 14.0))
out = dict(arah=[], jarak=[], garis=[], **{k: [] for k in (*TITIK, 'tengah')})
for f in range(int(adegan.FPS * adegan.DUR)):
    i, u, loc, tgt, lensa = adegan.kamera(f / adegan.FPS)
    loc = np.array(loc, float)
    out['arah'].append(round(math.degrees(math.atan2(tgt[0] - loc[0], tgt[1] - loc[1])) % 360, 2))
    out['jarak'].append(round(float(np.hypot(*(adegan.PUNCAK - loc)[:2])) / 1000, 3))
    g = adegan.SHOTS[i].get('garis')
    g = ease_io(ramp(u, g[0], g[1])) if g else 0.0
    out['garis'].append(round(g, 4))
    out['tengah'].append(unjur(loc, tgt, lensa, garis(g * .5)))
    for k, p in TITIK.items():
        out[k].append(unjur(loc, tgt, lensa, p))
out['km'] = round(float(np.hypot(*(adegan.GUA - np.array(TITIK['kaabah']))[:2])) / 1000, 3)
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
print('>> jarak Kaabah ke Gua Hira', out['km'], 'km')
