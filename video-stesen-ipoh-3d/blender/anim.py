"""Jadual 30 saat: 96 BPM, 1 bar = 2.5 s = 60 bingkai. Setiap syot = 2 bar (5 s).
Semua keadaan ialah fungsi tulen masa, jadi bingkai boleh dirender dalam apa-apa urutan."""
import math
import bpy
import geo
import materials as mt
import station
import tapak
from geo import Vector

FPS, DUR = 24, 30.0

SKY = {
    'fajar': dict(SKY_H=(1.05, .70, .46), SKY_M=(.50, .58, .74), SKY_Z=(.15, .27, .52), GLOW_X=-.95, GLOW_Y=.30, GLOW_A=.75, GLOW_C=(1.5, .72, .32),
                  CLOUD_L=(1.35, .92, .66), CLOUD_D=(.52, .48, .60), CLOUD_C=.48, CLOUD_A=.9, HAZE_C=(.95, .66, .46), HAZE_D=.00058, SKY_L=.46, SKY_V=.95),
    'siang': dict(SKY_H=(.62, .78, .95), SKY_M=(.20, .44, .84), SKY_Z=(.045, .16, .50), GLOW_X=0, GLOW_Y=1, GLOW_A=0, GLOW_C=(1, 1, 1),
                  CLOUD_L=(1.30, 1.28, 1.24), CLOUD_D=(.60, .68, .80), CLOUD_C=.49, CLOUD_A=.95, HAZE_C=(.56, .70, .88), HAZE_D=.00048, SKY_L=.80, SKY_V=1.0),
    'petang': dict(SKY_H=(1.0, .78, .55), SKY_M=(.30, .48, .78), SKY_Z=(.07, .18, .48), GLOW_X=.7, GLOW_Y=.7, GLOW_A=.5, GLOW_C=(1.4, .85, .45),
                   CLOUD_L=(1.40, 1.12, .88), CLOUD_D=(.55, .55, .66), CLOUD_C=.49, CLOUD_A=.9, HAZE_C=(.84, .68, .56), HAZE_D=.00055, SKY_L=.66, SKY_V=.95),
    'senja': dict(SKY_H=(1.05, .44, .18), SKY_M=(.31, .23, .50), SKY_Z=(.035, .06, .24), GLOW_X=-.42, GLOW_Y=.91, GLOW_A=.9, GLOW_C=(1.9, .74, .22),
                  CLOUD_L=(1.35, .50, .36), CLOUD_D=(.23, .16, .32), CLOUD_C=.46, CLOUD_A=.92, HAZE_C=(.42, .27, .36), HAZE_D=.0008, SKY_L=.36, SKY_V=.82),
}


def orbit(c, r, az, z):
    a = math.radians(az)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a), z)


DC = (0, -4.6, 0)
# cam: (kedudukan, sasaran, lensa); sun: (azimut: negatif = dari kiri hadapan, dongakan, tenaga, warna)
SHOTS = [
    dict(t=(0, 5), a=((-78, -86, 31), (-2, 8, 7.5), 30), b=((-40, -55, 14), (7, 6, 5.0), 28), sky='fajar', s0=(-80, 10, 6.6, (1, .60, .32)), s1=(-68, 21, 6.2, (1, .76, .52)), ev=-.05),
    dict(t=(5, 10), a=((-33, -23.5, 3.6), (-14, 0, 4.4), 25), b=((7, -27.5, 5.2), (19, 0, 5.2), 25), sky='siang', s0=(-62, 30, 4.4, (1, .90, .76)), s1=(-22, 52, 4.8, (1, .95, .88)), ev=.0),
    dict(t=(10, 15), a=((37, -36, 4.5), (13, 0, 9.0), 25), b=((22, -51, 25), (4, 2, 10.6), 26), sky='siang', s0=(8, 56, 4.8, (1, .96, .90)), s1=(46, 36, 4.6, (1, .90, .78)), ev=.0),
    dict(t=(15, 20), a=(orbit(DC, 25, -64, 21.5), (0, -4.6, 18.8), 36), b=(orbit(DC, 25, 24, 30.5), (0, -4.6, 20.4), 36), sky='petang', s0=(-66, 26, 4.4, (1, .82, .62)), s1=(-20, 44, 4.7, (1, .92, .80)), ev=.0),
    dict(t=(20, 25), a=((56, -66, 29), (4, 0, 7.5), 25), b=((20, -97, 25), (2, 0, 7.0), 25), sky='siang', s0=(-54, 36, 5.4, (1, .91, .76)), s1=(-28, 48, 5.4, (1, .94, .84)), ev=-.22),
    dict(t=(25, 30), a=((0, -33, 2.7), (0, 0, 9.4), 24), b=((0, -97, 6.6), (0, 0, 17.2), 24), sky='senja', s0=(-60, 14, .40, (1, .52, .40)), s1=(-60, 8, .16, (.80, .45, .62)), ev=.60),
]


