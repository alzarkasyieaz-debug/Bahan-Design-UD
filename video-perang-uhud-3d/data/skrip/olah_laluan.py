"""Peta 3D Makkah - Madinah: mozek Sentinel-2 100 m dan rupa bumi 300 m, serta laluan anggaran tentera Quraisy ke Uhud.
python -I olah_laluan.py <folder_mentah> <folder_keluar>. Koordinat keluaran: meter, asalan Masjid Nabawi 39.6112 T 24.4672 U.
Tempat yang disebut dalam sirah: Makkah, al-Abwa', Wadi al-'Aqiq (barat Madinah), kemudian membelok ke 'Aynayn di kaki Uhud. Jalan di antaranya ialah laluan kos terendah, bukan jejak sebenar."""
import sys
import cv2
import numpy as np
from pyproj import Transformer
from scipy import ndimage as nd
from skimage.graph import route_through_array

src, out = sys.argv[1:3]
T, I = Transformer.from_crs(4326, 32637, always_xy=True), Transformer.from_crs(32637, 4326, always_xy=True)
K = np.array(T.transform(39.6112, 24.4672))
G = nd.gaussian_filter
s = np.load(f'{src}/s2_laluan.npz')
nama = sorted({k.split('|')[0] for k in s.files})
px = 100.0
X0, X1 = 400000, 700000
Y0, Y1 = min(s[f'{n}|t'][1] for n in nama) - 109800, max(s[f'{n}|t'][1] for n in nama)
W, H = int((X1 - X0) / px), int((Y1 - Y0) / px)
print('kanvas', W, H, 'UTM', X0, X1, Y0, Y1)
# ---- mozek dengan padanan gain dan jahitan kabur, bermula di tengah
M, isi = np.zeros((H, W, 3), np.float32), np.zeros((H, W), bool)
tengah = np.array([570000, 2540000])
for n in sorted(nama, key=lambda n: np.hypot(*(s[f'{n}|t'] + (54900, -54900) - tengah))):
    kiri, atas = s[f'{n}|t']
    a = np.stack([s[f'{n}|B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32) / 10000
    c, r = int(round((kiri - X0) / px)), int(round((Y1 - atas) / px))
    c0, c1, r0, r1 = max(0, c), min(W, c + 1098), max(0, r), min(H, r + 1098)
    if c0 >= c1 or r0 >= r1:
        continue
    a = a[r0 - r:r1 - r, c0 - c:c1 - c]
    V = nd.binary_erosion(a.min(-1) > 0, iterations=2)
    P, q = M[r0:r1, c0:c1], isi[r0:r1, c0:c1]
    t = V & q & (a.mean(-1) > .08)
    g = np.array([np.median(P[t][:, k]) / np.median(a[t][:, k]) for k in range(3)]) if t.sum() > 3000 else np.ones(3)
    baru = V & ~q
    if q.any():
        d = nd.distance_transform_edt(q)
        w = np.where(q, np.clip(1 - d / 30, 0, 1) * .5 * V, V)[..., None].astype(np.float32)
        w[baru] = 1
        P[:] = P * (1 - w) + a * g.astype(np.float32) * w
    else:
        P[V] = a[V]
    q |= V
    print(n, 'gain', g.round(3))
print('liputan', round(float(isi.mean()), 4))
if not isi.all():
    ix = nd.distance_transform_edt(~isi, return_distances=False, return_indices=True)
    M[~isi] = G(M[ix[0], ix[1]], (12, 12, 0))[~isi]
M = M[::-1]                                                   # baris 0 = selatan
# ---- rupa bumi 300 m
D = np.load(f'{src}/dem90.npz')
z9, (lo0, la0, h9) = D['z'], D['asal']
Zs = G(z9, 1.3)
st = 300.0
gx, gy = np.arange(X0 - 60000, X1 + 40001, st), np.arange(Y0 - 60000, Y1 + 60001, st)
X, Y = np.meshgrid(gx, gy)
lo, la = I.transform(X, Y)
r_, s_ = (la - la0) / h9 - .5, (lo - lo0) / h9 - .5
z = nd.map_coordinates(Zs, [r_, s_], order=1, mode='nearest')
mx = nd.map_coordinates(nd.maximum_filter(z9, 3), [r_, s_], order=1, mode='nearest')
z = z + .45 * (mx - z) * np.clip((mx - z) / 60, 0, 1)            # puncak gunung kekal tajam
lt = nd.binary_opening(z9 <= .05, iterations=2)
lb, nb = nd.label(lt)
sz = np.bincount(lb.ravel())
lt = (sz > 4000)[lb] & (lb > 0)                               # laut sahaja, bukan sabkha kecil
laut = nd.map_coordinates(nd.uniform_filter(lt.astype(np.float32), 3), [r_, s_], order=1, mode='nearest')
u, v = (X - X0) / px - .5, (Y - Y0) / px - .5
kecil = np.stack([nd.map_coordinates(G(M[..., k], 1.3), [v, u], order=1, mode='nearest') for k in range(3)], -1)
gyy, gxx = np.gradient(z, st)
rng = np.random.default_rng(5)
hingar = sum(a_ * cv2.resize(rng.normal(size=(int(len(gy) * .3 / k_) + 2, int(len(gx) * .3 / k_) + 2)).astype(np.float32), (len(gx), len(gy)), interpolation=cv2.INTER_CUBIC) for a_, k_ in ((1, 22), (.7, 8), (.5, 3)))
gurun = np.array([.292, .222, .158]) * (1 + .08 * hingar - .9 * np.clip(np.hypot(gxx, gyy), 0, .35) - .10 * np.clip(z / 1500, 0, 1))[..., None]
gurun = np.where((laut > .5)[..., None], np.array([.012, .040, .070]), gurun)
dalam = (u > 6) & (u < W - 7) & (v > 6) & (v < H - 7)
w = np.clip((G(dalam.astype(np.float32), 10)[..., None] - .5) * 2, 0, 1)
tepi = kecil * w + gurun * (1 - w)
lautM = nd.map_coordinates(laut, np.meshgrid((Y0 + px * (np.arange(H) + .5) - gy[0]) / st, (X0 + px * (np.arange(W) + .5) - gx[0]) / st, indexing='ij'), order=1).astype(np.float32)
biru = (M[..., 2] > M[..., 0] * 1.02) & (M.mean(-1) < .14)
air = np.clip(G((lautM > .5).astype(np.float32) * biru, .8) * 1.3 - .15, 0, 1)
ekst = np.array([X0 - K[0], Y0 - K[1], X1 - K[0], Y1 - K[1]])
# ---- Madinah 20 m daripada imej Uhud
S2 = np.load(f'{src}/s2_uhud.npz')
mad = np.stack([S2[f'uhud_B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)[::-1] / 10000
mad = cv2.resize(mad, (800, 800), interpolation=cv2.INTER_AREA)
wb = S2['uhud_wb']
su = M[int((wb[1] - Y0) / px):int((wb[3] - Y0) / px), int((wb[0] - X0) / px):int((wb[2] - X0) / px)]
mad *= np.array([np.median(su[..., k]) / np.median(mad[..., k]) for k in range(3)], np.float32)
# ---- laluan anggaran
TT = [('Makkah', 21.4225, 39.8262), ('Usfan', 21.921, 39.349), ('al-Juhfah', 22.705, 39.145), ("al-Abwa'", 23.106, 39.095), ('Dhul Hulaifah', 24.4139, 39.5427), ("Wadi al-'Aqiq", 24.497, 39.560), ('Uhud', 24.5000, 39.6050)]
Q = np.array([T.transform(b, a) for _, a, b in TT]) - K
ln = 3
g = np.hypot(*np.gradient(G(z9, 1.2)[::ln, ::ln], 92.5 * ln, 85.0 * ln))
kos = 1 + (g / .045) ** 1.5 * 1.8 + 200 * lt[::ln, ::ln]


def rc(p):
    a, b = I.transform(p[0] + K[0], p[1] + K[1])
    return int(((b - la0) / h9 - .5) / ln), int(((a - lo0) / h9 - .5) / ln)


L = []
for a, b in zip(Q, Q[1:]):
    ra, rb = rc(a), rc(b)
    r0, r1, c0, c1 = max(0, min(ra[0], rb[0]) - 70), max(ra[0], rb[0]) + 70, max(0, min(ra[1], rb[1]) - 70), max(ra[1], rb[1]) + 70
    j, _ = route_through_array(kos[r0:r1, c0:c1], (ra[0] - r0, ra[1] - c0), (rb[0] - r0, rb[1] - c0), fully_connected=True, geometric=True)
    j = np.array(j, float) + (r0, c0)
    q = np.column_stack(T.transform(lo0 + (j[:, 1] * ln + .5) * h9, la0 + (j[:, 0] * ln + .5) * h9)) - K
    q[0], q[-1] = a, b
    L.append(q if not L else q[1:])
L = np.vstack(L)
d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))])
m = np.arange(0, d[-1], 300.0)
P = np.column_stack([nd.gaussian_filter1d(np.interp(m, d, L[:, k]), 5, mode='nearest') for k in (0, 1)])
P[0], P[-1] = Q[0], Q[-1]
d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
zp = nd.map_coordinates(z, [(P[:, 1] + K[1] - gy[0]) / st, (P[:, 0] + K[0] - gx[0]) / st], order=1)
print('laluan', round(d[-1] / 1000, 1), 'km; garis lurus Makkah-Uhud', round(float(np.hypot(*(Q[-1] - Q[0]))) / 1000, 1), 'km; titik', len(P))
np.savez_compressed(f'{out}/laluan.npz', z=np.where(laut > .5, np.minimum(z, 0), z).astype(np.float32), gx=(gx - K[0]).astype(np.float32), gy=(gy - K[1]).astype(np.float32), rgb=np.clip(M, 0, 1).astype(np.float16), air=air.astype(np.float16), ekst=ekst, px=px,
                    mad=mad.astype(np.float16), mad_ekst=wb - np.array([*K, *K]), tepi=np.clip(tepi, 0, 1).astype(np.float16), tepi_ekst=np.array([gx[0] - st / 2 - K[0], gy[0] - st / 2 - K[1], gx[-1] + st / 2 - K[0], gy[-1] + st / 2 - K[1]]),
                    P=P.astype(np.float32), zp=zp.astype(np.float32), d=d.astype(np.float32), Q=Q, nama=np.array([a for a, _, _ in TT]))
b = (np.clip(M[::4, ::4] / .36, 0, 1) ** .5 * 255).astype(np.uint8)[::-1, :, ::-1].copy()
for p in P:
    cv2.circle(b, (int((p[0] - ekst[0]) / px / 4), b.shape[0] - int((p[1] - ekst[1]) / px / 4)), 1, (0, 200, 255), -1)
cv2.imwrite(f'{out}/l_peta.jpg', np.hstack([b, cv2.resize((np.clip(tepi / .36, 0, 1) ** .5 * 255).astype(np.uint8)[::-1, :, ::-1], (int(b.shape[0] * tepi.shape[1] / tepi.shape[0]), b.shape[0]))]))
