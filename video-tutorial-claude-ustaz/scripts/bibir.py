"""Garis masa bibir: bunyi sebenar dalam narasi/*.bunyi.json -> bentuk mulut bagi setiap bingkai.

Setiap bunyi ada bentuk sasaran. Konsonan meminjam bentuk vokal jirannya (koartikulasi), vokal membuka ikut kelantangan,
m/b/p mesti tertutup penuh, f/v menyentuh gigi, dan bibir bergerak sedikit lebih awal daripada suara seperti orang sebenar.
"""
import json, pathlib, subprocess
import numpy as np

AKAR = pathlib.Path(__file__).resolve().parent.parent
R, AWAL = 240, 0.025   # sampel sesaat; bibir mendahului suara (saat)
#            separuh  e     o     a    tekan gigit lidah | pinjam bulat, pinjam rahang
VOKAL = {"a": (.15, .12, 0, .58, 0, 0, 0), "a-": (.32, .10, 0, .38, 0, 0, 0), "ə": (.50, 0, 0, .22, 0, 0, 0), "e": (0, .55, 0, .28, 0, 0, 0), "i": (0, .80, 0, .05, 0, 0, 0), "o": (0, 0, .68, .36, 0, 0, 0), "u": (0, 0, .92, .11, 0, 0, 0)}
KONS = {"mbp": ((.15, 0, 0, .02, 1, 0, 0), .75, .20), "fv": ((.55, .05, 0, .06, 0, 1, 0), .45, .10), "tdn": ((.35, .40, 0, .04, 0, 0, .8), .50, .25), "l": ((.35, .30, 0, .10, 0, 0, 1), .50, .35), "sz": ((.15, .62, 0, .01, 0, 0, .2), .45, .10),
        "r": ((.48, .12, .10, .09, 0, 0, .6), .60, .35), "kgh": ((.50, .08, 0, .08, 0, 0, 0), .90, .55), "w": ((0, 0, .90, .04, 0, 0, 0), .9, .1), "y": ((.05, .62, 0, .05, 0, 0, .3), .30, .25), "cj": ((.20, .32, .36, .03, 0, 0, .4), .80, .15)}
KELAS = {**{c: k for k in KONS for c in k}, "ng": "kgh", "ngg": "kgh", "kh": "kgh", "q": "kgh", "x": "kgh", "ny": "cj", "sy": "cj"}


def jenis(u, ipa):
    if u == "a": return "a-" if ipa in "əɐʌ" else "a"
    if u == "e": return "ə" if ipa in "əɜᵻɐ" else "e"
    return u if u in "iou" else None


def suara():
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(AKAR / "public/audio/suara.wav"), "-f", "f32le", "-ac", "1", "-ar", "12000", "-af", "highpass=f=250", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32); n = 12000 // R; L = len(x) // n; e = np.sqrt((np.lib.stride_tricks.sliding_window_view(np.pad(x, n), 3 * n)[::n][:L] ** 2).mean(1)); return e / np.percentile(e[e > 0.01], 90)


