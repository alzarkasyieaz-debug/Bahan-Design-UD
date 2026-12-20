"""Audio post: YB's original voice is the primary element (no cloning / no synthesis).
1) speech pieces cut from the original recording, cleaned (HPF, FFT denoise, EQ, compression, de-ess),
   placed on the timeline with short crossfades;  2) authentic programme sound (crowd "Terima kasih YB!",
   hall ambience — recordings where children's names are read aloud are NOT used, for privacy);
3) original score with automatic ducking under speech;  4) loudness to -14 LUFS / -1 dBTP (2-pass loudnorm).
Output: build/mix.wav"""
import json, os, subprocess, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("MEDIA_DIR", "/home/user/media_src/BTS Parit")
TL = json.load(open(os.path.join(ROOT, "data", "timeline_base.json")))
SR = 48000; DUR = TL["duration"]; N = int(DUR * SR)
B = os.path.join(ROOT, "build")

def load(path, ss=0.0, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}"] + (["-t", f"{t:.3f}"] if t else []) + ["-i", path]
    if af: cmd += ["-af", af]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).reshape(-1, 2).copy()

def place(bus, x, t, gain=1.0, fin=0.02, fout=0.02):
    i = int(round(t * SR)); x = x * gain
    a, b = int(fin * SR), int(fout * SR)
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None]
    j = min(N, i + len(x)); bus[i:j] += x[: j - i]

VOICE = ("highpass=f=85,lowpass=f=14000,afftdn=nf=-28:nr=10:tn=1,"
         "equalizer=f=220:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=2.5,equalizer=f=7200:t=q:w=2:g=-1.5,"
         "acompressor=threshold=-20dB:ratio=3:attack=8:release=180:makeup=2,"
         "deesser=i=0.35,alimiter=limit=0.89:level=false")
sp_path = os.path.join(SRC, TL["sources"]["SP"])
# process the whole speech region once (keeps denoise statistics stable), then slice
speech_full = load(sp_path, 0, None, VOICE + ",pan=stereo|c0=c0+c1|c1=c0+c1,volume=0.5")
voice = np.zeros((N, 2), np.float32); vmask = np.zeros(N, np.float32)
for p in TL["pieces"]:
    a, z = int(p["src_in"] * SR), int(p["src_out"] * SR)
    place(voice, speech_full[a:z].copy(), p["out_in"], 1.0, 0.03, 0.05)
    vmask[int(p["out_in"] * SR): int(p["out_out"] * SR)] = 1

amb = np.zeros((N, 2), np.float32)
tk = os.path.join(SRC, TL["sources"]["TK"])
NAT = "highpass=f=70,afftdn=nf=-30,acompressor=threshold=-18dB:ratio=2.5:makeup=1.5"
place(amb, load(tk, 0.30, 4.2, NAT), 0.0, 1.0, 0.01, 0.5)            # hook: crowd count-in + "Terima kasih YB!"
place(amb, load(tk, 0.90, 4.6, NAT), 165.0, 0.95, 0.05, 1.2)        # reprise at the end
hall = os.path.join(SRC, "B-Roll/IMG_6266.MOV"); hall2 = os.path.join(SRC, "B-Roll/IMG_6255.MOV")
room = np.concatenate([load(hall, 0, 7.3, NAT), load(hall2, 0, 23.0, NAT)])
for t0, t1, g in [(10.2, 19.6, 0.22), (70.4, 78.4, 0.30), (142.4, 151.2, 0.16), (158.8, 165.2, 0.16)]:
    seg = room[: int((t1 - t0) * SR)].copy(); place(amb, seg, t0, g, 0.8, 0.8)

# MUSIC_FILE: optional licensed track supplied by the client (replaces the original score);
# MUSIC_OFFSET: seconds into that track where the video starts.
MF = os.environ.get("MUSIC_FILE")
music = load(MF, float(os.environ.get("MUSIC_OFFSET", "0"))) if MF else load(os.path.join(B, "music.wav"))
if MF: music[: int(0.5 * SR)] *= np.linspace(0, 1, int(0.5 * SR))[:, None]
music = np.pad(music, ((0, max(0, N - len(music))), (0, 0)))[:N]
# automatic music levelling + ducking: measure the score's own level (3 s RMS) and steer it toward a target
# curve: close to the voice level where the edit breathes, ~17 dB under YB's voice while he speaks
# (~13 dB during the climax). 0.35 s attack / 0.8 s release on the speech mask.
ds = 480; mm = vmask[::ds]; e = np.zeros_like(mm); c = 0.0
for i, v in enumerate(mm):
    c = min(v, c + ds / (0.35 * SR)) if v > c else max(v, c - ds / (0.8 * SR)); e[i] = c
def rms_db(x, win):
    p = (x ** 2).mean(1)[: len(x) // ds * ds].reshape(-1, ds).mean(1)
    k = np.ones(win) / win; return 10 * np.log10(np.convolve(p, k, "same") + 1e-12)
vref = 10 * np.log10(((voice[vmask > 0] ** 2).mean()) + 1e-12)
L = rms_db(music, int(3.0 * SR / ds))
tt = np.arange(len(L)) * ds / SR
free = np.full(len(L), vref - 5.0)                         # music-only moments
free[(tt >= 70.4) & (tt < 78.4)] = vref - 3.5              # distribution build-up
free[(tt >= 142.4) & (tt < 151.0)] = vref - 3.0            # emotional peak (editorial lines)
under = np.where((tt >= 115.5) & (tt < 142.4), vref - 13.0, vref - 17.0)
T = free * (1 - e[: len(L)]) + under * e[: len(L)]
g = np.clip(T - L, -30, 24)
g = np.convolve(g, np.ones(100) / 100, "same")             # 1 s smoothing of the gain curve
gain = np.repeat(10 ** (g / 20), ds)[:N]; gain = np.pad(gain, (0, N - len(gain)), "edge")
music *= gain[:, None]
mix = voice * 1.0 + amb * 0.9 + music
mix[int(169.4 * SR):] *= np.linspace(1, 0, N - int(169.4 * SR))[:, None]
raw = os.path.join(B, "mix_raw.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", raw],
               input=mix.astype(np.float32).tobytes(), check=True)
# 2-pass loudnorm to -14 LUFS, -1 dBTP
out = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
js = json.loads(out[out.rindex("{"):out.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.85:level=false")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", "-c:a", "pcm_s16le", os.path.join(B, "mix.wav")], check=True)
# also export the isolated voice track (for transcription QA)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-ac", "1", "-ar", "16000",
                os.path.join(B, "voice_only_16k.wav")], input=voice.astype(np.float32).tobytes(), check=True)
print("audio ok")
