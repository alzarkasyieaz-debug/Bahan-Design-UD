"""Babak Blender: membina satu set ('badar_lama', 'badar_kini', 'madinah', 'laluan') dan menetapkan kamera, cahaya dan langit pada masa t.
Setiap set statik; hanya kamera dan matahari bergerak, jadi bingkai boleh dirender dalam apa-apa urutan."""
import math
import os
import sys
import bpy
from mathutils import Vector
import bahan as bh
import kamera as km
from asas import ease_io, lerp

SKY = {
    'pagi': dict(SKY_H=(.98, .76, .54), SKY_M=(.34, .50, .78), SKY_Z=(.085, .21, .52), GLOW_A=.50, GLOW_C=(1.5, .95, .52), SUN_C=(1, .80, .52), HALO=1.0, BINTANG=0.0,
                 CLOUD_L=(1.30, 1.06, .84), CLOUD_D=(.62, .60, .68), CLOUD_C=.51, CLOUD_A=.55, HAZE_C=(.72, .645, .60), HAZE_S=(1.25, .90, .56), HAZE_G=.75, HAZE_D=.000064, HAZE_H=520.0, SKY_L=.52, SKY_N=.45),
    'siang': dict(SKY_H=(.74, .80, .88), SKY_M=(.25, .46, .82), SKY_Z=(.055, .17, .50), GLOW_A=.15, GLOW_C=(1.2, 1.0, .8), SUN_C=(1, .95, .85), HALO=1.0, BINTANG=0.0,
                  CLOUD_L=(1.25, 1.20, 1.12), CLOUD_D=(.66, .70, .78), CLOUD_C=.52, CLOUD_A=.6, HAZE_C=(.64, .68, .74), HAZE_S=(1.0, .92, .80), HAZE_G=.4, HAZE_D=.000050, HAZE_H=520.0, SKY_L=.62, SKY_N=.55),
    'angkasa': dict(SKY_H=(.62, .74, .90), SKY_M=(.16, .34, .70), SKY_Z=(.03, .10, .34), GLOW_A=.1, GLOW_C=(1.2, 1.0, .8), SUN_C=(1, .95, .85), HALO=1.0, BINTANG=0.0,
                    CLOUD_L=(1.1, 1.1, 1.1), CLOUD_D=(.7, .75, .8), CLOUD_C=.9, CLOUD_A=.0, HAZE_C=(.58, .66, .78), HAZE_S=(.9, .88, .82), HAZE_G=.2, HAZE_D=.00125, HAZE_H=60.0, SKY_L=.55, SKY_N=.5),
    'cerah': dict(SKY_H=(.80, .82, .84), SKY_M=(.24, .45, .80), SKY_Z=(.050, .165, .49), GLOW_A=.25, GLOW_C=(1.3, 1.05, .78), SUN_C=(1, .92, .78), HALO=1.0, BINTANG=0.0,
                  CLOUD_L=(1.28, 1.20, 1.10), CLOUD_D=(.64, .67, .74), CLOUD_C=.49, CLOUD_A=.70, HAZE_C=(.62, .645, .68), HAZE_S=(1.05, .93, .76), HAZE_G=.45, HAZE_D=.000040, HAZE_H=560.0, SKY_L=.60, SKY_N=.50),
    'petang': dict(SKY_H=(.98, .76, .52), SKY_M=(.32, .48, .76), SKY_Z=(.075, .18, .46), GLOW_A=.60, GLOW_C=(1.5, .88, .42), SUN_C=(1, .76, .46), HALO=1.0, BINTANG=0.0,
                   CLOUD_L=(1.36, 1.06, .78), CLOUD_D=(.58, .55, .62), CLOUD_C=.50, CLOUD_A=.6, HAZE_C=(.72, .60, .51), HAZE_S=(1.25, .84, .46), HAZE_G=.85, HAZE_D=.000085, HAZE_H=460.0, SKY_L=.50, SKY_N=.40),
    'senja': dict(SKY_H=(.92, .47, .18), SKY_M=(.27, .30, .46), SKY_Z=(.040, .085, .245), GLOW_A=.90, GLOW_C=(1.55, .64, .16), SUN_C=(1, .55, .25), HALO=.9, BINTANG=0.0,
                  CLOUD_L=(1.30, .62, .36), CLOUD_D=(.26, .19, .28), CLOUD_C=.48, CLOUD_A=.7, HAZE_C=(.30, .225, .225), HAZE_S=(1.05, .52, .19), HAZE_G=1.0, HAZE_D=.000075, HAZE_H=480.0, SKY_L=.60, SKY_N=.2),
    'fajar': dict(SKY_H=(.95, .47, .17), SKY_M=(.22, .27, .45), SKY_Z=(.035, .080, .235), GLOW_A=.95, GLOW_C=(1.75, .74, .18), SUN_C=(1, .66, .32), HALO=1.0, BINTANG=.04,
                  CLOUD_L=(1.30, .60, .27), CLOUD_D=(.22, .175, .26), CLOUD_C=.49, CLOUD_A=.75, HAZE_C=(.20, .165, .19), HAZE_S=(1.10, .52, .17), HAZE_G=1.0, HAZE_D=.00011, HAZE_H=300.0, SKY_L=.85, SKY_N=.15),
    'fajar2': dict(SKY_H=(1.02, .62, .32), SKY_M=(.28, .37, .60), SKY_Z=(.055, .125, .34), GLOW_A=.60, GLOW_C=(1.7, .84, .32), SUN_C=(1, .70, .38), HALO=1.0, BINTANG=0.0,
                   CLOUD_L=(1.42, .84, .52), CLOUD_D=(.40, .33, .42), CLOUD_C=.47, CLOUD_A=.85, HAZE_C=(.46, .36, .34), HAZE_S=(1.2, .66, .30), HAZE_G=.9, HAZE_D=.000085, HAZE_H=360.0, SKY_L=.70, SKY_N=.3),
    'hujan': dict(SKY_H=(.050, .062, .092), SKY_M=(.024, .031, .050), SKY_Z=(.012, .016, .028), GLOW_A=0.0, GLOW_C=(.2, .2, .3), SUN_C=(.8, .9, 1), HALO=0.0, BINTANG=0.0,
                  CLOUD_L=(.085, .098, .135), CLOUD_D=(.026, .032, .048), CLOUD_C=.36, CLOUD_A=1.0, HAZE_C=(.034, .042, .064), HAZE_S=(.03, .035, .05), HAZE_G=0.0, HAZE_D=.0011, HAZE_H=260.0, SKY_L=1.7, SKY_N=.15),
}
CAM, SUN, KHAS = {}, {}, {}


