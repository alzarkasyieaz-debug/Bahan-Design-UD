"""Jadual 60 saat: 96 BPM, 1 bar = 2.5 s = 60 bingkai. Semua keadaan ialah fungsi tulen masa,
jadi bingkai boleh dirender dalam apa-apa urutan dan oleh beberapa proses serentak."""
import math
import bpy
import geo
import bahan as bh
import lama
import quba86
import sekitar
from asas import T, S3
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


# k: kunci kamera (u, kedudukan, sasaran, lensa); s0/s1: matahari (azimut 0 = selatan, + = timur; dongakan; tenaga; warna)
SHOTS = [
    dict(n='622 asas dan dinding', t=(0, 7.5), k=[(0, (18.5, -35, 1.8), (-1, -2, 3.0), 28), (.5, (15, -39.5, 4.8), (-.5, -3, 2.0), 28), (1, (5, -41, 12.6), (0, -3, .1), 27)],
         sky='fajar', s0=(80, 8, 5.4, (1, .68, .44)), s1=(72, 16, 5.4, (1, .78, .56)), ev=.05),
    dict(n='622 tiang dan pelepah', t=(7.5, 12.5), k=[(0, (-8.0, -9.6, 1.7), (2.6, 8, 2.7), 23), (.40, (-7.2, -11.2, 3.3), (2.4, 7, 2.0), 23), (.60, (-8, -17, 8.2), (1.5, 4, 1.2), 24), (1, (-13, -33, 17), (.5, -1, -.4), 25)],
         sky='pagi', s0=(62, 28, 4.4, (1, .86, .66)), s1=(48, 40, 4.6, (1, .92, .80)), ev=.05),
    dict(n='2 Hijrah kiblat', t=(12.5, 17.5), k=[(0, (-19, 29, 16), (2, -14, -1), 25), (1, (-26, 25, 23), (2.5, -19, -2), 25)],
         sky='siang', s0=(44, 44, 4.8, (1, .92, .80)), s1=(30, 50, 4.8, (1, .94, .84)), ev=-.08),
    dict(n='706-712 batu dan menara', t=(17.5, 25), k=[(0, (45, -35, 7), (0, -6, 4.0), 25), (.5, (41, -46, 15.5), (-1.5, -5, 6.0), 25), (1, (25, -57, 17.5), (-4, -3, 9.6), 25)],
         sky='siang', s0=(46, 40, 4.9, (1, .93, .80)), s1=(30, 46, 4.9, (1, .95, .84)), ev=-.10),
    dict(n='1829 dan 1968', t=(25, 32.5), k=[(0, (-60, 0, 5.0), (0, -2, 8.5), 25), (.45, (-73, -15, 15), (-4, -1, 11), 25), (1, (-64, -46, 29), (-2, -2, 6.5), 25)],
         sky='petang', s0=(-78, 34, 4.8, (1, .88, .70)), s1=(-86, 24, 4.8, (1, .82, .60)), ev=.0),
    dict(n='1984 dibina semula', t=(32.5, 40), k=[(0, (46, -70, 32), (-1, -2, 6.5), 25), (.42, (59, -92, 46), (0, -5, 1), 26), (1, (35, -94, 32), (0, -16, 8), 27)],
         sky='udara', s0=(-30, 40, 5.2, (1, .92, .78)), s1=(-42, 38, 5.2, (1, .91, .76)), ev=-.10),
    dict(n='1986 kubah, menara dan bandar', t=(40, 47.5), k=[(0, (-12.5, -55, 27.5), (0, -36.2, 21.3), 30), (.26, (-16.5, -58, 29), (0, -36, 21.3), 29), (.55, (-34, -80, 35), (0, -26, 15), 27), (1, (-72, -112, 41), (2, -8, 12), 27)],
         sky='udara', s0=(-52, 38, 5.2, (1, .91, .76)), s1=(-46, 42, 5.2, (1, .92, .78)), ev=-.08),
    dict(n='1987 kanvas halaman', t=(47.5, 52.5), k=[(0, (2.6, 20.2, 1.75), (0, -13, 15.0), 19), (.4, (2.1, 19.2, 1.8), (0, -13, 12.4), 19), (1, (1.0, 16.8, 1.95), (0, -14, 7.2), 19)],
         sky='siang', s0=(-24, 58, 5.0, (1, .95, .86)), s1=(-28, 57, 5.0, (1, .95, .86)), ev=.30, ev1=.72, neut=.8),
    dict(n='penutup malam', t=(52.5, 60), k=[(0, (-66, -101, 1.6), (-30.2, -29.5, 17.4), 21), (.4, (-68, -105, 2.9), (-32.5, -33, 18), 21), (1, (-72, -112, 7.2), (-38.2, -39.5, 18.6), 21)],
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
    for i in range(10):                                  # asas 622 dan dinding kiblat baharu
        ev.append((1.1 + .16 * i, -11 + 22 * (i % 5) / 4, -14.6 if i < 5 else 10.4, 1.0, 1))
        ev.append((14.5 + .07 * i, -12 + 24 * i / 9, -20.4, 1.5, 2))
    for i in range(6):
        ev.append((21.5 + .24 * i, -13.6, 7.6, 2.6 + .2 * i, 2))
    for i in range(18):                                  # 1984: masjid lama dirobohkan, debu di sepanjang kaki dinding
        k = i % 4
        u = geo.rnd(i, 3)
        x, y = ((-20 + 40 * u, -26), (20, -26 + 50 * u), (-20 + 40 * u, 24), (-20, -26 + 50 * u))[k]
        ev.append((32.80 + .60 * geo.rnd(i, 7), x, y, 2.9 + 1.4 * geo.rnd(i, 5), 2))
    for i in range(22):
        ev.append((34.8 + .05 * i, 27.4 if i % 2 else -26.5 + 53 * geo.rnd(i, 8), -46 + 92 * geo.rnd(i, 9) if i % 2 else -48.4, 2.0, 2))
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
        ob.matrix_world = T((x + math.cos(a) * r * 1.5 * e, y + math.sin(a) * r * 1.5 * e, s * .35)) @ S3(s, s, s * .62)
        ob.color = (1, 1, 1, .30 * (1 - u) ** 1.4)


def setup(threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geo.PIECES.clear()
    geo._BB.clear()
    DEBU.clear()
    sc = bpy.context.scene
    bh.build()
    bh.world()
    lama.build()
    quba86.build()
    sekitar.build()
    sekitar.tapis_jemaah(lambda t: kamera(t)[2])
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


def kamera(t):
    """(nombor syot, pecahan syot 0..1, kedudukan, sasaran, lensa) pada masa t."""
    i = syot(t)
    sh = SHOTS[i]
    u = (t - sh['t'][0]) / (sh['t'][1] - sh['t'][0])
    k = geo.ease_out(min(1, u / .96), 2.2) if i == len(SHOTS) - 1 else smooth(u, .55)
    if 'orbit' in sh:
        c, r, az, z, tz, lens = sh['orbit']
        return i, u, orbit(c, lerp(*r, k), lerp(*az, k), lerp(*z, k)), (c[0], c[1], lerp(*tz, k)), lens
    return (i, u, *laluan(sh['k'], k))


def at(t):
    """Tetapkan keseluruhan babak pada masa t."""
    i, u, loc, tgt, lens = kamera(t)
    sh = SHOTS[i]
    last = i == len(SHOTS) - 1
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
    bh.ctrl('LEPA', -200.0 if t < 41.9 else 200.0 if t >= 47.5 else -84.0 + 156.0 * smooth(ramp(t, 41.95, 44.55), .6))
    bh.ctrl('MODEN', geo.ease_io(ramp(t, 42.2, 44.6)))
    bh.ctrl('KAPUR', 2.4)
    bh.ctrl('SKY_N', sh.get('neut', 0.0 if last else .35))
    bh.ctrl('RIAK', t * .55)
    bh.ctrl('MALAM', .94 * geo.ease_io(ramp(t, 52.65, 54.1)) if last else 0.0)
    bpy.context.scene.view_settings.exposure = lerp(sh['ev'], sh.get('ev1', sh['ev']), geo.ease_io(ramp(u, .2, .75)))   # iris terbuka apabila halaman teduh
    geo.apply_time(t)
    quba86.set_kanvas(t, last)
    sekitar.set_kren(t)
    sekitar.set_jemaah(t, 0 if 47.5 <= t < 52.5 else 1 if last else -1)
    sekitar.set_merpati(t, (.5, 7.2, (34, -8, 9), (-52, 10, 17), 1.5) if t < 7.5 else (43.6, 47.45, (-70, -60, 40), (46, -30, 46), 1.8))
    set_debu(t)
