"""Bahan prosedural: rupa bumi (warna satelit), batuan Jabal Nur, bangunan bandar, jalan, Masjidil Haram, langit dan jerebu.

Nilai kawalan (ditetapkan setiap bingkai oleh adegan.py):
MODEN = 1 bandar hari ini .. 0 lembah kosong (610 M), MALAM = lampu bandar, HAZE_* = jerebu mengikut jarak dan ketinggian,
SUN_X/Y/Z = arah matahari, GARIS = hujung garis kedudukan (0..1)."""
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


def bumi(name, nur=False):
    """Tanah dan gunung. Warna besar daripada imej Sentinel-2; tekstur batu halus ialah prosedur."""
    k = new(name)
    p = k.pos()
    x, y, z = k.sep(p)
    N = k.sep(k.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    md, ml = k.value(1.0, 'MODEN'), k.value(0.0, 'MALAM')
    jk = jejak(k)
    s2 = petak(k, 'warna9', x, y)
    if not nur:
        jauh = k.step(k.math('MAXIMUM', k.abs(k.sub(x, 1700.0)), k.abs(k.sub(y, 1946.0))), 7800.0, 8900.0)
        s2 = k.mix(jauh, s2, petak(k, 'warna21', x, y))
    fr0 = k.step(k.sub(1.0, N), .025, .16)
    s2 = k.n('ShaderNodeHueSaturation', {'Color': s2, 'Saturation': k.sub(1.02, k.mul(fr0, .26)), 'Value': .88}).outputs[0]
    rk = k.noise(p, .020 if not nur else .055, 7.0, .66)
    h2 = k.noise(p, .16 if not nur else .42, 4.0, .68)
    f2 = k.sub(1.0, k.step(jk, 1.2, 5.0)) if not nur else k.sub(1.0, k.step(jk, .5, 2.2))
    h2 = k.add(k.mul(h2, f2), k.mul(.5, k.sub(1.0, f2)))
    slope = k.sub(1.0, N)
    fr = k.step(slope, .025, .16)
    gelap = k.mul(k.mix(k.step(rk, .36, .64), (1.18, 1.18, 1.18, 1), (.56, .56, .56, 1)), 1.0)
    batu = k.mix(1.0, s2, gelap, 'MULTIPLY')
    batu = k.mix(1.0, batu, k.mix(k.step(h2, .32, .68), (1.12, 1.10, 1.08, 1), (.70, .70, .72, 1)), 'MULTIPLY')
    if not nur:
        d1, d2 = k.noise(p, .040, 7.0, .74, .8), k.abs(k.sub(k.noise(p, .013, 6.0, .60, .6), .5))
        fd = k.sub(1.0, k.step(jk, 3.0, 11.0))
        batu = k.mix(k.mul(fd, .90), batu, k.mix(1.0, batu, k.mix(k.step(d1, .36, .64), (1.30, 1.27, 1.23, 1), (.55, .55, .57, 1)), 'MULTIPLY'))
        batu = k.mix(k.mul(k.step(d2, .035, .006), fd, .55), batu, k.mix(1.0, batu, (.52, .50, .50, 1), 'MULTIPLY'))      # alur kecil di cerun
    batu = k.mix(k.mul(k.step(k.noise(p, .006, 3.0), .45, .70), .30), batu, k.mix(1.0, batu, (1.10, .86, .72, 1), 'MULTIPLY'))   # tompok kemerahan
    if nur:
        # salutan gelap gurun pada muka batu curam, serbuk cerah di tempat landai dan rekahan
        g1, g2, g3 = k.noise(p, .10, 4.0, .6), k.noise(k.n('ShaderNodeVectorMath', {0: p, 1: (71.0, 13.0, 5.0)}, operation='ADD').outputs[0], .10, 4.0, .6), k.noise(p, .23, 3.0)
        pq = k.comb(k.add(x, k.mul(k.sub(g1, .5), 26.0)), k.add(y, k.mul(k.sub(g2, .5), 26.0)), k.mul(z, 1.9))
        vo = k.n('ShaderNodeTexVoronoi', {'Vector': pq, 'Scale': .12}, feature='DISTANCE_TO_EDGE')
        rek = k.mul(k.sub(1.0, k.step(vo.outputs['Distance'], .0, .045)), k.step(g3, .42, .62), f2, fr)
        batu = k.mix(k.mul(k.step(slope, .10, .42), .55), batu, k.mix(k.step(h2, .3, .7), (.155, .112, .080, 1), (.085, .064, .050, 1)))
        batu = k.mix(k.mul(rek, .42), batu, (.055, .042, .034, 1))
        dk = k.sub(1.0, k.step(jk, .012, .075))                                  # butiran dekat: kerikil dan permukaan kasar
        h3, h4 = k.noise(p, 2.6, 5.0, .70), k.noise(p, 11.0, 3.0, .65)
        batu = k.mix(k.mul(dk, .75), batu, k.mix(1.0, batu, k.mix(k.step(h3, .34, .66), (1.20, 1.18, 1.16, 1), (.72, .72, .74, 1)), 'MULTIPLY'))
        h = k.add(k.add(k.mul(rk, fr, 1.6), k.mul(h2, f2, .55)), k.mul(k.add(k.mul(h3, .065), k.mul(h4, .010)), dk))
    else:
        h = k.add(k.add(k.mul(rk, fr, 13.0), k.mul(h2, fr, f2, 1.6)), k.add(k.mul(d1, fr, fd, 6.0), k.mul(k.step(d2, .0, .035), fr, fd, 1.6)))
    padat = k.sep(petak(k, 'kota', x, y, 'Linear'))[0]
    n1, n0 = k.noise(p, .05, 3.0), k.noise(p, .0045, 5.0, .62)
    jln = k.mix(k.step(n1, .35, .65), (.205, .178, .148, 1), (.262, .222, .176, 1))
    kota = k.mul(k.step(padat, .06, .24), k.sub(1.0, k.mul(fr, .5)))
    asli = k.mix(k.step(n0, .30, .72), (.285, .212, .140, 1), (.225, .166, .112, 1))     # dasar lembah tanpa bandar
    n5, n6 = k.noise(p, .019, 8.0, .72), k.noise(p, .21, 5.0, .70)
    asli = k.mix(1.0, asli, k.mix(k.step(n5, .34, .66), (1.14, 1.13, 1.12, 1), (.70, .70, .71, 1)), 'MULTIPLY')
    asli = k.mix(k.sub(1.0, k.step(jk, .8, 5.0)), asli, k.mix(1.0, asli, k.mix(k.step(n6, .32, .68), (1.12, 1.12, 1.12, 1), (.68, .68, .70, 1)), 'MULTIPLY'))
    wd = k.abs(k.sub(k.noise(p, .0016, 5.0, .55), .5))                                    # alur wadi berpasir cerah
    asli = k.mix(k.mul(k.step(wd, .022, .004), .55), asli, (.345, .275, .195, 1))
    sm = k.n('ShaderNodeTexVoronoi', {'Vector': k.comb(x, y, 0.0), 'Scale': .038}, feature='F1')
    asli = k.mix(k.mul(k.step(sm.outputs['Distance'], .13, .07), k.gt(k.sep(sm.outputs['Color'])[0], .45), .8), asli, (.060, .058, .034, 1))     # semak samun
    dasar = k.mix(1.0, s2, k.mix(k.step(h2, .3, .7), (1.06, 1.05, 1.04, 1), (.82, .82, .82, 1)), 'MULTIPLY')
    kini = k.mix(kota, k.mix(fr, dasar, batu), jln)
    lama = k.mix(1.0, (.215, .166, .122, 1), gelap, 'MULTIPLY')
    lama = k.mix(1.0, lama, k.mix(k.step(h2, .32, .68), (1.12, 1.10, 1.08, 1), (.72, .72, .74, 1)), 'MULTIPLY')
    col = k.mix(md, k.mix(fr, asli, k.mix(.72, batu, lama)), kini)
    nrm = k.n('ShaderNodeBump', {'Height': h, 'Strength': .85, 'Distance': 1.0}).outputs[0]
    em = (srgb('#ffb26a'), k.mul(ml, md, kota, .055))
    finish(k, bsdf(k, col, 1.0, 0.0, normal=nrm), (.27, .21, .15, 1), em)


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


def osm3d():
    """Masjidil Haram dan Menara Jam: warna daripada data OSM; corak mengikut 'jenis' muka."""
    k = new('osm3d')
    c = k.n('ShaderNodeAttribute', attribute_name='c').outputs['Color']
    j = k.attr('j')
    u, v = k.sep(k.n('ShaderNodeUVMap').outputs[0])[:2]
    is_ = lambda a: k.mul(k.gt(j, a - .5), k.gt(a + .5, j))
    jk = jejak(k)
    ml = k.value(0.0, 'MALAM')
    # hotel
    cu, cv = k.math('DIVIDE', u, 4.1), k.math('DIVIDE', v, 3.9)
    fu, fv = k.fract(cu), k.fract(cv)
    t1 = k.sub(1.0, k.step(jk, .6, 2.0))
    win = k.mul(k.gt(fu, .20), k.gt(.80, fu), k.gt(fv, .26), k.gt(.80, fv))
    win = k.add(k.mul(win, t1), k.mul(.32, k.sub(1.0, t1)))
    acak = k.white(k.floor(cu), k.floor(cv), 5.0)
    # gerbang masjid: tiga aras lengkung antara jalur marmar
    gu, gv = k.sub(k.fract(k.math('DIVIDE', u, 5.4)), .5), k.fract(k.math('DIVIDE', v, 6.9))
    lk = k.math('SQRT', k.add(k.mul(gu, gu), k.math('POWER', k.mul(k.math('MAXIMUM', k.sub(gv, .52), 0.0), 1.15), 2.0)))
    t2 = k.sub(1.0, k.step(jk, .8, 2.6))
    grb = k.mul(k.gt(.30, lk), k.gt(gv, .06))
    grb = k.add(k.mul(grb, t2), k.mul(.40, k.sub(1.0, t2)))
    jalur = k.mul(k.gt(k.fract(k.math('DIVIDE', v, 1.15)), .5), t1, .20)
    m2 = k.mix(jalur, (.660, .640, .600, 1), (.420, .410, .395, 1))
    m2 = k.mix(grb, m2, (.115, .098, .080, 1))
    x, y, z = k.sep(k.pos())
    kisi = k.math('MAXIMUM', k.gt(.05, k.fract(k.math('DIVIDE', x, 9.0))), k.gt(.05, k.fract(k.math('DIVIDE', y, 9.0))))
    m5 = k.mix(k.mul(kisi, t1, .22), k.mix(1.0, c, (.92, .92, .92, 1), 'MULTIPLY'), (.36, .34, .31, 1))
    col = k.mix(k.mul(is_(1), win), c, (.060, .066, .072, 1))
    col = k.mix(is_(2), col, m2)
    col = k.mix(is_(5), col, m5)
    em = k.add(k.mul(is_(1), k.add(.10, k.mul(win, k.gt(acak, .52), k.add(.4, k.mul(acak, .9))))), k.add(k.mul(is_(2), k.add(.42, k.mul(grb, 1.0))), k.add(k.mul(is_(0), .95), k.add(k.mul(is_(3), 1.15), k.add(k.mul(is_(4), .45), k.mul(is_(5), .30))))))
    ew = k.mix(k.math('MAXIMUM', is_(1), is_(2)), k.mix(1.0, c, (1.0, .95, .86, 1), 'MULTIPLY'), k.mix(1.0, k.mix(.5, c, (.8, .8, .8, 1)), (1.0, .74, .46, 1), 'MULTIPLY'))
    b = k.n('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': k.sub(.72, k.add(k.mul(is_(3), .36), k.mul(is_(4), .40))), 'Metallic': k.mul(is_(3), .85), 'Specular IOR Level': .35})
    finish(k, b.outputs[0], (.50, .46, .40, 1), (ew, k.mul(ml, em)))


