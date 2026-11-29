"""Penjana muzik asli Melayu (disintesis sepenuhnya dalam kod — bebas hak cipta) + bunyi alam,
diadun dan dinormalisasi kenyaringan. Tiada suara latar (muzik latar sahaja).

Instrumen: seruling, gambus (Karplus-Strong), rebab (bowed), gamelan (gong + bonang),
gendang Melayu (dum/tak), kompang lembut, bunyi alam (angin, burung, air, daun).
Tempo 80 bpm (1 bar = 3 s) supaya setiap pertukaran babak (5, 11, 17, 23, 29 s) jatuh tepat pada bar.

Output: public/audio/mix-1.wav, mix-2.wav, mix-3.wav  (48 kHz stereo, ~-14 LUFS)
Perlu: pip install numpy scipy ; ffmpeg dalam PATH
"""
import json, os, subprocess
import numpy as np
from scipy.signal import lfilter, butter, fftconvolve
from scipy.io import wavfile

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, "src/data/pantun.json")))
DUR = DATA["timeline"]["durationSec"]
N = int(SR * DUR)
rng = np.random.default_rng(7)
BEAT = 0.75
BAR = 3.0
T0 = 5.0  # bar 0 bermula pada babak 2
D4 = 293.66


def hz(semi, base=D4):
    return base * 2 ** (semi / 12)


def bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return lfilter(b, a, x)


def lp(x, f, order=2):
    b, a = butter(order, f / (SR / 2))
    return lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = butter(order, f / (SR / 2), btype="high")
    return lfilter(b, a, x)


def env_adsr(n, a, r, sustain=1.0):
    e = np.ones(n) * sustain
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na) ** 1.5
    if nr < n:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def place(buf, sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= buf.shape[1]:
        return
    sig = sig[: buf.shape[1] - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + len(sig)] += sig * gain * l * 1.414
    buf[1, i:i + len(sig)] += sig * gain * r * 1.414


# ---------------- instrumen ----------------
def seruling(f, dur, slide_from=None, vel=1.0):
    n = int((dur + 0.35) * SR)
    t = np.arange(n) / SR
    freq = np.full(n, f)
    if slide_from is not None:  # cengkok / ornamen gelinciran
        k = min(n, int(0.18 * SR))
        freq[:k] = slide_from + (f - slide_from) * (1 - np.exp(-np.linspace(0, 5, k)))
    vib_depth = np.clip((t - 0.35) / 0.6, 0, 1) * 0.011
    freq = freq * (1 + vib_depth * np.sin(2 * np.pi * 5.3 * t))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph) + 0.03 * np.sin(4 * ph)
    breath = bp(rng.standard_normal(n), f * 0.9, min(f * 4, 15000)) * 0.35
    e = env_adsr(n, 0.09, 0.35)
    e *= 1 + 0.05 * np.sin(2 * np.pi * 0.7 * t)
    return (tone * 0.8 + breath) * e * vel * 0.32


def gambus(f, dur=1.6, vel=1.0, bright=0.5):
    n = int(dur * SR)
    L = int(SR / f)
    exc = np.zeros(n)
    burst = rng.uniform(-1, 1, L)
    burst = lp(burst, 2000 + 5000 * bright)
    exc[:L] = burst
    g = 0.996
    a = np.zeros(L + 2)
    a[0] = 1
    a[L] = -g * 0.5
    a[L + 1] = -g * 0.5
    y = lfilter([1.0], a, exc)
    y = y + 0.4 * bp(y, 180, 900)  # resonans badan gambus
    y *= np.linspace(1, 0, n) ** 0.6
    return y * vel * 0.28


