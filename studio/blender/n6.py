"""n6 'clouds': mountain wave in section, the rotor under it, and Mount Fuji from real elevation data."""
from sets import *
import numpy as np
SHOTS = dict(wave=4.2, rotor=4.2, fuji=4.35, avoid=3.5); want = [a.split(':')[0] for a in sys.argv[1:] if not a.startswith('--')] or list(SHOTS)
def lens(name, loc, size, seed=0, par=None):
    """smooth stacked-plate lenticular cloud"""
    m = bpy.data.materials.get('lens')
    if not m:
        m = mat('lens', (.95, .96, .98), 1); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = 0; b.inputs['Emission Color'].default_value = (.75, .85, 1, 1); b.inputs['Emission Strength'].default_value = .16
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .45; r.inputs[2].default_value = 1; r.inputs[3].default_value = 1; r.inputs[4].default_value = 0; r.interpolation_type = 'SMOOTHSTEP'; nt.links.new(lw.outputs['Facing'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Alpha'])
    g = empty(name, loc, par)
    for k, (dz, q) in enumerate(((0, 1), (.20, .84), (.38, .62), (.52, .38))):
        o = ball('l', 1, (.05 * k, 0, dz * size[2] * 1.9), m, (size[0] * q, size[1] * q, size[2] * (.62 - .06 * k)), g, 64)
        for v in o.data.vertices:
            if v.co.z < 0: v.co.z *= .45
            a = math.atan2(v.co.y, v.co.x); w = 1 + .05 * math.sin(3 * a + seed + k) + .035 * math.sin(7 * a + 2 * k); v.co.x *= w; v.co.y *= w
    return g
def terrain(fn, nx, ny, sx, sy, m, name='ter'):
    xs = np.linspace(-sx, sx, nx); ys = np.linspace(-sy, sy, ny); Z = fn(xs, ys); V = np.stack([np.broadcast_to(xs, Z.shape), np.broadcast_to(ys[:, None], Z.shape), Z], -1).reshape(-1, 3); I = np.arange(nx * ny).reshape(ny, nx); Fc = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); return obj(name, V.tolist(), Fc.tolist(), m, sharp=180)
def rock(name, snow, zr):
    m = mat(name, rough=.95, bump=.55, bump_scale=9); nt = m.node_tree; N, L = nt.nodes, nt.links; g = N.new('ShaderNodeNewGeometry'); s_ = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s_.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 8; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = zr * .35; L.new(g.outputs['Position'], n.inputs[0]); L.new(n.outputs[0], a.inputs[0]); L.new(s_.outputs[2], a.inputs[2]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = zr * 1.2; L.new(a.outputs[0], mr.inputs[0]); r = N.new('ShaderNodeValToRGB'); E = r.color_ramp.elements
    for i, (p, q) in enumerate(((0, (.05, .085, .03)), (.3, (.09, .10, .05)), (.5, (.16, .13, .10)), (snow, (.2, .18, .17)), (snow + .05, (.85, .88, .93)))): e = E[i] if i < 2 else E.new(p); e.position = p; e.color = (*q, 1)
    L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], N['Principled BSDF'].inputs['Base Color']); return m
def sky(): world_gradient([(0, (.03, .04, .07)), (.485, (.62, .30, .16)), (.515, (1.0, .52, .24)), (.56, (.62, .42, .46)), (.64, (.16, .27, .50)), (.8, (.035, .10, .28)), (1, (.01, .03, .12))], .9); sun((74, 0, -62), 6.5, .012, (1, .66, .38)); sun((40, 0, 60), .9, .3, (.45, .62, 1))
def day(): # BOAC 911: a clear afternoon
    world_gradient([(0, (.10, .13, .16)), (.49, (.66, .76, .86)), (.53, (.42, .62, .86)), (.62, (.13, .33, .68)), (.8, (.03, .13, .42)), (1, (.01, .06, .25))], .95); sun((52, 0, -50), 5.2, .012, (1, .94, .84))
