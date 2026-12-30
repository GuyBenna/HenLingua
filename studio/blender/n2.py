"""n2 'door': why a cabin door cannot be opened at altitude."""
from sets import *
SHOTS = dict(hook=4.45, pull=2.3, cars=5.05, plug=4.35, open=4.85, equal=3.3, gauge=5.0)
want = [a.split(':')[0] for a in sys.argv[1:] if not a.startswith('--')] or list(SHOTS)
def cabin_scene():
    s = reset(6, 3, exposure=.15); world_color((.6, .7, .85), .3); c = camera(30); cabin(-1.6, 8.0, door_gap=(-1, -.55, .55), rows=1.6); D = empty('D', (-1.72, 0, 0)); D.rotation_euler.z = math.radians(90)   # door inner face looks to +X
    fr = doorframe(D, size=2.3, gap=.01); d, hub = door(D); d.location = (0, .0, .0); wl = mat('end', (.7, .72, .75), .5); [box('bh', (.95, .05, 2.25), (-1.42, y, 1.12), wl, .01) for y in (1.12, -1.12)]; box('gal', (3.6, .06, 2.4), (0, -1.6, 1.2), wl); box('gal2', (1.1, .7, 2.2), (1.2, -1.2, 1.1), mat('galley', (.32, .35, .4), .4, .5), .02); ex = mat('exit', (.05, .9, .3), 1, emit=3); box('ex', (.03, .34, .11), (-1.62, 0, 2.06), ex, .01); text('EXIT', .1, (-1.60, 0, 2.06), mat('ext', (1, 1, 1), 1, emit=3), (90, 0, 90))
    area((0, 0, 2.2), (-1.2, 0, .6), 1.2, 34, (1, .96, .9)); area((.9, 2.6, 2.1), (-1.6, 0, 1.0), .8, 18, (.7, .82, 1)); area((-1.0, -1.2, 1.9), (-1.7, 0, 1.0), .4, 6, (1, .8, .6))
    P = clothes('p', (.62, .12, .05), (.04, .055, .09)); cam2 = lambda a, b, u: mix(a, b, ease(u))
    # figure faces -X (towards the door); right hand meets the handle at z≈1.07
    hx = -1.79 + 0
    def pose(k, reach):   # built facing +Y, then rotated
        j = standing(lean=.05 - .16 * k); hz = 1.07
        j['wrR'] = (-.10, .50 - .06 * k if reach else .1, hz + .02 if reach else .9); j['elR'] = (-.27, .2 - .1 * k if reach else 0, 1.08 if reach else 1.15); j['haR'] = (-.06, .575 - .06 * k if reach else .18, hz)
        j['wrL'] = (.12, .5 - .06 * k if reach else .1, hz + .01) if reach else j['wrL']; j['elL'] = (.29, .18 - .1 * k, 1.07) if reach else j['elL']; j['haL'] = (.07, .575 - .06 * k, hz) if reach else (.27, .17, .85)
        j['hip'] = (0, -.05 - .05 * k, .93 - .04 * k); j['anR'] = (-.14, -.2, .09); j['anL'] = (.15, .17, .09); j['knL'] = (.14, .16, .5); j['knR'] = (-.13, -.06, .5); return j
    F = [person(f'f{i}', pose(i / 3, True), P) for i in range(4)]
    for f in F: f.location = (-1.04, 0, 0); f.rotation_euler.z = math.radians(90)
    def show(k):
        for i, f in enumerate(F):
            for ch in f.children: ch.hide_render = i != k
    def hook(t, u):
        show(0); shot(c, cam2((.55, 1.75, 1.62), (-.62, .95, 1.42), u), cam2((-1.5, 0, 1.1), (-1.72, .04, 1.1), u), mix(26, 30, ease(u)), shake=.003, t=t)
    def pull(t, u):
        w = .5 - .5 * math.cos(t * 9); show(round(3 * w)); hub.rotation_euler = (0, 0, 0); j = .004 * math.sin(t * 60) * w; shot(c, (.2 + j, -1.05, 1.5 + j), (-1.42, .06, 1.08), 27, shake=.006, t=t * 2)
    render_shots(__file__, {k: (SHOTS[k], f) for k, f in dict(hook=hook, pull=pull).items() if k in want})

