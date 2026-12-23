"""Jadual 60 saat: 96 BPM, 1 bar = 2.5 s = 60 bingkai. Semua keadaan ialah fungsi tulen masa,
jadi bingkai boleh dirender dalam apa-apa urutan dan oleh beberapa proses serentak.

Koordinat: meter, asalan = Kaabah, +X timur, +Y utara, z = 0 di lantai mataf."""
import math
import os
import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator as PCH
from mathutils import Vector
import bahan as bh
import bandar
import haram
import nur
from asas import ease_io, ease_out, lerp, ramp

FPS, DUR = 24, 60.0
_d = np.load(os.path.join(os.environ['NUR_OLAH'], 'nur3.npz'))
_p = np.load(os.path.join(os.environ['NUR_OLAH'], 'puncak.npz'))
P = _d['P']
PUNCAK = np.array([P[0] + _d['puncak'][0], P[1] + _d['puncak'][1], _d['puncak'][2]])
GUA = np.array([P[0] + _d['gua'][0], P[1] + _d['gua'][1], float(_p['zg'])])
KEL = _p['kel']                                              # arah keluar pintu gua (timur laut)

SKY = {
    'pagi': dict(SKY_H=(.98, .74, .50), SKY_M=(.36, .50, .76), SKY_Z=(.09, .21, .50), GLOW_A=.55, GLOW_C=(1.5, .92, .48), SUN_C=(1, .80, .52), HALO=1.0, BINTANG=0.0,
                 CLOUD_L=(1.30, 1.05, .82), CLOUD_D=(.62, .60, .68), CLOUD_C=.50, CLOUD_A=.55, HAZE_C=(.70, .62, .57), HAZE_S=(1.30, .90, .54), HAZE_G=.8, HAZE_D=.000098, HAZE_H=420.0, SKY_L=.52, SKY_N=.45),
    'siang': dict(SKY_H=(.74, .80, .88), SKY_M=(.25, .46, .82), SKY_Z=(.055, .17, .50), GLOW_A=.15, GLOW_C=(1.2, 1.0, .8), SUN_C=(1, .95, .85), HALO=1.0, BINTANG=0.0,
                  CLOUD_L=(1.25, 1.20, 1.12), CLOUD_D=(.66, .70, .78), CLOUD_C=.52, CLOUD_A=.6, HAZE_C=(.66, .67, .69), HAZE_S=(1.0, .92, .80), HAZE_G=.4, HAZE_D=.000060, HAZE_H=520.0, SKY_L=.62, SKY_N=.55),
    'petang': dict(SKY_H=(.96, .76, .54), SKY_M=(.32, .48, .76), SKY_Z=(.075, .18, .46), GLOW_A=.55, GLOW_C=(1.5, .90, .44), SUN_C=(1, .78, .48), HALO=1.0, BINTANG=0.0,
                   CLOUD_L=(1.36, 1.08, .82), CLOUD_D=(.58, .56, .64), CLOUD_C=.50, CLOUD_A=.6, HAZE_C=(.74, .63, .54), HAZE_S=(1.25, .85, .48), HAZE_G=.8, HAZE_D=.000085, HAZE_H=480.0, SKY_L=.50, SKY_N=.45),
    'senja': dict(SKY_H=(.90, .46, .17), SKY_M=(.27, .29, .44), SKY_Z=(.040, .080, .235), GLOW_A=.90, GLOW_C=(1.55, .62, .14), SUN_C=(1, .55, .25), HALO=.8, BINTANG=0.0,
                  CLOUD_L=(1.30, .62, .36), CLOUD_D=(.26, .19, .28), CLOUD_C=.48, CLOUD_A=.7, HAZE_C=(.27, .205, .215), HAZE_S=(1.05, .50, .17), HAZE_G=1.0, HAZE_D=.000075, HAZE_H=480.0, SKY_L=.55, SKY_N=.2),
    'malam': dict(SKY_H=(.036, .052, .100), SKY_M=(.013, .020, .050), SKY_Z=(.004, .007, .023), GLOW_A=0.0, GLOW_C=(.2, .2, .3), SUN_C=(.8, .9, 1), HALO=0.0, BINTANG=1.0,
                  CLOUD_L=(.05, .06, .09), CLOUD_D=(.02, .025, .04), CLOUD_C=.56, CLOUD_A=.35, HAZE_C=(.020, .026, .046), HAZE_S=(.03, .035, .05), HAZE_G=0.0, HAZE_D=.000085, HAZE_H=520.0, SKY_L=1.9, SKY_N=.15),
    'fajar': dict(SKY_H=(.92, .45, .15), SKY_M=(.20, .255, .43), SKY_Z=(.030, .070, .215), GLOW_A=.95, GLOW_C=(1.75, .72, .16), SUN_C=(1, .66, .32), HALO=1.0, BINTANG=.10,
                  CLOUD_L=(1.25, .56, .24), CLOUD_D=(.20, .16, .25), CLOUD_C=.49, CLOUD_A=.75, HAZE_C=(.155, .130, .165), HAZE_S=(1.05, .47, .14), HAZE_G=1.0, HAZE_D=.000080, HAZE_H=360.0, SKY_L=.75, SKY_N=.15),
}


