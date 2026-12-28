"""Render satu set. python render.py --set badar_lama --out DIR [--frames 12,40.5] [--w 1920] [--spp 2] [--threads 2] [--mod 0 --of 1] [--dalam 1]
Nombor bingkai boleh pecahan (separuh bingkai) kerana gabung.py membina bingkai antara daripada warna + kedalaman."""
import argparse
import os
import sys
import time
SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
os.environ.setdefault('BADAR_OLAH', os.path.join(SINI, '..', 'data', 'olah'))
import bpy
import numpy as np
import adegan
import kamera as km

a = argparse.ArgumentParser()
for n, d in (('mod', 0), ('of', 1), ('w', 1920), ('spp', 2), ('threads', 0), ('dalam', 0), ('halus', 1)):
    a.add_argument(f'--{n}', type=int, default=d)
a.add_argument('--set', required=True)
a.add_argument('--out', required=True)
a.add_argument('--frames', default='')
a.add_argument('--syot', default='')                        # hadkan kepada nombor syot, contohnya 1,5
a.add_argument('--ev', type=float, default=None)
a = a.parse_args()
os.makedirs(a.out, exist_ok=True)
t0 = time.time()
sc = adegan.setup(a.set, a.threads)
sc.render.resolution_x, sc.render.resolution_y = a.w, a.w * 9 // 16
tmp = os.path.join(a.out, f'.tmp{os.getpid()}')
if a.dalam:
    os.makedirs(tmp, exist_ok=True)
    sc.view_layers[0].use_pass_z = True
    t = bpy.data.node_groups.new('K', 'CompositorNodeTree')
    sc.compositing_node_group = t
    sc.render.use_compositing, sc.render.compositor_device = True, 'CPU'
    rl = t.nodes.new('CompositorNodeRLayers')
    t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    go = t.nodes.new('NodeGroupOutput')
    t.links.new(rl.outputs['Image'], go.inputs[0])
    fo = t.nodes.new('CompositorNodeOutputFile')
    fo.directory, fo.file_name = tmp + '/', 'z'
    fo.format.media_type = 'IMAGE'
    fo.format.file_format, fo.format.color_depth, fo.format.exr_codec = 'OPEN_EXR', '32', 'ZIPS'
    fo.file_output_items.new('FLOAT', 'dalam')
    t.links.new(rl.outputs['Depth'], fo.inputs['dalam'])
print(f'>> sedia {a.set}: {len(bpy.data.objects)} objek, {sum(len(m.polygons) for m in bpy.data.meshes) / 1e6:.2f} juta muka, {time.time() - t0:.1f}s', flush=True)
fr = [(km.syot(float(x) / km.FPS), float(x)) for x in a.frames.split(',')] if a.frames else km.giliran(a.set, a.halus)
fr = [f for f in fr if not a.syot or str(f[0] + 1) in a.syot.split(',')]
fr = [f for i, f in enumerate(fr) if i % a.of == a.mod]
for i, f in fr:
    p = os.path.join(a.out, f's{i + 1:02d}_{f:07.2f}.png')
    if os.path.exists(p) and os.path.getsize(p) > 1000 and (not a.dalam or os.path.exists(p[:-4] + '.npy')):
        continue
    q = time.time()
    adegan.at(f / km.FPS, i)
    if a.ev is not None:
        sc.view_settings.exposure = a.ev
    sc.cycles.samples = a.spp + km.SHOTS[i].get('spp', 0)
    sc.render.filepath = s = f'{p[:-4]}.{os.getpid()}.tmp.png'
    bpy.ops.render.render(write_still=True)
    if a.dalam:
        e = [x for x in os.listdir(tmp) if x.endswith('.exr')]
        im = bpy.data.images.load(os.path.join(tmp, e[0]))
        w, h = im.size
        b = np.empty(w * h * im.channels, np.float32)
        im.pixels.foreach_get(b)
        z = b.reshape(h, w, -1)[::-1, :, 0]                   # baris 0 = atas
        np.save(p[:-4] + '.tmp.npy', np.log(np.clip(z, 1e-3, 1e7)).astype(np.float16))
        os.replace(p[:-4] + '.tmp.npy', p[:-4] + '.npy')
        bpy.data.images.remove(im)
        os.remove(os.path.join(tmp, e[0]))
    os.replace(s, p)
    print(f'>> s{i + 1:02d} {f:07.2f} {time.time() - q:.2f}s', flush=True)
if a.dalam:
    os.rmdir(tmp)
print('>> SIAP', flush=True)
