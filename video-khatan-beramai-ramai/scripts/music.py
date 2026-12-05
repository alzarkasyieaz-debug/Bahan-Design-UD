"""Synthesised warm cinematic score: felt piano + string pad + low cello + soft swell.
Fully generated in code -> royalty free. Usage: music.py out.wav total_seconds duck_json"""
import sys, json, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
out, total = sys.argv[1], float(sys.argv[2])
duck = json.loads(sys.argv[3]) if len(sys.argv) > 3 else []   # [[t0,t1,gain],...]
N = int(total * SR) + SR
rng = np.random.default_rng(7)

def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

BPM = 72; BEAT = 60 / BPM; BAR = 4 * BEAT
# D major progression (warm, hopeful): D  A/C#  Bm  G | Em  A  D  D ...
prog = [
    ([50, 57, 62, 66, 69], 'D'), ([49, 57, 61, 64, 69], 'A/C#'), ([47, 54, 59, 62, 66], 'Bm'), ([43, 55, 59, 62, 67], 'G'),
    ([40, 55, 59, 64, 67], 'Em'), ([45, 57, 61, 64, 69], 'A'), ([50, 57, 62, 66, 69], 'D'), ([43, 55, 59, 62, 71], 'G'),
]

def intensity(t):
    # follows story arc: hook soft, seg1 build, seg2 warm, seg3 emotional peak, seg4 resolve
    pts = [(0, .35), (11, .55), (40, .6), (78, .7), (88, .85), (115, 1.0), (128, .8), (total - 6, .55), (total, .0)]
    xs, ys = zip(*pts)
    return np.interp(t, xs, ys)

L = np.zeros(N); R = np.zeros(N)

def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR)
    if i >= N: return
    sig = sig[: N - i]
    L[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))

def piano(freq, dur, vel):
    t = np.arange(int((dur + 2.5) * SR)) / SR
    s = np.zeros_like(t)
    for k, a in [(1, 1), (2, .45), (3, .18), (4, .1), (5, .05)]:
        inh = 1 + 0.0004 * k * k
        s += a * np.sin(2 * np.pi * freq * k * inh * t) * np.exp(-t * (1.2 + 0.9 * k))
    att = np.minimum(1, t / 0.008)
    rel = np.where(t > dur, np.exp(-(t - dur) * 3), 1)
    return s * att * rel * vel * 0.18

def pad(freqs, dur):
    t = np.arange(int((dur + 1.5) * SR)) / SR
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            ph = rng.uniform(0, 2 * np.pi)
            # soft saw approx (few harmonics) + vibrato
            vib = 1 + 0.002 * np.sin(2 * np.pi * 5.2 * t + ph)
            for k in range(1, 7):
                s += (1 / k) * np.sin(2 * np.pi * ff * k * vib * t + ph * k)
    env = np.minimum(1, t / 1.2) * np.where(t > dur, np.exp(-(t - dur) * 2.2), 1)
    sos = butter(2, 1800, 'lp', fs=SR, output='sos')
    return sosfilt(sos, s * env) * 0.012

nbars = int(np.ceil(total / BAR)) + 1
for b in range(nbars):
    t0 = b * BAR
    if t0 > total - 2: break
    chord, _ = prog[b % len(prog)]
    I = float(intensity(t0))
    # string pad (enters after hook)
    if t0 >= 6:
        add(pad([midi(n) for n in chord[1:]], BAR), t0, 0.0, I * 1.1)
    # cello root
    if t0 >= 11:
        add(pad([midi(chord[0] - 12)], BAR), t0, -0.2, I * 1.4)
    # felt piano arpeggio: root, 5th, octave, 3rd pattern on 8ths
    notes = [chord[0] + 12, chord[2] + 12, chord[3] + 12, chord[4] + 12, chord[3] + 12, chord[2] + 12, chord[4] + 12, chord[3] + 12]
    for i, n in enumerate(notes):
        if t0 + i * BEAT / 2 > total - 3: break
        v = (0.75 if i % 2 == 0 else 0.55) * (0.8 + 0.25 * rng.random())
        add(piano(midi(n), BEAT * 0.9, v), t0 + i * BEAT / 2 + rng.normal(0, 0.006), 0.25 * np.sin(i), 0.9)
    # melody on top in emotional section
    if 78 <= t0 <= total - 8 and b % 2 == 0:
        mel = [chord[4] + 12, chord[3] + 12, chord[2] + 12]
        for j, n in enumerate(mel):
            add(piano(midi(n), BEAT * 1.6, 0.6), t0 + j * BEAT * 1.33, -0.1, I * 0.7)

# final resolve chord
end_t = total - 6
add(pad([midi(n) for n in [50, 57, 62, 66, 69]], 5), end_t, 0, 0.9)
for n in [62, 66, 69, 74]:
    add(piano(midi(n), 4.5, 0.55), end_t + 0.05 * (n - 62) / 4, 0, 1)

# reverb: synthetic exponentially decaying noise impulse (2.8s)
it = np.arange(int(2.8 * SR)) / SR
for ch in (0, 1):
    ir = rng.normal(0, 1, len(it)) * np.exp(-it * 2.4)
    ir[:int(0.02 * SR)] = 0; ir /= np.abs(ir).sum() / 6
    src = L if ch == 0 else R
    wet = fftconvolve(src, ir)[:N]
    if ch == 0: Lw = 0.62 * src + 0.38 * wet
    else: Rw = 0.62 * src + 0.38 * wet

st = np.stack([Lw, Rw], 1)[: int(total * SR)]
tt = np.arange(len(st)) / SR
g = np.ones(len(st))
for t0, t1, gain in duck:   # smooth ducking under dialogue
    ramp = 0.6
    a = np.clip((tt - (t0 - ramp)) / ramp, 0, 1) * np.clip(((t1 + ramp) - tt) / ramp, 0, 1)
    g = np.minimum(g, 1 - a * (1 - gain))
fade = np.minimum(1, tt / 1.5) * np.minimum(1, (total - tt) / 4.0)
st = st * (g * fade)[:, None]
st /= np.abs(st).max() / 0.7
import wave
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('music ok', len(st) / SR)
