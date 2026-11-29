"""
LIQA' FIKRI — PAS KAWASAN PARIT
Fail projek suntingan (editable). Semua masa dalam saat (output timeline).
Ubah nilai di sini, kemudian jalankan:  python3 render.py --preview   atau   python3 render.py --final
"""

DURATION = 80.0
FPS = 30

# Maklumat program (disalin daripada poster rasmi: assets/photos/p26.jpg)
INFO = {
    "program": "LIQA' FIKRI",
    "anjuran": "PAS KAWASAN PARIT",
    "tajuk_1": "Penyatuan Ummah",
    "tajuk_2": "Apa Peranan Kita?",
    "tarikh": "29 November 2026  •  Ahad  •  7.00 malam",
    "tempat_1": "Pondok Pengajian Safinatunnaja",
    "tempat_2": "Kg Pendiat, Bota",
    "pen1_nama": "YB Tuan Hj Muhammad Fawwaz Bin Mohamad Jan",
    "pen1_jawatan": "Ahli Parlimen Permatang Pauh, Pulau Pinang",
    "pen2_nama": "YB Ustaz Muhammad Ismi Mat Taib",
    "pen2_jawatan": "YDP PAS Kawasan Parit",
}

# ---------------------------------------------------------------------------
# SHOTS  (lapisan visual). Shot berturutan bertindih 'xf' saat untuk transition.
#   kind: 'video' | 'photo' | 'black'
#   src_in: saat dalam fail sumber, speed: <1 = slow motion
#   z: (zoom mula, zoom akhir)  pan: (dx0,dy0,dx1,dy1) dalam pecahan bingkai
#   tr: jenis transition MASUK: 'fade' | 'leak' (light leak) | 'mask' (cinematic wipe) | 'cut'
# ---------------------------------------------------------------------------
SHOTS = [
    # SCENE 01 — CINEMATIC OPENING (0–7)
    dict(t0=0.0,  t1=1.2,  kind="black"),
    dict(t0=1.0,  t1=7.4,  kind="video", src="v05", src_in=0.2, speed=0.75, z=(1.18, 1.05), pan=(0, -0.02, 0, 0.01), tr="fade", dark=0.55),
    # SCENE 02 — SUASANA MAJLIS ILMU (7–17)
    dict(t0=7.0,  t1=9.6,  kind="photo", src="p23", z=(1.0, 1.08), pan=(-0.02, 0, 0.02, 0), tr="leak"),
    dict(t0=9.2,  t1=11.8, kind="video", src="v08", src_in=0.5, speed=0.7, z=(1.05, 1.15), pan=(0, 0, 0, 0), tr="fade"),
    dict(t0=11.4, t1=13.8, kind="photo", src="p01", z=(1.12, 1.02), pan=(0.02, 0, -0.02, 0), tr="fade"),
    dict(t0=13.4, t1=15.6, kind="video", src="v03", src_in=1.5, speed=0.6, z=(1.08, 1.0), pan=(0, 0, 0, 0), tr="mask"),
    dict(t0=15.2, t1=17.4, kind="photo", src="p08", z=(1.0, 1.1), pan=(0.03, 0, 0, 0), tr="fade"),
    # SCENE 03 — THE POWERFUL MESSAGE (17–32)
    dict(t0=17.0, t1=20.2, kind="video", src="v02", src_in=0.3, speed=1.0, z=(1.18, 1.26), pan=(0, 0.07, 0, 0.07), tr="leak"),
    dict(t0=20.0, t1=23.2, kind="video", src="v09", src_in=0.0, speed=1.0, z=(1.0, 1.12), pan=(0, 0, 0, 0), tr="cut"),
    dict(t0=23.0, t1=26.2, kind="photo", src="p13", z=(1.04, 1.14), pan=(0, 0, 0, 0), tr="fade"),
    dict(t0=26.0, t1=29.6, kind="photo", src="p06", z=(1.14, 1.04), pan=(0, 0.02, 0, 0), tr="fade"),
    dict(t0=29.4, t1=32.4, kind="video", src="v01", src_in=0.0, speed=0.85, z=(1.15, 1.05), pan=(0, 0, 0, 0), tr="mask"),
    # SCENE 04 — REFLECTION MOMENT (32–48)
    dict(t0=32.0, t1=35.4, kind="video", src="v07", src_in=1.6, speed=1.0, z=(1.0, 1.10), pan=(0, 0, 0, 0), tr="leak"),
    dict(t0=35.2, t1=38.6, kind="photo", src="p03", z=(1.12, 1.02), pan=(0, 0, 0, 0), tr="cut"),
    dict(t0=38.4, t1=41.8, kind="photo", src="p17", z=(1.0, 1.10), pan=(0, 0.02, 0, 0), tr="fade"),
    dict(t0=41.6, t1=45.0, kind="video", src="v10", src_in=6.0, speed=0.8, z=(1.05, 1.12), pan=(0, 0, 0, 0), tr="fade"),
    dict(t0=44.8, t1=48.4, kind="photo", src="p21", z=(1.12, 1.0), pan=(0, 0, 0, 0), tr="fade"),
    # SCENE 05 — UKHUWAH DAN SUASANA PROGRAM (48–62)
    dict(t0=48.0, t1=51.4, kind="video", src="v06", src_in=0.5, speed=0.8, z=(1.05, 1.12), pan=(0, 0, 0, 0), tr="leak"),
    dict(t0=51.2, t1=54.6, kind="video", src="v11", src_in=11.5, speed=0.85, z=(1.0, 1.08), pan=(0, 0, 0, 0), tr="fade"),
    dict(t0=54.4, t1=57.6, kind="photo", src="p11", z=(1.12, 1.02), pan=(0, 0, 0, 0), tr="mask"),
    dict(t0=57.4, t1=62.4, kind="photo", src="p24", z=(1.02, 1.12), pan=(0, 0, 0, 0), tr="fade"),
    # SCENE 06 — FINAL MESSAGE & CLOSING (62–80)
    dict(t0=62.0, t1=67.9, kind="video", src="v04", src_in=0.0, speed=1.0, z=(1.08, 1.16), pan=(0, -0.02, 0, -0.02), tr="leak"),
    dict(t0=67.7, t1=72.0, kind="photo", src="p25", z=(1.0, 1.10), pan=(0, 0, 0, 0), tr="fade"),
    dict(t0=71.8, t1=80.0, kind="photo", src="p12", z=(1.0, 1.12), pan=(0, 0, 0, 0), tr="fade", dark=0.45),
]

