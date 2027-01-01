"""Mulut avatar yang berubah bentuk, bukan bertukar gambar.

Lima gambar mulut berkongsi titik bibir, dagu dan janggut yang sama. Setiap bingkai: titik sasaran ialah campuran
titik lima gambar itu, setiap gambar dilenturkan (thin-plate spline) ke titik sasaran, barulah dicampur, jadi tiada
bayang berganda. Bahagian atas dan bawah bibir dilentur berasingan. Ruang di antaranya diisi gigi (melekat pada bibir
atas), lidah (melekat pada rahang) dan gelap.
"""
import cv2
import numpy as np

ASAS = ["tutup", "separuh", "e", "o", "a"]
X0, X1, Y0, Y1, G = 296, 764, 536, 908, 9          # kawasan kerja dalam gambar 1080, dan jarak grid kasar
T = (1 - np.cos(np.pi * np.arange(1, 10) / 10)) / 2  # titik lebih rapat berhampiran hujung bibir
u9 = np.linspace(0.1, 0.9, 9)
# hujung kiri, hujung kanan, lalu y pada 10%..90% lebar: tepi atas bibir atas, tepi bawah bibir atas, tepi atas bibir bawah, tepi bawah bibir bawah
UKUR = {
    "tutup": ((433, 604), (619, 603), [610, 606, 602.5, 601, 605, 600, 601, 605, 609], [613.5, 619.5, 623.5, 626.5, 628, 626.5, 623, 617.5, 611.5], [613.5, 619.5, 623.5, 626.5, 628, 626.5, 623, 617.5, 611.5], [627, 643, 653, 659, 661.5, 659, 654, 643, 626]),
    "separuh": ((443, 614.5), (609, 614.5), [612, 606.5, 600.5, 597.5, 601, 597, 600, 606.5, 612], [618.5, 619.5, 620, 620, 621.5, 620, 620, 619.5, 618], [622.5, 627, 630, 632, 633, 632, 629.5, 626, 621.5], [637, 651, 659, 663, 665, 664, 660, 651, 637]),
    "e": ((433, 603), (619, 602), [601, 598.5, 596, 594, 597, 594, 596, 598.5, 601], [604.5, 606, 607.5, 609, 610, 609, 607.5, 606, 604], [618, 627.5, 631.5, 634, 635, 634, 632, 627.5, 617.5], [631, 647, 657, 662, 664, 662, 657, 647, 630]),
    "o": ((483, 628), (569, 627.5), [612, 600, 594, 592.5, 594, 592.5, 594, 600, 612], [628, 628, 627.5, 621, 618.5, 621, 627.5, 628, 628], [628.5, 628.5, 629, 635, 637, 635, 629, 628.5, 628.5], [649, 660, 668, 671, 672, 671.5, 669, 662, 650]),
    "a": ((437, 615), (611, 615), [589, 580, 575, 573.5, 575.5, 573.5, 575, 580, 588], [601.5, 592.5, 588, 586.5, 587, 586.5, 588, 592.5, 601.5], [661, 682, 692.5, 697.5, 699, 697.5, 692, 682, 663], [671, 697, 710, 717, 719, 718, 712, 700, 677]),
}
HUJUNG_A = ((603, 610, 637, 645), (603, 610, 637, 645))  # mulut terbuka luas hampir tegak di hujungnya
# titik luar bibir: (x, y) pada gambar tertutup, lalu anjakan y pada gambar "a" (rahang turun) dan "o"
ATAS = [(x, y) for y in (540, 566) for x in (420, 455, 490, 526, 562, 597, 632)]
SISI = [(300, 600), (340, 606), (385, 606), (667, 606), (712, 606), (760, 600)]
BAWAH = [((526, 682), 36.5, 5), ((500, 690), 35.5, 2), ((552, 690), 35, 2), ((450, 690), 34, 4), ((602, 690), 30, 4), ((450, 720), 25, 0), ((490, 720), 24, 0), ((526, 720), 24, 0), ((562, 720), 23, 0), ((602, 720), 23, 0),
         ((490, 750), 20, 0), ((526, 750), 20, 0), ((562, 750), 20, 0), ((490, 780), 16, 0), ((526, 780), 15, 0), ((562, 780), 14, 0), ((450, 750), 15, 0), ((602, 750), 16, 0), ((452, 780), 6, 0), ((600, 780), 9, 0), ((490, 810), 10, 0), ((526, 810), 10, 0), ((562, 810), 10, 0), ((526, 840), 5, 0), ((490, 840), 4, 0), ((562, 840), 5, 0), ((526, 872), 1.5, 0),
         ((410, 680), 14, 0), ((645, 680), 14, 0), ((380, 655), 5, 0), ((676, 655), 4, 0), ((350, 680), 3, -3), ((360, 692), 4, -3), ((370, 702), 7, -3), ((380, 711), 9, -3), ((390, 719), 12, -2), ((398, 725), 13, -2), ((670, 714), 10, -1), ((680, 705), 8, -1), ((690, 696), 5, -2), ((700, 685), 3, -1), ((715, 666), 0.5, -1), ((402, 752), 1, 0), ((652, 754), 1, 0), ((415, 775), 0, 0), ((640, 775), 0, 0), ((420, 830), 0, 0), ((632, 830), 0, 0)]
