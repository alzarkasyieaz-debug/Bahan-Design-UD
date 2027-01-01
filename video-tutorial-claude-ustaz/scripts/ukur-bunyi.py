"""Ukur masa sebenar setiap bunyi dalam narasi/, untuk gerak bibir. Hasil: narasi/<babak>.bunyi.json

python ukur-bunyi.py <model.onnx> <vocab.json>
Model: onnx-community/wav2vec2-lv-60-espeak-cv-ft-ONNX (Apache 2.0, Hugging Face), perlu onnxruntime dan ffmpeg.
Hasilnya sudah disimpan, jadi skrip ini hanya perlu dijalankan semula jika suara berubah.
Setiap bunyi: [jenis, masa puncak (s), nombor perkataan]. Masa dikira dari mula fail babak.
"""
import json, pathlib, re, subprocess, sys
import numpy as np

AKAR = pathlib.Path(__file__).resolve().parent.parent
NARASI = AKAR / "narasi"
# Sebutan sebenar perkataan Inggeris dan singkatan
SEBUT = {"claude": "klod", "zulhafeez": "zulhafiz", "designer": "dizaine", "code": "kod", "opus": "opes", "effort": "efot", "high": "hai", "medium": "midiem",
         "a4": "eempat", "qr": "kiua", "scheduled": "skejul", "new": "niu", "task": "task", "connectors": "konektes", "google": "gugel", "gmail": "jimeil", "calendar": "kelende"}
UNIT = re.compile(r"ng(?=[^aeiou]|$)|ngg|ng|ny|sy|kh|[a-z]")
CALON = {  # bunyi IPA yang diterima bagi setiap huruf
    "a": "a ɐ ɑ ʌ æ aː ɑː aɪ aʊ ä ə", "e": "ə e ɛ eː eɪ ᵻ ɜ ɪ ɐ ɛː", "i": "i ɪ iː ᵻ e aɪ eɪ", "o": "o ɔ oː oʊ ɔː ɒ ʊ ɑ", "u": "u ʊ uː o aʊ oʊ ʉ",
    "b": "b β p bː", "p": "p ph pʰ b pː", "m": "m mʲ", "f": "f v p", "v": "v f b w", "w": "w ʊ v u", "t": "t t̪ th tː d ɾ ʔ", "d": "d ð t dː ɾ", "k": "k kh ɡ ʔ q kː",
    "g": "ɡ k ɣ", "c": "tʃ tɕ ts ʃ t", "j": "dʒ dʑ ʒ j tʃ d", "s": "s z ʃ θ s̪", "z": "z s", "h": "h x ɣ ħ χ", "n": "n n̩ nʲ", "l": "l ɫ ʎ l̩", "r": "ɾ r ɹ ʁ ɚ",
    "y": "j i ɪ", "ng": "ŋ n", "ngg": "ŋ ɡ n", "ny": "ɲ nʲ n", "sy": "ʃ ɕ s", "kh": "x h k", "q": "k q", "x": "k s"}


def unit(kata):
    w = "".join(c for c in kata.lower() if c.isalnum())
    return UNIT.findall(SEBUT.get(w, w))


def pcm(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def emisi(sesi, x, kata):
    """Kebarangkalian log setiap bunyi bagi setiap 20 ms, dikira sepotong demi sepotong pada jeda ayat."""
    pot = [0.0]
    for a, b in zip(kata, kata[1:]):
        if a["w"][-1] in ".,:" and a["t"] + a["d"] - pot[-1] > 6: pot.append((a["t"] + a["d"] + b["t"]) / 2)
    pot.append(len(x) / 16000); L = None
    for p, q in zip(pot, pot[1:]):
        i0, i1 = int(round(p * 50)) * 320, min(len(x), int(round(q * 50)) * 320)
        s0 = max(0, i0 - 3200); y = x[s0:i1 + 3200]; y = (y - y.mean()) / np.sqrt(y.var() + 1e-7)
        z = sesi.run(None, {sesi.get_inputs()[0].name: y[None]})[0][0]; z = z - z.max(1, keepdims=True); z -= np.log(np.exp(z).sum(1, keepdims=True))
        if L is None: L = np.full((len(x) // 320 + 2, z.shape[1]), -20.0, np.float32); L[:, 0] = 0
        f, pad = i0 // 320, (i0 - s0) // 320; seg = z[pad:pad + (i1 - i0) // 320 + 1][:len(L) - f]; L[f:f + len(seg)] = seg
    return L


def jajar(L, kata, kamus):
    """Padanan paksa CTC: setiap bunyi ikut turutan, dalam tetingkap perkataannya sahaja."""
    U = [(u, i) for i, k in enumerate(kata) for u in unit(k["w"])]; T, N = len(L), len(U)
    E = np.stack([np.logaddexp.reduce(L[:, [kamus[c] for c in CALON[u].split() if c in kamus]], 1) for u, _ in U], 1)
    t = (np.arange(T) + 0.5) * 0.02
    for n, (_, i) in enumerate(U): E[(t < kata[i]["t"] - 0.10) | (t > kata[i]["t"] + kata[i]["d"] + 0.10), n] = -60
    kosong = np.maximum(L[:, 0], -4.0)          # keadaan: 2n = kosong sebelum n, 2n+1 = bunyi n
    S = 2 * N + 1; em = np.empty((T, S), np.float32); em[:, 0::2] = kosong[:, None]; em[:, 1::2] = E
    d = np.full(S, -1e9); d[0], d[1] = em[0, 0], em[0, 1]; bp = np.zeros((T, S), np.int8)
    for f in range(1, T):
        a = np.stack([d, np.r_[-1e9, d[:-1]], np.r_[-1e9, -1e9, d[:-2]]]); a[2, 0::2] = -1e9
        bp[f] = a.argmax(0); d = a.max(0) + em[f]
    s = S - 1 if d[S - 1] > d[S - 2] else S - 2; jal = np.zeros(T, int)
    for f in range(T - 1, -1, -1): jal[f] = s; s -= int(bp[f, s])
    out = []
    for n, (u, i) in enumerate(U):
        fr = np.where(jal == 2 * n + 1)[0]; w = np.exp(E[fr, n]) + 1e-6
        ipa = CALON[u].split(); ipa = max((c for c in ipa if c in kamus), key=lambda c: L[fr, kamus[c]].max())
        out.append({"u": u, "t": float((t[fr] * w).sum() / w.sum()), "i": i, "ipa": ipa, "p": float(np.exp(E[fr, n].max()))})
    return out


def main():
    import onnxruntime as ort
    kamus = json.load(open(sys.argv[2])); sesi = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"])
    for f in sorted(NARASI.glob("*.mp3")):
        kata = json.load(open(f.with_suffix(".json")))["kata"]; b = jajar(emisi(sesi, pcm(f), kata), kata, kamus)
        json.dump([[x["u"], x["ipa"], round(x["t"], 3), x["i"]] for x in b], open(NARASI / f"{f.stem}.bunyi.json", "w"), ensure_ascii=False)
        print(f.stem, len(b), "bunyi; yakin >50%:", round(100 * np.mean([x["p"] > 0.5 for x in b])), "%")


if __name__ == "__main__": main()
