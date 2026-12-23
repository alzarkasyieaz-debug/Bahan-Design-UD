"""Jadual 60 saat: 96 BPM, 1 bar = 2.5 s = 60 bingkai. Semua keadaan ialah fungsi tulen masa,
jadi bingkai boleh dirender dalam apa-apa urutan dan oleh beberapa proses serentak."""
import math
import bpy
import geo
import bahan as bh
import zaman
import kubah
import moden
from geo import Vector

FPS, DUR = 24, 60.0

SKY = {
    'fajar': dict(SKY_H=(1.05, .72, .48), SKY_M=(.52, .58, .72), SKY_Z=(.16, .27, .50), GLOW_X=.93, GLOW_Y=.36, GLOW_A=.80, GLOW_C=(1.6, .80, .36),
                  CLOUD_L=(1.35, .95, .70), CLOUD_D=(.54, .48, .58), CLOUD_C=.52, CLOUD_A=.75, HAZE_C=(.92, .68, .50), HAZE_D=.00016, SKY_L=.46, SKY_V=.95),
    'pagi': dict(SKY_H=(.86, .82, .76), SKY_M=(.34, .54, .84), SKY_Z=(.08, .22, .55), GLOW_X=.9, GLOW_Y=.3, GLOW_A=.35, GLOW_C=(1.3, .95, .60),
                 CLOUD_L=(1.34, 1.18, 1.0), CLOUD_D=(.60, .62, .72), CLOUD_C=.53, CLOUD_A=.75, HAZE_C=(.76, .72, .70), HAZE_D=.00013, SKY_L=.70, SKY_V=1.0),
    'udara': dict(SKY_H=(.86, .82, .78), SKY_M=(.28, .50, .84), SKY_Z=(.06, .19, .52), GLOW_X=-.9, GLOW_Y=.3, GLOW_A=.25, GLOW_C=(1.3, .95, .60),
                  CLOUD_L=(1.34, 1.18, 1.0), CLOUD_D=(.60, .62, .72), CLOUD_C=.53, CLOUD_A=.75, HAZE_C=(.76, .73, .72), HAZE_D=.00012, SKY_L=.50, SKY_V=1.0),
    'siang': dict(SKY_H=(.72, .80, .90), SKY_M=(.22, .46, .84), SKY_Z=(.05, .17, .50), GLOW_X=0, GLOW_Y=1, GLOW_A=0, GLOW_C=(1, 1, 1),
                  CLOUD_L=(1.30, 1.27, 1.22), CLOUD_D=(.62, .69, .80), CLOUD_C=.54, CLOUD_A=.8, HAZE_C=(.66, .72, .82), HAZE_D=.00011, SKY_L=.78, SKY_V=1.0),
    'petang': dict(SKY_H=(1.02, .78, .54), SKY_M=(.34, .49, .76), SKY_Z=(.08, .19, .48), GLOW_X=-.85, GLOW_Y=.5, GLOW_A=.55, GLOW_C=(1.5, .86, .42),
                   CLOUD_L=(1.40, 1.10, .84), CLOUD_D=(.56, .53, .62), CLOUD_C=.51, CLOUD_A=.8, HAZE_C=(.86, .70, .56), HAZE_D=.00014, SKY_L=.62, SKY_V=.95),
    'malam': dict(SKY_H=(.36, .22, .24), SKY_M=(.060, .075, .19), SKY_Z=(.010, .018, .065), GLOW_X=-.75, GLOW_Y=.66, GLOW_A=.75, GLOW_C=(.95, .38, .20),
                  CLOUD_L=(.42, .24, .24), CLOUD_D=(.07, .06, .12), CLOUD_C=.52, CLOUD_A=.7, HAZE_C=(.13, .10, .15), HAZE_D=.00020, SKY_L=.38, SKY_V=.80, BINTANG=.9),
}


def orbit(c, r, az, z):
    a = math.radians(az)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a), z)


