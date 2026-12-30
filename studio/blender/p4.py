"""p4 'bird': a bird goes into the engine of an airliner."""
from engine import *
from stage import _bounds
D = seconds('p4-bird'); ENG = (5.1, -4.6, -4.80)
def jet_with_engines(whole=True):
    b = craft('b737'); 
    for o in list(b.children):
        if o.type != 'MESH': continue
        lo, hi = _bounds(o); c = (lo + hi) / 2
        if 3.3 < abs(c[1]) < 6.1 and lo[0] > .2 and hi[0] < 8 and hi[2] < -3.3 and hi[1] - lo[1] < 2.6: bpy.data.objects.remove(o, do_unlink=True)
    E = []
    for s in (1, -1): e = turbofan(b, inside=False); e['root'].location = (ENG[0], ENG[1] * s, ENG[2]); E.append(e)
    return b, E
def sky(lat=33.10, lon=35.60, H=.9, n=16, seed=4, sun=(26, 240), **k):
    st = Stage(lat, lon, 'galil', sun=sun, **{**dict(exag=1.25, veil=.85, exposure=.55), **k}); r = random.Random(seed)
    for i in range(n): a = r.uniform(0, 6.283); d = r.uniform(6, 32); cloud(f'cu{i % 5 + 1}', (d * math.sin(a), d * math.cos(a), H + .55 + r.uniform(-.1, .2)), r.uniform(1.6, 3.6), st.ground, flip=i % 2, haze=min(.7, d * .022), k=(1.4, .4, .55))
    return st
def frame(st, o, H, hd):
    """local metres on the aircraft -> world"""
    fly(o, (0, 0, H), hd, 0, 0); bpy.context.view_layer.update(); return lambda *p: o.matrix_world @ Vector(p)
def hook():
    st = sky(sun=(30, 262)); H = .75; b, E = jet_with_engines(); W = frame(st, b, H, 200); st.light(b, 1.0, 2.4, (20, 200), (35, 160)); [st.light(e['root'], 3.4, 0, fill_dir=(7, 204), fill_col=(.9, .95, 1)) for e in E]; P = birds(20, .75); g = bird(P, b); ex, ey, ez = ENG
    def fr(t, u):
        st.ground.location = (.012 * t, .035 * t, 0); s = u ** .9; x = mix(ex + 5.4, ex + 1.45, s); g.scale = (.74,) * 3; g.location = (x, mix(ey - .80, ey - .24, s) + .04 * math.sin(t * 3), mix(ez + .42, ez - .04, s) + .04 * math.sin(t * 5)); g.rotation_euler = (math.radians(14 * math.sin(t * 1.7 + .6)), math.radians(5 - 4 * s), math.pi + math.radians(7 * (1 - s))); flap(g, P, t * 1.35 + .05)
        for e in E: e['spool'].rotation_euler.x = t * 2.4
        q = ease(u); st.look(W(mix(ex + 8.6, ex + 3.9, q), mix(ey - 1.9, ey - 1.05, q), mix(ez + 1.15, ez + .42, q)), W(mix(ex + 1.5, ex, q), mix(ey + .30, ey + .02, q), mix(ez + .02, ez, q)), mix(30, 26, q), roll=.07 * (1 - u)); st.mark('bird', g.matrix_world.translation); st.mark('fan', W(ex, ey, ez))
    return st, fr
def studio(exposure=.35, spp=10):
    CLOUDS.clear(); s = reset(spp, 4, exposure=exposure, look='AgX - Punchy'); r = s.render; r.resolution_x, r.resolution_y = RW, RH; world_gradient([(0, (.006, .010, .018)), (.5, (.020, .034, .060)), (1, (.030, .055, .10))], 1); cam = camera(40)
    class St: pass
    st = St(); st.track = {}; st.scene = s; st.cam = cam; st.mark = lambda key, p: st.track.setdefault(key, []).append((lambda v: [round(v.x, 4), round(1 - v.y, 4), round(v.z, 4)])(world_to_camera_view(s, cam, Vector(p))))
    return st
