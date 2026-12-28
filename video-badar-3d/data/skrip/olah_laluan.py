"""Peta 3D Madinah - Badar: mozek Sentinel-2 dan rupa bumi 250 m, serta laluan anggaran melalui tempat persinggahan yang disebut dalam sirah.
python -I olah_laluan.py <folder_mentah> <folder_keluar>. Koordinat keluaran: meter, asalan 38.7885 T 23.7885 U."""
import sys
import cv2
import numpy as np
from pyproj import Transformer
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator

src, out = sys.argv[1:3]
T, I = Transformer.from_crs(4326, 32637, always_xy=True), Transformer.from_crs(32637, 4326, always_xy=True)
K = np.array(T.transform(38.7885, 23.7885))
G = nd.gaussian_filter
X0, Y0, X1, Y1 = 420000, 2510000, 620000, 2760000
px = 60.0
W, H = int((X1 - X0) / px), int((Y1 - Y0) / px)
X1, Y1 = X0 + W * px, Y0 + H * px
s, t = np.load(f'{src}/s2_lain.npz'), np.load(f'{src}/s2_isi.npz')
lapis = []
for r in ('r3', 'r2', 'r1', 'r0'):
    a = np.stack([s[f'{r}_B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)
    sah = (a.min(-1) > 0).astype(np.float32)
    h, w = int(round((2760000 - 2570000) / px)), W
    A = np.zeros((H, W, 3), np.float32); V = np.zeros((H, W), np.float32)
    V[:h] = cv2.resize(nd.binary_erosion(sah > 0, iterations=3).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    A[:h] = cv2.resize(a * sah[..., None], (w, h), interpolation=cv2.INTER_AREA) / np.maximum(cv2.resize(sah, (w, h), interpolation=cv2.INTER_AREA), 1e-3)[..., None]
    lapis.append((r, A / 10000, V > .99))
ids = sorted({k.split('|')[0] for k in t.files if '|B04' in k})
for i in ids:
    a = np.stack([t[f'{i}|B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)
    sah = (a.min(-1) > 0).astype(np.float32)
    A = cv2.resize(a * sah[..., None], (W, H), interpolation=cv2.INTER_LINEAR) / np.maximum(cv2.resize(sah, (W, H), interpolation=cv2.INTER_LINEAR), 1e-3)[..., None]
    lapis.append((i, A / 10000, cv2.resize(nd.binary_erosion(sah > 0, iterations=2).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) > .99))
# cantum dengan padanan gain dan jahitan kabur
M, isi = np.zeros((H, W, 3), np.float32), np.zeros((H, W), bool)
for n, A, V in lapis:
    tindih = V & isi & (A.mean(-1) > .08)
    g = np.ones(3)
    if tindih.sum() > 5000:
        g = np.array([np.median(M[tindih][:, c]) / np.median(A[tindih][:, c]) for c in range(3)])
    print(n, 'liputan', round(float(V.mean()), 3), 'gain', g.round(3))
    baru = V & ~isi
    if not isi.any():
        M[V] = A[V]
    elif baru.any():
        d = nd.distance_transform_edt(isi)                    # campur 25 piksel ke dalam kawasan sedia ada
        w = np.where(isi, np.clip(1 - d / 25, 0, 1) * .5 * V, V)[..., None].astype(np.float32)
        w[baru] = 1
        M = M * (1 - w) + A * g.astype(np.float32) * w
    isi |= V
print('jumlah liputan', round(float(isi.mean()), 4))
if not isi.all():
    ix = nd.distance_transform_edt(~isi, return_distances=False, return_indices=True)
    isian = M[ix[0], ix[1]]
    M[~isi] = G(isian, (12, 12, 0))[~isi]
M = M[::-1]                                                   # baris 0 = selatan
# ---- rupa bumi 250 m, disambung ke barat (pesisir Yanbu) daripada DEM dan dicerminkan sedikit di utara dan timur
c = np.load(f'{src}/cop.npz')
n = 3600
Z30 = np.zeros((2 * n, 3 * n), np.float32)
for i, la in enumerate((24, 23)):
    for j, lo in enumerate((37, 38, 39)):
        Z30[i * n:(i + 1) * n, j * n:(j + 1) * n] = c[f'z{la}_{lo}']
t30 = c['t24_37']
Zs = G(Z30, 3.2)
st = 250.0
gx, gy = np.arange(300000, 670001, st), np.arange(Y0, 2850001, st)
cermin = lambda v, a: np.where(v > a, 2 * a - v, v)
X, Y = np.meshgrid(cermin(gx, 600000.0), cermin(gy, 2759000.0))
lo, la = I.transform(X, Y)
r_, s_ = (la - t30[5]) / t30[4] - .5, (lo - t30[2]) / t30[0] - .5
z = nd.map_coordinates(Zs, [r_, s_], order=1, mode='nearest')
mx = nd.map_coordinates(nd.maximum_filter(Z30[::2, ::2], 5), [r_ / 2, s_ / 2], order=1, mode='nearest')
z = z + .45 * (mx - z) * np.clip((mx - z) / 60, 0, 1)            # puncak gunung kekal tajam
laut = nd.map_coordinates(nd.uniform_filter((Z30 <= 0.05).astype(np.float32), 7), [r_, s_], order=1, mode='nearest')
# DEM berhenti di 23 U: di selatannya, laut dikenali daripada warna satelit (gelap dan kebiruan); di barat mozek semuanya laut
u, v = (X - X0) / px - .5, (Y - Y0) / px - .5
biru = (M[..., 2] > M[..., 0] * 1.02) & (M.mean(-1) < .14)
jl = int((2560000 - Y0) / px)                                 # jalur bawah mozek sahaja
bs = np.pad(biru[:jl], ((40, 0), (40, 0)), mode='edge')
bs = nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(bs, iterations=12)), iterations=12)[40:, 40:]
sel = r_ > 2 * n - 1
laut[sel] = np.where(u < 0, 1, nd.map_coordinates(bs.astype(np.float32), [v, u], order=1, mode='nearest'))[sel]
# warna lengkap 250 m (tepi peta): satelit di mana ada, selebihnya warna gurun mengikut ketinggian dan cerun
kecil = np.stack([nd.map_coordinates(G(M[..., k], 1.6), [v, u], order=1, mode='nearest') for k in range(3)], -1)
dalam = (u > 6) & (u < W - 7) & (v > 6) & (v < H - 7) & (Y > 2512000)
gyy, gxx = np.gradient(z, st)
rng = np.random.default_rng(5)
hingar = sum(a_ * cv2.resize(rng.normal(size=(int(len(gy) * .25 / s_) + 2, int(len(gx) * .25 / s_) + 2)).astype(np.float32), (len(gx), len(gy)), interpolation=cv2.INTER_CUBIC) for a_, s_ in ((1, 22), (.7, 8), (.5, 3)))
gurun = np.array([.292, .222, .158]) * (1 + .08 * hingar - .9 * np.clip(np.hypot(gxx, gyy), 0, .35) - .10 * np.clip(z / 1500, 0, 1))[..., None]
gurun = np.where((laut > .5)[..., None], np.array([.012, .040, .070]), gurun)
lb = G(dalam.astype(np.float32), 10)[..., None]
lb = np.clip((lb - .5) * 2, 0, 1)
tepi = kecil * lb + gurun * (1 - lb)
# laut: warna satelit biru gelap
lautM = nd.map_coordinates(laut, np.meshgrid((Y0 + px * (np.arange(H) + .5) - gy[0]) / st, (X0 + px * (np.arange(W) + .5) - gx[0]) / st, indexing='ij'), order=1).astype(np.float32)
biru[:jl] |= bs
air = np.clip(G((lautM > .5).astype(np.float32) * biru, 1.0) * 1.3 - .15, 0, 1)
ke = np.clip((cv2.resize(nd.distance_transform_edt(np.pad(air[::4, ::4], 1, mode='edge') > .5).astype(np.float32)[1:-1, 1:-1] * px * 4, (W, H)) - 5000) / 3000, 0, 1)[..., None]
M = M * (1 - ke) + np.array([.012, .030, .045], np.float32) * ke        # laut dalam: tiada bintik di sempadan mozek
ekst = np.array([X0 - K[0], Y0 - K[1], X1 - K[0], Y1 - K[1]])
Km = np.array(T.transform(39.6112, 24.4672)) - K
mad = np.stack([s[f'mad_B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)[::-1] / 10000
mad = cv2.resize(mad, (800, 800), interpolation=cv2.INTER_AREA)
mm = nd.map_coordinates(M.mean(-1), [[(Km[1] + K[1] - Y0) / px], [(Km[0] + K[0] - X0) / px]], order=1)
su = M[int((Km[1] + K[1] - 8000 - Y0) / px):int((Km[1] + K[1] + 8000 - Y0) / px), int((Km[0] + K[0] - 8000 - X0) / px):int((Km[0] + K[0] + 8000 - X0) / px)]
mad *= np.array([np.median(su[..., k]) / np.median(mad[..., k]) for k in range(3)], np.float32)
# ---- laluan anggaran
TT = [('Madinah', 24.4672, 39.6112), ('Dhul Hulaifah', 24.429, 39.5604), ('al-Furaysh', 24.22, 39.2814), ('al-Sayala', 24.238, 39.1713), ('al-Rawha', 24.073, 39.1626),
      ('al-Munsaraf', 24.0855, 39.0952), ('al-Safra', 24.0028, 38.9238), ('al-Hamra', 23.9421, 38.8753), ('Badar', 23.7885, 38.7885)]
Q = np.array([T.transform(b, a) for _, a, b in TT]) - K
# ikut dasar lembah: laluan kos terendah (cerun) antara persinggahan
g = np.hypot(*np.gradient(G(Z30, 2.0)[::4, ::4], 118.0, 105.0))
kos = 1 + (g / .05) ** 1.5 * 1.6
from skimage.graph import route_through_array  # noqa: E402
def rc(p):
    a, b = I.transform(p[0] + K[0], p[1] + K[1])
    return int(((b - t30[5]) / t30[4] - .5) / 4), int(((a - t30[2]) / t30[0] - .5) / 4)
L = []
for a, b in zip(Q, Q[1:]):
    ra, rb = rc(a), rc(b)
    r0, r1, c0, c1 = min(ra[0], rb[0]) - 60, max(ra[0], rb[0]) + 60, min(ra[1], rb[1]) - 60, max(ra[1], rb[1]) + 60
    ln, _ = route_through_array(kos[r0:r1, c0:c1], (ra[0] - r0, ra[1] - c0), (rb[0] - r0, rb[1] - c0), fully_connected=True, geometric=True)
    ln = np.array(ln, float) + (r0, c0)
    lo_, la_ = (ln[:, 1] * 4 + .5) * t30[0] + t30[2], (ln[:, 0] * 4 + .5) * t30[4] + t30[5]
    q = np.column_stack(T.transform(lo_, la_)) - K
    q[0], q[-1] = a, b
    L.append(q if not L else q[1:])
L = np.vstack(L)
d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))])
m = np.arange(0, d[-1], 250.0)
P = np.column_stack([np.interp(m, d, L[:, k]) for k in (0, 1)])
P = np.column_stack([nd.gaussian_filter1d(P[:, k], 5, mode='nearest') for k in (0, 1)])
P[0], P[-1] = Q[0], Q[-1]
d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
zp = nd.map_coordinates(z, [(P[:, 1] + K[1] - gy[0]) / st, (P[:, 0] + K[0] - gx[0]) / st], order=1)
print('laluan', round(d[-1] / 1000, 1), 'km; garis lurus', round(float(np.hypot(*(Q[-1] - Q[0]))) / 1000, 1), 'km; titik', len(P))
np.savez_compressed(f'{out}/laluan.npz', z=np.where(laut > .5, np.minimum(z, 0), z).astype(np.float32), gx=(gx - K[0]).astype(np.float32), gy=(gy - K[1]).astype(np.float32), rgb=np.clip(M, 0, 1).astype(np.float16), air=air.astype(np.float16), ekst=ekst, mad=mad.astype(np.float16), mad_ekst=np.array([Km[0] - 8000, Km[1] - 8000, Km[0] + 8000, Km[1] + 8000]),
                    tepi=np.clip(tepi, 0, 1).astype(np.float16), pantai=np.array([X0 + px * (np.flatnonzero(biru[2] & (np.arange(W) > 0))[-1] + 1) - K[0], Y0 - K[1]]), tepi_ekst=np.array([gx[0] - st / 2 - K[0], gy[0] - st / 2 - K[1], gx[-1] + st / 2 - K[0], gy[-1] + st / 2 - K[1]]),
                    P=P.astype(np.float32), zp=zp.astype(np.float32), d=d.astype(np.float32), Q=Q, nama=np.array([a for a, _, _ in TT]))
cv2.imwrite(f'{out}/l_tepi.jpg', (np.clip(tepi / .36, 0, 1) ** .5 * 255).astype(np.uint8)[::-2, ::2, ::-1])
b = (np.clip(M[::4, ::4] / .36, 0, 1) ** .5 * 255).astype(np.uint8)[::-1, :, ::-1].copy()
for p in P:
    cv2.circle(b, (int((p[0] - ekst[0]) / px / 4), b.shape[0] - int((p[1] - ekst[1]) / px / 4)), 1, (0, 200, 255), -1)
cv2.imwrite(f'{out}/l_peta.jpg', b)
