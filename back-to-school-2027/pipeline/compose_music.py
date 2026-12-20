"""Original score composed for this documentary (no third-party music): MIDI written with pretty_midi,
rendered with FluidSynth + FluidR3_GM soundfont (MIT licence). Arc follows the brief:
soft piano -> atmospheric strings -> minimal bed under speech -> build (distribution) -> warm orchestral
climax -> gentle piano resolution. Output: build/music.wav (48 kHz stereo)."""
import os, subprocess, pretty_midi as pm, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BPM = 70.0; BEAT = 60 / BPM; BAR = 4 * BEAT
DUR = 172.0
NB = int(np.ceil(DUR / BAR))
# D major. chord = (bass midi, [chord tones])
C = {"D": (38, [50, 54, 57, 62]), "A/C#": (37, [49, 52, 57, 61]), "Bm": (35, [47, 50, 54, 59]), "G": (31, [43, 47, 50, 55]),
     "D/F#": (30, [42, 50, 54, 57]), "Em": (28, [40, 47, 52, 55]), "A": (33, [45, 49, 52, 57]), "Gmaj7": (31, [43, 47, 50, 54]),
     "Asus": (33, [45, 50, 52, 57])}
PROG_A = ["D", "A/C#", "Bm", "G"]; PROG_B = ["G", "A", "Bm", "D/F#", "Em", "A", "D", "D"]
def chord_at(bar, sec):
    if sec == "climax": return PROG_B[bar % 8]
    if sec == "end": return ["G", "A/C#", "Bm", "G", "Em", "Asus", "D", "D"][bar % 8]
    return PROG_A[bar % 4]
# sections in seconds (aligned to the edit)
SECTIONS = [(0, 10.2, "open"), (10.2, 19.5, "title"), (19.5, 70.0, "speech"), (70.0, 78.0, "build"),
            (78.0, 115.5, "speech2"), (115.5, 142.4, "climax"), (142.4, 151.0, "editorial"), (151.0, DUR, "end")]
def section(t):
    for a, b, n in SECTIONS:
        if a <= t < b: return n
    return "end"