def cutaway():
    """nacelle open: the bird's path is around the core, not through it"""
    st = studio(); e = turbofan(cut=(-32, 212)); root = e['root']
    area((1.5, -5, 4.5), (-.6, 0, 0), 3.2, 420, (1, .95, .88)); area((4.5, -2.5, 1.5), (0, 0, 0), 2.2, 210, (.62, .76, 1)); area((-4, -3, 3), (-1, 0, 0), 2.0, 200, (.70, .80, 1)); area((-1, 4, 2.5), (-.8, 0, 0), 2.6, 220, (.55, .66, 1)); area((-.8, -3, -3), (-.8, 0, 0), 2.6, 90, (.6, .7, 1))
    fm = [mat('fe1', (.55, .50, .44), .8), mat('fe2', (.22, .14, .08), .8), mat('fe3', (.78, .76, .72), .8)]; FM = [feather_mesh(m, L) for m in fm for L in (.15, .11)]; rng = random.Random(6); F = []; T = D[1] * .16
    for i in range(110):
        o = add(bpy.data.objects.new('f', FM[i % 6])); a = rng.uniform(math.radians(196), math.radians(344)) if i % 5 else rng.uniform(0, 6.28); F.append((o, a, rng.uniform(.30, .72), rng.uniform(.60, .80), rng.uniform(0, .55), rng.uniform(.75, 1.25), rng.uniform(0, 6.28), rng.uniform(4, 11)))
    blue, org = glow_('by', (.10, .52, 1), 5.5), glow_('co', (1, .34, .05), 4.5); PB, PC = [], []
    for a in range(204, 345, 20): c, s_ = math.sin(math.radians(a)), math.cos(math.radians(a)); PB.append(wire_([(x, r * c, r * s_) for x, r in ((1.6, .66), (1.1, .64), (.6, .62), (.2, .63), (-.2, .66), (-.6, .69), (-1.0, .70), (-1.6, .67), (-2.1, .62), (-2.8, .58), (-3.4, .56))], .0065, blue))
    for a in (236, 268, 300): c, s_ = math.sin(math.radians(a)), math.cos(math.radians(a)); PC.append(wire_([(x, r * c, r * s_) for x, r in ((1.6, .34), (1.0, .33), (.5, .33), (.15, .33), (-.2, .345), (-.5, .355), (-.9, .29), (-1.3, .265), (-1.55, .285), (-1.9, .275), (-2.3, .27), (-2.8, .25), (-3.3, .22))], .0065, org))
    P = birds(20, .75); g = bird(P)
    def fr(t, u):
        e['spool'].rotation_euler.x = t * 5.5; k = ease(t, .0, T); x = mix(3.6, .95, clamp(t / T)); g.location = (x, -.12, .10); g.rotation_euler = (.1, .05, math.pi); flap(g, P, t * 1.3); g.hide_render = t > T
        for o, a, r0, r1, d0, v, ph, w in F:
            s = (t - T - d0 * 1.0) * v
            if s < 0: o.hide_render = True; continue
            x = .30 - 2.1 * s; q = ease(clamp((.30 - x) / .55)); r = r0 + (max(r0, r1) - r0) * q; r = min(r, .735 + .06 * clamp(-x)) * (1 - .10 * clamp((-x - 1.6) / 1.4)); an = a + .55 * q + .10 * math.sin(s * 3 + ph); o.location = (x, r * math.sin(an), r * math.cos(an)); o.rotation_euler = (s * w + ph, .5 * math.sin(s * w * .7), s * w * .4 + ph); o.hide_render = x < -3.6
        f1 = clamp((t - T * .6) / 1.3); f2 = clamp((t - T * 1.6) / 1.4)
        for c in PB: c.data.bevel_factor_end = f1; c.hide_render = f1 <= 0
        for c in PC: c.data.bevel_factor_end = f2; c.hide_render = f2 <= 0
        a = math.radians(-46 + 22 * ease(u, .1, 1)); d = mix(5.0, 5.2, ease(u, 0, .5)); shot(st.cam, (-.5 + d * math.sin(-a), -d * math.cos(a), 1.35 + .5 * u), (mix(.25, -.80, ease(u, 0, .6)), 0, -.02), 33); st.cam.data.dof.use_dof = False; bpy.context.view_layer.update(); st.mark('core', (-1.2, -.36, .10)); st.mark('duct', (-1.2, -.66, .20)); st.mark('fan', (0, -.5, .35)); st.mark('bird', g.location)
    return st, fr
