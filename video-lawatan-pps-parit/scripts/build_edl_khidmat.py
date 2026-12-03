#!/usr/bin/env python3
"""Bina src/data/edl-khidmat.json (4 minit, ucapan PENUH YB sebagai suara latar + syot ke kamera).
Masa ucapan diikat pada transkrip sebenar; ucapan hanya dipecah pada jeda senyap (tiada perkataan dibuang)."""
import json, os, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(ROOT, "raw", "khidmat")
T = json.load(open(os.path.join(ROOT, "src/data/transcript-khidmat.json")))
W = []
for s in T:
    for a, b, w in s["words"]:
        w = w.strip()
        if W and (w.startswith("-") or w.startswith("'")):
            W[-1] = (W[-1][0], b, W[-1][2] + w)  # gabung "Mudah -mudahan"
        else:
            W.append((a, b, w))

SEGS = [  # in/out = masa dalam video ucapan (v01), at = kedudukan dalam video akhir
    {"in": 0.0, "out": 39.1, "at": 9.0},
    {"in": 39.1, "out": 109.8, "at": 50.1},
    {"in": 109.8, "out": 146.8, "at": 122.8},
    {"in": 146.8, "out": 197.4, "at": 162.8},
]
def o(m):  # masa ucapan -> masa output
    for s in SEGS:
        if s["in"] - 0.01 <= m <= s["out"] + 0.01:
            return round(m - s["in"] + s["at"], 2)
    raise ValueError(m)
def wt(word, after=0.0, end=False):
    for t, e, w in W:
        if w.strip(".,").lower() == word.lower() and t >= after:
            return o(e if end else t)
    raise KeyError(word)

