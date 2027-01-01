"""Hidupkan avatar: lima mulut yang dilentur ikut bunyi sebenar (bibir.py, mulut.py) + kelipan -> video avatar 1920x1080 dalam studio.

python bina-avatar.py --uji <s1> [<s2> ...] --ke <folder>      bingkai contoh
python bina-avatar.py --bahagian i/n --ke <fail.mp4>            satu bahagian video
"""
import argparse, json, pathlib, subprocess, sys
import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from bibir import garis  # noqa: E402
from mulut import ASAS, X0, X1, Y0, Y1, Mulut  # noqa: E402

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
        gambar = {n: pra(n) for n in ASAS}; self.muka, self.mulut = gambar["tutup"], Mulut(gambar)
        m = np.maximum(elips(408, 438, 78, 62, 0.25), elips(652, 438, 78, 62, 0.25))
        self.mata, self.topeng_mata = pra("kelip"), m
        y, x = np.mgrid[0:1080, 0:1080].astype(np.float32); self.x, self.y = x, y
        s = np.clip((y - 640) / 260, 0, 1); self.kepala = 1 - s * s * (3 - 2 * s)
        r = np.clip(1 - ((x - 530) / 330) ** 2 - ((y - 470) / 430) ** 2, 0, 1)
        self.dalam = np.sqrt(r) * self.kepala  # bonjolan muka untuk ilusi pusing
        self.kening = np.exp(-(((np.abs(x - 530) - 118) / 95) ** 2) - ((y - 352) / 42) ** 2)
        self.latar = cv2.imread(str(AKAR / "public/img/studio.png")).astype(np.float32) if (AKAR / "public/img/studio.png").exists() else np.full((H, W, 3), (60, 32, 14), np.float32)

    def bingkai(self, w, kelip, sudut, pusing, angguk, naik, kening):
        img = self.muka.copy(); t = self.mulut.bina(*w); img[Y0:Y1, X0:X1] += (t - img[Y0:Y1, X0:X1]) * self.mulut.pudar
        if kelip > 0:
            kelopak = 1 if kelip >= 1 else np.clip((388 + 104 * kelip - self.y) / 10 + 0.5, 0, 1)[..., None]
            img = img + (self.mata - img) * (self.topeng_mata * kelopak)  # kelopak turun, bukan pudar
        if not hasattr(self, "grid"):                     # skala + letak di tengah bawah skrin
            self.roi = slice(int(W / 2 - 530 * SKALA - 12), int(W / 2 + 550 * SKALA + 12)); px2, py2 = np.meshgrid(np.arange(W, dtype=np.float32)[self.roi], np.arange(H, dtype=np.float32))
            gx, gy = (px2 - (W / 2 - 530 * SKALA)) / SKALA, (py2 - (H - 1080 * SKALA + 2)) / SKALA; r = lambda a: cv2.remap(a.astype(np.float32), gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            self.grid = gx, gy, r(self.kepala), r(self.dalam), r(self.kening)
        gx, gy, k, d, kn = self.grid; c, s = np.float32(np.cos(sudut)), np.float32(np.sin(sudut)); dx, dy = gx - 530, gy - 860; g = 0.45 * k + d
        mx = gx + ((c - 1) * dx + s * dy) * k - np.float32(pusing) * g
        my = gy + (-s * dx + (c - 1) * dy) * k - np.float32(angguk) * g - np.float32(naik) + kn * np.float32(kening)
        o = cv2.remap(img.astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        out = self.latar.copy(); al = np.clip(o[..., 3:] / 255, 0, 1)
        out[:, self.roi] = out[:, self.roi] * (1 - al) + np.clip(o[..., :3], 0, 255)
        return np.clip(out, 0, 255).astype(np.uint8)


def gerakan(m):
    """Semua parameter setiap bingkai, dikira sekali supaya bahagian bersambung tanpa lompat."""
    F = m["bingkai"]; kuat = np.array(m["kuat"][:F]); t = np.arange(F) / FPS
    w, tekan, gigit, lidah, _ = garis(m); w = list(zip(w, tekan, gigit, lidah))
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