def di_gua(x, y, z):
    """Koordinat tempatan gua: x ke kiri pemandang yang menghadap pintu, y keluar pintu (timur laut), z dari lantai."""
    return (GUA[0] + KEL[1] * x + KEL[0] * y, GUA[1] - KEL[0] * x + KEL[1] * y, GUA[2] + z)


def pk(x, y, z):
    return (PUNCAK[0] + x, PUNCAK[1] + y, PUNCAK[2] + z)


HENTI, ARAH = (62, 88, 26), (220.5, -3.95)                    # kedudukan dan arah kamera ketika senja bertukar menjadi malam 610 M
# k: kunci kamera (u, kedudukan, sasaran atau (azimut, dongakan), lensa); s0/s1: matahari (azimut 0 = selatan, + = timur; dongakan; tenaga; warna)
SHOTS = [
    dict(n='bandar Makkah pagi', t=(0, 7.5), k=[(0, (2050, 1350, 520), (-60, -260, 130), 30), (1, (1010, 760, 372), (-60, -260, 185), 28)],
         sky='pagi', s0=(95, 13, 4.6, (1, .74, .48)), s1=(92, 17, 4.8, (1, .78, .54)), ev=.0),
    dict(n='Masjidil Haram', t=(7.5, 12.5), k=[(0, (150, 560, 238), (-30, -200, 178), 22), (.45, (105, 420, 214), (-20, -120, 100), 23), (1, (62, 208, 152), (0, -6, 6), 26)],
         sky='siang', s0=(70, 36, 4.8, (1, .91, .78)), s1=(66, 38, 4.8, (1, .92, .80)), ev=-.05, tawaf=1, licin=.5),
    dict(n='kedudukan', t=(12.5, 20), k=[(0, (520, -1250, 1250), (90, 120, 0), 28), (.50, (1750, -2650, 3000), (1250, 1150, 40), 27), (1, (2300, -3200, 3700), (1700, 1700, 60), 27)],
         sky='siang', s0=(58, 42, 4.6, (1, .90, .74)), s1=(54, 43, 4.6, (1, .90, .75)), ev=-.45, garis=(.18, .60, 0, 1), sinar=1, licin=.6),
    dict(n='menyusuri garis', t=(20, 27.5), k=[(0, (760, 560, 420), (2500, 2700, 230), 27), (1, (2650, 2900, 430), (3480, 3960, 270), 30)],
         sky='petang', s0=(66, 40, 4.9, (1, .88, .70)), s1=(70, 38, 4.9, (1, .87, .68)), ev=-.05, garis=(-1, 0, .60, 0), sinar=.7),
    dict(n='Jabal Nur', t=(27.5, 35), orbit=((PUNCAK[0] + 20, PUNCAK[1] - 40), (760, 520), (-26, 58), (470, 520), (225, 262), 30),
         sky='petang', s0=(92, 31, 5.0, (1, .84, .62)), s1=(90, 32, 5.0, (1, .84, .62)), ev=.0, sinar2=1, pendaki=1),
    dict(n='laluan ke puncak', t=(35, 42.5), k=[(0, pk(330, -40, -60), (275.5, 5.5), 28), (.5, pk(190, 90, 10), (245.0, -4.5), 27), (1, pk(*HENTI), ARAH, 27)],
         sky='senja', s0=(-70, 6, 3.4, (1, .56, .28)), s1=(-71, 2.2, 2.2, (1, .46, .22)), ev=.05, malam=(.20, 1.9), pendaki=1, brek=.45),
    dict(n='Gua Hira 610', t=(42.5, 52.5), turun=1,
         sky='malam', s0=(64, 38, 1.0, (.42, .60, 1)), s1=(64, 38, 2.3, (.50, .67, 1)), ev=(1.25, 1.50), moden=0),
    dict(n='fajar', t=(52.5, 60), k=[(0, (2470, 4390, 190), (3470, 3960, 285), 34), (1, (2330, 4445, 232), (3470, 3960, 318), 32)],
         sky='fajar', s0=(64.6, 4.2, 3.4, (1, .58, .28)), s1=(64.6, 8.6, 4.2, (1, .64, .34)), ev=-.12, malam=(1.9, .9)),
]


