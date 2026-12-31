"""p3 'bolt': lightning hits the aircraft. Where the current goes, and who called it."""
from storm import *
from stage import _bounds
D = seconds('p3-bolt'); BOOM = json.load(open(os.path.join(HERE, '..', 'src', 'data', 'words.json')))['p3-bolt'][2][2][0]   # the strike lands on the word
NOSE, TAIL, FIN = Vector((19.6, 0, -3.6)), Vector((-19.2, 0, -1.0)), Vector((-18.6, 0, 6.2))
def night_jet(st, shine=True):
    b = craft('b737', scale=1); tune([o for o in b.children if o.type == 'MESH'], coat=.9); put = charge(b); st.scene.collection.objects.link; return b, put
def windows(b, k=3.2):
    """cabin lights on"""
    for m in mats_of([o for o in b.children if o.type == 'MESH']).values():
        if 'Glass' in m.name and 'Gray' in m.name: q = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = (1, .72, .40, 1)
def arcs(b, n=9, seed=1, sets=3, wander=.55, x0=19.3, x1=-18.6, thin=1.0):
    """several alternative sets of skin currents, swapped every other frame so they crackle"""
    sk = Skin(b, x0, x1, lambda x: -2.95 + max(0, -x - 8) * .11, only=lambda o: _bounds(o)[1][0] - _bounds(o)[0][0] > 6, reach=2.35); m1 = glow('arc1', (.55, .52, 1), 26); m2 = glow('arc2', (.85, .84, 1), 60); out_ = []
    for k in range(sets):
        rng = random.Random(seed * 100 + k); W = []
        for i in range(n):
            P = sk.path(rng, 2 * math.pi * (i + rng.random()) / n, wander)
            if len(P) > 10: W.append(wire(P, (.018 if i % 3 else .034) * thin, m2 if i % 3 == 0 else m1, b))
            for _ in range(3):
                j = rng.randrange(8, 150)
                if j < len(P) - 12:
                    q = sk.path(rng, math.atan2(P[j].z + 2.95, P[j].y), wander * 2.6, 26, P[j].x, P[j].x - rng.uniform(2, 5))
                    if len(q) > 5: w = wire(q, .010 * thin, m1, b); w['f0'] = (x0 - P[j].x) / (x0 - x1); w['f1'] = (x0 - q[-1].x) / (x0 - x1); W.append(w)
        out_.append(W)
    def show(front, back, f):
        """light the stretch between back and front (0 nose .. 1 tail)"""
        for k, W in enumerate(out_):
            for w in W:
                a, z = w.get('f0', 0.0), w.get('f1', 1.0); s_ = clamp((back - a) / (z - a)); e = clamp((front - a) / (z - a)); w.hide_render = k != (f // 2) % sets or e <= s_; w.data.bevel_factor_start = s_; w.data.bevel_factor_end = e
    return show, m1, m2
def turned(j): return {k[:-1] + {'L': 'R', 'R': 'L'}[k[-1]] if k[-1] in 'LR' else k: v for k, v in j.items()}   # the body maker reads its front from left and right
def lamp(e, loc, color=VIOLET): l = bpy.data.lights.new('fl', 'POINT'); l.shadow_soft_size = 1.5; l.color = color; o = add(bpy.data.objects.new('fl', l)); o.location = loc; l.energy = e; return o
class Nav:
    """red and green on the wingtips, white strobes that blink twice a second"""
    def __init__(s, b):
        s.m = glow('navw', (1, 1, 1), 0); s.W = []
        for loc, m, r in (((-4.4, 17.0, -2.25), glow('navg', (.05, 1, .35), 40), .09), ((-4.4, -17.0, -2.25), glow('navr', (1, .05, .04), 40), .09), ((-6.9, 17.75, .35), s.m, .10), ((-6.9, -17.75, .35), s.m, .10), ((-19.4, 0, -1.0), s.m, .09)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=12, ring_count=8); o = bpy.context.object; o.parent = b; o.location = loc; o.data.materials.append(m); o.visible_shadow = False; s.W += [o] if m == s.m else []
    def blink(s, t):
        p = t % 1.0; on = p < .045 or .14 < p < .185; set_glow(s.m, 900)
        for o in s.W: o.hide_render = not on
def hook():
    st = Storm(exposure=.45); st.wall(30, 5, z=(-420, 640)); b, put = night_jet(st); b.rotation_euler = (math.radians(4), math.radians(-3), 0); R = b.rotation_euler.to_matrix(); n, tl = R @ NOSE, R @ TAIL; bm = glow('bolt', (.80, .80, 1), 60)
    A = [Bolt(n, (n.x + 95, 60, 190), 7 + k, .13, 16, .13, bm, depth=11, fork=(.03, .6)) for k in range(2)]; B = [Bolt(tl, (tl.x - 80, -45, -230), 17 + k, .12, 16, .13, bm, depth=11, fork=(.03, .6)) for k in range(2)]; nav = Nav(b); far = ((.62, (-700, 900, 160)), (.98, (520, 1000, -60)), (2.2, (-300, 900, 260))); L1, L2 = lamp(0, n + Vector((3, 0, 3))), lamp(0, tl + Vector((-3, 0, 2))); show, m1, m2 = arcs(b, 8, 3)
    def fr(t, u):
        f = round(t * FPS); k = max(strobe(t, .0), .75 * strobe(t, 1.62, decay=.07)); w = 0 if t < 1.5 else 1; on = k > .10
        for i in (0, 1): A[i].grow(1, on and i == w); B[i].grow(1, on and i == w)
        set_glow(bm, 8 + 75 * k); nav.blink(t + .30); q, src = max((.62 * strobe(t, t0, decay=.09), p) for t0, p in far); st.flash(.13 + .87 * k, src=(40, 200, 80), reach=1100) if k > q else st.flash(.13 + .87 * q, src=src, reach=620, back=1.0, sky=.5); L1.data.energy = 30000 * k; L2.data.energy = 24000 * k; show(1.01, 0, f) if k > .16 else show(0, 0, f); put(-5, 18, .16 * k)
        a = math.radians(-34 + 13 * u); d = 56 + 12 * out(u); st.look((math.cos(a) * d, math.sin(a) * d, -4 + 7 * u), (1.5, 0, 1.5), 30, roll=.09 - .05 * u, shake=.22 * k, t=t); st.mark('nose', n); st.mark('tail', tl)
    return st, fr
def path():
    st = Storm(exposure=.42); st.wall(24, 11, z=(-380, 520)); b, put = night_jet(st); show, m1, m2 = arcs(b, 9, 8, wander=.34, thin=.72); bm = glow('bolt', (.80, .80, 1), 60); A = [Bolt(NOSE, (90, 45, 130), 31 + k, .085, 16, .13, bm, depth=11, fork=(.02, .45)) for k in range(3)]; B = [Bolt(TAIL, (-95, -30, -150), 41 + k, .085, 16, .13, bm, depth=11, fork=(.02, .45)) for k in range(3)]; nav = Nav(b); L = lamp(0, (0, 0, 0))
    def fr(t, u):
        f = round(t * FPS); T0, T1 = .10, D[1] * .74; q = ease(t, T0, T1) * .55 + clamp((t - T0) / (T1 - T0)) * .45; x = 19.6 - 38.8 * q; fl = .82 + .18 * math.sin(f * 2.4)
        for i in range(3): A[i].grow(1, i == (f // 3) % 3 and t < T1 + .25); B[i].grow(clamp((t - T1) / .12), i == (f // 3) % 3 and t > T1)
        nav.blink(t); k = .30 * fl + .7 * strobe(t, .02) + .9 * strobe(t, T1); set_glow(bm, 30 + 50 * k); show(q + .01, max(0, q - .42), f); put(x + .8, 1.7, .55 * fl * (t < T1 + .3)); L.location = (x, -4.4, .5); L.data.energy = 1500 * fl * (t < T1 + .3)
        st.flash(.10 + .9 * k, src=(x * 3, 160, 60), reach=600); cx = mix(27, -21, ease(t, .0, T1 + .25)); st.look((cx + 7 - 6 * u, -13.5 - 6 * u, 1.2 + 1.5 * u), (cx - 6.5 + 5 * u, 0, -2.6), 25, roll=-.05, shake=.03 + .15 * strobe(t, T1), t=t); st.mark('front', (x, -1.9, -2.9)); st.mark('nose', NOSE); st.mark('tail', TAIL)
    return st, fr
def cage():
    from sets import cabin, seat, clothes, seated
    st = Storm(exposure=.40, spp=9, bounces=4); st.wall(20, 21, az=(-70, 70), z=(-420, 460), r=(300, 1500)); shell = mat('shell', (.80, .82, .85), .22, .25, coat=1); cutm = mat('cut', (.62, .64, .68), .35, .7); ins = mat('ins', (.55, .40, .16), .9, bump=.4, bump_scale=30); dark = mat('hold', (.05, .055, .065), .8); Y1 = 5.2; zc = .92; R0 = 2.02
    cabin(.02, Y1, rows=.95, light=.0); circ = lambda r, y, n=120: [(r * math.sin(2 * math.pi * i / n), y, zc + r * math.cos(2 * math.pi * i / n)) for i in range(n)]
    loft('sh', [circ(R0, 0), circ(R0, Y1)], shell, False); loft('cu', [circ(R0, 0), circ(R0 - .035, 0)], cutm, False); loft('in', [circ(R0 - .035, .004), circ(R0 - .17, .004)], ins, False); loft('fr', [circ(R0 - .17, 0), circ(R0 - .20, 0)], cutm, False); loft('i2', [circ(R0 - .19, .01), circ(R0 - .19, Y1)], dark, False); box('fl', (3.62, Y1, .07), (0, Y1 / 2, -.04), cutm); obj('bk', circ(R0 - .02, Y1 - .01), [tuple(range(120))], mat('bk', (.35, .36, .38), .8), False)
    for x in (-1.1, 0, 1.1): box('bm', (.06, .02, .55), (x, .02, -.36), cutm)
    P = [clothes('a', (.20, .045, .035), (.03, .035, .05)), clothes('b', (.03, .06, .12), (.05, .05, .05), skin=(.42, .25, .16)), clothes('c', (.34, .33, .31), (.03, .035, .05)), clothes('d', (.05, .10, .075), (.04, .04, .05), skin=(.55, .34, .23)), clothes('e', (.12, .11, .15), (.04, .04, .05)), clothes('g', (.26, .17, .07), (.03, .03, .04), skin=(.36, .21, .13))]; eyes = mat('eyes', (.010, .008, .008), .3)
    for q in P: q['eyes'] = eyes
    for i, x in enumerate((-1.42, -.94, -.46, .46, .94, 1.42)): p = person(f'p{i}', turned(seated(slump=(.0, .12, .04, .1, .0, .08)[i], side=(.1, -.1, .15, 0, -.12, .1)[i])), P[i], scale=.98); p.location = (x, .95, 0); p.rotation_euler.z = math.radians((8, -4, 6, -6, 5, -9)[i])
    area((0, 1.1, 2.15), (0, 1.0, 0), 1.1, 34, (1, .88, .72)); area((-1.0, .35, 2.0), (-.9, 1.0, .6), .5, 9, (1, .86, .70)); area((1.0, .35, 2.0), (.9, 1.0, .6), .5, 9, (1, .86, .70)); area((0, 3.4, 2.1), (0, 3.2, 0), 1.4, 30, (1, .9, .78))
    rr = random.Random(5); lug = [mat(f'lug{i}', c_, .5, coat=.3) for i, c_ in enumerate(((.03, .05, .10), (.16, .03, .03), (.04, .04, .045), (.18, .13, .07), (.03, .09, .09)))]; [box('lg', (.42, .3, .5 * q_), (x_, .35, -.33 - .25 * (1 - q_)), lug[i % 5], .05, rot=(0, rr.uniform(-6, 6), 0)) for i, (x_, q_) in enumerate(((-.82, .9), (-.36, 1), (.12, .8), (.58, 1), (.98, .7)))]; area((0, .1, -.1), (0, .4, -.6), .8, 3, (1, .85, .7))
    m1, m2 = glow('arc1', (.55, .52, 1), 22), glow('arc2', (.85, .84, 1), 55); W = []
    for k in range(4):
        rng = random.Random(70 + k); G = []
        for i in range(7):
            a = rng.uniform(0, 6.283); L_ = rng.uniform(1.2, 3.0); y = rng.uniform(-.02, .02) if i < 4 else rng.uniform(.3, 2.6); v = 0; vy = 0; Q = []
            for j in range(70): v = v * .7 + rng.gauss(0, .010); vy = vy * .8 + rng.gauss(0, .012); a += L_ / 70 + v * .2; y = clamp(y + vy, -.03, 4); r = R0 + .022 + .05 * abs(rng.gauss(0, .5)); Q.append(Vector((r * math.sin(a), y, zc + r * math.cos(a))))
            G.append(wire(Q, .006 if i % 2 else .012, m1 if i % 2 else m2))
        W.append(G)
    bm = glow('bolt', (.80, .80, 1), 60); e_ = lambda a: Vector((R0 * math.sin(a), -.01, zc + R0 * math.cos(a))); A = [Bolt((-9, 5, 14), e_(-.7), 51 + k, .030, 7, .14, bm) for k in range(3)]; B = [Bolt(e_(2.5), (8, 5, -13), 61 + k, .028, 7, .14, bm) for k in range(3)]; K = [lamp(0, e_(a) + Vector((0, -.35, 0)) * 1) for a in (-.7, .9, 2.5, 4.2)]; T = .10
    def fr(t, u):
        f = round(t * FPS); on = t > T; k = .9 * strobe(t, .10) + (.42 + .16 * math.sin(f * 2.1) + .8 * strobe(t, T) if on else 0); st.flash(.06 + .9 * k, src=(0, 400, 80), reach=900)
        for i, G in enumerate(W):
            for w in G: w.hide_render = not on or i != (f // 2) % 4
        for i in range(3): A[i].grow(1, (on or strobe(t, .10) > .2) and i == (f // 3) % 3); B[i].grow(1, on and i == (f // 3) % 3)
        for l in K: l.data.energy = 60 * k * (1 if on else .3)
        z = out(u); st.look(mix((.7, -6.4, 1.35), (-.5, -8.2, 1.6), z), (0, .3, .62), 30, roll=.02, shake=.012 * k, t=t); st.mark('skin', e_(.9)); st.mark('in', (0, .9, 1.1))
    return st, fr
def inside():
    """from the window seat, over the wing: a white sky and a bang"""
    st = Storm(exposure=.50, spp=10, bounces=4); st.wall(22, 63, az=(120, 235), z=(-380, 420), r=(420, 2200)); b, put = night_jet(st); nav = Nav(b); s = st.scene
    eye = Vector((-9.6, -2.35, -2.02)); to = Vector((-3.9, -17.0, -2.8)); z_ = (eye - to).normalized(); x_ = Vector((0, 0, 1)).cross(z_).normalized(); y_ = z_.cross(x_); M = Matrix((x_, y_, z_)).transposed().to_4x4(); M.translation = eye; G = empty('cab'); G.matrix_world = M   # -z looks out
    wallm = mat('cabw', (.60, .60, .61), .55, bump=.12, bump_scale=900); bez = mat('bezel', (.70, .70, .71), .38, coat=.3); seal = mat('seal', (.02, .02, .022), .7); cloth = mat('cloth', (.018, .022, .034), .95, bump=.3, bump_scale=700); hair = mat('hairb', (.012, .009, .008), .5); skn = mat('sk', (.42, .26, .18), .55); shade = mat('shade', (.62, .62, .62), .5)
    ring = lambda a, c, z, e=.44, n=120, cy=.045: [(a * math.copysign(abs(math.cos(q)) ** e, math.cos(q)), cy + c * math.copysign(abs(math.sin(q)) ** e, math.sin(q)), z) for q in (2 * math.pi * i / n for i in range(n))]
    loft('w', [ring(1.6, 1.9, -.50, .3), ring(.40, .50, -.52), ring(.185, .245, -.535)], wallm, False, G); loft('bz', [ring(.185, .245, -.535), ring(.182, .242, -.528), ring(.172, .232, -.528), ring(.160, .220, -.540), ring(.146, .204, -.585), ring(.140, .197, -.592)], bez, False, G); loft('sl', [ring(.140, .197, -.592), ring(.131, .188, -.596), ring(.131, .188, -.640)], seal, False, G)
    sh = loft('sd', [[(-.15, .262, -.600), (.15, .262, -.600), (.15, .182, -.600), (-.15, .182, -.600)], [(-.15, .262, -.606), (.15, .262, -.606), (.15, .176, -.606), (-.15, .176, -.606)]], shade, True, G)
    def ell(nm, c, r, m): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32); o = bpy.context.object; o.name = nm; o.parent = H; o.location = c; o.scale = r; o.data.shade_smooth(); o.data.materials.append(m); return o
    H = empty('pax', (.135, -.135, -.34), G); ell('head', (0, 0, 0), (.066, .092, .080), hair); ell('ear', (-.066, -.020, .004), (.010, .022, .015), skn); ell('chk', (-.012, -.030, -.020), (.050, .070, .062), skn); ell('nk', (.012, -.115, .012), (.046, .080, .046), skn); ell('sho', (.050, -.245, .02), (.190, .100, .085), cloth)
    only = bpy.data.collections.new('outside'); [only.objects.link(o) for o in b.children_recursive if o.type == 'MESH']
    for l in (st.key, st.rim, st.fl): l.light_linking.receiver_collection = only   # the night outside does not light the cabin wall
    warm = area(M @ Vector((-.25, .75, .25)), M @ Vector((0, 0, -.5)), .5, 1.5, (1, .80, .58)); warm.visible_camera = False
    gl = area(M @ Vector((0, .06, -.72)), M @ Vector((0, .0, 0)), .26, 0, (.80, .84, 1), .36); gl.visible_camera = False; gl.data.use_shadow = True
    bm = glow('bolt', (.80, .80, 1), 60); Z = [Bolt((22, -95, 95), (6, -120, -110), 71 + k, .30, 14, .12, bm, depth=11, fork=(.05, .7)) for k in range(2)]
    def fr(t, u):
        k = max(.20 * strobe(t, .06, decay=.08), strobe(t, BOOM, decay=.13)); w = clamp((t - BOOM - .03) / .09); j = .006 * math.exp(-max(0, t - BOOM) * 3.0) * (t > BOOM)
        nav.blink(t + .62); st.flash(.07 + .93 * k, src=(20, -420, 60), reach=1000, sky=1.4); gl.data.energy = 9 * k; put(-5, 20, .10 * k); set_glow(bm, 10 + 70 * k)
        for i, B_ in enumerate(Z): B_.grow(1, t >= BOOM and k > .12 and i == (0 if t < BOOM + .17 else 1))
        H.location = (.135 + .010 * w * math.exp(-max(0, t - BOOM - .12) * 2.2), -.135 + .004 * w, -.34 + .020 * w * math.exp(-max(0, t - BOOM - .12) * 1.8)); H.rotation_euler = (0, math.radians(5 * w), 0)
        c = M @ Vector((.012 - .02 * u, .012, .16 - .07 * u)); shot(s.camera, c, M @ Vector((.004, .012, -.60)), 33, roll=.012, focus=30, fstop=.9, shake=j, t=t); s.camera.data.dof.use_dof = True; bpy.context.view_layer.update(); face(s.camera)
    return st, fr
def skin():
    import numpy as np; from PIL import Image as I
    d = os.path.join(HERE, 'tex', 'p3'); os.makedirs(d, exist_ok=True); w, c = f'{d}/weave.png', f'{d}/mesh.png'
    if not os.path.exists(c):
        n = 2048; y, x = np.mgrid[0:n, 0:n]; k = 64; u, v = x // k, y // k; over = ((u + v) % 4 < 2); fx, fy = (x % k) / k - .5, (y % k) / k - .5; warp = 1 - (2 * np.abs(fx)) ** 3; weft = 1 - (2 * np.abs(fy)) ** 3; fib = .85 + .15 * np.sin(np.where(over, x, y) * 1.9); g = np.where(over, .35 + .65 * warp, .12 + .45 * weft) * fib; I.fromarray((np.clip(g, 0, 1)[..., None] * np.array([118, 124, 138])).astype('u1')).save(w)
        a = 84; p = np.abs(((x / a) % 1) * 2 - 1); q = np.abs(((y / (a * .55)) % 1) * 2 - 1); e = np.abs(((x / a + y / (a * .55)) % 1) - .5) * 2; h = np.abs(((x / a - y / (a * .55)) % 1) - .5) * 2; m = np.maximum(e, h); al = np.clip((m - .74) / .06, 0, 1); I.fromarray(np.dstack([np.full((n, n), v_, 'u1') for v_ in (206, 120, 70)] + [(al * 255).astype('u1')]).astype('u1'), 'RGBA').save(c)
    CLOUDS.clear(); s = reset(16, 4, exposure=.25, look='AgX - Punchy'); r = s.render; r.resolution_x, r.resolution_y = RW, RH; world_gradient([(0, (.004, .006, .012)), (.5, (.012, .018, .034)), (1, (.02, .03, .06))], 1); cam = camera(50)
    class St: pass
    st = St(); st.track = {}; st.mark = lambda key, p: st.track.setdefault(key, []).append((lambda v: [round(v.x, 4), round(1 - v.y, 4), round(v.z, 4)])(world_to_camera_view(s, cam, Vector(p))))
    area((-3.2, -2.2, 3.6), (0, 0, .4), 2.2, 150, (1, .93, .85)); area((3.4, 1.8, 2.4), (0, 0, .4), 1.8, 120, (.55, .68, 1)); area((0, 3.4, .9), (0, 0, .4), 2.6, 60, (.5, .55, 1))
    def slab(nm, h, m, uvk=1): o = box(nm, (2, 2, h), (0, 0, 0), m, .012); uv = o.data.uv_layers.new(name='uv') if not o.data.uv_layers else o.data.uv_layers[0]; [setattr(uv.data[l], 'uv', ((o.data.vertices[o.data.loops[l].vertex_index].co.x / 2 + .5) * uvk, (o.data.vertices[o.data.loops[l].vertex_index].co.y / 2 + .5) * uvk)) for l in range(len(o.data.loops))]; return o
    white = mat('paint', (.80, .82, .85), .16, coat=1); carb = mat('carb', tex=w, rough=.30, coat=1, bump=0); P = slab('paint', .035, white); C = [slab(f'c{i}', .045, carb, 1.6) for i in range(4)]
    cu = bpy.data.materials.new('cu'); cu.use_nodes = True; N, L = cu.node_tree.nodes, cu.node_tree.links; b = N['Principled BSDF']; im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(c); im.image.alpha_mode = 'CHANNEL_PACKED'; L.new(im.outputs[0], b.inputs['Base Color']); L.new(im.outputs[1], b.inputs['Alpha']); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .28; tc = N.new('ShaderNodeTexCoord'); vm = N.new('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'; vm.inputs[1].default_value = (-.25, -.2, 0); L.new(tc.outputs['Object'], vm.inputs[0]); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5; L.new(tc.outputs['Object'], nz.inputs[0]); ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .55; L.new(nz.outputs[0], ad.inputs[0]); L.new(vm.outputs['Value'], ad.inputs[2]); mr = N.new('ShaderNodeMapRange'); L.new(ad.outputs[0], mr.inputs[0]); mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (.50, .48, 1, 1)
    M = plane('mesh', 2, 2, (0, 0, 0), cu); bm = glow('bolt', (.80, .80, 1), 45); hit = Vector((-.25, -.2, 0)); A = [Bolt((-.9, .5, 3.4), (0, 0, 0), 81 + k, .016, 7, .12, bm) for k in range(3)]; l = lamp(0, (0, 0, 0)); l.data.shadow_soft_size = .1; T = D[3] * .70
    def fr(t, u):
        f = round(t * FPS); e = out(t, .18, 1.25); g = .030; zs = [i * (.05 + .20 * e) for i in range(4)]; zm = zs[3] + g + .34 * e; zp = zm + g + .52 * e; sl = ease(t, T - .35, T + .1)
        for o, z in zip(C, zs): o.location.z = z
        M.location.z = zm; P.location = (1.45 * sl, .75 * sl, zp + .35 * sl); P.rotation_euler = (0, .35 * sl, 0); on = t > T; q = out(t, T, D[3]); mr.inputs[1].default_value = 2.3 * q - .55 + .27; mr.inputs[2].default_value = 2.3 * q + .27; mu.inputs[1].default_value = (1.3 + .5 * math.sin(f * 2.3)) * on * (1 - .35 * u)
        for i in range(3): A[i].grow(1, on and i == (f // 2) % 3 and t < T + .75); [setattr(o, 'location', hit + Vector((0, 0, zm))) for o, *_ in A[i].parts]
        l.location = hit + Vector((0, 0, zm + .25)); l.data.energy = 16 * on * (.7 + .3 * math.sin(f * 2.3)); a = math.radians(214 + 30 * u); d_ = mix(5.0, 6.5, out(u)); shot(cam, (math.sin(a) * d_, math.cos(a) * d_, 2.9 + .6 * e), (0, 0, .28 + .42 * e), 46); cam.data.dof.use_dof = False; bpy.context.view_layer.update(); st.mark('mesh', (.9, -.9, zm)); st.mark('paint', (P.location.x + .5, P.location.y - .9, P.location.z)); st.mark('carbon', (.9, -.95, zs[1]))
    return st, fr
def once():
    st = Storm(exposure=.55); st.wall(16, 33, r=(900, 2600), az=(-62, 62), z=(-500, 260), kinds=('tcu1', 'tcu2', 'tcu3', 'wall2'), size=(.62, 1.0)); st.wall(9, 35, r=(1500, 3000), az=(-60, 60), z=(-900, -500), kinds=('wall2', 'wall3', 'cu3'), size=(.9, 1.3)); b, put = night_jet(st); b.scale = (1.25,) * 3; b.rotation_euler = (0, 0, math.pi); bm = glow('bolt', (.80, .80, 1), 60); far = [(Bolt((x, y, 520), (x + dx, y - 40, -620), 91 + i, 2.0, 10, .13, bm), t0) for i, (x, y, dx, t0) in enumerate(((-330, 900, 90, .0), (300, 1100, -70, .62), (80, 1500, 60, 2.35)))]; T = D[4] * .52; H = Bolt((-30, 180, 330), (0, 0, 0), 97, .55, 9, .14, bm); G = Bolt((0, 0, 0), (40, 160, -360), 98, .55, 9, .14, bm)
    def fr(t, u):
        x = -92 + 175 * u; b.location = (x, 0, 4); n, tl = b.location - NOSE * 1.25 * Vector((1, 1, -1)).x * Vector((-1, 0, 0)).x * Vector((-1, 0, 0)) if False else b.location + Vector((-NOSE.x * -1.25, 0, NOSE.z * 1.25)), b.location + Vector((TAIL.x * 1.25, 0, 0)); k = 0; src = (0, 1300, 100)
        for B_, t0 in far: q = strobe(t, t0, decay=.09); B_.grow(1, q > .1); k = max(k, q * .8); src = (B_.at(.5).x, 1300, 100) if q > .3 else src
        h = strobe(t, T); H.grow(1, h > .1); G.grow(1, h > .1); [setattr(o, 'location', n) for o, *_ in H.parts]; [setattr(o, 'location', tl) for o, *_ in G.parts]; set_glow(bm, 10 + 70 * max(k, h)); st.flash(.07 + .93 * max(k, h), src=src, reach=1500, sky=.6); put(0, 25, .3 * h); st.look((0, -330, -22 + 8 * u), (0, 0, 28), 33, shake=.3 * h, t=t); st.mark('jet', b.location)
    return st, fr
def trigger():
    st = Storm(exposure=.45); st.wall(26, 44, z=(-420, 600)); b, put = night_jet(st); b.rotation_euler.y = math.radians(-4); R = b.rotation_euler.to_matrix(); n, tl = R @ NOSE, R @ TAIL; bm = glow('lead', (.62, .56, 1), 14); bf = glow('bolt', (.85, .85, 1), 60); UP = [Bolt(n, (n.x + 62, 25, 105), 111, .07, 16, .13, m_, spread=.6, depth=11, fork=(.05, .8)) for m_ in (bm, bf)]; DN = [Bolt(tl, (tl.x - 60, -22, -100), 121, .07, 16, .13, m_, spread=.6, depth=11, fork=(.05, .8)) for m_ in (bm, bf)]; L1, L2 = lamp(0, n + Vector((1.2, 0, .6)), (.55, .5, 1)), lamp(0, tl + Vector((-1.5, 0, .6)), (.55, .5, 1)); show, m1, m2 = arcs(b, 8, 13); T0, T1 = D[5] * .30, D[5] * .72
    for B_ in (UP[1], DN[1]):
        for o, *_ in B_.parts: o.data.bevel_depth = 2.2
    def fr(t, u):
        f = round(t * FPS); g = clamp((t - T0) / (T1 - T0)); q = g ** 1.5 * (.94 + .06 * math.sin(f * 1.7)); h = strobe(t, T1); fl = .75 + .25 * math.sin(f * 2.7); on = t >= T1 and h > .08
        for B_ in (UP[0], DN[0]): B_.grow(q, T0 < t < T1 + .02)
        for B_ in (UP[1], DN[1]): B_.grow(1, on)
        set_glow(bm, 9 + 9 * fl); set_glow(bf, 8 + 70 * h); show(1.01, 0, f) if h > .16 else show(0, 0, f); put(0, 25, .14 * h); L1.data.energy = (900 + 5200 * g) * fl * (t > T0 - .5) * ease(t, T0 - .5, T0) + 26000 * h; L2.data.energy = L1.data.energy; st.flash(.07 + .06 * g + .87 * h, src=(0, 200, 0), reach=1100); a = math.radians(-24 - 9 * u); d = mix(43, 104, ease(t, T0 - .1, T1)); st.look((math.cos(a) * d, math.sin(a) * d, -11 - 5 * u), (1.0, 0, -.5), 30, roll=-.06, shake=.02 + .5 * h, t=t); st.mark('nose', n); st.mark('tail', tl)
    return st, fr
def away():
    st = Stage(32.35, 34.75, 'center', sun=(9, 285), exag=1.2, veil=.95, exposure=.75, sun_col=(1, .66, .38), sun_k=1.9, haze=.8, sky=1.4); b = craft('c172'); st.light(b, .9, 3.2, (12, 300), (20, 200), rim_col=(1, .70, .42)); H = 1.7; r = random.Random(2); C = []; far = 37; az = math.radians(62); cx, cy = far * math.sin(az), far * math.cos(az)
    kw = dict(sun_col=(1, .62, .36), sky_col=(.30, .36, .54), haze_col=(.62, .52, .52))
    for i, (dx, dy, z, w, nm, hz) in enumerate(((0, 0, 7.0, 13, 'tcu1', .16), (-5.5, 2, 5.6, 10, 'tcu2', .2), (5.2, 1, 6.0, 11, 'tcu3', .2), (-1.5, -2, 4.0, 9, 'tcu2', .12), (3.0, -2.5, 3.4, 8, 'cu3', .12), (-4.5, -2.5, 3.0, 8, 'cu1', .12), (0, 1, 12.6, 27, 'wall2', .26), (4, 1.5, 12.9, 22, 'wall3', .3), (0, -3, 1.2, 15, 'wall3', .3), (9, 0, 2.6, 7, 'cu4', .2), (-9.5, 0, 2.6, 7, 'cu5', .2))):
        px = Vector((cx + dx * math.cos(az) + dy * math.sin(az), cy - dx * math.sin(az) + dy * math.cos(az), z)); q = cloud(nm, px, w, None, flip=i % 2 == 1, haze=hz * .8, k=(.012 + .0042 * z * z, .10 + .02 * z, .11), **{**kw, 'haze_col': (.20, .23, .33), 'sky_col': (.26, .33, .52)}); C.append(q)
        if nm.startswith('wall') and z > 10: q[0].scale.y = .32
    for i in range(12): a = az + r.uniform(-.8, .8); d = r.uniform(6, 26); cloud(f'cu{i % 5 + 1}', (d * math.sin(a), d * math.cos(a), 1.1 + r.uniform(-.1, .1)), r.uniform(1.2, 2.6), None, flip=i % 2, haze=min(.6, d * .02), k=(1.4, .8, .45), **kw)
    base = [([list(v.inputs[0].default_value) for v in V]) for o, V, *_ in C]
    bm = glow('bolt', (.80, .80, 1), 26); at_ = lambda dx, dy, z: Vector((cx + dx * math.cos(az) + dy * math.sin(az), cy - dx * math.sin(az) + dy * math.cos(az), z)); Z = [Bolt(at_(x, -4, 2.6), at_(x + q, -4, -.6), 91 + i, .045, 6, .16, bm) for i, (x, q) in enumerate(((-2.6, .5), (3.4, -.7), (.6, .4)))]
    def fr(t, u):
        for z_, t0 in zip(Z, (.30, 1.75, 3.1)): z_.grow(1, 0 <= t - t0 < .30 and strobe(t, t0, decay=.07) > .15)
        h = max(strobe(t, .30, decay=.07), strobe(t, 1.75, decay=.07), .8 * strobe(t, 3.1, decay=.07)); 
        for (o, V, *_), v0 in zip(C, base): near = 1 / (1 + ((o.location.z - 4) / 4) ** 2); V[1].inputs[0].default_value = [p + 2.6 * h * near * q for p, q in zip(v0[1], (.72, .70, 1))]; V[2].inputs[0].default_value = [p + .7 * h * near * q for p, q in zip(v0[2], (.72, .70, 1))]
        hd = math.degrees(az) + 180 - 34 * (1 - ease(t, .1, 1.7)); fly(b, (0, 0, H), hd, 2, -30 * (1 - ease(t, .5, 2.0))); b['prop'].rotation_euler.x = t * 11; st.ground.location = (.05 * t * math.sin(az), .05 * t * math.cos(az), 0); a = az + math.pi + math.radians(-13 + 9 * u); d = .0175 + .006 * u; st.look(Vector((math.sin(a) * d, math.cos(a) * d, H - .0008 + .0018 * u)), Vector((0, 0, H + .0009)), 30); st.mark('c172', b.location); st.mark('storm', (cx, cy, 5)); st.mark('foot', (cx, cy, .3))
    return st, fr
run(__file__, dict(hook=(D[0], hook), path=(D[1], path), inside=(D[2] * .44, inside), cage=(D[2] * .56, cage), skin=(D[3], skin), once=(D[4], once), trigger=(D[5], trigger), away=(D[6], away)))