def wave_scene():
    s = reset(6, 3, exposure=-.05); sky(); c = camera(40); rng = np.random.default_rng(4)
    def fn(xs, ys):
        X, Y = np.meshgrid(xs, ys); h = 1.75 * np.exp(-(X / 1.55) ** 2) * (1 + .16 * np.sin(Y * 1.1) + .1 * np.sin(Y * 2.7 + 1)); n = sum(np.sin(X * f * a + Y * f * b + p) / f for f, a, b, p in ((2, .8, .6, 1), (3.3, -.5, .9, 2), (5.1, .9, -.4, 3), (8.3, .3, 1, 4), (13, -.8, .6, 5), (21, .7, .7, 6), (34, -.6, .8, 0))); return np.maximum(h * (1 + .28 * n) + .05 * n, -.05) + .02 * n
    terrain(fn, 360, 420, 16, 14, rock('rk', .80, 2.1)); H = lambda x, z0: z0 + (1.75 * math.exp(-(x / 1.55) ** 2) * math.exp(-(z0 - 0) * .16) if x < 0 else 1.75 * math.exp(-z0 * .16) * math.exp(-x * .085) * math.cos(x * 1.02))
    for i, (x, y, q) in enumerate(((6.2, .6, 1.45), (6.6, 9.5, 1.3), (13.2, 3, 1.1))): lens('ln', (x, y, 4.5 if x < 10 else 4.3), (1.75 * q, 2.5 * q, .44 * q), i)
    LN = [(1.75 + .62 * k, y) for y in (.2,) for k in range(5)]; sm = mat('st', (.35, .80, 1), .5, emit=2.6); th = mat('stt', (.6, .85, 1), .5, emit=.6, alpha=.28); DS = []
    for z0, y in LN:
        pts = [(x, y, H(x, z0)) for x in [-9 + 24 * i / 120 for i in range(121)]]; tube('l', pts, .014, th, res=2)
        for k in range(5): DS.append((z0, y, k * 4.8 + (z0 * 7.3 + y * 3.1) % 4.8, tube('d', [(0, 0, 0), (1, 0, 0)], .038, sm, res=2)))
    def flow(t):
        for z0, y, o0, o in DS:
            x = -9 + (o0 + t * 3.4) % 24; o.data.splines[0].points[0].co = (x, y, H(x, z0), 1); o.data.splines[0].points[1].co = (x + .55, y, H(x + .55, z0), 1)
    rm = mat('rot', (1, .07, .01), .5, emit=2.4); RT = []; RX, RZ = 6.15, 1.35
    for y in (-.9,):
        for k in range(3): RT.append((y, k, tube('r', [(0, 0, 0)] * 26, .045, rm, res=2), cyl('ah', .15, .3, (0, 0, 0), rm, r2=0.0, seg=16)))
    def rotor_(t, amt):
        for y, k, o, a in RT:
            o.hide_render = a.hide_render = amt < .02; R = (.36 + .30 * k) * amt; a0 = -t * (4.6 - k * .8) + k * 2.1 + y
            for i, p in enumerate(o.data.splines[0].points): q = a0 + i * .165; p.co = (RX + R * 1.45 * math.cos(q), y + .12 * k, RZ + R * math.sin(q), 1)
            q = a0 - .06; a.location = (RX + R * 1.45 * math.cos(q), y + .12 * k, RZ + R * math.sin(q)); a.rotation_mode = 'QUATERNION'; a.rotation_quaternion = Vector((math.sin(q) * 1.45, 0, -math.cos(q))).to_track_quat('Z', 'Y')
    cs, prop = cessna('cs'); cs.scale = (.17,) * 3
    path = [Vector(q) for q in ((15.4, -4.6, 1.7), (12.3, -4.6, 1.9), (10.3, -5.3, 2.2), (9.6, -7.0, 2.7), (10.6, -9.2, 3.2))]
    def wave(t, u): flow(t); rotor_(t, 0); cs.location = (0, 0, -50); shot(c, mix((11.5, -15.5, 1.9), (9.4, -12.6, 2.3), ease(u)), mix((4.4, 0, 2.3), (5.6, 0, 2.7), ease(u)), 35)
    def rotor(t, u): flow(t); rotor_(t, ease(t, .15, 1.1)); cs.location = (0, 0, -50); shot(c, mix((9.4, -12.4, 2.3), (9.2, -8.6, 1.25), ease(u, 0, .7)), mix((4.9, 0, 2.5), (5.9, 0, 1.45), ease(u, 0, .7)), 36, shake=.01 * ease(t, 1, 2), t=t)
    def avoid(t, u):
        flow(t); rotor_(t, 1); prop.rotation_euler.x = t * 50; q = u * .98 * (len(path) - 1); i = min(len(path) - 2, int(q)); g = q - i; P = lambda k: path[max(0, min(len(path) - 1, k))]; cr = lambda g: .5 * ((2 * P(i)) + (P(i + 1) - P(i - 1)) * g + (2 * P(i - 1) - 5 * P(i) + 4 * P(i + 1) - P(i + 2)) * g * g + (3 * P(i) - P(i - 1) - 3 * P(i + 1) + P(i + 2)) * g ** 3); p, d = cr(g), cr(min(1, g + .02)) - cr(g - .02 if g > .02 else 0); cs.location = p; hd = math.atan2(d.y, d.x); cs.rotation_euler = (math.radians(30 * math.sin(math.pi * min(1, u * 1.15))), 0, hd - math.pi); shot(c, mix((15.6, -10.6, 1.9), (14.2, -13.4, 2.6), ease(u)), mix((9.2, -2.6, 1.7), (8.6, -4.6, 2.2), ease(u)), 38)
    render_shots(__file__, {k: (SHOTS[k], f) for k, f in dict(wave=wave, rotor=rotor, avoid=avoid).items() if k in want})