def build():
    M.clear(), CTRL.clear(), IMG.clear()
    f = os.environ['NUR_OLAH']
    a = np.load(f'{f}/warna_9000.npz')

    def lembut(c):
        """Marmar dan atap terlalu cerah dimampatkan, bayang diangkat, dan rona ganjil (atap berwarna, bayang biru) didekatkan kepada rona batu."""
        L = c.mean(-1, keepdims=True)
        rona = c / np.maximum(L, 1e-4)
        hijau = np.clip((rona[..., 1:2] - rona[..., 0:1] + .02) / .08, 0, 1)          # tumbuhan kekal hijau
        rona = np.array([1.265, .985, .750]) + (rona - np.array([1.265, .985, .750])) * (.42 + .5 * hijau)
        L = np.minimum(L, .30) + np.maximum(L - .30, 0) * .22
        return (rona * (L + .55 * np.maximum(.13 - L, 0))).astype(np.float32)
    r = lembut(a['rgb'])
    r = np.clip(r + 1.1 * (r - gaussian_filter(r, (2.2, 2.2, 0))), .012, .75)          # tajamkan imej satelit 10 m
    imej('warna9', r[::-1], a['ekst'])
    b = np.load(f'{f}/warna_21000.npz')
    imej('warna21', lembut(b['rgb'])[::-1], b['ekst'])
    t = np.load(f'{f}/tanah.npz')
    x0, x1, y0, y1, d = t['ekst']
    imej('kota', np.stack([t['padat'], t['bina']], -1), (x0, y0, x1, y1))
    _group_haze()
    bumi('bumi')
    bumi('nur', True)
    bangunan()
    jalan()
    osm3d()
    simple('marmar', '#efece4', '#dcd7cb', .25, .55, .4, em=('#fff2dc', .85))
    simple('marmarplaza', '#cfc8ba', '#b7ae9e', .05, .7, .3, em=('#ffe2b8', .34))
    simple('kelabu', '#8f8a80', '#7d786e', .3, .8, em=('#ffe2b8', .3))
    simple('teduh', '#4a4339', '#3a342c', .4, .9, em=('#ffc889', .9))
    simple('kiswah', '#0b0b0c', '#131314', 6.0, .62, .25, em=('#1a1a1c', .3))
    simple('emas', '#e2ac3d', '#c98f28', 3.0, .34, .5, .85, em=('#ffc04a', .9))
    simple('hijau', '#1d5a38', '#174a2d', 2.0, .6, .3, em=('#39a86a', .8))
    simple('konkrit', '#b9ae9c', '#9f937f', .6, .9)
    simple('logam', '#c9ccce', '#aeb2b5', 1.0, .45, .4)
    simple('atap', '#d8d3c6', '#c4bdad', .5, .7)
    simple('karet', '#141414')
    k = new('batugua')                                   # bongkah granit di puncak dan gua
    p, N = k.pos(), k.sep(k.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    n1, n2, n3 = k.noise(p, .55, 6.0, .68), k.noise(p, 3.2, 5.0, .70), k.noise(p, .16, 3.0)
    c = k.mix(k.step(n1, .32, .68), (.262, .188, .130, 1), (.128, .094, .070, 1))
    c = k.mix(k.mul(k.step(n2, .45, .75), .5), c, (.335, .255, .185, 1))
    c = k.mix(k.mul(k.step(n3, .5, .7), .45), c, (.215, .125, .080, 1))
    c = k.mix(k.mul(k.step(N, .55, .95), .35), c, (.345, .270, .200, 1))
    n4 = k.noise(p, 17.0, 3.0, .6)
    c = k.mix(k.mul(k.step(n4, .52, .72), .35), c, (.075, .060, .050, 1))
    h = k.add(k.add(k.mul(n1, .15), k.mul(n2, .014)), k.mul(n4, .0016))
    finish(k, bsdf(k, c, 1.0, 0.0, normal=k.n('ShaderNodeBump', {'Height': h, 'Strength': .9, 'Distance': 1.0}).outputs[0]), (.20, .15, .11, 1))
    for nm, a_, b_ in (('daun', '#5f7440', '#3f5530'), ):
        k = new(nm)
        c = k.mix(k.step(k.noise(k.pos(), .5, 2.0), .3, .7), srgb(a_), srgb(b_))
        finish(k, bsdf(k, c, .9), srgb(b_))
    k = new('pelita')                                    # pelita perkampungan Makkah 610 M, dilihat dari jauh
    finish(k, bsdf(k, (.2, .15, .1, 1), .9), (.2, .15, .1, 1), ((1.0, .52, .18, 1), 2.4))
    k = new('kereta')
    c = k.n('ShaderNodeAttribute', attribute_name='c').outputs['Color']
    finish(k, bsdf(k, c, .4, .5), (.35, .35, .35, 1))
    for nm, warna_, kuat in (('lampudepan', (1.0, .90, .70, 1), 9.0), ('lampubelakang', (1.0, .06, .02, 1), 4.0)):
        k = new(nm)
        finish(k, bsdf(k, (.4, .4, .4, 1) if nm == 'lampudepan' else (.25, .02, .01, 1), .5), (.2, .2, .2, 1), (warna_, k.mul(k.value(0.0, 'MALAM'), kuat)))
    k = new('orang')
    c = k.n('ShaderNodeAttribute', attribute_name='c').outputs['Color']
    finish(k, bsdf(k, c, .9), (.45, .43, .40, 1), (c, k.mul(k.value(0.0, 'MALAM'), .35)))
    k = new('tangga')
    c = k.n('ShaderNodeAttribute', attribute_name='c').outputs['Color']
    finish(k, bsdf(k, c, .9), (.42, .38, .32, 1), (c, k.mul(k.value(0.0, 'MALAM'), .05)))
    k = new('garis')                                     # garis kedudukan bercahaya: didedahkan mengikut GARIS, denyut bergerak ke hadapan
    uv = k.sep(k.n('ShaderNodeUVMap').outputs[0])
    gu = k.value(0.0, 'GARIS')
    ada = k.mul(k.gt(gu, uv[1]), k.value(1.0, 'GARIS_A'))
    lem = k.math('EXPONENT', k.mul(uv[0], uv[0], -5.5))
    dny = k.math('POWER', k.fract(k.sub(k.mul(uv[1], 14.0), k.value(0.0, 'GARIS_T'))), 6.0)
    hj = k.math('EXPONENT', k.mul(k.sub(gu, uv[1]), -60.0))
    ks = k.add(1.45, k.add(k.mul(dny, 1.7), k.mul(hj, 4.0)))
    em = k.n('ShaderNodeEmission', {'Color': k.mix(k.mul(k.step(lem, .55, 1.0), .75), (1.0, .42, .045, 1), (1.0, .80, .36, 1)), 'Strength': ks}).outputs[0]
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeMixShader', {0: k.mul(ada, lem), 1: k.n('ShaderNodeBsdfTransparent').outputs[0], 2: em}).outputs[0])
    for nm in ('sinar', 'sinar2'):                       # tiang cahaya penanda tempat
        k = new(nm)
        uv = k.sep(k.n('ShaderNodeUVMap').outputs[0])
        a = k.mul(k.value(0.0, nm.upper()), k.math('POWER', k.sub(1.0, uv[1]), 1.4), k.math('EXPONENT', k.mul(uv[0], uv[0], -6.0)), .85)
        em = k.n('ShaderNodeEmission', {'Color': (1.0, .58, .14, 1), 'Strength': 2.2}).outputs[0]
        k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeMixShader', {0: a, 1: k.n('ShaderNodeBsdfTransparent').outputs[0], 2: em}).outputs[0])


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
