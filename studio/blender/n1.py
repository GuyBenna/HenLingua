"""n1 'ghost': Helios 522. Exterior shots, cockpit, overhead panel, oxygen mask."""
from sets import *
SHOTS = dict(hook=2.35, window=2.6, top=4.0, knob=4.05, pilots=5.3, slump=1.85, alone=4.75, mask=4.1)
want = [a.split(':')[0] for a in sys.argv[1:] if not a.startswith('--')] or list(SHOTS)
EXT = {'hook', 'window', 'top', 'alone'}

def exterior():
    s = reset(6, 3, exposure=-.15); HAZE = (.40, .47, .58)
    world_gradient([(0, (.06, .09, .14)), (.485, HAZE), (.52, (.62, .55, .5)), (.6, (.24, .33, .48)), (1, (.02, .05, .14))], .95); sun((74, 0, 215), 6.0, .012, (1, .78, .56)); cloudscape(-1500, haze=HAZE, cover=.47, scale=.55, far=30000)
    c = camera(50); tx = jet_texture('ghost', stripe=(16, 38, 82)); jet, fans, fus = airliner('ghost', tx, tail=(.015, .05, .2), windshield=False, winglets=False)
    A, B = fighter('fa'), fighter('fb')
    # cockpit: cut real windows into the nose, then furnish it
    m = fus.modifiers.new('s', 'SOLIDIFY'); m.thickness = .05; m.offset = -1; dk = mat('inner', (.035, .04, .045), .8); fus.data.materials.append(dk); m.material_offset = 1; m.material_offset_rim = 1
    tab = lambda x: smooth_table(FUS, [x])[0]; gl = mat('ws', (.6, .75, .85), .02, alpha=.10, coat=1); fr = mat('wfr', (.09, .1, .11), .4, .6)
    def pt(x, a, d): _, w, h, z = tab(x); a = math.radians(a); return ((x, (w + d) * math.cos(a), z + (h + d) * math.sin(a)))
    def border(P, k=7):
        o = []
        for (x0, a0), (x1, a1) in zip(P, P[1:] + P[:1]): o += [(x0 + (x1 - x0) * i / k, a0 + (a1 - a0) * i / k) for i in range(k)]
        return o
    for f in (lambda a: a, lambda a: 180 - a):
        for P in ([(1.62, 86), (1.72, 56), (2.45, 60), (2.32, 86)], [(1.78, 52), (2.25, 27), (2.95, 36), (2.52, 57)], [(2.36, 24), (3.05, 22), (3.35, 37), (3.02, 38)]):
            b = [(x, f(a)) for x, a in border(P)]; boolean(fus, loft('cut', [[pt(x, a, -.35) for x, a in b], [pt(x, a, .3) for x, a in b]]))
            obj('pane', [pt(x, a, -.02) for x, a in b], [tuple(range(len(b)))], gl, True, jet); tube('pf', [pt(x, a, .004) for x, a in b], .02, fr, jet, True, 3)
    cock = empty('cock', (0, 0, 0), jet); box('fl', (2.4, 2.2, .05), (3.7, 0, -.55), dk, 0, cock); cyl('bulk', 1.55, .05, (4.75, 0, .05), dk, (0, 90, 0), cock); box('panel', (.25, 2.0, .6), (2.35, 0, .12), dk, .05, cock, (0, 14, 0)); box('glare', (.45, 2.1, .06), (2.3, 0, .45), dk, .025, cock); sc = mat('scr', (.15, .7, 1), 1, emit=2.2); am = mat('amb', (1, .45, .05), 1, emit=7)
    for y in (-.75, -.45, 0, .45, .75): box('scr', (.02, .2, .2), (2.5, y, .16), sc, .01, cock, (0, 14, 0))
    for y in (-.6, .6): box('mc', (.03, .1, .05), (2.53, y, .4), am, .01, cock)
    people = clothes('fo', (.82, .84, .88), (.03, .035, .05))
    for y in (-.55, .55):
        q = empty('st', (3.55, y, -.5), cock); q.rotation_euler.z = math.radians(-90); seat((0, 0, 0), q)
        if y > 0: person('fo', seated(slump=.95, side=-.55, hands='hang'), people, parent=q, voxel=.018)
    pl = bpy.data.lights.new('cl', 'AREA'); pl.energy = 110; pl.size = 1.0; pl.color = (1, .9, .78); po = add(bpy.data.objects.new('cl', pl), cock); po.location = (3.3, 0, 1.2)
    def fly(t):
        for f in fans: f.rotation_euler.x = t * 40
        jet.location = (0, 0, .25 * math.sin(t * .8)); jet.rotation_euler = (math.radians(.6 * math.sin(t * .7)), 0, 0)
    def hide(): A.location = B.location = (0, 0, -9000)
    def hook(t, u):
        fly(t); k = out(u, 0, .9); A.location = (6 - 26 * k, -21 + .4 * math.sin(t), -5.2 + .3 * math.sin(t * 1.3)); B.location = (46 - 30 * k, 25, 5 + .4 * math.sin(t)); A.rotation_euler = (math.radians(-9 + 6 * k), 0, 0); B.rotation_euler = (math.radians(10 - 7 * k), 0, 0)
        shot(c, mix((-25, -40, 5), (-23, -37, 3.2), ease(u)), mix((2, -6, -1.6), (0, -7, -1.8), ease(u)), 40, roll=-.16 + .05 * u, shake=.03, t=t)
    def window(t, u):
        fly(t); hide(); B.location = (13, 26, 3); shot(c, mix((-6.6, -2.6, 3.0), (-.9, -.55, 1.72), ease(u, 0, 1)), mix((3.6, .2, .2), (3.5, .2, .2), u), mix(50, 47, u), shake=.012, t=t)
    def top(t, u):
        fly(t); hide(); shot(c, (17 - 3 * u, .01, 92 - 14 * u), (17 - 3 * u, 0, 0), 50); c.rotation_mode = 'XYZ'; c.rotation_euler = (0, 0, math.radians(90 + 5 - 8 * u))
    def alone(t, u):
        fly(t); hide(); shot(c, mix((47, -9, 7.5), (64, -3, 13), ease(u)), mix((16, 0, 1), (-60, 0, -2), ease(u)), 42, roll=.03)
    render_shots(__file__, {k: (SHOTS[k], f) for k, f in dict(hook=hook, window=window, top=top, alone=alone).items() if k in want})

