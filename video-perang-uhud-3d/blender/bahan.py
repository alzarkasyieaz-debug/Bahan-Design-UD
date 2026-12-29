"""Bahan prosedural: rupa bumi (warna satelit + butiran pasir, batu dan semak), bangunan, jalan, masjid bata lumpur, langit dan jerebu.

Nilai kawalan (ditetapkan setiap bingkai oleh adegan.py):
MODEN = 1 hari ini .. 0 zaman 2 Hijrah, MALAM = lampu bandar, BASAH = tanah basah selepas hujan, HAZE_* = jerebu mengikut jarak dan ketinggian,
SUN_X/Y/Z = arah matahari, PIKSEL = saiz sudut satu piksel (corak yang lebih halus daripadanya dipudarkan supaya tidak berkelip)."""
import math
import os
import bpy
import numpy as np
from scipy.ndimage import gaussian_filter

M, CTRL = {}, {}


def srgb(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


class NT:
    """Pembungkus kecil untuk menulis graf nod sebagai ungkapan."""

    def __init__(self, tree, clear=True):
        self.t = tree
        if clear:
            tree.nodes.clear()

    def n(self, kind, _in=None, **props):
        nd = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(nd, k, v)
        for k, v in (_in or {}).items():
            self.set(nd.inputs[k], v)
        return nd

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        elif v is not None:
            if hasattr(sock.default_value, '__len__') and not hasattr(v, '__len__'):
                v = (v,) * len(sock.default_value)
            sock.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        nd = self.t.nodes.new('ShaderNodeMath')
        nd.operation, nd.use_clamp = op, clamp
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.set(nd.inputs[i], v)
        return nd.outputs[0]

    def add(self, a, b): return self.math('ADD', a, b)
    def sub(self, a, b): return self.math('SUBTRACT', a, b)
    def mul(self, *v):
        o = v[0]
        for w in v[1:]:
            o = self.math('MULTIPLY', o, w)
        return o

    def gt(self, a, b): return self.math('GREATER_THAN', a, b)
    def abs(self, a): return self.math('ABSOLUTE', a)
    def fract(self, a): return self.math('FRACT', a)
    def floor(self, a): return self.math('FLOOR', a)

    def step(self, x, a, b):
        """smoothstep a..b -> 0..1"""
        nd = self.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True)
        for k, v in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (x, a, b, 0.0, 1.0)):
            self.set(nd.inputs[k], v)
        return nd.outputs[0]

    def mix(self, f, a, b, blend='MIX'):
        nd = self.t.nodes.new('ShaderNodeMix')
        nd.data_type, nd.blend_type, nd.clamp_factor = 'RGBA', blend, True
        self.set(nd.inputs[0], f)
        self.set(nd.inputs[6], a)
        self.set(nd.inputs[7], b)
        return nd.outputs[2]

    def noise(self, vec, scale, detail=2.0, rough=0.5, dist=0.0):
        nd = self.t.nodes.new('ShaderNodeTexNoise')
        if vec is not None:
            self.set(nd.inputs['Vector'], vec)
        for k, v in (('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', dist)):
            self.set(nd.inputs[k], v)
        return nd.outputs[0]

    def white(self, *v):
        nd = self.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D')
        self.set(nd.inputs['Vector'], self.comb(*v))
        return nd.outputs['Value']

    def sep(self, v):
        nd = self.t.nodes.new('ShaderNodeSeparateXYZ')
        self.set(nd.inputs[0], v)
        return nd.outputs

    def comb(self, x=0.0, y=0.0, z=0.0):
        nd = self.t.nodes.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)):
            self.set(nd.inputs[i], v)
        return nd.outputs[0]

    def value(self, v, name):
        nd = self.t.nodes.new('ShaderNodeValue')
        nd.name = nd.label = name
        nd.outputs[0].default_value = v
        CTRL.setdefault(name, []).append(nd.outputs[0])
        return nd.outputs[0]

    def rgb(self, c, name):
        nd = self.t.nodes.new('ShaderNodeRGB')
        nd.name = nd.label = name
        nd.outputs[0].default_value = c
        CTRL.setdefault(name, []).append(nd.outputs[0])
        return nd.outputs[0]

    def attr(self, name):
        return self.n('ShaderNodeAttribute', attribute_name=name).outputs['Fac']

    def pos(self): return self.n('ShaderNodeNewGeometry').outputs['Position']
    def obj(self): return self.n('ShaderNodeTexCoord').outputs['Object']


def ctrl(name, v):
    for s in CTRL.get(name, ()):
        cur = s.default_value
        if hasattr(cur, '__len__'):
            if any(abs(a - b) > 1e-5 for a, b in zip(cur, v)):
                s.default_value = v
        elif abs(cur - v) > min(1e-5, 1e-3 * abs(v)):          # relatif: HAZE_D hanya sekitar 1e-4
            s.default_value = v




