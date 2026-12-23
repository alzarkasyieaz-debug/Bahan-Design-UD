"""Bahan prosedural Masjid Quba: bata lumpur, batu, bata tanah liat yang dilepa putih, basalt, marmar, kanvas, kota dan kebun kurma.

Nilai kawalan (ditetapkan setiap bingkai oleh adegan.py):
LEPA = garis lepa putih yang menyapu bangunan 1986 dari kiblat ke utara, MODEN = 0 kampung lama .. 1 kota moden,
MALAM = suluhan lampu, HAZE = jerebu jarak jauh.
Setiap mesh boleh membawa atribut 'lampu' (suluhan emas), 'lampuh' (suluhan hijau pucat serambi menara) dan 'warna' (rawak setiap bangunan)."""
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


WARM, HIJAU = (1.0, .60, .26, 1), (.62, 1.0, .74, 1)


def finish(k, sh, ind, col=None, haze=True, gain=1.0, em=None, hijau=False):
    """ind = warna ringkas untuk pantulan tidak langsung; col = warna permukaan (hidupkan suluhan atribut 'lampu').
    em = (warna, kekuatan) pancaran tambahan; hijau = hidupkan juga suluhan atribut 'lampuh'."""
    lp = k.n('ShaderNodeLightPath').outputs
    see = k.math('MAXIMUM', lp['Is Camera Ray'], lp['Is Glossy Ray'])
    cheap = k.n('ShaderNodeBsdfDiffuse', {'Color': ind}).outputs[0]
    if col is not None:
        ml = k.value(0.0, 'MALAM')
        w, s = k.mix(1.0, col, WARM, 'MULTIPLY'), k.mul(k.attr('lampu'), ml, gain)
        if hijau:                                        # dua warna suluhan dalam satu pancaran
            h = k.mul(k.attr('lampuh'), ml, gain)
            w = k.mix(k.math('DIVIDE', h, k.add(k.add(s, h), 1e-4)), w, k.mix(1.0, col, HIJAU, 'MULTIPLY'))
            s = k.add(s, h)
        sh = k.n('ShaderNodeAddShader', {0: sh, 1: k.n('ShaderNodeEmission', {'Color': w, 'Strength': s}).outputs[0]}).outputs[0]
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


def bata(k, u, v, c1, c2, joint, bw, bh, ms, big=(.5, .25), stain=None):
    """Warna susunan bata pada koordinat (u, v) dengan tompok rona besar."""
    br = k.n('ShaderNodeTexBrick', {'Vector': k.comb(u, v, 0.0), 'Color1': srgb(c1), 'Color2': srgb(c2), 'Mortar': srgb(joint), 'Scale': 1.0,
                                    'Mortar Size': ms, 'Mortar Smooth': .15, 'Bias': 0.0, 'Brick Width': bw, 'Row Height': bh})
    return k.mix(k.mul(k.step(k.noise(k.pos(), big[0], 3.0, .6), .35, .75), big[1]), br.outputs['Color'], srgb(stain or c2), 'MIX')


def batu(name, c1, c2, joint, bw, bh, ms=.02, rough=.85, big=(.5, .25), stain=None, spec=.2):
    k = new(name)
    u, v, _ = muka(k)
    col = bata(k, u, v, c1, c2, joint, bw, bh, ms, big, stain)
    finish(k, bsdf(k, col, rough, spec), avg(c1, c2), col)


def kayu(name, c1, c2, sk):
    """Kayu: urat halus memanjang mengikut paksi yang skalanya kecil."""
    k = new(name)
    x, y, z = k.sep(k.obj())
    nz = k.noise(k.comb(k.mul(x, sk[0]), k.mul(y, sk[1]), k.mul(z, sk[2])), 1.0, 3.0, .6)
    col = k.mix(k.step(nz, .25, .75), srgb(c1), srgb(c2))
    finish(k, bsdf(k, col, .85), avg(c1, c2), col)


BATALIAT = ('#c07b54', '#a8623f', '#dcc6a6')


