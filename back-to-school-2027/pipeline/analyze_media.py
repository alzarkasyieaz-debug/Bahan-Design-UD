"""Media inventory + objective quality metrics for every supplied asset (read-only).
Video: FFprobe metadata; camera-motion index (mean global frame difference at 2 fps on 160 px frames);
sharpness (variance of Laplacian on sampled frames); audio integrated loudness (EBU R128) and speech transcript.
Photos: size, orientation, sharpness, EXIF time. Writes output/Media_Analysis.json."""
import json, os, re, subprocess, glob, numpy as np
from PIL import Image, ImageOps, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("MEDIA_DIR", "/home/user/media_src/BTS Parit")
TR = json.load(open(os.environ.get("TRANSCRIPT_JSON", "/home/user/work/transcript_large-v3-turbo.json")))
TL = json.load(open(os.path.join(ROOT, "data", "timeline.json")))
used = {}
for s in TL["shots"]:
    key = TL["sources"].get(s["src"], s["src"])
    used.setdefault(key, []).append(f'{s["t0"]:.1f}-{s["t1"]:.1f}s')
NOTES = {  # visual review notes (contact sheets + stills checked by the editor)
  "Ucapan YB .mp4": "Full speech of YB Ustaz Muhammad Ismi Mat Taib at the rostrum (portrait). Main narrative + A-roll (reframed 16:9 medium close-up).",
  "Terima Kasih YB.MOV": "Landscape wide of guests + beneficiaries; crowd counts 'satu, dua, tiga' and shouts 'Terima kasih YB!'. Opening hook + reprise.",
  "IMG_6246.MOV": "YB arrival / greetings outside, food counter. Many frames show backs to camera -> not used.",
  "IMG_6270.MOV": "Audience during YB's speech (audio in sync with speech at 61.59 s). Used as synced B-roll.",
  "IMG_6281.MOV": "Another speaker at podium, then stacks of purple school bags and guests seated. Bags segment used.",
  "B-Roll/IMG_6231.MOV": "Close audience: children and fathers (doa). Strong faces to camera. Used.",
  "B-Roll/IMG_6232.MOV": "Mothers and children; first seconds show backs of heads -> replaced by IMG_6255.",
  "B-Roll/IMG_6243.MOV": "Guest speaker (ustaz) from the side; not part of YB story -> not used.",
  "B-Roll/IMG_6244.MOV": "Guest speaker close-up, soft focus -> not used.",
  "B-Roll/IMG_6253.MOV": "Wide hall from front; a speaker's back dominates centre -> not used.",
  "B-Roll/IMG_6254.MOV": "Audience pan (1080p HEVC). Used briefly.",
  "B-Roll/IMG_6255.MOV": "Audience pan with mothers and children facing camera. Used.",
  "B-Roll/IMG_6258.MOV": "VIP row seated. Not needed.",
  "B-Roll/IMG_6265.MOV": "Official at podium, bags, VIP row. Not needed.",
  "B-Roll/IMG_6266.MOV": "Hall pan full of families (ambience also used).",
  "B-Roll/IMG_6269.MOV": "VIPs, podium, wide hall pan. Hall segment used in title.",
  "B-Roll/VID_20261220_140802.mp4": "Registration counter outside; mostly backs/hands -> not used.",
  "B-Roll/VID_20261220_140821.mp4": "Registration counter outside; mostly backs -> replaced by photo IMG_6222.",
  "B-Roll/VID_20261220_152135.mp4": "Distribution (1080p). Audio = emcee reading children's full names -> audio NOT used (privacy).",
  "B-Roll/VID_20261220_152757.mp4": "Distribution of school bags by YB, children + parents facing camera. Names read aloud on audio -> audio not used.",
  "B-Roll/VID_20261220_153052.mp4": "Distribution (24 fps), handshakes, father carrying daughter. Names read aloud -> audio not used.",
}
def probe(p):
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", p]))
def frames(p, fps=2, w=160):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={fps},scale={w}:-2,format=gray", "-f", "rawvideo", "-"])
    j = probe(p); vs = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    W, H = vs["width"], vs["height"]
    rot = any(abs(sd.get("rotation", 0)) == 90 for sd in vs.get("side_data_list", []))
    if rot: W, H = H, W
    h = int(round(H * w / W / 2) * 2)
    a = np.frombuffer(raw, np.uint8); n = len(a) // (w * h)
    return a[: n * w * h].reshape(n, h, w).astype(np.float32)
