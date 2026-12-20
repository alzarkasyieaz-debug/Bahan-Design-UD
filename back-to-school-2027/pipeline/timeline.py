"""Editing timeline (EDL) — Langkah Pertama Menuju Impian (Sumbangan Kembali Ke Sekolah 2027).
All source times were taken from the real recordings (FFprobe + faster-whisper word timestamps).
Run: python3 pipeline/timeline.py  -> writes data/timeline.json (used by every other step and by Remotion).
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("MEDIA_DIR", "/home/user/media_src/BTS Parit")
FPS = 30

SOURCES = {
  "SP":  "Ucapan YB .mp4",            # full speech, portrait 2160x3840
  "TK":  "Terima Kasih YB.MOV",       # landscape 3840x2160, crowd: "Terima kasih YB!"
  "A6270": "IMG_6270.MOV",            # audience during speech (synced: t0 = SP 61.59s)
  "A6231": "B-Roll/IMG_6231.MOV", "A6232": "B-Roll/IMG_6232.MOV", "A6255": "B-Roll/IMG_6255.MOV",
  "A6254": "B-Roll/IMG_6254.MOV", "H6253": "B-Roll/IMG_6253.MOV", "H6266": "B-Roll/IMG_6266.MOV",
  "H6269": "B-Roll/IMG_6269.MOV", "V6258": "B-Roll/IMG_6258.MOV", "V6265": "B-Roll/IMG_6265.MOV",
  "V6281": "IMG_6281.MOV", "Y6246": "IMG_6246.MOV",
  "R0802": "B-Roll/VID_20261220_140802.mp4", "R0821": "B-Roll/VID_20261220_140821.mp4",
  "D1": "B-Roll/VID_20261220_152757.mp4", "D2": "B-Roll/VID_20261220_153052.mp4", "D3": "B-Roll/VID_20261220_152135.mp4",
}

# ---- Speech blocks: list of (src_in, src_out) inside "Ucapan YB .mp4", placed back-to-back at `at` (output s)
BLOCKS = [
  dict(id="B1", at=19.0,  theme="Meraikan anak-anak",      parts=[(58.48, 71.61)]),
  dict(id="B2", at=32.6,  theme="Kasih sayang & didikan",  parts=[(75.38, 88.71)]),
  dict(id="B3", at=46.2,  theme="Adab: pemberian terbaik", parts=[(88.50, 91.40), (97.48, 118.05)]),
  dict(id="B4", at=78.0,  theme="Sasarkan kecemerlangan",  parts=[(268.15, 277.84)]),
  dict(id="B5", at=88.3,  theme="Contoh kejayaan di Parit",parts=[(299.23, 300.68), (301.95, 312.27), (316.97, 323.37)]),
  dict(id="B6", at=106.6, theme="Selamat kembali ke sekolah", parts=[(324.77, 327.40), (329.30, 331.30), (331.85, 336.14)]),
  dict(id="B7", at=115.6, theme="Harapan & masa depan",    parts=[(379.64, 385.50), (387.60, 391.09), (391.50, 397.36), (405.96, 411.22), (411.70, 414.20), (414.88, 417.56)]),
  dict(id="B8", at=151.0, theme="Penutup ucapan",          parts=[(546.92, 554.66)]),
]

def block_map():
    """Return list of (out_start, out_end, src_start) speech pieces."""
    pieces = []
    for b in BLOCKS:
        t = b["at"]
        for (a, z) in b["parts"]:
            pieces.append(dict(block=b["id"], out_in=round(t, 3), out_out=round(t + z - a, 3), src_in=a, src_out=z))
            t += z - a
        b["end"] = round(t, 3)
    return pieces

PIECES = block_map()

def sp_src(t_out):
    for p in PIECES:
        if p["out_in"] - 1e-6 <= t_out <= p["out_out"] + 1e-6:
            return p["src_in"] + (t_out - p["out_in"])
    raise ValueError(f"A-roll at {t_out} is not inside a speech piece")

def aroll_src(t0, t1, slack=2.5):
    """A-roll picture must stay inside ONE continuous speech piece (no jump cut). It may start up to
    `slack` s before its voice (silent lead-in) or run up to `slack` s after it (L-cut tail)."""
    for p in PIECES:
        if p["out_in"] - slack <= t0 < p["out_out"] and t1 <= p["out_out"] + slack:
            return p["src_in"] + (t0 - p["out_in"])
    raise ValueError(f"A-roll {t0}-{t1} crosses a speech cut")

def out_of_src(src):
    for p in PIECES:
        if p["src_in"] - 1e-6 <= src <= p["src_out"] + 1e-6:
            return round(p["out_in"] + (src - p["src_in"]), 3)
    return None

# ---- Video shots. kind: video|photo|aroll|sync6270.  cy = top of 16:9 crop window as fraction of portrait height.
# move: push | pull | left | right | none (digital camera move applied in Remotion).  speed <1 = slow motion.
S = []
def shot(t0, t1, kind, src=None, tin=0.0, speed=1.0, cy=None, move="push", note="", fx=None):
    S.append(dict(t0=t0, t1=t1, kind=kind, src=src, tin=tin, speed=speed, cy=cy, move=move, note=note, fx=fx or []))

# 1. OPENING HOOK
shot(0.0, 3.2,  "video", "TK", 0.30, 1.0, None, "push", "Hook: original crowd 'Satu, dua, tiga... Terima kasih YB!'")
shot(3.2, 6.6,  "video", "TK", 3.45, 0.5, None, "push", "Slow-motion continuation of audience after the shout", ["slowmo"])
shot(6.6, 10.2, "video", "A6231", 0.20, 0.6, 0.47, "push", "Child & father in audience (faces to camera)", ["slowmo"])
# 2. TITLE SEQUENCE (venue, preparation, participants)
shot(10.2, 12.9, "photo", "IMG_6222.JPG", None, 1.0, None, "right", "Registration: children and parents queueing (faces to camera)")
shot(12.9, 15.4, "video", "V6281", 4.2, 1.0, 0.30, "push", "Rows of school bags ready, guests seated")
shot(15.4, 19.9, "video", "H6269", 11.0, 1.0, 0.45, "left",  "Full hall - beneficiaries and parents")
# 3. SPEECH B1 (J-cut: YB voice starts 19.0 over hall)
shot(19.9, 25.2, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll YB + lower third")
shot(25.2, 28.6, "sync6270", "A6270", None, 1.0, 0.40, "right", "Audience listening (synced to speech)")
shot(28.6, 32.4, "video", "A6255", 6.5, 1.0, 0.50, "push", "Mothers and children listening")
# 4. SPEECH B2 — kasih sayang, didikan, adab
shot(32.4, 36.0, "video", "A6270", 8.5, 1.0, 0.42, "left", "Parents and children in audience")
shot(36.0, 40.0, "photo", "IMG_6363.JPG", None, 1.0, None, "push", "Father carrying daughter receiving bag")
shot(40.0, 43.4, "video", "D1", 66.0, 1.0, -1, "push", "Boy with hat, mother beside him, receiving bag")
shot(43.4, 46.0, "photo", "IMG_6352.JPG", None, 1.0, None, "push", "Mother and son receiving bag from YB")
shot(46.0, 49.28, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll: 'Nabi SAW bersabda'")
# 5. SPEECH B3 — maksud hadis: adab yang mulia
shot(49.28, 53.2, "video", "D2", 141.0, 1.0, -1, "push", "Mother and son receiving bag")
shot(53.2, 56.8, "photo", "IMG_6403.JPG", None, 1.0, None, "push", "Mother and son with bag")
shot(56.8, 60.2, "video", "D1", 104.5, 1.0, -1, "push", "Mother with son in red")
shot(60.2, 63.4, "photo", "IMG_6411.JPG", None, 1.0, None, "left", "Mother and daughters")
shot(63.4, 70.6, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll: 'pemberian yang terbaik'")
# 6. DISTRIBUTION INTERLUDE (+ counter)
shot(70.6, 72.8, "video", "D2", 16.0, 1.0, -1, "push", "Boy in yellow receiving bag")
shot(72.8, 74.9, "video", "D1", 17.0, 1.0, -1, "push", "Young girl receiving bag")
shot(74.9, 76.8, "video", "D2", 41.0, 1.0, -1, "push", "Father and son")
shot(76.8, 78.6, "photo", "IMG_6458.JPG", None, 1.0, None, "push", "Family photo with bag")
# 7. SPEECH B4 — sasarkan kecemerlangan
shot(78.6, 83.4, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll: 'belajarlah sampai jadi pakar, sampai cemerlang'")
shot(83.4, 88.1, "video", "A6255", 14.0, 0.75, 0.48, "right", "Children in audience", ["slowmo"])
# 8. SPEECH B5 — contoh kejayaan
shot(88.1, 91.4, "video", "H6266", 0.3, 1.0, 0.45, "right", "Hall full of families")
shot(91.4, 95.8, "video", "A6231", 3.0, 1.0, 0.47, "push", "Children and parents listening")
shot(95.8, 100.07, "video", "A6254", 2.0, 1.0, 0.50, "left", "Audience")
shot(100.07, 106.6, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll: 'kita pun boleh berjaya'")
# 9. SPEECH B6 — selamat kembali ke sekolah
shot(106.6, 110.2, "video", "D1", 72.0, 1.0, -1, "push", "Boy with hat and mother, smiling")
shot(110.2, 113.4, "video", "D1", 6.5, 1.0, -1, "push", "Girl receiving bag")
shot(113.4, 116.2, "photo", "IMG_6390.JPG", None, 1.0, None, "push", "Children with bags")
# 10. CLIMAX B7
shot(116.2, 121.5, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll: 'besarlah harapan saya'")
shot(121.5, 125.1, "video", "D2", 212.5, 0.7, -1, "push", "Father carrying daughter", ["slowmo"])
shot(125.1, 130.2, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll: 'pecahkan tradisi keluarga kita'")
shot(130.2, 133.6, "video", "D1", 132.0, 1.0, -1, "push", "Boy in black receiving bag")
shot(133.6, 136.8, "photo", "IMG_6445.JPG", None, 1.0, None, "push", "Father, child and YB")
shot(136.8, 139.8, "video", "D2", 120.0, 1.0, -1, "push", "Mother and son receiving bag")
shot(139.8, 142.6, "photo", "IMG_6449.JPG", None, 1.0, None, "left", "Family with bag")
# 11. EDITORIAL MESSAGE (silence + music)
shot(142.6, 146.8, "video", "D2", 17.0, 0.5, -1, "push", "Slow motion: boy in yellow & mother", ["slowmo"])
shot(146.8, 151.0, "photo", "IMG_6457.JPG", None, 1.0, None, "pull", "Family with YB")
# 12. ENDING B8
shot(151.0, 155.2, "aroll", "SP", None, 1.0, 0.085, "push", "A-roll: 'kejayaan dan kecemerlangan kepada anak-anak'")
shot(155.2, 158.8, "photo", "IMG_6350.JPG", None, 1.0, None, "push", "Child receiving bag from YB")
# 13. CLOSING
shot(158.8, 162.0, "photo", "IMG_6425.JPG", None, 1.0, None, "push", "Closing montage")
shot(162.0, 165.0, "photo", "IMG_6428.JPG", None, 1.0, None, "push", "Closing montage")
shot(165.0, 169.0, "video", "TK", 0.90, 1.0, None, "pull", "Reprise: 'Terima kasih YB!'")
DURATION = 170.0

def build():
    for s in S:
        if s["kind"] == "aroll":
            s["tin"] = round(aroll_src(s["t0"], s["t1"]), 3)
        if s["kind"] == "sync6270":
            s["tin"] = round(sp_src(s["t0"]) - 61.59, 3)
    for a, b in zip(S, S[1:]):
        assert abs(a["t1"] - b["t0"]) < 1e-6, (a, b)
    return S

if __name__ == "__main__":
    shots = build()
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    json.dump(dict(fps=FPS, duration=DURATION, sources=SOURCES, blocks=BLOCKS, pieces=PIECES, shots=shots),
              open(os.path.join(ROOT, "data", "timeline_base.json"), "w"), ensure_ascii=False, indent=1)
    for b in BLOCKS: print(b["id"], b["at"], "->", b["end"])
    print(len(shots), "shots")