def _group_haze():
    """Jerebu eksponen mengikut ketinggian, lebih terang ke arah matahari. Hanya sinar kamera melihatnya."""
    g = bpy.data.node_groups.new('G_HAZE', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    k = NT(g)
    gi = k.n('NodeGroupInput')
    dist = k.n('ShaderNodeCameraData').outputs['View Distance']
    ge = k.n('ShaderNodeNewGeometry')
    z, H = k.sep(ge.outputs['Position'])[2], k.value(420.0, 'HAZE_H')
    zc = k.add(z, k.mul(k.sep(ge.outputs['Incoming'])[2], dist))                 # ketinggian kamera
    e = lambda q: k.math('EXPONENT', k.mul(k.math('DIVIDE', k.math('MAXIMUM', q, 0.0), H), -1.0))
    avg = k.mul(k.add(k.add(e(zc), k.mul(e(k.mul(k.add(zc, z), .5)), 4.0)), e(z)), 1 / 6)
    f = k.sub(1.0, k.math('EXPONENT', k.mul(dist, k.value(.00005, 'HAZE_D'), avg, -1.0)))
    dt = k.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    k.set(dt.inputs[0], ge.outputs['Incoming'])
    k.set(dt.inputs[1], k.comb(k.value(0.0, 'SUN_X'), k.value(0.0, 'SUN_Y'), k.value(1.0, 'SUN_Z')))
    s = k.math('POWER', k.math('MAXIMUM', k.mul(dt.outputs['Value'], -1.0), 0.0), 5.0)
    col = k.mix(k.mul(s, k.value(0.0, 'HAZE_G')), k.rgb((.6, .7, .85, 1), 'HAZE_C'), k.rgb((1, .8, .5, 1), 'HAZE_S'))
    em = k.n('ShaderNodeEmission', {'Color': col, 'Strength': 1.0})
    k.set(k.n('NodeGroupOutput').inputs[0], k.n('ShaderNodeMixShader', {0: f, 1: gi.outputs[0], 2: em.outputs[0]}).outputs[0])


def finish(k, sh, ind, em=None, haze=True):
    """ind = warna ringkas untuk pantulan tidak langsung; em = (warna, kekuatan) pancaran tambahan."""
    lp = k.n('ShaderNodeLightPath').outputs
    see = k.math('MAXIMUM', lp['Is Camera Ray'], lp['Is Glossy Ray'])
    cheap = k.n('ShaderNodeBsdfDiffuse', {'Color': ind}).outputs[0]
    if em is not None:
        sh = k.n('ShaderNodeAddShader', {0: sh, 1: k.n('ShaderNodeEmission', {'Color': em[0], 'Strength': em[1]}).outputs[0]}).outputs[0]
    if haze:
        g = k.t.nodes.new('ShaderNodeGroup')
        g.node_tree = bpy.data.node_groups['G_HAZE']
        k.set(g.inputs[0], sh)
        sh = g.outputs[0]
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeMixShader', {0: see, 1: cheap, 2: sh}).outputs[0])


def new(name):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    mt.cycles.emission_sampling = 'NONE'
    M[name] = mt
    return NT(mt.node_tree)


def bsdf(k, color, rough=0.8, spec=0.3, metal=0.0, normal=None):
    if isinstance(rough, (int, float)) and rough >= 0.75 and not metal:
        nd = k.n('ShaderNodeBsdfDiffuse', {'Color': color})
    else:
        nd = k.n('ShaderNodeBsdfPrincipled', {'Base Color': color, 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec})
    if normal is not None:
        k.set(nd.inputs['Normal'], normal)
    return nd.outputs[0]


def bump(k, h, strength=0.3, dist=0.05):
    return k.n('ShaderNodeBump', {'Height': h, 'Strength': strength, 'Distance': dist}).outputs[0]


def avg(a, b):
    return tuple((p + q) / 2 for p, q in zip(srgb(a), srgb(b)))


def simple(name, c1, c2=None, scale=1.5, rough=.85, spec=.2, metal=0.0, det=3.0, bumpy=0.0, em=None, haze=True):
    k = new(name)
    col, nrm = srgb(c1), None
    if c2 is not None:
        nz = k.noise(k.pos(), scale, det, .6)
        col = k.mix(k.step(nz, .3, .7), srgb(c1), srgb(c2))
        nrm = bump(k, nz, bumpy, .2) if bumpy else None
    e = None if em is None else (srgb(em[0]), k.mul(k.value(0.0, 'MALAM'), em[1]))
    finish(k, bsdf(k, col, rough, spec, metal, nrm), avg(c1, c2 or c1), e, haze)


IMG = {}


def imej(name, a, ekst):
    """a: (tinggi, lebar, 3) nilai linear, baris pertama = selatan. ekst = (x0, y0, x1, y1) meter."""
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True, is_data=True)
    b = np.ones((h, w, 4), np.float32)
    b[..., :a.shape[2]] = a
    im.pixels.foreach_set(b.ravel())
    im.pack()
    IMG[name] = (im, ekst)


def petak(k, name, x, y, mode='Cubic'):
    im, (x0, y0, x1, y1) = IMG[name]
    v = k.comb(k.math('DIVIDE', k.sub(x, float(x0)), float(x1 - x0)), k.math('DIVIDE', k.sub(y, float(y0)), float(y1 - y0)), 0.0)
    nd = k.n('ShaderNodeTexImage', {'Vector': v}, image=im, interpolation=mode, extension='EXTEND')
    return nd.outputs['Color']


def jejak(k, muka=True):
    """Saiz satu piksel pada permukaan (m) supaya corak yang lebih halus daripadanya dipudarkan (elak kelipan)."""
    d = k.mul(k.n('ShaderNodeCameraData').outputs['View Distance'], k.value(1 / 1500, 'PIKSEL'))
    if not muka:
        return d
    g = k.n('ShaderNodeNewGeometry')
    dt = k.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    k.set(dt.inputs[0], g.outputs['Incoming'])
    k.set(dt.inputs[1], g.outputs['Normal'])
    return k.math('DIVIDE', d, k.math('MAXIMUM', k.abs(dt.outputs['Value']), .12))


def skala(k, col, s):
    return k.mix(1.0, col, k.comb(s, s, s), 'MULTIPLY')

def hingar(k, p, jk, had=1.6):
    """Hingar yang ditapis mengikut jarak: oktaf yang lebih halus daripada `had` piksel digugurkan (jika tidak, ia menjadi bintik dan berkelip)
    dan kontras yang tinggal diturunkan mengikut tenaga yang gugur, supaya corak besar tidak menjadi lebih pekat dari jauh."""
    lg = k.math('LOGARITHM', k.math('DIVIDE', 1 / had, jk), 2.0)

    def f(s, okt, kasar, herot=0.0, q=p, sz=None):
        a = k.sub(lg, math.log2(sz or s))
        L = k.math('MINIMUM', okt, k.math('MAXIMUM', a, 0.0))
        baki = k.mul(k.sub(1.0, k.math('POWER', kasar, k.add(L, 1.0))), 1 / (1 - kasar ** (okt + 1)), k.math('MINIMUM', 1.0, k.math('MAXIMUM', k.add(a, 1.0), 0.0)))
        return k.add(.5, k.mul(k.sub(k.noise(q, s, L, kasar, herot), .5), baki))
    return f