M = "master"
# (id, src, srcIn, speed, durasi, fx, nota)  -- dimasukkan berturutan dari t=0
SEQ = [
    ("H1", "v06.mp4", 0.0, 0.7, 4.5, "hook", "Ketibaan di perkarangan SK Kota Baru bersama sukarelawan"),
    ("H2", "v16.mp4", 0.0, 0.7, 4.5, "hook", "YB melangkah di koridor sekolah"),
    ("M1", M, 0.0, 1, 7.0, None, "YB ke kamera: salam & 'Petang ini Khidmat Malaysia di SK Kota Baru'"),
    ("B01", "v02.mp4", 0.0, 1.0, 5.2, None, "Dewan PPS: mangsa & petugas (SK Kota Baru, Kampar)"),
    ("B02", "v13.mp4", 0.0, 0.9, 5.8, None, "Papan maklumat mangsa PPS (34 mangsa, 14 keluarga)"),
    ("B03", "v02.mp4", 6.0, 0.9, 4.0, None, "YB mendengar penerangan petugas di dewan"),
    ("B04", "v17.mp4", 0.0, 0.9, 5.6, None, "Keluarga mangsa masuk ke bilik darjah PPS membawa barang"),
    ("M2", M, 27.6, 1, 6.4, None, "YB ke kamera: nasihat kepada semua yang terlibat dengan banjir"),
    ("B05", "v12.mp4", 0.0, 0.85, 4.6, "soft", "YB tersenyum menyapa mangsa"),
    ("B06", "v18.mp4", 0.0, 0.7, 2.5, "soft", "Ruang emosi: YB di bilik khemah NADMA"),
    ("B07", "v10.mp4", 0.0, 1.0, 5.9, None, "Taklimat di papan maklumat PPS (ikut arahan)"),
    ("B08", "v09.mp4", 0.0, 1.0, 6.0, None, "YB bersama petugas di dewan PPS"),
    ("B09", "v19.mp4", 0.0, 0.9, 5.0, None, "Sukarelawan & YB di bilik khemah mangsa"),
    ("B10", "v02.mp4", 10.5, 1.0, 6.4, None, "YB berbual dengan penduduk di dewan (14 keluarga)"),
    ("M3", M, 62.4, 1, 7.2, None, "YB ke kamera: 'Yang pentingnya kita kena selamat'"),
    ("B11", "v08.mp4", 0.0, 1.0, 5.4, None, "Penduduk menceritakan keadaan kepada YB"),
    ("B12", "v08.mp4", 5.5, 1.0, 5.0, None, "YB mendengar dengan teliti"),
    ("B13", "v15.mp4", 0.0, 1.0, 5.4, None, "YB bersama warga emas di dewan"),
    ("B14", "v20.mp4", 0.0, 0.9, 5.1, None, "Meja makan PPS (kebersihan makanan)"),
    ("B15", "v21.mp4", 0.0, 0.9, 3.8, None, "YB bersama petugas di meja makan"),
    ("B16", "v05.mp4", 0.0, 0.75, 7.9, "soft", "Bilik khemah mangsa - tempat tidur sementara (slow-mo)"),
    ("B17", "v12.mp4", 4.2, 0.8, 3.8, "soft", "Mangsa membawa bekalan di khemah NADMA"),
    ("B18", "v14.mp4", 3.6, 0.9, 3.8, None, "YB menyerahkan bekalan kepada penduduk"),
    ("P1", "p18.jpg", 0.0, 1, 3.7, "soft", "Foto: penyerahan bekalan makanan di khemah NADMA"),
    ("B19", "v11.mp4", 0.0, 1.0, 5.5, None, "YB bersalaman & berterima kasih kepada petugas"),
    ("B20", "v04.mp4", 0.0, 1.0, 5.0, None, "Barisan petugas agensi di PPS"),
    ("B21", "v04.mp4", 5.5, 1.0, 5.0, None, "Petugas agensi & sukarelawan"),
    ("B22", "v03.mp4", 0.0, 1.0, 5.5, None, "YB berbincang dengan pihak sekolah"),
    ("B23", "v03.mp4", 6.0, 1.0, 5.1, None, "Perbincangan bersama pihak sekolah"),
    ("P2", "p05.jpg", 0.0, 1, 2.1, "soft", "Foto: YB bersama mangsa banjir"),
    ("M4", M, 139.7, 1, 3.8, None, "YB ke kamera: 'Saya mohon supaya kita bersabarlah'"),
    ("B24", "v05.mp4", 7.0, 0.75, 6.3, "soft", "Ruang emosi: petugas di bilik khemah mangsa (slow-mo)"),
    ("B25", "v06.mp4", 4.0, 0.85, 6.4, None, "YB bersama sukarelawan di perkarangan sekolah"),
    ("M5", M, 153.2, 1, 5.5, None, "YB ke kamera: memohon pihak berkuasa mencari jalan"),
    ("B26", "v16.mp4", 3.6, 1.0, 2.4, None, "Meninjau kawasan sekolah"),
    ("P3", "p01.jpg", 0.0, 1, 3.9, None, "Foto: YB bersama pegawai & penduduk"),
    ("B27", "v07.mp4", 0.0, 1.0, 5.0, None, "YB menulis catatan dalam buku pelawat"),
    ("B28", "v22.mp4", 0.0, 0.65, 4.3, "soft", "Catatan buku pelawat (slow-mo)"),
    ("B29", "v10.mp4", 6.4, 0.9, 3.0, None, "Papan maklumat PPS"),
    ("B30", "v14.mp4", 0.0, 1.0, 3.6, None, "Sukarelawan membawa bekalan"),
    ("P4", "p17.jpg", 0.0, 1, 3.5, "soft", "Foto: YB mendengar luahan penduduk"),
    ("B31", "v02.mp4", 17.2, 0.95, 3.4, "soft", "Mangsa di dewan PPS"),
    ("B32", "v18.mp4", 2.2, 0.9, 3.4, None, "YB di bilik khemah NADMA"),
    ("P5", "p09.jpg", 0.0, 1, 2.1, None, "Foto: YB bersama petugas APM & penduduk"),
    ("M6", M, 193.3, 1, 4.1, None, "YB ke kamera: 'Terima kasih. Assalamualaikum'"),
    ("R1", "v11.mp4", 5.8, 0.7, 3.6, "soft", "Montaj: salam mesra (slow-mo)"),
    ("R2", "v03.mp4", 11.6, 0.8, 4.0, "soft", "Montaj: perbualan mesra (slow-mo)"),
    ("R3", "v09.mp4", 6.5, 0.75, 4.0, "soft", "Montaj: YB bersama petugas di dewan (slow-mo)"),
    ("P6", "p20.jpg", 0.0, 1, 3.4, "soft", "Foto: YB mendengar penduduk"),
    ("L", "v02.mp4", 0.0, 0.5, 11.6, "soft", "Penutup: dewan PPS SK Kota Baru (slow-mo)"),
]
CROP = {"P6": 0.55, "P1": 0.42, "P2": 0.5, "P3": 0.62, "P4": 0.3, "P5": 0.25}
STAB = {"H2", "B26", "L"}

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(RAW, f)]))

clips, t = [], 0.0
for cid, src, sin, sp, d, fx, note in SEQ:
    c = {"id": cid, "src": src, "srcIn": sin, "speed": sp, "start": round(t, 2), "end": round(t + d, 2), "note": note}
    if fx: c["fx"] = fx
    if cid in STAB: c["stab"] = True
    if cid in CROP: c["cropX"] = CROP[cid]
    if cid == "L": c["last"] = True
    if src == M:
        m0 = sin; m1 = sin + d
        assert abs(o(m0) - t) < 0.05, (cid, o(m0), t)  # syot kamera selari dengan suara
        c["zoom"] = [1.02, 1.1]
    elif not src.endswith(".jpg"):
        need = sin + (d + (0 if cid == "L" else 0.5)) * sp
        assert need <= dur(src) + 0.02, (cid, src, need, dur(src))
    clips.append(c); t += d
