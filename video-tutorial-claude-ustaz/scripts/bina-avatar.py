"""Hidupkan avatar: enam ekspresi + data mulut -> video avatar 1920x1080 dalam studio.

python bina-avatar.py --uji <s1> [<s2> ...] --ke <folder>      bingkai contoh
python bina-avatar.py --bahagian i/n --ke <fail.mp4>            satu bahagian video
"""
import argparse, json, pathlib, subprocess
import cv2
import numpy as np

AKAR = pathlib.Path(__file__).resolve().parent.parent
W, H, FPS, SKALA = 1920, 1080, 30, 0.93
cv2.setNumThreads(1)
baca = lambda n: cv2.imread(str(AKAR / "avatar" / f"{n}.png")).astype(np.float32)


def elips(cx, cy, rx, ry, lembut):
    y, x = np.mgrid[0:1080, 0:1080].astype(np.float32)
    d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    return np.clip((1 - d) / lembut + 1, 0, 1)[..., None]


def alfa(img):
    """Latar kelabu rata -> lutsinar, hanya kawasan yang bersambung dengan tepi atas/sisi."""
    bg = np.median(np.concatenate([img[:200, :90].reshape(-1, 3), img[:200, -90:].reshape(-1, 3)]), 0)
    d = np.sqrt(((img - bg) ** 2).sum(2))
    calon = (cv2.GaussianBlur(d, (0, 0), 0.8) < 30).astype(np.uint8)
    _, lab = cv2.connectedComponents(calon, connectivity=4)
    tepi = set(lab[0]) | set(lab[:700, 0]) | set(lab[:700, -1])
    latar = np.isin(lab, [t for t in tepi if t]) & (calon > 0)
    latar = cv2.morphologyEx(latar.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = 1 - latar.astype(np.float32); a[:, :8] = 0; a[:, -8:] = 0
    a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 1.0)[..., None]
    bersih = np.where(a > 0.05, (img - bg * (1 - a)) / np.maximum(a, 0.05), img)
    return a, np.clip(bersih, 0, 255)