XF = 0.4  # tempoh crossfade lalai

# ---------------------------------------------------------------------------
# AUDIO UCAPAN SEBENAR (tiada suara tiruan; petikan asal sahaja)
#   src_in/src_out = timecode sumber yang telah diperiksa
# ---------------------------------------------------------------------------
SPEECH = [
    dict(src="v02", src_in=0.40, src_out=3.35, at=17.0 + (0.40 - 0.3)),   # selaras dengan visual v02
    dict(src="v09", src_in=0.00, src_out=9.50, at=20.0),                  # J-cut: suara berterusan ke b-roll
    dict(src="v07", src_in=2.70, src_out=6.15, at=32.0 + (2.70 - 1.6)),   # L-cut ke p03
    dict(src="v04", src_in=0.00, src_out=5.76, at=62.0),
]

# Bunyi suasana (ambient) sebenar dari lokasi, aras rendah
AMBIENT = [
    dict(src="v05", src_in=0.2, src_out=5.0, at=1.0, gain=0.35),
    dict(src="v08", src_in=0.5, src_out=2.3, at=9.2, gain=0.0),    # suara MC — dimatikan
    dict(src="v03", src_in=1.5, src_out=3.0, at=13.4, gain=0.35),
    dict(src="v06", src_in=0.5, src_out=3.2, at=48.0, gain=0.30),
    dict(src="v11", src_in=11.5, src_out=14.4, at=51.2, gain=0.30),
]

# ---------------------------------------------------------------------------
# SUBTITLE (transkrip Whisper large-v3, disemak; masa = timeline output)
#   Perkataan bertanda * dipaparkan dalam emas.
# ---------------------------------------------------------------------------
def _w(offset, words):
    return [(offset + a, offset + b, w) for a, b, w in words]

SUBS = [
    # v02 @ timeline 17.0 (src_in 0.3)
    _w(17.0 - 0.3, [(0.64, 1.24, "Ini"), (1.24, 1.52, "adalah"), (1.52, 1.82, "satu"), (1.82, 2.20, "program"),
                    (2.20, 2.40, "yang"), (2.40, 2.66, "sangat"), (2.66, 3.20, "*mustahak.")]),
    # v09 @ 20.0
    _w(20.0, [(0.00, 0.68, "…yang"), (0.68, 1.06, "sangat"), (1.06, 1.68, "*perlu"), (1.68, 2.04, "dan"),
              (2.04, 2.50, "*penting"), (2.50, 2.86, "ketika"), (2.86, 3.02, "ini,")]),
    _w(20.0, [(3.02, 4.36, "kerana"), (4.36, 5.40, "sekarang"), (5.40, 5.88, "kita"), (5.88, 6.24, "sedang"),
              (6.24, 6.84, "berhadapan"), (6.84, 7.08, "dengan")]),
    _w(20.0, [(7.08, 7.96, "satu"), (7.96, 8.68, "daripada"), (8.68, 9.12, "*perkara"), (9.12, 9.60, "*besar.")]),
    # v07 @ 32.0 (src_in 1.6)
    _w(32.0 - 1.6, [(2.76, 2.92, "Allah"), (2.92, 3.26, "Ta'ala"), (3.26, 3.68, "beritahu"), (3.68, 3.84, "kepada"),
                    (3.84, 4.04, "kita:")]),
    _w(32.0 - 1.6, [(4.04, 4.64, "*Taatlah"), (4.64, 4.90, "pada"), (4.90, 5.26, "*Allah"), (5.26, 5.44, "dan"),
                    (5.44, 6.10, "*Rasul-Nya.")]),
    # v04 @ 62.0  — PERKATAAN AKHIR BELUM DISAHKAN (audio terpotong)
    _w(62.0, [(0.00, 1.14, "Bahawa"), (1.14, 1.80, "*matlamat"), (1.80, 2.26, "*perjuangan"), (2.26, 2.52, "kita"),
              (2.52, 2.80, "ni")]),
    _w(62.0, [(2.80, 3.48, "bukan"), (3.48, 3.78, "yang"), (3.78, 4.12, "lain,"), (4.24, 4.94, "hanya…")]),
]