def cockpit():
    s = reset(7, 3, exposure=.1); world_color((.05, .08, .13), .35); c = camera(40); dk = mat('dk', (.045, .05, .055), .7, bump=.05, bump_scale=200); pan = mat('pan', (.13, .145, .155), .55); wh = mat('wh', (.9, .92, .92), .6, emit=.35); sky = mat('sky', (.16, .3, .55), 1, emit=1.0); knob = mat('kn', (.03, .03, .033), .35, coat=.4); met = mat('met', (.6, .62, .65), .3, 1); sc = mat('scr', (.05, .5, .9), 1, emit=1.6); gr = mat('grn', (.2, 1, .45), 1, emit=1.8); amb = mat('amb', (1, .42, .03), 1, emit=0.1)
    # windows and surround, seen from behind the seats, nose towards -Y
    for x0, x1, y0, y1 in ((-1.35, -.06, -1.75, -1.75), (.06, 1.35, -1.75, -1.75)): obj('w', [(x0, y0 + .28 * (abs(x0) > 1), 1.18), (x1, y1 + .28 * (abs(x1) > 1), 1.18), (x1 * .86, y1 + .55, 1.72), (x0 * .86, y0 + .55, 1.72)], [(0, 1, 2, 3)], sky, False)
    for s_ in (-1, 1): obj('w2', [(s_ * 1.42, -1.35, 1.15), (s_ * 1.6, -.5, 1.12), (s_ * 1.4, -.45, 1.62), (s_ * 1.24, -1.1, 1.68)], [(0, 1, 2, 3)], sky, False); tube('po', [(s_ * 1.38, -1.45, 1.1), (s_ * 1.2, -1.14, 1.75)], .05, dk)
    tube('post', [(0, -1.8, 1.1), (0, -1.2, 1.78)], .055, dk); box('side', (.1, 5.2, 1.2), (-1.68, 1, .55), dk); box('side', (.1, 5.2, 1.2), (1.68, 1, .55), dk); box('roof', (3.4, 5, .06), (0, 1.25, 1.86), dk); box('floor', (3.4, 5, .05), (0, .9, 0), dk); box('nosew', (3.4, .1, 1.1), (0, -1.85, .55), dk)
    box('glare', (2.7, .5, .07), (0, -1.42, 1.09), dk, .03); box('main', (2.6, .1, .55), (0, -1.38, .8), pan, .02, rot=(-12, 0, 0)); box('ped', (.42, 1.1, .5), (0, -.72, .42), pan, .03); 
    for x in (-1.0, -.7, 0, .7, 1.0): box('sc', (.235, .012, .235), (x, -1.315, .84), sc, .008, rot=(-12, 0, 0)); box('hz', (.2, .013, .1), (x, -1.309, .8), mat('br', (.35, .17, .05), 1, emit=.8) if abs(x) == 1.0 else gr if x == 0 else sc, .003, rot=(-12, 0, 0))
    lamps = [box('cap', (.12, .03, .05), (x, -1.17, 1.115), amb, .008) for x in (-.62, .62)]
    for x in (-.07, .07): box('th', (.045, .05, .2), (x, -.72, .76), knob, .015, rot=(18, 0, 0))
    yokes = []
    for x in (-.56, .56): tube('col', [(x, -1.05, .1), (x, -.92, .78)], .032, dk); tube('yk', [(x - .17, -.86, .93), (x - .17, -.88, .78), (x, -.9, .75), (x + .17, -.88, .78), (x + .17, -.86, .93)], .021, dk)
    shirt = (.8, .82, .86); m1, m2 = clothes('cp', shirt, (.03, .035, .05)), clothes('fo', shirt, (.03, .035, .05), (.5, .33, .24)); P = {}
    for x, mm, tag in ((-.56, m1, 'cp'), (.56, m2, 'fo')): seat((x, -.1, 0)); 
    # three poses are pre-built and switched by visibility
    j = seated(hands='lap'); j['elR'], j['wrR'] = (.33, -.28, 1.2), (.16, -.62, 1.36); P['cp0'] = person('cp0', j, m1); P['cp0'].location = (-.56, -.1, 0)
    j = seated(hands='yoke'); P['fo0'] = person('fo0', j, m2); P['fo0'].location = (.56, -.1, 0)
    for k in range(9): P[f's{k}'] = person(f's{k}', seated(slump=k / 8 * .85, side=-k / 8 * .45, hands='hang' if k > 4 else 'lap'), m2, voxel=.018); P[f's{k}'].location = (.56, -.1, 0)
    def show(*names):
        for k, o in P.items():
            for ch in o.children: ch.hide_render = k not in names
    key = area((0, -.2, 1.78), (0, -.5, .5), .7, 9, (1, .85, .7)); area((-1.2, 1.2, 1.7), (0, -.8, .9), .8, 14, (.5, .7, 1)); al = bpy.data.lights.new('al', 'POINT'); al.color = (1, .4, .05); al.shadow_soft_size = .15; ao = add(bpy.data.objects.new('al', al)); ao.location = (.1, -1.0, 1.3)
    # overhead panel (its own corner of the world)
    O = empty('oh', (20, 0, 0)); box('ohp', (1.3, .06, 1.5), (0, 0, 0), pan, .01, O); rnd = random.Random(4); rim = mat('rim', (.02, .02, .022), .5)
    for gx in range(-4, 5):
        for gz in range(-4, 5):
            if -2 <= gx <= 2 and -2 <= gz <= 2: continue
            x, z = gx * .125, gz * .125
            if rnd.random() < .55: cyl('b', .013, .02, (x, -.035, z), met, (90, 0, 0), O); tube('sw', [(x, -.035, z), (x, -.08, z + rnd.choice((-.022, .022)))], .0065, met, O)
            else: box('ann', (.075, .02, .035), (x, -.032, z), rim, .004, O)
            box('lb', (.05, .003, .007), (x, -.0315, z + .045), wh, 0, O)
    tube('fr', [(-.3, -.032, -.3), (.3, -.032, -.3), (.3, -.032, .31), (-.3, -.032, .31)], .0025, wh, O, True, 2)
    F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; F = F if os.path.exists(F) else None; T = lambda t, sz, x, z, m_=wh: text(t, sz, (x, -.032, z), m_, parent=O, font=F)
    T('CABIN PRESSURE', .034, 0, .265); T('MODE SELECTOR', .026, 0, .205); hot = mat('hot', (1, .12, .05), 1, emit=2.2); T('AUTO', .036, -.16, .115); T('ALTN', .036, 0, .165); tm = T('MAN', .044, .175, .115, hot)
    for a in (-52, 0, 52): r = math.radians(a); tube('tk', [(.115 * math.sin(r), -.033, .115 * math.cos(r)), (.14 * math.sin(r), -.033, .14 * math.cos(r))], .003, wh, O)
    K = empty('K', (0, 0, 0), O); cyl('base', .1, .03, (0, -.045, 0), knob, (90, 0, 0), K, bevel=.006, seg=64); box('grip', (.034, .06, .17), (0, -.085, 0), knob, .012, K); box('mark', (.007, .004, .07), (0, -.1165, .045), wh, 0, K)
    for x in (-.17, .17): cyl('ind', .055, .02, (x, -.035, -.16), rim, (90, 0, 0), O, bevel=.004, seg=48); tube('nd', [(x, -.048, -.16), (x + .03, -.048, -.135)], .003, wh, O)
    area((19.2, -1.3, .9), (20, 0, 0), .35, 16, (1, .86, .7)); area((20.9, -1.0, -.6), (20, 0, 0), .4, 5, (.45, .65, 1))
    # quick-don mask
    M = empty('mask', (40, 0, 0)); rub = mat('rub', (.025, .025, .028), .45, bump=.04, bump_scale=300); red = mat('red', (.75, .02, .015), .3, coat=.6); gy = mat('gy', (.3, .32, .34), .4)
    def tri(k, y, r=1): return [((.075 * r * math.cos(a) * (1 - .32 * math.sin(a))), y, .095 * r * math.sin(a)) for a in (2 * math.pi * i / 48 for i in range(48))]
    loft('cup', [tri(0, .05, 1.08), tri(0, .035, 1.16), tri(0, .0, 1.05), tri(0, -.045, .82), tri(0, -.075, .55), tri(0, -.082, .3)], rub, parent=M); cyl('reg', .038, .06, (0, -.1, -.02), gy, (90, 0, 0), M, bevel=.006); cyl('dial', .024, .014, (0, -.136, -.02), red, (90, 0, 0), M, bevel=.004)
    for s_ in (-1, 1):
        box('tab', (.018, .05, .05), (s_ * .062, -.085, -.03), red, .007, M, (0, 0, s_ * 18))
    for sc_, up_ in ((1.0, .03), (.93, -.035)): tube('har', [(.125 * sc_ * math.sin(a) * (1 + .25 * math.cos(a)), .03 + .1 * (1 - math.cos(a)), up_ + .05 + .13 * (1 - math.cos(a)) * (1 if up_ > 0 else .55)) for a in (2 * math.pi * i / 60 for i in range(60))], .0135, rub, M, True)
    hose = [(0 + .05 * math.sin(i / 9), -.09 + .02 * math.sin(i / 6), -.075 - i * .009) for i in range(46)]; tube('hose', hose, .014, gy, M)
    for i in range(0, 46, 1): cyl('rb', .0175, .004, hose[i], gy, (0, 0, 0), M, seg=20)
    area((39.3, -.7, .6), (40, 0, 0), .3, 7, (1, .85, .7)); area((40.7, .35, .4), (40, 0, 0), .4, 12, (.35, .6, 1)); area((40.5, -.7, -.3), (40, 0, 0), .3, 2)
    def vis(o, on):
        for ch in o.children_recursive: ch.hide_render = not on
    def base(k): vis(O, k == 'O'); vis(M, k == 'M'); show(); al.energy = 0; amb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .1
    def knob_(t, u):
        base('O'); a = 52; K.rotation_euler = (0, math.radians(a), 0); q = ease(u, 0, .75); shot(c, mix((20.42, -1.15, -.5), (20.11, -.80, -.14), q), mix((20, 0, .05), (20.055, 0, .075), q), 46, roll=mix(-.14, .02, q), focus=mix(1.3, .8, q), fstop=2)
    def pilots(t, u):
        base(''); show('cp0', 'fo0'); on = (t * 2.6) % 1 < .55; al.energy = 9 if on else .3; amb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 14 if on else .2
        shot(c, mix((.0, 2.35, 1.5), (-.04, 1.75, 1.46), ease(u)), (0, -1.0, 1.16), 27, shake=.004, t=t)
    def slump(t, u):
        k = round(8 * ease(u, .05, .8)); base(''); show(f's{k}'); al.energy = 6 if (t * 2.6) % 1 < .55 else .3
        shot(c, mix((-.55, -1.05, 1.32), (-.32, -1.05, 1.22), u), mix((.56, -.1, 1.2), (.44, -.25, 1.02), ease(u)), 42, focus=1.3, fstop=2)
    def mask(t, u):
        base('M'); M.rotation_euler = (0, 0, math.radians(-38 + 46 * ease(u))); shot(c, mix((40.08, -.95, .16), (40, -.8, .1), u), (40, 0, .035), 50, focus=.82, fstop=5)
    render_shots(__file__, {k: (SHOTS[k], f) for k, f in dict(knob=knob_, pilots=pilots, slump=slump, mask=mask).items() if k in want})
if EXT & set(want): exterior()
if set(want) - EXT: cockpit()