def car(col, parent=None):
    r = empty('car', parent=parent); p = mat('paint', col, .25, .2, coat=1); g = mat('cg', (.02, .03, .04), .05, coat=1); k = mat('ck', (.02, .02, .022), .8); a = mat('ca', (.6, .62, .65), .3, 1); hl = mat('hl', (1, .95, .85), .3, emit=1.5)
    B = [(-2.1, .7, .3, .5), (-2.02, .8, .34, .55), (-1.3, .86, .36, .58), (.0, .88, .37, .6), (1.4, .87, .37, .62), (2.0, .8, .34, .62), (2.08, .7, .28, .62)]; loft('b', [ring(x, w, h, z, 40, 5) for x, w, h, z in smooth_table(B, [-2.1 + 4.18 * i / 40 for i in range(41)])], p, parent=r)
    C = [(-1.15, .74, .02, .95), (-.55, .7, .26, 1.0), (.1, .68, .33, 1.02), (.9, .69, .31, 1.02), (1.7, .72, .04, .96)]; loft('c', [ring(x, w, h, z, 40, 4) for x, w, h, z in smooth_table(C, [-1.15 + 2.85 * i / 36 for i in range(37)])], g, parent=r); box('rf', (1.25, 1.2, .05), (.42, 0, 1.325), p, .022, r)
    for x in (-1.3, 1.25):
        for y in (-.8, .8): cyl('t', .33, .22, (x, y, .33), k, (90, 0, 0), r, bevel=.05); cyl('w', .2, .235, (x, y, .33), a, (90, 0, 0), r, bevel=.01)
    for y in (-.6, .6): box('hl', (.06, .32, .1), (-2.07, y, .62), hl, .02, r); box('tl', (.05, .3, .1), (2.06, y, .68), mat('tl', (.8, .02, .02), .3, emit=1), .02, r)
    return r
