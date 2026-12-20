"""Human-readable EDL export -> output/Editing_Timeline.json"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tl = json.load(open(os.path.join(ROOT, "data", "timeline.json")))
SECTIONS = [(0, 10.2, "1. Opening hook — 'Terima kasih YB!' + editorial lines"), (10.2, 19.6, "2. Cinematic title sequence"),
            (19.6, 46.0, "3. Speech: meraikan anak-anak / kasih sayang / adab & akhlak"), (46.0, 70.6, "4. Speech: maksud hadis — adab yang mulia"),
            (70.6, 78.6, "5. Distribution + counter 'Sekitar 100 penerima'"), (78.6, 106.6, "6. Speech: kecemerlangan & contoh kejayaan"),
            (106.6, 116.2, "7. Speech: selamat kembali ke sekolah"), (116.2, 142.6, "8. Emotional climax: harapan, pecahkan tradisi"),
            (142.6, 151.0, "9. Editorial message"), (151.0, 158.8, "10. Ending excerpt"), (158.8, 170.0, "11. Closing + reprise + fade to black")]
def sec(t): return next(n for a, b, n in SECTIONS if a <= t < b)
shots = []
for s in tl["shots"]:
    src = tl["sources"].get(s["src"], s["src"])
    d = dict(id=s["id"], section=sec(s["t0"]), timeline_in=s["t0"], timeline_out=s["t1"], duration=round(s["t1"] - s["t0"], 3),
             type={"aroll": "A-roll (YB speech, lip-sync)", "sync6270": "B-roll (audience, synced to speech)", "photo": "Photo (Ken Burns)", "video": "B-roll"}[s["kind"]],
             source=src, description=s["note"], camera_move=s["move"], transition_in=("cross dissolve %.2fs" % s["xin"]) if s["xin"] else "cut")
    if s["kind"] != "photo":
        d.update(source_in=round(s["tin"], 3), source_out=round(s["tin"] + (s["t1"] - s["t0"]) * s["speed"], 3), speed=s["speed"],
                 reframe=("full frame 16:9" if s["cy"] is None else "portrait in frame over soft blurred fill" if s["cy"] < 0 else f"16:9 crop, top at {s['cy']:.3f} of height"))
    shots.append(d)
audio = dict(
    speech=[dict(block=p["block"], timeline_in=p["out_in"], timeline_out=p["out_out"], source="Ucapan YB .mp4", source_in=p["src_in"], source_out=p["src_out"]) for p in tl["pieces"]],
    natural_sound=[dict(timeline_in=0.0, timeline_out=5.5, source="Terima Kasih YB.MOV", source_in=0.30, note="crowd count-in + 'Terima kasih YB!'"),
                   dict(timeline_in=165.0, timeline_out=169.6, source="Terima Kasih YB.MOV", source_in=0.90, note="reprise"),
                   dict(note="hall ambience bed from B-Roll/IMG_6266.MOV + IMG_6255.MOV under 10.2-19.6, 70.4-78.4, 142.4-151.2, 158.8-165.2 s")],
    music=dict(file="build/music.wav (original score, pipeline/compose_music.py)", sections=[
        dict(t0=0, t1=10.2, cue="soft emotional piano"), dict(t0=10.2, t1=19.5, cue="atmospheric strings enter"),
        dict(t0=19.5, t1=70.0, cue="minimal bed under speech (ducked)"), dict(t0=70.0, t1=78.0, cue="inspirational build (distribution)"),
        dict(t0=78.0, t1=115.5, cue="minimal bed under speech"), dict(t0=115.5, t1=142.4, cue="warm orchestral progression (climax)"),
        dict(t0=142.4, t1=151.0, cue="emotional peak under editorial lines"), dict(t0=151.0, t1=172.0, cue="gentle piano resolution")]),
    loudness_target="-14 LUFS integrated, true peak <= -1 dBTP")
graphics = tl["cues"]
out = dict(project="Langkah Pertama Menuju Impian — Sumbangan Kembali Ke Sekolah 2027", format=dict(width=1920, height=1080, fps=30, duration_s=tl["duration"]),
           sections=[dict(t0=a, t1=b, name=n) for a, b, n in SECTIONS], video_track=shots, audio=audio,
           subtitles=[dict(timeline_in=s["t0"], timeline_out=s["t1"], speaker=s["who"], text=s["text"].replace("*", "")) for s in tl["subtitles"]],
           motion_graphics=graphics)
json.dump(out, open(os.path.join(ROOT, "output", "Editing_Timeline.json"), "w"), ensure_ascii=False, indent=1)
print("ok", len(shots), "shots")
