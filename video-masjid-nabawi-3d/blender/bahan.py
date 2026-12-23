"""Bahan prosedural Masjid Nabawi: bata lumpur, batu, kayu, plumbum, kubah hijau, marmar, kota dan gurun.

Nilai kawalan (ditetapkan setiap bingkai oleh adegan.py):
HIJAU = sapuan cat hijau pada kubah, MODEN = 0 oasis lama .. 1 kota moden, MALAM = suluhan lampu, HAZE = jerebu jarak jauh.
Setiap mesh boleh membawa atribut 'lampu' (kecerahan suluhan malam) dan 'warna' (rawak setiap bangunan)."""
import bpy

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
        elif abs(cur - v) > 1e-5:
            s.default_value = v


def _group_haze():
    g = bpy.data.node_groups.new('G_HAZE', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    k = NT(g)
    gi = k.n('NodeGroupInput')
    dist = k.n('ShaderNodeCameraData').outputs['View Distance']
    f = k.sub(1.0, k.math('EXPONENT', k.mul(dist, k.value(0.0001, 'HAZE_D'), -1.0)))
    em = k.n('ShaderNodeEmission', {'Color': k.rgb((0.6, 0.7, 0.85, 1), 'HAZE_C'), 'Strength': 1.0})
    mx = k.n('ShaderNodeMixShader', {0: f, 1: gi.outputs[0], 2: em.outputs[0]})
    k.set(k.n('NodeGroupOutput').inputs[0], mx.outputs[0])


WARM = (1.0, .60, .26, 1)


def finish(k, sh, ind, col=None, haze=True, gain=1.0, em=None):
    """ind = warna ringkas untuk pantulan tidak langsung; col = warna permukaan (hidupkan suluhan atribut 'lampu').
    em = (warna, kekuatan) pancaran tambahan."""
    lp = k.n('ShaderNodeLightPath').outputs
    see = k.math('MAXIMUM', lp['Is Camera Ray'], lp['Is Glossy Ray'])
    cheap = k.n('ShaderNodeBsdfDiffuse', {'Color': ind}).outputs[0]
    if col is not None:
        e = k.n('ShaderNodeEmission', {'Color': k.mix(1.0, col, WARM, 'MULTIPLY'), 'Strength': k.mul(k.attr('lampu'), k.value(0.0, 'MALAM'), gain)})
        sh = k.n('ShaderNodeAddShader', {0: sh, 1: e.outputs[0]}).outputs[0]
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


def simple(name, c1, c2=None, scale=1.5, rough=0.8, spec=0.2, metal=0.0, det=3.0, bumpy=0.0, coord='obj', lamp=True):
    k = new(name)
    col, nrm = srgb(c1), None
    if c2 is not None:
        nz = k.noise(k.obj() if coord == 'obj' else k.pos(), scale, det, 0.6)
        col = k.mix(k.step(nz, 0.3, 0.7), srgb(c1), srgb(c2))
        nrm = bump(k, nz, bumpy, 0.2) if bumpy else None
    finish(k, bsdf(k, col, rough, spec, metal, nrm), avg(c1, c2 or c1), col if lamp else None)


def muka(k):
    """Koordinat bata: u = sepanjang muka dinding apa pun arahnya, v = tinggi (atau y pada permukaan rata)."""
    x, y, z = k.sep(k.pos())
    nx, ny, nz = k.sep(k.n('ShaderNodeNewGeometry').outputs['True Normal'])
    ln = k.math('SQRT', k.add(k.add(k.mul(nx, nx), k.mul(ny, ny)), 1e-6))
    u = k.math('DIVIDE', k.sub(k.mul(nx, y), k.mul(ny, x)), ln)
    flat = k.gt(k.abs(nz), 0.75)
    inv = k.sub(1.0, flat)
    return k.add(k.mul(u, inv), k.mul(x, flat)), k.add(k.mul(z, inv), k.mul(y, flat)), inv


def batu(name, c1, c2, joint, bw, bh, ms=.02, rough=.85, big=(.5, .25), stain=None, spec=.2):
    k = new(name)
    u, v, _ = muka(k)
    nz = k.noise(k.pos(), big[0], 3.0, .6)
    br = k.n('ShaderNodeTexBrick', {'Vector': k.comb(u, v, 0.0), 'Color1': srgb(c1), 'Color2': srgb(c2), 'Mortar': srgb(joint), 'Scale': 1.0,
                                    'Mortar Size': ms, 'Mortar Smooth': .15, 'Bias': 0.0, 'Brick Width': bw, 'Row Height': bh})
    col = k.mix(k.mul(k.step(nz, .35, .75), big[1]), br.outputs['Color'], srgb(stain or c2), 'MIX')
    finish(k, bsdf(k, col, rough, spec), avg(c1, c2), col)


def kayu(name, c1, c2, sk):
    """Kayu: urat halus memanjang mengikut paksi yang skalanya kecil."""
    k = new(name)
    x, y, z = k.sep(k.obj())
    nz = k.noise(k.comb(k.mul(x, sk[0]), k.mul(y, sk[1]), k.mul(z, sk[2])), 1.0, 3.0, .6)
    col = k.mix(k.step(nz, .25, .75), srgb(c1), srgb(c2))
    finish(k, bsdf(k, col, .85), avg(c1, c2), col)


def build():
    M.clear()
    CTRL.clear()
    _group_haze()
    # ---- zaman awal
    batu('lumpur', '#b8946a', '#a07c54', '#8c6c48', .42, .15, .010, .95, (1.1, .45), '#c6a57c')
    simple('tikarlumpur', '#c0a078', '#a88760', 1.6, .95, coord='pos')
    batu('asasbatu', '#a18c72', '#7c6a56', '#665642', .47, .24, .035, .95, (1.9, .35), '#b8a487')
    simple('batang', '#8c7458', '#5f4a34', 5.0, .95)
    kayu('kayu', '#9d7c58', '#745a40', (9.0, 9.0, .55))
    simple('pelepah', '#c9aa70', '#a28449', 2.2, .95, coord='pos')
    simple('pelepahhijau', '#8a9a4c', '#5f7436', 2.2, .95, coord='pos')
    simple('tikar', '#c2a66a', '#a0854e', 4.0, .95)
    simple('kain', '#6b2f2a', '#4c211e', 2.0, .95)
    # ---- batu zaman Umayyah dan Mamluk
    batu('batu707', '#d3bf98', '#bfa77c', '#96835f', 1.15, .575, .016, .9, (.35, .35), '#c7ab7e')
    batu('batu707b', '#c9b48b', '#b19a70', '#8c7a58', 1.15, .575, .016, .9, (.35, .3), '#d6c39c')
    kayu('jati', '#7f6043', '#614930', (3.5, 3.5, 5.0))
    simple('atapliat', '#cdb58c', '#b89d72', .5, .95, coord='pos')
    simple('lepa', '#eee8dc', '#ddd4c3', .6, .9, coord='pos')
    simple('gelap', '#1d1814', None, rough=.9)
    simple('emas', '#e2ab3e', None, rough=.24, spec=.5, metal=1.0)
    k = new('plumbum')                                   # kepingan plumbum: jalur kimpalan menegak ikut sudut
    x, y, z = k.sep(k.obj())
    nz = k.noise(k.obj(), 1.4, 3.0, .6)
    col = k.mix(k.step(nz, .3, .7), srgb('#a9b1b8'), srgb('#7f878f'))
    finish(k, bsdf(k, col, .42, .5, .55), avg('#a9b1b8', '#7f878f'), col)
    # ---- Kubah Hijau: bata -> lepa -> cat hijau menyapu dari puncak ke bawah
    k = new('kubah')
    x, y, z = k.sep(k.obj())
    nz = k.noise(k.obj(), 2.2, 3.0, .65)
    f = k.add(k.add(k.sub(12.4, z), k.mul(nz, 1.6)), k.mul(k.math('SINE', k.mul(k.math('ARCTAN2', y, x), 9.0)), .18))
    g = k.step(k.sub(k.value(-5.0, 'HIJAU'), f), 0.0, .55)
    base = k.mix(k.step(nz, .3, .7), srgb('#b9bfc4'), srgb('#8d949b'))
    gr = k.mix(k.step(nz, .25, .80), srgb('#1f7a4a'), srgb('#176239'))
    col = k.mix(g, base, gr)
    rough = k.add(.5, k.mul(g, -.10))
    finish(k, bsdf(k, col, rough, .4, k.mul(k.sub(1.0, g), .4)), srgb('#2a6e48'), k.mix(.35, col, srgb('#58c48a')), gain=1.0)
    batu('batakubah', '#b66a48', '#94503a', '#d3bfa4', .40, .16, .02, .9, (1.2, .3), '#c98a68')
    # ---- zaman Uthmaniyah
    batu('batumerah', '#aa8070', '#946c5e', '#c8b3a4', .62, .30, .012, .85, (.5, .25), '#b68f80')
    simple('tiangmerah', '#9c6352', '#855042', 1.4, .35, .5)
    simple('marmarputih', '#efeae0', '#d9d2c5', .7, .45, .4)
    simple('batuhitam', '#4a4340', '#3a3431', 1.0, .6, .3)
    # ---- zaman Saudi
    batu('granit', '#d3ad97', '#c39a84', '#ecdccd', 1.25, .5, .022, .8, (.3, .2), '#dcbba6')
    batu('granitpucat', '#e2d3bd', '#d6c4aa', '#c1ad90', 1.25, .5, .014, .8, (.3, .2), '#e9ddca')
    batu('krim', '#e8d9bd', '#dccaaa', '#c9b692', 1.4, .7, .012, .8, (.25, .2), '#f0e4cd')
    simple('krimgelap', '#b9a077', '#9d8560', 1.0, .85)
    k = new('chevron')                                   # jalur zigzag merah-putih pada menara
    u, v, _ = muka(k)
    zz = k.fract(k.add(k.mul(v, 1.15), k.mul(k.math('PINGPONG', u, .45), 1.5)))
    col = k.mix(k.step(k.abs(k.sub(zz, .5)), .20, .26), srgb('#8a4a38'), srgb('#efe5d2'))
    finish(k, bsdf(k, col, .85), avg('#8a4a38', '#efe5d2'), col)
    k = new('atapmarmar')                                # bumbung marmar putih dengan garis grid
    x, y, z = k.sep(k.pos())
    ln = k.math('MAXIMUM', k.gt(k.fract(k.mul(x, 1 / 6.25)), .965), k.gt(k.fract(k.mul(y, 1 / 6.25)), .965))
    col = k.mix(k.mul(ln, .45), k.mix(k.noise(k.pos(), .12, 3.0), srgb('#e9e2d3'), srgb('#d8cfbd')), srgb('#a99b83'))
    finish(k, bsdf(k, col, .8), srgb('#dfd7c7'), col, gain=.6)
    k = new('kubah27')                                   # kubah gelongsor: jubin krim, corak bintang biru-emas
    x, y, z = k.sep(k.obj())
    a = k.mul(k.math('ARCTAN2', y, x), 24 / 6.2831853)
    rib = k.step(k.abs(k.sub(k.fract(a), .5)), .40, .48)
    ring = k.step(k.abs(k.sub(k.fract(k.mul(z, .85)), .5)), .40, .48)
    dia = k.step(k.add(k.abs(k.sub(k.fract(a), .5)), k.abs(k.sub(k.fract(k.mul(z, .85)), .5))), .20, .26)
    col = k.mix(k.math('MAXIMUM', k.mul(rib, .7), k.mul(ring, .7)), k.mix(dia, srgb('#5f86a0'), srgb('#efe4cb')), srgb('#c79a48'))
    finish(k, bsdf(k, col, .45, .4), srgb('#dfd3b8'), col)
    # lantai dataran: marmar putih berkilat dengan jalur kelabu; lampu dataran memantul pada malam hari
    k = new('marmar')
    x, y, z = k.sep(k.pos())
    tx, ty = k.fract(k.mul(x, 1 / 12.75)), k.fract(k.mul(y, 1 / 12.75))
    band = k.math('MAXIMUM', k.gt(k.abs(k.sub(tx, .5)), .455), k.gt(k.abs(k.sub(ty, .5)), .455))
    sx, sy = k.fract(k.mul(x, 1 / 1.275)), k.fract(k.mul(y, 1 / 1.275))
    jt = k.math('MAXIMUM', k.gt(sx, .965), k.gt(sy, .965))
    nz = k.noise(k.pos(), .35, 4.0, .65)
    tile = k.white(k.floor(k.mul(x, 1 / 1.275)), k.floor(k.mul(y, 1 / 1.275)), 1.0)
    c = k.mix(k.step(nz, .3, .72), srgb('#ece4d4'), srgb('#d8cdb9'))
    c = k.mix(k.mul(tile, .16), c, srgb('#b9b1a2'))
    c = k.mix(k.mul(band, .62), c, srgb('#8d8a86'))
    c = k.mix(k.mul(jt, .30), c, srgb('#7d7972'))
    lx = k.mul(k.sub(k.fract(k.add(k.mul(k.sub(x, 12.5), 1 / 25.5), .5)), .5), 25.5)
    ly = k.mul(k.sub(k.fract(k.add(k.mul(k.sub(y, 15.5), 1 / 25.5), .5)), .5), 25.5)
    d2 = k.add(k.mul(lx, lx), k.mul(ly, ly))
    pool = k.math('DIVIDE', 1.0, k.add(1.0, k.mul(d2, 1 / 34.0)))
    e = k.mul(k.value(0.0, 'MALAM'), k.add(k.mul(pool, .66), .045))
    finish(k, bsdf(k, c, k.add(.13, k.mul(nz, .10)), .5), srgb('#ddd8cd'), None, em=(k.mix(1.0, c, (1.0, .74, .46, 1), 'MULTIPLY'), e))
    # payung: membran PTFE putih separa lut cahaya; corak melekat pada membran melalui atribut pu, pv; 'tutup' = lipatan
    k = new('payung')
    x, y, tt = k.attr('pu'), k.attr('pv'), k.attr('tutup')
    d = k.math('MAXIMUM', k.abs(x), k.abs(y))
    r = k.math('SQRT', k.add(k.mul(x, x), k.mul(y, y)))
    a = k.mul(k.math('ARCTAN2', y, x), 16 / 6.2831853)
    pet = k.step(k.add(k.mul(k.abs(k.sub(k.fract(a), .5)), 5.0), k.abs(k.sub(r, 4.4))), 1.35, 1.0)
    edge = k.mul(k.step(d, 11.2, 11.4), k.step(d, 12.0, 11.8))
    cin = k.step(k.abs(k.sub(r, 6.5)), .30, .14)
    col = k.mix(k.math('MAXIMUM', k.mul(pet, .8), k.mul(edge, .85)), srgb('#f5f1e7'), srgb('#4f7f9e'))
    col = k.mix(k.mul(cin, .8), col, srgb('#c99a45'))
    z = k.sep(k.obj())[2]
    bz = k.fract(k.mul(z, .235))
    st = k.math('MAXIMUM', k.step(k.abs(k.sub(bz, .5)), .06, .04), k.step(k.abs(k.sub(bz, .64)), .035, .02))
    tup = k.mix(st, k.mix(k.step(k.math('SINE', k.mul(k.math('ARCTAN2', y, x), 16.0)), -.3, .3), srgb('#e4dfd2'), srgb('#a9b4b9')), srgb('#c08d38'))
    col = k.mix(k.step(tt, .35, .8), col, tup)
    df = k.n('ShaderNodeBsdfDiffuse', {'Color': col}).outputs[0]
    tr = k.n('ShaderNodeBsdfTranslucent', {'Color': k.mix(.35, col, srgb('#ffe9c4'))}).outputs[0]
    finish(k, k.n('ShaderNodeMixShader', {0: k.mul(k.sub(1.0, tt), .42), 1: df, 2: tr}).outputs[0], srgb('#ece6d8'), col)
    simple('tiangpayung', '#e6dccb', '#d3c5ae', 1.0, .5, .4)
    simple('biru', '#3f6f8f', None, rough=.45, spec=.4)
    k = new('tanglung')                                  # kaca tanglung
    finish(k, bsdf(k, srgb('#d8c79a'), .3, .5), srgb('#d8c79a'), em=(srgb('#ffc478'), k.mul(k.value(0.0, 'MALAM'), 7.0)))
    for i, c in enumerate(('#f3f1ea', '#efe9dc', '#1e1d22', '#d9d2c2', '#5b6673', '#2a2430')):
        simple(f'jubah{i}', c, None, rough=.95, lamp=True)
    simple('kulit', '#9c6b4a', None, rough=.8)
    simple('besi', '#d9a72e', '#c08f22', .4, .5, .4)     # kren
    # ---- kota
    k = new('rumah')                                     # rumah lama: lepa lumpur, tingkap kecil jarang
    u, v, side = muka(k)
    w = k.attr('warna')
    cu, cv = k.mul(u, 1 / 2.9), k.mul(v, 1 / 3.1)
    pick = k.gt(k.white(k.floor(cu), k.floor(cv), k.floor(k.mul(w, 997.0))), .52)
    win = k.mul(k.step(k.abs(k.sub(k.fract(cu), .5)), .17, .15), k.step(k.abs(k.sub(k.fract(cv), .58)), .21, .19), pick, side)
    nz = k.noise(k.pos(), .5, 3.0, .6)
    base = k.mix(w, srgb('#c9ad80'), srgb('#a98a61'))
    base = k.mix(k.gt(w, .78), base, srgb('#dccdb0'))
    base = k.mix(k.mul(k.step(nz, .35, .7), .35), base, srgb('#8f7350'))
    col = k.mix(k.mul(win, .86), base, srgb('#2f241b'))
    finish(k, bsdf(k, col, .95), srgb('#b59669'))
    k = new('gedung')                                    # hotel moden: grid tingkap, sebahagian menyala pada waktu malam
    u, v, side = muka(k)
    w = k.attr('warna')
    cu, cv = k.mul(u, 1 / 3.3), k.mul(v, 1 / 3.55)
    win = k.mul(k.step(k.abs(k.sub(k.fract(cu), .5)), .30, .27), k.step(k.abs(k.sub(k.fract(cv), .55)), .30, .27), side)
    base = k.mix(w, srgb('#ddceb4'), srgb('#bda98a'))
    base = k.mix(k.gt(k.fract(k.mul(w, 7.0)), .72), base, srgb('#bd9a80'))
    base = k.mix(k.mul(k.sub(1.0, side), .55), base, srgb('#a99c8a'))
    lit = k.gt(k.white(k.floor(cu), k.floor(cv), k.floor(k.mul(w, 613.0))), .66)
    dekat = k.sub(1.0, k.mul(.8, k.step(k.n('ShaderNodeCameraData').outputs['View Distance'], 260.0, 760.0)))   # elak kelipan tingkap jauh
    col = k.mix(k.mul(win, dekat, k.add(.42, k.mul(k.white(k.floor(cu), k.floor(cv), 3.0), .30))), base, srgb('#46505a'))
    col = k.mix(k.mul(side, k.gt(k.fract(k.mul(v, 1 / 14.2)), .955), .5), col, srgb('#f1e8d6'))
    ml = k.value(0.0, 'MALAM')
    e = k.mul(ml, k.add(k.mul(win, lit, k.add(.10, k.mul(k.white(k.floor(cu), k.floor(cv), 9.0), .42))), .030))
    finish(k, bsdf(k, col, .8), srgb('#d6c8ae'), None, em=(srgb('#ffb868'), e))
    simple('jalan', '#5a5751', '#4a4742', .3, .9, coord='pos')
    # ---- daun
    for nm_, a, b in (('kurma', '#7f9150', '#4c6632'), ('kurma2', '#8fa062', '#5d7540')):
        k = new(nm_)
        rd = k.n('ShaderNodeObjectInfo').outputs['Random']
        c = k.mix(k.step(k.noise(k.obj(), .9, 2.0), .3, .7), srgb(a), srgb(b))
        c = k.mix(k.mul(rd, .35), c, srgb('#a3a367'))
        d = k.n('ShaderNodeBsdfDiffuse', {'Color': c}).outputs[0]
        t = k.n('ShaderNodeBsdfTranslucent', {'Color': k.mix(.5, c, srgb('#c4c76a'))}).outputs[0]
        finish(k, k.n('ShaderNodeMixShader', {0: .3, 1: d, 2: t}).outputs[0], srgb(b))
    simple('buah', '#c8762c', '#9c4f1c', 3.0, .8)
    # ---- bumi: pasir oasis, ladang, batuan gunung, lava; bertukar kepada kota apabila MODEN = 1
    k = new('bumi')
    p = k.pos()
    x, y, z = k.sep(p)
    nzv = k.sep(k.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    n1, n2, n3 = k.noise(p, .018, 4.0, .6), k.noise(p, .45, 4.0, .7), k.noise(p, .0011, 5.0, .65)
    # jejak satu piksel di tanah (m): corak yang lebih halus daripadanya dipudarkan supaya tidak berkelip berhampiran ufuk
    jejak = k.math('DIVIDE', k.n('ShaderNodeCameraData').outputs['View Distance'], k.math('MAXIMUM', k.mul(k.abs(k.sep(k.n('ShaderNodeNewGeometry').outputs['Incoming'])[2]), 1700.0), .5))
    f2, f26 = k.step(jejak, .35, 1.6), k.step(jejak, 2.5, 9.0)
    n2 = k.add(k.mul(n2, k.sub(1.0, f2)), k.mul(.5, f2))
    dx, dy = x, k.sub(y, 60.0)
    dist = k.math('SQRT', k.add(k.mul(dx, dx), k.mul(dy, dy)))
    pasir = k.mix(k.step(n2, .3, .7), srgb('#cdb490'), srgb('#b3966f'))
    pasir = k.mix(k.step(n1, .42, .66), pasir, srgb('#bf9f78'))
    ladang = k.mix(k.step(n2, .3, .7), srgb('#8f8a4e'), srgb('#6c7a3a'))
    far = k.mul(k.step(k.add(dist, k.mul(k.sub(n1, .5), 240.0)), 130.0, 260.0), k.sub(1.0, k.step(dist, 2300.0, 3600.0)))
    col = k.mix(k.mul(far, k.step(n1, .40, .56), .75), pasir, ladang)
    lava = k.mix(k.step(n1, .3, .7), srgb('#6b5746'), srgb('#54453a'))
    col = k.mix(k.mul(k.step(dist, 2600.0, 4200.0), k.step(n3, .46, .56)), col, lava)
    md = k.value(0.0, 'MODEN')
    vo = k.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 1 / 26.0}, feature='F1', distance='CHEBYCHEV')
    rc = k.sep(vo.outputs['Color'])
    blok = k.mix(rc[0], srgb('#c6b8a2'), srgb('#a29480'))
    blok = k.mix(k.gt(vo.outputs['Distance'], .36), blok, srgb('#837a70'))
    blok = k.mix(k.mul(f26, .92), blok, srgb('#a99c8a'))
    urban = k.mix(k.step(n2, .3, .7), srgb('#8b7f70'), srgb('#766c60'))
    urban = k.mix(k.mul(k.step(n1, .40, .62), .6), urban, srgb('#a8957a'))
    urban = k.mix(k.step(dist, 1500.0, 1800.0), urban, blok)
    slope = k.sub(1.0, nzv)
    kota = k.mul(md, k.sub(1.0, k.step(k.add(dist, k.mul(k.sub(n3, .5), 5000.0)), 5200.0, 8000.0)), k.sub(1.0, k.step(slope, .004, .02)))
    col = k.mix(kota, col, urban)
    rk = k.noise(p, .012, 6.0, .72)
    rock = k.mix(k.step(rk, .32, .68), srgb('#96705a'), srgb('#5c4234'))
    rock = k.mix(k.step(k.noise(p, .0035, 3.0), .5, .7), rock, srgb('#a8866c'))
    fr = k.step(slope, .006, .035)
    col = k.mix(fr, col, rock)
    h = k.add(k.mul(rk, fr, 34.0), k.mul(n2, .10))
    nrm = k.n('ShaderNodeBump', {'Height': h, 'Strength': .9, 'Distance': 1.0}).outputs[0]
    ml = k.value(0.0, 'MALAM')
    sp = k.mul(ml, kota, k.gt(rc[1], .55), k.step(vo.outputs['Distance'], .16, .05), k.step(dist, 1500.0, 1800.0), 2.6)
    finish(k, bsdf(k, col, 1.0, 0.0, normal=nrm), srgb('#b8966a'), em=(srgb('#ffb566'), sp))
    k = new('debu')                                      # kepulan debu lembut
    ge = k.n('ShaderNodeNewGeometry')
    dt = k.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    k.set(dt.inputs[0], ge.outputs['Normal'])
    k.set(dt.inputs[1], ge.outputs['Incoming'])
    a = k.mul(k.step(k.abs(dt.outputs['Value']), .15, .95), k.step(k.noise(k.obj(), 1.3, 3.0, .6), .25, .75), k.n('ShaderNodeObjectInfo').outputs['Alpha'])
    s = k.n('ShaderNodeMixShader', {0: .5, 1: k.n('ShaderNodeBsdfDiffuse', {'Color': srgb('#d6b98e')}).outputs[0], 2: k.n('ShaderNodeBsdfTranslucent', {'Color': srgb('#d6b98e')}).outputs[0]}).outputs[0]
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeMixShader', {0: a, 1: k.n('ShaderNodeBsdfTransparent').outputs[0], 2: s}).outputs[0])
    k = new('kapur')                                     # garis pelan bercahaya
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeEmission', {'Color': srgb('#ffe2a0'), 'Strength': k.value(1.0, 'KAPUR')}).outputs[0])