def studio_scene():
    s = reset(6, 3, exposure=.1); world_gradient([(0, (.02, .03, .05)), (.5, (.05, .09, .16)), (1, (.02, .04, .08))], 1); c = camera(40); G = plane('g', 60, 60, (0, 0, 0), mat('g', (.035, .05, .08), .35)); area((-4, -5, 8), (0, 0, 2), 3, 700, (1, .93, .85)); area((6, -2, 5), (0, 0, 2), 3, 420, (.35, .6, 1)); area((0, 6, 6), (0, 0, 2), 3, 500, (.6, .75, 1))
    # six cars stacked on a door lying flat on a ring support
    S = empty('S'); d, hub = door(S, .06); d.rotation_euler = (math.radians(90), 0, math.radians(90)); d.location = (-.92 * 1, 0, .72); st = mat('st', (.25, .27, .3), .4, .7)
    for x in (-.75, .75):
        for y in (-.32, .32): cyl('leg', .05, .56, (x, y, .28), st, parent=S)
    cols = [(.65, .02, .02), (.85, .86, .88), (.02, .1, .45), (.9, .45, .02), (.03, .03, .035), (.02, .35, .16)]; cars = [car(q, S) for q in cols]
    def cars_(t, u):
        vis('S'); T0 = .35; 
        for i, k in enumerate(cars):
            q = t - T0 - i * .42; z = .70 + i * 1.17; f = clamp(q / .32); y = z + (1 - f * f) * 7 if q < .32 else z + .05 * math.exp(-(q - .32) * 9) * abs(math.sin((q - .32) * 26)); k.location = (.0, 0, y if q > 0 else 60); k.rotation_euler = (0, math.radians(1.2 * math.sin(i * 2.3)), math.radians(6 * math.sin(i * 4.1)))
        top = clamp((t - T0) / (6 * .42)); w = .05 * math.exp(-((t - T0 - .32) % .42) * 11) if T0 + .32 < t < T0 + 6 * .42 + .3 else 0
        shot(c, mix((-5.2, -7.6, 1.9), (-6.6, -10.8, 4.4), ease(top)), mix((0, 0, 1.0), (0, 0, 3.9), ease(top)), 36, shake=w)
    # cross-section: looking down on the door in its frame. inside of the cabin = bottom of the picture
    X = empty('X', (30, 0, 0)); wm = mat('xw', (.62, .65, .7), .4, .3); cut_ = mat('xc', (.95, .45, .05), .5, emit=.35); dm = mat('xd', (.83, .85, .88), .35, coat=.3); hd = mat('xh', (.7, .03, .02), .3, coat=.6); arr = mat('arr', (.9, .12, .01), .3, emit=.55); arr2 = mat('arr2', (.05, .3, .9), .3, emit=.6)
    def slab(name, P, z0, z1, m, par): return loft(name, [[(x, y, z) for x, y in P] for z in (z0, z1)], m, True, par, sharp=30)
    for sg in (-1, 1):   # frame: the opening narrows towards the outside (+Y)
        P = [(sg * .98, 0), (sg * 3, 0), (sg * 3, .42), (sg * .72, .42)]; slab('fr', P, 0, .9, wm, X); slab('frc', P, .9, .915, cut_, X)
    DR = empty('DR', (0, 0, 0), X); P = [(-1.0, -.06), (1.0, -.06), (.74, .36), (-.74, .36)]; slab('dr', P, 0, .9, dm, DR); slab('drc', P, .9, .915, mat('drcut', (.95, .96, .98), .5, emit=.25), DR); tube('h', [(0, -.06, .5), (0, -.24, .5), (.42, -.24, .5)], .045, hd, DR)
    def arrow(m, par, L=.55, r=.045): e = empty('ar', parent=par); cyl('sh', r, L, (0, -L / 2 - .2, 0), m, (90, 0, 0), e, seg=20); cyl('hd', r * 2.6, .22, (0, -.1, 0), m, (-90, 0, 0), e, seg=28, r2=0.0); return e
    IN = [arrow(arr, X) for _ in range(9)]; OUT = [arrow(arr2, X, .4, .03) for _ in range(5)]
    def section(gap, pin, pout, t, swing=0):
        DR.location = (0, -gap, 0); DR.rotation_euler = (0, 0, 0)
        for i, a in enumerate(IN):
            k = pin * (1 + .08 * math.sin(t * 7 + i)); a.location = (-.88 + 1.76 * i / 8, -.34 - gap - .12 * ((t * 1.6 + i * .13) % 1), .45); a.scale = (max(.001, k),) * 3
        for i, a in enumerate(OUT):
            a.location = (-.6 + 1.2 * i / 4, .66 + .1 * ((t * 1.6 + i * .2) % 1), .45); a.rotation_euler.z = math.pi; a.scale = (max(.001, pout),) * 3
    def plug(t, u):
        vis('X'); q = ease(t, .3, 1.5); section(1.05 * (1 - q), .25 + 1.0 * ease(t, 1.6, 4.6), .32, t); sh = .008 * ease(t, 2.4, 4.6)
        shot(c, mix((30 - .5, -3.4, 5.6), (30 + .1, -1.6, 6.1), ease(u)), (30, -.12, .4), 42, shake=sh, t=t * 3)
    def equal(t, u):
        vis('X'); q = ease(t, .1, 1.5); section(1.25 * ease(t, 1.7, 2.9), mix(1.25, .42, q), .42, t); shot(c, mix((30 + .1, -1.6, 6.1), (30 - .3, -2.6, 6.2), ease(u)), (30, -.35, .4), 42)
    # differential pressure gauge
    Q = empty('Q', (60, 0, 0)); blk = mat('qb', (.02, .022, .025), .5, bump=.04, bump_scale=200); wh = mat('qw', (.92, .93, .94), .5, emit=.5); grn = mat('qg', (.08, .9, .3), .5, emit=1.4); rd = mat('qr', (.95, .06, .03), .5, emit=.8); box('pl', (3, .1, 4), (0, .1, 0), mat('qp', (.15, .165, .18), .5, .2, bump=.03, bump_scale=30), .02, Q); lathe('bz', [(-.12, .72), (-.14, .76), (-.1, .84), (.05, .86)], mat('qz', (.05, .05, .055), .3, .8), 80, parent=Q).rotation_euler.z = math.radians(90); cyl('fc', .73, .02, (0, .02, 0), blk, (90, 0, 0), Q, seg=80); F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    ang = lambda v: math.radians(-140 + v / 10 * 280)
    for v in range(0, 11):
        a = ang(v); tube('tk', [(.6 * math.sin(a), -.0, .6 * math.cos(a)), ((.5 if v % 2 == 0 else .54) * math.sin(a), -.0, (.5 if v % 2 == 0 else .54) * math.cos(a))], .012 if v % 2 == 0 else .007, grn if v == 0 else rd if v > 8 else wh, Q)
        if v % 2 == 0: text(str(v), .13, (.38 * math.sin(a), 0, .38 * math.cos(a)), grn if v == 0 else wh, parent=Q, font=F)
    text('CABIN DIFF PRESS', .066, (0, 0, .15), wh, parent=Q, font=F); text('PSI', .075, (0, 0, -.24), wh, parent=Q, font=F); N = empty('N', (0, -.03, 0), Q); loft('nd', [[(-.022, y, -.12), (.022, y, -.12), (.006, y, .54), (-.006, y, .54)] for y in (0, .012)], mat('nd', (1, .55, .05), .4, emit=1.2), True, N); cyl('cp', .06, .04, (0, -.005, 0), blk, (90, 0, 0), N, bevel=.008)
    for sx in (-1.15, 1.15):
        for sz in (-1.2, 1.2): cyl('sc', .06, .03, (sx, .04, sz), st, (90, 0, 0), Q, bevel=.01)
    area((59, -2, 1.8), (60, 0, 0), .8, 60, (1, .9, .8)); area((61.6, -1.5, -.8), (60, 0, 0), .8, 24, (.4, .6, 1)); lg = bpy.data.lights.new('lg', 'POINT'); lg.color = (.1, 1, .35); lo = add(bpy.data.objects.new('lg', lg)); lo.location = (60, -.6, 0)
    def gauge(t, u):
        vis('Q'); v = 8.2 * (1 - ease(t, .2, 2.3)); N.rotation_euler.y = ang(v + .05 * math.sin(t * 20) * (v > .1)); lg.energy = 9 * ease(t, 2.3, 2.6); shot(c, mix((60.55, -3.1, -.5), (60, -2.45, .0), ease(u)), (60, 0, .02), 44, roll=mix(-.08, 0, ease(u)))
    def vis(k):
        for n, r in (('S', S), ('X', X), ('Q', Q)):
            for ch in r.children_recursive: ch.hide_render = n != k
        G.hide_render = k != 'S'
        if k != 'Q': lg.energy = 0
    render_shots(__file__, {k: (SHOTS[k], f) for k, f in dict(cars=cars_, plug=plug, equal=equal, gauge=gauge).items() if k in want})