def orbit(c, r, az, z):
    a = math.radians(az)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a), z)


def smooth(u, k=.6):
    return u + (ease_io(u) - u) * k


def brek(u, a):
    """Laju tetap hingga u = a, kemudian perlahan sehingga berhenti di hujung."""
    v = 2 / (1 + a)
    return v * u if u < a else v * (a + (1 - a) * (1 - (1 - (u - a) / (1 - a)) ** 2) / 2)


def laluan(keys, u):
    """Kamera melalui semua kunci dengan lengkung Hermite (tangen mengikut jarak masa)."""
    f = [tuple(p) + (tuple(q) if len(q) == 3 else (*q, 0.0)) + (l,) for _, p, q, l in keys]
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
    return v[:3], v[3:6] if len(keys[0][2]) == 3 else ke(v[:3], v[3], v[4]), v[6]


def ke(loc, az, el, d=100.0):
    """Titik sasaran d meter dari loc mengikut azimut kompas dan dongakan (darjah)."""
    a, e = math.radians(az), math.radians(el)
    return [loc[0] + d * math.sin(a) * math.cos(e), loc[1] + d * math.cos(a) * math.cos(e), loc[2] + d * math.sin(e)]


def turun(u):
    """Syot 610 M: dari atas puncak, melepasi puncak, lalu turun perlahan ke hadapan pintu gua."""
    a, b = .22, .58                                          # pecut, kemudian perlahan sehingga hampir berhenti
    v = 1 / (1 - a / 2 - b / 2)
    s = v * u * u / (2 * a) if u < a else v * (u - a / 2) if u < 1 - b else 1 - v * (1 - u) ** 2 / (2 * b)
    P0 = np.array(pk(*HENTI)) - GUA
    x0, y0 = P0[0] * KEL[1] - P0[1] * KEL[0], P0[0] * KEL[0] + P0[1] * KEL[1]
    q = .42
    D = (y0 ** q + (6.6 ** q - y0 ** q) * s) ** (1 / q)
    J = (6.6, 11, 18, 30, 50, 80, 115, 160, y0)
    z = float(PCH(J, (1.65, 3.0, 5.8, 11.5, 22.0, 38.0, 52.5, 60.0, P0[2]))(D))
    x = float(PCH(J, (.55, .8, 1.4, 2.0, 0.0, -5.0, -7.0, -4.5, x0))(D))
    loc = di_gua(x, D, z)
    d = np.array(di_gua(0, -1.5, 1.42)) - loc
    az, el = math.degrees(math.atan2(d[0], d[1])) % 360, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    w = ease_io(ramp(s, .02, .56))
    return loc, ke(loc, lerp(ARAH[0], az, w), lerp(ARAH[1], el, w)), 27 - 3 * ease_io(ramp(s, .2, .9))


