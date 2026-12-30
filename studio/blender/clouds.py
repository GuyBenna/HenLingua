"""Three cloud portraits for the quiz, as real volumes: fair-weather cumulus, a lenticular over a ridge, cirrus. -> public/img/cloud1..3.jpg"""
from sets import *
import numpy as np
which = [a for a in sys.argv[1:] if a.isdigit()] or ['1', '2', '3']; D = '--draft' in sys.argv
def vol(name, dens, build):
    """build(nodes, links, position) returns the socket holding the raw density 0..1"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); v = N.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (1, 1, 1, 1); v.inputs['Anisotropy'].default_value = .35; g = N.new('ShaderNodeNewGeometry'); d = build(N, L, g.outputs['Position']); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = dens; L.new(d, k.inputs[0]); L.new(k.outputs[0], v.inputs['Density']); v.inputs['Emission Color'].default_value = (.62, .78, 1, 1); e = N.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = .10; L.new(k.outputs[0], e.inputs[0]); L.new(e.outputs[0], v.inputs['Emission Strength']); L.new(v.outputs[0], o.inputs['Volume']); return m
def M(N, L, op, a, b=None, c=None):
    m = N.new('ShaderNodeMath'); m.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: L.new(x, m.inputs[i])
    return m.outputs[0]
def noise_(N, L, pos, scale, detail=6, rough=.6, stretch=(1, 1, 1), dist=0):
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(pos, mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; L.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
def setup(sx, sy, sun_rot=(48, 0, 40)):
    s = reset(int(os.environ.get('SPP', 24 if D else 72)), 3, exposure=.38, look='AgX - Punchy'); s.cycles.volume_bounces = 3; s.cycles.max_bounces = 6; s.render.resolution_x, s.render.resolution_y = sx, sy; s.render.resolution_percentage = 35 if D else 100
    try: s.cycles.volume_biased = True; s.cycles.volume_step_rate = 1.0; s.cycles.volume_max_steps = 160
    except Exception as e: print(e)
    world_gradient([(0, (.2, .25, .28)), (.5, (.62, .76, .90)), (.57, (.34, .56, .84)), (.72, (.09, .25, .58)), (1, (.02, .10, .33))], 1.0); sun(sun_rot, 8.5, .01, (1, .95, .87)); return s, camera(35)
def save_(s, n): s.render.image_settings.quality = 93; s.render.filepath = os.path.join(os.environ.get('OUT', os.path.join(HERE, '..', 'public', 'img')), f'cloud{n}.jpg'); os.makedirs(os.path.dirname(s.render.filepath), exist_ok=True); bpy.ops.render.render(write_still=True); print('CLOUD', n, flush=True)
def puffy(blobs, seed):
    """union of soft spheres, flat base, cauliflower erosion"""
    def build(N, L, P):
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(P, sep.inputs[0]); best = None
        for x, y, z, r in blobs:
            q = N.new('ShaderNodeVectorMath'); q.operation = 'DISTANCE'; L.new(P, q.inputs[0]); q.inputs[1].default_value = (x, y, z); v = M(N, L, 'SUBTRACT', 1, M(N, L, 'DIVIDE', q.outputs['Value'], r)); best = v if best is None else M(N, L, 'SMOOTH_MAX', best, v, .18)
        n = noise_(N, L, P, 1.1 + seed * .01, 9, .62); n2 = noise_(N, L, P, 3.1, 6, .6); e = M(N, L, 'ADD', best, M(N, L, 'ADD', M(N, L, 'MULTIPLY', M(N, L, 'SUBTRACT', n, .5), 1.35), M(N, L, 'MULTIPLY', M(N, L, 'SUBTRACT', n2, .5), .42))); base = M(N, L, 'MULTIPLY', sep.outputs[2], 3.2); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .10; mr.inputs[2].default_value = .24; L.new(M(N, L, 'MINIMUM', e, base), mr.inputs[0]); return mr.outputs[0]
    return build
if '1' in which:
    s, c = setup(1080, 760); r = random.Random(8)
    for i, (x, y, k) in enumerate(((0, 0, 1.0), (-6.5, 9, .9), (7.5, 12, 1.0), (1, 24, 1.1), (-13, 26, 1.2), (14, 30, 1.2))):
        B = [(x + r.uniform(-1.7, 1.7) * k, y + r.uniform(-.8, .8) * k, (.65 + r.uniform(0, 1.0)) * k, r.uniform(.8, 1.35) * k) for _ in range(6)] + [(x, y, 1.5 * k, 1.35 * k)]; o = box('dom', (6.4 * k, 4.6 * k, 4.0 * k), (x, y, 1.95 * k)); o.data.materials.append(vol('cu', 9, puffy(B, i)))
    plane('gr', 400, 400, (0, 0, -5), mat('gr', (.10, .16, .05), 1, noise=0)); shot(c, (.6, -7.6, -2.5), (.1, 0, 1.0), 43); save_(s, 1)
if '2' in which:
    s, c = setup(1080, 1920, (76, 0, 70)); world_gradient([(0, (.03, .04, .07)), (.485, (.62, .30, .16)), (.515, (1.0, .50, .22)), (.55, (.66, .40, .42)), (.61, (.18, .27, .50)), (.72, (.04, .11, .30)), (1, (.01, .03, .12))], .9); L_ = [o for o in bpy.data.objects if o.type == 'LIGHT'][0].data; L_.color = (1, .60, .32); L_.energy = 11
    vm = vol('le', .85, lambda N, L, P: M(N, L, 'ADD', .55, M(N, L, 'MULTIPLY', noise_(N, L, P, .9, 4, .5, (.6, .6, 5)), .9)))
    def lenti(cx, cy, cz, R, th, seed, plates):
        """crisp stacked plates: each is a flattened, slightly wavy dome filled with cloud"""
        for k, (dz, q, t_) in enumerate(plates):
            o = ball('pl', 1, (cx + .18 * k * math.sin(seed + k), cy, cz + dz * th), vm, seg=96)
            for v in o.data.vertices:
                x, y, z = v.co; a = math.atan2(y, x); rr = math.hypot(x, y); w = 1 + .045 * math.sin(2 * a + seed + k * .6) + .03 * math.sin(5 * a + 1.7 * k) + .012 * math.sin(13 * a + k); v.co = (x * R * q * w, y * R * 1.15 * q * w, (z * (1 if z > 0 else .35) * t_ - .20 * rr * rr * (1 if z > 0 else 1)) * th)
    lenti(3, 46, 9.5, 15, 3.6, 1, ((0, 1, .34), (.52, .88, .30), (1.0, .72, .28), (1.42, .54, .25), (1.8, .34, .2))); lenti(-22, 70, 12.5, 11, 2.6, 2, ((0, 1, .36), (.55, .78, .32), (1.0, .5, .28)))
    rng = np.random.default_rng(4); xs = np.linspace(-26, 26, 420); ys = np.linspace(-9, 40, 300); X, Y = np.meshgrid(xs, ys); n = sum(np.sin(X * f * a + Y * f * b + p) / f for f, a, b, p in ((.5, .9, .5, 1), (.9, -.6, .9, 2), (1.7, .9, -.4, 3), (3.1, .4, 1, 4), (5.3, -.8, .6, 5), (9, .7, .7, 6), (16, -.6, .8, 0), (27, .8, .5, 2))); Z = -4.4 + 3.4 * np.exp(-((Y - 17) / 5.5) ** 2) * (1 + .25 * n) + .18 * n; I = np.arange(X.size).reshape(X.shape); m = mat('ridge', (.05, .055, .06), 1); nt = m.node_tree; g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -2.2; mr.inputs[2].default_value = -1.2; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.045, .06, .05, 1); r.color_ramp.elements[1].color = (.75, .79, .86, 1); nt.links.new(g.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); obj('ridge', np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4).tolist(), m, sharp=180); shot(c, (0, -10, -1.0), (.6, 10, 2.6), 21); save_(s, 2)
if '3' in which:
    s, c = setup(1080, 760, (55, 0, 20)); m = bpy.data.materials.new('ci'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); g = N.new('ShaderNodeNewGeometry'); rot = N.new('ShaderNodeMapping'); rot.inputs['Rotation'].default_value = (0, 0, .5); L.new(g.outputs['Position'], rot.inputs[0]); P = rot.outputs[0]; big = noise_(N, L, P, .055, 4, .55, (1, .45, 1), .6); fine = noise_(N, L, P, .34, 10, .68, (1, .10, 1), 1.6); f2 = noise_(N, L, P, 1.3, 6, .6, (1, .07, 1), .8); d = M(N, L, 'MULTIPLY', M(N, L, 'MULTIPLY', big, big), M(N, L, 'ADD', M(N, L, 'MULTIPLY', fine, .8), M(N, L, 'MULTIPLY', f2, .35))); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .12; mr.inputs[2].default_value = .34; mr.inputs[4].default_value = .92; L.new(d, mr.inputs[0]); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.95, .97, 1, 1); e.inputs[1].default_value = 1.05; t = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(mr.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); plane('ci', 260, 260, (0, 60, 26), m); shot(c, (0, 0, 0), (0, 30, 19), 38); save_(s, 3)
