"""Langkah 2: tukar data peta mentah kepada peta.json.
python eksport_peta.py ../peta.json     (jalankan dalam folder yang mengandungi fail .pkl daripada muat_peta.py)
Rangka model: asal di pusat masjid, diputar 4.03 darjah supaya dinding masjid selari dengan paksi; -y = arah kiblat, unit meter.
Ketinggian bangunan yang tiada dalam peta dianggarkan mengikut keluasan dan jarak."""
import json
import math
import pickle
import sys
import warnings
from collections import Counter
import numpy as np
from shapely import wkb
from shapely.affinity import rotate, translate
from shapely.geometry import Point
from shapely.ops import transform, unary_union

warnings.filterwarnings('ignore')
LON0, LAT0 = 39.61725, 24.43925
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110850
PUSAT, PUTAR = (.522, 12.665), 4.03


def m(g):
    g = transform(lambda x, y, z=None: ((x - LON0) * KX, (y - LAT0) * KY), g)
    return rotate(translate(g, -PUSAT[0], -PUSAT[1]), PUTAR, origin=(0, 0))


L = lambda k: [(m(wkb.loads(b['geometry'])), b) for b in pickle.load(open(f'{k}.pkl', 'rb'))]
r1 = lambda c: [[round(x, 1), round(y, 1)] for x, y in c]
kepingan = lambda g: list(g.geoms) if hasattr(g, 'geoms') else [g]
B, I, U, J = L('building'), L('infrastructure'), L('land_use'), L('segment')
O = Point(0, 0)
mos = next(g for g, _ in B if g.contains(O) and 4000 < g.area < 7000) if any(g.contains(O) and 4000 < g.area < 7000 for g, _ in B) else min((g for g, _ in B if 3000 < g.area < 9000), key=lambda g: g.distance(O))
print('masjid', round(mos.area), [round(v, 1) for v in mos.bounds])
jarak = lambda g: g.distance(mos)
out = {}
dat = max((g for g, b in U if b.get('class') in ('pedestrian', 'plaza') and g.geom_type == 'Polygon' and jarak(g) < 60), key=lambda g: g.area)
print('dataran', round(dat.area), [round(v) for v in dat.bounds])
out['dataran'] = r1(dat.simplify(1).exterior.coords[:-1])
keb = [p for g, b in U if b.get('class') in ('orchard', 'farmland', 'plant_nursery', 'farm') for p in kepingan(g) if p.geom_type == 'Polygon' and p.area > 900 and O.distance(p) < 1500]
out['kebun'] = [r1(p.simplify(3).exterior.coords[:-1]) for p in keb]
print('kebun', len(keb), Counter(b.get('class') for _, b in U).most_common(14))
K = unary_union([p.buffer(0) for p in keb])
q = np.random.default_rng(4)
kota = []
for g, b in B:
    for p in kepingan(g):
        d = jarak(p)
        if p.geom_type != 'Polygon' or p.area < 24 or p.area > 60000 or d < 3 or O.distance(p) > 1500:
            continue
        a, u = p.area, q.uniform()
        h = b.get('height') or (b.get('num_floors') or 0) * 3.5
        if not h or h < 3:
            h = 9 + 8 * u if a > 700 else 7 + 8 * u if a > 220 else 4 + 4 * u
        if dat.contains(p.centroid) and a < 900:
            h = min(h, 5.0)
        kota.append([r1(p.simplify(.6 if d < 300 else 1.6).exterior.coords[:-1]), round(float(h), 1), round(d)])
out['kota'] = kota
W = {'motorway': 22, 'trunk': 20, 'primary': 16, 'secondary': 13, 'tertiary': 10, 'residential': 7, 'unclassified': 7, 'living_street': 6}
jl = []
for g, b in J:
    w = W.get(b.get('class'))
    if not w or O.distance(g) > 1700:
        continue
    g = g.difference(dat.buffer(1.5))
    jl += [[r1(p.simplify(1.0).coords), w] for p in kepingan(g) if p.geom_type == 'LineString' and p.length > 6]
out['jalan'] = jl
print('kota', len(kota), 'jalan', len(jl), 'dekat', [(k[2], k[1], round(k[0][0][0]), round(k[0][0][1])) for k in kota if k[2] < 45])
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
