"""Everything in the 3D scenes is built here from code: aircraft, people, materials, camera helpers."""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Euler
W, H = 720, 1280
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- scene ----------
def reset(samples=7, bounces=3, exposure=0.0, look=os.environ.get('LOOK','AgX - Medium High Contrast'), motion_blur=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_quality = os.environ.get('DQ', 'BALANCED'); c.denoising_prefilter = os.environ.get('DP', 'FAST'); c.samples = int(os.environ.get('SPP', samples))
    c.max_bounces = bounces + 1; c.diffuse_bounces = bounces - 1; s.render.threads_mode = 'FIXED' if os.environ.get('THREADS') else 'AUTO'; s.render.threads = int(os.environ.get('THREADS', 4)); c.glossy_bounces = bounces; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.volume_bounces = 0
    c.use_light_tree = os.environ.get('LT', '0') == '1'; c.max_bounces = int(os.environ.get('MB', c.max_bounces)); c.glossy_bounces = min(c.glossy_bounces, c.max_bounces); c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.blur_glossy = 1
    r = s.render; r.resolution_x, r.resolution_y = W, H; r.fps = FPS; r.use_persistent_data = True; r.use_motion_blur = motion_blur; r.motion_blur_shutter = .4
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
    s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = exposure
    try: s.view_settings.look = look
    except TypeError: pass
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True
    return s
def world_color(c, strength=1.0):
    b = bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = strength
def world_gradient(stops, strength=1.0, cam_stops=None):
    """Vertical sky: stops = [(position 0..1 where .5 is the horizon, rgb)]"""
    nt = bpy.context.scene.world.node_tree; N = nt.nodes; g = N.new('ShaderNodeTexCoord'); m = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'
    while len(r.color_ramp.elements) < len(stops): r.color_ramp.elements.new(.5)
    for e, (p, c) in zip(r.color_ramp.elements, stops): e.position = p; e.color = (*c, 1)
    nt.links.new(g.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = strength
def sun(rot, energy=4, angle=.02, color=(1, .95, .86)):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = energy; l.angle = angle; l.color = color; o = add(bpy.data.objects.new('sun', l)); o.rotation_euler = [math.radians(a) for a in rot]; return o
def area(loc, look, size=2, energy=100, color=(1, 1, 1), size_y=None):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = energy; l.size = size; l.color = color
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = add(bpy.data.objects.new('area', l)); o.location = loc; aim(o, look); return o
def spot(loc, look, energy=500, angle=40, color=(1, 1, 1), blend=.6, radius=.1):
    l = bpy.data.lights.new('spot', 'SPOT'); l.energy = energy; l.spot_size = math.radians(angle); l.spot_blend = blend; l.color = color; l.shadow_soft_size = radius
    o = add(bpy.data.objects.new('spot', l)); o.location = loc; aim(o, look); return o
def add(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(name='e', loc=(0, 0, 0), parent=None):
    o = add(bpy.data.objects.new(name, None), parent); o.location = loc; return o
def aim(o, target, roll=0):
    d = Vector(target) - o.location; q = d.to_track_quat('-Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
def camera(lens=50):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = 36; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = 100000; o = add(bpy.data.objects.new('cam', c)); bpy.context.scene.camera = o; return o
def shot(cam, loc, target, lens=None, roll=0, focus=None, fstop=2.8, shake=0, t=0):
    if shake: loc = Vector(loc) + Vector((math.sin(t * 31) + math.sin(t * 17.3), math.cos(t * 27) + math.sin(t * 13.1), math.sin(t * 23.7) + math.cos(t * 37))) * shake
    cam.location = loc; aim(cam, target, roll)
    if lens: cam.data.lens = lens
    if focus is not None: cam.data.dof.use_dof = True; cam.data.dof.focus_distance = focus; cam.data.dof.aperture_fstop = fstop
    else: cam.data.dof.use_dof = False

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t, a=0.0, b=1.0): t = clamp((t - a) / (b - a)); return t * t * t * (t * (t * 6 - 15) + 10)
def out(t, a=0.0, b=1.0): t = clamp((t - a) / (b - a)); return 1 - (1 - t) ** 3
def mix(a, b, t): return Vector(a).lerp(Vector(b), t) if hasattr(a, '__len__') else a + (b - a) * t

# ---------- materials ----------
def mat(name, color=(.8, .8, .8), rough=.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, ior=1.45, bump=0.0, bump_scale=60, tex=None, rough_tex=None, noise=0.0, noise_scale=8, emit_color=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*color, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .08; I['Transmission Weight'].default_value = trans; I['Alpha'].default_value = alpha
    if emit: I['Emission Color'].default_value = (*(emit_color or color), 1); I['Emission Strength'].default_value = emit
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex, check_existing=True); t.interpolation = 'Cubic'; nt.links.new(t.outputs[0], I['Base Color'])
    if rough_tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(rough_tex, check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; nt.links.new(t.outputs[0], I['Roughness'])
    if noise:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = noise_scale; n.inputs['Detail'].default_value = 5; c = nt.nodes.new('ShaderNodeTexCoord'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = max(0, rough - noise); mr.inputs[4].default_value = min(1, rough + noise)
        nt.links.new(c.outputs['Object'], n.inputs[0]); nt.links.new(n.outputs[0], mr.inputs[0])
        if not rough_tex: nt.links.new(mr.outputs[0], I['Roughness'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump_scale; n.inputs['Detail'].default_value = 4; c = nt.nodes.new('ShaderNodeTexCoord'); bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = bump; nt.links.new(c.outputs['Object'], n.inputs[0]); nt.links.new(n.outputs[0], bm.inputs['Height']); nt.links.new(bm.outputs[0], I['Normal'])
    return m
def glass(name='glass', color=(.9, .97, 1), alpha=.18, rough=.03): return mat(name, color, rough, alpha=alpha, coat=1)

def smoke_mat(name='smoke', color=(.4, .41, .43), k=.5):
    """Soft-edged puff: opaque in the middle, gone at the rim."""
    m = mat(name, color, 1); nt = m.node_tree; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 2.4; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 5; c = nt.nodes.new('ShaderNodeTexCoord'); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; z = nt.nodes.new('ShaderNodeMath'); z.operation = 'MULTIPLY'; z.inputs[1].default_value = k * 2
    L = nt.links; L.new(lw.outputs['Facing'], inv.inputs[1]); L.new(inv.outputs[0], p.inputs[0]); L.new(c.outputs['Object'], n.inputs[0]); L.new(p.outputs[0], q.inputs[0]); L.new(n.outputs[0], q.inputs[1]); L.new(q.outputs[0], z.inputs[0]); L.new(z.outputs[0], nt.nodes['Principled BSDF'].inputs['Alpha']); return m

# ---------- geometry ----------
def obj(name, verts, faces, material=None, smooth=True, parent=None, uvs=None, sharp=35):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate()
    if uvs:
        u = me.uv_layers.new(name='uv')
        for p in me.polygons:
            for li in p.loop_indices: u.data[li].uv = uvs[me.loops[li].vertex_index]
    o = add(bpy.data.objects.new(name, me), parent)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp))
    if material: me.materials.append(material)
    return o
def loft(name, rings, material=None, caps=True, parent=None, uv=False, sharp=35, closed=True):
    n = len(rings[0]); V = [v for r in rings for v in r]; F = []; k = n if closed else n - 1
    for i in range(len(rings) - 1):
        for j in range(k): a, b = i * n + j, i * n + (j + 1) % n; F.append((a, b, b + n, a + n))
    if caps and closed: F.append(tuple(range(n))[::-1]); F.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    U = [(i / (len(rings) - 1), j / (n - 1)) for i in range(len(rings)) for j in range(n)] if uv else None
    return obj(name, V, F, material, parent=parent, uvs=U, sharp=sharp)
def lathe(name, profile, material=None, seg=64, axis='X', parent=None, sharp=30, caps=False):
    """profile: [(distance along axis, radius)]"""
    R = []
    for x, r in profile: R.append([((x, r * math.cos(a), r * math.sin(a)) if axis == 'X' else (r * math.cos(a), r * math.sin(a), x)) for a in (2 * math.pi * j / seg for j in range(seg))])
    return loft(name, R, material, caps, parent, sharp=sharp)
def box(name, size, loc=(0, 0, 0), material=None, bevel=0.0, parent=None, rot=(0, 0, 0), seg=3):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=.5, affect='EDGES')
    bm.to_mesh(me); bm.free(); o = add(bpy.data.objects.new(name, me), parent); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40))
    if material: me.materials.append(material)
    return o
def cyl(name, r, depth, loc=(0, 0, 0), material=None, rot=(0, 0, 0), parent=None, seg=40, bevel=0.0, r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.is_boundary or len([f for f in e.link_faces if len(f.verts) > 4])], offset=bevel, segments=3, profile=.5, affect='EDGES')
    bm.to_mesh(me); bm.free(); o = add(bpy.data.objects.new(name, me), parent); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35))
    if material: me.materials.append(material)
    return o