def lap_var(img):
    k = img[1:-1, 1:-1] * -4 + img[:-2, 1:-1] + img[2:, 1:-1] + img[1:-1, :-2] + img[1:-1, 2:]
    return float(k.var())
def loud(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", e); tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    return (float(i[-1]) if i else None), (float(tp[-1]) if tp else None)
items = []
for p in sorted(glob.glob(os.path.join(SRC, "**", "*"), recursive=True)):
    if os.path.isdir(p): continue
    rel = os.path.relpath(p, SRC); ext = os.path.splitext(p)[1].lower()
    it = dict(file=rel, bytes=os.path.getsize(p))
    if ext in (".mov", ".mp4"):
        j = probe(p); vs = [s for s in j["streams"] if s["codec_type"] == "video"][0]
        aus = [s for s in j["streams"] if s["codec_type"] == "audio"]
        rot = next((sd.get("rotation") for sd in vs.get("side_data_list", []) if "rotation" in sd), 0)
        w, h = vs["width"], vs["height"]
        if abs(rot) == 90: w, h = h, w
        f = frames(p)
        motion = float(np.mean(np.abs(np.diff(f, axis=0)))) if len(f) > 1 else 0.0
        sharp = [lap_var(x) for x in f[:: max(1, len(f) // 12)]]
        li, tp = loud(p) if aus else (None, None)
        tr = TR.get(os.path.splitext(os.path.basename(p))[0].replace("Ucapan YB ", "ucapan16k") + ".wav") or (TR.get("ucapan16k.wav") if "Ucapan" in rel else None)
        it.update(type="video", duration_s=round(float(j["format"]["duration"]), 3), codec=vs["codec_name"],
                  coded_size=f'{vs["width"]}x{vs["height"]}', rotation=rot, display_size=f"{w}x{h}",
                  orientation="portrait" if h > w else "landscape", fps=vs["r_frame_rate"],
                  audio=(f'{aus[0]["codec_name"]} {aus[0]["sample_rate"]} Hz {aus[0]["channels"]} ch' if aus else None),
                  audio_integrated_lufs=li, audio_true_peak_dbfs=tp,
                  camera_motion_index=round(motion, 2), stability=("stable (fixed)" if motion < 8 else "handheld, steady" if motion < 20 else "handheld with pans/movement"),
                  sharpness_median=round(float(np.median(sharp)), 1),
                  speech_detected=bool(tr), transcript_excerpt=(" ".join(s["text"] for s in tr)[:220] if tr else None))
    elif ext in (".jpg", ".jpeg", ".png"):
        im = Image.open(p); ex = im.getexif(); dt = ex.get(306)
        im = ImageOps.exif_transpose(im); W, H = im.size
        g = np.asarray(im.convert("L").resize((480, int(480 * H / W))), np.float32)
        it.update(type="photo", size=f"{W}x{H}", orientation="portrait" if H > W else "landscape", exif_datetime=dt, sharpness=round(lap_var(g), 1))
    else:
        it.update(type="other")
    it["editor_notes"] = NOTES.get(rel, "")
    it["used_in_video"] = used.get(rel, used.get(os.path.basename(rel), []))
    items.append(it); print(rel, flush=True)
summary = dict(
    total_files=len(items), videos=sum(i["type"] == "video" for i in items), photos=sum(i["type"] == "photo" for i in items),
    audio_files=0, logos_supplied=0,
    note="No separate audio, music or official logo files were supplied. Programme banner appears in footage only; it was not extracted as a logo.",
)
os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)
json.dump(dict(summary=summary, assets=items), open(os.path.join(ROOT, "output", "Media_Analysis.json"), "w"), ensure_ascii=False, indent=1)
print(summary)