def rebab(f, dur, vel=1.0):
    n = int((dur + 0.4) * SR)
    t = np.arange(n) / SR
    freq = f * (1 + 0.009 * np.clip(t / 0.5, 0, 1) * np.sin(2 * np.pi * 5.8 * t + 0.4))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    sig = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 14))
    sig = lp(sig, 2600) + 0.4 * bp(sig, 700, 1500)
    bow = bp(rng.standard_normal(n), 1500, 6000) * 0.05
    e = env_adsr(n, 0.35, 0.45) * (1 + 0.08 * np.sin(2 * np.pi * 0.5 * t))
    return (sig * 0.22 + bow) * e * vel * 0.32


def gong(f=73.4, dur=6.0, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = np.zeros(n)
    for ratio, amp, dec in [(1, 1, 2.6), (1.004, 0.6, 2.6), (2.0, 0.35, 1.6), (2.76, 0.25, 1.1),
                            (4.1, 0.12, 0.6), (5.4, 0.08, 0.4)]:
        sig += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / dec)
    sig *= np.clip(t / 0.012, 0, 1)
    return sig * vel * 0.30


def bonang(f, vel=1.0):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    sig = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.7) + 0.35 * np.sin(2 * np.pi * f * 2.42 * t) * np.exp(-t / 0.25)
           + 0.15 * np.sin(2 * np.pi * f * 3.95 * t) * np.exp(-t / 0.12))
    sig *= np.clip(t / 0.003, 0, 1)
    return sig * vel * 0.12


def gendang_dum(vel=1.0):
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    f = 68 + 55 * np.exp(-t / 0.05)
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.28)
    sig += 0.25 * lp(rng.standard_normal(n), 800) * np.exp(-t / 0.02)
    return sig * vel * 0.55


def gendang_tak(vel=1.0):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    sig = bp(rng.standard_normal(n), 900, 4500) * np.exp(-t / 0.035)
    sig += 0.5 * np.sin(2 * np.pi * 380 * t) * np.exp(-t / 0.06)
    return sig * vel * 0.28


def kompang(vel=1.0):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    sig = 0.5 * bp(rng.standard_normal(n), 700, 3800) * np.exp(-t / 0.025) + 0.6 * np.sin(2 * np.pi * 310 * t) * np.exp(-t / 0.05)
    return sig * vel * 0.10


def reverb(st, seconds=2.6, wet=0.32):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    out = np.zeros((2, st.shape[1]))
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / (seconds / 6.5))
        ir = lp(ir, 5500)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[ch] = fftconvolve(st[ch], ir)[: st.shape[1]]
    return st * (1 - wet) + out * wet * 1.2


