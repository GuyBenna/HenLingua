"""n3 'blade': the fan blade-off test."""
from sets import *
SHOTS = dict(hook=3.05, charge=4.0, release=3.7, ring=4.6, stand=2.3, crack=4.2, walk=3.5)
want = [a.split(':')[0] for a in sys.argv[1:] if not a.startswith('--')] or list(SHOTS)
NB = 22; R0, R1 = .30, 1.0; CUT = (math.radians(238), math.radians(478))
def blade(m, parent=None, name='bl'):
    """Wide-chord swept fan blade standing along +Z, axis of rotation X."""
    S = [(R0, .20, .62, .00, .10), (.42, .235, .78, -.005, .075), (.6, .285, .98, -.02, .05), (.78, .32, 1.12, -.01, .036), (.92, .315, 1.2, .03, .026), (R1 - .008, .28, 1.24, .065, .02)]; T = smooth_table([(r, c, tw, sw, th) for r, c, tw, sw, th in S], [R0 + (R1 - .008 - R0) * i / 18 for i in range(19)]); rings = []
    for r, c, tw, sw, th in T:
        g = []
        for u, v in naca(th * 1.2, 10):
            cam = .06 * 4 * u * (1 - u) * c; x, y = (u - .5) * c, v * c + cam; g.append((x * math.cos(tw) - y * math.sin(tw) + sw, x * math.sin(tw) + y * math.cos(tw), r))
        rings.append(g)
    return loft(name, rings, m, True, parent, sharp=60)
