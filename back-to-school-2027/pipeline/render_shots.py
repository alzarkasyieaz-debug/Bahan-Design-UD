"""Cut, reframe (portrait -> 16:9), colour-grade and retime every shot of data/timeline_base.json with FFmpeg.
Source files are only read, never modified. Output: public/shots/NN.mp4 (1920x1080, 30 fps, no audio)
and public/photos/*.jpg (16:9, 2400x1350) for Ken-Burns moves in Remotion.
Usage: python3 pipeline/render_shots.py [--stills] [ids...]"""
import json, os, subprocess, sys
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("MEDIA_DIR", "/home/user/media_src/BTS Parit")
TL = json.load(open(os.path.join(ROOT, "data", "timeline_base.json")))
# PORTRAIT=1 renders the 9:16 (1080x1920) version into public/shots_v and public/photos_v
PORTRAIT = os.environ.get("PORTRAIT") == "1"
V = "_v" if PORTRAIT else ""
OUT = os.path.join(ROOT, "public", "shots" + V); PH = os.path.join(ROOT, "public", "photos" + V)
STILL = os.path.join(ROOT, "build", "stills" + V)
HANDLE = 0.5
for d in (OUT, PH, STILL): os.makedirs(d, exist_ok=True)

GRADE = ("eq=contrast=1.06:saturation=1.05:gamma=0.98,"
         "colorbalance=rs=-0.02:bs=0.02:rm=0.01:bm=-0.01:rh=0.04:gh=0.015:bh=-0.035,"
         "curves=all='0/0.025 0.25/0.235 0.5/0.5 0.75/0.765 1/0.975'")
FINISH = "vignette=angle=0.32:mode=forward,noise=alls=4:allf=t+u"

def probe(path):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", path]))
    s = j["streams"][0]; rot = 0
    for sd in s.get("side_data_list", []): rot = sd.get("rotation", rot)
    w, h = s["width"], s["height"]
    if abs(rot) == 90: w, h = h, w
    n, d = s["r_frame_rate"].split("/")
    return w, h, float(n) / float(d)

def reframe_v(w, h, cy, cx=0.5):
    """9:16 framing. Portrait sources are used full-frame (native framing, nobody cropped out);
    the A-roll gets a gentle 1.15x push-in towards the speaker's face; landscape sources are cut to 9:16 at cx."""
    if w < h:
        if cy is not None and cy >= 0 and cy < 0.2:   # A-roll medium close-up
            cw = int(w / 1.15) // 2 * 2; ch = int(cw * 16 / 9) // 2 * 2
            return f"crop={cw}:{ch}:{(w - cw) // 2}:{int(h * 0.02) // 2 * 2},scale=1080:1920:flags=lanczos"
        return "scale=1080:1920:flags=lanczos,setsar=1"
    cw = int(h * 9 / 16) // 2 * 2; x = int(min(max(cx * w - cw / 2, 0), w - cw)) // 2 * 2
    return f"crop={cw}:{h}:{x}:0,scale=1080:1920:flags=lanczos"

def reframe(w, h, cy):
    if PORTRAIT: return reframe_v(w, h, cy)
    if w >= h:  # landscape already 16:9
        return "scale=1920:1080:flags=lanczos"
    if cy is not None and cy < 0:  # "fill": full portrait frame over a soft blurred, darkened copy (nobody cropped out)
        ch = int(h * 0.56) // 2 * 2; y = int(h * 0.075) // 2 * 2   # heads -> school bags, everyone kept in frame
        return (f"crop={w}:{ch}:0:{y},split=2[bg][fg];[bg]scale=1920:-2,crop=1920:1080,gblur=sigma=40,"
                "eq=brightness=-0.12:saturation=0.75[b];[fg]scale=-2:1080:flags=lanczos[f];[b][f]overlay=(W-w)/2:0")
    ch = int(w * 9 / 16) // 2 * 2; y = int(min(max(cy, 0), 1 - ch / h) * h) // 2 * 2
    return f"crop={w}:{ch}:0:{y},scale=1920:1080:flags=lanczos"

def photo(name, i):
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, name))).convert("RGB")
    W, H = im.size
    if PORTRAIT:
        tw = int(H * 9 / 16)
        if tw <= W: x = (W - tw) // 2; im = im.crop((x, 0, x + tw, H))
        else: th = int(W * 16 / 9); y = int((H - th) * 0.4); im = im.crop((0, y, W, y + th))
        im = im.resize((1350, 2400), Image.LANCZOS)
        out = os.path.join(PH, os.path.splitext(name)[0] + ".jpg"); im.save(out, quality=92)
        return out
    th = int(W * 9 / 16)
    if th <= H: y = int((H - th) * 0.45); im = im.crop((0, y, W, y + th))
    else: tw = int(H * 16 / 9); x = (W - tw) // 2; im = im.crop((x, 0, x + tw, H))
    im = im.resize((2400, 1350), Image.LANCZOS)
    out = os.path.join(PH, os.path.splitext(name)[0] + ".jpg"); im.save(out, quality=92)
    return out

def render(i, s, stills=False):
    dur = s["t1"] - s["t0"]
    if s["kind"] == "photo":
        p = photo(s["src"], i)
        if stills: Image.open(p).resize((360, 640) if PORTRAIT else (640, 360)).save(os.path.join(STILL, f"{i:02d}_photo.jpg"))
        return
    path = os.path.join(SRC, TL["sources"][s["src"]])
    w, h, fps = probe(path)
    srcdur = dur * s["speed"]
    vf = reframe(w, h, s["cy"] if s["cy"] is not None else 0.0)
    if stills:
        for k, f in enumerate((0.05, 0.5, 0.95)):
            t = s["tin"] + srcdur * f
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                            "-vf", vf + (",scale=360:640" if PORTRAIT else ",scale=640:360"), os.path.join(STILL, f"{i:02d}_{k}.jpg")], check=True)
        return
    chain = [vf, GRADE]
    if s["speed"] < 0.999 or abs(fps - 30) > 0.5:
        chain.append(f"setpts=(PTS-STARTPTS)/{s['speed']}")
        chain.append("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    else:
        chain.append("setpts=PTS-STARTPTS,fps=30")
    chain.append(FINISH); chain.append("format=yuv420p")
    out = os.path.join(OUT, f"{i:02d}.mp4")
    # 0.5 s handles on both sides (output time) so Remotion can cross-dissolve without freezing frames
    head = min(HANDLE, s["tin"] / s["speed"]); ss = s["tin"] - head * s["speed"]
    total = head + dur + HANDLE
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{total * s['speed'] + 0.3:.3f}", "-i", path,
                    "-vf", ",".join(chain), "-t", f"{total:.3f}", "-an", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "16", "-r", "30", out], check=True)
    json.dump(dict(head=round(head, 3)), open(out + ".json", "w"))
    print("shot", i, s["note"], flush=True)

if __name__ == "__main__":
    stills = "--stills" in sys.argv
    ids = [int(a) for a in sys.argv[1:] if a.isdigit()]
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(i, s) for i, s in enumerate(TL["shots"]) if not ids or i in ids]
    with ThreadPoolExecutor(4 if stills else 2) as ex:
        list(ex.map(lambda a: render(a[0], a[1], stills), jobs))