def glow_(n, c, s):
    from storm import glow
    return glow(n, c, s)
def wire_(P, r, m):
    from storm import wire
    Q = []; P = [Vector(p) for p in P]; n = len(P) - 1
    for i in range(n):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
        for j in range(8): t = j / 8; Q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return wire(Q + [P[-1]], r, m)
def fine():
    """it keeps running"""
    st = sky(sun=(24, 250), seed=9, H=.9); H = .9; b, E = jet_with_engines(); W = frame(st, b, H, 160); st.light(b, .9, 2.2, (15, 60), (30, 300)); [st.light(e['root'], 3.4, 0, fill_dir=(7, 164), fill_col=(.9, .95, 1)) for e in E]; ex, ey, ez = ENG; fm = [mat('fe1', (.55, .50, .44), .8), mat('fe3', (.78, .76, .72), .8)]; FM = [feather_mesh(m, L) for m in fm for L in (.17, .12)]; rng = random.Random(3); F = [(add(bpy.data.objects.new('f', FM[i % 4]), b), rng.uniform(0, 6.28), rng.uniform(.56, .76), rng.uniform(0, 1.3), rng.uniform(4, 9)) for i in range(34)]
    def fr(t, u):
        st.ground.location = (-.02 * t, .055 * t, 0)
        for e in E: e['spool'].rotation_euler.x = t * 9.3
        for o, a, r, d0, w in F: s = t - d0; o.hide_render = s < 0; o.location = (ex - 2.0 - 13 * s, ey + (r + .5 * s) * math.sin(a), ez + (r + .5 * s) * math.cos(a)); o.rotation_euler = (s * w, s * w * .7, a)
        q = ease(u); st.look(W(mix(ex + 5.2, ex + 9.5, q), mix(ey - 4.4, ey - 9.5, q), mix(ez + .2, ez + 1.6, q)), W(mix(ex - .3, ex - 2.5, q), mix(ey, ey + 2.6, q), mix(ez + .1, ez + 1.4, q)), mix(30, 33, q)); st.mark('fan', W(ex + .9, ey, ez))
    return st, fr