def engine(parent=None, cut=False, stand=True):
    E = empty('E', parent=parent); ti = mat('ti', (.085, .09, .10), .26, .85, noise=.05, noise_scale=4); edge = mat('edge', (.75, .77, .8), .2, 1); cw = mat('cowl', (.72, .74, .77), .32, .1, coat=.5); mt = mat('mt', (.5, .52, .55), .3, 1, noise=.08, noise_scale=3); dk = mat('dk', (.02, .021, .024), .5); go = mat('gold', (.65, .4, .14), .35, 1); lin = mat('liner', (.24, .25, .27), .6, .3); core = mat('corem', (.33, .31, .29), .4, .9, noise=.1)
    def shell(nm, prof, m, seg=96):
        if not cut: return lathe(nm, prof, m, seg, parent=E, sharp=40)
        a0, a1 = CUT; R = [[(x, r * math.cos(a), r * math.sin(a)) for a in (a0 + (a1 - a0) * i / 80 for i in range(81))] for x, r in prof]; o = loft(nm, R, m, False, E, sharp=40, closed=False); return o
    shell('lip', [(-.38, 1.03), (-.5, 1.045), (-.58, 1.09), (-.6, 1.14), (-.56, 1.2), (-.42, 1.26), (-.3, 1.285)], edge); shell('cowl', [(-.3, 1.285), (0, 1.32), (.6, 1.33), (1.2, 1.28), (1.9, 1.14), (1.9, 1.12), (1.2, 1.14), (.6, 1.09), (.34, 1.05)], cw); shell('inl', [(-.38, 1.03), (-.24, 1.022)], lin)
    case = shell('case', [(-.24, 1.022), (.3, 1.022), (.34, 1.05), (.34, 1.09), (-.24, 1.09), (-.24, 1.022)], go if cut else lin)
    if cut:   # solid cut faces
        for a in CUT:
            for nm, prof, m in (('c1', [(-.24, 1.024), (.3, 1.024), (.34, 1.05), (.34, 1.09), (-.24, 1.09)], mat('cutg', (1, .42, .05), .5, emit=.6)), ('c2', [(-.38, 1.03), (-.5, 1.045), (-.58, 1.09), (-.6, 1.14), (-.56, 1.2), (-.42, 1.26), (-.3, 1.285), (0, 1.32), (.6, 1.33), (1.2, 1.28), (1.9, 1.14), (1.2, 1.14), (.6, 1.09), (.36, 1.1), (-.26, 1.1), (-.26, 1.03)], mat('cutw', (.16, .19, .23), .6))): obj(nm, [(x, r * math.cos(a), r * math.sin(a)) for x, r in prof], [tuple(range(len(prof)))], m, False, E)
    F = empty('F', (0, 0, 0), E); B = []
    for k in range(NB): b = blade(ti, F); b.rotation_euler = (2 * math.pi * k / NB, 0, 0); B.append(b)
    lathe('spinner', [(-.52, .004), (-.5, .03), (-.42, .09), (-.3, .165), (-.14, .25), (0, .30), (.14, .315)], mat('spn', (.02, .02, .022), .3, coat=.5), 72, parent=F); sp = [((-.5 + .5 * (i / 40) ** .8), 0, 0) for i in range(41)]
    def rs(x): return next((r0 + (r1 - r0) * (x - x0) / (x1 - x0) for (x0, r0), (x1, r1) in zip([(-.52, .004), (-.5, .03), (-.42, .09), (-.3, .165), (-.14, .25), (0, .30)], [(-.5, .03), (-.42, .09), (-.3, .165), (-.14, .25), (0, .30), (.14, .315)]) if x <= x1), .3)
    tube('swirl', [(x[0] - .004, (rs(x[0]) + .004) * math.cos(4.6 * i / 40), (rs(x[0]) + .004) * math.sin(4.6 * i / 40)) for i, x in enumerate(sp)], .013, mat('sw', (.9, .9, .9), .4), F)
    for k in range(40): a = 2 * math.pi * k / 40; v = box('ogv', (.2, .012, .54), (.62, 0, 0), mt, 0, E); v.location = (.62, .78 * math.sin(a), .78 * math.cos(a)); v.rotation_euler = (-a, 0, .22)
    lathe('spl', [(.36, .5), (.6, .52), (1.6, .56), (2.3, .42), (2.3, .40)], core, 72, parent=E); lathe('plug', [(2.2, .3), (2.5, .2), (2.9, .03)], core, 48, parent=E); lathe('bk', [(.34, .5), (.35, .1)], dk, 48, parent=E)
    if cut:
        for i, x in enumerate((.55, .75, .95, 1.15)): cyl('disc', .47 - .02 * i, .04, (x, 0, 0), mt, (0, 90, 0), E, seg=60)
    if stand:
        ye = mat('ye', (.75, .42, .02), .45, .1); box('py', (1.0, .22, 1.0), (.9, 0, 1.78), ye, .03, E); box('bm', (3.4, .4, .4), (1.4, 0, 2.4), ye, .03, E)
        for y in (-1.95, 1.95): box('lg', (.3, .3, 4.4), (1.6, y, .3), ye, .03, E)
        box('xb', (.35, 4.2, .35), (1.6, 0, 2.55), ye, .03, E); [tube('cb', [(.4 + q * .3, 1.34 * math.sin(.5 + q * .2), 1.34 * math.cos(.5 + q * .2)), (.9 + q * .2, 1.5, 1.6), (1.6, 1.8, 2.3)], .02, dk, E) for q in range(4)]
    return E, F, B, dict(ti=ti, case=case, go=go)