def batu_bukit(k, p, z, N, jk, tanah):
    """Batu Bukit Pemanah: lapisan mendatar, retakan blok, varnis gelap dan debu di permukaan rata. Pulangan: warna, tinggi (m), topeng bukit."""
    x, y, _ = k.sep(p)
    hg = hingar(k, p, jk)
    w = k.mul(k.sub(k.noise(p, .16, 3.0, .6), .5), 3.0)                                  # lapisan yang beralun
    lp = hg(1.0, 5.0, .68, 0.0, k.comb(k.mul(x, .10), k.mul(y, .10), k.mul(k.add(z, w), .62)), .62)
    n1, n2, n3 = hg(.22, 5.0, .64), hg(1.15, 6.0, .70), hg(5.2, 5.0, .72)
    gg = k.comb(k.add(x, k.mul(k.sub(n2, .5), 1.5)), k.add(y, k.mul(k.sub(n1, .5), 2.6)), k.mul(z, 1.5))
    v1 = k.n('ShaderNodeTexVoronoi', {'Vector': gg, 'Scale': .30}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    v2 = k.n('ShaderNodeTexVoronoi', {'Vector': gg, 'Scale': .92}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    v3 = k.n('ShaderNodeTexVoronoi', {'Vector': gg, 'Scale': .92}, feature='F1').outputs['Color']
    f1, f2, f3 = (k.sub(1.0, k.step(jk, a, b)) for a, b in ((.5, 2.0), (.16, .7), (.05, .24)))
    pc = k.step(n1, .44, .60)                                                              # retakan berkelompok, bukan jaring sekata
    r1, r2 = k.mul(k.step(v1, .055, .0), f1, k.step(n2, .36, .56)), k.mul(k.step(v2, .075, .0), f2, pc)
    c = k.mix(.55, k.mix(k.step(lp, .30, .70), (.118, .074, .051, 1), (.262, .168, .110, 1)), k.mix(1.0, tanah, (.80, .74, .70, 1), 'MULTIPLY'))
    c = k.mix(1.0, c, k.mix(k.step(n1, .32, .68), (.70, .67, .66, 1), (1.20, 1.18, 1.15, 1)), 'MULTIPLY')
    c = k.mix(k.mul(f2, .75), c, k.mix(1.0, c, k.mix(k.step(n2, .34, .66), (.58, .56, .56, 1), (1.30, 1.27, 1.22, 1)), 'MULTIPLY'))
    c = k.mix(k.mul(f2, .40), c, k.mix(1.0, c, k.mix(k.sep(v3)[0], (.74, .72, .72, 1), (1.24, 1.22, 1.18, 1)), 'MULTIPLY'))
    c = k.mix(k.mul(f3, .55), c, k.mix(1.0, c, k.mix(k.step(n3, .36, .66), (.62, .61, .61, 1), (1.24, 1.22, 1.20, 1)), 'MULTIPLY'))
    debu = k.mul(k.step(N, .80, .97), k.step(n2, .62, .40))
    c = k.mix(k.mul(debu, .62), c, k.mix(k.step(n3, .35, .7), (.300, .218, .150, 1), (.390, .295, .208, 1)))
    c = k.mix(k.mul(k.math('MAXIMUM', r1, k.mul(r2, .55)), .55), c, (.050, .034, .026, 1))
    h = k.add(k.add(k.mul(lp, 1.7), k.mul(n2, f2, .55)), k.add(k.mul(n3, f3, .10), k.mul(k.sep(v3)[1], f2, .22)))
    h = k.sub(h, k.add(k.mul(r1, .30), k.mul(r2, .09)))
    return c, h, k.step(z, .9, 2.4)


def bumi(name, tampal=False, bukit=False):
    """Tanah, pasir dan gunung Badar. Warna besar daripada Sentinel-2; butiran di bawah 10 m ialah prosedur."""
    k = new(name)
    p = k.pos()
    x, y, z = k.sep(p)
    N = k.sep(k.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    md, bs = k.value(1.0, 'MODEN'), k.value(0.0, 'BASAH')
    jk = jejak(k)
    s2 = k.mix(md, petak(k, 'lama', x, y), petak(k, 'kini', x, y))
    ax = k.sep(petak(k, 'aux', x, y, 'Linear'))
    dalam = 0.0
    if tampal and 'lamaP' in IMG:                         # warna 4 m, dipudarkan ke warna 10 m di tepi tampalan
        ex0, ey0, ex1, ey1 = (float(v) for v in IMG['lamaP'][1])
        w = k.step(k.math('MINIMUM', k.math('MINIMUM', k.sub(x, ex0), k.sub(ex1, x)), k.math('MINIMUM', k.sub(y, ey0), k.sub(ey1, y))), 5.0, 120.0)
        s2 = k.mix(w, s2, k.mix(md, petak(k, 'lamaP', x, y), petak(k, 'kiniP', x, y)))
    if not tampal:
        dalam = k.step(k.math('MAXIMUM', k.abs(x), k.abs(y)), 7300.0, 7950.0)
        s2 = k.mix(dalam, s2, petak(k, 'jauh', x, y))
    ps = k.mul(ax[0], k.sub(1.0, dalam)) if not tampal else ax[0]
    tps = k.sub(1.0, ps)
    s2 = k.n('ShaderNodeHueSaturation', {'Color': s2, 'Saturation': 1.06, 'Value': 1.12}).outputs[0]
    slope = k.sub(1.0, N)
    lum = k.n('ShaderNodeRGBToBW', {'Color': s2}).outputs[0]
    fr = k.mul(k.math('MAXIMUM', k.step(slope, .010, .075), k.mul(k.step(slope, .002, .020), k.step(lum, .215, .150))), tps)
    # ---- batuan gunung
    hg = hingar(k, p, jk)
    rk = hg(.020, 7.0, .56)
    h2 = hg(.16, 4.0, .68)
    f2 = k.sub(1.0, k.step(jk, 1.2, 5.0))
    h2 = k.add(k.mul(h2, f2), k.mul(.5, k.sub(1.0, f2)))
    batu = k.mix(1.0, s2, k.mix(k.step(rk, .36, .64), (1.12, 1.12, 1.12, 1), (.76, .76, .77, 1)), 'MULTIPLY')
    batu = k.mix(1.0, batu, k.mix(k.step(h2, .32, .68), (1.12, 1.10, 1.08, 1), (.72, .72, .74, 1)), 'MULTIPLY')
    d1, d2 = hg(.040, 7.0, .74, .8), k.abs(k.sub(hg(.013, 6.0, .60, .6), .5))
    fd = k.sub(1.0, k.step(jk, 3.0, 11.0))
    batu = k.mix(k.mul(fd, .85), batu, k.mix(1.0, batu, k.mix(k.step(d1, .36, .64), (1.15, 1.13, 1.11, 1), (.76, .76, .77, 1)), 'MULTIPLY'))
    batu = k.mix(k.mul(k.step(d2, .035, .006), fd, .30), batu, k.mix(1.0, batu, (.55, .53, .53, 1), 'MULTIPLY'))
    # ---- dataran kerikil: tompok, batu kecil dan semak samun
    n5, n6 = hg(.024, 7.0, .70), hg(.30, 6.0, .72)
    f6 = k.sub(1.0, k.step(jk, .8, 4.0))
    kk = k.mix(k.mul(k.sub(1.0, k.step(jk, 6.0, 20.0)), .9), s2, k.mix(1.0, s2, k.mix(k.step(n5, .34, .66), (1.18, 1.17, 1.15, 1), (.70, .70, .71, 1)), 'MULTIPLY'))
    kk = k.mix(k.mul(f6, .95), kk, k.mix(1.0, kk, k.mix(k.step(n6, .32, .70), (1.16, 1.15, 1.14, 1), (.60, .59, .59, 1)), 'MULTIPLY'))
    fk = k.sub(1.0, k.step(jk, .05, .30))                                                 # butiran dekat (di bawah 30 cm)
    n7 = hg(3.1, 5.0, .72)
    vb = k.n('ShaderNodeTexVoronoi', {'Vector': k.comb(x, y, 0.0), 'Scale': 1.3}, feature='F1')
    btr = k.mul(k.step(vb.outputs['Distance'], .24, .13), k.gt(k.sep(vb.outputs['Color'])[1], .55), fk)
    kk = k.mix(k.mul(fk, .8), kk, k.mix(1.0, kk, k.mix(k.step(n7, .34, .68), (1.12, 1.11, 1.10, 1), (.70, .70, .71, 1)), 'MULTIPLY'))
    kk = k.mix(k.mul(btr, .7), kk, k.mix(k.sep(vb.outputs['Color'])[0], (.16, .125, .095, 1), (.34, .28, .22, 1)))
    # ---- pasir: riak angin besar dan halus, rumput kering jarang
    ar = k.comb(k.add(k.mul(x, .94), k.mul(y, .34)), k.sub(k.mul(y, .94), k.mul(x, .34)), 0.0)
    r1 = k.n('ShaderNodeTexWave', {'Vector': ar, 'Scale': .030, 'Distortion': 5.0, 'Detail': 2.0, 'Detail Scale': .6}, bands_direction='Y').outputs['Fac']
    r2 = k.n('ShaderNodeTexWave', {'Vector': ar, 'Scale': .42, 'Distortion': 3.2, 'Detail': 2.0, 'Detail Scale': .35}, bands_direction='Y').outputs['Fac']
    fr1, fr2 = k.sub(1.0, k.step(jk, 1.5, 6.0)), k.sub(1.0, k.step(jk, .10, .42))
    n8 = k.noise(p, .035, 5.0, .6)
    pc = k.mix(1.0, s2, k.mix(k.step(n8, .30, .70), (1.07, 1.06, 1.05, 1), (.90, .89, .87, 1)), 'MULTIPLY')
    pc = k.mix(k.mul(fr1, .16), pc, k.mix(1.0, pc, k.mix(r1, (.80, .78, .75, 1), (1.12, 1.12, 1.12, 1)), 'MULTIPLY'))
    sr = k.n('ShaderNodeTexVoronoi', {'Vector': k.comb(x, y, 0.0), 'Scale': .16}, feature='F1')
    rump = k.mul(k.step(sr.outputs['Distance'], .15, .06), k.gt(k.sep(sr.outputs['Color'])[0], .52), k.sub(1.0, k.step(slope, .03, .12)))
    pc = k.mix(k.mul(rump, k.sub(1.0, k.step(jk, .5, 2.5)), .65), pc, (.115, .085, .042, 1))
    if bukit:
        batu, hbk, topeng = batu_bukit(k, p, z, N, jk, s2)
        fr = k.math('MAXIMUM', fr, topeng)
    col = k.mix(ps, k.mix(fr, kk, batu), pc)
    # semak akasia dari jauh: titik hijau tua di dataran dan wadi
    sm = k.n('ShaderNodeTexVoronoi', {'Vector': k.comb(x, y, 0.0), 'Scale': .034}, feature='F1')
    smk = k.mul(k.step(sm.outputs['Distance'], .095, .045), k.gt(k.sep(sm.outputs['Color'])[0], .62), tps, k.sub(1.0, fr))
    col = k.mix(k.mul(smk, .8), col, (.052, .055, .028, 1))
    # ---- kawasan bandar hari ini
    kota = k.mul(k.step(ax[1], .05, .22), md)
    jl = k.mix(k.step(k.noise(p, .05, 3.0), .35, .65), (.225, .185, .145, 1), (.285, .232, .176, 1))
    col = k.mix(kota, col, jl)
    # ---- hujan: tanah gelap, lopak berkilat
    lop = k.mul(k.step(k.noise(p, .11, 4.0, .6), .54, .62), k.sub(1.0, k.step(slope, .004, .03)), bs)
    col = k.mix(k.mul(bs, .45), col, k.mix(1.0, col, (.42, .42, .46, 1), 'MULTIPLY'))
    col = k.mix(k.mul(lop, .8), col, (.030, .028, .026, 1))
    h = k.mul(hbk, fr) if bukit else k.add(k.add(k.mul(rk, fr, 14.0), k.mul(h2, fr, f2, 1.3)), k.add(k.mul(d1, fr, fd, 3.4), k.mul(k.step(d2, .0, .035), fr, fd, .15)))
    dt = k.mul(k.sub(1.0, fr), tps, k.sub(1.0, lop))
    h = k.add(h, k.add(k.mul(n6, dt, f6, .55), k.mul(k.add(k.mul(n7, .075), k.mul(btr, .10)), dt, fk)))
    h = k.add(h, k.mul(ps, k.add(k.mul(r1, fr1, .42), k.mul(r2, fr2, .040))))
    nrm = k.n('ShaderNodeBump', {'Height': h, 'Strength': .85, 'Distance': 1.0}).outputs[0]
    sh = k.n('ShaderNodeBsdfDiffuse', {'Color': col, 'Normal': nrm}).outputs[0]
    gl = k.n('ShaderNodeBsdfGlossy', {'Color': (.75, .78, .85, 1), 'Roughness': k.sub(.34, k.mul(lop, .28)), 'Normal': nrm}).outputs[0]
    fz = k.n('ShaderNodeFresnel', {'IOR': 1.33}).outputs[0]
    sh = k.n('ShaderNodeMixShader', {0: k.mul(bs, k.add(.25, k.mul(lop, .75)), fz), 1: sh, 2: gl}).outputs[0]
    finish(k, sh, (.27, .20, .14, 1))


def bangunan():
    """Dinding bangunan bandar: warna rawak setiap bangunan, tingkap prosedur yang memudar mengikut jarak, lampu malam."""
    k = new('dinding')
    uv = k.sep(k.n('ShaderNodeUVMap').outputs[0])
    w, jn = k.attr('warna'), k.attr('jenis')
    base = k.mix(k.gt(w, .26), (.560, .500, .420, 1), (.470, .392, .300, 1))
    base = k.mix(k.gt(w, .46), base, (.640, .600, .530, 1))
    base = k.mix(k.gt(w, .66), base, (.385, .305, .226, 1))
    base = k.mix(k.gt(w, .80), base, (.420, .400, .370, 1))
    base = k.mix(k.gt(w, .92), base, (.480, .338, .250, 1))
    base = skala(k, base, k.add(.86, k.mul(.28, k.fract(k.mul(w, 37.0)))))
    lu, lv = 3.3, 3.3
    cu, cv = k.math('DIVIDE', uv[0], lu), k.math('DIVIDE', uv[1], lv)
    fu, fv = k.fract(cu), k.fract(cv)
    lb = k.add(.17, k.mul(.13, k.fract(k.mul(w, 91.0))))
    win = k.mul(k.gt(fu, k.sub(.5, lb)), k.gt(k.add(.5, lb), fu), k.gt(fv, .28), k.gt(.74, fv), k.gt(uv[1], .3))
    pita = k.mul(k.gt(fv, .34), k.gt(uv[1], 5.0), k.gt(fu, .12))                 # menara hotel: jalur kaca
    win = k.add(k.mul(win, k.sub(1.0, jn)), k.mul(pita, jn))
    jk = jejak(k)
    tajam = k.sub(1.0, k.step(jk, .45, 1.7))
    purata = k.add(.19, k.mul(jn, .30))
    win = k.add(k.mul(win, tajam), k.mul(purata, k.sub(1.0, tajam)))
    acak = k.white(k.floor(cu), k.floor(cv), k.floor(k.mul(w, 977.0)))
    kaca = k.mix(acak, (.050, .058, .066, 1), (.125, .128, .130, 1))
    col = k.mix(win, base, kaca)
    col = k.mix(k.mul(k.step(uv[1], 3.6, .4), .35), col, (.14, .125, .11, 1))    # aras kedai lebih gelap
    ml = k.value(0.0, 'MALAM')
    rb = k.fract(k.mul(w, 613.0))                                                  # sebahagian bangunan terang, sebahagian malap
    nyala = k.add(k.mul(k.gt(acak, .60), tajam), k.mul(k.add(.16, k.mul(rb, rb, rb, 1.5)), k.sub(1.0, tajam)))     # dari jauh: cahaya terkumpul
    lampu = k.mix(k.fract(k.mul(acak, 53.0)), (1.0, .56, .24, 1), (1.0, .82, .58, 1))
    finish(k, bsdf(k, col, .8), (.42, .36, .29, 1), (lampu, k.mul(ml, k.add(k.mul(win, nyala, k.add(.35, k.mul(1.1, k.fract(k.mul(acak, 17.0))))), k.mul(.055, k.step(uv[1], 14.0, 0.0))))))
    k = new('bumbung')
    w = k.attr('warna')
    n = k.noise(k.pos(), .22, 4.0, .65)
    c = k.mix(k.gt(k.fract(k.mul(w, 7.0)), .5), (.455, .415, .360, 1), (.355, .318, .272, 1))
    c = k.mix(k.gt(k.fract(k.mul(w, 13.0)), .78), c, (.600, .580, .540, 1))
    c = k.mix(k.gt(k.fract(k.mul(w, 23.0)), .86), c, (.300, .235, .185, 1))
    c = k.mix(k.mul(k.step(n, .42, .70), .55), c, (.245, .212, .176, 1))
    finish(k, bsdf(k, c, .9), (.38, .33, .27, 1))
    k = new('alat')                                      # tangki air dan penyaman udara
    w = k.attr('warna')
    finish(k, bsdf(k, k.mix(k.gt(w, .5), (.30, .30, .30, 1), (.66, .66, .64, 1)), .8), (.45, .45, .44, 1))


def jalan():
    k = new('jalan')
    uv, kl = k.sep(k.n('ShaderNodeUVMap').outputs[0]), k.attr('kelas')
    jk = jejak(k)
    n = k.noise(k.pos(), .10, 3.0)
    c = k.mix(k.step(n, .3, .7), (.112, .106, .100, 1), (.150, .141, .130, 1))
    c = k.mix(k.gt(.5, kl), c, k.mix(k.step(n, .3, .7), (.170, .152, .132, 1), (.215, .188, .158, 1)))
    a = k.abs(uv[0])
    lorong = k.mul(k.gt(.030, k.abs(k.sub(k.fract(k.math('DIVIDE', a, 3.6)), .5))), k.gt(k.fract(k.math('DIVIDE', uv[1], 9.0)), .55))
    tengah = k.mul(k.gt(.55, a), k.gt(kl, 1.5))                                  # pembahagi jalan
    halus = k.sub(1.0, k.step(jk, .12, .55))
    c = k.mix(k.mul(lorong, k.gt(kl, .5), halus, .8), c, (.62, .62, .58, 1))
    c = k.mix(k.mul(tengah, k.sub(1.0, k.step(jk, .5, 2.0)), .75), c, (.44, .42, .37, 1))
    ml = k.value(0.0, 'MALAM')
    d = k.sub(k.fract(k.math('DIVIDE', uv[1], 36.0)), .5)
    kolam = k.math('EXPONENT', k.mul(d, d, -26.0))
    e = k.mul(ml, k.add(k.mul(k.gt(kl, .5), k.add(.10, k.mul(.42, kolam))), k.mul(k.gt(.5, kl), k.add(.035, k.mul(.10, kolam)))))
    finish(k, bsdf(k, c, .9), (.13, .12, .11, 1), ((1.0, .62, .28, 1), e))

def muka(k):
    """Koordinat bata: u = sepanjang muka dinding apa pun arahnya, v = tinggi (atau y pada permukaan rata)."""
    x, y, z = k.sep(k.pos())
    nx, ny, nz = k.sep(k.n('ShaderNodeNewGeometry').outputs['True Normal'])
    ln = k.math('SQRT', k.add(k.add(k.mul(nx, nx), k.mul(ny, ny)), 1e-6))
    u = k.math('DIVIDE', k.sub(k.mul(nx, y), k.mul(ny, x)), ln)
    flat = k.gt(k.abs(nz), 0.75)
    inv = k.sub(1.0, flat)
    return k.add(k.mul(u, inv), k.mul(x, flat)), k.add(k.mul(z, inv), k.mul(y, flat))


def batu(name, c1, c2, joint, bw, bh, ms=.02, big=(.5, .25), stain=None):
    k = new(name)
    u, v = muka(k)
    nz = k.noise(k.pos(), big[0], 3.0, .6)
    br = k.n('ShaderNodeTexBrick', {'Vector': k.comb(u, v, 0.0), 'Color1': srgb(c1), 'Color2': srgb(c2), 'Mortar': srgb(joint), 'Scale': 1.0,
                                    'Mortar Size': ms, 'Mortar Smooth': .15, 'Bias': 0.0, 'Brick Width': bw, 'Row Height': bh})
    jk = jejak(k)
    pudar = k.sub(1.0, k.step(jk, bh * .35, bh * 1.2))
    col = k.mix(pudar, k.mix(.5, srgb(c1), srgb(c2)), br.outputs['Color'])
    col = k.mix(k.mul(k.step(nz, .35, .75), big[1]), col, srgb(stain or c2))
    finish(k, bsdf(k, col, .95), avg(c1, c2))


def attrwarna(name, haze=True, ind=(.35, .32, .28, 1), em=None, rough=.9):
    k = new(name)
    c = k.n('ShaderNodeAttribute', attribute_name='c').outputs['Color']
    c = k.mix(k.mul(k.step(k.noise(k.pos(), 1.7, 3.0), .3, .7), .22), c, k.mix(1.0, c, (.62, .60, .58, 1), 'MULTIPLY'))
    finish(k, bsdf(k, c, rough), ind, em(k, c) if em else None, haze)


def benda():
    """Bahan bangunan zaman awal, tumbuhan dan perkhemahan."""
    batu('lumpur', '#b8946a', '#a07c54', '#8c6c48', .42, .15, .010, (1.1, .45), '#c6a57c')
    batu('asasbatu', '#a18c72', '#7c6a56', '#665642', .47, .24, .035, (1.9, .35), '#b8a487')
    simple('tikarlumpur', '#c0a078', '#a88760', 1.6, .95)
    simple('rumah', '#b4916a', '#94734f', .35, .95)
    simple('batang', '#8c7458', '#5f4a34', 5.0, .95)
    simple('kayu', '#9d7c58', '#745a40', 4.0, .95)
    simple('pelepah', '#c2a368', '#8f733f', 2.2, .95)
    simple('tikar', '#b99c62', '#957a48', 4.0, .95)
    simple('kain', '#6b2f2a', '#4c211e', 2.0, .95)
    simple('kurma', '#66793a', '#3c5226', 1.6, .95)
    simple('kurma2', '#7f8447', '#565f30', 1.6, .95)
    simple('buah', '#8a4a22', '#6a3418', 3.0, .9)
    simple('daun', '#59663a', '#3a4a2a', .5, .95)
    simple('khemah', '#3d3029', '#231c18', 1.1, .95)
    simple('khemah2', '#6d5a45', '#4f4032', 1.1, .95)
    simple('unta', '#a97f52', '#7f5c3a', 1.3, .95)
    simple('kuda', '#5b3a26', '#3c2518', 1.3, .8)
    simple('putih', '#e6e1d6', '#d2cbbd', .3, .7)
    simple('lepa', '#d9ccb2', '#c4b495', .2, .9)
    simple('kubahputih', '#e9e2d2', '#d6cdb9', .5, .55, .4)
    simple('pagar', '#cbbd9f', '#b5a686', .4, .9)
    simple('kerikil', '#8b7a64', '#5e5040', 1.9, .95)
    k = new('bongkah')                                   # batu gelap di rabung dan cerun
    p, N = k.pos(), k.sep(k.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    n1, n2 = k.noise(p, .55, 6.0, .68), k.noise(p, 3.2, 5.0, .70)
    c = k.mix(k.step(n1, .32, .68), (.165, .118, .085, 1), (.072, .054, .043, 1))
    c = k.mix(k.mul(k.step(n2, .45, .75), .5), c, (.24, .18, .13, 1))
    c = k.mix(k.mul(k.step(N, .60, .95), .45), c, (.33, .245, .17, 1))                    # pasir terkumpul di atas batu
    h = k.add(k.mul(n1, .30), k.mul(n2, .03))
    finish(k, bsdf(k, c, 1.0, 0.0, normal=k.n('ShaderNodeBump', {'Height': h, 'Strength': .9, 'Distance': 1.0}).outputs[0]), (.13, .10, .08, 1))
    simple('gelapkaca', '#2b2f33', '#1d2023', 3.0, .25, .5)
    simple('bumbungmasjid', '#cfc4ae', '#b9ac92', .3, .95)
    simple('emasmas', '#d8a540', None, rough=.3, spec=.5, metal=1.0)
    attrwarna('cat', rough=.45)
    k = new('lampu')                                     # cahaya pelita minyak dan unggun api
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeEmission', {'Color': (1.0, .50, .16, 1), 'Strength': k.value(6.0, 'API')}).outputs[0])


def lembut(c):
    """Atap terlalu cerah dimampatkan dan rona ganjil (atap berwarna, bayang biru) didekatkan kepada rona pasir dan batu."""
    L = c.mean(-1, keepdims=True)
    rona = c / np.maximum(L, 1e-4)
    hijau = np.clip((rona[..., 1:2] - rona[..., 0:1] + .10) / .10, 0, 1)                   # tumbuhan kekal hijau
    asas = np.array([1.33, .985, .685])
    rona = asas + (rona - asas) * (.62 + .3 * hijau)
    L = np.minimum(L, .27) + np.maximum(L - .27, 0) * .18
    return (rona * L).astype(np.float32)


def tajam(r, a=.9, s=2.0):
    return np.clip(r + a * (r - gaussian_filter(r, (s, s, 0))), .010, .75)


def asas_bahan():
    M.clear(), CTRL.clear(), IMG.clear()
    _group_haze()


def build_badar(f):
    a = np.load(f'{f}/warna.npz')
    imej('kini', tajam(lembut(a['kini'])), a['ekst'])
    imej('lama', tajam(lembut(a['lama']), .7), a['ekst'])
    b = np.load(f'{f}/warnajauh.npz')
    imej('jauh', lembut(b['rgb']), b['ekst'])
    t = np.load(f'{f}/tanah.npz')
    x0, x1, y0, y1, d = t['ekst']
    imej('aux', np.stack([t['pasir'], t['padat'], t['mod']], -1), (x0, y0, x1, y1))
    bumi('bumi')
    bumi('tampal', True)
    bangunan()
    jalan()
    benda()


def batuuhud():
    """Batu Uhud: warna satelit di tempatnya, digelapkan dan dipecahkan oleh hingar."""
    k = new('batuuhud')
    p, N = k.pos(), k.sep(k.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    x, y, _ = k.sep(p)
    n1, n2 = k.noise(p, .55, 6.0, .68), k.noise(p, 3.2, 5.0, .70)
    c = k.mix(k.value(1.0, 'MODEN'), petak(k, 'lamaP', x, y), petak(k, 'kiniP', x, y))
    c = k.mix(.45, c, (.200, .138, .098, 1))
    c = k.mix(1.0, c, k.mix(k.step(n1, .32, .68), (1.12, 1.08, 1.04, 1), (.52, .50, .50, 1)), 'MULTIPLY')
    c = k.mix(k.mul(k.step(n2, .45, .75), .35), c, (.27, .20, .145, 1))
    c = k.mix(k.mul(k.step(N, .60, .95), .35), c, (.33, .245, .17, 1))
    h = k.add(k.mul(n1, .30), k.mul(n2, .03))
    finish(k, bsdf(k, c, 1.0, 0.0, normal=k.n('ShaderNodeBump', {'Height': h, 'Strength': .9, 'Distance': 1.0}).outputs[0]), (.16, .12, .09, 1))
    simple('jeriji', '#3f4a3c', '#2f382e', 1.0, .7)


def merah(c):
    """Seperti lembut(), tetapi rona perang kemerahan Uhud dikekalkan."""
    L = c.mean(-1, keepdims=True)
    asas = np.array([1.34, .965, .69])
    rona = asas + (c / np.maximum(L, 1e-4) - asas) * 1.05
    L = np.minimum(L, .27) + np.maximum(L - .27, 0) * .18
    return (np.clip(rona, .3, 1.75) * L).astype(np.float32)


def build_uhud(f):
    a = np.load(f'{f}/warna.npz')
    for n, k in (('kini', .9), ('lama', .7)):
        imej(n, tajam(merah(a[n]), k), a['ekst'])
        imej(n + 'P', tajam(merah(a[n + 'P']), .5, 1.2), a['ekstP'])
    b = np.load(f'{f}/warnajauh.npz')
    imej('jauh', merah(b['rgb']), b['ekst'])
    t = np.load(f'{f}/tanah.npz')
    x0, x1, y0, y1, d = t['ekst']
    imej('aux', np.stack([t['pasir'], t['padat'], t['mod']], -1), (x0, y0, x1, y1))
    bumi('bumi')
    bumi('tampal', True)
    bumi('bukit', True, True)
    bangunan()
    jalan()
    benda()
    batuuhud()


def build_madinah(f):
    a = np.load(f'{f}/madinah.npz')
    c = lembut(a['rgb'].astype(np.float32))
    imej('lama', tajam(c, .8), a['ekst'])
    imej('kini', c[::8, ::8], a['ekst'])
    imej('jauh', gaussian_filter(c, (60, 60, 0))[::16, ::16], a['ekst'])
    imej('aux', np.zeros((8, 8, 3), np.float32), a['ekst'])
    bumi('bumi')
    bumi('tampal', True)
    benda()
    k = new('tani')                                      # petak tanaman di celah kebun tamar
    n = k.noise(k.pos(), .55, 5.0, .65)
    finish(k, bsdf(k, k.mix(k.step(n, .35, .65), (.085, .105, .040, 1), (.20, .155, .095, 1)), 1.0), (.14, .13, .07, 1))


def build_laluan(f):
    """Peta 3D: 1 unit = 1 km. Warna satelit 60 m (Madinah 20 m), laut berkilat, tepi peta dalam resolusi rendah."""
    a = np.load(f'{f}/laluan.npz')

    def naik(c, s=2.0, g=.8):
        L = c.mean(-1, keepdims=True)
        c = L + (c - L) * 1.20
        return np.clip(c + g * (c - gaussian_filter(c, (s, s, 0))), .004, .8)
    c = naik(a['rgb'].astype(np.float32))
    air = a['air'].astype(np.float32)
    x0, y0, x1, y1 = a['ekst'] / 1000
    biru = np.array([.012, .040, .070], np.float32)
    karang = np.clip(c.mean(-1, keepdims=True) - .045, 0, 1)                      # terumbu dan pesisir cetek kekal
    xs = x0 + (np.arange(c.shape[1]) + .5) * float(a['px']) / 1000
    hujung = np.clip((xs - x0) / 9.0, 0, 1)[None, :, None]
    c = c * (1 - air[..., None]) + air[..., None] * (biru + (np.array([.10, .42, .46], np.float32) * karang * 2.2) * hujung)
    imej('peta', c.astype(np.float32), (x0, y0, x1, y1))
    imej('air', np.repeat(air[::3, ::3, None], 3, -1), (x0, y0, x1, y1))
    imej('tepi', naik(a['tepi'].astype(np.float32), 2.0, .5), a['tepi_ekst'] / 1000)
    imej('mad', naik(a['mad'].astype(np.float32), 2.0, .6), a['mad_ekst'] / 1000)
    m0 = a['mad_ekst'] / 1000
    k = new('peta')
    x, y, z = k.sep(k.pos())
    dl = k.mul(k.step(x, float(x0) + 1.0, float(x0) + 9.0), k.step(x, float(x1) - 1.0, float(x1) - 12.0), k.step(y, float(y1) - 1.0, float(y1) - 12.0), k.step(y, float(y0) + 1.0, float(y0) + 12.0))
    col = k.mix(dl, petak(k, 'tepi', x, y), petak(k, 'peta', x, y))
    md = k.step(k.math('MAXIMUM', k.abs(k.sub(x, float(m0[0] + 8))), k.abs(k.sub(y, float(m0[1] + 8)))), 7.9, 6.2)
    col = k.mix(md, col, petak(k, 'mad', x, y))
    w = k.mul(k.sep(petak(k, 'air', x, y, 'Linear'))[0], dl)
    w = k.add(w, k.mul(k.gt(.0005, z), k.sub(1.0, dl)))
    n1, n2 = k.noise(k.pos(), 1.6, 6.0, .68), k.noise(k.pos(), 7.0, 5.0, .7)
    jk = jejak(k)
    f1, f2 = k.sub(1.0, k.step(jk, .06, .30)), k.sub(1.0, k.step(jk, .015, .08))
    dr = k.mul(k.sub(1.0, w), k.sub(1.0, k.mul(md, .7)))
    col = k.mix(k.mul(f1, dr, .8), col, k.mix(1.0, col, k.mix(k.step(n1, .32, .68), (1.18, 1.16, 1.14, 1), (.70, .70, .72, 1)), 'MULTIPLY'))
    col = k.mix(k.mul(f2, dr, .7), col, k.mix(1.0, col, k.mix(k.step(n2, .32, .68), (1.16, 1.14, 1.12, 1), (.72, .72, .74, 1)), 'MULTIPLY'))
    h = k.add(k.mul(n1, dr, f1, .34), k.mul(n2, dr, f2, .07))
    nrm = k.n('ShaderNodeBump', {'Height': h, 'Strength': .8, 'Distance': 1.0}).outputs[0]
    sh = k.n('ShaderNodeBsdfDiffuse', {'Color': col, 'Normal': nrm}).outputs[0]
    rp = k.noise(k.comb(x, y, 0.0), .9, 6.0, .7)
    gl = k.n('ShaderNodeBsdfGlossy', {'Color': (.9, .93, 1, 1), 'Roughness': .34, 'Normal': k.n('ShaderNodeBump', {'Height': rp, 'Strength': .10, 'Distance': .2}).outputs[0]}).outputs[0]
    fz = k.mul(k.add(.03, k.mul(k.n('ShaderNodeFresnel', {'IOR': 1.33}).outputs[0], .8)), .55)
    sh = k.n('ShaderNodeMixShader', {0: k.mul(w, fz), 1: sh, 2: gl}).outputs[0]
    finish(k, sh, (.26, .20, .15, 1))
    k = new('lautan')
    gl = k.n('ShaderNodeBsdfGlossy', {'Color': (.9, .93, 1, 1), 'Roughness': .34}).outputs[0]
    fz = k.mul(k.add(.03, k.mul(k.n('ShaderNodeFresnel', {'IOR': 1.33}).outputs[0], .8)), .55)
    sh = k.n('ShaderNodeMixShader', {0: fz, 1: k.n('ShaderNodeBsdfDiffuse', {'Color': (.012, .040, .070, 1)}).outputs[0], 2: gl}).outputs[0]
    finish(k, sh, (.05, .06, .08, 1))
    k = new('daratan')                                                            # Tihamah di selatan peta (jauh dan berjerebu)
    n1 = k.noise(k.pos(), .06, 7.0, .62)
    finish(k, k.n('ShaderNodeBsdfDiffuse', {'Color': k.mix(k.step(n1, .34, .66), (.235, .176, .125, 1), (.325, .248, .178, 1))}).outputs[0], (.26, .20, .15, 1))


def world():
    """Langit: kecerunan ringkas untuk pencahayaan; kecerunan + awan nipis + bintang dan Bima Sakti untuk kamera."""
    w = bpy.data.worlds.new('langit')
    bpy.context.scene.world = w
    w.use_nodes = True
    k = NT(w.node_tree)
    gen = k.n('ShaderNodeTexCoord').outputs['Generated']
    x, y, z = k.sep(gen)
    zz = k.math('MAXIMUM', z, 0.0)
    base = k.mix(k.step(zz, 0.0, .20), k.rgb((.8, .85, .9, 1), 'SKY_H'), k.rgb((.35, .55, .85, 1), 'SKY_M'))
    base = k.mix(k.step(zz, .10, .80), base, k.rgb((.1, .25, .6, 1), 'SKY_Z'))
    sx, sy, sz = k.value(0.0, 'SUN_X'), k.value(0.0, 'SUN_Y'), k.value(1.0, 'SUN_Z')
    dt = k.add(k.add(k.mul(x, sx), k.mul(y, sy)), k.mul(z, sz))
    ca = k.math('DIVIDE', k.add(k.mul(x, sx), k.mul(y, sy)), k.math('MAXIMUM', k.math('SQRT', k.add(k.mul(sx, sx), k.mul(sy, sy))), .05))
    gl = k.mul(k.step(ca, -.1, 1.0), k.sub(1.0, k.step(zz, 0.0, .40)))
    base = k.mix(k.mul(gl, k.value(0.0, 'GLOW_A')), base, k.rgb((1, .5, .2, 1), 'GLOW_C'))
    dp = k.math('MAXIMUM', dt, 0.0)
    halo = k.add(k.add(k.mul(k.math('POWER', dp, 70.0), .40), k.mul(k.math('POWER', dp, 900.0), 1.6)), k.mul(k.step(dt, .99984, .99993), 26.0))
    den = k.add(zz, .10)
    t = k.value(0.0, 'CLOUD_T')
    cx, cy = k.add(k.math('DIVIDE', x, den), t), k.math('DIVIDE', y, den)
    n = k.noise(k.comb(k.mul(cx, .55), k.mul(cy, 1.25), k.mul(t, .35)), .62, 9.0, .60, .5)     # awan tinggi yang meregang
    n2 = k.noise(k.comb(k.add(k.mul(cx, .55), .08), k.sub(k.mul(cy, 1.25), .10), k.mul(t, .35)), .62, 5.0, .60, .5)
    cov = k.value(.5, 'CLOUD_C')
    dens = k.step(n, cov, k.add(cov, .22))
    ccol = k.mix(k.step(k.sub(n, n2), -.10, .10), k.rgb((.55, .6, .7, 1), 'CLOUD_D'), k.rgb((1, 1, 1, 1), 'CLOUD_L'))
    dens = k.mul(dens, k.step(zz, .02, .20), k.value(.6, 'CLOUD_A'))
    st = 0.0
    for sk, had, r, ku in ((70.0, .50, .046, 1.5), (150.0, .42, .060, .9)):     # dua lapis bintang
        vo = k.n('ShaderNodeTexVoronoi', {'Vector': gen, 'Scale': sk}, feature='F1')
        cc = k.sep(vo.outputs['Color'])
        st = k.add(st, k.mul(k.step(vo.outputs['Distance'], r, r * .3), k.gt(cc[0], had), k.add(.25, k.mul(cc[1], cc[1], 1.5)), ku))
    pj = k.add(k.add(k.mul(x, .42), k.mul(y, -.62)), k.mul(z, .66))              # jalur Bima Sakti: bulatan besar condong
    jl = k.math('EXPONENT', k.mul(pj, pj, -26.0))
    kb = k.noise(gen, 3.4, 8.0, .62, .6)
    bima = k.mul(jl, k.step(kb, .30, .78), k.add(.35, k.mul(.65, k.step(k.noise(gen, 9.0, 6.0, .7), .35, .7))))
    btg = k.value(0.0, 'BINTANG')
    seen = k.mix(1.0, base, skala(k, k.rgb((1, .9, .7, 1), 'SUN_C'), k.mul(halo, k.value(1.0, 'HALO'))), 'ADD')
    seen = k.mix(1.0, seen, skala(k, (.90, .95, 1.10, 1), k.mul(st, btg, k.step(zz, .02, .25), 1.9)), 'ADD')
    seen = k.mix(1.0, seen, skala(k, (.40, .42, .56, 1), k.mul(bima, btg, k.step(zz, .04, .35), .30)), 'ADD')
    seen = k.mix(dens, seen, ccol)
    # jerebu mendatar supaya ufuk menyatu dengan gunung jauh
    seen = k.mix(k.mul(k.math('EXPONENT', k.mul(zz, -16.0)), .85), seen, k.mix(k.mul(k.math('POWER', k.math('MAXIMUM', dt, 0.0), 5.0), k.value(0.0, 'HAZE_G')), k.rgb((.6, .7, .85, 1), 'HAZE_C'), k.rgb((1, .8, .5, 1), 'HAZE_S')))
    bgL = k.n('ShaderNodeBackground', {'Color': k.mix(k.value(0.0, 'SKY_N'), base, skala(k, (1.06, 1.0, .92, 1), k.n('ShaderNodeRGBToBW', {'Color': base}).outputs[0])), 'Strength': k.value(1.0, 'SKY_L')}).outputs[0]
    bgC = k.n('ShaderNodeBackground', {'Color': seen, 'Strength': 1.0}).outputs[0]
    k.set(k.n('ShaderNodeOutputWorld').inputs['Surface'], k.n('ShaderNodeMixShader', {0: k.n('ShaderNodeLightPath').outputs['Is Camera Ray'], 1: bgL, 2: bgC}).outputs[0])
    w.cycles.sampling_method = 'NONE'