class Avatar:
    def __init__(self):
        def pra(n):  # RGBA pradarab, supaya rahang yang turun tidak membawa latar kelabu
            a, c = alfa(baca(n)); return np.dstack([c * a, a * 255]).astype(np.float32)
        t = pra("tutup")
        mulut = elips(540, 640, 150, 92, 0.34)
        rahang = np.maximum(elips(540, 690, 205, 205, 0.22), mulut)
        B = {"-": t}
        for k, n, m in [("M", "separuh", mulut), ("E", "e", mulut), ("O", "o", np.maximum(mulut, elips(540, 620, 215, 130, 0.3)) ), ("A", "a", rahang)]:
            B[k] = t * (1 - m) + pra(n) * m
        # "S": bukaan sederhana. Mulut A dimampatkan menegak dari bibir atas, janggut dibawa naik tanpa diregang.
        y, x = np.mgrid[0:1080, 0:1080].astype(np.float32)
        u = np.interp(np.arange(1080), [0, 590, 668, 800, 905, 1079], [0, 0, 40, 34, 0, 0]).astype(np.float32)[:, None]
        pinggir = np.clip(1.6 - np.abs(x - 540) / 170, 0, 1)
        B["S"] = t * (1 - rahang) + cv2.remap(pra("a"), x, (y + u * pinggir).astype(np.float32), cv2.INTER_CUBIC) * rahang
        self.sus = np.stack([B[k] for k in "-MEOSA"])
        m = np.maximum(elips(408, 438, 78, 62, 0.25), elips(652, 438, 78, 62, 0.25))
        self.mata, self.topeng_mata = pra("kelip"), m
        y, x = np.mgrid[0:1080, 0:1080].astype(np.float32); self.x, self.y = x, y
        s = np.clip((y - 640) / 260, 0, 1); self.kepala = 1 - s * s * (3 - 2 * s)
        r = np.clip(1 - ((x - 530) / 330) ** 2 - ((y - 470) / 430) ** 2, 0, 1)
        self.dalam = np.sqrt(r) * self.kepala  # bonjolan muka untuk ilusi pusing
        self.kening = np.exp(-(((np.abs(x - 530) - 118) / 95) ** 2) - ((y - 352) / 42) ** 2)
        self.latar = cv2.imread(str(AKAR / "public/img/studio.png")).astype(np.float32) if (AKAR / "public/img/studio.png").exists() else np.full((H, W, 3), (60, 32, 14), np.float32)

    def bingkai(self, w, kelip, sudut, pusing, angguk, naik, kening):
        img = np.tensordot(w.astype(np.float32), self.sus, 1)
        if kelip > 0:
            kelopak = 1 if kelip >= 1 else np.clip((388 + 104 * kelip - self.y) / 10 + 0.5, 0, 1)[..., None]
            img = img + (self.mata - img) * (self.topeng_mata * kelopak)  # kelopak turun, bukan pudar
        k, d = self.kepala, self.dalam
        c, s = np.cos(sudut), np.sin(sudut); px, py = 530, 860
        dx, dy = self.x - px, self.y - py
        rx, ry = c * dx + s * dy + px, -s * dx + c * dy + py
        sx = self.x + (rx - self.x) * k - pusing * (0.45 * k + d)
        sy = self.y + (ry - self.y) * k - angguk * (0.45 * k + d) - naik + self.kening * kening
        # skala + letak di tengah bawah skrin
        M = np.float32([[1 / SKALA, 0, -(W / 2 - 530 * SKALA) / SKALA], [0, 1 / SKALA, -(H - 1080 * SKALA + 2) / SKALA]])
        px2, py2 = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        if not hasattr(self, "grid"):
            self.grid = (M[0, 0] * px2 + M[0, 2], M[1, 1] * py2 + M[1, 2]); self.roi = slice(int(W / 2 - 530 * SKALA - 12), int(W / 2 + 550 * SKALA + 12))
        gx, gy = self.grid[0][:, self.roi], self.grid[1][:, self.roi]
        mx = cv2.remap(sx.astype(np.float32), gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        my = cv2.remap(sy.astype(np.float32), gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        o = cv2.remap(img.astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        out = self.latar.copy(); al = np.clip(o[..., 3:] / 255, 0, 1)
        out[:, self.roi] = out[:, self.roi] * (1 - al) + np.clip(o[..., :3], 0, 255)
        return np.clip(out, 0, 255).astype(np.uint8)


def gerakan(m):
    """Semua parameter setiap bingkai, dikira sekali supaya bahagian bersambung tanpa lompat."""
    F = m["bingkai"]; kuat = np.array(m["kuat"][:F]); t = np.arange(F) / FPS
    satu = np.zeros((F, 6), np.float32); peta = {c: i for i, c in enumerate("-MEOSA")}
    for f, c in enumerate(m["mulut"]):
        if c == "A": c = "M" if kuat[f] < 0.35 else "S" if kuat[f] < 0.92 else "A"  # bukaan ikut kelantangan
        satu[f, peta[c]] = 1
    for f in range(1, F - 1):                        # buang kelipan satu bingkai (bukan bibir tertutup)
        i = satu[f].argmax()
        if i not in (0,) and satu[f - 1].argmax() == satu[f + 1].argmax() != i: satu[f] = satu[f - 1]
    p = np.pad(satu, ((1, 1), (0, 0)), "edge"); w = 0.2 * p[:-2] + 0.6 * p[1:-1] + 0.2 * p[2:]
    licin = lambda x, s: cv2.GaussianBlur(x.astype(np.float32).reshape(-1, 1), (1, int(s * 6) | 1), s).ravel()
    r = np.random.default_rng(7); bunyi = lambda s, a: (lambda n: a * n / n.std())(licin(r.standard_normal(F), s))
    cakap = licin(np.clip(kuat, 0, 1), 9)
    sudut = np.deg2rad(bunyi(26, 0.85) + 0.5 * np.sin(t * 0.9)) ; pusing = bunyi(34, 8.0) + bunyi(11, 1.6) * cakap
    angguk = bunyi(30, 3.0) + licin(kuat, 2.6) * 6.5 - 2.5; naik = 2.2 * np.sin(2 * np.pi * t / 3.9)
    kening = np.zeros(F)
    for b in m["babak"]:
        for x in b["baris"]:
            a = int(x["a"] * FPS); n = np.arange(F) - a
            kening += 7 * np.clip((n + 4) / 6, 0, 1) * np.clip((26 - n) / 14, 0, 1)
    kelip = np.zeros(F); f = 40
    while f < F - 8:
        for j, v in enumerate([0.55, 1, 1, 0.5]): kelip[f + j] = v
        if r.random() < 0.14: [kelip.__setitem__(f + 7 + j, v) for j, v in enumerate([0.6, 1, 0.5]) if f + 7 + j < F]
        f += int(r.uniform(68, 150))
    return w, kelip, sudut, pusing, angguk, naik, licin(kening, 1.5)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--uji", nargs="*", type=float); a.add_argument("--bahagian"); a.add_argument("--dari", type=int); a.add_argument("--hingga", type=int); a.add_argument("--ke", required=True); z = a.parse_args()
    m = json.load(open(AKAR / "src/data/masa.json")); g = gerakan(m); av = Avatar(); b = lambda f: av.bingkai(*[x[f] for x in g])
    if z.uji:
        for s in z.uji: cv2.imwrite(f"{z.ke}/av_{s:07.2f}.png", b(int(s * FPS)))
        return
    F = m["bingkai"]
    if z.bahagian: i, n = map(int, z.bahagian.split("/")); f0, f1 = F * i // n, F * (i + 1) // n
    else: f0, f1 = z.dari, z.hingga
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-g", "15", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", z.ke], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(b(f).tobytes())
    p.stdin.close(); assert p.wait() == 0


if __name__ == "__main__": main()