TEPI_A = [(x, Y0) for x in range(X0, X1 + 1, 78)] + [(X0, 570), (X1, 570)]
TEPI_B = [(x, Y1) for x in range(X0, X1 + 1, 78)] + [(x, y) for x in (X0, X1) for y in (650, 710, 770, 840)]


def licin(k, n=12):
    """Lengkung Catmull-Rom melalui titik k (m, 2), n sampel setiap ruas."""
    p = np.concatenate([2 * k[:1] - k[1:2], k, 2 * k[-1:] - k[-2:-1]]); t = (np.arange(n) / n)[None, :, None]; a, b, c, d = [p[i:len(p) - 3 + i, None] for i in range(4)]
    return np.concatenate([(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)).reshape(-1, 2), k[-1:]])


def samakan(im, ruj):
    """Samakan warna kulit frekuensi rendah dengan gambar tertutup, supaya pipi tidak berubah warna bila mulut membulat."""
    m = np.ones(im.shape[:2], np.float32); cv2.ellipse(m, (526 - X0 + 40, 640 - Y0 + 40), (112, 92), 0, 0, 360, 0, -1); m *= (im[..., 3] > 250) * (ruj[..., 3] > 250)
    m[715 - Y0 + 40:] = 0; b = lambda a: cv2.GaussianBlur(a, (0, 0), 26); r = b(ruj[..., :3] * m[..., None]) / np.maximum(b(im[..., :3] * m[..., None]), 1e-3)
    kuat = np.clip(b(m) * 4, 0, 1) * np.clip((760 - Y0 + 40 - np.arange(len(m), dtype=np.float32)[:, None]) / 50, 0, 1)
    o = im.copy(); o[..., :3] *= 1 + (np.clip(r, 0.8, 1.25) - 1) * kuat[..., None]; return np.minimum(o, 255)


def sampel(n):
    (lx, ly), (rx, ry), *k = UKUR[n]; x = lx + (rx - lx) * T; out = []
    for j, v in enumerate(k):
        if n == "a": ux, vy = np.r_[0, 0.024, u9, 0.976, 1], np.r_[ly, HUJUNG_A[0][j], v, HUJUNG_A[1][j], ry]
        else: ux, vy = np.r_[0, u9, 1], np.r_[ly, v, ry]
        out.append(np.stack([x, np.interp(T, ux, vy)], 1))
    return np.float64([[lx, ly], [rx, ry]]), out