# ---------------------------------------------------------------------------
# TEKS / MOTION GRAPHICS
#   gold3d   : tajuk 3D emas (extrusion + light sweep + tracking)
#   kinetic  : kata kunci 3D emas diselaraskan dengan sebutan
#   editorial: teks serif putih/emas, word reveal
#   lower    : lower third nama & jawatan
#   card     : kad maklumat program
# ---------------------------------------------------------------------------
TEXTS = [
    # S01
    dict(kind="gold3d", text="LIQA' FIKRI", t0=2.0, t1=6.8, y=0.40, size=150),
    dict(kind="subtitle_gold", text="PAS KAWASAN PARIT", t0=3.2, t1=6.8, y=0.49, size=54),
    # S02
    dict(kind="editorial", words=[("Ilmu.", 7.7), ("Tarbiyyah.", 8.5), ("Muhasabah.", 9.3)], t1=11.6, y=0.17, size=96),
    dict(kind="card", t0=12.0, t1=16.8),
    # S03
    dict(kind="lower", t0=17.4, t1=20.0, who=1),
    dict(kind="kinetic", text="MUSTAHAK", t0=17.0 - 0.3 + 2.66, t1=20.1, y=0.14, size=130),
    dict(kind="kinetic", text="PENTING", t0=22.04, t1=24.9, y=0.30, size=140),
    dict(kind="kinetic", text="PERKARA BESAR", t0=28.68, t1=31.3, y=0.30, size=104),
    # S04
    dict(kind="kinetic", text="TAATLAH", t0=32.0 - 1.6 + 4.04, t1=37.8, y=0.28, size=130),
    dict(kind="editorial", words=[("Penyatuan", 39.2), ("Ummah", 39.7)], t1=46.9, y=0.15, size=100, gold=True),
    dict(kind="editorial", words=[("Apa", 41.0), ("peranan", 41.4), ("kita?", 41.9)], t1=46.9, y=0.215, size=84),
    # S05
    dict(kind="kinetic", text="UKHUWAH", t0=49.0, t1=53.8, y=0.32, size=140),
    dict(kind="editorial", words=[("Bersatu", 55.0), ("dalam", 55.4), ("fikrah,", 55.8)], t1=61.4, y=0.16, size=76),
    dict(kind="editorial", words=[("bersaudara", 56.8), ("kerana", 57.3), ("Allah.", 57.8)], t1=61.4, y=0.215, size=76, gold=True),
    # S06
    dict(kind="lower", t0=62.4, t1=66.4, who=2),
    dict(kind="kinetic", text="MATLAMAT PERJUANGAN", t0=63.14, t1=67.8, y=0.14, size=84),
    dict(kind="gold3d", text="LIQA' FIKRI", t0=72.6, t1=79.6, y=0.38, size=150),
    dict(kind="subtitle_gold", text="PAS KAWASAN PARIT", t0=73.6, t1=79.6, y=0.47, size=54),
    dict(kind="editorial", words=[("Sebuah", 74.8), ("Ruang", 75.1), ("Ilmu", 75.4), ("dan", 75.7), ("Muhasabah", 76.0)], t1=79.6, y=0.55, size=60, italic=True),
    dict(kind="footer", t0=76.4, t1=79.6),
]

# Titik kesan bunyi (impact / whoosh) — diselaraskan dengan motion
SFX = dict(
    impact=[2.0, 17.0, 62.0, 72.6],
    soft_hit=[17.0 - 0.3 + 2.66, 22.04, 28.68, 32.0 - 1.6 + 4.04, 49.0, 63.14],
    whoosh=[6.9, 13.2, 29.2, 31.8, 47.8, 54.2, 67.5],
    riser=[(0.6, 2.0), (60.6, 62.0), (71.2, 72.6)],
)

# Zon ducking muzik (tambahan kepada sidechain automatik)
SPEECH_ZONES = [(s["at"], s["at"] + s["src_out"] - s["src_in"]) for s in SPEECH]