def test():
    """a test cell: engine at full power, an air gun in front of it"""
    st = studio(.25, 10); con = mat('con', (.30, .31, .32), .85, bump=.35, bump_scale=9, noise=.25, noise_scale=1.5); yel = mat('yel', (.85, .48, .02), .45); blk = mat('blk', (.03, .03, .033), .4, .3, coat=.4); st_ = mat('stl', (.42, .44, .47), .35, .9); lampm = mat('lampm', (1, 1, 1), 1, emit=14, emit_color=(1, .95, .86)); e = turbofan(inside=False)
    box('floor', (26, 12, .2), (2, 0, -2.3), con); box('ceil', (26, 12, .2), (2, 0, 3.9), con); box('back', (26, .2, 7), (2, 4.4, .8), con); box('end', (.2, 12, 7), (-9, 0, .8), con)
    for x in range(-8, 14, 3): box('rib', (.35, .30, 6.2), (x, 4.2, .8), con, .02); box('lamp', (1.7, .16, .08), (x + 1.4, 3.2, 3.72), lampm); area((x + 1.4, 2.2, 3.6), (x + 1.2, 0, -.5), 1.4, 70, (1, .93, .84))
    box('pyl', (1.5, .22, 1.7), (-.7, 0, 1.75), yel, .03); box('beam', (5, .5, .34), (-.4, 0, 2.7), yel, .03); [box('leg', (.3, .3, 5.0), (x, 1.9, .3), yel, .03) for x in (-2.6, 1.6)]; [box('arm', (.3, 2.0, .3), (x, 1.0, 2.7), yel, .03) for x in (-2.6, 1.6)]
    turn('barrel', [(3.6, .16), (7.4, .16), (7.4, .225), (4.0, .225), (4.0, .255), (3.6, .255)], st_, seg=48); turn('tank', [(7.4, .01), (7.4, .42), (7.6, .52), (9.4, .52), (9.6, .42), (9.6, .01)], st_, seg=48); [box('line', (22, .10, .004), (2, y, -2.198), yel) for y in (-1.6, 1.4)]; [tube('hose', [(8.2, .3, .4), (8.4, 1.4, .1), (8.0, 2.4, -1.6), (7.2, 3.6, -2.1), (5.0, 4.0, -2.1)], .05, blk) for _ in (0,)]; [box('cst', (.16, .7, 2.0), (x, 0, -1.2), blk, .02) for x in (4.6, 6.6, 8.5)]; [turn('band', [(x, .50), (x, .545), (x + .10, .545), (x + .10, .50)], yel, seg=48) for x in (7.9, 8.9)]
    area((5, -5, 3), (2, 0, 0), 2.5, 260, (.72, .82, 1)); area((3.5, -2.0, .8), (.4, 0, 0), .9, 40, (1, .95, .9)); P = birds(8, .75); fm = [mat('fe1', (.55, .50, .44), .8), mat('fe3', (.78, .76, .72), .8)]; FM = [feather_mesh(m, L) for m in fm for L in (.17, .12)]; rng = random.Random(13); T = D[3] * .56; F = [(add(bpy.data.objects.new('f', FM[i % 4])), rng.uniform(0, 6.28), rng.uniform(.2, .75), rng.uniform(.35, 1.0), rng.uniform(4, 11)) for i in range(60)]; gel = ball('gel', .10, (0, 0, 0), mat('gelm', (.72, .60, .42), .5, coat=.3), (1.7, 1, 1)); puff = [cloud(n_, (3.4, 0, 0), 1.0, None, sun_col=(.9, .93, 1), sky_col=(.7, .78, .9), k=(.5, .1, .5), flip=i % 2, alpha=.8) for i, n_ in enumerate(('cu1', 'cu4', 'cu2', 'cu5'))]
    def fr(t, u):
        e['spool'].rotation_euler.x = t * 9.7; s = t - T; gel.hide_render = not (0 <= s < .24); gel.location = (3.7 - 13.5 * max(0, s), 0, 0)
        for i, (p, _, al, _m) in enumerate(puff): q = clamp(s * 1.15 - i * .04); p.hide_render = s <= 0 or q >= 1; r = .35 + 1.5 * out(q) * (1 - .12 * i); p.scale = (r, r, r); p.location = (3.45 - (.15 + .5 * i) * out(q), .10 * math.sin(i * 2.4), .08 * math.cos(i * 3) + .35 * q); al.inputs[1].default_value = .75 * (1 - q) ** 1.4
        for o, a, r, v, w in F: k = s - .24; o.hide_render = k < 0; o.location = (-1.9 - 6.5 * v * k, (r + .5 * k) * math.sin(a), (r + .5 * k) * math.cos(a)); o.rotation_euler = (k * w, k * w * .7, a)
        z = ease(t, T - .55, T + .25); j = .02 * math.exp(-max(0, s) * 5) * (s > 0); shot(st.cam, mix((10.4 - .5 * u, -3.0, 1.5), (4.4, -3.9 + .3 * u, .95), z), mix((2.4, .2, -.05), (.7, 0, -.02), z), mix(27, 30, z), shake=j, t=t); st.cam.data.dof.use_dof = False; bpy.context.view_layer.update(); face(st.cam); st.mark('gun', (4.1, 0, .25)); st.mark('eng', (.4, 0, .9))
    return st, fr
