"""Jana runut bunyi showreel (bebas royalti, disintesis sepenuhnya dalam kod).
Pad sinematik + denyut teknologi + whoosh setiap peralihan + impak sinematik.
Guna: python3 tools/generate_audio.py video/soundtrack.wav"""
import sys, wave, numpy as np
SR = 44100
DUR = [9, 10, 10, 11, 9, 10, 11, 10, 9, 9, 9, 12]   # sama dengan data-rdur (saat)
T = sum(DUR); n = int(SR * T); t = np.arange(n) / SR
rng = np.random.default_rng(2026)

def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y

# --- pad: kord Am(add9) -> F -> C -> G mengikut babak, gelombang lembut berlapis
chords = [[110, 164.81, 220, 246.94], [87.31, 130.81, 174.61, 220], [130.81, 196, 261.63, 329.63], [98, 146.83, 196, 246.94]]
pad = np.zeros(n)
starts = np.cumsum([0] + DUR)
for k in range(len(DUR)):
    a, b = int(starts[k] * SR), int(min(T, starts[k + 1] + 1.5) * SR)
    seg = t[a:b] - starts[k]; ch = chords[(k // 3) % 4]
    env = np.minimum(1, seg / 1.5) * np.minimum(1, np.maximum(0, (b / SR - starts[k] - seg) / 1.5))
    s = sum(np.sin(2 * np.pi * f * seg + 0.3 * np.sin(2 * np.pi * 0.2 * seg)) * (0.5 if f < 150 else 0.25) for f in ch)
    s += 0.12 * np.sin(2 * np.pi * ch[0] * 2.003 * seg)
    pad[a:b] += s * env
pad *= 0.10 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.05 * t))

# --- bass sub & denyut teknologi
bass = 0.16 * np.sin(2 * np.pi * 55 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t) ** 2)
pulse = np.zeros(n)
for beat in np.arange(9.0, T - 6, 0.5):            # denyut lembut 120 bpm selepas babak 1
    i = int(beat * SR); L = int(0.12 * SR); e = np.exp(-np.arange(L) / (0.02 * SR))
    pulse[i:i + L] += 0.05 * np.sin(2 * np.pi * 1760 * np.arange(L) / SR) * e * (1 if int(beat * 2) % 4 == 0 else .45)

# --- whoosh peralihan & impak
fx = np.zeros(n)
noise = lowpass(rng.standard_normal(int(1.4 * SR)), 2500)
for k, s0 in enumerate(starts[1:-1]):
    i = int((s0 - 0.8) * SR); L = len(noise); x = np.arange(L) / L
    env = np.sin(np.pi * x) ** 2
    fx[i:i + L] += 0.5 * noise * env * (0.4 + x)
def impact(at, vol=0.7):
    i = int(at * SR); L = int(2.5 * SR); tt = np.arange(L) / SR
    f = 32 + 70 * np.exp(-tt * 3)
    fx[i:i + L] += vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6)
impact(1.2, .5); impact(4.4, .4); impact(starts[1] + .3, .6); impact(starts[10] + .4, .8); impact(starts[11] + .5, .5)

mix = pad + bass + pulse + fx
fade = np.minimum(1, t / 1.5) * np.minimum(1, (T - t) / 3.0)
mix *= fade; mix /= np.max(np.abs(mix)) * 1.12
st = np.stack([mix, np.roll(mix, int(0.012 * SR)) * 0.96], 1)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'soundtrack.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok', T, 's')