def setup(nama, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bh.asas_bahan()
    bh.world()
    f = os.environ['BADAR_OLAH']
    if nama.startswith('badar'):
        import badar
        bh.build_badar(f)
        z = nama[6:]
        T = badar.tanah(z, z == 'lama')
        KHAS['batu'] = badar.batu_malaikat(T)
        (badar.lama if z == 'lama' else badar.kini)(T)
        if z == 'lama':
            KHAS['malam'] = badar.malam(T)
    elif nama == 'madinah':
        import madinah
        bh.build_madinah(f)
        madinah.build()
    else:
        import laluan
        laluan.build()
    sun = bpy.data.lights.new('matahari', 'SUN')
    sun.angle = math.radians(.6)
    SUN['d'], SUN['o'] = sun, bpy.data.objects.new('matahari', sun)
    cam = bpy.data.cameras.new('kamera')
    cam.clip_start, cam.clip_end = .1, 120000
    CAM['d'], CAM['o'] = cam, bpy.data.objects.new('kamera', cam)
    for o in (SUN['o'], CAM['o']):
        sc.collection.objects.link(o)
    sc.camera = CAM['o']
    r = sc.render
    r.engine = 'CYCLES'
    r.fps = km.FPS
    r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.compression = 15
    r.threads_mode = 'FIXED' if threads else 'AUTO'
    if threads:
        r.threads = threads
    c = sc.cycles
    c.device = 'CPU'
    c.use_adaptive_sampling = False
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'FAST'
    c.denoising_quality = 'BALANCED'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 2, 2, 1, 1
    c.transparent_max_bounces = 8
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3.0
    c.sample_clamp_direct = 12.0
    c.use_fast_gi = True
    c.ao_bounces_render = 1
    c.use_light_tree = False
    sc.world.light_settings.distance = 40.0
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    return sc


def matahari(az, el, en, col):
    a, e = math.radians(az), math.radians(el)
    SUN['o'].rotation_euler = (math.pi / 2 - e, 0, a)
    SUN['d'].energy, SUN['d'].color = en, col
    for n, v in zip(('SUN_X', 'SUN_Y', 'SUN_Z'), (math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))):
        bh.ctrl(n, v)


def at(t, i=None, kam=None):
    """Tetapkan keseluruhan babak pada masa t."""
    i, u, loc, tgt, lens = km.kamera(t, i)
    sh = km.SHOTS[i]
    if kam:
        loc, tgt, lens = kam
    CAM['o'].location = loc
    CAM['o'].rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM['d'].lens = lens
    matahari(*(lerp(p, q, u) for p, q in zip(sh['s0'], sh['s1'])))
    for n, v in SKY[sh['sky']].items():
        v = sh.get('jerebu', {}).get(n, v)
        bh.ctrl(n, (*v, 1.0) if hasattr(v, '__len__') else v)
    bh.ctrl('MODEN', 1.0 if sh['set'] == 'badar_kini' else 0.0)
    bh.ctrl('PIKSEL', 36.0 / (lens * km.W))
    bh.ctrl('CLOUD_T', t * .010 + 3.1 * i)
    bh.ctrl('MALAM', lerp(*sh.get('malam', (0.0, 0.0)), ease_io(u)))
    bh.ctrl('BASAH', sh.get('basah', 0.0))
    for o in KHAS.get('malam', ()):
        o.hide_render = not sh.get('api')
    if 'batu' in KHAS:                                        # batu halus di Jabal Malaikat hanya apabila kamera dekat
        for o in KHAS['batu']:
            o.hide_render = sh['n'] in ('dua pasukan', 'malam hujan', 'fajar', 'makam syuhada', 'penutup', 'badar kini') and o.name.startswith('semak')
    bpy.context.scene.view_settings.exposure = lerp(*sh['ev'], ease_io(u)) if isinstance(sh['ev'], tuple) else sh['ev']
    return loc, tgt, lens
