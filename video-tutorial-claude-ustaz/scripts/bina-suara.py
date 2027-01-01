"""Bina suara penuh, garis masa dan data mulut daripada skrip/skrip.json.

Hasil: public/audio/suara.wav dan src/data/masa.json
Mulut: A (a), E (e, i), O (o, u), M (separuh), - (tutup). Ejaan BM hampir fonetik,
jadi huruf setiap perkataan diagih sepanjang masa perkataan itu.
"""
import asyncio, json, pathlib, subprocess, sys
import numpy as np

AKAR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "scripts"))
from suara import jana  # noqa: E402

KERJA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else AKAR / "out" / "kerja-suara"
SR, FPS = 48000, 30
JEDA_BARIS, JEDA_BABAK, MULA, AKHIR = 0.30, 1.0, 0.7, 2.6
HAD_KAPSYEN = 46
# Jarak tetap (saat) dari mula baris ini ke mula baris seterusnya, supaya baris lain tidak berganjak bila suaranya dijana semula.
JARAK_TETAP = {"Untuk tahap usaha": 7.350}


def pcm(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


async def semua(baris):
    had = asyncio.Semaphore(4)

    async def satu(i, t):
        mp3, js = KERJA / f"{i:02d}.mp3", KERJA / f"{i:02d}.json"
        tanda = KERJA / f"{i:02d}.txt"
        if mp3.exists() and js.exists() and tanda.exists() and tanda.read_text() == t:
            return
        async with had:
            await jana(t, mp3, js)
            tanda.write_text(t)

    await asyncio.gather(*(satu(i, t) for i, t in enumerate(baris)))


def pecah(kata):
    """Pecah baris kepada kapsyen pendek, utamakan tanda baca."""
    kump, kini = [], []
    for i, w in enumerate(kata):
        kini.append(i)
        teks = " ".join(kata[j] for j in kini)
        baki = " ".join(kata[i + 1:])
        if not baki:
            break
        if (w[-1] in ".,:?!" and len(teks) >= 20) or w[-1] in ".?!" or len(teks) + 1 + len(kata[i + 1]) > HAD_KAPSYEN:
            kump.append(kini); kini = []
    kump.append(kini)
    pj = lambda k: len(" ".join(kata[j] for j in k))
    for i in range(1, len(kump)):  # elak kapsyen yatim seperti "kerja anda."
        while pj(kump[i]) < 17 and len(kump[i - 1]) > 2 and kata[kump[i - 1][-1]][-1] not in ".?!:" and pj(kump[i - 1]) - len(kata[kump[i - 1][-1]]) > 12:
            kump[i].insert(0, kump[i - 1].pop())
    return [k for k in kump if k]


def bentuk(huruf):
    if huruf in "a": return "A"
    if huruf in "eéi": return "E"
    if huruf in "ouw": return "O"
    if huruf in "mbpfv": return "-"
    return "M"


def main():
    KERJA.mkdir(parents=True, exist_ok=True)
    skrip = json.load(open(AKAR / "skrip/skrip.json"))
    semua_baris = [b for s in skrip for b in s["baris"]]
    asyncio.run(semua(semua_baris))
    t, i, potongan, babak, kapsyen, katas = MULA, 0, [], [], [], []
    for s in skrip:
        b0, bar = t, []
        for teks in s["baris"]:
            a = pcm(KERJA / f"{i:02d}.mp3"); w = json.load(open(KERJA / f"{i:02d}.json"))
            asal = teks.split()
            if len(asal) != len(w):
                sys.exit(f"Bilangan perkataan tidak sama, baris {i}: {len(asal)} lawan {len(w)}: {[x['w'] for x in w]}")
            awal = max(0.0, w[0]["t"] - 0.04); hujung = min(len(a) / SR, w[-1]["t"] + w[-1]["d"] + 0.16)
            seg = a[int(awal * SR):int(hujung * SR)].copy()
            n = int(0.008 * SR); seg[:n] *= np.linspace(0, 1, n); m = int(0.05 * SR); seg[-m:] *= np.linspace(1, 0, m)
            potongan.append((t, seg))
            kw = [{"w": o, "s": x["w"], "a": round(t + x["t"] - awal, 3), "b": round(t + x["t"] - awal + x["d"], 3)} for o, x in zip(asal, w)]
            katas += kw
            kel = pecah(asal)
            for k in kel:
                kapsyen.append({"t": " ".join(asal[j] for j in k), "a": kw[k[0]]["a"], "b": kw[k[-1]]["b"]})
            bar.append({"a": round(t, 3), "b": round(t + len(seg) / SR, 3), "kata": [[x["w"], x["a"]] for x in kw]})
            tetap = next((v for k, v in JARAK_TETAP.items() if teks.startswith(k)), None)
            if tetap is not None and tetap < len(seg) / SR + 0.1:
                sys.exit(f"Baris {i} lebih panjang daripada jarak tetap: {len(seg) / SR:.2f} s")
            t += tetap if tetap is not None else len(seg) / SR + JEDA_BARIS; i += 1
        t += JEDA_BABAK - JEDA_BARIS
        babak.append({"id": s["id"], "tajuk": s["tajuk"], "a": round(b0, 3), "baris": bar})
    tamat = t - JEDA_BABAK + AKHIR
    F = int(np.ceil(tamat * FPS)); x = np.zeros(int(F / FPS * SR), np.float32)
    for a, seg in potongan:
        p = int(a * SR); x[p:p + len(seg)] += seg
    for k, b in enumerate(babak):
        b["b"] = babak[k + 1]["a"] - 0.35 if k + 1 < len(babak) else F / FPS
    for k in range(len(kapsyen)):  # tahan kapsyen sehingga seterusnya, tanpa kelip
        nx = kapsyen[k + 1]["a"] if k + 1 < len(kapsyen) else 1e9
        kapsyen[k]["a"] = round(kapsyen[k]["a"] - 0.05, 3); kapsyen[k]["b"] = round(min(nx - 0.05, kapsyen[k]["b"] + 0.45), 3)
    mulut = ["-"] * F
    for w in katas:
        h = [c for c in w["s"].lower() if c.isalpha()]
        h = [c for j, c in enumerate(h) if not (c == "h" and j + 1 == len(h))] or ["a"]
        berat = np.array([1.7 if c in "aeéiou" else 0.8 for c in h]); tepi = w["a"] + np.concatenate([[0], np.cumsum(berat) / berat.sum()]) * (w["b"] - w["a"])
        for c, p, q in zip(h, tepi[:-1], tepi[1:]):
            for f in range(int(round(p * FPS)), max(int(round(p * FPS)) + 1, int(round(q * FPS)))):
                if f < F: mulut[f] = bentuk(c)
    L = SR // FPS; rms = np.sqrt(np.maximum(1e-12, (x[:F * L].reshape(F, L) ** 2).mean(1))); rms = np.clip(rms / np.percentile(rms[rms > 0.005], 90), 0, 1.2)
    mulut = [m if r > 0.06 else "-" for m, r in zip(mulut, rms)]
    (AKAR / "src/data").mkdir(parents=True, exist_ok=True); (AKAR / "public/audio").mkdir(parents=True, exist_ok=True)
    wav = AKAR / "public/audio/suara.wav"
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7", "-ar", str(SR), "-c:a", "pcm_s16le", str(wav)], input=x.tobytes())
    p.check_returncode()
    json.dump({"fps": FPS, "bingkai": F, "babak": babak, "kapsyen": kapsyen, "mulut": "".join(mulut), "kuat": [round(float(r), 2) for r in rms]}, open(AKAR / "src/data/masa.json", "w"), ensure_ascii=False)
    print(F, "bingkai", round(F / FPS, 1), "s;", len(kapsyen), "kapsyen; terpanjang", max(len(k["t"]) for k in kapsyen))
    for b in babak: print(f"{b['a']:7.2f}-{b['b']:7.2f} {b['id']}")


main()
