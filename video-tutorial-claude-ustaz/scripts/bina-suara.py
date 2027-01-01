"""Bina suara penuh dan garis masa daripada skrip/skrip.json + narasi/.

narasi/<babak>.mp3 dan .json (suara ElevenLabs dengan masa setiap perkataan) -> public/audio/suara.wav dan src/data/masa.json
Gerak bibir dikira berasingan dalam bibir.py daripada narasi/<babak>.bunyi.json.
"""
import json, pathlib, subprocess, sys
import numpy as np

AKAR = pathlib.Path(__file__).resolve().parent.parent

NARASI = AKAR / "narasi"
SR, FPS = 48000, 30
JEDA_BABAK, MULA, AKHIR = 1.0, 0.7, 2.6
HAD_KAPSYEN = 46


def pcm(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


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


def narasi(s, t, potongan, kapsyen, bar):
    """Letak suara satu babak pada masa t, pulangkan masa tamatnya."""
    x = pcm(NARASI / f"{s['id']}.mp3"); w = json.load(open(NARASI / f"{s['id']}.json"))["kata"]
    asal = " ".join(s["baris"]).split()
    if [k["w"] for k in w] != asal:
        sys.exit(f"Narasi {s['id']} tidak sama dengan skrip")
    n = SR // 100; e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); had = max(0.006, 0.05 * np.percentile(e, 90))
    bunyi = e > had
    def hujung(a, b):  # buang senyap pada hujung perkataan yang diikuti tanda baca
        j = min(len(bunyi), int(b * 100))
        while j > int(a * 100) + 6 and not bunyi[j - 1]: j -= 1
        return j / 100
    akhir = min(len(x) / SR, hujung(w[-1]["t"], len(x) / SR) + 0.25)
    seg = x[:int(akhir * SR)].copy(); m = int(0.06 * SR); seg[-m:] *= np.linspace(1, 0, m); potongan.append((t, seg))
    kw = [{"w": k["w"], "a": round(t + k["t"], 3), "b": round(t + hujung(k["t"], k["t"] + k["d"]), 3)} for k in w]
    p = 0
    for teks in s["baris"]:
        asal = teks.split(); q = kw[p:p + len(asal)]; p += len(asal)
        for k in pecah(asal):
            kapsyen.append({"t": " ".join(asal[j] for j in k), "a": q[k[0]]["a"], "b": q[k[-1]]["b"]})
        bar.append({"a": q[0]["a"], "b": q[-1]["b"], "kata": [[x["w"], x["a"]] for x in q]})
    return t + len(seg) / SR


def main():
    skrip = json.load(open(AKAR / "skrip/skrip.json")); t, potongan, babak, kapsyen = MULA, [], [], []
    for s in skrip:
        b0, bar = t, []
        t = narasi(s, t, potongan, kapsyen, bar) + JEDA_BABAK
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
    L = SR // FPS; rms = np.sqrt(np.maximum(1e-12, (x[:F * L].reshape(F, L) ** 2).mean(1))); rms = np.clip(rms / np.percentile(rms[rms > 0.005], 90), 0, 1.2)
    (AKAR / "src/data").mkdir(parents=True, exist_ok=True); (AKAR / "public/audio").mkdir(parents=True, exist_ok=True)
    wav = AKAR / "public/audio/suara.wav"
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7", "-ar", str(SR), "-c:a", "pcm_s16le", str(wav)], input=x.tobytes())
    p.check_returncode()
    json.dump({"fps": FPS, "bingkai": F, "babak": babak, "kapsyen": kapsyen, "kuat": [round(float(r), 2) for r in rms]}, open(AKAR / "src/data/masa.json", "w"), ensure_ascii=False)
    print(F, "bingkai", round(F / FPS, 1), "s;", len(kapsyen), "kapsyen; terpanjang", max(len(k["t"]) for k in kapsyen))
    for b in babak: print(f"{b['a']:7.2f}-{b['b']:7.2f} {b['id']}")


main()