ROUTE = [(40.7805, -73.8650, .01), (40.7930, -73.8560, .20), (40.8120, -73.8500, .42), (40.8330, -73.8540, .62), (40.8510, -73.8680, .78), (40.8650, -73.8800, .86), (40.8770, -73.8950, .92), (40.8790, -73.9180, .78), (40.8700, -73.9370, .62), (40.8500, -73.9520, .45), (40.8280, -73.9660, .30), (40.8030, -73.9830, .15), (40.7850, -73.9960, .06), (40.7695, -74.0046, .008)]
def hudson():
    """15 January 2009: from LaGuardia to the river"""
    st = Stage(40.82, -73.93, 'nyc', sun=(24, 215), exag=1.0, veil=.85, exposure=.65, base=None, region=False, sky=1.5); E = st.E; r = [Vector(E(a, o, h * 1.5 + .06)) for a, o, h in ROUTE]; Q = []
    for i in range(len(r) - 1):
        a, b, c, d = r[max(0, i - 1)], r[i], r[i + 1], r[min(len(r) - 1, i + 2)]
        for j in range(10): t = j / 10; Q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    Q.append(r[-1]); hit = 60; from storm import wire
    w1 = glow_('r1', (1, 1, 1), 3.2); w2 = glow_('r2', (1, .42, .03), 5.0); A = wire(Q[:hit + 1], .055, w1); B = wire(Q[hit:], .065, w2); P = birds(12, .55); V = []
    for i in range(9): k = i - 4; o = bird(P, None, .16); V.append((o, k))
    dart = obj('dart', [(.55, 0, 0), (-.35, .30, 0), (-.18, 0, .05), (-.35, -.30, 0), (-.18, 0, -.03)], [(0, 1, 2), (0, 2, 3), (0, 4, 1), (0, 3, 4)], mat('dart', (.95, .96, .98), .3, emit=.9), False); T1, T2 = D[4] * .36, D[4] * .90
    def fr(t, u):
        q = .5 * ease(t, .0, T1) + .5 * clamp(t / T1); q2 = ease(t, T1 + .1, T2); i = q * hit if t < T1 + .1 else hit + q2 * (len(Q) - 1 - hit); k = min(len(Q) - 2, int(i)); p = Q[k].lerp(Q[k + 1], i - k); d = (Q[k + 1] - Q[k]).normalized(); dart.location = p + Vector((0, 0, .05)); dart.rotation_mode = 'QUATERNION'; dart.rotation_quaternion = d.to_track_quat('X', 'Z'); A.data.bevel_factor_end = clamp(i / hit); B.data.bevel_factor_end = q2; B.hide_render = q2 <= 0
        h = Q[hit]; dr = Vector((.55, -.83, 0)); sd = Vector((.83, .55, 0))
        for o, n in V: o.location = h + dr * (-1.9 + 1.9 * t / T1 - .30 * abs(n)) + sd * .26 * n + Vector((0, 0, .02 * math.sin(n * 3))); o.rotation_euler.z = math.atan2(dr.y, dr.x); flap(o, P, t * 2.1 + n * .13); o.hide_render = t > T1 + .5
        c = mix(Q[hit // 2], h, ease(t, 0, T1)) if t < T1 + .1 else mix(h, Q[-1], ease(t, T1 + .2, T2)); a = math.radians(152 + 24 * u); D_ = mix(12.5, 9.5, ease(t, 0, T1)) + 6.0 * ease(t, T1, T2); st.look(Vector((c.x, c.y, 0)) + Vector((math.sin(a) * D_ * .74, math.cos(a) * D_ * .74, D_ * .66)), Vector((c.x, c.y, .2)) + Vector((0, 0, 0)), 34); st.mark('hit', h); st.mark('lga', Q[0]); st.mark('river', Q[-1]); st.mark('dart', p)
    return st, fr
def flock():
    """the bottleneck: hundreds of soaring birds over the Hula valley"""
    st = Stage(33.05, 35.60, 'galil', spp=6, sun=(24, 60), exag=1.3, veil=.9, exposure=.60, sun_col=(1, .90, .74), sun_k=1.6); P = birds(24, .8); glide = P[_flat(P)]; rng = random.Random(21); r = random.Random(4); F = []; H = .72
    for i in range(12): a = math.radians(r.uniform(110, 250)); d = r.uniform(7, 30); cloud(f'cu{i % 5 + 1}', (d * math.sin(a), d * math.cos(a), 1.5 + r.uniform(-.1, .2)), r.uniform(1.8, 3.6), st.ground, flip=i % 2, haze=min(.7, d * .022), sun_col=(1, .80, .56), k=(1.4, .7, .5), haze_col=(.72, .66, .66))
    for i in range(420): d = 5 + 210 * rng.random() ** 1.25; o = bird([glide], None, .001 * rng.uniform(.88, 1.12)); F.append((o, d, rng.uniform(-.50, .50) * (d * .75 + 6), rng.uniform(-.34, .52) * (d * .52 + 3), rng.random(), rng.uniform(-6, 6), rng.uniform(-1.2, 1.2), rng.random() < .22))
    hd = math.radians(190); fw = Vector((math.sin(hd), math.cos(hd), 0)); rt = Vector((fw.y, -fw.x, 0))
    def fr(t, u):
        st.ground.location = -fw * .016 * t
        for o, d, x, z, ph, yw, dr, fl in F: o.location = Vector((0, 0, H)) + (fw * (d - 6 * t * (1 + .2 * dr)) + rt * (x + dr * t) + Vector((0, 0, z + .5 * math.sin(t * .8 + ph * 6)))) / 1000; o.rotation_euler = (math.radians(8 * math.sin(t * .9 + ph * 6)), math.radians(-2), math.pi / 2 - hd + math.radians(yw)); o.data = P[int((t * 1.5 + ph) % 1 * len(P))] if fl else glide
        st.look(Vector((0, 0, H)) - fw * .010 + Vector((0, 0, .003 * u)), Vector((0, 0, H - .0022)) + fw * .05, 27, roll=.03 * math.sin(t)); st.mark('mid', Vector((0, 0, H)) + fw * .08)
    return st, fr
def _flat(P):
    """the pose with the widest, most level wings"""
    s = [np.ptp([v.co.y for v in m.vertices]) - 1.2 * np.ptp([v.co.z for v in m.vertices]) for m in P]; return int(np.argmax(s))
def climb():
    st = Stage(33.05, 35.60, 'galil', sun=(20, 250), exag=1.3, veil=.9, exposure=.65, sun_col=(1, .88, .70)); b = craft('c172'); st.light(b, .8, 2.4, (25, 330), (12, 60)); P = birds(24, .8); glide = P[_flat(P)]; rng = random.Random(31); r = random.Random(14); H = .80
    for i in range(14): a = math.radians(r.uniform(20, 150)); d = r.uniform(7, 30); cloud(f'cu{i % 5 + 1}', (d * math.sin(a), d * math.cos(a), 1.5 + r.uniform(-.1, .2)), r.uniform(1.8, 3.6), st.ground, flip=i % 2, haze=min(.7, d * .022), sun_col=(1, .84, .62), k=(1.4, .6, .5), haze_col=(.70, .68, .70))
    F = [(bird([glide], None, .001), 8 + 46 * rng.random(), rng.uniform(-8, 8), -6.5 - 5 * rng.random() ** 1.6, rng.random()) for _ in range(90)]
    def fr(t, u):
        k = ease(t, .15, D[6] * .72); z = H + .013 * k - .004; fly(b, (0, 0, z), 170, 4 + 9 * math.sin(math.pi * clamp(k)), 0); b['prop'].rotation_euler.x = t * 11; h = math.radians(170); fw = Vector((math.sin(h), math.cos(h), 0)); rt = Vector((fw.y, -fw.x, 0)); st.ground.location = -fw * .05 * t
        for i, (o, d, x, zz, ph) in enumerate(F): lead = (54 - d) / 46; o.location = Vector((0, 0, H + .004)) + (fw * (d + 10 - 13 * t) + rt * x + Vector((0, 0, zz + 5.5 * (1 - lead) + 4 + .4 * math.sin(t + ph * 6)))) / 1000; o.rotation_euler = (math.radians(6 * math.sin(t * .9 + ph * 6)), 0, math.pi / 2 - math.radians(350) + math.radians(6 * math.sin(ph * 20))); o.data = P[int((t * 1.5 + ph) % 1 * len(P))] if i % 3 == 0 else glide
        a = math.radians(262 - 14 * u); d_ = .0205 + .004 * u; st.look(Vector((math.sin(a) * d_, math.cos(a) * d_, H + .001 + .008 * u)) + fw * .004, Vector((0, 0, H - .0022 + .0075 * k)) + fw * .0022, 27); st.mark('c172', b.location); st.mark('lead', F[int(np.argmin([q[1] for q in F]))][0].location)
    return st, fr
if __name__ == '__main__': run(__file__, dict(hook=(D[0], hook), cutaway=(D[1], cutaway), fine=(D[2], fine), test=(D[3], test), hudson=(D[4], hudson), flock=(D[5], flock), climb=(D[6], climb)))