assert abs(t - 240) < 0.01, t
mclips = [c for c in clips if c["src"] == M]

kp = [
    {"from": wt("34") - 0.1, "to": wt("14") - 0.1, "big": "34", "small": "MANGSA", "count": True},
    {"from": wt("14") - 0.1, "to": wt("Dikatakan") + 0.6, "big": "14", "small": "KELUARGA", "count": True},
    {"from": wt("memastikan") - 0.1, "to": wt("kesihatan", end=True) + 0.9, "lines": ["KESELAMATAN", "& KESIHATAN"]},
    {"from": wt("ikut", 41) - 0.1, "to": wt("berkenaan", 43, end=True) + 0.8, "lines": ["IKUT ARAHAN", "PIHAK BERKENAAN"]},
    {"from": wt("2") - 0.1, "to": wt("banjir", 57, end=True) + 0.6, "lines": ["2 MINGGU", "DATANG LAGI BANJIR"]},
    {"from": wt("elakkan", 69) - 0.1, "to": wt("air", 70, end=True) + 1.0, "lines": ["ELAKKAN", "MERANDUK AIR"]},
    {"from": wt("kebersihan") - 0.3, "to": wt("sebagainya", 89, end=True) + 0.6, "lines": ["KEBERSIHAN", "MAKANAN"]},
    {"from": wt("Mudah-mudahan") - 0.1, "to": wt("ini", 150, end=True) + 0.5, "lines": ["MUDAH-MUDAHAN", "ADA HIKMAH"]},
    {"from": wt("tebatan") - 0.6, "to": wt("lancar", end=True) + 0.8, "lines": ["BUAT TEBATAN BANJIR", "PASTIKAN SALIRAN LANCAR"]},
    {"from": wt("simpatilah") - 0.5, "to": wt("banjir", 185, end=True) + 0.4, "lines": ["KITA SIMPATILAH", "KITA KASIHANLAH"]},
    {"from": wt("tindakan") - 0.2, "to": 209.15, "lines": ["AMBIL TINDAKAN", "SEGERA"]},
]
for k in kp:
    k["from"], k["to"] = round(k["from"], 2), round(k["to"], 2)
# Elak bertindih dengan syot kamera YB (tipografi besar hanya atas B-roll) -> cuma amaran
for k in kp:
    for c in mclips:
        if k["from"] < c["end"] and k["to"] > c["start"]:
            print("nota: kata kunci atas syot kamera", k.get("lines") or k["big"], c["id"])

doa = [156.6, 162.6]  # selepas syot kamera M4 (YB menyebut "bersabarlah")
G = {
    "hook": "asal", "hookA": [0.6, 4.4], "hookB": [4.5, 8.7], "hookEnd": 9.0,
    "lowerThird": [9.6, 15.6], "location": [16.2, 21.0],
    "locationText": ["PPS SK KOTA BARU", "KAMPAR"],
    "doa": [round(doa[0], 2), doa[1]],
    "doaText": ["Bersabarlah dengan sedikit ujian", "yang diberikan oleh Allah Ta'ala"],
    # diselaraskan dengan muzik (penutup muzik diikat pada 120 s terakhir: +120 s)
    "montage": [213.4, 228.4], "closing": 228.4,
    "tagline": {"a": 230.0, "b": 232.6, "full": 235.2, "fadeOut": 238.6},
    "chimes": [4.6], "swells": [2.8, 228.0],
    "showTagline": False,  # atas permintaan: tiada teks "Parit Sejahtera Makmur Bersama"
}
edl = {
    "fps": 30, "duration": 240, "output": "khidmat-malaysia-sk-kota-baru",
    "raw": "khidmat", "clipDir": "khidmat", "transcript": "khidmat", "masterSrc": "v01.mp4",
    "ambient": False,  # B-roll disenyapkan sepenuhnya: hanya suara YB + muzik
    "speechIn": 0.0, "speechOut": 197.4, "speechOffset": 9.0,
    "_nota": "Khidmat Malaysia @ PPS SK Kota Baru, Kampar - 4 minit. Ucapan PENUH YB (0-197.4 s, v01) sebagai suara latar + 6 syot ke kamera; dipecah hanya pada 3 jeda senyap (39.1, 109.8, 146.8 s) untuk ruang emosi B-roll. in/out = masa dalam v01, at = kedudukan dalam video akhir.",
    "segments": SEGS, "keyPhrases": kp, "clips": clips, "graphics": G,
}
json.dump(edl, open(os.path.join(ROOT, "src/data/edl-khidmat.json"), "w"), ensure_ascii=False, indent=1)
print("OK", len(clips), "klip; ucapan berakhir", o(197.4))
for k in kp: print(k)
print("doa", G["doa"])