CAM, SUN = {}, {}


def setup(threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bh.build()
    bh.world()
    bandar.build()
    haram.build()
    nur.build()
    sun = bpy.data.lights.new('matahari', 'SUN')
    sun.angle = math.radians(.6)
    SUN['d'], SUN['o'] = sun, bpy.data.objects.new('matahari', sun)
    cam = bpy.data.cameras.new('kamera')
    cam.clip_start, cam.clip_end = .2, 90000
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
    sc.world.light_settings.distance = 40.0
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
    k = ease_out(min(1, u / .97), 2.0) if i == len(SHOTS) - 1 else brek(u, sh['brek']) if 'brek' in sh else smooth(u, sh.get('licin', .45))
    if 'turun' in sh:
        return (i, u, *turun(u))
    if 'orbit' in sh:
        c, r, az, z, tz, lens = sh['orbit']
        return i, u, orbit(c, lerp(*r, k), lerp(*az, k), lerp(*z, k)), (c[0], c[1], lerp(*tz, k)), lens
    return (i, u, *laluan(sh['k'], k))


def matahari(az, el, en, col):
    a, e = math.radians(az), math.radians(el)
    SUN['o'].rotation_euler = (math.pi / 2 - e, 0, a)
    SUN['d'].energy, SUN['d'].color = en, col
    for n, v in zip(('SUN_X', 'SUN_Y', 'SUN_Z'), (math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))):
        bh.ctrl(n, v)


def langit(a, b=None, w=0.0):
    for n, v in SKY[a].items():
        if b:
            v = lerp(v, SKY[b][n], w)
        bh.ctrl(n, (*v, 1.0) if hasattr(v, '__len__') else v)


def at(t, moden=None, kam=None):
    """Tetapkan keseluruhan babak pada masa t. moden: paksa bandar hari ini (1) atau lembah 610 M (0)."""
    i, u, loc, tgt, lens = kamera(t)
    sh = SHOTS[i]
    if kam:
        loc, tgt, lens = kam
    CAM['o'].location = loc
    CAM['o'].rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM['d'].lens = lens
    matahari(*(lerp(p, q, u) for p, q in zip(sh['s0'], sh['s1'])))
    langit(sh['sky'])
    ada = sh.get('moden', 1) if moden is None else moden
    bandar.set_moden(bool(ada))
    for o in nur.LAMA:
        o.hide_render = bool(ada)
    bh.ctrl('MODEN', float(ada))
    bh.ctrl('PIKSEL', 36.0 / (lens * 1920))
    bh.ctrl('CLOUD_T', t * .012 + 3.1 * i)
    bh.ctrl('MALAM', lerp(*sh.get('malam', (0.0, 0.0)), ease_io(u)))
    bpy.context.scene.view_settings.exposure = lerp(*sh['ev'], ease_io(u)) if isinstance(sh['ev'], tuple) else sh['ev']
    g = sh.get('garis')
    bh.ctrl('GARIS', ease_io(ramp(u, g[0], g[1])) if g else 0.0)
    bh.ctrl('GARIS_A', (1.0 if not i == 3 else lerp(g[2], g[3], ease_io(ramp(u, .45, .95)))) if g else 0.0)
    bh.ctrl('GARIS_T', t * .55)
    bh.ctrl('SINAR', sh.get('sinar', 0.0) * (ease_io(ramp(u, .10, .30)) if i == 2 else 1 - ease_io(ramp(u, .55, .95))))
    bh.ctrl('SINAR2', sh.get('sinar2', 0.0) * ease_io(ramp(u, .30, .50)))
    nur.set_reben(loc, 36.0 / (lens * 1920), (('garis', 'tiang_kaabah', 'tiang_nur') if g else ()) + (('tiang_gua',) if 'sinar2' in sh else ()))
    if ada:
        if i != 2:
            bandar.set_kereta(t)
        if sh.get('tawaf'):
            haram.set_tawaf(t)
        if sh.get('pendaki'):
            nur.set_pendaki(t)
