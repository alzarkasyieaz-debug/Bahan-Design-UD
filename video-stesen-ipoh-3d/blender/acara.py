"""Eksport saat setiap bahagian mendarat, dengan arah dan jaraknya dari kamera, untuk kesan bunyi.
python acara.py keluar.json"""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim, geo, tapak
from geo import Vector

sc = anim.setup(1)
cam = sc.camera
by = {}
for p in geo.PIECES:
    nm = p.ob.name.split('.')[0]
    for t, k in ((p.t0 + p.d * .92, 'pasang'), ((p.t1 or -1) + .05, 'buang')):
        if 0 <= t < 30:
            by.setdefault(int(t * 24), []).append((t, nm, k, Vector(p.c)))
ev, keretapi = [], []
for f in range(720):
    anim.at(f / 24)
    inv = cam.matrix_basis.inverted()

    def rel(q):
        c = inv @ q
        return round(math.degrees(math.atan2(c.x, -c.z)), 1), round(c.length, 1)
    for t, nm, k, q in by.get(f, []):
        ev.append((round(t, 4), nm, k, *rel(q), round(q.z, 2)))
    if f < 120 or 480 <= f < 600:
        x = anim.train_x(f / 24)
        keretapi.append((f / 24, round(x, 2), *rel(Vector((x, tapak.RY, 3)))))
ev.sort()
lampu = sorted({round(on, 4) for *_, on in tapak.LIGHTS})
json.dump(dict(acara=ev, keretapi=keretapi, lampu=lampu), open(sys.argv[1], 'w'))
n = {}
for e in ev:
    n[(e[1], e[2])] = n.get((e[1], e[2]), 0) + 1
print('>>', len(ev), 'acara', sorted(n.items(), key=lambda a: -a[1]))
print('>> lampu', lampu)
