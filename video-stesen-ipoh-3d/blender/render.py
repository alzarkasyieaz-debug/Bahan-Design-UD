"""python render.py --out DIR [--start 0 --end 720 --step 1 --mod 0 --of 1] [--w 1600] [--spp 8]"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import anim

a = argparse.ArgumentParser()
for n, d in (('start', 0), ('end', 720), ('step', 1), ('mod', 0), ('of', 1), ('w', 1600), ('spp', 8), ('threads', 0)):
    a.add_argument(f'--{n}', type=int, default=d)
a.add_argument('--out', required=True)
a.add_argument('--frames', default='')
a = a.parse_args()
os.makedirs(a.out, exist_ok=True)
t0 = time.time()
sc = anim.setup(a.threads)
sc.render.resolution_x, sc.render.resolution_y = a.w, a.w * 9 // 16
sc.cycles.samples = a.spp
print(f'>> sedia: {len(bpy.data.objects)} objek, {time.time() - t0:.1f}s', flush=True)
fr = [int(x) for x in a.frames.split(',')] if a.frames else [f for i, f in enumerate(range(a.start, a.end, a.step)) if i % a.of == a.mod]
for f in fr:
    p = os.path.join(a.out, f'f{f:04d}.png')
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        continue
    q = time.time()
    anim.at(f / anim.FPS)
    sc.cycles.samples = a.spp + (2 if f >= 600 else 1 if 120 <= f < 240 else 0)   # lebih sampel: senja & syot dekat
    sc.render.filepath = p[:-4] + '.tmp.png'
    bpy.ops.render.render(write_still=True)
    os.replace(p[:-4] + '.tmp.png', p)
    print(f'>> f{f:04d} {time.time() - q:.2f}s', flush=True)
print('>> SIAP', flush=True)
