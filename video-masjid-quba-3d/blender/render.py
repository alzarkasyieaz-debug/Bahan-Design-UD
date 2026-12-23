"""python render.py --out DIR [--start 0 --end 1440 --step 1 --mod 0 --of 1] [--w 1920] [--spp 2] [--frames 12,40]"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image
import adegan
import geo

a = argparse.ArgumentParser()
for n, d in (('start', 0), ('end', 1440), ('step', 1), ('mod', 0), ('of', 1), ('w', 1920), ('spp', 2), ('threads', 0)):
    a.add_argument(f'--{n}', type=int, default=d)
a.add_argument('--out', required=True)
a.add_argument('--frames', default='')
a = a.parse_args()
os.makedirs(a.out, exist_ok=True)
t0 = time.time()
sc = adegan.setup(a.threads)
sc.render.resolution_x, sc.render.resolution_y = a.w, a.w * 9 // 16
print(f'>> sedia: {len(bpy.data.objects)} objek, {len(bpy.data.meshes)} mesh, {time.time() - t0:.1f}s', flush=True)
fr = [int(x) for x in a.frames.split(',')] if a.frames else [f for i, f in enumerate(range(a.start, a.end, a.step)) if i % a.of == a.mod]
for f in fr:
    p = os.path.join(a.out, f'f{f:04d}.png')
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        continue
    q = time.time()
    adegan.at(f / adegan.FPS)
    sc.cycles.samples = a.spp + (1 if f >= 1260 else 0)
    sc.render.filepath = tmp = p[:-4] + '.tmp.png'
    bpy.ops.render.render(write_still=True)
    w = geo.pudar(f / adegan.FPS)
    if w is not None:                                    # larutkan bahagian lama: render sekali lagi tanpanya
        lama = Image.open(tmp).convert('RGB')
        lama.load()
        geo.LAMA[0] = False
        geo.apply_time(f / adegan.FPS)
        adegan.sekitar.set_kren(f / adegan.FPS)
        bpy.ops.render.render(write_still=True)
        geo.LAMA[0] = True
        Image.blend(Image.open(tmp).convert('RGB'), lama, w).save(tmp, compress_level=2)
    os.replace(tmp, p)
    print(f'>> f{f:04d} {time.time() - q:.2f}s', flush=True)
print('>> SIAP', flush=True)