def ball(name, r, loc=(0, 0, 0), material=None, scale=(1, 1, 1), parent=None, seg=32):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); bm.to_mesh(me); bm.free(); o = add(bpy.data.objects.new(name, me), parent); o.location = loc; o.scale = scale; me.shade_smooth()
    if material: me.materials.append(material)
    return o
def tube(name, pts, r, material=None, parent=None, cyclic=False, res=6):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyclic
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = add(bpy.data.objects.new(name, c), parent)
    if material: c.materials.append(material)
    return o
def plane(name, sx, sy, loc=(0, 0, 0), material=None, rot=(0, 0, 0), parent=None):
    o = obj(name, [(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)], [(0, 1, 2, 3)], material, False, parent, [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
def boolean(o, cutter, op='DIFFERENCE', apply=True, keep=False):
    m = o.modifiers.new('b', 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'
    if apply:
        bpy.context.view_layer.objects.active = o; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
        if not keep: bpy.data.objects.remove(cutter)
    return o
def naca(t, n=14):
    """closed airfoil outline, chord 0..1, leading edge at 0"""
    f = lambda x: 5 * t * (.2969 * math.sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4); xs = [.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]
    return [(x, f(x)) for x in xs[::-1]] + [(x, -f(x)) for x in xs[1:-1]]
def wing(name, stations, material=None, parent=None, vertical=False, mirror=True, uv=False):
    """stations: [(span y, leading edge x (aft is +), z, chord, thickness, twist deg)]; the nose points to -X."""
    out_ = []
    for sgn in ((1, -1) if mirror and not vertical else (1,)):
        R = []
        for y, x, z, c, t, tw in stations:
            a = math.radians(tw); ring = []
            for u, v in naca(t):
                px, pz = (u - .3) * c, v * c; qx, qz = px * math.cos(a) + pz * math.sin(a), pz * math.cos(a) - px * math.sin(a); X = x + .3 * c + qx
                ring.append((X, qz, y + z) if vertical else (X, sgn * y, z + qz))
            R.append(ring)
        out_.append(loft(name, R, material, True, parent, sharp=50))
    return out_
def ring(x, w, h, z=0, n=48, p=2.0, y=0, flat=0.0):
    """super-ellipse cross-section at x"""
    r = []
    for j in range(n):
        a = 2 * math.pi * j / n; c, s = math.cos(a), math.sin(a); yy = w * math.copysign(abs(c) ** (2 / p), c); zz = h * math.copysign(abs(s) ** (2 / p), s)
        if flat and zz < 0: zz *= 1 - flat
        r.append((x, y + yy, z + zz))
    return r
def interp(table, x):
    if x <= table[0][0]: return table[0][1:]
    for a, b in zip(table, table[1:]):
        if x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t) if len(a) > 9 else t; return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return table[-1][1:]
def smooth_table(table, xs):
    """Catmull-Rom through a station table so lofted bodies have no kinks."""
    T = table; res = []
    for x in xs:
        i = max(0, min(len(T) - 2, next((k for k in range(len(T) - 1) if x <= T[k + 1][0]), len(T) - 2))); p0, p1, p2, p3 = T[max(0, i - 1)], T[i], T[i + 1], T[min(len(T) - 1, i + 2)]; h = p2[0] - p1[0]; t = (x - p1[0]) / h; v = []
        for k in range(1, len(p1)):
            m1 = (p2[k] - p0[k]) / (p2[0] - p0[0]) * h if p2[0] != p0[0] else 0; m2 = (p3[k] - p1[k]) / (p3[0] - p1[0]) * h if p3[0] != p1[0] else 0
            v.append((2 * t ** 3 - 3 * t * t + 1) * p1[k] + (t ** 3 - 2 * t * t + t) * m1 + (-2 * t ** 3 + 3 * t * t) * p2[k] + (t ** 3 - t * t) * m2)
        res.append((x, *v))
    return res

# ---------- people ----------
def person(name, joints, mats, scale=1.0, parent=None, voxel=.016):
    """Smooth faceless mannequin from joint positions (metres). mats: skin, top, bottom, shoe"""
    J = {k: Vector(v) for k, v in joints.items()}; root = empty(name, parent=parent)
    def cap(bm, a, b, r1, r2, n=9):
        a, b = Vector(a), Vector(b); L = (b - a).length
        for i in range(n + 1):
            t = i / n; bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r1 + (r2 - r1) * t, matrix=Matrix.Translation(a.lerp(b, t)))
    def blob(bm, c, s, rot=None):
        m = Matrix.Translation(Vector(c)) @ ((rot or Matrix()).to_4x4()) @ Matrix.Diagonal((*s, 1)); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=m)
    def finish(tag, bm, material, vx=voxel):
        me = bpy.data.meshes.new(name + tag); bm.to_mesh(me); bm.free(); o = add(bpy.data.objects.new(name + tag, me), root)
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vx; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .6; s.iterations = 7
        dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m2; m2.shade_smooth(); m2.materials.clear(); m2.materials.append(material); return o
    chest, hip, neck, head = J['chest'], J['hip'], J['neck'], J['head']; up = (neck - hip).normalized(); side = (J['shL'] - J['shR']).normalized(); fwd = up.cross(side).normalized() * -1; R = Matrix((side, fwd, up)).transposed()
    b = bmesh.new(); blob(b, head, (.078, .098, .118), R); blob(b, head + fwd * .03 - up * .055, (.055, .065, .06), R); cap(b, neck - up * .02, head - up * .05, .052, .048); blob(b, head + fwd * .1 - up * .02, (.013, .02, .022), R)
    for s in 'LR':
        cap(b, J['el' + s].lerp(J['wr' + s], .72), J['wr' + s], .034, .027, 5)
        h = J.get('ha' + s, J['wr' + s] + (J['wr' + s] - J['el' + s]).normalized() * .09); d = (h - J['wr' + s]).normalized(); q = d.cross(up if abs(d.dot(up)) < .9 else fwd).normalized()
        cap(b, J['wr' + s], h, .03, .036, 5)
        for k in range(4): f0 = h + q * (k - 1.5) * .02; cap(b, f0, f0 + d * .055 - q.cross(d) * .012, .0125, .011, 5)
        cap(b, h - d * .03 - q * .035, h + d * .02 - q * .06, .014, .012, 4)
    for s in (-1, 1): blob(b, head + side * s * .079 - fwd * .008 - up * .012, (.012, .02, .03), R)
    finish('skin', b, mats['skin'], .007)
    if mats.get('eyes'):   # eyes, brows and a mouth, for people who are seen from the front
        e = bmesh.new()
        for s in (-1, 1): blob(e, head + side * s * .031 + fwd * .087 + up * .010, (.0105, .008, .0085), R); cap(e, head + side * s * .018 + fwd * .0915 + up * .034, head + side * s * .046 + fwd * .079 + up * .035, .0042, .0034, 5)
        cap(e, head - side * .015 + fwd * .0885 - up * .062, head + side * .015 + fwd * .0885 - up * .062, .0030, .0030, 5); me = bpy.data.meshes.new(name + 'eyes'); e.to_mesh(me); e.free(); me.shade_smooth(); me.materials.append(mats['eyes']); add(bpy.data.objects.new(name + 'eyes', me), root)
    hb = bmesh.new(); hm = Matrix.Translation(head + up * .012 - fwd * .008) @ R.to_4x4() @ Matrix.Diagonal((.088, .106, .12, 1)); bmesh.ops.create_icosphere(hb, subdivisions=5, radius=1, matrix=hm); kill = []
    for v in hb.verts:
        q = hm.inverted() @ v.co
        if (q.y > .28 and q.z < .52) or q.z < (-.5 if q.y < -.35 else -.05 - .5 * max(0, -q.y)): kill.append(v)
    bmesh.ops.delete(hb, geom=kill, context='VERTS'); me = bpy.data.meshes.new(name + 'hair'); hb.to_mesh(me); hb.free(); me.shade_smooth(); me.materials.append(mats.get('hair') or bpy.data.materials.get('hair') or mat('hair', (.018, .013, .01), .55, bump=.25, bump_scale=160)); ho = add(bpy.data.objects.new(name + 'hair', me), root); sd = ho.modifiers.new('s', 'SOLIDIFY'); sd.thickness = .012; sd.offset = 0
    b = bmesh.new(); blob(b, chest, (.17, .108, .16), R); blob(b, hip + up * .16, (.14, .092, .15), R); blob(b, chest + up * .1, (.165, .08, .085), R); blob(b, hip + up * .05, (.15, .105, .1), R); cap(b, neck - up * .05, neck + up * .005, .07, .062, 4)
    for s in 'LR': cap(b, J['sh' + s], J['el' + s], .062, .049); cap(b, J['el' + s], J['el' + s].lerp(J['wr' + s], .82), .048, .038); cap(b, chest + up * .1, J['sh' + s], .075, .064, 5)
    finish('top', b, mats['top'])
    b = bmesh.new(); blob(b, hip, (.155, .11, .1), R)
    for s in 'LR': cap(b, J['hp' + s], J['kn' + s], .083, .062); cap(b, J['kn' + s], J['an' + s], .06, .045)
    finish('bottom', b, mats['bottom'])
    b = bmesh.new()
    for s in 'LR':
        t = J.get('to' + s, J['an' + s] + fwd * .19 - Vector((0, 0, .055))); a = J['an' + s] - Vector((0, 0, .045)); cap(b, a - (t - a).normalized() * .045, t, .043, .038, 8); cap(b, J['an' + s], a, .046, .045, 3)
    finish('shoe', b, mats['shoe'], .012); root.scale = (scale,) * 3; return root
