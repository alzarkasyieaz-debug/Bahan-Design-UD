"""Bahan prosedural. Semua batu/bata bertukar daripada mentah kepada lepa putih melalui
satu nilai 'FRONT' (sapuan dari tengah ke tepi), dan objek jauh memudar melalui 'HAZE'."""
import bpy

M = {}
CTRL = {}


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

    def noise(self, vec, scale, detail=2.0, rough=0.5, dist=0.0, w=None):
        nd = self.t.nodes.new('ShaderNodeTexNoise')
        if w is not None:
            nd.noise_dimensions = '4D'
            self.set(nd.inputs['W'], w)
        if vec is not None:
            self.set(nd.inputs['Vector'], vec)
        self.set(nd.inputs['Scale'], scale)
        self.set(nd.inputs['Detail'], detail)
        self.set(nd.inputs['Roughness'], rough)
        self.set(nd.inputs['Distortion'], dist)
        return nd.outputs[0]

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


def ctrl(name, v):
    for s in CTRL[name]:
        cur = s.default_value
        if hasattr(cur, '__len__'):
            if any(abs(a - b) > 1e-5 for a, b in zip(cur, v)):
                s.default_value = v
        elif abs(cur - v) > 1e-5:
            s.default_value = v


# ------------------------------------------------------------------ kumpulan nod dikongsi
def _group_sweep():
    g = bpy.data.node_groups.new('G_SWEEP', 'ShaderNodeTree')
    g.interface.new_socket('Lepa', in_out='OUTPUT', socket_type='NodeSocketFloat')
    g.interface.new_socket('Kering', in_out='OUTPUT', socket_type='NodeSocketFloat')
    k = NT(g)
    pos = k.n('ShaderNodeNewGeometry').outputs['Position']
    x, y, z = k.sep(pos)
    s = k.math('ADD', k.math('MULTIPLY', k.math('ABSOLUTE', x), 0.85), k.math('MULTIPLY', z, 0.75))
    s = k.math('ADD', s, k.math('MULTIPLY', k.noise(pos, 0.55, 3.0, 0.6), 7.0))
    f = k.value(-50.0, 'FRONT')
    d = k.math('SUBTRACT', f, s)
    out = k.n('NodeGroupOutput')
    k.set(out.inputs['Lepa'], k.step(d, 0.0, 0.9))
    k.set(out.inputs['Kering'], k.step(d, 1.0, 9.0))
    return g