mid = pm.PrettyMIDI(initial_tempo=BPM)
piano = pm.Instrument(0, name="piano"); strings = pm.Instrument(49, name="slow strings"); cello = pm.Instrument(42, name="cello")
horn = pm.Instrument(60, name="horn"); pad = pm.Instrument(89, name="warm pad"); choir = pm.Instrument(52, name="choir")
timp = pm.Instrument(47, name="timpani"); celesta = pm.Instrument(8, name="celesta")
def n(inst, p, s, e, v): inst.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=int(p), start=s, end=e))
MEL_OPEN = [(66, 2), (64, 1), (62, 1), (61, 2), (57, 2), (59, 2), (62, 1), (64, 1), (62, 4)]
MEL_END = [(66, 2), (64, 1), (66, 1), (69, 3), (66, 1), (64, 2), (62, 2), (61, 2), (62, 6)]
mel_t = 0.0
for b in range(NB):
    t0 = b * BAR; sec = section(t0 + 0.01); ch = chord_at(b, sec); bass, tones = C[ch]
    if sec in ("open", "end"):
        vel = 48 if sec == "open" else 52
        for k in range(8):   # gentle broken-chord 8ths
            p = [bass + 12, tones[1], tones[2], tones[3] + 12 if k % 4 == 3 else tones[3], tones[2], tones[1], tones[2], tones[3]][k]
            n(piano, p, t0 + k * BEAT / 2, t0 + k * BEAT / 2 + BEAT * 1.6, vel - (k % 2) * 6)
        n(piano, bass, t0, t0 + BAR, vel - 4)
        if sec == "end": n(strings, bass + 12, t0, t0 + BAR, 40); [n(strings, x, t0, t0 + BAR, 34) for x in tones[1:]]
    elif sec == "title":
        for k in range(4): n(piano, tones[k % 4] + 12, t0 + k * BEAT, t0 + k * BEAT + BEAT * 2, 44)
        n(piano, bass, t0, t0 + BAR, 44)
        for x in [bass + 12] + tones: n(strings, x, t0, t0 + BAR + 0.05, 58)
        n(celesta, tones[3] + 24, t0 + BEAT * 2.5, t0 + BEAT * 3.5, 30)
    elif sec in ("speech", "speech2"):
        lvl = 0 if sec == "speech" else 6
        n(piano, bass + 12, t0, t0 + BAR, 36 + lvl); n(piano, tones[2] + 12, t0 + BEAT * 2, t0 + BAR, 30 + lvl)
        for x in tones: n(pad, x, t0, t0 + BAR + 0.05, 40 + lvl)
        n(strings, bass + 12, t0, t0 + BAR + 0.05, 34 + lvl)
    elif sec == "build":
        for k in range(8):
            p = [bass + 12, tones[1], tones[2], tones[3], tones[2] + 12, tones[3], tones[2], tones[1]][k]
            n(piano, p, t0 + k * BEAT / 2, t0 + k * BEAT / 2 + BEAT, 50 + k * 2)
        for x in [bass + 12] + tones: n(strings, x, t0, t0 + BAR + 0.05, 62)
        n(cello, bass + 12, t0, t0 + BAR, 60)
    elif sec in ("climax", "editorial"):
        prog = (t0 - 115.5) / (142.4 - 115.5) if sec == "climax" else 1.0
        v = 52 + 34 * min(1, prog) if sec == "climax" else 74
        for k in range(8):
            p = [bass + 12, tones[1], tones[2], tones[3], tones[3] + 12, tones[2] + 12, tones[3], tones[2]][k]
            n(piano, p, t0 + k * BEAT / 2, t0 + k * BEAT / 2 + BEAT, 46 + 16 * min(1, prog))
        for x in [bass + 12] + tones + [tones[3] + 12]: n(strings, x, t0, t0 + BAR + 0.05, v)
        n(cello, bass, t0, t0 + BAR, v); n(cello, bass + 12, t0 + BEAT * 2, t0 + BAR, v - 8)
        if prog > 0.3: n(horn, tones[1] + 12, t0, t0 + BAR, v - 16); n(horn, tones[2] + 12, t0, t0 + BAR, v - 20)
        if prog > 0.55: [n(choir, x + 12, t0, t0 + BAR, v - 30) for x in tones[1:]]
        if sec == "climax" and prog > 0.45: n(timp, bass + 12 if bass + 12 < 50 else bass, t0, t0 + 0.6, 40 + 30 * prog)
# melodies
def melody(mel, start, inst, vel):
    t = start
    for p, beats in mel:
        n(inst, p + 12, t, t + beats * BEAT * 0.98, vel); t += beats * BEAT
melody(MEL_OPEN, 0 * BAR + BEAT * 0, piano, 58)
melody(MEL_OPEN, BAR * np.ceil(116.0 / BAR), strings, 70)
melody(MEL_END, BAR * np.ceil(151.0 / BAR), piano, 60)
# expression: fade-in strings in title, fade everything to 0 at the end
for inst in (piano, strings, cello, horn, pad, choir, celesta, timp): mid.instruments.append(inst)
for inst in mid.instruments:
    inst.control_changes.append(pm.ControlChange(91, 90, 0))   # reverb send
    inst.control_changes.append(pm.ControlChange(7, 100, 0))
os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
midp = os.path.join(ROOT, "build", "score.mid"); mid.write(midp)
wav = os.path.join(ROOT, "build", "music_raw.wav")
subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "48000", "-R", "1", "-C", "1", "-F", wav,
                "/usr/share/sounds/sf2/FluidR3_GM.sf2", midp], check=True, capture_output=True)
# master: gentle hall reverb tail + fades, cut to DUR
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af",
                f"aecho=0.8:0.5:60|110:0.25|0.18,highpass=f=35,equalizer=f=3500:t=q:w=1:g=-2,afade=t=in:d=1.0,afade=t=out:st={DUR-6}:d=6,atrim=0:{DUR}",
                "-ar", "48000", "-ac", "2", os.path.join(ROOT, "build", "music.wav")], check=True)
print("music ok", NB, "bars")