def lerp(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b)) if hasattr(a, '__len__') else a + (b - a) * u


def smooth(u, k=.6):
    return u + (geo.ease_io(u) - u) * k


CAM, SUN = {}, {}


def setup(engine_threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geo.PIECES.clear()
    geo._BB.clear()
    sc = bpy.context.scene
    mt.build()
    mt.world()
    station.build()
    tapak.build()
    sun = bpy.data.lights.new('matahari', 'SUN')
    sun.angle = math.radians(.9)
    SUN['d'], SUN['o'] = sun, bpy.data.objects.new('matahari', sun)
    cam = bpy.data.cameras.new('kamera')
    cam.clip_start, cam.clip_end = .3, 9000
    CAM['d'], CAM['o'] = cam, bpy.data.objects.new('kamera', cam)
    for o in (SUN['o'], CAM['o']):
        sc.collection.objects.link(o)
    sc.camera = CAM['o']
    r = sc.render
    r.engine = 'CYCLES'
    r.fps = FPS
    r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.compression = 15
    r.threads_mode = 'FIXED' if engine_threads else 'AUTO'
    if engine_threads:
        r.threads = engine_threads
    c = sc.cycles
    c.device = 'CPU'
    c.use_adaptive_sampling = False
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'FAST'
    c.denoising_quality = 'BALANCED'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 2, 2, 1, 1
    c.transparent_max_bounces = 24
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3.0
    c.sample_clamp_direct = 12.0
    c.use_fast_gi = True
    c.ao_bounces_render = 1
    c.use_light_tree = False                             # hanya matahari + lampu titik
    sc.world.light_settings.distance = 14.0
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    return sc


def train_x(t):
    if t < 6:
        return -75 + 25.0 * t                             # melintas tapak kosong
    return 150 - 118 * geo.ease_out(min(1, max(0, (t - 21.0) / 5.5)), 2)


def at(t):
    """Tetapkan keseluruhan babak pada masa t."""
    sh = next((s for s in SHOTS if s['t'][0] <= t < s['t'][1]), SHOTS[-1])
    u = (t - sh['t'][0]) / (sh['t'][1] - sh['t'][0])
    last = sh is SHOTS[-1]
    k = geo.ease_out(min(1, u / .93), 2.4) if last else smooth(u)
    loc, tgt, lens = (lerp(p, q, k) for p, q in zip(sh['a'], sh['b']))
    if sh is SHOTS[3]:                                     # orbit sebenar mengelilingi kubah
        loc = orbit(DC, lerp(26, 23.5, k), lerp(-64, 24, k), lerp(21.5, 30.5, k))
    CAM['o'].location = loc
    CAM['o'].rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM['d'].lens = lens
    az, el, en, col = (lerp(p, q, u) for p, q in zip(sh['s0'], sh['s1']))
    SUN['o'].rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    SUN['d'].energy, SUN['d'].color = en, col
    for n, v in SKY[sh['sky']].items():
        mt.ctrl(n, (*v, 1.0) if hasattr(v, '__len__') else v)
    mt.ctrl('CLOUD_T', t * .085 + 3.1 * SHOTS.index(sh))
    mt.ctrl('FRONT', lerp(-7, 86, smooth(min(1, (t - 20.05) / 2.9), .35)) if t > 20.05 else -60)
    mt.ctrl('CHALK_E', 5.0 if t < 3.2 else 5.0 - 3.6 * min(1, (t - 3.2) / 1.6))
    mt.ctrl('LAMP_E', 0.35 if not last else .35 + 8 * min(1, max(0, (t - 25.35) / .6)))
    mt.ctrl('WIN_E', 0.0 if not last else 1.5 * min(1, max(0, (t - 26.6) / 1.2)))
    bpy.context.scene.view_settings.exposure = sh['ev']
    geo.apply_time(t)
    tapak.set_workers(t)
    tapak.set_cranes(t)
    tapak.set_lights(t, last)
    tapak.set_train(t, train_x, t < 5 or 20 <= t < 25)
