#!/usr/bin/env python3
"""
Audio LIQA' FIKRI:
  - Muzik latar ASLI disintesis dalam kod (ambient piano, strings, pad, deep bass) — bebas hak cipta.
  - SFX (impact, whoosh, riser, soft hit) disintesis.
  - Ucapan SEBENAR daripada rakaman: noise reduction + voice enhancement + normalisasi.
  - Ducking automatik muzik ketika ucapan, kemudian loudnorm -14 LUFS / -1.5 dBTP.
Output: out/mix.wav  (dan out/music_only.wav)
"""
import os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import timeline as TL

SR = 48000
ROOT = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(ROOT, "assets", "videos"); OUT = os.path.join(ROOT, "out")
N = int(TL.DURATION * SR)
rng = np.random.default_rng(11)
t_all = np.arange(N) / SR

def hz(note):  # 'D3' -> Hz
    names = {'C': -9, 'C#': -8, 'Db': -8, 'D': -7, 'D#': -6, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'Gb': -3, 'G': -2, 'G#': -1, 'Ab': -1, 'A': 0, 'A#': 1, 'Bb': 1, 'B': 2}
    n, o = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names[n] + (o - 4) * 12) / 12)

def lp(x, f, order=2): return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, order=2): return sosfilt(butter(order, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)

def place(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    if i >= len(buf) or len(sig) == 0: return
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * gain

# ---------------------------------------------------------------- muzik
# Progresi (D minor, reflektif): Dm – Bb – F – C | Dm – Gm – Bb – A
CHORDS = [["D3", "F3", "A3", "D4"], ["Bb2", "D3", "F3", "Bb3"], ["F2", "A3", "C4", "F4"], ["C3", "E3", "G3", "C4"],
          ["D3", "F3", "A3", "D4"], ["G2", "D3", "G3", "Bb3"], ["Bb2", "D3", "F3", "Bb3"], ["A2", "E3", "A3", "C#4"]]
BAR = 5.0   # saat setiap kord

def chord_at(t): return CHORDS[int(t // BAR) % len(CHORDS)]

def pad_layer():
    out = np.zeros(N)
    for ci in range(int(TL.DURATION // BAR) + 1):
        t0 = ci * BAR; ch = CHORDS[ci % len(CHORDS)]
        L = int((BAR + 3.0) * SR); tt = np.arange(L) / SR
        e = np.minimum(1, tt / 1.8) * np.clip((BAR + 3.0 - tt) / 3.0, 0, 1)
        s = np.zeros(L)
        for n in ch:
            f = hz(n)
            for det in (-0.0018, 0.0, 0.0021):
                ph = rng.uniform(0, 6.28)
                s += np.sin(2 * np.pi * f * (1 + det) * tt + ph) + 0.25 * np.sin(4 * np.pi * f * (1 + det) * tt + ph)
        place(out, s * e, t0 - 1.0)
    return lp(out, 1400) * 0.035

def strings_layer():
    out = np.zeros(N)
    for ci in range(int(TL.DURATION // BAR) + 1):
        t0 = ci * BAR; ch = CHORDS[ci % len(CHORDS)]
        L = int((BAR + 2.5) * SR); tt = np.arange(L) / SR
        e = np.minimum(1, tt / 2.2) ** 2 * np.clip((BAR + 2.5 - tt) / 2.5, 0, 1)
        s = np.zeros(L)
        for n in ch[1:]:
            f = hz(n) * 2
            vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt)
            phase = 2 * np.pi * np.cumsum(f * vib) / SR
            saw = sum(np.sin(k * phase) / k for k in range(1, 7))
            s += saw
        place(out, s * e, t0 - 0.8)
    out = lp(out, 2600, 2)
    # dinamik: masuk dari S02, membesar pada S03 & S06
    g = np.interp(t_all, [0, 6, 9, 17, 30, 48, 58, 62, 70, 76, 80], [0, 0, .35, .6, .7, .55, .75, .9, 1.0, .7, 0])
    return out * g * 0.020

def piano_layer():
    out = np.zeros(N)
    t = 6.8
    pattern = [0, 2, 1, 3, 2, 1]
    k = 0
    while t < TL.DURATION - 3:
        ch = chord_at(t)
        idx = pattern[k % len(pattern)]
        n = ch[idx % len(ch)]
        f = hz(n) * (2 if idx < 2 else 4) / (2 if hz(n) > 300 else 1)
        L = int(3.5 * SR); tt = np.arange(L) / SR
        e = np.exp(-tt * 1.4) * np.minimum(1, tt / 0.004)
        s = sum(a * np.sin(2 * np.pi * f * h * (1 + 0.0004 * h * h) * tt) * np.exp(-tt * h * 0.6)
                for h, a in [(1, 1), (2, .45), (3, .18), (4, .08), (5, .04)])
        vel = rng.uniform(0.7, 1.0)
        place(out, s * e * vel, t)
        k += 1
        t += 1.25 if not any(a - 0.5 < t < b + 0.5 for a, b in TL.SPEECH_ZONES) else 2.5   # lebih jarang semasa ucapan
    return lp(out, 5000) * 0.05

def bass_layer():
    out = np.zeros(N)
    for ci in range(int(TL.DURATION // BAR) + 1):
        t0 = ci * BAR; f = hz(CHORDS[ci % len(CHORDS)][0])
        while f > 70: f /= 2
        L = int(BAR * SR); tt = np.arange(L) / SR
        e = np.minimum(1, tt / 0.8) * np.clip((BAR - tt) / 1.0, 0, 1)
        place(out, np.sin(2 * np.pi * f * tt) * e, t0)
    g = np.interp(t_all, [0, 15, 17, 46, 50, 60, 62, 76, 80], [0, 0, 1, 1, .6, .6, 1, 1, 0])
    return out * g * 0.10

# ---------------------------------------------------------------- SFX
def impact():
    L = int(4 * SR); tt = np.arange(L) / SR
    f = 32 + 38 * np.exp(-tt * 5)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.3)
    noise = lp(rng.normal(0, 1, L), 900) * np.exp(-tt * 9)
    return (sub * 0.9 + noise * 0.25)

def soft_hit():
    L = int(1.5 * SR); tt = np.arange(L) / SR
    f = 55 + 40 * np.exp(-tt * 12)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4)
    shimmer = sum(np.sin(2 * np.pi * hz(n) * 4 * tt) for n in ["D4", "A4"]) * np.exp(-tt * 2.5) * 0.08
    return s * 0.45 + shimmer

def whoosh(d=0.9):
    L = int(d * SR); tt = np.arange(L) / SR
    nz = rng.normal(0, 1, L)
    lo = bp(nz, 300, 1200); hi = bp(nz, 1500, 6000)
    x = tt / d; mix = np.clip(x * 1.2, 0, 1)
    e = np.sin(np.pi * x) ** 2
    return (lo * (1 - mix) + hi * mix) * e * 0.18

def riser(d):
    L = int(d * SR); tt = np.arange(L) / SR
    nz = hp(rng.normal(0, 1, L), 800)
    e = (tt / d) ** 2.5
    return nz * e * 0.10

def reverb(x, secs=2.6, wet=0.28):
    L = int(secs * SR); tt = np.arange(L) / SR
    ir = rng.normal(0, 1, L) * np.exp(-tt * 6.9 / secs)
    ir = lp(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
    y = fftconvolve(x, ir)[:len(x)]
    return x * (1 - wet) + y * wet * 0.9

# ---------------------------------------------------------------- audio sebenar
def load_clip(src, a, b, speech=True):
    f = os.path.join(A, src + ".mp4")
    af = "highpass=f=85,lowpass=f=9500,afftdn=nf=-28:nr=12,equalizer=f=3200:t=q:w=1.2:g=3,equalizer=f=250:t=q:w=1:g=-2," \
         "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=4" if speech else "highpass=f=60,afftdn=nf=-30"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", f, "-af", af, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    fd = int(0.06 * SR)
    if len(x) > 2 * fd:
        x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
    if speech:   # normalisasi RMS bahagian bersuara
        act = x[np.abs(x) > np.percentile(np.abs(x), 60)]
        rms = np.sqrt(np.mean(act ** 2)) if len(act) else 1e-3
        x *= 0.12 / max(rms, 1e-4)
    return x

def build():
    music = pad_layer() + strings_layer() + piano_layer() + bass_layer()
    sfx = np.zeros(N)
    for t in TL.SFX["impact"]: place(sfx, impact(), t, 0.55)
    for t in TL.SFX["soft_hit"]: place(sfx, soft_hit(), t, 0.40)
    for t in TL.SFX["whoosh"]: place(sfx, whoosh(), t - 0.45, 1.0)
    for a, b in TL.SFX["riser"]: place(sfx, riser(b - a), a, 1.0)
    music = reverb(music, 3.0, 0.35); sfx = reverb(sfx, 2.2, 0.25)

    speech = np.zeros(N)
    for s in TL.SPEECH: place(speech, load_clip(s["src"], s["src_in"], s["src_out"]), s["at"])
    amb = np.zeros(N)
    for s in TL.AMBIENT:
        if s["gain"] > 0: place(amb, load_clip(s["src"], s["src_in"], s["src_out"], speech=False), s["at"], s["gain"])

    # ducking: sidechain envelope daripada ucapan + zon
    zone = np.zeros(N)
    for a, b in TL.SPEECH_ZONES: zone[int((a - 0.25) * SR):int((b + 0.35) * SR)] = 1
    k = int(0.25 * SR); zone = np.convolve(zone, np.ones(k) / k, mode="same")
    duck = 1 - zone * (1 - 10 ** (-13 / 20))          # -13 dB semasa ucapan
    master_fade = np.clip(t_all / 1.0, 0, 1) * np.clip((TL.DURATION - t_all) / 2.0, 0, 1)
    music_bus = (music + sfx * 0.9) * duck
    mix = (music_bus + speech + amb * duck) * master_fade
    st = np.stack([mix, mix], 1)
    # lebar stereo sedikit untuk muzik
    wide = lp(music_bus, 3000) * 0.0
    os.makedirs(OUT, exist_ok=True)
    wavfile.write(os.path.join(OUT, "_mix_raw.wav"), SR, (st / max(1, np.abs(st).max()) * 0.9).astype(np.float32))
    wavfile.write(os.path.join(OUT, "music_only.wav"), SR, (np.stack([music_bus, music_bus], 1) * master_fade[:, None] * 0.9 / max(1e-3, np.abs(music_bus).max())).astype(np.float32))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "_mix_raw.wav"), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), os.path.join(OUT, "mix.wav")], check=True)
    print("audio ok")

if __name__ == "__main__":
    build()