def world():
    """Langit: kecerunan ringkas untuk pencahayaan; kecerunan + awan + bintang untuk kamera."""
    w = bpy.data.worlds.new('langit')
    bpy.context.scene.world = w
    w.use_nodes = True
    k = NT(w.node_tree)
    x, y, z = k.sep(k.n('ShaderNodeTexCoord').outputs['Generated'])
    zz = k.math('MAXIMUM', z, 0.0)
    base = k.mix(k.step(zz, 0.0, 0.22), k.rgb((.8, .85, .9, 1), 'SKY_H'), k.rgb((.35, .55, .85, 1), 'SKY_M'))
    base = k.mix(k.step(zz, 0.12, 0.85), base, k.rgb((.1, .25, .6, 1), 'SKY_Z'))
    ca = k.add(k.mul(x, k.value(0.0, 'GLOW_X')), k.mul(y, k.value(1.0, 'GLOW_Y')))
    gl = k.mul(k.step(ca, .1, 1.0), k.sub(1.0, k.step(zz, 0.0, .42)))
    base = k.mix(k.mul(gl, k.value(0.0, 'GLOW_A')), base, k.rgb((1, .5, .2, 1), 'GLOW_C'))
    den = k.add(zz, 0.09)
    t = k.value(0.0, 'CLOUD_T')
    cx, cy = k.add(k.math('DIVIDE', x, den), t), k.math('DIVIDE', y, den)
    n = k.noise(k.comb(cx, cy, k.mul(t, .35)), .62, 9.0, .56, .25)
    n2 = k.noise(k.comb(k.add(cx, .10), k.sub(cy, .14), k.mul(t, .35)), .62, 5.0, .56, .25)
    cov = k.value(0.5, 'CLOUD_C')
    dens = k.step(n, cov, k.add(cov, .17))
    ccol = k.mix(k.step(k.sub(n, n2), -.10, .10), k.rgb((.55, .6, .7, 1), 'CLOUD_D'), k.rgb((1, 1, 1, 1), 'CLOUD_L'))
    dens = k.mul(dens, k.step(zz, .015, .16), k.value(.9, 'CLOUD_A'))
    vo = k.n('ShaderNodeTexVoronoi', {'Vector': k.n('ShaderNodeTexCoord').outputs['Generated'], 'Scale': 95.0}, feature='F1')
    st = k.mul(k.step(vo.outputs['Distance'], .050, .014), k.gt(k.sep(vo.outputs['Color'])[0], .55), k.step(zz, .08, .4), k.value(0.0, 'BINTANG'))
    seen = k.mix(dens, k.mix(st, base, (1.6, 1.6, 1.8, 1)), ccol)
    bgL = k.n('ShaderNodeBackground', {'Color': base, 'Strength': k.value(1.0, 'SKY_L')}).outputs[0]
    bgC = k.n('ShaderNodeBackground', {'Color': seen, 'Strength': k.value(1.0, 'SKY_V')}).outputs[0]
    k.set(k.n('ShaderNodeOutputWorld').inputs['Surface'], k.n('ShaderNodeMixShader', {0: k.n('ShaderNodeLightPath').outputs['Is Camera Ray'], 1: bgL, 2: bgC}).outputs[0])
    w.cycles.sampling_method = 'NONE'