def garis(m):
    """(F, 5) pemberat asas + tekan, gigit, lidah bagi setiap bingkai."""
    F, fps = m["bingkai"], m["fps"]; e = suara(); N = int(F / fps * R) + 1; e = np.pad(e, (0, max(0, N - len(e))))
    B = []
    for b in m["babak"]: B += [[u, ipa, b["a"] + t] for u, ipa, t, _ in json.load(open(AKAR / "narasi" / f"{b['id']}.bunyi.json"))]
    n = len(B); ts = np.array([b[2] for b in B])
    for i, (u, _, t) in enumerate(B):                     # m/b/p: saat bibir rapat = lembah tenaga
        if u in ("m", "b", "p"):
            a, z = max(t - 0.045, ts[i - 1] + 0.01 if i else 0), min(t + 0.03, ts[i + 1] - 0.01 if i + 1 < n else t + 0.03); k = slice(int(a * R), int(z * R) + 1)
            if u != "m" and k.stop - k.start > 3: ts[i] = (k.start + int(np.argmin(e[k]))) / R
    jeda = 0.26; S = np.zeros((n, 7)); J = [jenis(b[0], b[1]) for b in B]
    frasa = np.cumsum(np.r_[0, np.diff(ts) > jeda])
    for i in range(n):
        if J[i]:
            v = np.array(VOKAL[J[i]], float); k = slice(max(0, int((ts[i] - 0.03) * R)), int((ts[i] + 0.05) * R)); kuat = np.clip(e[k].max(), 0.2, 1.3)
            kiri = ts[i] - ts[i - 1] if i and frasa[i - 1] == frasa[i] else 0.15; kanan = ts[i + 1] - ts[i] if i + 1 < n and frasa[i + 1] == frasa[i] else 0.15
            v[3] *= np.clip(0.62 + 0.45 * kuat, 0.62, 1.15) * np.clip(0.72 + (kiri + kanan - 0.08) * 2.2, 0.72, 1.08); S[i] = v
    for i in range(n):
        if J[i]: continue
        v, pb, pr = KONS[KELAS[B[i][0]]]; v = np.array(v, float)
        jk = next((j for j in range(i - 1, max(-1, i - 4), -1) if J[j] and frasa[j] == frasa[i]), None); jn = next((j for j in range(i + 1, min(n, i + 4)) if J[j] and frasa[j] == frasa[i]), None)
        dekat = lambda j, had: float(np.exp(-max(0, abs(ts[j] - ts[i]) - 0.05) / had))          # jiran yang jauh kurang berpengaruh
        bl = max(0.7 * S[jk][2] * dekat(jk, 0.05) if jk is not None else 0, S[jn][2] * dekat(jn, 0.07) if jn is not None else 0); rh = np.mean([S[j][3] for j in (jk, jn) if j is not None] or [0])
        o = max(v[2], pb * bl); v[3] += pr * rh; v[:2] *= 1 - min(1, o * 1.05); v[2] = o; S[i] = v
    # kunci masa: sampai ke bentuk, tahan, lepas
    kt, kv = [0.0], [np.zeros(7)]; rehat = np.zeros(7); nafas = np.array([.45, 0, 0, .04, 0, 0, 0])
    def kunci(t, v):
        if t <= kt[-1] + 1e-3: t = kt[-1] + 1e-3
        kt.append(t); kv.append(v)
    for i in range(1, n):                                 # bibir perlu masa untuk membuka selepas m/b/p
        if J[i] and B[i - 1][0] in ("m", "b", "p") and frasa[i] == frasa[i - 1]:
            had = ts[i + 1] - 0.035 if i + 1 < n else ts[i] + 0.05; ts[i] = max(ts[i], min(ts[i - 1] + 0.07, had))
    for i in range(n):
        mula = i == 0 or frasa[i - 1] != frasa[i]; akhir = i + 1 == n or frasa[i + 1] != frasa[i]; t = ts[i]
        ka = 0.06 if mula else t - ts[i - 1]; kb = 0.06 if akhir else ts[i + 1] - t; h = 0.27 if J[i] else 0.16
        if mula:
            senyap = t - kt[-1]
            if senyap > 0.35: kunci(t - 0.30, rehat); kunci(t - 0.13, S[i] if S[i][4] else nafas)
        kunci(t - min(0.07, h * ka), S[i])
        if akhir:                                         # tahan sehingga suara benar-benar hilang
            hujung = int(t * R); had = int(min((ts[i + 1] if i + 1 < n else N / R) - 0.12, t + 0.7) * R)
            while hujung < had and e[hujung:hujung + 6].max() > 0.09: hujung += 1
            kunci(max(t + 0.02, hujung / R - 0.05), S[i] * (np.array([1, 1, 1, .72, 1, 1, 1]) if J[i] else 1))
            jarak = (ts[i + 1] if i + 1 < n else N / R) - hujung / R; kunci(max(t, hujung / R) + 0.13, rehat if jarak > 0.42 else nafas * 0.6)
        else: kunci(t + min(0.07, h * kb), S[i])
    kunci(N / R + 1, rehat); kt, kv = np.array(kt), np.array(kv); tt = np.arange(N) / R
    i = np.clip(np.searchsorted(kt, tt, "right") - 1, 0, len(kt) - 2); u = np.clip((tt - kt[i]) / (kt[i + 1] - kt[i]), 0, 1); u = (u * u * (3 - 2 * u))[:, None]; C = kv[i] * (1 - u) + kv[i + 1] * u
    g = np.exp(-0.5 * (np.arange(-12, 13) / (0.017 * R)) ** 2); g /= g.sum(); C = np.stack([np.convolve(np.pad(c, 12, "edge"), g, "valid") for c in C.T], 1)
    tf = np.arange(F) / fps + AWAL + 0.5 / fps; out = np.stack([np.interp(tf, tt, c) for c in C.T], 1)
    for i, (u, *_) in enumerate(B):                       # penutupan sesingkat satu bingkai tidak boleh terlepas
        k = KELAS.get(u)
        if k in ("mbp", "fv"):
            f = int(np.argmin(np.abs(tf - ts[i])))
            q = 4 if k == "mbp" else 5
            for j in range(max(0, f - 1), min(F, f + 2)): out[j, q] = max(out[j, q], 1 if j == f else 0.42 * np.clip(1.6 - abs(tf[j] - ts[i]) * fps, 0, 1))
    w = np.concatenate([1 - out[:, :4].sum(1, keepdims=True), out[:, :4]], 1); w[:, 0] = np.maximum(w[:, 0], -0.08); w /= w.sum(1, keepdims=True)
    return w, np.clip(out[:, 4], 0, 1), np.clip(out[:, 5], 0, 1), np.clip(out[:, 6], 0, 1), [(b[0], b[1], float(t)) for b, t in zip(B, ts)]


if __name__ == "__main__":
    m = json.load(open(AKAR / "src/data/masa.json")); w, te, gi, li, B = garis(m); print(len(B), "bunyi,", len(w), "bingkai; rahang purata", round(float(w[:, 4].mean()), 3), "paling luas", round(float(w[:, 4].max()), 2), "; bingkai tertutup", int((te > .95).sum()))
