"""Night storm around a real aircraft: layered cloud cards that every flash relights, fractal bolts, and current that crawls over the skin. 1 unit = 1 m."""
from stage import *
from mathutils.bvhtree import BVHTree
from stage import _bounds
import random
VIOLET = (.62, .60, 1.0)
def glow(name, color=VIOLET, strength=30, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength; t = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = alpha; L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def set_glow(m, strength, alpha=None):
    N = m.node_tree.nodes; next(n for n in N if n.type == 'EMISSION').inputs[1].default_value = strength
    if alpha is not None: next(n for n in N if n.type == 'MIX_SHADER').inputs[0].default_value = alpha
def crooked(a, b, rng, rough=.16, depth=8):
    """midpoint displacement between two points"""
    P = [Vector(a), Vector(b)]
    for lv in range(depth):
        Q = [P[0]]
        for p, q in zip(P, P[1:]): L = (q - p).length; m = (p + q) / 2 + Vector([rng.gauss(0, 1) for _ in range(3)]) * L * rough * (.62 if lv < 2 else 1.0 if lv < 5 else .8 if lv < 8 else .62); Q += [m, q]
        P = Q
    return P
class Bolt:
    """one lightning channel with branches; grow(f) shows the first part of it, from a to b"""
    def __init__(s, a, b, seed=1, r=.25, branches=7, rough=.15, m=None, halo=None, spread=.45, twigs=True, depth=8, fork=(.10, .85)):
        rng = random.Random(seed); s.m = m or glow('bolt'); s.parts = []; main = crooked(a, b, rng, rough, depth); L = (Vector(b) - Vector(a)).length; d = (Vector(b) - Vector(a)).normalized(); s.tip = main; s._add(main, r, 0, 1)
        for i in range(branches):
            f = rng.uniform(*fork); p = main[int(f * (len(main) - 1))]; w = (d + Vector([rng.gauss(0, spread) for _ in range(3)])).normalized(); l = L * rng.uniform(.12, .42) * (1.15 - f); br = crooked(p, p + w * l, rng, rough * 1.1, depth - 1); s._add(br, r * .42, f, min(1, f + l / L))
            if twigs:
                for _ in range(2): g = rng.uniform(.2, .8); q = br[int(g * (len(br) - 1))]; w2 = (w + Vector([rng.gauss(0, .6) for _ in range(3)])).normalized(); s._add(crooked(q, q + w2 * l * .35, rng, rough * 1.1, depth - 2), r * .2, f + g * l / L, f + (g + .35) * l / L)
    def _add(s, P, r, f0, f1):
        c = bpy.data.curves.new('bolt', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 1; sp = c.splines.new('POLY'); sp.points.add(len(P) - 1)
        for i, p in enumerate(P): sp.points[i].co = (*p, 1); sp.points[i].radius = r * (1 - .75 * i / len(P)) if f0 or f1 < 1 else r * (1 - .35 * i / len(P))
        o = add(bpy.data.objects.new('bolt', c)); c.materials.append(s.m); o.visible_shadow = False; s.parts.append((o, f0, f1))
    def grow(s, f, on=True):
        for o, a, b in s.parts:
            q = clamp((f - a) / max(b - a, 1e-6)); o.hide_render = not on or q <= 0; o.data.bevel_factor_end = q
    def at(s, f): return s.tip[int(clamp(f) * (len(s.tip) - 1))]
class Skin:
    """crawls over the outside of an aircraft: walks along x at a given clock angle and drops to the surface"""
    def __init__(s, root, x0, x1, axis_z=0.0, only=None, reach=9):
        s.reach = reach; V, F = [], []; k = 0
        for o in root.children_recursive:
            if o.type != 'MESH' or (only and not only(o)): continue
            for v in o.data.vertices: V.append(v.co.copy())
            for p in o.data.polygons: F.append([k + i for i in p.vertices])
            k = len(V)
        s.t = BVHTree.FromPolygons(V, F); s.x0, s.x1, s.z = x0, x1, axis_z
    def drop(s, x, ang, lift=.05):
        d = Vector((0, math.cos(ang), math.sin(ang))); c = Vector((x, 0, s.z(x) if callable(s.z) else s.z)); h = s.t.ray_cast(c + d * 6, -d, 6)
        return None if h[0] is None or (h[0] - c).length > s.reach else h[0] + d * lift
    def path(s, rng, a0, wander=.5, n=170, x0=None, x1=None):
        P = []; a = a0; v = 0; x0 = s.x0 if x0 is None else x0; x1 = s.x1 if x1 is None else x1
        for i in range(n):
            v = v * .82 + rng.gauss(0, wander * .11); a += v; q = s.drop(x0 + (x1 - x0) * i / (n - 1) + rng.gauss(0, .04), a, .04 + .05 * rng.random())
            if q: P.append(q)
        return P
def wire(P, r, m, parent=None):
    c = bpy.data.curves.new('arc', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 1; sp = c.splines.new('POLY'); sp.points.add(len(P) - 1)
    for i, p in enumerate(P): sp.points[i].co = (*p, 1); sp.points[i].radius = 1
    o = add(bpy.data.objects.new('arc', c), parent); c.materials.append(m); o.visible_shadow = False; return o
def charge(root, color=(.45, .42, 1)):
    """gives every material of the aircraft a travelling band of light; returns set(front, width, strength) in metres along x"""
    D = []
    for m in mats_of([o for o in root.children_recursive if o.type == 'MESH']).values():
        nt = m.node_tree; N, L = nt.nodes, nt.links; b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        c = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Object'], sp.inputs[0]); s_ = N.new('ShaderNodeMath'); s_.operation = 'SUBTRACT'; L.new(sp.outputs[0], s_.inputs[0]); dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; L.new(s_.outputs[0], dv.inputs[0]); sq = N.new('ShaderNodeMath'); sq.operation = 'POWER'; sq.inputs[1].default_value = 2; L.new(dv.outputs[0], sq.inputs[0]); ng = N.new('ShaderNodeMath'); ng.operation = 'MULTIPLY'; ng.inputs[1].default_value = -1; L.new(sq.outputs[0], ng.inputs[0]); ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; L.new(ng.outputs[0], ex.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(ex.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*color, 1); D.append((s_, dv, mu))
    def put(front, width=2.0, strength=0.0):
        for a, d, k in D: a.inputs[1].default_value = front; d.inputs[1].default_value = width; k.inputs[1].default_value = strength
    put(0); return put
class Storm:
    """a room of cloud around the origin; flash(k) lights it, base is the dim light between flashes"""
    def __init__(s, exposure=.35, spp=6, base=(.10, .13, .20), look='AgX - Punchy', bounces=3, top=(.004, .006, .014), mid=(.016, .023, .044)):
        CLOUDS.clear(); s.scene = reset(spp, bounces, exposure=exposure, look=look); r = s.scene.render; r.resolution_x, r.resolution_y = RW, RH; s.scene.cycles.transparent_max_bounces = 32; world_gradient([(0, (.004, .006, .012)), (.46, mid), (.56, mid), (1, top)], 1.0); s.cam = camera(35); s.cam.data.clip_start = .05; s.cam.data.clip_end = 60000; s.track = {}; s.base = base; s.cards = []; s.key = sun((50, 0, 200), .5, .1, (.50, .62, 1)); s.rim = sun((62, 0, 20), .9, .1, (.70, .78, 1)); s.fl = sun((40, 0, 120), 0, .2, (.80, .82, 1)); s.world = s.scene.world
    def card(s, name, loc, width, tint=(.085, .110, .185), near=1.0, flip=False, haze=.0, alpha=1.0, own=1.0):
        c = cloud(name, loc, width, None, flip=flip, sky_col=tint, sun_col=(.72, .74, 1), k=(0, 0, 1), haze=haze, haze_col=(.014, .020, .040), alpha=alpha); s.cards.append((c, tint, near, own)); return c
    def wall(s, n=26, seed=3, r=(420, 2600), az=(0, 360), z=(-500, 520), kinds=('tcu1', 'tcu2', 'tcu3', 'cu1', 'cu3', 'wall2', 'wall3', 'cu5'), size=(.75, 1.35), center=(0, 0, 0)):
        rng = random.Random(seed)
        for i in range(n): a = math.radians(rng.uniform(*az)); d = r[0] + (r[1] - r[0]) * (i / max(1, n - 1)) ** 1.1; s.card(kinds[i % len(kinds)], (center[0] + d * math.sin(a), center[1] + d * math.cos(a), center[2] + rng.uniform(*z) * (.35 + d / r[1])), d * rng.uniform(*size), near=420 / d, flip=i % 2, haze=min(.55, d / r[1] * .42))
    def flash(s, k, back=.6, src=None, reach=900, sky=1.0):
        """k 0..1. src: where the light sits; cards near it glow most, those between it and the camera glow at the edges"""
        for (o, V, al, mx), tint, near, own in s.cards:
            w = o.location; g = k * own
            if src is not None: d = (w - Vector(src)).length; g = k * own / (1 + (d / reach) ** 2)
            V[0].inputs[0].default_value = [q * g * 1.9 for q in (.72, .74, 1)]; V[1].inputs[0].default_value = [q * g * back * 4.6 for q in (.66, .66, 1)]; V[2].inputs[0].default_value = [q * (.62 + g * 1.6) for q in tint]
        s.fl.data.energy = 9 * k; bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[1].default_value = 1 + 3.2 * k * sky
    def look(s, loc, target, lens=35, roll=0, focus=None, blur=0.0, shake=0, t=0):
        shot(s.cam, loc, target, lens, roll, shake=shake, t=t); s.cam.data.dof.use_dof = False; bpy.context.view_layer.update(); face(s.cam)
    def mark(s, key, p): v = world_to_camera_view(s.scene, s.cam, Vector(p)); s.track.setdefault(key, []).append([round(v.x, 4), round(1 - v.y, 4), round(v.z, 4)])
def strobe(t, t0, pattern=((0, 1.0), (.045, .35), (.09, .9), (.17, .25), (.21, .6), (.30, .12)), decay=.10):
    """brightness of a real flash: a few strokes through the same channel"""
    k = 0
    for a, p in pattern:
        if t >= t0 + a: k = max(k, p * math.exp(-(t - t0 - a) / decay))
    return k
