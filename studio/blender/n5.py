"""n5 'glide': four aircraft lose their engines over Tel Aviv. 1 unit = 1 km, heights exaggerated."""
from sets import *
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
VE = 4.0; ALT = 3.048; Z = 10; X0, X1, Y0, Y1 = 609, 614, 410, 416
def marks(id_):
    """start second of every narration line, by the same rule as src/lib/timeline.ts"""
    d = json.load(open(os.path.join(HERE, '..', 'src', 'data', 'durations.json')))[id_]; f, m = 0, []
    for i, x in enumerate(d): m.append(f / 24); f = (2 if i == 0 else f) + math.ceil(x * 24) + (26 if i == len(d) - 1 else 3)
    return m + [f / 24]
MARK = marks('n5-glide')
KM = 40075.017 * math.cos(math.radians(32.6)) / 2 ** Z          # one tile in km
O = merc(32.08, 34.768, Z)
def P(lat, lon): x, y = merc(lat, lon, Z); return Vector(((x - O[0]) * KM, -(y - O[1]) * KM, 0))
CITY = dict(tlv=(32.08, 34.768), herzliya=(32.165, 34.795), netanya=(32.33, 34.85), caesarea=(32.50, 34.89), haifa=(32.815, 34.99), rosh=(33.09, 35.105))
COAST = [P(*q) for q in ((32.08, 34.74), (32.165, 34.77), (32.33, 34.82), (32.50, 34.86), (32.66, 34.90), (32.84, 34.955), (32.95, 35.045), (33.10, 35.085), (33.25, 35.15))]
def along(d, off):
    """point d km along the coast line, shifted off km out to sea"""
    acc = 0
    for a, b in zip(COAST, COAST[1:]):
        L = (b - a).length
        if d <= acc + L or b is COAST[-1]: q = (b - a) / L; return a + q * (d - acc) + Vector((-q.y, q.x, 0)) * off, math.atan2(q.y, q.x)
        acc += L
def heading(d, off): return sum(along(max(0, d + k), off)[1] for k in (-6, -3, 0, 3, 6)) / 5
def pos(d, off):
    q = [along(max(0, d + k), off)[0] - Vector((0, 0, 0)) for k in (-5, -2.5, 0, 2.5, 5)] if d > 5 else [along(d, off)[0]]; return sum(q, Vector()) / len(q)
FL = [  # key, km, lane offset, scale (drawn far larger than life), colour, line index
    ('shuttle', 14, 1.6, .145, (1, .16, .05), 2), ('c172', 27, 5.4, .62, (1, .62, .02), 3), ('b737', 52, 9.4, .15, (.1, .55, 1), 4), ('glider', 120, 13.2, .42, (.15, 1, .45), 5)]