KH = kubah.KUBAH
# k: kunci kamera (u, kedudukan, sasaran, lensa); s0/s1: matahari (azimut 0 = selatan, + = timur; dongakan; tenaga; warna)
SHOTS = [
    dict(n='622 asas dan dinding', t=(0, 7.5), k=[(0, (-27, 1, 2.3), (5, 46, 4.6), 25), (.5, (-20, 1.5, 5.4), (6, 47, 2.6), 25), (1, (-9, 3, 12.5), (6.8, 50, .4), 25)],
         sky='fajar', s0=(78, 8, 5.4, (1, .68, .44)), s1=(70, 16, 5.4, (1, .78, .56)), ev=.05),
    dict(n='622 tiang dan pelepah', t=(7.5, 15), k=[(0, (5.5, 47.5, 1.7), (9.6, 64, 3.1), 24), (.42, (3.6, 42.5, 2.7), (8.6, 63, 2.5), 24), (.68, (-3, 27, 9.8), (7.5, 58, 1.6), 24), (1, (-17, 11, 18.5), (6, 54, 0), 25)],
         sky='pagi', s0=(62, 28, 4.4, (1, .86, .66)), s1=(48, 40, 4.6, (1, .92, .80)), ev=.05),
    dict(n='7 Hijrah', t=(15, 20), k=[(0, (-46, -14, 21), (0, 56, 0), 27), (1, (-60, 6, 33), (-2, 59, -2), 27)],
         sky='siang', s0=(34, 46, 4.8, (1, .92, .80)), s1=(20, 52, 4.8, (1, .94, .84)), ev=-.12),
    dict(n='707 batu dan empat menara', t=(20, 27.5), k=[(0, (84, -22, 27), (2, 58, 1), 25), (.5, (72, -48, 34), (0, 58, 4), 25), (1, (40, -70, 45), (-1.5, 58, 6), 25)],
         sky='siang', s0=(-26, 42, 4.9, (1, .93, .80)), s1=(-38, 33, 4.9, (1, .88, .72)), ev=-.10),
    dict(n='1279-1837 Kubah Hijau', t=(27.5, 35), orbit=(KH, (38, 33), (-82, -15), (24.5, 19.5), (17.6, 21.6), 30),
         sky='petang', s0=(-60, 30, 4.6, (1, .84, .64)), s1=(-72, 21, 4.6, (1, .78, .54)), ev=.0),
    dict(n='1848-1860 dewan Uthmaniyah', t=(35, 40), k=[(0, (-14, 99, 3.0), (4, 60, 7.2), 24), (.45, (-15, 103, 9), (4, 58, 7.5), 25), (1, (-17, 112, 29), (5, 50, 5.5), 27)],
         sky='petang', s0=(-112, 26, 4.8, (1, .86, .66)), s1=(-116, 20, 4.8, (1, .80, .58)), ev=.05),
    dict(n='1955 dan 1994', t=(40, 50), k=[(0, (-108, -66, 58), (0, 98, -4), 26), (.26, (-136, -104, 86), (2, 124, -12), 26), (.62, (-118, -186, 142), (2, 142, -18), 26), (1, (-34, -226, 158), (1, 142, -6), 26)],
         sky='udara', s0=(-62, 34, 5.4, (1, .90, .74)), s1=(-48, 38, 5.4, (1, .92, .78)), ev=-.12),
    dict(n='250 payung', t=(50, 55), k=[(0, (-108, -92, 4.6), (-8, 6, 17), 24), (.4, (-116, -101, 13), (-6, 10, 14), 24), (1, (-138, -134, 58), (-10, 40, -2), 26)],
         sky='pagi', s0=(66, 24, 4.6, (1, .84, .64)), s1=(56, 33, 4.7, (1, .90, .76)), ev=.0),
    dict(n='malam', t=(55, 60), k=[(0, (25.3, -31, 2.0), (28.5, 36, 23), 24), (.4, (25.2, -52, 9), (26, 36, 25), 25), (1, (24.5, -88, 27), (20, 45, 33.5), 27)],
         sky='malam', s0=(-60, 26, .10, (.55, .62, 1)), s1=(-60, 26, .10, (.55, .62, 1)), ev=.70),
]


def lerp(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b)) if hasattr(a, '__len__') else a + (b - a) * u


def smooth(u, k=.6):
    return u + (geo.ease_io(u) - u) * k


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def laluan(keys, u):
    """Kamera melalui semua kunci dengan lengkung Hermite (tangen mengikut jarak masa)."""
    f = [tuple(p) + tuple(q) + (l,) for _, p, q, l in keys]
    us = [k[0] for k in keys]
    n = len(us)
    m = []
    for i in range(n):
        a, b = max(0, i - 1), min(n - 1, i + 1)
        m.append(tuple((q - p) / (us[b] - us[a]) for p, q in zip(f[a], f[b])))
    i = max(j for j in range(n - 1) if us[j] <= u or j == 0)
    h = us[i + 1] - us[i]
    s = (u - us[i]) / h
    a, b, c, d = 2 * s ** 3 - 3 * s * s + 1, s ** 3 - 2 * s * s + s, -2 * s ** 3 + 3 * s * s, s ** 3 - s * s
    v = [a * p + b * h * mp + c * q + d * h * mq for p, mp, q, mq in zip(f[i], m[i], f[i + 1], m[i + 1])]
    return v[:3], v[3:6], v[6]


CAM, SUN, DEBU = {}, {}, []


