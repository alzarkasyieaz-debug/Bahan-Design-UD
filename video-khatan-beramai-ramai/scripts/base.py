"""Pass A: render graded 9:16 base picture (no text) -> base_9x16.mp4"""
import subprocess, numpy as np, sys
from PIL import Image
from timeline import layout, FPS

SRC = '../src/'; W, H = 1080, 1920
shots, total = layout()
NF = int(round(total * FPS))

# ---------- colour grade: warm cinematic, natural skin
x = np.arange(256) / 255.0
def curve(v, lift, gain, gamma):
    v = np.clip(lift + v * (gain - lift), 0, 1) ** gamma
    s = v + 0.06 * np.sin(np.pi * (v - 0.5) * 2) * 0  # placeholder
    s = 0.5 + (v - 0.5) * 1.07                         # gentle contrast
    s = s - 0.035 * np.sin(2 * np.pi * v)              # soft S-curve (keeps ends)
    return np.clip(s, 0, 1)
LUT = np.stack([
    curve(x, 0.025, 1.02, 0.97),   # R  warmer
    curve(x, 0.02, 0.985, 1.0),    # G  tame fluorescent green cast
    curve(x, 0.03, 0.93, 1.04),    # B  cooler->warm
], 1)
LUT = (LUT * 255).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.28 * np.clip(d - 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)

def grade(a):
    a = np.stack([LUT[:, 0][a[..., 0]], LUT[:, 1][a[..., 1]], LUT[:, 2][a[..., 2]]], -1).astype(np.float32)
    lum = a.mean(-1, keepdims=True)
    a = lum + (a - lum) * 1.06
    return np.clip(a * VIG, 0, 255)

ease = lambda p: p * p * (3 - 2 * p)

def photo_gen(src, dur, ex):
    im = Image.open(SRC + 'photos/' + src + '.JPG').convert('RGB')
    sw, sh = im.size
    sc = 2400 / sh; im = im.resize((int(sw * sc), 2400), Image.LANCZOS); sw, sh = im.size
    bw = min(sw, sh * W / H); bh = bw * H / W          # 9:16 window
    z0, z1 = ex['z']; (cx0, cy0), (cx1, cy1) = ex['c']
    n = int(round(dur * FPS))
    for i in range(n):
        p = ease(i / max(1, n - 1))
        z = z0 + (z1 - z0) * p
        w, h = bw / z, bh / z
        cx = (cx0 + (cx1 - cx0) * p) * sw; cy = (cy0 + (cy1 - cy0) * p) * sh
        x0 = min(max(cx - w / 2, 0), sw - w); y0 = min(max(cy - h / 2, 0), sh - h)
        yield np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)))

def video_gen(src, dur, ex):
    sp = ex.get('speed', 1.0)
    vf = f"scale={W}:{H}:flags=lanczos"
    if sp != 1.0: vf += f",setpts=PTS/{sp},framerate={FPS}"
    else: vf += f",fps={FPS}"
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ex['ss']), '-t', str(dur * sp + 0.5), '-i', SRC + src + '.MOV',
           '-vf', vf, '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = int(round(dur * FPS)); last = None
    for i in range(n):
        b = pr.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        # subtle push-in for cinematic feel
        z = 1 + 0.04 * i / n
        im = Image.fromarray(last); cw, ch = W / z, H / z
        yield np.asarray(im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)))
    pr.kill()

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', 'base_9x16.mp4'],
                       stdin=subprocess.PIPE)
active = {}  # idx -> generator
for f in range(NF):
    t = f / FPS
    layers = []
    for idx, (s, d, (k, src, dur, ex)) in enumerate(shots):
        if s <= t + 1e-6 and t < s + d - 1e-6:
            if idx not in active:
                active[idx] = (photo_gen if k == 'photo' else video_gen)(src, dur, ex)
            try: fr = next(active[idx])
            except StopIteration: continue
            x = ex.get('x', 0)
            a = 1.0 if (x == 0 or t - s >= x) else ease((t - s) / x)
            layers.append((fr, a))
    for idx in [i for i in active if t >= shots[i][0] + shots[i][1] - 1e-6]:
        del active[idx]
    out = layers[0][0].astype(np.float32)
    for fr, a in layers[1:]:
        out = out * (1 - a) + fr.astype(np.float32) * a
    # fade from/to black at very start/end
    fa = min(1, t / 0.6, (total - t) / 1.2)
    enc.stdin.write((grade(out.astype(np.uint8)) * fa).astype(np.uint8).tobytes())
    if f % 300 == 0: print('frame', f, '/', NF, flush=True)
enc.stdin.close(); enc.wait(); print('done')
