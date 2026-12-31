"""p2 'lift': one long climb over Israel, from a Cessna to the highest a jet has ever been. True scale, true heights."""
from stage import *
import random
D = seconds('p2-lift'); FT = .3048 / 1000; LAT, LON = 32.02, 34.62
def fluid(name, color, ior, rough=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = ior; b.inputs['Roughness'].default_value = rough; return m
def tumbler():
    """a glass of water, one unit tall as a small aircraft so the lens treats it kindly; bubbles are built once and moved"""
    r = empty('tumbler'); g = fluid('glass', (.98, 1, 1), 1.46); w = fluid('water', (.90, .97, 1), 1.33); b = fluid('bub', (1, 1, 1), .76); H = 13.0   # air inside water bends light the other way
    lathe('gl', [(0, 4.0), (0, 4.35), (.35, 4.6), (H, 5.5), (H + .12, 5.38), (H, 5.25), (1.1, 4.35), (.95, 4.1), (.95, 0)], g, 96, 'Z', r); n = 72
    prof = [(1.0, .01), (1.0, 4.2), (9.6, 5.02)]; wa = lathe('wa', prof + [(9.6, 5.0 * (1 - i / 26) + .01) for i in range(1, 27)], w, 96, 'Z', r); wa.data.shade_smooth(); wv = [(v.index, v.co.copy()) for v in wa.data.vertices if v.co.z > 9.5]
    R = random.Random(3); B = []
    for i in range(150):
        a = R.uniform(0, 6.283); q = 4.3 * math.sqrt(R.random()); s = R.choice((.10, .14, .18, .24, .32, .42)) * R.uniform(.8, 1.2); o = ball('b', s, (0, 0, 0), b, seg=16, parent=r); B.append((o, q, a, R.random(), R.uniform(.7, 1.25), s))
    sp = [(ball('d', R.uniform(.08, .2), (0, 0, 0), w, seg=12, parent=r), R.uniform(0, 6.283), 3.2 * math.sqrt(R.random()), R.random(), R.uniform(1.6, 4.4)) for _ in range(26)]
    def boil(t, k):
        """k 0..1: how hard it boils"""
        for i, (o, q, a, p0, v, s) in enumerate(B):
            on = i / len(B) < k; o.hide_render = not on
            f = (p0 + t * v * .62) % 1; z = 1.4 + 8.0 * f; rr = min(q, 4.25) * (1 + .10 * math.sin(7 * f + a)); g_ = (.45 + .75 * f); o.location = (rr * math.cos(a + .35 * math.sin(5 * f + i)), rr * math.sin(a + .35 * math.sin(5 * f + i)), z); o.scale = (g_ * 1.12, g_ * 1.12, g_ * .9)
        for i, v in wv: rr = math.hypot(v.x, v.y); wa.data.vertices[i].co.z = v.z + k * .34 * (math.sin(v.x * 1.9 + t * 11) * math.cos(v.y * 2.3 - t * 9) + .6 * math.sin(v.x * 3.7 - v.y * 3.1 + t * 17)) * (.4 + .6 * min(1, (5.2 - rr) / 2))
        wa.data.update()
        for o, a, q, p0, h in sp: f = (p0 + t * 1.5) % 1; o.hide_render = k < .5; o.location = (q * math.cos(a) * (1 + .25 * f), q * math.sin(a) * (1 + .25 * f), 9.6 + h * 4 * f * (1 - f) * 1.0)
    r.scale = (.001,) * 3; return r, boil
def deep(st): c = st.scene.cycles; c.max_bounces = int(os.environ.get('MB', 8)); c.transmission_bounces = c.max_bounces; c.transparent_max_bounces = 16; c.samples = int(os.environ.get('SPP', 5)); c.caustics_refractive = False; c.caustics_reflective = False
def sky_stage(patch='center', sun=(30, 262), **k): return Stage(LAT, LON, patch, sun=sun, **{**dict(exag=1.35, veil=.8, exposure=.48), **k})
def hook():
    st = sky_stage(sun=(24, 300)); deep(st); H = 63000 * FT; g, boil = tumbler(); st.light(g, 1.5, 5, (30, 330), (30, 100)); g.location = (0, 0, H)
    def fr(t, u): boil(t + 3, 1); z = out(u); a = math.radians(247 + 13 * u); d = .036 + .013 * z; q = Vector((0, 0, H + .0068)); st.look(q + Vector((math.sin(a) * d, math.cos(a) * d, .0045 + .004 * z)), q + Vector((0, 0, .0006 + .0012 * z)), 34, roll=.04); st.mark('glass', q)
    return st, fr
def cessna():
    st = sky_stage('center', sun=(27, 270), exposure=.5); b = craft('c172'); st.light(b, .7, 2.2, (25, 330), (10, 60)); H = 14000 * FT; r = random.Random(5)
    for i in range(22): a = r.uniform(20, 150); d = r.uniform(7, 40); cloud(f'cu{i % 5 + 1}', (d * math.sin(math.radians(a)), d * math.cos(math.radians(a)), 1.6 + r.uniform(-.1, .2)), r.uniform(1.8, 4), st.ground, flip=i % 2, haze=min(.72, d * .02), k=(1.4, .3, .55))
    def fr(t, u): e = out(u, 0, .5); fly(b, (0, 0, H), 20, 5, 3 * math.sin(t)); b['prop'].rotation_euler.x = t * 11; st.ground.location = (-.02 * t, -.055 * t, 0); a = math.radians(262 - 12 * u); d = .0185; st.look(Vector((math.sin(a) * d, math.cos(a) * d, H - .010 + .0145 * e)), (0, 0, H - .0006), 33, focus=.018, blur=2); st.mark('c172', b.location)
    return st, fr
def jet():
    st = sky_stage('center', sun=(27, 268), exposure=.45); b = craft('b737'); st.light(b, .8, 2, (30, 330), (10, 60)); H = 41000 * FT; r = random.Random(8)
    for y in (-4.85, 4.85): contrail(b, (-3, y, -4.6), 900, .5, 7, .8)
    for i in range(24): a = r.uniform(10, 170); d = r.uniform(14, 110); cloud(f'cu{i % 5 + 1}', (d * math.sin(math.radians(a)), d * math.cos(math.radians(a)), 2.2), r.uniform(4, 10), st.ground, flip=i % 2, haze=min(.75, d * .008 + .1), k=(1.35, .3, .55))
    cut = D[2] * .40
    def fr(t, u):
        fly(b, (0, 0, H), 20, 2, -2); st.ground.location = (-.08 * t, -.23 * t, 0)
        if t < cut: v = t / cut; e = out(v, 0, .6); a = math.radians(288 - 10 * v); d = .062; st.look(Vector((math.sin(a) * d, math.cos(a) * d, H - .030 + .040 * e)), (0, 0, H - .002), 34)
        else:   # the windows, while the seconds run
            v = (t - cut) / (D[2] - cut); h = math.radians(20); fw = Vector((math.sin(h), math.cos(h), 0)); lf = Vector((-fw.y, fw.x, 0)); q = Vector((0, 0, H - .0024)) + fw * mix(.0125, .0088, v); st.look(q + lf * .0155 + fw * .0062 + Vector((0, 0, .0016)), q, 30)
        st.mark('b737', b.location)
    return st, fr
def line():
    """the glass meets the Armstrong line and starts to boil"""
    st = sky_stage(sun=(24, 300)); deep(st); H = 63000 * FT; g, boil = tumbler(); st.light(g, 1.5, 5, (30, 330), (30, 100))
    lm = mat('aline', (1, .25, .02), .5, emit=3.2, emit_color=(1, .22, .02), alpha=.9); R_ = [tube('al', [(rad * math.sin(math.radians(a)), rad * math.cos(math.radians(a)), H) for a in range(0, 361, 4)], w, lm, res=2) for rad, w in ((.021, .00010),)]
    for o in R_: o.visible_shadow = False
    def fr(t, u):
        k = ease(t, .55, 1.5); g.location = (0, 0, H - .0125 + .0125 * out(t, 0, 1.4) - .005 * ease(t, 1.4, D[3])); boil(t, .04 + .96 * k); a = math.radians(214 + 26 * u); d = .054 - .012 * ease(u); q = Vector((0, 0, H + .003)); st.look(q + Vector((math.sin(a) * d, math.cos(a) * d, .0085)), q, 34); st.mark('glass', g.location + Vector((0, 0, .006))); st.mark('line', Vector((.021 * math.sin(a + 1.2), .021 * math.cos(a + 1.2), H)))
    return st, fr
def bird():
    st = sky_stage('center', sun=(27, 300), exag=1.5); b = craft('sr71'); st.light(b, 5, 6, (30, 250), (25, 120)); H = 85069 * FT
    def fr(t, u): e = out(u, 0, .55); fly(b, (0, 0, H), 16, 3, 7 - 12 * u); st.ground.location = (-.3 * t, -.95 * t, 0); a = math.radians(300 - 74 * ease(u)); d = .058; st.look(Vector((math.sin(a) * d, math.cos(a) * d, H - .034 + .046 * e)), (0, 0, H - .001), 32); st.mark('sr71', b.location)
    return st, fr
def record():
    st = Stage(31.2, 34.0, None, sun=(26, 285), exag=1.7, veil=.8, exposure=.45); b = craft('mig25'); st.light(b, 1.4, 4, (30, 250), (20, 120)); H = 123523 * FT; J = [jet_flame(.6, 9, b, (-10.6, y, .0)) for y in (-.75, .75)]
    def fr(t, u):
        p = mix(46, 6, ease(u, 0, .95)); z = H - .9 + .9 * out(u, 0, .95); fly(b, (0, 0, z), 40, p, 4 * math.sin(t * .8)); a = math.radians(306 - 50 * ease(u)); d = .046 + .012 * u; c_ = Vector((0, 0, z)); st.look(c_ + Vector((math.sin(a) * d, math.cos(a) * d, .006 + .010 * u)), c_ + Vector((0, 0, .0015)), 31, roll=.06 - .06 * u); st.mark('mig25', b.location)
        for j in J: j.scale.x = max(.02, 1 - 1.15 * u); j.hide_render = u > .85
    return st, fr
def down():
    st = sky_stage('center', sun=(20, 270), exposure=.55, sun_col=(1, .86, .68)); b = craft('c172'); st.light(b, .7, 2.2, (25, 330), (10, 60)); H = 10000 * FT; r = random.Random(15); T = .95
    for i in range(24): a = r.uniform(10, 160); d = r.uniform(5, 34); cloud(f'cu{i % 5 + 1}', (d * math.sin(math.radians(a)), d * math.cos(math.radians(a)), 1.7 + r.uniform(-.1, .2)), r.uniform(1.8, 3.8), st.ground, flip=i % 2, haze=min(.72, d * .02), sun_col=(1, .80, .58), k=(1.4, .6, .5), haze_col=(.66, .66, .76))
    for i in range(7): cloud(f'cu{i % 5 + 1}', (r.uniform(-1.4, 1.4) - 1.2, r.uniform(-1.0, 1.0), 8 + i * 3.2), r.uniform(1.0, 1.8), None, alpha=.8)
    def fr(t, u):
        q = clamp(t / T); e = 1 - (1 - q) ** 3.2; fly(b, (0, 0, H), 200, 2, 2 * math.sin(t)); b['prop'].rotation_euler.x = t * 11; st.ground.location = (.02 * t, .055 * t, 0); a = math.radians(248 + 16 * u); d = .020; near = Vector((math.sin(a) * d, math.cos(a) * d, H + .005)); far = Vector((-1.6, -.5, 34)); st.look(mix(far, near, e), mix(Vector((2, 1.5, 0)), Vector((0, 0, H - .0005)), min(1, e * 1.02)), mix(24, 33, e)); st.mark('c172', b.location)
    return st, fr
run(__file__, dict(hook=(D[0], hook), cessna=(D[1], cessna), jet=(D[2], jet), line=(D[3], line), bird=(D[4], bird), record=(D[5], record), down=(D[6], down)))
