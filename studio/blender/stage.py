"""The stage for the p-series: a real aircraft close to the camera, the real country underneath. 1 unit = 1 km, true scale."""
import zlib
from earth import *
from models import load, tune, mats_of, SPEC, DIR
from bpy_extras.object_utils import world_to_camera_view
BOX.update(galil=(35.15, 32.55, 35.85, 33.35), center=(34.55, 31.70, 35.30, 32.55), negev=(34.35, 29.35, 35.75, 31.65), nyc=(-74.30, 40.50, -73.72, 41.05))
RW, RH = 1080, 1920
def paint(m, color=None, rough=None, metal=None, coat=None, emit=None, strength=0):
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if color is not None:
        for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
        b.inputs['Base Color'].default_value = (*color, 1)
    for k, v in (('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat)):
        if v is not None:
            for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
            b.inputs[k].default_value = v
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength

# ---------- aircraft, dressed ----------
def _bounds(o): b = np.array([list(q) for q in o.bound_box]); return b.min(0), b.max(0)
def disc(r, blades=2, parent=None):
    """a turning propeller as the eye sees it"""
    m = bpy.data.materials.new('prop'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.03, .03, .035, 1); b.inputs['Roughness'].default_value = .35; c = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Object'], sp.inputs[0]); at = N.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; L.new(sp.outputs[1], at.inputs[0]); L.new(sp.outputs[2], at.inputs[1]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = blades; L.new(at.outputs[0], mu.inputs[0]); co = N.new('ShaderNodeMath'); co.operation = 'COSINE'; L.new(mu.outputs[0], co.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.2; mr.inputs[2].default_value = 1; mr.inputs[3].default_value = .06; mr.inputs[4].default_value = .42; mr.interpolation_type = 'SMOOTHSTEP'; L.new(co.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs['Alpha'])
    V = [(0, 0, 0)] + [(0, r * math.cos(a), r * math.sin(a)) for a in (2 * math.pi * i / 72 for i in range(72))]; o = obj('prop', V, [(0, i + 1, (i + 1) % 72 + 1) for i in range(72)], m, False, parent); o.visible_shadow = False; return o
def jet_flame(r, length, parent, loc, color=(1, .42, .12), core=(.55, .62, 1)):
    """afterburner: soft cone with shock diamonds"""
    m = bpy.data.materials.new('flame'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o_ = N.new('ShaderNodeOutputMaterial'); mix_ = N.new('ShaderNodeMixShader'); e = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeBsdfTransparent'); c = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['UV'], sp.inputs[0]); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], inv.inputs[1]); ps = N.new('ShaderNodeMath'); ps.operation = 'POWER'; ps.inputs[1].default_value = 2.6; L.new(inv.outputs[0], ps.inputs[0])
    r_ = N.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].color = (*core, 1); r_.color_ramp.elements[1].color = (*color, 1); r_.color_ramp.elements[1].position = .45; L.new(sp.outputs[0], r_.inputs[0]); L.new(r_.outputs[0], e.inputs[0]); s_ = N.new('ShaderNodeMath'); s_.operation = 'MULTIPLY_ADD'; s_.inputs[1].default_value = 2 * math.pi * 6; s_.inputs[2].default_value = 0; L.new(sp.outputs[0], s_.inputs[0]); w = N.new('ShaderNodeMath'); w.operation = 'COSINE'; L.new(s_.outputs[0], w.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.2; mr.inputs[2].default_value = 1; mr.inputs[3].default_value = 2.2; mr.inputs[4].default_value = 8; L.new(w.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], e.inputs[1]); fd = N.new('ShaderNodeMapRange'); fd.inputs[1].default_value = 1; fd.inputs[2].default_value = 0; fd.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs[0], fd.inputs[0]); al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; L.new(ps.outputs[0], al.inputs[0]); L.new(fd.outputs[0], al.inputs[1]); L.new(al.outputs[0], mix_.inputs[0]); L.new(t.outputs[0], mix_.inputs[1]); L.new(e.outputs[0], mix_.inputs[2]); L.new(mix_.outputs[0], o_.inputs[0])
    n = 40; R_ = [[(-length * i / n, r * (1 - .55 * (i / n) ** 1.4) * math.cos(a), r * (1 - .55 * (i / n) ** 1.4) * math.sin(a)) for a in (2 * math.pi * j / 32 for j in range(33))] for i in range(n + 1)]; o = loft('flame', R_, m, False, parent, uv=True, closed=False); o.location = loc; o.visible_shadow = False; return o
def contrail(parent, loc, length, r0, r1, alpha=.75):
    m = bpy.data.materials.new('trail'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.95, .96, 1, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Emission Color'].default_value = (.8, .88, 1, 1); b.inputs['Emission Strength'].default_value = .9; lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; c = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['UV'], sp.inputs[0]); f = N.new('ShaderNodeMapRange'); f.inputs[1].default_value = .10; f.inputs[2].default_value = .42; L.new(sp.outputs[0], f.inputs[0]); g = N.new('ShaderNodeMapRange'); g.inputs[1].default_value = 1; g.inputs[2].default_value = .4; L.new(sp.outputs[0], g.inputs[0]); inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], inv.inputs[1]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3 / max(r1, 1e-6); n.inputs['Detail'].default_value = 5; L.new(c.outputs['Object'], n.inputs[0]); x = None
    for q in (inv.outputs[0], f.outputs[0], g.outputs[0], n.outputs[0]):
        if x is None: x = q; continue
        k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L.new(x, k.inputs[0]); L.new(q, k.inputs[1]); x = k.outputs[0]
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.use_clamp = True; k.inputs[1].default_value = alpha * 2.6; L.new(x, k.inputs[0]); L.new(k.outputs[0], b.inputs['Alpha']); K = 60
    R_ = [[(-length * (i / K) ** 1.7, (r0 + (r1 - r0) * (i / K) ** .8) * math.cos(a), (r0 + (r1 - r0) * (i / K) ** .8) * math.sin(a)) for a in (2 * math.pi * j / 20 for j in range(21))] for i in range(K + 1)]; o = loft('trail', R_, m, False, parent, uv=True, closed=False); o.location = loc; o.visible_shadow = False; return o
def craft(kind, scale=.001, flame=True):
    """model in metres inside a root scaled to km; returns the root"""
    root, M = load(kind)
    if kind == 'c172':
        for o in list(M):
            lo, hi = _bounds(o)
            if lo[0] > 3.3 and hi[2] - lo[2] > 1.2 and hi[0] - lo[0] < .5: M.remove(o); bpy.data.objects.remove(o); continue
        p = disc(.95, 2, root); p.location = (3.98, 0, -.12); root['prop'] = p; tune(M, rough=.28, coat=.6)
    elif kind == 'b737':
        for o in list(M):
            lo, hi = _bounds(o)
            if o.name.startswith('Component#13') or hi[2] < -3.7 and lo[2] < -4.7 and (hi[0] < 1.7 or lo[0] > 7) and max(hi - lo) < 3.5: M.remove(o); bpy.data.objects.remove(o)
        white, navy, teal = (.82, .83, .85), (.012, .035, .11), (.0, .30, .42)
        for o in M:
            for i, m in enumerate(o.data.materials):
                if not m: continue
                n = m.name.split('.')[0].strip('<>'); tail = _bounds(o)[0][2] > -2.6 and _bounds(o)[1][0] < -2; c_ = None
                if n in ('Material24', 'Material27'): c_ = navy if tail and _bounds(o)[0][0] > -11 or n == 'Material27' else white
                elif n == 'Color_000': c_ = white
                elif n == 'Material9': c_ = teal if tail else white
                elif n in ('Material10', 'Material8', 'Color_A06'): c_ = navy if tail else white
                elif n == 'Material28': c_ = (.75, .77, .8) if tail else white
                if c_: q = m.copy(); q.name = f'{n}-{"t" if tail else "b"}'; o.data.materials[i] = q; paint(q, c_, .25, 0, .7)
                elif 'Glass' in n or n in ('Color_009',): paint(m, (.01, .012, .016), .08, 0, 1)
                elif n in ('0131_Silver', 'Silver', 'aeroflot-silver'): paint(m, (.75, .76, .78), .22, .9)
    elif kind == 'sr71':
        for m in mats_of(M).values():
            b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value = .0
            for l in list(b.inputs['Metallic'].links) + list(b.inputs['Roughness'].links): m.node_tree.links.remove(l)
            b.inputs['Roughness'].default_value = .38; b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .25
        E = [o for o in M if o.name.startswith('dvig') and 'stv' not in o.name]
        if flame:
            for y in sorted({round(sum(_bounds(o)[k][1] for k in (0, 1)) / 2, 1) for o in E}): zc = np.mean([sum(_bounds(o)[k][2] for k in (0, 1)) / 2 for o in E]); xb = min(_bounds(o)[0][0] for o in E); jet_flame(.62, 15, root, (xb + .6, y, zc))
    elif kind == 'iss':
        for o in list(M):   # the model's array masts are double skins that flicker: slim solid ones instead
            if len(o.data.polygons) == 64 and o.dimensions.y > 60 or len(o.data.polygons) == 64 and max(o.dimensions) > 60:
                lo, hi = _bounds(o); c, h = (lo + hi) / 2, (hi - lo) / 2; h = np.where(h > 20, h, .16); V = [tuple(c + h * np.array(q)) for q in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]; me = bpy.data.meshes.new('mast'); me.from_pydata(V, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(o.data.materials[0]); o.data = me
        solar = mat('solar', (.02, .035, .16), .42, 0, coat=.25, emit=.35, emit_color=(.05, .08, .38)); nt = solar.node_tree; N, L = nt.nodes, nt.links; c = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1; br.inputs['Color1'].default_value = (.045, .085, .42, 1); br.inputs['Color2'].default_value = (.10, .075, .34, 1); br.inputs['Mortar'].default_value = (.85, .58, .26, 1); br.inputs['Mortar Size'].default_value = .06; br.offset = 0; br.inputs['Brick Width'].default_value = 1.1; br.inputs['Row Height'].default_value = .55; L.new(c.outputs['Object'], br.inputs[0]); L.new(br.outputs[0], N['Principled BSDF'].inputs['Base Color']); foil = mat('foil', (.80, .62, .34), .35, .8, bump=.3, bump_scale=3); white = mat('mod', (.78, .79, .80), .45, .1, bump=.12, bump_scale=2); grey = mat('truss', (.55, .56, .58), .35, .7); rad = mat('rad', (.86, .87, .88), .5)
        for o in M:
            lo, hi = _bounds(o); d = sorted(hi - lo); flat = d[0] < .12 * d[1]; far = abs((lo + hi)[0] / 2) > 18
            o.data.materials.clear(); o.data.materials.append(solar if d[2] > 9 and flat and far else rad if d[2] > 7 and flat else grey if far else foil if d[2] < 5 and zlib.crc32(o.name.encode()) % 7 == 0 else white)
    elif kind in ('mig25', 'concorde', 'x15'): tune(M, rough=.4, metal=0, coat=.2)
    root.scale = (scale,) * 3; return root
def fly(o, loc, heading=0, pitch=0, roll=0):
    """compass heading; pitch and right roll in degrees"""
    o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix.Rotation(math.radians(90 - heading), 3, 'Z').to_quaternion() @ Matrix.Rotation(math.radians(-pitch), 3, 'Y').to_quaternion() @ Matrix.Rotation(math.radians(roll), 3, 'X').to_quaternion()

# ---------- clouds ----------
CLOUDS = []
def cloud(name, loc, width, parent=None, sun_col=(1, .93, .82), k=(1.5, .5, .55), sky_col=(.42, .56, .80), flip=False, haze=0.0, haze_col=(.5, .64, .85), alpha=1.0):
    """a relightable cloud card that always faces the camera; k = strength of sun, back light, sky"""
    m = bpy.data.materials.new('cl'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); im = bpy.data.images.load(os.path.join(HERE, 'tex', 'clouds', name + '.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; t = N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'; sp = N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0], sp.inputs[0]); acc = None; V = []
    for i, c in enumerate((sun_col, sun_col, sky_col)):
        p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 2; L.new(sp.outputs[i], p.inputs[0]); v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = [q * k[i] for q in c]; L.new(p.outputs[0], v.inputs['Scale']); V.append(v)
        if acc is None: acc = v.outputs[0]
        else: a = N.new('ShaderNodeVectorMath'); a.operation = 'ADD'; L.new(acc, a.inputs[0]); L.new(v.outputs[0], a.inputs[1]); acc = a.outputs[0]
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = haze; L.new(acc, mx.inputs[6]); mx.inputs[7].default_value = (*haze_col, 1); e = N.new('ShaderNodeEmission'); L.new(mx.outputs[2], e.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; al.inputs[1].default_value = alpha; L.new(t.outputs[1], al.inputs[0]); L.new(al.outputs[0], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(e.outputs[0], ms.inputs[2]); o_ = N.new('ShaderNodeOutputMaterial'); L.new(ms.outputs[0], o_.inputs[0]); m.cycles.emission_sampling = 'NONE'
    h = width * im.size[1] / im.size[0]; w = -width if flip else width; o = obj('cloud', [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m, False, parent, [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = loc; o.visible_shadow = False; o.visible_diffuse = False; o['lights'] = 1; CLOUDS.append((o, V, al, mx)); return CLOUDS[-1]
def face(cam):
    """turn every card to the camera, upright"""
    for o, *_ in CLOUDS:
        w = o.matrix_world.translation; d = cam.location - w; q = d.to_track_quat('Z', 'Y'); f = Vector((d.x, d.y, 0)).normalized() if abs(d.z) < 3 * math.hypot(d.x, d.y) else None
        if f: n = d.normalized(); x = Vector((0, 0, 1)).cross(n).normalized(); y = n.cross(x); q = Matrix((x, y, n)).transposed().to_quaternion()
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q

# ---------- the stage ----------
class Stage:
    def __init__(s, lat, lon, patch=None, sun=(30, 250), exag=1.6, haze=.6, power=6.0, sky=1.6, veil=.9, exposure=.45, spp=4, look='AgX - Punchy', sun_k=1.5, sun_col=(1, .95, .86), region=True, base='israel', step=2):
        CLOUDS.clear(); s.scene = reset(spp, 3, exposure=exposure, look=look); r = s.scene.render; r.resolution_x, r.resolution_y = RW, RH; s.scene.cycles.transparent_max_bounces = 28; s.at = Atmosphere(sun[0], haze, power, sky=sky); s.E = Earth(lat, lon, exag); s.ground = empty('ground'); s.names = []
        def put(name, step, hole, lift=0.0):
            o, m = s.E.mesh(name, step, hole, drop=-lift); o.parent = s.ground; s.at.veil(m, veil); s.names.append(name)
        g = .012
        if patch: put(patch, 1 if patch != 'negev' else 2, None, .012); b = BOX[patch]
        if base: put(base, step, (b[0] + g, b[1] + g, b[2] - g, b[3] - g) if patch and base != patch else None, .006); B_ = BOX[base]
        if region: put('levant', 1, (B_[0] + .05, B_[1] + .05, B_[2] - .05, B_[3] - .05))
        s.sun = sun_dir(sun[0], sun[1], power * sun_k, sun_col); s.cam = camera(35); s.cam.data.clip_start = .0004; s.cam.data.clip_end = 5000; s.track = {}
    def light(s, root, fill=1.6, rim=5.0, rim_dir=(28, 60), fill_dir=(12, 200), rim_col=(1, .93, .84), fill_col=(.62, .78, 1)):
        """two extra suns that only the aircraft sees: a cool fill and a warm edge light (elevation, compass direction they stand in)"""
        c = bpy.data.collections.new('lit'); 
        for o in root.children_recursive:
            if o.type == 'MESH': c.objects.link(o)
        for (e, a), p, col in ((fill_dir, fill, fill_col), (rim_dir, rim, rim_col)):
            if p: o = sun_dir(e, a, p, col, .1); o.light_linking.receiver_collection = c; o.light_linking.blocker_collection = c
    def look(s, loc, target, lens=35, roll=0, focus=None, blur=0.0):
        """blur: size of the out-of-focus disc for the far background, in pixels"""
        shot(s.cam, loc, target, lens, roll); d = s.cam.data.dof
        if focus and blur: d.use_dof = True; d.focus_distance = focus; ap = blur * focus / (RH * lens / 36); d.aperture_fstop = lens * 1e-3 / max(ap, 1e-12)
        else: d.use_dof = False
        s.at.altitude(s.cam); bpy.context.view_layer.update(); face(s.cam)
    def mark(s, key, p):
        """remember where a point falls on the screen, for the labels"""
        v = world_to_camera_view(s.scene, s.cam, Vector(p)); s.track.setdefault(key, []).append([round(v.x, 4), round(1 - v.y, 4), round(v.z, 4)])

# ---------- running ----------
def seconds(id_):
    """length of every narration line on screen, by the same rule as src/lib/timeline.ts"""
    d = json.load(open(os.path.join(HERE, '..', 'src', 'data', 'durations.json')))[id_]; f, m = 0, []
    for i, x in enumerate(d): m.append(f / 24); f = (2 if i == 0 else f) + math.ceil(x * 24) + (26 if i == len(d) - 1 else 3)
    m.append(f / 24); return [b - a for a, b in zip(m, m[1:])]
def run(file, shots):
    """shots: {name: (seconds, build)}; build() makes the scene and returns (stage, frame(t, u)).
    python pN.py [shot[:u1,u2]] ... [--draft] [--track]   REV=1 renders from the end, HALF=a,b every second frame, PCT=50 draft size, RES=80 full render at 80% size (a third faster)"""
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; d = '--draft' in sys.argv; base = os.environ.get('OUT', os.path.join(HERE, '..', 'out', '3d', os.path.splitext(os.path.basename(file))[0]))
    for n, (sec, build) in shots.items():
        want = [a for a in args if a.split(':')[0] == n]
        if args and not want: continue
        N = max(1, math.ceil(sec * FPS)); st, fn = build(); s = bpy.context.scene; r = s.render; frames = list(range(N)); folder = os.path.join(base, n + ('-draft' if d else '')); os.makedirs(folder, exist_ok=True)
        r.resolution_percentage = int(os.environ.get('PCT', 50) if d else os.environ.get('RES', 100))
        if '--track' in sys.argv or not (want and ':' in want[0]):
            st.track = {}
            for f in frames: fn(f / FPS, f / max(1, N - 1))
            to = os.path.join(HERE, '..', 'src', 'data', 'track'); os.makedirs(to, exist_ok=True); json.dump(st.track, open(f"{to}/{os.path.splitext(os.path.basename(file))[0]}-{n}.json", 'w'), separators=(',', ':'))
            if '--track' in sys.argv: print('TRACK', n, N, list(st.track), flush=True); continue
        if want and ':' in want[0]: frames = [min(N - 1, int(float(x) * (N - 1))) for x in want[0].split(':')[1].split(',')]
        elif n in os.environ.get('HALF', '').split(','): frames = sorted(set(range(0, N, 2)) | {N - 1})
        for f in (frames[::-1] if os.environ.get('REV') else frames):
            p = os.path.join(folder, f'{f:04d}.jpg')
            if not d and os.path.exists(p) and os.path.getsize(p) > 5000 and '--force' not in sys.argv: continue
            s.frame_set(f); fn(f / FPS, f / max(1, N - 1)); r.filepath = p; import time; t0 = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', n, f, round(time.time() - t0, 1), flush=True)
        if not d and not (want and ':' in want[0]): open(os.path.join(folder, 'done'), 'w').write(str(N))
        print('SHOT', n, N, 'frames', flush=True)