def outside():
    s = reset(6, 3, exposure=-.1); HAZE = (.62, .66, .7); world_gradient([(0, (.2, .22, .2)), (.49, HAZE), (.6, (.36, .5, .72)), (1, (.08, .2, .48))], .95); sun((52, 0, 200), 4.6, .012, (1, .9, .76)); c = camera(36); ALT = 210
    gm = bpy.data.materials.new('field'); gm.use_nodes = True; nt = gm.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .95; tc = N.new('ShaderNodeNewGeometry'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = .0042; L.new(tc.outputs['Position'], v.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; sep = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sep.inputs[0]); L.new(sep.outputs[0], r.inputs[0])
    for i, (p, q) in enumerate(((0, (.09, .13, .04)), (.22, (.16, .17, .07)), (.42, (.06, .1, .035)), (.6, (.22, .19, .1)), (.8, (.1, .15, .05)))):
        e = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(p); e.position = p; e.color = (*q, 1)
    cd = N.new('ShaderNodeCameraData'); d = N.new('ShaderNodeMapRange'); d.inputs[1].default_value = 400; d.inputs[2].default_value = 9000; L.new(cd.outputs['View Distance'], d.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*HAZE, 1); mx = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], b.inputs['Base Color']); L.new(d.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); plane('gnd', 40000, 40000, (0, 0, -ALT), gm)
    asp = mat('asp', (.055, .057, .06), .85); wh = mat('rw', (.8, .8, .8), .7); R = empty('R', (0, 0, -ALT + .3)); plane('rwy', 2800, 55, (0, 0, 0), asp, parent=R); plane('twy', 2600, 22, (0, 150, 0), asp, parent=R)
    for i in range(46): plane('cl', 30, 1.2, (-1350 + i * 60, 0, .3), wh, parent=R)
    for y in (-21, -15, -9, 9, 15, 21): plane('th', 45, 2.6, (1370, y, .3), wh, parent=R)
    rnd = random.Random(2); bm_ = mat('bld', (.4, .4, .41), .8); tr = mat('tree', (.03, .06, .02), 1)
    for i in range(60): box('bd', (rnd.uniform(20, 60), rnd.uniform(15, 50), rnd.uniform(6, 22)), (rnd.uniform(-1600, 2200), rnd.choice((-1, 1)) * rnd.uniform(230, 900), -ALT + 6), bm_)
    tx = jet_texture('asia', top=(232, 236, 240), belly=(168, 178, 190), stripe=(14, 96, 104)); jet, fans, fus = airliner('asia', tx, tail=(.01, .2, .22), gear=True); jet.rotation_euler = (0, math.radians(3), 0)
    # opening just behind the left wing, with the door hanging forward on its hinge
    x0, zc = 21.6, .15; fus.modifiers.new('s', 'SOLIDIFY').thickness = .06; blk = mat('hole', (.01, .012, .015), .9); boolean(fus, box('cut', (.95, 1.6, 1.55), (x0, -1.9, zc), None, .12, jet)); box('in', (2.6, .05, 2.2), (x0, -.6, zc), mat('inl', (.5, .45, .36), .8, emit=.7), 0, jet); w, h, z = smooth_table(FUS, [x0])[0][1:]
    H = empty('H', (x0 - .5, -w - .02, zc), jet); dd = mat('dd', (.88, .9, .92), .35, coat=.5); vs = [[(x, .0 - (1 - math.sqrt(max(0, 1 - (zz / h) ** 2))) * -w - .0 + dy, zz) for x in (0, .92)][::1] for dy in (0,) for zz in (-.72 + 1.44 * i / 10 for i in range(11))]; q = obj('dr', [v for r_ in vs for v in r_], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(10)], dd, True, H); so = q.modifiers.new('s', 'SOLIDIFY'); so.thickness = .09
    for k in range(3): box('sk', (.5, .03, .22), (x0 + .1 + k * .1, -1.95 - .1 * k, zc - .85 - .1 * k), mat('slide', (.7, .7, .68), .7), .01, jet, (10 * k, 14 * k, 8 * k))
    def open_(t, u):
        for f in fans: f.rotation_euler.x = t * 30
        for o in bpy.data.objects:
            if o.name.startswith('sk'): o.hide_render = t < 1.05   # the torn slide shows only once the door is open
        a = out(t, .9, 1.35); H.rotation_euler.z = math.radians(-168 * a + (4 * math.sin(t * 23) if a > .9 else 0)); jet.location = (0, .3 * math.sin(t * 1.1), .3 * math.sin(t * .9)); R.location = (-700 + 75 * t * 1.0, 40, -ALT + .3); near = ease(t, .3, 2.6)
        shot(c, mix((44, -30, 10), (30.5, -9.2, 3.3), near), mix((14, 0, -1), (20.6, -1.8, -.1), near), mix(36, 40, near), roll=.05, shake=.05 * mix(1, .5, near), t=t)
    render_shots(__file__, {'open': (SHOTS['open'], open_)})
if {'hook', 'pull'} & set(want): cabin_scene()
if {'cars', 'plug', 'equal', 'gauge'} & set(want): studio_scene()
if 'open' in want: outside()