def _group_haze():
    g = bpy.data.node_groups.new('G_HAZE', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    k = NT(g)
    gi = k.n('NodeGroupInput')
    dist = k.n('ShaderNodeCameraData').outputs['View Distance']
    dens = k.value(0.0006, 'HAZE_D')
    f = k.math('SUBTRACT', 1.0, k.math('EXPONENT', k.math('MULTIPLY', k.math('MULTIPLY', dist, dens), -1.0)))
    f = k.math('MULTIPLY', f, 1.0)
    em = k.n('ShaderNodeEmission', {'Color': k.rgb((0.6, 0.7, 0.85, 1), 'HAZE_C'), 'Strength': 1.0})
    mx = k.n('ShaderNodeMixShader', {0: f, 1: gi.outputs[0], 2: em.outputs[0]})
    k.set(k.n('NodeGroupOutput').inputs[0], mx.outputs[0])
    return g


def finish(k, sh, haze=True, ind=(.45, .42, .36, 1)):
    if ind is not None:
        lp = k.n('ShaderNodeLightPath').outputs['Is Camera Ray']
        cheap = k.n('ShaderNodeBsdfDiffuse', {'Color': ind}).outputs[0]
    if haze:
        g = k.t.nodes.new('ShaderNodeGroup')
        g.node_tree = bpy.data.node_groups['G_HAZE']
        k.set(g.inputs[0], sh)
        sh = g.outputs[0]
    if ind is not None:
        sh = k.n('ShaderNodeMixShader', {0: lp, 1: cheap, 2: sh}).outputs[0]
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'], sh)


def new(name):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    mt.cycles.emission_sampling = 'NONE'                 # jerebu guna emisi: jangan jadikan setiap muka sumber cahaya
    M[name] = mt
    return mt, NT(mt.node_tree)


def bsdf(k, color, rough=0.75, spec=0.3, metal=0.0, normal=None, **extra):
    if rough >= 0.75 and not metal and not extra:
        nd = k.n('ShaderNodeBsdfDiffuse', {'Color': color})
        if normal is not None:
            k.set(nd.inputs['Normal'], normal)
        return nd.outputs[0]
    d = {'Base Color': color, 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec}
    nd = k.n('ShaderNodeBsdfPrincipled', d)
    if normal is not None:
        k.set(nd.inputs['Normal'], normal)
    for a, v in extra.items():
        k.set(nd.inputs[a.replace('_', ' ')], v)
    return nd.outputs[0]


def bump(k, h, strength=0.3, dist=0.05):
    nd = k.n('ShaderNodeBump', {'Height': h, 'Strength': strength, 'Distance': dist})
    return nd.outputs[0]


WHITE = (0.80, 0.785, 0.745, 1)


def masonry(name, kind, dome=False):
    mt, k = new(name)
    ob = k.n('ShaderNodeTexCoord').outputs['Object']
    pos = k.n('ShaderNodeNewGeometry').outputs['Position']
    x, y, z = k.sep(ob)
    big = k.noise(pos, 0.42, 2.0, 0.55)
    if kind == 'brick':
        if dome:                                         # koordinat sudut: 56 bata sekeliling, baris ikut lengkok
            u = k.math('MULTIPLY', k.math('ARCTAN2', y, x), 56 * 0.44 / 6.2831853)
            r = k.math('SQRT', k.math('ADD', k.math('MULTIPLY', x, x), k.math('MULTIPLY', y, y)))
            v = k.comb(u, k.math('MULTIPLY', k.math('ARCTAN2', k.math('SUBTRACT', z, 0.35), r), 4.42), 0.0)
        else:                                            # u = sepanjang muka dinding, apa pun arahnya
            nx, ny, nz = k.sep(k.n('ShaderNodeNewGeometry').outputs['True Normal'])
            ln = k.math('SQRT', k.math('ADD', k.math('ADD', k.math('MULTIPLY', nx, nx), k.math('MULTIPLY', ny, ny)), 1e-6))
            u = k.math('DIVIDE', k.math('SUBTRACT', k.math('MULTIPLY', nx, y), k.math('MULTIPLY', ny, x)), ln)
            flat = k.math('GREATER_THAN', k.math('ABSOLUTE', nz), 0.75)
            inv = k.math('SUBTRACT', 1.0, flat)
            v = k.comb(k.math('ADD', k.math('MULTIPLY', u, inv), k.math('MULTIPLY', x, flat)),
                       k.math('ADD', k.math('MULTIPLY', z, inv), k.math('MULTIPLY', y, flat)), 0.0)
        br = k.n('ShaderNodeTexBrick', {'Vector': v, 'Color1': srgb('#a4553a'), 'Color2': srgb('#7f3b28'),
                                        'Mortar': srgb('#b9a78f'), 'Scale': 1.0, 'Mortar Size': 0.014,
                                        'Mortar Smooth': 0.2, 'Bias': -0.1, 'Brick Width': 0.44, 'Row Height': 0.155})
        raw = k.mix(k.math('MULTIPLY', big, 0.55), br.outputs['Color'], srgb('#c98058'), 'MULTIPLY')
        raw = k.mix(k.step(big, 0.45, 0.75), raw, k.mix(0.35, raw, srgb('#d9a27c')))
    elif kind == 'vous':
        raw = k.mix(big, srgb('#c9b18c'), srgb('#a68b66'))
    else:
        raw = k.mix(big, srgb('#b3aa9a'), srgb('#8f867a'))
    g = k.t.nodes.new('ShaderNodeGroup')
    g.node_tree = bpy.data.node_groups['G_SWEEP']
    wet = srgb('#8d8a84')
    white = k.mix(k.math('MULTIPLY', big, 0.16), WHITE, (0.60, 0.585, 0.545, 1))
    col = k.mix(g.outputs['Lepa'], raw, k.mix(g.outputs['Kering'], wet, white))
    px, py, pz = k.sep(pos)
    sw = k.math('ADD', k.math('MULTIPLY', k.math('ABSOLUTE', px), 0.85), k.math('MULTIPLY', pz, 0.75))
    ind = k.mix(k.step(k.math('SUBTRACT', k.value(-50.0, 'FRONT'), sw), 3.0, 8.0), srgb({'brick': '#a05a40', 'vous': '#b89f79', 'cement': '#a1988a'}[kind]), WHITE)
    finish(k, bsdf(k, col, 0.82, 0.22), ind=ind)


def simple(name, c1, c2=None, scale=1.5, rough=0.8, spec=0.2, metal=0.0, coord='Object', haze=True, det=3.0, bumpy=0.0):
    mt, k = new(name)
    if c2 is None:
        col, nrm = srgb(c1), None
    else:
        v = k.n('ShaderNodeTexCoord').outputs['Object'] if coord == 'Object' else k.n('ShaderNodeNewGeometry').outputs['Position']
        nz = k.noise(v, scale, det, 0.6)
        col = k.mix(k.step(nz, 0.3, 0.7), srgb(c1), srgb(c2))
        nrm = bump(k, nz, bumpy, 0.2) if bumpy else None
    a, b = srgb(c1), srgb(c2 or c1)
    finish(k, bsdf(k, col, rough, spec, metal, nrm), haze, tuple((p + q) / 2 for p, q in zip(a, b)))
    return mt


def emissive(name, c, ctl, base='#d8c8a0'):
    mt, k = new(name)
    st = k.value(0.0, ctl)
    sh = bsdf(k, srgb(base), 0.4, 0.4, Emission_Color=srgb(c), Emission_Strength=st)
    finish(k, sh, ind=None)


def build():
    M.clear()
    CTRL.clear()
    _group_sweep()
    _group_haze()
    masonry('brick', 'brick')
    masonry('batakubah', 'brick', dome=True)
    masonry('cement', 'cement')
    masonry('vous', 'vous')
    simple('stone', '#77756f', '#56544f', 1.1, 0.9, 0.2, coord='World')
    mt, k = new('batabata')                              # longgokan bata: corak bata kecil tanpa mortar
    tc = k.n('ShaderNodeTexCoord')
    x, y, z = k.sep(tc.outputs['Object'])
    nx, ny, nz = k.sep(tc.outputs['Normal'])
    fx, fz = k.math('GREATER_THAN', k.math('ABSOLUTE', nx), 0.6), k.math('GREATER_THAN', k.math('ABSOLUTE', nz), 0.6)
    u = k.math('ADD', k.math('MULTIPLY', x, k.math('SUBTRACT', 1.0, fx)), k.math('MULTIPLY', y, fx))
    v = k.math('ADD', k.math('MULTIPLY', z, k.math('SUBTRACT', 1.0, fz)), k.math('MULTIPLY', y, fz))
    br = k.n('ShaderNodeTexBrick', {'Vector': k.comb(u, v, 0.0), 'Color1': srgb('#b0603f'), 'Color2': srgb('#7c3a27'), 'Mortar': srgb('#3a1c13'),
                                    'Scale': 1.0, 'Mortar Size': 0.007, 'Mortar Smooth': 0.1, 'Bias': 0.0, 'Brick Width': 0.26, 'Row Height': 0.086})
    finish(k, bsdf(k, br.outputs['Color'], 0.9), ind=srgb('#93492f'))
    simple('timber', '#8a6237', '#5f4022', 3.0, 0.8)
    simple('bamboo', '#c9a45c', '#9a7638', 0.9, 0.6, 0.3)
    simple('plank', '#a98250', '#7d5a33', 1.4, 0.85)
    simple('floor', '#a39a8c', '#8a8073', 0.8, 0.85, coord='World')
    simple('interior', '#e2d6bf', '#cdbf a6'.replace(' ', ''), 0.4, 0.9, 0.1, coord='World')
    simple('ballast', '#7c756b', '#4f4a43', 3.2, 0.95, 0.1, coord='World', bumpy=0.6)
    simple('sleeper', '#4c3a2a', '#33261a', 2.0, 0.9)
    simple('steel', '#a9a49c', None, rough=0.35, spec=0.5, metal=0.9)
    simple('iron', '#23262a', '#15171a', 2.0, 0.45, 0.5)
    simple('loco', '#1c3a2c', '#142b21', 1.0, 0.32, 0.55)
    simple('locored', '#8c1f17', None, rough=0.45)
    simple('brass', '#d9a441', None, rough=0.28, metal=1.0)
    simple('coach', '#6d2f1d', '#5b2415', 1.0, 0.4, 0.5)
    simple('cream', '#e3d3a8', None, rough=0.5)
    simple('coachroof', '#8b8983', '#74726d', 1.0, 0.8)
    simple('trunk', '#6f5a45', '#4a3b2d', 2.2, 0.95)
    simple('palmtrunk', '#a3998a', '#7d7365', 1.6, 0.95)
    simple('hedge', '#4f7a2c', '#2f5419', 3.5, 0.9, 0.1, coord='World', bumpy=0.8)
    simple('flower', '#d24a83', '#f0a03c', 2.6, 0.8, coord='World')
    simple('sand', '#d6b98a', '#bd9c6b', 1.5, 0.95, 0.05)
    simple('canvas', '#d8cba9', '#bfae87', 1.0, 0.9)
    simple('attap', '#a5834f', '#77592f', 5.0, 0.95, 0.05)
    simple('skin', '#7a4a2d', None, rough=0.6)
    for i, c in enumerate(('#e9e4d6', '#8b2f22', '#2f4d63', '#c79a3a', '#4b4a45', '#6b7d4a')):
        simple(f'cloth{i}', c, None, rough=0.9)
    simple('road', '#b9805a', '#9c6644', 0.5, 0.95, 0.08, coord='World', det=5.0)
    simple('path', '#c0a27e', '#a08158', 1.6, 0.9, 0.1, coord='World')
    simple('kerb', '#d9d5cb', '#b9b4a8', 1.0, 0.85, coord='World')
    emissive('lampu', '#ffae54', 'LAMP_E', '#f2ead8')
    emissive('tingkap', '#ff9d45', 'WIN_E', '#1b2026')

    # kaca tingkap siang: gelap berkilat (bercahaya hangat pada waktu senja)
    # bumbung genting: jalur beralun + variasi warna
    mt, k = new('tile')
    ob = k.n('ShaderNodeTexCoord').outputs['Object']
    x, y, z = k.sep(ob)
    row = k.math('FRACT', k.math('MULTIPLY', y, 2.6))
    colw = k.math('SINE', k.math('MULTIPLY', x, 21.0))
    nz = k.noise(ob, 1.3, 4.0, 0.7)
    c = k.mix(nz, srgb('#c96a3c'), srgb('#9d4426'))
    c = k.mix(k.math('MULTIPLY', k.step(row, 0.75, 1.0), 0.45), c, srgb('#5a2415'))
    h = k.math('ADD', k.math('MULTIPLY', colw, 0.5), row)
    finish(k, bsdf(k, c, 0.8, 0.2, normal=bump(k, h, 0.55, 0.05)), ind=srgb('#b05a34'))

    # tanah: tapak pembinaan (tanah merah) memudar kepada rumput di luar tapak
    mt, k = new('ground')
    pos = k.n('ShaderNodeNewGeometry').outputs['Position']
    x, y, z = k.sep(pos)
    n1 = k.noise(pos, 0.045, 3.0, 0.6)
    n2 = k.noise(pos, 0.6, 4.0, 0.7)
    n3 = k.noise(pos, 0.012, 1.0, 0.5)
    dirt = k.mix(n2, srgb('#b98457'), srgb('#8f5c3a'))
    dirt = k.mix(k.step(n1, 0.45, 0.65), dirt, srgb('#a8744c'))
    grass = k.mix(n2, srgb('#5d7a33'), srgb('#3b5a22'))
    grass = k.mix(k.step(n1, 0.35, 0.7), grass, srgb('#7f8c45'))
    grass = k.mix(k.step(n3, 0.4, 0.65), grass, srgb('#4a6b2a'))
    ax = k.math('SUBTRACT', k.math('ABSOLUTE', x), 72.0)
    ay = k.math('SUBTRACT', k.math('ABSOLUTE', k.math('ADD', y, 14.0)), 42.0)
    d = k.math('MAXIMUM', ax, ay)
    d = k.math('ADD', d, k.math('MULTIPLY', k.math('SUBTRACT', n1, 0.5), 42.0))
    f = k.step(d, -5.0, 9.0)
    col = k.mix(f, dirt, grass)
    finish(k, bsdf(k, col, 0.97, 0.06, normal=bump(k, k.noise(pos, 1.3, 2.0, 0.7), 0.55, 0.22)), ind=srgb('#97683f'))

    mt, k = new('lawn')
    pos = k.n('ShaderNodeNewGeometry').outputs['Position']
    x, y, z = k.sep(pos)
    n2 = k.noise(pos, 1.6, 3.0, 0.75)
    n4 = k.noise(pos, 9.0, 1.0, 0.7)
    stripe = k.step(k.math('SINE', k.math('MULTIPLY', x, 1.35)), -0.25, 0.25)
    g = k.mix(n2, srgb('#6e8c42'), srgb('#506f30'))
    g = k.mix(k.math('MULTIPLY', stripe, 0.22), g, srgb('#879f52'))
    finish(k, bsdf(k, g, 0.95, 0.08, normal=bump(k, n4, 0.6, 0.12)), ind=srgb('#5f8a32'))

    # daun: warna berbeza bagi setiap pokok + cahaya tembus
    for nm, a, b in (('leafA', '#5b8a2e', '#2f5a1c'), ('leafB', '#7a9a3a', '#48702a'), ('leafC', '#3f6b2b', '#234a1b'), ('palm', '#5f8f35', '#33622a')):
        mt, k = new(nm)
        rnd = k.n('ShaderNodeObjectInfo').outputs['Random']
        ob = k.n('ShaderNodeTexCoord').outputs['Object']
        nz = k.noise(ob, 1.1, 2.0)
        c = k.mix(k.step(nz, 0.3, 0.7), srgb(a), srgb(b))
        c = k.mix(k.math('MULTIPLY', rnd, 0.35), c, srgb('#8f9a3c'))
        d = k.n('ShaderNodeBsdfDiffuse', {'Color': c}).outputs[0]
        t = k.n('ShaderNodeBsdfTranslucent', {'Color': k.mix(0.5, c, srgb('#a9c24a'))}).outputs[0]
        finish(k, k.n('ShaderNodeMixShader', {0: 0.28, 1: d, 2: t}).outputs[0], ind=srgb(b))

    # bukit berhutan
    mt, k = new('hill')
    pos = k.n('ShaderNodeNewGeometry').outputs['Position']
    a = k.noise(pos, 0.012, 6.0, 0.7)
    b = k.noise(pos, 0.09, 4.0, 0.8)
    c = k.mix(a, srgb('#3e6130'), srgb('#24431f'))
    c = k.mix(k.step(b, 0.35, 0.7), c, srgb('#4d7038'))
    finish(k, bsdf(k, c, 1.0, 0.0, normal=bump(k, b, 1.0, 9.0)), ind=srgb('#34552a'))
    mt, k = new('karst')                                 # tebing batu kapur
    pos = k.n('ShaderNodeNewGeometry').outputs['Position']
    nrm = k.n('ShaderNodeNewGeometry').outputs['Normal']
    b = k.noise(pos, 0.07, 5.0, 0.75)
    nz_ = k.sep(nrm)[2]
    rock = k.mix(b, srgb('#cfc4b0'), srgb('#8d8576'))
    c = k.mix(k.step(k.math('ADD', nz_, k.math('MULTIPLY', b, 0.7)), 0.55, 0.95), rock, srgb('#35562a'))
    finish(k, bsdf(k, c, 1.0, 0.0, normal=bump(k, b, 1.0, 6.0)), ind=srgb('#7f806a'))

    # garis pelan bercahaya (kapur ukur)
    mt, k = new('chalk')
    st = k.value(1.0, 'CHALK_E')
    k.set(k.n('ShaderNodeOutputMaterial').inputs['Surface'],
          k.n('ShaderNodeEmission', {'Color': srgb('#fff1cf'), 'Strength': st}).outputs[0])

    # asap/wap lembut: lutsinar di tepi sfera
    for nm, c in (('smoke', '#f2ede6'), ('dust', '#c79a6e')):
        mt, k = new(nm)
        geo = k.n('ShaderNodeNewGeometry')
        dot = k.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        k.set(dot.inputs[0], geo.outputs['Normal'])
        k.set(dot.inputs[1], geo.outputs['Incoming'])
        fac = k.math('ABSOLUTE', dot.outputs['Value'])
        nz = k.noise(k.n('ShaderNodeTexCoord').outputs['Object'], 1.4, 3.0, 0.6)
        a = k.math('MULTIPLY', k.step(fac, 0.12, 0.95), k.step(nz, 0.25, 0.75))
        a = k.math('MULTIPLY', a, k.n('ShaderNodeObjectInfo').outputs['Alpha'])
        d = k.n('ShaderNodeBsdfDiffuse', {'Color': srgb(c)}).outputs[0]
        t = k.n('ShaderNodeBsdfTranslucent', {'Color': srgb(c)}).outputs[0]
        s = k.n('ShaderNodeMixShader', {0: 0.5, 1: d, 2: t}).outputs[0]
        finish(k, k.n('ShaderNodeMixShader', {0: a, 1: k.n('ShaderNodeBsdfTransparent').outputs[0], 2: s}).outputs[0], ind=None)


def world():
    """Langit: kecerunan ringkas untuk pencahayaan, kecerunan + awan bergerak untuk kamera."""
    w = bpy.data.worlds.new('langit')
    bpy.context.scene.world = w
    w.use_nodes = True
    k = NT(w.node_tree)
    d = k.n('ShaderNodeTexCoord').outputs['Generated']
    x, y, z = k.sep(d)
    zz = k.math('MAXIMUM', z, 0.0)
    hor, mid, zen = k.rgb((.8, .85, .9, 1), 'SKY_H'), k.rgb((.35, .55, .85, 1), 'SKY_M'), k.rgb((.1, .25, .6, 1), 'SKY_Z')
    base = k.mix(k.step(zz, 0.0, 0.22), hor, mid)
    base = k.mix(k.step(zz, 0.12, 0.85), base, zen)
    # sinar hangat di ufuk sekitar arah matahari terbenam
    sdx, sdy = k.value(0.0, 'GLOW_X'), k.value(1.0, 'GLOW_Y')
    ca = k.math('ADD', k.math('MULTIPLY', x, sdx), k.math('MULTIPLY', y, sdy))
    gl = k.math('MULTIPLY', k.step(ca, 0.1, 1.0), k.math('SUBTRACT', 1.0, k.step(zz, 0.0, 0.42)))
    base = k.mix(k.math('MULTIPLY', gl, k.value(0.0, 'GLOW_A')), base, k.rgb((1, .5, .2, 1), 'GLOW_C'))
    # awan
    den = k.math('ADD', zz, 0.09)
    t = k.value(0.0, 'CLOUD_T')
    cx = k.math('ADD', k.math('DIVIDE', x, den), t)
    cy = k.math('DIVIDE', y, den)
    v = k.comb(cx, cy, k.math('MULTIPLY', t, 0.35))
    n = k.noise(v, 0.62, 9.0, 0.56, 0.25)
    n2 = k.noise(k.comb(k.math('ADD', cx, 0.10), k.math('SUBTRACT', cy, 0.14), k.math('MULTIPLY', t, 0.35)), 0.62, 5.0, 0.56, 0.25)
    cov = k.value(0.5, 'CLOUD_C')
    dens = k.step(n, cov, k.math('ADD', cov, 0.17))
    lit = k.step(k.math('SUBTRACT', n, n2), -0.10, 0.10)
    ccol = k.mix(lit, k.rgb((.55, .6, .7, 1), 'CLOUD_D'), k.rgb((1, 1, 1, 1), 'CLOUD_L'))
    fade = k.step(zz, 0.015, 0.16)
    dens = k.math('MULTIPLY', k.math('MULTIPLY', dens, fade), k.value(0.9, 'CLOUD_A'))
    seen = k.mix(dens, base, ccol)
    bgL = k.n('ShaderNodeBackground', {'Color': base, 'Strength': k.value(1.0, 'SKY_L')}).outputs[0]
    bgC = k.n('ShaderNodeBackground', {'Color': seen, 'Strength': k.value(1.0, 'SKY_V')}).outputs[0]
    mx = k.n('ShaderNodeMixShader', {0: k.n('ShaderNodeLightPath').outputs['Is Camera Ray'], 1: bgL, 2: bgC}).outputs[0]
    k.set(k.n('ShaderNodeOutputWorld').inputs['Surface'], mx)
    w.cycles.sampling_method = 'NONE'                    # langit lembut: cukup melalui sinar BSDF
    return w