def fuji_scene():
    s = reset(6, 3, exposure=.12, look='AgX - Punchy'); day(); c = camera(42); Z = 11; la, lo = 35.3606, 138.7274; cx, cy = merc(la, lo, Z); KM = 40075 * math.cos(math.radians(la)) / 2 ** Z; x0, y0 = int(cx) - 1, int(cy) - 1; D = dem(Z, x0, x0 + 2, y0, y0 + 2)
    def fn(xs, ys):
        px = ((cx - x0) * 256 + xs / KM * 256).clip(0, D.shape[1] - 2); py = ((cy - y0) * 256 - ys / KM * 256).clip(0, D.shape[0] - 2); X, Y = np.meshgrid(px, py); i, j = X.astype(int), Y.astype(int); u, v = X - i, Y - j; return ((D[j, i] * (1 - u) + D[j, i + 1] * u) * (1 - v) + (D[j + 1, i] * (1 - u) + D[j + 1, i + 1] * u) * v) / 1000 * 1.35
    terrain(fn, 440, 440, 15.5, 15.5, rock('fj', .62, 5.0)); plane('far', 400, 400, (0, 0, .2), mat('fr', (.30, .42, .52), 1)); jet, fans, _ = airliner('boac', jet_texture('boac', top=(238, 238, 236), belly=(150, 155, 165), stripe=(12, 24, 70)), tail=(.012, .03, .12), winglets=False, slim=True); J = empty('J'); jet.parent = J; jet.location = (-16, 0, 0); J.scale = (.095,) * 3
    wm = mat('wv', (1, .15, .03), .5, emit=1.5); LN = []; H = lambda x, z0: z0 + .85 * math.exp(-(z0 - 5) * .22) * (math.exp(-(x / 1.7) ** 2) if x < 0 else math.exp(-x * .05) * math.cos(x * 1.12))   # crest over the summit, then a lee wave
    tm = mat('wvt', (1, .45, .25), .5, emit=.7, alpha=.35)
    for y in (0,):
        for z0 in (4.75, 5.25, 5.8, 6.4, 7.05):
            tube('wt', [(q, y, H(q, z0)) for q in [-9 + 24 * i / 120 for i in range(121)]], .012, tm, res=2)
            for k in range(3): LN.append((y, z0, k * 8 + (y * 2.7 + z0 * 5.1) % 8, tube('w', [(0, 0, 0)] * 22, .034, wm, res=2)))
    for o in bpy.data.objects:
        if o.name.startswith('w') or o.parent: o.visible_shadow = False   # a shadow of the jet on the slope would make it look like a toy
    def fuji(t, u):
        for y, z0, o0, o in LN:
            x = -9 + (o0 + t * 4.2) % 24
            for i, p in enumerate(o.data.splines[0].points): q = x + i * .09; p.co = (q, y, H(q, z0), 1)
        x = 9.4 - 5.0 * u; k = ease(u, .35, .8); J.location = (x, -3.4, 5.15 + .32 * k * math.sin(t * 7)); J.rotation_euler = (math.radians(16 * k * math.sin(t * 5.3)), math.radians(9 * k * math.sin(t * 7 + 1)), 0); shot(c, mix((14.5, -15.0, 5.6), (12.0, -11.6, 5.3), ease(u)), mix((2.4, 0, 3.0), (3.6, 0, 3.7), ease(u)), 38, shake=.02 * k, t=t)
    render_shots(__file__, {'fuji': (SHOTS['fuji'], fuji)})
if {'wave', 'rotor', 'avoid'} & set(want): wave_scene()
if 'fuji' in want: fuji_scene()
