"""Muzik latar asli + kesan bunyi, direndahkan semasa suara bercakap, dicampur dengan suara.
Hasil: public/audio/campuran.wav (48 kHz stereo, sekitar -14.5 LUFS, puncak -1.5 dBTP)"""
import json, pathlib, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

A = pathlib.Path(__file__).resolve().parent.parent
SR = 48000
r = np.random.default_rng(3)
m = json.load(open(A / "src/data/masa.json"))
N = int(m["bingkai"] / m["fps"] * SR)
baca = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32)
lp = lambda x, f, o=2: sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
hp = lambda x, f, o=2: sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
mus = np.zeros((N + SR * 8, 2), np.float32)


def letak(t, x, g, pan=0.0):
    i = int(t * SR)
    if 0 <= i < N:
        mus[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4)
        mus[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4)


def pad(n, d):
    t = np.arange(int(d * SR)) / SR; f = hz(n)
    x = sum(np.sin(2 * np.pi * f * k * (1 + dt) * t + p) / k ** 1.7 for k in (1, 2, 3) for dt, p in ((-.0016, 0), (.0017, 1.3)))
    return x * np.minimum(1, t / 1.4) * np.minimum(1, (d - t) / 1.6)


def petik(n, d=1.9):
    """Tali dipetik (Karplus-Strong, satu kitaran setiap langkah)."""
    P = int(SR / hz(n)); s = lp(r.uniform(-1, 1, P), 3800); out = []
    for _ in range(int(d * SR) // P):
        out.append(s); s = 0.5 * (s + np.roll(s, 1)) * 0.992
    y = np.concatenate(out); return y * np.exp(-np.arange(len(y)) / SR * 1.5)


B = 60 / 84; BAR = 4 * B
AK = [(50, 57, 62, 65), (46, 58, 62, 65), (53, 57, 60, 65), (48, 55, 60, 64)]
LAGU = [0, 2, 3, 1, 2, 3, 2, 1]
simpan = {}
P = lambda n: simpan.setdefault(n, petik(n))
PD = {c: [pad(n, 2 * BAR + 1.5) for n in c] for c in AK}
q = np.arange(int(.35 * SR)) / SR; ketuk = np.sin(2 * np.pi * (58 * q + 34 * (1 - np.exp(-q * 32)) / 32)) * np.exp(-q * 11)
k = 0; t = 0.0
while t < N / SR:
    c = AK[(k // 2) % 4]
    if k % 2 == 0:
        for j, x in enumerate(PD[c]): letak(t, x, .05 if j else .075, (-.5, .1, .5, -.2)[j])
    for j, s in enumerate(LAGU):
        if r.random() < (.9 if j % 2 == 0 else .62): letak(t + j * B / 2 + r.uniform(0, .012), P(c[s] + (12 if s else 24)), .17 * r.uniform(.75, 1), r.uniform(-.45, .45))
    if k % 4 == 3:
        for i, n in enumerate((77, 76, 74)): letak(t + BAR - B + i * B / 3, P(n), .12, .3)
    if k > 3: letak(t, ketuk, .22); letak(t + 2.5 * B, ketuk, .13)
    t += BAR; k += 1
e = np.arange(int(1.8 * SR)) / SR; ir = np.stack([lp(r.standard_normal(len(e)) * np.exp(-e * 3.6), 4200) for _ in "LR"], 1); ir /= np.sqrt((ir ** 2).sum(0))
mus = mus + .32 * np.stack([fftconvolve(mus[:, c], ir[:, c])[:len(mus)] for c in (0, 1)], 1)
mus = np.stack([hp(lp(mus[:, c], 7500), 45) for c in (0, 1)], 1)[:N]; mus /= np.sqrt((mus ** 2).mean())

suara = baca(A / "public/audio/suara.wav")[:N]; suara = np.pad(suara, (0, N - len(suara)))
sampul = lp(np.abs(suara), 3.0, 1); ada = np.clip(sampul / np.percentile(sampul[sampul > 1e-3], 50), 0, 1)
tt = np.arange(N) / SR; g = 10 ** ((-25 - 7.5 * ada) / 20) * np.clip(tt / 1.2, 0, 1) * np.clip((N / SR - .15 - tt) / 2.2, 0, 1)
mus = mus * g[:, None]
fx = np.zeros((N, 2), np.float32)


def kesan(t, x, v):
    i = int(t * SR); n = min(len(x), N - i)
    if i >= 0 and n > 0: fx[i:i + n] += x[:n, None] * v


q = np.arange(int(.75 * SR)) / SR; desir = lp(hp(r.standard_normal(len(q)), 500), 2600) * np.sin(np.pi * q / .75) ** 2.2
q = np.arange(int(.3 * SR)) / SR; titis = (np.sin(2 * np.pi * 1175 * q) + .4 * np.sin(2 * np.pi * 1760 * q)) * np.exp(-q * 20) * np.minimum(1, q / .003)
for b in m["babak"][1:]: kesan(b["a"] - .5, desir, .07)
for b in m["babak"]:
    for x in b["baris"]: kesan(x["a"] - .02, titis, .018)

o = A / "public/audio/campuran.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=9", "-ar", str(SR), "-c:a", "pcm_s16le", str(o)], input=(suara[:, None] * .98 + mus + fx).astype(np.float32).tobytes(), check=True)
s = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(o), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("\n".join(l.strip() for l in s.splitlines()[-14:] if "I:" in l or "Peak:" in l))
d = lambda z: round(20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9), 1)
print("suara", d(suara[ada > .9]), "| muzik bawah suara", d(mus[ada > .9]), "| muzik semasa jeda", d(mus[ada < .05]))