def standing(lean=0, armR=None, armL=None, handR=None, handL=None):
    j = dict(hip=(0, 0, .95), chest=(0, .02 + lean * .5, 1.3), neck=(0, .02 + lean, 1.5), head=(0, .05 + lean * 1.2, 1.66), shL=(.19, .01 + lean, 1.43), shR=(-.19, .01 + lean, 1.43), elL=(.27, -.02 + lean, 1.15), elR=(-.27, -.02 + lean, 1.15), wrL=(.27, .09 + lean, .92), wrR=(-.27, .09 + lean, .92), hpL=(.095, 0, .92), hpR=(-.095, 0, .92), knL=(.11, .03, .5), knR=(-.11, .03, .5), anL=(.12, -.03, .09), anR=(-.12, -.03, .09))
    if armR: j['elR'], j['wrR'] = armR
    if armL: j['elL'], j['wrL'] = armL
    if handR: j['haR'] = handR
    if handL: j['haL'] = handL
    return j

# ---------- render ----------
def want_frames(w): return bool(w and ':' in w[0])
def render_shots(scene_file, shots, draft=None):
    """shots: {name: (seconds, frame_fn(t, u))}; t seconds in the shot, u 0..1. CLI: python scene.py [shot[:f1,f2]] ... [--draft]"""
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; s = bpy.context.scene; base = os.environ.get('OUT', os.path.join(HERE, '..', 'out', '3d', os.path.splitext(os.path.basename(scene_file))[0])); d = '--draft' in sys.argv
    if d: s.render.resolution_percentage = int(os.environ.get('PCT', 50))
    for n, (sec, fn) in shots.items():
        want = [a for a in args if a.split(':')[0] == n]
        if args and not want: continue
        total = max(1, math.ceil(sec * FPS)); frames = range(total)
        if want and ':' in want[0]: frames = [min(total - 1, int(float(x) * (total - 1))) for x in want[0].split(':')[1].split(',')]
        elif d: frames = [int(total * q) for q in (.1, .5, .9)]
        elif n in (os.environ.get('HALF', '') + ',map,fuji,avoid,wave,plug,open,stand,hook').split(','): frames = sorted(set(range(0, total, 2)) | {total - 1})   # slow camera: every second frame, the rest is interpolated
        folder = os.path.join(base, n + ('-draft' if d else '')); os.makedirs(folder, exist_ok=True)
        for f in (reversed(list(frames)) if os.environ.get('REV') else frames):   # REV=1: a second process works from the end, they meet in the middle
            p = os.path.join(folder, f'{f:04d}.jpg')
            if not d and os.path.exists(p) and os.path.getsize(p) > 5000 and '--force' not in sys.argv: continue
            s.frame_set(f); fn(f / FPS, f / max(1, total - 1)); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        open(os.path.join(folder, 'done'), 'w').write(str(total)) if not d and not want_frames(want) else None; print('SHOT', n, total, 'frames', flush=True)