# ---------------- gubahan ----------------
def music():
    dry = np.zeros((2, N))
    perc = np.zeros((2, N))

    # dron (tanpura-like dari rebab rendah + gambus) sepanjang video
    drone = rebab(hz(-24), DUR - 0.5, 0.5) + rebab(hz(-17), DUR - 0.5, 0.3)
    fade = np.ones(len(drone))
    fade[: int(3 * SR)] = np.linspace(0, 1, int(3 * SR))
    place(dry, drone * fade * 0.55, 0.1, 0.0)

    # SCENE 01 intro rubato: seruling solo
    for t, d, s, sl in [(0.5, 1.5, 7, 5), (2.0, 0.45, 8, None), (2.45, 0.45, 7, None), (2.9, 2.1, 12, 11)]:
        place(dry, seruling(hz(s), d, hz(sl) if sl is not None else None, 0.9), t, 0.15)
    for t, s in [(0.2, 0), (1.4, 7), (2.9, 12)]:
        place(dry, gambus(hz(s - 12), 2.2, 0.6, 0.3), t, -0.3)

    chords = {"Dm": [0, 3, 7], "Gm": [5, 8, 12], "A": [7, 11, 14], "Bb": [8, 12, 15]}
    prog = ["Dm", "Dm", "Gm", "A", "Dm", "Bb", "Gm", "A", "Dm", "Dm"]

    melody = {
        0: [(1, 1, 12), (2, 0.5, 11), (2.5, 0.5, 8), (3, 1, 7)],
        1: [(0, 2, 5), (2, 1, 3), (3, 1, 2)],
        2: [(0, 1.5, 0), (1.5, 0.5, 2), (2, 1, 3), (3, 1, 5)],
        3: [(0, 2, 7), (2, 1, 8), (3, 1, 11)],
        4: [(0, 3, 12), (3, 0.5, 11), (3.5, 0.5, 12)],
        5: [(0, 1, 15), (1, 1, 14), (2, 2, 12)],
        6: [(0, 1, 17), (1, 1, 15), (2, 1, 14), (3, 1, 12)],
        7: [(0, 2, 11), (2, 1, 8), (3, 1, 7)],
        8: [(0, 3, 12)],
        9: [(0, 1.5, 7), (1.5, 0.75, 3), (2.25, 0.75, 2), (3, 3, 0)],
    }
    rebab_line = {
        3: [(0, 2, -1), (2, 2, 2)], 4: [(0, 2, 3), (2, 2, 7)], 5: [(0, 2, 8), (2, 2, 3)],
        6: [(0, 2, 5), (2, 2, 8)], 7: [(0, 2, 7), (2, 2, -1)], 8: [(0, 4, 0)], 9: [(0, 5, -5)],
    }
    prev = None
    for b, ch in enumerate(prog):
        bt = T0 + b * BAR
        r, third, fifth = chords[ch]
        # seruling
        for k, (beat, d, s) in enumerate(melody[b]):
            orn = hz(s + (2 if prev is not None and prev > s else -1)) if k == 0 or d >= 1.5 else None
            place(dry, seruling(hz(s), d * BEAT, orn, 1.0 if b in (6, 7) else 0.85), bt + beat * BEAT, 0.15)
            prev = s
        # rebab (emosi, masuk babak 04, memuncak babak 05)
        for beat, d, s in rebab_line.get(b, []):
            vel = 1.15 if b in (6, 7) else 0.85
            place(dry, rebab(hz(s - 12), d * BEAT, vel), bt + beat * BEAT, -0.35)
        # gambus arpeggio
        if b < 9:
            pat = [r, fifth, r + 12, third + 12, fifth, third + 12, r + 12, fifth]
            v = 0.55 if b < 2 else (0.8 if b < 6 else 0.95)
            for i, s in enumerate(pat):
                place(dry, gambus(hz(s - 12), 1.4, v * (1.0 if i % 2 == 0 else 0.75), 0.45), bt + i * BEAT / 2, -0.25)
            place(dry, gambus(hz(r - 24), 2.4, v * 0.9, 0.2), bt, 0.0)
            place(dry, gambus(hz(r - 24), 2.0, v * 0.6, 0.2), bt + 2 * BEAT, 0.0)
        else:
            for i, s in enumerate([r, fifth, r + 12, third + 12]):
                place(dry, gambus(hz(s - 12), 3.5, 0.6, 0.3), bt + i * 0.18, -0.25)
        # gendang asli: dum . tak . dum dum tak .
        if 1 <= b <= 8:
            gv = 0.5 if b == 1 else (0.75 if b < 6 else 0.95)
            if b == 8:
                gv = 0.5
            for pos, kind in [(0, "d"), (2, "t"), (4, "d"), (5, "d"), (6, "t")]:
                sig = gendang_dum(gv) if kind == "d" else gendang_tak(gv)
                place(perc, sig, bt + pos * BEAT / 2, 0.1 if kind == "d" else -0.1)
        # kompang lembut semasa kemuncak
        if b in (6, 7):
            for pos in [1, 3, 5, 7]:
                place(perc, kompang(0.9), bt + pos * BEAT / 2, 0.4)
                place(perc, kompang(0.6), bt + pos * BEAT / 2 + 0.03, -0.4)
        # bonang
        if 2 <= b <= 8:
            for beat, s in [(1, fifth + 12), (3, r + 12)]:
                place(dry, bonang(hz(s)), bt + beat * BEAT, 0.45)

    # gamelan gong menandakan pertukaran babak
    for t, v in [(0.0, 0.5), (5.0, 1.0), (11.0, 0.8), (17.0, 0.9), (23.0, 1.1), (29.0, 1.0), (34.0, 0.45)]:
        place(dry, gong(73.42, 6.0, v), t, 0.0)

    mix = reverb(dry, 2.8, 0.34) + reverb(perc, 1.2, 0.18) * 0.9
    return mix