class Mulut:
    """bina(w, tekan, gigit, lidah) -> tampalan RGBA pradarab kawasan kerja."""

    def __init__(self, gambar):
        """gambar: dict nama asas -> RGBA pradarab 1080x1080 float32"""
        self.img = [gambar[n][Y0 - 40:Y1 + 40, X0 - 40:X1 + 40] for n in ASAS]
        self.img = [self.img[0]] + [samakan(x, self.img[0]) for x in self.img[1:]]
        s = [sampel(n) for n in ASAS]
        self.hujung = np.stack([a for a, _ in s]); self.ua, self.ub, self.la, self.lb = [np.stack([b[j] for _, b in s]) for j in range(4)]
        tetap = lambda p: np.repeat(np.float64(p)[None], 5, 0)
        b = np.repeat(np.float64([p for p, _, _ in BAWAH])[None], 5, 0); b[4, :, 1] += [d for _, d, _ in BAWAH]; b[3, :, 1] += [d for _, _, d in BAWAH]
        self.luar_a, self.luar_b = tetap(ATAS + SISI + TEPI_A), np.concatenate([b, tetap(SISI + TEPI_B)], 1)
        gy, gx = np.mgrid[Y0:Y1 + G:G, X0:X1 + G:G].astype(np.float64); self.bentuk = gy.shape; self.gp = np.stack([gx.ravel(), gy.ravel()], 1)
        self.yy, self.xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        d = np.minimum.reduce([self.xx - X0, X1 - 1 - self.xx, self.yy - Y0, Y1 - 1 - self.yy]); self.pudar = np.clip(d / 14, 0, 1)[..., None]
        self._dalam(gambar["a"])
        # isi rongga mulut setiap gambar dengan warna bibir, supaya gigi atau gelap tidak menitis ke bibir bila dilentur
        for i in range(1, 5):
            im = self.img[i] = self.img[i].copy(); h = [self.hujung[i, :1], self.hujung[i, 1:]]
            qb, ql = [licin(np.concatenate([h[0], c[i], h[1]])) for c in (self.ub, self.la)]; x0, x1 = int(np.ceil(h[0][0, 0])), int(h[1][0, 0])
            asal = im.copy()
            for x in range(x0, x1 + 1):
                c = x - X0 + 40; b, l = [np.interp(x, q[:, 0], q[:, 1]) - Y0 + 40 for q in (qb, ql)]
                if l - b < 1.5: continue
                ib, il = int(np.floor(b - 3.5)), int(np.ceil(l + 3.5)); t = int((b + l) / 2); im[ib + 1:t + 1, c] = asal[ib - 1:ib + 1, c].mean(0); im[t + 1:il, c] = asal[il:il + 2, c].mean(0)
            b, l = [np.interp(np.arange(im.shape[1]), q[:, 0] - X0 + 40, q[:, 1] - Y0 + 40) for q in (qb, ql)]; y = np.arange(im.shape[0])[:, None]
            dalam = ((y > b - 3) & (y < l + 3) & (l - b > 1.5)).astype(np.float32); dalam = cv2.GaussianBlur(dalam, (0, 0), 1.0)[..., None]; self.img[i] = im + (cv2.GaussianBlur(im, (0, 0), 2.2) - im) * dalam

    def _dalam(self, a):
        """Lapisan gigi dan lidah daripada mulut yang terbuka luas."""
        im = a[..., :3]; h, w = im.shape[:2]; i = ASAS.index("a"); xs = np.arange(w)
        kx = np.r_[self.hujung[i, 0, 0], self.ub[i, :, 0], self.hujung[i, 1, 0]]; k = lambda c: np.interp(xs, kx, np.r_[self.hujung[i, 0, 1], c[i, :, 1], self.hujung[i, 1, 1]])
        self.ubA = k(self.ub); laA = k(self.la); y = np.arange(h)[:, None]
        rongga = ((y > self.ubA + 2) & (y < laA - 2) & (xs > kx[0] + 2) & (xs < kx[-1] - 2)).astype(np.uint8)
        lab = cv2.cvtColor(np.clip(im / 255, 0, 1).astype(np.float32), cv2.COLOR_BGR2LAB); gigi = ((lab[..., 0] > 38) & (np.hypot(lab[..., 1], lab[..., 2]) < 24) & (y < 614)).astype(np.uint8) * rongga
        gigi = cv2.morphologyEx(gigi, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); tebal = cv2.dilate(gigi, np.ones((7, 7), np.uint8))
        self.gelap = np.median(im[618:626, 500:550].reshape(-1, 3), 0)
        u8 = np.clip(im, 0, 255).astype(np.uint8); lidah = im.copy(); lidah[(tebal > 0) | (rongga == 0)] = self.gelap
        lidah = np.where((y < 632)[..., None], self.gelap, lidah); m = cv2.GaussianBlur(cv2.erode(rongga, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 3)[..., None]
        self.lidah = cv2.GaussianBlur((lidah * m + self.gelap * (1 - m)).astype(np.float32), (0, 0), 0.7)
        g = im.copy(); al = cv2.GaussianBlur(gigi.astype(np.float32), (0, 0), 0.9)
        for x in range(int(kx[0]), int(kx[-1]) + 1):        # panjangkan gigi ke atas, di belakang bibir
            r = np.where(gigi[:, x])[0]
            if len(r) > 6: t = r[0] + 3; g[t - 40:t, x] = im[t, x]; al[t - 40:t, x] = 1
        self.gigi, self.gigi_a = g.astype(np.float32), al

    def _lentur(self, c, v):
        """Spline yang membawa titik c (sasaran) ke v (5, n, 2), dinilai pada grid."""
        n = len(c); p = (c - 526) / 100; q = (self.gp - 526) / 100
        f = lambda a, b: (lambda d: 0.5 * d * np.log(d + 1e-12))(((a[:, None] - b[None]) ** 2).sum(2))
        A = np.zeros((n + 3, n + 3)); A[:n, :n] = f(p, p) + 2e-4 * np.eye(n); A[:n, n] = A[n, :n] = 1; A[:n, n + 1:] = p; A[n + 1:, :n] = p.T
        r = np.zeros((n + 3, 10)); r[:n] = (v - c[None]).transpose(1, 0, 2).reshape(n, 10)
        z = np.linalg.solve(A, r); return (f(q, p) @ z[:n] + z[n] + q @ z[n + 1:]).reshape(*self.bentuk, 10)

    def bina(self, w, tekan=0.0, gigit=0.0, lidah=0.0):
        w = np.asarray(w, np.float64); w = w / w.sum(); m = lambda a: np.tensordot(w, a, 1)
        hj, ua, ub, la, lb = m(self.hujung), m(self.ua), m(self.ub), m(self.la), m(self.lb); H0 = la[4, 1] - ub[4, 1]
        bentuk = np.sin(np.pi * T); wt = np.maximum(w, 0); wt /= wt.sum()   # pemberat negatif hanya mengubah bentuk
        bulat = np.clip(w[3] * 1.5, 0, 1)
        if bulat > 0:                                     # o, u: lubang bujur, bukan celah runcing
            lebar = hj[1, 0] - hj[0, 0]; s = (ub[:, 0] - hj[:, 0].mean()) / (0.5 * lebar * (0.42 + 0.5 * np.clip(H0 / 55, 0, 1))); el = np.sqrt(np.clip(1 - s * s, 0, 1)); t = (ub[4, 1] + la[4, 1]) / 2
            sisi = (ub[:, 1] + la[:, 1]) / 2 * (1 - el) + t * el
            ub[:, 1] += (sisi - H0 / 2 * el - ub[:, 1]) * bulat; la[:, 1] += (sisi + H0 / 2 * el - la[:, 1]) * bulat
        if tekan > 0:                                     # m, b, p: bibir bertemu dan dirapatkan
            t = (ub[:, 1] + la[:, 1]) / 2; j = tekan * bentuk
            ub[:, 1] += (t - ub[:, 1]) * tekan; la[:, 1] += (t - la[:, 1]) * tekan; ua[:, 1] += 3.0 * j; lb[:, 1] -= 4.5 * j
        if gigit > 0:                                     # f, v: bibir bawah naik ke gigi atas
            s = ub[:, 1] + 6.5 * bentuk; d = (la[:, 1] - s) * gigit; la[:, 1] -= d; lb[:, 1] -= d * 0.55
        la[:, 1] = np.maximum(la[:, 1], ub[:, 1]); H = la[4, 1] - ub[4, 1]
        fa = self._lentur(np.concatenate([hj, ua, ub, m(self.luar_a)]), np.concatenate([self.hujung, self.ua, self.ub, self.luar_a], 1))
        fb = self._lentur(np.concatenate([hj, la, lb, m(self.luar_b)]), np.concatenate([self.hujung, self.la, self.lb, self.luar_b], 1))
        # sempadan atas/bawah: garis tengah bibir, disambung mendatar di luar hujung bibir
        xs = self.xx[0]; k = lambda c: (lambda q: np.interp(xs, q[:, 0], q[:, 1]).astype(np.float32))(licin(np.concatenate([hj[:1], c, hj[1:]])))
        yb, yl = k(ub), k(la); tengah = (yb + yl) / 2; luar = np.maximum(np.maximum(hj[0, 0] + 4 - xs, xs - hj[1, 0] + 4), 0).astype(np.float32)
        bw = np.clip((self.yy - tengah) / (1 + np.minimum(luar, 12) * 1.2) + 0.5, 0, 1)
        out = 0; h, l = self.yy.shape; M = np.float32([[1 / G, 0, 0], [0, 1 / G, 0]]); saiz = lambda a: cv2.warpAffine(a.astype(np.float32), M, (l, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        for i in range(5):
            if wt[i] < 0.004: continue
            da, db = saiz(fa[..., 2 * i:2 * i + 2]), saiz(fb[..., 2 * i:2 * i + 2]); d = da + (db - da) * bw[..., None]
            # bahagian atas tidak boleh mengambil piksel dari dalam mulut, begitu juga bawah
            sx, sy = self.xx + d[..., 0] - X0 + 40, self.yy + d[..., 1] - Y0 + 40
            out = out + np.float32(wt[i]) * cv2.remap(self.img[i], sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if H > 0.8:                                       # rongga mulut, dalam petak kecil sekitar bibir sahaja
            f32 = np.float32; a, b = max(0, int(hj[0, 0]) - X0 - 2), min(l, int(hj[1, 0]) - X0 + 4); c, e = max(0, int(ub[:, 1].min()) - Y0 - 6), min(h, int(la[:, 1].max()) - Y0 + 8)
            yy, xx, yb, yl, xs = self.yy[c:e, a:b], self.xx[c:e, a:b], yb[a:b], yl[a:b], xs[a:b]; ser = lambda y: np.sqrt(1 + np.gradient(y) ** 2)
            ah = np.clip((yy - yb) / ser(yb) + f32(0.2), 0, 1) * np.clip((yl - yy) / ser(yl) + f32(0.2), 0, 1) * (xs > hj[0, 0]) * (xs < hj[1, 0]) * f32(np.clip((H - 0.8) / 2, 0, 1))
            lebar = hj[1, 0] - hj[0, 0]; cx = f32(hj[:, 0].mean()); xA = 524 + (xx - cx) * f32(min(1.0, 172 / lebar)); bl = np.clip(w[3] * 1.4, 0, 1)
            ubx = np.interp(xA[0], np.arange(len(self.ubA)), self.ubA); of = ((ub[4, 1] - 587) + 0.95 * ((yb - ub[4, 1]) - (ubx - 587)) - 20 * bl).astype(f32)   # bibir bulat menutup gigi
            dlm = cv2.remap(self.lidah, xA, yy - f32((la[4, 1] - 699) + (62 - 0.554 * min(H, 112)) * (1 - 0.75 * lidah) + 5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            gelap = self.gelap.astype(f32); dlm = gelap + (dlm - gelap) * f32(0.5 + 0.5 * np.clip(H / 90, 0, 1))
            gy = yy - of; g = cv2.remap(self.gigi, xA, gy, cv2.INTER_LINEAR); ga = cv2.remap(self.gigi_a, xA, gy, cv2.INTER_LINEAR)
            pinggir = np.clip(1.15 - ((xx - cx) / f32(lebar * 0.5)) ** 4, 0.25, 1); bayang = (1 - f32(0.42) * np.exp(-np.maximum(yy - yb, 0) / f32(4.5))) * pinggir
            jx = np.abs(xx - cx); g = g * (1 - f32(0.62) * np.clip((jx - 30) / 46, 0, 1) ** f32(1.3))[..., None]
            ga = (ga * np.clip((79 - jx) / 24, 0, 1) * f32(1 - np.clip(bl * 2 - 1, 0, 1)))[..., None]; dlm = (dlm * (1 - ga) + g * ga) * bayang[..., None]; ah = ah[..., None].astype(f32)
            out[c:e, a:b] = out[c:e, a:b] * (1 - ah) + np.dstack([dlm, np.full(yy.shape, 255, f32)]) * ah
        return out.astype(np.float32)