def sparks(n, seed, col=(1, .45, .08), e=30):
    rnd = random.Random(seed); m = mat('spk', col, .5, emit=e); return [(ball('s', 1, (0, 0, 0), m, (.02, .004, .004), seg=8), Vector((rnd.uniform(-1, .5), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(.6, 3.4), rnd.random()) for _ in range(n)]
def fly_sparks(S, o, t, dur=1.2):
    for b, v, q in S:
        k = t - q * .15
        if k < 0 or k > dur * (.4 + q): b.location = (0, 0, -90); continue
        b.location = Vector(o) + v * k * (1 - .25 * k) + Vector((0, 0, -.5 * k * k)); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = v.to_track_quat('X', 'Z'); z = 1 - k / (dur * (.4 + q)); b.scale = (.045 * z + .006, .0045 * z, .0045 * z)
def bay():
    fl = mat('fl', (.10, .105, .11), .35, noise=.15, noise_scale=1.5); wl = mat('wl', (.12, .135, .155), .8); plane('floor', 40, 40, (0, 0, -2.0), fl); box('bw', (.2, 30, 12), (9, 0, 3), wl)
    for y in (-6, 6): box('sw', (30, .2, 12), (0, y, 3), wl)
    for y in range(-5, 6, 2): box('rib', (.3, .25, 12), (8.8, y, 3), mat('rb', (.07, .08, .095), .7))
    lm = mat('lm', (.85, .93, 1), 1, emit=9)
    for y in (-3.2, 3.2):
        for x in (-2, 2, 6): box('lt', (2.4, .16, .06), (x, y, 5.6), lm)
def big():
    s = reset(6, 3, exposure=.15); world_color((.1, .14, .2), .35); c = camera(35); bay(); E, F, B, M = engine(); red = bpy.data.materials.get('ti').copy(); area((-4, -3.5, 3), (0, 0, 0), 1.6, 300, (1, .9, .78)); area((-3, 4, 1), (0, 0, 0), 1.6, 200, (.4, .62, 1)); warn = bpy.data.lights.new('warn', 'POINT'); warn.color = (1, .1, .03); warn.shadow_soft_size = .2; wo = add(bpy.data.objects.new('warn', warn)); wo.location = (-1.2, 2.3, 2.0)
    hot = B[0]; hot.data = hot.data.copy(); hm = mat('hotb', (.8, .05, .01), .3, .3, emit=.9); hot.data.materials.clear(); hot.data.materials.append(M['ti']); C = empty('C', parent=F); cg = mat('cg', (1, .25, .02), .3, emit=6); cyl('chg', .035, .10, (.0, .0, .315), cg, (0, 90, 0), C, bevel=.008); tube('w', [(-.05, .0, .315), (-.16, .02, .27), (-.3, .02, .18)], .006, mat('wr', (.9, .1, .05), .4), C); SP = sparks(160, 3); fl = bpy.data.lights.new('fl', 'POINT'); fl.color = (1, .55, .2); fl.shadow_soft_size = .1; fo = add(bpy.data.objects.new('fl', fl)); fo.location = (-.5, 0, .5)
    SM = smoke_mat(); smoke = [ball('sm', 1, (0, 0, -90), SM, seg=20) for i in range(14)]
    def setb(m_): hot.data.materials[0] = m_; hot.parent = F; hot.location = (0, 0, 0); hot.rotation_euler = (0, 0, 0); hot.hide_render = False; warn.energy = 0; fl.energy = 0; fly_sparks(SP, (0, 0, 0), -1); [setattr(q, 'location', (0, 0, -90)) for q in smoke]; [setattr(x, 'hide_render', True) for x in C.children]
    def hook(t, u):
        setb(M['ti']); F.rotation_euler.x = .3 + 14 * max(0, t - .2) ** 1.7 * .22; warn.energy = 160 * (.5 + .5 * math.sin(t * 9)); shot(c, mix((-7.2, -2.6, -.9), (-3.4, -.9, -.25), ease(u)), mix((0, 0, .5), (0, 0, .02), ease(u)), 34, roll=mix(.05, 0, u), shake=.006 + .012 * u, t=t)
    def charge(t, u):
        setb(hm if t > .8 else M['ti']); F.rotation_euler.x = .0; [setattr(x, 'hide_render', False) for x in C.children]; cg.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5 + 5 * math.sin(t * 8); shot(c, mix((-2.4, -.8, .9), (-1.0, -.32, .52), ease(u, 0, .9)), mix((0, 0, .6), (0, 0, .42), ease(u, 0, .9)), 40, roll=.06, focus=mix(2.7, 1.1, ease(u, 0, .9)), fstop=3)
    def release(t, u):
        setb(hm); T = .7; k = max(0, t - T); F.rotation_euler.x = t * .5; a = T * .5
        if k > 0:
            hot.parent = None; d = Vector((0, -math.sin(a), math.cos(a))); g = min(k * .30, .09); hot.location = d * g + Vector((-.32 * k, -.18 * k * math.cos(a), 0)); hot.rotation_euler = (a + .5 * k + .25 * k * k, -.35 * k, 0); fl.energy = 500 * math.exp(-k * 5) + 30 * (k < 2.5); fo.location = (-.35, 0, .45); fly_sparks(SP, (-.05, -.05, .36), k * .8, 2.4)
            for i, q in enumerate(smoke): r = .04 + .16 * k * (.6 + (i * .37) % 1); q.scale = (r, r, r); q.location = (-.15 - .25 * k * ((i * .61) % 1), .3 * k * math.sin(i * 2.4) - .1, .36 + .22 * k * math.cos(i * 1.7))
        shot(c, mix((-2.3, -.7, .55), (-1.95, .15, .75), u), mix((0, 0, .55), (0, -.05, .62), u), 34, roll=mix(.05, -.06, u), shake=.05 * math.exp(-k * 3) if k else 0, t=t * 2)
    def stand(t, u):
        setb(M['ti']); hot.hide_render = True; F.rotation_euler.x = 1.0 + 1.6 * math.log(1 + t); fly_sparks(SP, (-.1, 0, .9), t * .7, 1.4); warn.energy = 200 * (.5 + .5 * math.sin(t * 9))
        for i, q in enumerate(smoke): r = .35 + .5 * u + .3 * ((i * .37) % 1); q.scale = (r, r, r); q.location = (-.6 + 1.6 * ((i * .61) % 1), 1.2 * math.sin(i * 2.4), .9 + .9 * u + .9 * ((i * .43) % 1))
        shot(c, mix((-5.0, 2.4, -.3), (-7.4, 3.2, .5), ease(u)), (0, 0, .35), 34)
    render_shots(__file__, {k: (SHOTS[k], f) for k, f in dict(hook=hook, charge=charge, release=release, stand=stand).items() if k in want})
def section():
    s = reset(6, 3, exposure=.15); world_gradient([(0, (.015, .02, .035)), (.5, (.04, .07, .12)), (1, (.02, .03, .06))], 1); c = camera(40); E, F, B, M = engine(cut=True, stand=False); hot = B[0]; hot.data = hot.data.copy(); hm = mat('hotb', (.8, .05, .01), .3, .3, emit=.9); hot.data.materials.clear(); hot.data.materials.append(hm); hot.parent = None; area((-3, -3, 3), (0, 0, .5), 1.4, 260, (1, .9, .78)); area((2, -3.5, 1), (0, 0, .5), 1.4, 170, (.4, .62, 1)); area((0, .5, 3.4), (0, 0, .8), 1.2, 160); SP = sparks(140, 9); fl = bpy.data.lights.new('fl', 'POINT'); fl.color = (1, .55, .2); fl.shadow_soft_size = .1; fo = add(bpy.data.objects.new('fl', fl))
    # bulging containment ring: shape key driven by time
    case = M['case']; base = [v.co.copy() for v in case.data.vertices]; HA = math.radians(247); caps = [o for o in E.children if o.name.startswith('c1')]; cb = [[v.co.copy() for v in o.data.vertices] for o in caps]
    def ring_(t, u):
        T = .5; k = max(0, t - T); F.rotation_euler.x = t * 1.4 if k == 0 else T * 1.4 + 1.2 * math.log(1 + k); a = HA - math.pi / 2   # impact direction in the YZ plane
        hit = clamp(t / T); q = 1 - math.exp(-k * 16); b = .10 * q * (1 + .4 * math.exp(-k * 5) * math.cos(k * 40)) if k else 0
        for v, p in zip(case.data.vertices, base):
            an = math.atan2(p.z, p.y); d = (an - (HA - 2 * math.pi) + math.pi) % (2 * math.pi) - math.pi; f = 1 + b * math.exp(-(d / .26) ** 2); v.co = (p.x, p.y * f, p.z * f)
        for o, B0 in zip(caps, cb):
            for v, p in zip(o.data.vertices, B0):
                an = math.atan2(p.z, p.y); d = (an - (HA - 2 * math.pi) + math.pi) % (2 * math.pi) - math.pi; f = 1 + b * math.exp(-(d / .26) ** 2); v.co = (p.x, p.y * f, p.z * f)
            o.data.update()
        case.data.update(); dv = Vector((0, math.cos(HA), math.sin(HA))); rot = math.atan2(-dv.y, dv.z); slide = .02 * hit + .035 * q; hot.location = dv * slide + Vector((-.02 * k, 0, 0)); hot.rotation_euler = (rot + .10 * k, .06 * k, 0)
        fl.energy = 380 * math.exp(-k * 4) + 16 * math.exp(-k) if k else 0; fo.location = dv * 1.0 + Vector((-.5, 0, 0)); fly_sparks(SP, dv * 1.0 + Vector((-.05, 0, 0)), k * .9 if k else -1, 2.2)
        shot(c, mix((-2.3, -3.0, .5), (-1.25, -2.35, -.25), ease(u)), dv * mix(.55, .8, ease(u)) + Vector((0, -.05, .1)), mix(34, 38, ease(u)), shake=.05 * math.exp(-k * 3.5) if k else 0, t=t * 2)
    render_shots(__file__, {'ring': (SHOTS['ring'], ring_)})
def crack_():
    s = reset(7, 3, exposure=.1); world_color((.05, .08, .13), .4); c = camera(60); m = mat('ti2', (.17, .18, .195), .34, .9, bump=.05, bump_scale=90, noise=.08, noise_scale=30); b = blade(m); dv = [(-.075, 0), (-.095, .05), (-.05, .085), (.05, .085), (.095, .05), (.075, 0)]; R = empty('R', (0, 0, .165), None); R.rotation_euler.z = .62; loft('dove', [[(.115 * s_, x, z) for x, z in [(-.05, 0), (-.062, .035), (-.03, .07), (-.022, .15), (.022, .15), (.03, .07), (.062, .035), (.05, 0)]] for s_ in (-1, 1)], m, True, R, sharp=25)
    rnd = random.Random(5); P = [(-.115 + .23 * i / 46, -.0245 - .001, .118 + rnd.uniform(-.0018, .0018) + .004 * math.sin(i * .33) + .002 * math.sin(i * .9)) for i in range(47)]; cr = mat('cr', (1, .12, .01), .4, emit=9); segs = [tube('cr', [P[i], P[i + 1]], .0011, cr, R, res=2) for i in range(46)]; area((-.7, -1.0, .9), (0, 0, .3), .35, 34, (1, .9, .78)); area((.8, -.6, .5), (0, 0, .3), .3, 22, (.35, .6, 1)); area((0, -.9, .1), (0, 0, .3), .3, 9)
    def crack(t, u):
        n = 46 * ease(u, .12, .8)
        for i, q in enumerate(segs): q.hide_render = abs(i - 23) * 2 > n
        shot(c, mix((-.55, -1.05, .5), (-.18, -.52, .33), ease(u)), mix((0, 0, .42), (0, 0, .29), ease(u)), 52, roll=mix(.12, .02, u), focus=mix(1.2, .53, ease(u)), fstop=4)
    render_shots(__file__, {'crack': (SHOTS['crack'], crack)})
def night():
    s = reset(8, 3, exposure=.35); world_gradient([(0, (.01, .012, .02)), (.5, (.05, .07, .13)), (.56, (.16, .10, .10)), (1, (.01, .02, .06))], 1); c = camera(40); E, F, B, M = engine(stand=False); plane('ap', 80, 80, (0, 0, -1.9), mat('ap', (.05, .052, .056), .6, noise=.2, noise_scale=1)); box('wing', (4, 14, .3), (1.6, 0, 1.75), mat('wng', (.4, .42, .46), .4, .2), .05); F.rotation_euler.x = .2; tl = spot((-2.0, -1.1, .1), (0, 0, .5), 700, 24, (1, .95, .85), .5, .03); area((-4, 5, 3), (0, 0, 0), 2, 60, (.35, .55, 1)); area((3, -6, 3), (0, 0, 0), 2, 50, (1, .6, .3)); P = clothes('pl', (.75, .77, .8), (.02, .025, .04)); j = standing(lean=.04); j['elR'], j['wrR'], j['haR'] = (-.3, .16, 1.22), (-.24, .42, 1.3), (-.22, .5, 1.32); f = person('pl', j, P); f.location = (-1.3, -.98, -1.9 + .0); f.rotation_euler.z = math.radians(-62); tm = tube('to', [(-.93, -1.10, -.56), (-.81, -1.02, -.52)], .02, mat('tch', (.02, .02, .02), .4))
    def walk(t, u):
        a = mix(2.5, .4, ease(u)); aim(tl, (0, .62 * math.cos(a), .62 * math.sin(a))); tl.location = (-.8, -1.0, -.5); shot(c, mix((-4.7, .9, .35), (-3.9, .55, .25), ease(u)), (-.3, -.38, -.18), 34)
    render_shots(__file__, {'walk': (SHOTS['walk'], walk)})
if {'hook', 'charge', 'release', 'stand'} & set(want): big()
if 'ring' in want: section()
if 'crack' in want: crack_()
if 'walk' in want: night()