def nature(pid):
    st = np.zeros((2, N))
    # angin
    wind = lp(np.cumsum(rng.standard_normal(N)) * 0.002, 900)
    wind = hp(wind, 60) * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(N) / SR / 7.0))
    wind /= np.max(np.abs(wind)) + 1e-9
    st += np.vstack([wind, np.roll(wind, 900)]) * 0.05
    # burung berkicau
    for _ in range(26):
        t0 = rng.uniform(0.3, DUR - 1)
        n = int(rng.uniform(0.06, 0.16) * SR)
        tt = np.arange(n) / SR
        f0 = rng.uniform(2600, 4800)
        f = f0 + rng.uniform(-1200, 1200) * (tt / tt[-1]) + 300 * np.sin(2 * np.pi * 30 * tt)
        chirp = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1]) ** 2
        for rep in range(rng.integers(1, 4)):
            place(st, chirp * 0.035, t0 + rep * 0.14, rng.uniform(-0.8, 0.8))
    if pid == 1:  # dekuan merpati sekitar babak 02
        for t0 in [5.6, 7.4, 9.8]:
            n = int(0.9 * SR)
            tt = np.arange(n) / SR
            f = 420 + 60 * np.sin(np.pi * tt / 0.9)
            coo = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(np.pi * tt / 0.9) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * tt))
            place(st, lp(coo, 1200) * 0.06, t0, 0.5)
    if pid == 2:  # aliran sungai ke hulu
        water = bp(rng.standard_normal(N), 400, 3500) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * np.arange(N) / SR * 3.1)))
        e = np.clip(np.minimum((np.arange(N) / SR - 4.5) / 1.5, (18 - np.arange(N) / SR) / 2), 0, 1)
        st += np.vstack([water, np.roll(water, 500)]) * e * 0.035
    if pid == 3:  # desiran daun pohon sena
        rustle = hp(rng.standard_normal(N), 2500) * np.clip(np.sin(2 * np.pi * np.arange(N) / SR / 4.0), 0, 1) ** 3
        e = np.clip(np.minimum((np.arange(N) / SR - 4.5) / 1.5, (17 - np.arange(N) / SR) / 2), 0, 1)
        st += np.vstack([rustle, np.roll(rustle, 700)]) * e * 0.04
    return st


def main():
    os.makedirs(os.path.join(ROOT, "public/audio"), exist_ok=True)
    mus = music()
    mus /= np.max(np.abs(mus)) + 1e-9
    t = np.arange(N) / SR
    master_fade = np.clip((DUR - t) / 1.6, 0, 1) ** 1.5 * np.clip(t / 0.4, 0, 1)
    for p in DATA["pantun"]:
        pid = p["id"]
        nat = nature(pid)
        mix = mus * 0.8 + nat * 0.9
        mix *= master_fade
        mix /= np.max(np.abs(mix)) + 1e-9
        tmp = os.path.join(ROOT, f"public/audio/_raw-{pid}.wav")
        wavfile.write(tmp, SR, (mix.T * 0.8 * 32767).astype(np.int16))
        out = os.path.join(ROOT, f"public/audio/mix-{pid}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", out], check=True)
        os.remove(tmp)
        print("ditulis", out)
    # muzik sahaja (tanpa VO) untuk kegunaan semula
    wavfile.write(os.path.join(ROOT, "public/audio/muzik-asli.wav"), SR,
                  ((mus * master_fade).T * 0.8 * 32767).astype(np.int16))


if __name__ == "__main__":
    main()
