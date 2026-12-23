"""Eksport saat setiap bahagian mendarat, dengan arah dan jaraknya dari kamera, untuk kesan bunyi.
python blender/acara.py keluar.json"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adegan
import geo
import moden
from geo import Vector

NF = int(adegan.DUR * adegan.FPS)
sc = adegan.setup(1)
cam = adegan.CAM['o']
by = {}
for p in geo.PIECES:
    n = p.ob.name.split('.')[0]
    # kubah plumbum melarut di atas bata: satu bunyi pada permulaan larutan, tiada bunyi buang untuk setiap bata
    for t, k in ((p.t0 + (.09 if p.mode == 'larut' else p.d * .92), 'pasang'), ((p.t1 if p.t1 is not None and n != 'batakubah' else -1) + .05, 'buang')):
        if 0 <= t < adegan.DUR and p.d > .05 or (k == 'buang' and 0 <= t < adegan.DUR and p.d1 > .05):
            by.setdefault(int(t * adegan.FPS), []).append((t, n, k, Vector(p.c)))
for ob, t0 in moden.PAYUNG:
    by.setdefault(int(t0 * adegan.FPS), []).append((t0, 'payung', 'buka', ob.matrix_world.translation.copy()))
for p, c, s, t0 in moden.KUBAH27:
    by.setdefault(int(t0 * adegan.FPS), []).append((t0, 'kubah27', 'buka', Vector(c)))
ev = []
for f in sorted(by):
    adegan.at(f / adegan.FPS)
    inv = cam.matrix_basis.inverted()
    for t, n, k, q in by[f]:
        c = inv @ q
        ev.append((round(t, 4), n, k, round(math.degrees(math.atan2(c.x, -c.z)), 1), round(c.length, 1), round(q.z, 1)))
ev.sort()
json.dump(ev, open(sys.argv[1], 'w'))
n = {}
for e in ev:
    a = n.setdefault((e[1], e[2]), [0, 99, 0])
    a[0] += 1
    a[1], a[2] = min(a[1], e[0]), max(a[2], e[0])
print('>>', len(ev), 'acara')
for k, (c, a, b) in sorted(n.items(), key=lambda v: v[1][1]):
    print(f'{k[0]:16s} {k[1]:7s} {c:5d}  {a:6.2f}-{b:6.2f}')
