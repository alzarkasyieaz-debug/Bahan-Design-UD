"""Langkah 2: tukar data peta mentah kepada peta.json (meter, asal di 24.46720 U, 39.61115 T; +x timur, +y utara).
python eksport_peta.py ../peta.json     (jalankan dalam folder yang mengandungi fail .pkl daripada muat_peta.py)
Ketinggian bangunan yang tiada dalam peta dianggarkan mengikut keluasan dan jarak."""
import pickle, math, json, warnings, sys
import numpy as np
warnings.filterwarnings('ignore')
from shapely import wkb
from shapely.ops import transform, unary_union
from shapely.geometry import Polygon, Point, box
LON0, LAT0 = 39.61115, 24.46720
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110850
m = lambda g: transform(lambda x, y, z=None: ((x - LON0) * KX, (y - LAT0) * KY), g)
L = lambda k: [(m(wkb.loads(b['geometry'])), b) for b in pickle.load(open(f'{k}.pkl', 'rb'))]
B, I, U, J = L('building'), L('infrastructure'), L('land_use'), L('segment')
r1 = lambda c: [[round(x, 1), round(y, 1)] for x, y in c]
mos = max(B, key=lambda r: r[0].area)[0]
out = {'masjid': r1(mos.simplify(.4).exterior.coords[:-1])}
mn = [(g.centroid.x, g.centroid.y, b['height']) for g, b in B if b.get('height') in (70.0, 104.0)]
out['menara'] = [[round(x, 1), round(y, 1), h] for x, y, h in sorted(mn, key=lambda r: (r[2], r[1], r[0]))]
dom, court = [], []
for g, b in I:
    if b.get('class') in ('wall', 'fence') and g.geom_type == 'LineString' and len(g.coords) >= 4 and mos.buffer(2).contains(g):
        p = Polygon(g.coords) if g.is_closed or math.dist(g.coords[0], g.coords[-1]) < 3 else None
        if p is None: continue
        x0, y0, x1, y1 = p.bounds
        if 180 < p.area < 480 and abs((x1 - x0) - (y1 - y0)) < 5: dom.append([round(p.centroid.x, 1), round(p.centroid.y, 1)])
        elif 900 < p.area < 4000: court.append([round(v, 1) for v in (x0, y0, x1, y1)])
out['kubah'], out['halaman'] = sorted(dom, key=lambda c: (round(c[1] / 20), c[0])), court
print('menara', len(out['menara']), 'kubah', len(dom), 'halaman', court)
ped = [g for g, b in U if b.get('class') in ('pedestrian', 'plaza')]
near = [g for g in ped if g.distance(mos) < 5 or g.contains(mos)]
print('dataran', [(round(g.area), [round(v) for v in g.bounds], b.get('class')) for g, b in U if b.get('class') in ('pedestrian', 'plaza')])
pagar = [g for g, b in I if b.get('class') == 'wall' and g.length > 900]
print('pagar', [(round(g.length), [round(v) for v in g.bounds], g.is_closed) for g in pagar])
out['pagar'] = r1(max(pagar, key=lambda g: g.length).simplify(1).coords) if pagar else []
baq = max((g for g, b in U if b.get('class') == 'cemetery'), key=lambda g: g.area)
out['baqi'] = r1(baq.simplify(1.5).exterior.coords[:-1])
rng = np.random.default_rng(4)
C = Point(0, 120)
city, kiosk = [], []
dat = max((g for g, b in U if b.get('class') == 'pedestrian'), key=lambda g: g.area); fence = Polygon(dat.exterior)
out['dataran'] = r1(fence.simplify(1).exterior.coords[:-1]); del out['pagar']
for g, b in B:
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        d = q.distance(mos)
        if q.area > 90000 or q.area < 24 or d < .5 or C.distance(q) > 1650: continue
        if fence.contains(q.centroid) and q.area < 700:
            if q.area > 100: kiosk.append([round(q.centroid.x, 1), round(q.centroid.y, 1), round(math.sqrt(q.area), 1)])
            continue
        a, u = q.area, rng.uniform()
        h = b.get('height') or (b.get('num_floors') or 0) * 3.6
        if not h or h < 5:
            if d < 480: h = 36 + 18 * u if a > 600 else 28 + 14 * u if a > 260 else 8 + 8 * u
            elif d < 850: h = 18 + 20 * u if a > 400 else 11 + 12 * u
            else: h = 10 + 16 * u * u if a > 300 else 7 + 9 * u
        bx = q.bounds
        if a > 12000: h = 14.0
        if -180 < bx[1] and bx[3] < -128 and a > 9000: h = 13.0
        city.append([r1(q.simplify(1.0 if d < 700 else 2.0).exterior.coords[:-1]), round(float(h), 1), round(d)])
out['bandar'], out['kiosk'] = city, kiosk
W = {'motorway': 18, 'trunk': 18, 'primary': 16, 'secondary': 13, 'tertiary': 10, 'residential': 7, 'unclassified': 7, 'living_street': 6}
rd = []
for g, b in J:
    w = W.get(b.get('class'))
    if not w or C.distance(g) > 1900: continue
    g = g.difference(fence.buffer(8))
    if g.is_empty: continue
    rd += [[r1(q.simplify(1.2).coords), w] for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.length > 6]
out['jalan'] = rd
from collections import Counter
print('bandar', len(city), 'kiosk', len(kiosk), 'jalan', len(rd), Counter(b.get('class') for g, b in J).most_common(12))
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
