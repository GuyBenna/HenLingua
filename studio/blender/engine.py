"""A turbofan of the 737's size, built part by part so it can be cut open: fan at x=0, intake towards +X, metres. Plus birds and feathers."""
from stage import *
import random
from models import DIR
def turn(name, prof, m, parent=None, a0=0.0, a1=360.0, seg=96, cap=None):
    """revolve a closed (x, r) outline from angle a0 to a1 (0 = up, 90 = +Y); cut faces get their own material"""
    full = a1 - a0 >= 359.9; n = seg if full else max(8, int(seg * (a1 - a0) / 360)); A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n if full else n + 1)]; k = len(prof); V = [(x, r * math.sin(a), r * math.cos(a)) for a in A for x, r in prof]
    F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % len(A)) * k + (j + 1) % k, ((i + 1) % len(A)) * k + j) for i in range(n) for j in range(k)]; o = obj(name, V, F, m, True, parent)
    if not full:
        for q, i in enumerate((0, len(A) - 1)): obj(name + 'c', [V[i * k + j] for j in range(k)], [tuple(range(k)) if q else tuple(range(k))[::-1]], cap or m, False, parent)
    return o
def blades(name, n, x, r0, r1, chord, twist, m, parent=None, thick=.012, lean=0.0, sweep=0.0, steps=8, a0=None, a1=None):
    """a ring of blades as one mesh; twist = (root, tip) degrees from the axis"""
    V, F = [], []
    for b in range(n):
        th = 2 * math.pi * b / n
        if a0 is not None and not (a0 <= math.degrees(th) % 360 <= a1): continue
        k0 = len(V)
        for s in range(steps + 1):
            f = s / steps; r = r0 + (r1 - r0) * f; c = chord[0] + (chord[1] - chord[0]) * f + .10 * chord[1] * math.sin(math.pi * f); tw = math.radians(twist[0] + (twist[1] - twist[0]) * f); sw = sweep * math.sin(math.pi * f) - sweep * .6 * f * f; P = []
            for u, w in ((-.5, 0), (-.2, .5), (.15, .55), (.5, 0), (.15, -.35), (-.2, -.30)): ca = .10 * c * math.cos(math.pi * u); dx = u * c * math.cos(tw) - (w * thick + ca) * math.sin(tw); dt = u * c * math.sin(tw) + (w * thick + ca) * math.cos(tw); P.append((x - dx + sw, dt / r + lean * f))
            V += [(px, r * math.sin(th + q), r * math.cos(th + q)) for px, q in P]
        for s in range(steps):
            for j in range(6): F.append((k0 + s * 6 + j, k0 + s * 6 + (j + 1) % 6, k0 + (s + 1) * 6 + (j + 1) % 6, k0 + (s + 1) * 6 + j))
        F.append(tuple(k0 + steps * 6 + j for j in range(6)))
    return obj(name, V, F, m, True, parent, sharp=50)
def spiral(parent, m):
    """the white swirl on the spinner, so people see it turns"""
    P = []; n = 60
    for i in range(n + 1): f = i / n; a = 2 * math.pi * 1.15 * f; r = .015 + .165 * f; x = spin_x(r) + .003; w = .010 + .030 * f; P.append([(spin_x(max(.004, r - w)) + .003, (r - w) * math.sin(a), (r - w) * math.cos(a)), (x, r * math.sin(a), r * math.cos(a))])
    return obj('swirl', [q for p in P for q in p], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m, True, parent)