def lepaputih(name, bilang=None):
    """Bata tanah liat yang bertukar putih apabila garis LEPA melaluinya (kiblat dahulu, kemudian ke utara).
    bilang = bilangan bata sekeliling kubah (guna koordinat objek); None = dinding rata."""
    k = new(name)
    if bilang:
        x, y, z = k.sep(k.obj())
        u, v = k.mul(k.math('ARCTAN2', y, x), bilang * .55 / 6.2831853), z
        bt = bata(k, u, v, *BATALIAT, .55, .24, .022, (.6, .3), '#cf9068')
    else:
        u, v, _ = muka(k)
        bt = bata(k, u, v, *BATALIAT, .62, .26, .020, (.4, .3), '#cf9068')
    x, y, z = k.sep(k.pos())
    nz = k.noise(k.pos(), .30, 3.0, .6)
    s = k.add(k.sub(k.add(y, k.mul(k.abs(x), .30)), k.mul(z, .8)), k.mul(nz, 9.0))
    f = k.step(k.sub(k.value(-200.0, 'LEPA'), s), 0.0, 1.6)
    wh = k.mix(k.step(k.noise(k.pos(), .22, 3.0, .6), .3, .7), srgb('#efebe2'), srgb('#e3ddd1'))
    col = k.mix(f, bt, wh)
    ind = k.mix(f, avg(*BATALIAT[:2]), srgb('#e6e0d5'))
    finish(k, bsdf(k, col, .85), ind, col, hijau=True)


def corak_halaman(px=36):
    """Lukis corak lantai marmar halaman (29 x 34.8 m) mengikut pelan 1986: panel putih berbingkai gelap dan bulatan di tengah."""
    import numpy as np
    from PIL import Image, ImageDraw
    W, H = 29.0, 34.8
    ss = 2
    im = Image.new('RGB', (int(W * px * ss), int(H * px * ss)), (70, 70, 72))
    d = ImageDraw.Draw(im)
    PT, GL, KL, HT, MR = (232, 226, 216), (74, 74, 76), (138, 136, 134), (34, 33, 35), (122, 58, 46)
    q = lambda u, v: ((u + W / 2) * px * ss, (H / 2 - v) * px * ss)

    def kotak(u0, u1, v0, v1, c):
        a, b = q(u0, v1), q(u1, v0)
        d.rectangle([a[0], a[1], b[0], b[1]], fill=c)

    def sel(u0, u1, v0, v1, isi, tepi=.52, jalur=.15):
        """Satu petak: jalur putih di keliling, bingkai gelap, isi di tengah."""
        kotak(u0 - jalur, u1 + jalur, v0 - jalur, v1 + jalur, PT)
        kotak(u0 + jalur, u1 - jalur, v0 + jalur, v1 - jalur, GL)
        if isi != GL:
            kotak(u0 + jalur + tepi, u1 - jalur - tepi, v0 + jalur + tepi, v1 - jalur - tepi, isi)
    for s in (-1, 1):                                    # baris luar, tengah dan dalam di utara dan selatan
        r = lambda a, b: (s * a, s * b) if s > 0 else (s * b, s * a)
        for (u0, u1, c) in ((-9.0, -3.4, PT), (-3.4, 3.4, GL), (3.4, 9.0, PT)):
            sel(u0, u1, *r(12.3, 17.2), c)
        for (u0, u1, c) in ((-9.0, -5.2, GL), (-5.2, -1.2, PT), (-1.2, 1.2, GL), (1.2, 5.2, PT), (5.2, 9.0, GL)):
            sel(u0, u1, *r(8.1, 12.3), c)
        for (u0, u1, c) in ((-9.0, -3.0, PT), (-3.0, 3.0, GL), (3.0, 9.0, PT)):
            sel(u0, u1, *r(5.5, 8.1), c)
        sel(*sorted((s * 5.6, s * 9.0)), -5.5, 5.5, PT)
        v = [-17.2, -11.4, -5.6, .1, 5.9, 11.6, 17.2]    # jalur tepi antara tiang
        for i, (a, b) in enumerate(zip(v, v[1:])):
            u0, u1 = sorted((s * 9.4, s * 14.3))
            sel(u0, u1, a, b, KL if i in (0, 5) else PT if i % 2 else GL)
            if i in (0, 5):                              # empat penjuru: bintang lapan bucu
                cx, cy = (u0 + u1) / 2, (a + b) / 2
                for ang, c, R in ((0, PT, 1.55), (45, PT, 1.55), (0, MR, 1.05), (45, MR, 1.05), (22.5, PT, .5)):
                    d.polygon([q(cx + R * np.cos(np.radians(ang + 90 * j)), cy + R * np.sin(np.radians(ang + 90 * j))) for j in range(4)], fill=c)
    sel(-5.6, 5.6, -5.5, 5.5, GL)
    for su in (-1, 1):
        for sv in (-1, 1):
            kotak(*sorted((su * 3.1, su * 4.6)), *sorted((sv * 3.1, sv * 4.6)), PT)
        kotak(*sorted((su * 3.3, su * 4.5)), -1.6, 1.6, KL)
        kotak(-1.6, 1.6, *sorted((su * 3.3, su * 4.5)), KL)
    for R, c in ((2.9, KL), (2.55, HT), (2.1, PT), (1.35, HT), (1.1, MR), (.62, PT), (.3, HT)):
        a, b = q(-R, R), q(R, -R)
        d.ellipse([a[0], a[1], b[0], b[1]], fill=c)
    im = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
    a = np.asarray(im, np.float32)[::-1] / 255
    img = bpy.data.images.new('halaman', im.width, im.height)
    img.pixels.foreach_set(np.concatenate([a, np.ones(a.shape[:2] + (1,), np.float32)], 2).ravel())
    img.update()
    return img