def debu():
    """Kepulan debu lembut apabila bahagian berat mendarat."""
    me = bpy.data.meshes.new('debu')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(bh.M['debu'])
    ev = []
    for i, (x, y) in enumerate(((38.2, 17.2), (-41.2, 17.2), (-41.2, 112.2), (38.2, 112.2))):
        ev.append((24.15 + .30 * i, x, y, 3.2, 5))
    for x, y, t in ((-45.4, 190.5, 41.4), (43.9, 190.3, 41.58)):
        ev.append((t, x, y, 5.5, 4))
    for i, (x, y, h) in enumerate([m for m in moden.PETA['menara'] if m[2] > 100]):
        ev.append((41.95 + .75 + .26 * i + .43, x, y, 9, 5))
    x0, x1, y0, y1 = zaman.B
    for i in range(9):                                   # dinding 7 H naik
        ev.append((16.2 + .07 * i, x0 - .5, y1 - 5.5 * i, 1.7, 2))
        ev.append((16.2 + .07 * i, x0 + 6 * i, y0 - 1 if x0 + 6 * i < -8 else y1 + 1, 1.7, 2))
    for i in range(12):
        ev.append((1.3 + .16 * i, -8 + 30 * (i % 6) / 5, 33.2 if i < 6 else 70, 1.0, 1))
    for t, x, y, r, n in ev:
        for j in range(n):
            a = geo.rnd(x, y, j) * 6.283
            ob = bpy.data.objects.new('debu', me)
            bpy.context.scene.collection.objects.link(ob)
            ob.matrix_world = geo.HIDDEN
            DEBU.append((ob, t, x, y, r * (.7 + .6 * geo.rnd(j, x)), a))


def set_debu(t):
    for ob, t0, x, y, r, a in DEBU:
        u = (t - t0) / 1.5
        if not 0 <= u < 1:
            if ob.matrix_world.translation.z > -300:
                ob.matrix_world = geo.HIDDEN
            continue
        e = geo.ease_out(u)
        s = r * (.35 + 1.0 * e)
        ob.matrix_world = zaman.T((x + math.cos(a) * r * 1.5 * e, y + math.sin(a) * r * 1.5 * e, s * .35)) @ zaman.S3(s, s, s * .62)
        ob.color = (1, 1, 1, .30 * (1 - u) ** 1.4)


def setup(threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geo.PIECES.clear()
    geo._BB.clear()
    DEBU.clear()
    sc = bpy.context.scene
    bh.build()
    bh.world()
    zaman.build()
    kubah.build()
    moden.build()
    debu()
    sun = bpy.data.lights.new('matahari', 'SUN')
    sun.angle = math.radians(.9)
    SUN['d'], SUN['o'] = sun, bpy.data.objects.new('matahari', sun)
    cam = bpy.data.cameras.new('kamera')
    cam.clip_start, cam.clip_end = .3, 60000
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
    c.transparent_max_bounces = 16
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3.0
    c.sample_clamp_direct = 12.0
    c.use_fast_gi = True
    c.ao_bounces_render = 1
    c.use_light_tree = False
    sc.world.light_settings.distance = 14.0
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            pass
    return sc


def syot(t):
    return next((i for i, s in enumerate(SHOTS) if s['t'][0] <= t < s['t'][1]), len(SHOTS) - 1)


def at(t):
    """Tetapkan keseluruhan babak pada masa t."""
    i = syot(t)
    sh = SHOTS[i]
    u = (t - sh['t'][0]) / (sh['t'][1] - sh['t'][0])
    last = i == len(SHOTS) - 1
    k = geo.ease_out(min(1, u / .96), 2.2) if last else smooth(u, .55)
    if 'orbit' in sh:
        c, r, az, z, tz, lens = sh['orbit']
        loc, tgt = orbit(c, lerp(*r, k), lerp(*az, k), lerp(*z, k)), (c[0], c[1], lerp(*tz, k))
    else:
        loc, tgt, lens = laluan(sh['k'], k)
    CAM['o'].location = loc
    CAM['o'].rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM['d'].lens = lens
    az, el, en, col = (lerp(p, q, u) for p, q in zip(sh['s0'], sh['s1']))
    SUN['o'].rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    SUN['d'].energy, SUN['d'].color = en, col
    bh.ctrl('BINTANG', 0.0)
    for n, v in SKY[sh['sky']].items():
        bh.ctrl(n, (*v, 1.0) if hasattr(v, '__len__') else v)
    bh.ctrl('CLOUD_T', t * .05 + 3.1 * i)
    bh.ctrl('HIJAU', -2.0 + 18.5 * smooth(ramp(t, 32.72, 34.25), .7))
    bh.ctrl('MODEN', geo.ease_io(ramp(t, 42.2, 44.6)))
    bh.ctrl('KAPUR', 6.0 if t < 21.3 else 6.0 - 4.5 * ramp(t, 21.3, 22.2))
    bh.ctrl('MALAM', .94 * geo.ease_io(ramp(t, 55.1, 56.45)) if last else 0.0)
    bpy.context.scene.view_settings.exposure = sh['ev']
    geo.apply_time(t)
    moden.set_kubah27(t)
    moden.set_payung(t, last)
    moden.set_kren(t)
    moden.set_jemaah(t, t >= 50, (loc[0], loc[1], 17 if last else 13))
    moden.set_merpati(t, (.6, 7.2, (-46, 30, 8), (62, 66, 17), 1.5) if t < 7.5 else (50.3, 54.8, (-128, -64, 9), (40, 40, 40), 1.7))
    set_debu(t)