def spin_x(r): return .06 + .34 * (1 - (r / .225) ** 1.35)
def turbofan(parent=None, cut=None, inside=True, paint=(.82, .83, .85)):
    """cut = (from, to) degrees that are left standing; None = whole. Returns dict(root, spool) where spool turns about X"""
    a0, a1 = cut or (0, 360); root = empty('turbofan', parent=parent); spool = empty('spool', parent=root); white = mat('nac', paint, .22, coat=.8); lip = mat('lip', (.90, .91, .93), .07, 1.0); liner = mat('liner', (.17, .18, .20), .5, .3, bump=.10, bump_scale=240); red = mat('cutface', (.62, .035, .02), .42, coat=.3); ti = mat('fanb', (.10, .105, .115), .20, .85, coat=.35); disk = mat('disk', (.035, .036, .04), .3, .3, coat=.5); steel = mat('steel', (.55, .56, .58), .24, 1.0); warm = mat('warm', (.50, .36, .22), .3, 1.0); dark = mat('coredark', (.16, .15, .14), .4, .9); sw = mat('swirlm', (.92, .92, .92), .4)
    turn('lip', [(.82, .752), (.90, .757), (.955, .776), (.975, .800), (.965, .826), (.92, .856), (.82, .896), (.80, .890), (.80, .762)], lip, root, a0, a1, 120, red)
    turn('nacelle', [(.80, .890), (.62, .935), (.35, .980), (0, 1.005), (-.5, 1.010), (-1.0, .985), (-1.6, .915), (-2.05, .835), (-2.05, .815), (-1.6, .835), (-1.0, .850), (-.45, .835), (-.20, .800), (.14, .790), (.45, .762), (.80, .752)], white, root, a0, a1, 120, red)
    turn('linerf', [(.79, .750), (.45, .759), (.16, .787), (.16, .784), (.45, .756), (.79, .747)], liner, root, a0, a1, 96, red); turn('linerb', [(-.21, .798), (-.45, .833), (-1.0, .848), (-1.6, .833), (-1.6, .829), (-1.0, .844), (-.45, .829), (-.21, .794)], liner, root, a0, a1, 96, red)
    # spinner and fan
    turn('spin', [(.40, 0.0001)] + [(spin_x(.225 * i / 14), .225 * i / 14) for i in range(1, 15)] + [(-.12, .238), (-.12, .001)], disk, spool, seg=64); spiral(spool, sw); blades('fan', 24, -.02, .222, .778, (.17, .30), (22, 62), ti, spool, .020, .05, .06, 12)
    ring_ = lambda nm, x0, x1, r0, r1, m, par=root, cp=red: turn(nm, [(x0, r0), (x0, r1), (x1, r1), (x1, r0)], m, par, a0, a1, 72, cp)
    ogv = blades('ogv', 44, -.62, .485, .845, (.16, .15), (8, 4), steel, root, .010, steps=4, a0=a0 if cut else None, a1=a1 if cut else None)
    # the core: a splitter lip, a casing, and everything it hides
    turn('core', [(-.26, .418), (-.30, .432), (-.45, .468), (-.8, .505), (-1.2, .505), (-1.7, .455), (-2.2, .390), (-2.62, .338), (-2.62, .322), (-2.2, .365), (-1.7, .425), (-1.2, .470), (-.8, .470), (-.5, .440), (-.36, .412), (-.28, .408)], white, root, a0, a1, 96, red)
    turn('cone', [(-2.35, .235), (-2.7, .200), (-3.05, .110), (-3.22, .012), (-3.22, .001), (-2.35, .001)], warm, root, seg=64); turn('tailp', [(-2.60, .336), (-2.95, .300), (-2.95, .292), (-2.60, .322)], warm, root, a0, a1, 72, red)
    if inside:
        for i in range(3): x = -.40 - .105 * i; blades(f'lpc{i}', 60, x, .27, .405 - .020 * i, (.045, .045), (28, 50), steel, spool, .005, steps=3); blades(f'lpv{i}', 60, x - .052, .27, .400 - .020 * i, (.035, .035), (-20, -20), dark, root, .004, steps=2, a0=a0 if cut else None, a1=a1 if cut else None)
        turn('drum1', [(-.13, .22), (-.36, .262), (-.72, .268), (-.80, .22), (-.80, .001), (-.13, .001)], dark, spool, seg=64)
        for i in range(9): x = -.86 - .062 * i; r0 = .190 + .010 * i; r1 = .315 - .010 * i; blades(f'hpc{i}', 64, x, r0, r1, (.030, .030), (35, 52), steel, spool, .004, steps=2); blades(f'hpv{i}', 60, x - .031, r0, r1, (.022, .022), (-18, -18), dark, root, .003, steps=1, a0=a0 if cut else None, a1=a1 if cut else None)
        turn('drum2', [(-.82, .175), (-1.40, .268), (-1.42, .05), (-.82, .05)], dark, spool, seg=64); turn('casing', [(-.80, .335), (-1.10, .305), (-1.40, .270), (-1.46, .345), (-1.70, .360), (-1.95, .345), (-2.30, .322), (-2.30, .332), (-1.95, .357), (-1.70, .374), (-1.44, .360), (-1.39, .285), (-1.10, .318), (-.80, .348)], steel, root, a0, a1, 72, red)
        fire = mat('fire', (1, .30, .05), .6, emit=9, emit_color=(1, .28, .04)); ring_('comb', -1.47, -1.66, .245, .325, fire, cp=fire); ring_('combo', -1.45, -1.70, .328, .338, warm); ring_('combi', -1.45, -1.70, .232, .242, warm)
        for i, (x, r0, r1) in enumerate(((-1.76, .235, .315), (-1.88, .22, .320), (-1.98, .21, .322), (-2.08, .205, .320), (-2.18, .20, .318), (-2.27, .20, .314))): blades(f'tur{i}', 70, x, r0, r1, (.042, .042), (-30, -52), warm, spool, .006, steps=2)
        turn('drum3', [(-1.70, .22), (-2.30, .195), (-2.34, .001), (-1.70, .001)], dark, spool, seg=64); turn('shaft', [(-.8, .062), (-2.3, .062), (-2.3, .001), (-.8, .001)], steel, spool, seg=32)
    return dict(root=root, spool=spool, ogv=ogv)