s = reset(5, 2, exposure=.05); world_gradient([(0, (.02, .05, .09)), (.5, (.42, .55, .7)), (.6, (.12, .24, .45)), (1, (.02, .07, .2))], .8); sun((48, 0, 62), 4.4, .02, (1, .9, .76)); c = camera(35)
D = dem(Z, X0, X1, Y0, Y1); H_, W_ = D.shape; st = 2; hs = D.copy()
tex = os.path.join(TEX, 'map.png')
if not os.path.exists(tex) or '--tex' in sys.argv:
    from PIL import Image as I
    def ramp(v, stops): xs = [a for a, _ in stops]; return np.stack([np.interp(v, xs, [q[k] for _, q in stops]) for k in range(3)], -1)
    rng = np.random.default_rng(1); n = sum(np.asarray(I.fromarray(rng.random((max(2, H_ // k), max(2, W_ // k))).astype('f4')).resize((W_, H_), I.BICUBIC)) * w for k, w in ((3, .25), (9, .3), (30, .45)))
    lat = np.linspace(33.45, 31.75, H_)[:, None]; dry = np.clip((32.6 - lat) * .5 + .3, 0, 1)
    land = ramp(hs + (n - .5) * 160, [(-420, (150, 128, 92)), (-200, (158, 140, 98)), (0, (142, 142, 88)), (60, (112, 128, 66)), (200, (104, 114, 62)), (420, (132, 122, 80)), (750, (164, 150, 112)), (1300, (190, 180, 152)), (2600, (240, 240, 240))]) * (.82 + .36 * n[..., None])
    sea = ramp(hs, [(-1800, (4, 18, 44)), (-600, (6, 32, 68)), (-120, (10, 58, 100)), (-30, (22, 96, 130)), (-4, (56, 150, 162)), (0, (120, 180, 170))]); m = (hs <= 0) & (np.arange(W_)[None, :] < W_ * (.17 + .30 * (1 - np.arange(H_)[:, None] / H_)) + 260)
    I.fromarray(np.where(m[..., None], sea, land).clip(0, 255).astype('u1')).resize((W_ * 2, H_ * 2), I.LANCZOS).save(tex); I.fromarray((np.where(m, 60, 235)).astype('u1')).save(tex.replace('.png', '-r.png'))
xs = np.arange(0, W_, st); ys = np.arange(0, H_, st); gx = (X0 + xs / 256 - O[0]) * KM; gy = -(Y0 + ys / 256 - O[1]) * KM; hh = np.maximum(D[np.ix_(ys, xs)], 0) / 1000 * VE * .8
V = np.stack([np.broadcast_to(gx, hh.shape), np.broadcast_to(gy[:, None], hh.shape), hh], -1).reshape(-1, 3); nx, ny = len(xs), len(ys); idx = np.arange(nx * ny).reshape(ny, nx); Fc = np.stack([idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:], idx[:-1, :-1]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('map'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(Fc) * 4); me.loops.foreach_set('vertex_index', Fc.ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(len(Fc)) * 4); me.polygons.foreach_set('loop_total', np.full(len(Fc), 4)); u = me.uv_layers.new(name='uv'); UV = np.stack([np.broadcast_to(xs / W_, hh.shape), np.broadcast_to(1 - ys[:, None] / H_, hh.shape)], -1).reshape(-1, 2); u.data.foreach_set('uv', UV[Fc.ravel()].ravel()); me.update(); me.shade_smooth(); mp = add(bpy.data.objects.new('map', me)); me.materials.append(mat('mapm', tex=tex, rough_tex=tex.replace('.png', '-r.png'), bump=0))
plane('under', 2000, 2000, (0, 0, -.35), mat('und', (.012, .05, .10), .4))
AC = {}
for k, km, off, sc, col, ln in FL:
    if k == 'shuttle': o = shuttle('sh'); ctr = 16
    elif k == 'c172': o, prop = cessna('c1'); ctr = 3; prop.rotation_euler.x = .6
    elif k == 'b737': o, _, _ = airliner('mapjet', jet_texture('mapjet', stripe=(20, 80, 180))); ctr = 16
    else: o = glider('gl'); ctr = 3
    for ch in o.children: ch.location.x -= ctr
    o.scale = (sc,) * 3; n = 90; pts = [pos(km * i / n, off) + Vector((0, 0, .06 + (ALT * (1 - i / n)) * VE)) for i in range(n + 1)]; cm = mat('cur' + k, col, 1, emit=.9, alpha=.34); lm = mat('lin' + k, col, .5, emit=2.2)
    cur = [obj('cu', [pts[i], pts[i + 1], (*pts[i + 1].xy, .05), (*pts[i].xy, .05)], [(0, 1, 2, 3)], cm, False) for i in range(n)]; lin = [tube('ln', [pts[i], pts[i + 1]], .11, lm, res=2) for i in range(n)]; pin = lathe('pin', [(.02, .01), (.02, .9), (.1, .9), (.1, .62), (.14, .6)], lm, 40, 'Z'); pin.location = (*pts[-1].xy, 0.05)
    for x in cur + lin: x.visible_shadow = False   # the paths are graphics, only the aircraft cast shadows
    AC[k] = dict(o=o, pts=pts, cur=cur, lin=lin, pin=pin, km=km, off=off, ln=ln, n=n)
def place(k, f):
    a = AC[k]; f = clamp(f); x = f * a['n']; i = min(a['n'] - 1, int(x)); p = a['pts'][i].lerp(a['pts'][i + 1], x - i); d = f * a['km']; a['o'].location = p + Vector((0, 0, .5)); hd = heading(d, a['off']); a['o'].rotation_euler = (0, math.radians(2 + 10 * (k == 'shuttle')) * (1 if f < 1 else 0) * -1, hd - math.pi)
    for j in range(a['n']): v = j < x - .5; a['cur'][j].hide_render = a['lin'][j].hide_render = not v
    a['pin'].hide_render = f < .985; return a['o'].location.copy()
KEYS = {}
def cam_at(t):
    """camera keys: (time, position, target, lens)"""
    M = MARK; mid = lambda km, off: pos(km, off); a, b = COAST[0], pos(120, 6)
    K = [(0, (-1.5, -11.5, 13.2), (-5.5, 6, 12.4), 24), (M[1] * .9, (-9, -21, 18), (-5, 10, 9.5), 27), (M[1] + 1.5, (-18, -46, 62), (1, 34, 0), 30), (M[2] + .1, (-12, -24, 25), (-2, 9, 3), 32), (M[3] - .2, (-14, -14, 22), (-1.5, 14, 1.5), 34), (M[4] - .3, (-20, -6, 27), (-2, 26, 2), 34), (M[5] - .2, (-27, 8, 34), (1, 50, 2), 34), (M[6] - .4, (-32, 66, 40), (12, 112, 1), 34), (M[6] + 1.6, (-40, -52, 96), (6, 56, 0), 34), (M[7], (-34, -44, 88), (4, 48, 0), 34)]
    i = max(0, min(len(K) - 2, next((j for j in range(len(K) - 1) if t <= K[j + 1][0]), len(K) - 2))); q = ease(t, K[i][0], K[i + 1][0]); return mix(K[i][1], K[i + 1][1], q), mix(K[i][2], K[i + 1][2], q), mix(K[i][3], K[i + 1][3], q)
TRACK = {}
def run(t, u):
    out_ = {}
    for k, a in AC.items():
        L = a['ln']; t0 = MARK[L] - .15; t1 = MARK[L] + (1.15 if k != 'glider' else 2.6); f0 = .0 if t < MARK[1] else min(.05, .012 * (t - MARK[1])); f = f0 + (1 - f0) * (ease(t, t0, t1) if t > t0 else 0); p = place(k, f); p.z += .18 * math.sin(t * 1.7 + a['off']) * (f < .02); a['o'].location = p; out_[k] = p
    q, w, L = cam_at(t); shot(c, q, w, L); bpy.context.view_layer.update(); fr = {}
    for k, p in {**out_, **{'c_' + n: P(*ll) for n, ll in CITY.items()}, **{'e_' + k: a['pts'][-1] for k, a in AC.items()}}.items(): v = world_to_camera_view(s, c, Vector(p)); fr[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 2)]
    TRACK[round(t * FPS)] = fr
if '--track' in sys.argv:   # positions for the labels only, no rendering
    n = math.ceil(MARK[-1] * FPS)
    for f in range(n): run(f / FPS, f / n)
    json.dump([TRACK[f] for f in range(n)], open(os.path.join(HERE, '..', 'src', 'data', 'glide-track.json'), 'w')); print('track', n)
else: render_shots(__file__, {'map': (MARK[-1], run)})
