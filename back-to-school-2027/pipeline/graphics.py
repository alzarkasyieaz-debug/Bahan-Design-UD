"""Subtitles (verified BM text of YB's ORIGINAL words; *word* = highlighted keyword), kinetic keywords
synchronised to the spoken word times, editorial text (clearly separated from quotations) and all motion-graphic
cues. Writes data/timeline.json (Remotion input) and output/Back_To_School_2027_Subtitles.srt."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
ROOT = T.ROOT
base = json.load(open(os.path.join(ROOT, "data", "timeline_base.json")))

# (src_start, src_end, text) — source = "Ucapan YB .mp4". Spelling corrected; wording unchanged.
SUBS_SRC = [
  (58.60, 62.26, "Syukur, kita dapat bertemu pada petang ini"),
  (62.26, 67.30, "untuk sama-sama kita meraikan anak-anak kita\nyang akan masuk ke sekolah"),
  (67.30, 71.42, "tak lama lagi, dan masih lagi\ndalam tempoh bercuti."),
  (75.42, 79.20, "Untuk mari sama-sama kita ambil kesempatan cuti ini"),
  (79.20, 83.58, "untuk kita berikan belaian *kasih sayang*\npada anak kita"),
  (83.58, 88.56, "dengan sebaik-baik didikan,\n*adab dan akhlak* pada mereka."),
  (88.56, 91.38, "Nabi SAW bersabda…"),
  (97.78, 102.42, "“Tidak ada satu pemberian yang diberikan\noleh seorang ayah"),
  (102.42, 107.76, "kepada anaknya, daripada pemberian-pemberian\nyang diberikan,"),
  (107.76, 111.84, "yang lebih baik daripada memberikan\n*adab yang mulia*.”"),
  (112.88, 117.84, "Jadi, memberikan adab yang mulia kepada anak-anak\nadalah *pemberian yang terbaik*."),
  (268.38, 271.82, "Kita target, kita sasarkan pencapaian baik"),
  (272.44, 277.68, "anak-anak kita. Belajarlah sampai jadi *pakar*,\nsampai *cemerlang*."),
  (299.44, 303.95, "Orang Parit ramai yang jadi pandai,"),
  (303.95, 309.29, "yang jadi doktor, pakar, yang jadi *engineer*,\nyang jadi *lawyer*, yang jadi cikgu."),
  (309.29, 312.15, "Ramai contoh-contoh dah ada\ndi depan mata kita."),
  (317.21, 323.15, "Dan ini juga bukti bahawa *kita pun boleh berjaya*\nsebagaimana orang lain berjaya."),
  (324.97, 327.31, "Saya juga mengambil kesempatan untuk"),
  (329.52, 333.06, "mengucapkan *selamat kembali ke sekolah*"),
  (333.06, 336.00, "pada adik-adik, anak-anak,\ndan pada sesi akan datang."),
  (379.68, 385.48, "Besarlah *harapan* saya supaya anak-anak semua\ndapat belajar bersungguh-sungguh."),
  (387.66, 390.94, "*Pecahkan tradisi* keluarga kita"),
  (391.66, 397.18, "yang sebelum ini tak berjaya,\nyang sebelum ini kurang berkemampuan."),
  (406.10, 411.08, "Bila kita kurang kemampuan,\nbanyak benda yang kita tak boleh buat."),
  (411.86, 417.34, "Bila kita ada kemampuan,\n*banyak perkara yang boleh kita lakukan*."),
  (547.06, 549.52, "Saya sentiasa fikirkan bagaimana"),
  (549.52, 554.64, "nak bagi kemudahan, keselesaan, *kejayaan*\ndan *kecemerlangan* kepada anak-anak."),
]
def o(src): 
    v = T.out_of_src(src)
    assert v is not None, src
    return v
subs = []
for a, z, txt in SUBS_SRC:
    subs.append(dict(t0=o(a), t1=o(z) + 0.15, text=txt, who="YB"))
# authentic crowd line (original hook audio, not YB)
subs.insert(0, dict(t0=0.1, t1=2.2, text="“Terima kasih YB!”", who="Hadirin"))
subs.append(dict(t0=165.1, t1=167.3, text="“Terima kasih YB!”", who="Hadirin"))
# tidy: no overlaps, minimum 1.0 s on screen
subs.sort(key=lambda s: s["t0"])
for a, b in zip(subs, subs[1:]):
    if a["t1"] > b["t0"] - 0.04: a["t1"] = round(b["t0"] - 0.04, 3)
for s in subs: assert s["t1"] - s["t0"] >= 0.8, s

# kinetic keywords (word timings from the transcription) — only words YB actually says
KW = [
  dict(src=81.96, text="KASIH SAYANG", sub=None, dur=2.4, pos="right"),
  dict(src=85.98, text="ADAB & AKHLAK", sub=None, dur=2.6, pos="left"),
  dict(src=110.66, text="ADAB YANG MULIA", sub="maksud hadis yang disampaikan YB", dur=3.2, pos="center"),
  dict(src=116.48, text="PEMBERIAN TERBAIK", sub=None, dur=2.4, pos="right"),
  dict(src=275.28, text="PAKAR", sub=None, dur=1.4, pos="left"),
  dict(src=276.94, text="CEMERLANG", sub=None, dur=2.2, pos="right"),
  dict(src=381.06, text="HARAPAN", sub=None, dur=2.6, pos="right"),
  dict(src=387.66, text="PECAHKAN TRADISI", sub=None, dur=2.8, pos="left"),
  dict(src=552.00, text="KEJAYAAN", sub="& kecemerlangan", dur=2.6, pos="right"),
]
for k in KW: k["t"] = o(k["src"])
ROLES = [dict(t=o(304.75), text="DOKTOR"), dict(t=o(305.09), text="PAKAR"), dict(t=o(306.65), text="ENGINEER"),
         dict(t=o(307.83), text="LAWYER"), dict(t=o(308.85), text="CIKGU")]
cues = dict(
  editorial_open=[dict(t0=2.9, t1=6.55, text="Bagi kita, mungkin sekadar sebuah sumbangan…"),
                  dict(t0=6.75, t1=10.1, text="Tetapi bagi mereka, ia membawa sebuah harapan.")],
  title=dict(t0=10.2, t1=19.6),
  lower_third=dict(t0=20.2, t1=25.0, name="YB USTAZ MUHAMMAD ISMI MAT TAIB", role="Ahli Parlimen Parit"),
  location=dict(t0=12.9, t1=17.2, text="Pondok Darul Mubarak, Kampung Selboh"),
  counter=dict(t0=71.0, t1=78.2, value=100, prefix="SEKITAR", label="PENERIMA", sub="Sumbangan Kembali Ke Sekolah 2027"),
  keywords=KW, roles=dict(items=ROLES, t1=o(309.6)),
  berjaya=dict(t=o(319.75), dur=3.2, text="KITA PUN BOLEH BERJAYA"),
  selamat=dict(t=o(330.76), dur=4.6, text="SELAMAT KEMBALI KE SEKOLAH"),
  editorial_climax=[dict(t0=142.7, t1=146.75, text="Setiap anak berhak mempunyai peluang\nuntuk melangkah lebih jauh."),
                    dict(t0=146.95, t1=150.9, text="Kerana pendidikan adalah permulaan\nkepada sebuah masa depan.")],
  closing=dict(t0=158.8, t1=165.0),
  endcard=dict(t0=165.0, t1=170.0),
  fade_out=dict(t0=168.6, t1=170.0),
)
# transitions: dissolve into photos, into/out of section boundaries; hard (motivated) cuts elsewhere
SECTION_STARTS = {2.4, 10.2, 70.6, 142.6, 151.0, 158.8, 165.0}
for i, s in enumerate(base["shots"]):
    s["id"] = i
    s["xin"] = 0.0 if i == 0 else (0.6 if s["t0"] in SECTION_STARTS else (0.45 if s["kind"] == "photo" or base["shots"][i-1]["kind"] == "photo" else 0.0))
    s["file"] = f"photos/{os.path.splitext(s['src'])[0]}.jpg" if s["kind"] == "photo" else f"shots/{i:02d}.mp4"
    meta = os.path.join(ROOT, "public", "shots", f"{i:02d}.mp4.json")
    s["head"] = json.load(open(meta))["head"] if os.path.exists(meta) else 0.5
# 9:16 version: a two-line subtitle would wrap to 3-4 lines on a narrow screen, so each line becomes its own cue,
# timed in proportion to its length (still YB's exact words, in order).
subs_v = []
for x in subs:
    ls = x["text"].split("\n")
    if len(ls) == 1: subs_v.append(dict(x)); continue
    n = [len(l.replace("*", "")) for l in ls]; t = x["t0"]
    for l, k in zip(ls, n):
        d = (x["t1"] - x["t0"]) * k / sum(n); subs_v.append(dict(x, t0=round(t, 3), t1=round(t + d, 3), text=l)); t += d
tl = dict(base, subtitles=subs, subtitles_v=subs_v, cues=cues)
json.dump(tl, open(os.path.join(ROOT, "data", "timeline.json"), "w"), ensure_ascii=False, indent=1)

def srt_t(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)
with open(os.path.join(ROOT, "output", "Back_To_School_2027_Subtitles.srt"), "w", encoding="utf-8") as f:
    for i, s in enumerate(subs, 1):
        txt = s["text"].replace("*", "")
        if s["who"] != "YB": txt = f"[{s['who']}] " + txt
        f.write(f"{i}\n{srt_t(s['t0'])} --> {srt_t(s['t1'])}\n{txt}\n\n")
print(len(subs), "subtitles;", len(KW), "keywords")