# ---------- birds ----------
def birds(n=16, brown=0.0):
    """flight poses baked to plain meshes: nose +X, wing span about 2 m. Give an object poses[i].data to flap it."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{DIR}/30203bf3.glb'); new = [o for o in bpy.data.objects if o not in before]; b = next(o for o in new if o.type == 'MESH' and len(o.data.vertices) > 1000); sc = bpy.context.scene; r = bpy.data.actions[-1].frame_range; f0 = sc.frame_current; M = []
    for i in range(n):
        x = r[0] + (r[1] - r[0]) * i / n; sc.frame_set(int(x), subframe=x % 1); e = b.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); me.transform(e.matrix_world); M.append(me)
    A = np.vstack([[v.co for v in m.vertices] for m in M]); c = (A.min(0) + A.max(0)) / 2; k = 2.05 / np.ptp(A[:, 1])
    for m in M: m.transform(Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-Vector(c))); m.shade_smooth()
    if brown:
        for m in {m for me in M for m in me.materials}:
            nt = m.node_tree; b_ = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); l = b_.inputs['Base Color'].links
            if l: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = brown; nt.links.new(l[0].from_socket, x.inputs[6]); x.inputs[7].default_value = (.26, .16, .085, 1); nt.links.new(x.outputs[2], b_.inputs['Base Color'])
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    sc.frame_set(f0); return M
def bird(poses, parent=None, scale=1.0): o = add(bpy.data.objects.new('bird', poses[0]), parent); o.scale = (scale,) * 3; return o
def flap(o, poses, phase): o.data = poses[int(phase % 1 * len(poses))]
def feather_mesh(m, L=.16):
    """a small curved feather"""
    V, F, n = [], [], 10
    for i in range(n + 1): f = i / n; w = L * .17 * math.sin(math.pi * min(1, f * 1.02)) ** .6 * (1 - .25 * f); x = L * (f - .5); z = L * .18 * (f - .5) ** 2; V += [(x, -w, z + w * .3), (x, 0, z), (x, w, z + w * .3)]
    for i in range(n): F += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4)]
    me = bpy.data.meshes.new('feather'); me.from_pydata(V, [], F); me.shade_smooth(); me.materials.append(m); return me