def build():
    M.clear()
    CTRL.clear()
    _group_haze()
    # ---- zaman awal
    batu('lumpur', '#b8946a', '#a07c54', '#8c6c48', .42, .15, .010, .95, (1.1, .45), '#c6a57c')
    simple('tikarlumpur', '#c0a078', '#a88760', 1.6, .95, coord='pos')
    batu('asasbatu', '#8f8274', '#6b6057', '#574c42', .47, .24, .035, .95, (1.9, .35), '#a59683')
    simple('batang', '#8c7458', '#5f4a34', 5.0, .95)
    kayu('kayu', '#9d7c58', '#745a40', (9.0, 9.0, .55))
    simple('pelepah', '#c9aa70', '#a28449', 2.2, .95, coord='pos')
    simple('pelepahhijau', '#8a9a4c', '#5f7436', 2.2, .95, coord='pos')
    simple('tikar', '#c2a66a', '#a0854e', 4.0, .95)
    simple('kain', '#6b2f2a', '#4c211e', 2.0, .95)
    simple('buahkering', '#8a4a22', '#5e2d16', 9.0, .7, .3)
    # ---- batu zaman Umar ibn Abd al-Aziz dan lepa putih Uthmaniyah
    batu('batu707', '#e0c491', '#cda868', '#9c8353', 1.0, .48, .016, .9, (.35, .35), '#c7ab7e')
    batu('batu707b', '#c7a368', '#a98650', '#7d6638', 1.0, .48, .018, .9, (.35, .3), '#cdb990')
    kayu('jati', '#7f6043', '#614930', (3.5, 3.5, 5.0))
    simple('atapliat', '#cdb58c', '#b89d72', .5, .95, coord='pos')
    simple('lepa', '#eee9df', '#ddd5c6', .6, .9, coord='pos')
    simple('gelap', '#1d1814', None, rough=.9)
    simple('emas', '#e2ab3e', None, rough=.24, spec=.5, metal=1.0)
    batu('batugelaplama', '#565452', '#444240', '#2f2d2c', .62, .31, .022, .85, (.6, .3), '#63605c')
    simple('hijau', '#2f7a55', '#256446', 1.0, .5, .4)
    # ---- bangunan 1986
    batu('basalt', '#5b5e5f', '#4a4d4e', '#393b3c', 1.16, .40, .016, .7, (.35, .35), '#686b6b', .3)
    lepaputih('putih')
    lepaputih('putihkubah', 64)
    lepaputih('putihkubahkecil', 30)
    simple('tiangkelabu', '#77736d', '#5f5c57', .9, .45, .4)
    simple('marmarputih', '#efeae0', '#d9d2c5', .7, .45, .4)
    simple('batuhitam', '#4a4340', '#3a3431', 1.0, .6, .3)
    simple('kon', '#4d5457', '#3b4144', 1.2, .5, .4)
    kayu('pintu', '#6b4529', '#4c2f1b', (6.0, 6.0, .8))
    k = new('putihdalam')                                # dinding kiblat dalam: diterangi lampu dewan siang dan malam
    nz = k.noise(k.pos(), .3, 3.0, .6)
    col = k.mix(k.step(nz, .3, .7), srgb('#ebe5d8'), srgb('#ddd4c2'))
    finish(k, bsdf(k, col, .85), srgb('#e2dac9'), em=(k.mix(1.0, col, (1.0, .80, .52, 1), 'MULTIPLY'), k.mul(k.attr('lampu'), k.add(.55, k.mul(k.value(0.0, 'MALAM'), .5)))))
    k = new('tingkap')                                   # kaca tingkap: gelap pada siang hari, hangat pada waktu malam
    finish(k, bsdf(k, srgb('#20262a'), .25, .5), srgb('#262b2e'), em=(srgb('#ffb962'), k.mul(k.value(0.0, 'MALAM'), 1.5)))
    simple('atapputih', '#e4dfd4', '#cfc8ba', .5, .9, coord='pos')
    k = new('permaidani')                                # permaidani merah dengan garis saf
    x, y, z = k.sep(k.pos())
    ln = k.gt(k.fract(k.mul(y, 1 / 1.25)), .90)
    col = k.mix(ln, k.mix(k.step(k.noise(k.pos(), 1.6, 3.0), .3, .7), srgb('#9c2a26'), srgb('#7d1f1f')), srgb('#d9b27a'))
    finish(k, bsdf(k, col, .95), srgb('#86302a'), col)
    k = new('lantaihalaman')                             # corak marmar halaman, digilap
    x, y, z = k.sep(k.pos())
    im = k.n('ShaderNodeTexImage', {'Vector': k.comb(k.add(k.mul(x, 1 / 29.0), .5), k.add(k.mul(k.sub(y, 4.0), 1 / 34.8), .5), 0.0)}, image=corak_halaman(), extension='EXTEND')
    nz = k.noise(k.pos(), .8, 5.0, .68, .6)
    col = k.mix(k.mul(k.step(nz, .35, .75), .16), im.outputs['Color'], srgb('#a79f94'))
    finish(k, bsdf(k, col, k.add(.10, k.mul(nz, .10)), .5), srgb('#8f8b86'), col)
    k = new('kanvas')                                    # bumbung kanvas boleh tarik: separa lut cahaya
    x, y, z = k.sep(k.obj())
    ks = k.step(k.abs(k.sub(k.fract(k.mul(x, 1 / 1.9)), .5)), .468, .49)
    col = k.mix(k.mul(ks, .5), k.mix(k.noise(k.pos(), .4, 2.0), srgb('#f6f0e2'), srgb('#ebe2cf')), srgb('#b9a98c'))
    df = k.n('ShaderNodeBsdfDiffuse', {'Color': col}).outputs[0]
    tr = k.n('ShaderNodeBsdfTranslucent', {'Color': k.mix(.4, col, srgb('#ffe6ba'))}).outputs[0]
    finish(k, k.n('ShaderNodeMixShader', {0: .46, 1: df, 2: tr}).outputs[0], srgb('#efe6d3'), col)
    k = new('lampugelang')                               # lampu gelang dewan solat: menyala siang dan malam
    finish(k, bsdf(k, srgb('#e8d8b0'), .4, .4), srgb('#e8d8b0'), em=(srgb('#ffdf9e'), k.add(2.6, k.mul(k.value(0.0, 'MALAM'), 3.0))))
    k = new('dataranbatu')                               # dataran luar: granit cerah berjalur, licin; lampu tiang memantul pada malam hari
    x, y, z = k.sep(k.pos())
    tx, ty = k.fract(k.mul(x, 1 / 11.6)), k.fract(k.mul(y, 1 / 11.6))
    band = k.math('MAXIMUM', k.gt(k.abs(k.sub(tx, .5)), .460), k.gt(k.abs(k.sub(ty, .5)), .460))
    sx, sy = k.fract(k.mul(x, 1 / 1.16)), k.fract(k.mul(y, 1 / 1.16))
    jejak = k.math('DIVIDE', k.n('ShaderNodeCameraData').outputs['View Distance'], k.math('MAXIMUM', k.mul(k.abs(k.sep(k.n('ShaderNodeNewGeometry').outputs['Incoming'])[2]), 1700.0), .5))
    jt = k.mul(k.math('MAXIMUM', k.gt(sx, .965), k.gt(sy, .965)), k.sub(1.0, k.step(jejak, .05, .35)))
    nz = k.noise(k.pos(), .35, 4.0, .65)
    tile = k.white(k.floor(k.mul(x, 1 / 1.16)), k.floor(k.mul(y, 1 / 1.16)), 1.0)
    c = k.mix(k.step(nz, .3, .72), srgb('#ddd5c7'), srgb('#c9bfae'))
    c = k.mix(k.mul(tile, .15), c, srgb('#a8a093'))
    c = k.mix(k.mul(band, .66, k.sub(1.0, k.mul(.6, k.step(jejak, .5, 2.5)))), c, srgb('#7d7974'))
    c = k.mix(k.mul(jt, .30), c, srgb('#7d7972'))
    e = k.mul(k.value(0.0, 'MALAM'), k.add(k.mul(k.attr('lampu'), .5), .035))
    finish(k, bsdf(k, c, k.add(.13, k.mul(nz, .10)), .5), srgb('#d0c7b8'), None, em=(k.mix(1.0, c, (1.0, .74, .46, 1), 'MULTIPLY'), e))
    k = new('air')                                       # kolam: permukaan gelap berkilat dengan riak halus
    x, y, z = k.sep(k.pos())
    rp = k.noise(k.comb(x, k.mul(y, .55), k.value(0.0, 'RIAK')), 1.6, 3.0, .55)
    nrm = k.n('ShaderNodeBump', {'Height': rp, 'Strength': .10, 'Distance': .12}).outputs[0]
    finish(k, bsdf(k, srgb('#0d1a22'), .03, .9, normal=nrm), srgb('#22323a'), haze=False)
    k = new('tanglung')                                  # kaca tanglung
    finish(k, bsdf(k, srgb('#e6dab4'), .3, .5), srgb('#d8c79a'), em=(srgb('#ffc478'), k.mul(k.value(0.0, 'MALAM'), 9.0)))
    simple('tiangbesi', '#3a4a44', '#2c3a35', 1.0, .5, .5)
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
    base = k.mix(k.gt(w, .84), base, srgb('#dccdb0'))
    base = k.mix(k.mul(k.step(nz, .35, .7), .35), base, srgb('#8f7350'))
    col = k.mix(k.mul(win, .86), base, srgb('#2f241b'))
    finish(k, bsdf(k, col, .95), srgb('#b59669'))
    k = new('gedung')                                    # rumah kedai dan pangsapuri: grid tingkap, sebahagian menyala pada waktu malam
    u, v, side = muka(k)
    w = k.attr('warna')
    cu, cv = k.mul(u, 1 / 3.3), k.mul(v, 1 / 3.45)
    win = k.mul(k.step(k.abs(k.sub(k.fract(cu), .5)), .27, .24), k.step(k.abs(k.sub(k.fract(cv), .55)), .27, .24), side)
    base = k.mix(w, srgb('#ddceb4'), srgb('#bda98a'))
    base = k.mix(k.gt(k.fract(k.mul(w, 7.0)), .66), base, srgb('#e6e0d2'))
    base = k.mix(k.gt(k.fract(k.mul(w, 13.0)), .84), base, srgb('#bd9a80'))
    base = k.mix(k.mul(k.sub(1.0, side), .55), base, srgb('#a99c8a'))
    lit = k.gt(k.white(k.floor(cu), k.floor(cv), k.floor(k.mul(w, 613.0))), .70)
    dekat = k.sub(1.0, k.mul(.85, k.step(k.n('ShaderNodeCameraData').outputs['View Distance'], 200.0, 620.0)))   # elak kelipan tingkap jauh
    col = k.mix(k.mul(win, dekat, k.add(.42, k.mul(k.white(k.floor(cu), k.floor(cv), 3.0), .30))), base, srgb('#46505a'))
    ml = k.value(0.0, 'MALAM')
    e = k.mul(ml, k.add(k.mul(win, lit, k.add(.10, k.mul(k.white(k.floor(cu), k.floor(cv), 9.0), .42))), .022))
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
        finish(k, k.n('ShaderNodeMixShader', {0: .3, 1: d, 2: t}).outputs[0], srgb(b), c)
    simple('buah', '#c8762c', '#9c4f1c', 3.0, .8)
    # ---- bumi: pasir, tanah kebun, batuan gunung, lava; bertukar kepada kota apabila MODEN = 1
    k = new('bumi')
    p = k.pos()
    x, y, z = k.sep(p)
    nzv = k.sep(k.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    n1, n2, n3 = k.noise(p, .018, 4.0, .6), k.noise(p, .45, 4.0, .7), k.noise(p, .0011, 5.0, .65)
    # jejak satu piksel di tanah (m): corak yang lebih halus daripadanya dipudarkan supaya tidak berkelip berhampiran ufuk
    jejak = k.math('DIVIDE', k.n('ShaderNodeCameraData').outputs['View Distance'], k.math('MAXIMUM', k.mul(k.abs(k.sep(k.n('ShaderNodeNewGeometry').outputs['Incoming'])[2]), 1700.0), .5))
    f2, f26 = k.step(jejak, .35, 1.6), k.step(jejak, 2.5, 9.0)
    n2 = k.add(k.mul(n2, k.sub(1.0, f2)), k.mul(.5, f2))
    dist = k.math('SQRT', k.add(k.mul(x, x), k.mul(y, y)))
    pasir = k.mix(k.step(n2, .3, .7), srgb('#cbb290'), srgb('#b0946f'))
    pasir = k.mix(k.step(n1, .42, .66), pasir, srgb('#b99a75'))
    ladang = k.mix(k.step(n2, .3, .7), srgb('#8a874c'), srgb('#64743a'))
    ladang = k.mix(k.step(k.noise(p, .034, 3.0), .5, .62), ladang, srgb('#8b7350'))
    far = k.mul(k.step(k.add(dist, k.mul(k.sub(n1, .5), 130.0)), 48.0, 120.0), k.sub(1.0, k.step(dist, 1900.0, 3200.0)))
    col = k.mix(k.mul(far, k.step(n1, .36, .52), .82), pasir, ladang)
    lava = k.mix(k.step(n1, .3, .7), srgb('#6b5746'), srgb('#54453a'))
    col = k.mix(k.mul(k.step(dist, 1900.0, 3600.0), k.step(n3, .44, .54)), col, lava)
    md = k.value(0.0, 'MODEN')
    vo = k.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 1 / 24.0}, feature='F1', distance='CHEBYCHEV')
    rc = k.sep(vo.outputs['Color'])
    blok = k.mix(rc[0], srgb('#cabca6'), srgb('#a29480'))
    blok = k.mix(k.gt(vo.outputs['Distance'], .36), blok, srgb('#837a70'))
    blok = k.mix(k.mul(f26, .92), blok, srgb('#a99c8a'))
    urban = k.mix(k.step(n2, .3, .7), srgb('#978a78'), srgb('#82776a'))
    urban = k.mix(k.mul(k.step(n1, .40, .62), .6), urban, srgb('#ac9a80'))
    urban = k.mix(k.step(dist, 1380.0, 1600.0), urban, blok)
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
    sp = k.mul(ml, kota, k.gt(rc[1], .55), k.step(vo.outputs['Distance'], .16, .05), k.step(dist, 1380.0, 1600.0), 2.6)
    finish(k, bsdf(k, col, 1.0, 0.0, normal=nrm), srgb('#b8966a'), em=(srgb('#ffb566'), sp))
    k = new('kebun')                                     # tanah kebun kurma: rumput dan alur pengairan
    n1, n2 = k.noise(k.pos(), .05, 3.0), k.noise(k.pos(), .5, 3.0, .7)
    col = k.mix(k.step(n2, .3, .7), srgb('#7c8046'), srgb('#5a6a35'))
    col = k.mix(k.step(n1, .48, .66), col, srgb('#8f7650'))
    finish(k, bsdf(k, col, 1.0, 0.0), srgb('#727244'))
    k = new('debu')                                      # kepulan debu lembut
    ge = k.n('ShaderNodeNewGeometry')
    dt = k.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    k.set(dt.inputs[0], ge.outputs['Normal'])
    k.set(dt.inputs[1], ge.outputs['Incoming'])
    a = k.mul(k.step(k.abs(dt.outputs['Value']), .15, .95), k.step(k.noise(k.obj(), 1.3, 3.0, .6), .25, .75), k.n('ShaderNodeObjectInfo').outputs['Alpha'])
    s = k.n('ShaderNodeMixShader', {0: .5, 1: k.n('ShaderNodeBsdfDiffuse', {'Color': srgb('#d6b98e')}).outputs[0], 2: k.n('ShaderNodeBsdfTranslucent', {'Color': srgb('#d6b98e')}).outputs[0]}).outputs[0]
    s = k.n('ShaderNodeMixShader', {0: .45, 1: s, 2: k.n('ShaderNodeEmission', {'Color': srgb('#c9ad84'), 'Strength': .85}).outputs[0]}).outputs[0]
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeMixShader', {0: a, 1: k.n('ShaderNodeBsdfTransparent').outputs[0], 2: s}).outputs[0])
    k = new('kapur')                                     # garis pelan dan garis arah kiblat yang bercahaya
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], k.n('ShaderNodeEmission', {'Color': srgb('#ffc95e'), 'Strength': k.value(1.0, 'KAPUR')}).outputs[0])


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
    # cahaya langit boleh dineutralkan (SKY_N) supaya kawasan teduh tidak terlalu biru, seperti imbangan putih kamera
    kelabu = k.n('ShaderNodeRGBToBW', {'Color': base}).outputs[0]
    lembut = k.mix(k.value(0.0, 'SKY_N'), base, k.mix(1.0, (1.06, 1.0, .92, 1), k.comb(kelabu, kelabu, kelabu), 'MULTIPLY'))
    bgL = k.n('ShaderNodeBackground', {'Color': lembut, 'Strength': k.value(1.0, 'SKY_L')}).outputs[0]
    bgC = k.n('ShaderNodeBackground', {'Color': seen, 'Strength': k.value(1.0, 'SKY_V')}).outputs[0]
    k.set(k.n('ShaderNodeOutputWorld').inputs['Surface'], k.n('ShaderNodeMixShader', {0: k.n('ShaderNodeLightPath').outputs['Is Camera Ray'], 1: bgL, 2: bgC}).outputs[0])
    w.cycles.sampling_method = 'NONE'
