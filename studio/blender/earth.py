"""Real ground for the map videos: satellite colour, elevation, Earth's curvature and a physical atmosphere. 1 unit = 1 km."""
from lib import *
import numpy as np
R = 6371.0; TEXE = os.path.join(HERE, 'tex', 'earth')
RAY = np.array([5.80e-3, 13.56e-3, 33.1e-3]); MIE = 4.0e-3; OZ = np.array([.65e-3, 1.88e-3, .085e-3])      # per km

# ---------- atmosphere ----------
ALTS = np.concatenate([[.05, .5, 1, 2, 3.5, 5, 7.5, 10, 13, 17, 21, 26, 32, 40, 55, 75, 100, 150, 250, 450]])
SPAN = 2.0
def dip(h): return math.acos(R / (R + h))
def _tau(h, mu, n=40, far=None):
    """optical depth (rayleigh, mie, ozone columns) from height h along cosine mu, to the top or to distance `far`"""
    r = R + h; b = r * mu; top = -b + np.sqrt(np.maximum(b * b - r * r + (R + 100) ** 2, 0)); L = top if far is None else np.minimum(top, far); t = ((np.arange(n) + .5) / n) ** 2; dt = np.diff((np.arange(n + 1) / n) ** 2); s = L[..., None] * t; z = np.sqrt((r * r)[..., None] + s * s + 2 * s * b[..., None]) - R; z = np.maximum(z, 0); w = L[..., None] * dt
    return [(np.exp(-z / 8) * w).sum(-1), (np.exp(-z / 1.2) * w).sum(-1), (np.maximum(0, 1 - np.abs(z - 25) / 15) * w).sum(-1)]
def lut(sun_elev=38, haze=1.0, nu=1024):
    """-> sky/inscatter and transmittance images, rows = altitude, columns = angle above the true horizon of that altitude (square-root spacing)"""
    u = (np.arange(nu) + .5) / nu * 2 - 1; S = np.zeros((len(ALTS), nu, 3)); T = np.ones_like(S); ms = max(math.sin(math.radians(sun_elev)), .03); ext = lambda o: np.exp(-(RAY * o[0][..., None] + 1.1 * MIE * haze * o[1][..., None] + OZ * o[2][..., None]))
    for i, h in enumerate(ALTS):
        mu = np.sin(np.clip(np.sign(u) * u * u * SPAN - dip(h), -math.pi / 2, math.pi / 2)); r = R + h; b = r * mu; dg = b * b - r * r + R * R; hit = (mu < 0) & (dg > 0); near = -b - np.sqrt(np.maximum(dg, 0)); dt_ = b * b - r * r + (R + 100) ** 2; q = np.sqrt(np.maximum(dt_, 0)); t0 = np.where(h > 100, np.maximum(-b - q, 0), 0); t1 = np.where(hit, near, np.where(dt_ > 0, -b + q, 0)); t1 = np.where((h > 100) & (mu > 0), 0, np.maximum(t1, t0)); n = 96; e = (np.arange(n + 1) / n); e = e ** 1.6 if h < 60 else e; acc = np.zeros((nu, 3)); od = [np.zeros(nu)] * 3
        for k in range(n):
            a0, a1 = t0 + (t1 - t0) * e[k], t0 + (t1 - t0) * e[k + 1]; s = (a0 + a1) / 2; w = a1 - a0; z = np.maximum(np.sqrt(r * r + s * s + 2 * s * b) - R, 0); dr, dm, do = np.exp(-z / 8), np.exp(-z / 1.2), np.maximum(0, 1 - np.abs(z - 25) / 15); half = [o + d * w / 2 for o, d in zip(od, (dr, dm, do))]; tv = ext(half); ts = ext(_tau(z, np.full(nu, ms), 24)); od = [o + d * w for o, d in zip(od, (dr, dm, do))]
            src = RAY * dr[:, None] * (ts * .062 + .050 * np.array([.62, .84, 1.0]) * ts.mean(-1, keepdims=True)) + MIE * haze * dm[:, None] * (ts * .055 + .04); acc += tv * src * w[:, None]
        S[i] = acc; T[i] = ext(od)
    return S, T
def _img(name, a):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], -1).astype('f4').ravel()); im.pack(); return im
class Atmosphere:
    """One altitude dial drives the sky and the haze over the ground."""
    def __init__(s, sun_elev=38, haze=1.0, power=4.0, stars=0.0, sky=1.0):
        S_, T_ = lut(sun_elev, haze); s.dips, s.ups = [], []; s.S, s.T, s.power = _img('sky', S_), _img('trans', T_), power; s.dials = []; nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links; c = N.new('ShaderNodeTexCoord'); a = s.look(nt, s.rise(nt, c.outputs['Generated'], 1), s.S); bg = N['Background']; bg.inputs[1].default_value = power * sky; L.new(a, bg.inputs[0])
        if stars:
            v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 260; L.new(c.outputs['Generated'], v.inputs[0]); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .05; r.inputs[2].default_value = .0; L.new(v.outputs['Distance'], r.inputs[0]); h = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], h.inputs[0]); p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 9; L.new(h.outputs[0], p.inputs[0]); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L.new(r.outputs[0], m.inputs[0]); L.new(p.outputs[0], m.inputs[1]); s.star = N.new('ShaderNodeMath'); s.star.operation = 'MULTIPLY'; s.star.inputs[1].default_value = stars; L.new(m.outputs[0], s.star.inputs[0]); ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L.new(a, ad.inputs[0]); L.new(s.star.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], bg.inputs[0])
    def rise(s, nt, ray, sign):
        """sine of a ray's elevation over the camera's own horizontal"""
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; nt.links.new(ray, d.inputs[0]); s.ups.append((d, sign)); return d.outputs['Value']
    def look(s, nt, zsock, image):
        N, L = nt.nodes, nt.links; as_ = N.new('ShaderNodeMath'); as_.operation = 'ARCSINE'; L.new(zsock, as_.inputs[0]); dp = N.new('ShaderNodeValue'); s.dips.append(dp); pl = N.new('ShaderNodeMath'); pl.operation = 'ADD'; L.new(as_.outputs[0], pl.inputs[0]); L.new(dp.outputs[0], pl.inputs[1]); dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = SPAN; L.new(pl.outputs[0], dv.inputs[0]); zsock = dv.outputs[0]
        ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(zsock, ab.inputs[0]); sq = N.new('ShaderNodeMath'); sq.operation = 'SQRT'; L.new(ab.outputs[0], sq.inputs[0]); sg = N.new('ShaderNodeMath'); sg.operation = 'SIGN'; L.new(zsock, sg.inputs[0]); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L.new(sq.outputs[0], m.inputs[0]); L.new(sg.outputs[0], m.inputs[1]); u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; u.inputs[1].default_value = .5; u.inputs[2].default_value = .5; L.new(m.outputs[0], u.inputs[0])
        v = N.new('ShaderNodeValue'); s.dials.append(v); c = N.new('ShaderNodeCombineXYZ'); L.new(u.outputs[0], c.inputs[0]); L.new(v.outputs[0], c.inputs[1]); t = N.new('ShaderNodeTexImage'); t.image = image; t.extension = 'EXTEND'; t.interpolation = 'Linear'; L.new(c.outputs[0], t.inputs[0]); return t.outputs[0]
    def altitude(s, cam):
        """call after placing the camera"""
        v_ = Vector((cam.location.x, cam.location.y, cam.location.z + R)); km = max(v_.length - R, .001); up = v_.normalized()
        for d, sg in s.ups: d.inputs[1].default_value = up * sg
        i = np.interp(km, ALTS, np.arange(len(ALTS)))
        for v in s.dials: v.outputs[0].default_value = (i + .5) / len(ALTS)
        for v in s.dips: v.outputs[0].default_value = dip(max(km, .001))
    def veil(s, m, amount=1.0):
        """put a material behind the right amount of air for its distance: colour * transmittance + inscattered light"""
        nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); el = s.rise(nt, g.outputs['Incoming'], -1); T, S_ = s.look(nt, el, s.T), s.look(nt, el, s.S)
        bc = b.inputs['Base Color']; mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L.new(T, mx.inputs[1])
        if bc.links: L.new(bc.links[0].from_socket, mx.inputs[0])
        else: mx.inputs[0].default_value = bc.default_value[:3]
        L.new(mx.outputs[0], bc); L.new(S_, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = s.power * amount; L.new(T, b.inputs['Specular Tint'])

# ---------- ground ----------
BOX = dict(israel=(33, 29, 37, 34), levant=(22, 20, 48, 42))
class Earth:
    """lat/lon -> scene coordinates, tangent plane at (lat0, lon0) with the real curvature"""
    def __init__(s, lat0, lon0, exag=1.0): s.a, s.o, s.k = math.radians(lat0), math.radians(lon0), exag
    def __call__(s, lat, lon, h=0.0):
        """h in km, not exaggerated"""
        p, l = np.radians(lat), np.radians(lon) - s.o; r = R + h; x = r * np.cos(p) * np.sin(l); y = r * (np.cos(s.a) * np.sin(p) - np.sin(s.a) * np.cos(p) * np.cos(l)); z = r * (np.sin(s.a) * np.sin(p) + np.cos(s.a) * np.cos(p) * np.cos(l)) - R; return np.stack(np.broadcast_arrays(x, y, z), -1)
    def height(s, name, lat, lon):
        x0, y0, x1, y1 = BOX[name]; D = s.dem(name); i, j = (y1 - lat) / (y1 - y0) * (D.shape[0] - 1), (lon - x0) / (x1 - x0) * (D.shape[1] - 1); return max(0, D[int(np.clip(i, 0, D.shape[0] - 1)), int(np.clip(j, 0, D.shape[1] - 1))]) / 1000 * s.k
    def dem(s, name):
        c = s.__dict__.setdefault('_d', {}); 
        if name not in c: c[name] = np.load(f'{TEXE}/{name}_dem.npy')
        return c[name]
    def mesh(s, name, step=1, hole=None, drop=0.0, water_rough=.32, seas=True):
        x0, y0, x1, y1 = BOX[name]; D = s.dem(name)[::step, ::step]; h, w = D.shape; la, lo = np.linspace(y1, y0, h), np.linspace(x0, x1, w); LA, LO = np.meshgrid(la, lo, indexing='ij'); Z = np.where(D < 0, np.where((LA < 33.2) & (LA > 30.2) & (LO > 35.22) & (LO < 35.8), D, 0), D) / 1000 * s.k; V = s(LA, LO, Z - drop).reshape(-1, 3); I = np.arange(h * w).reshape(h, w); F = np.stack([I[1:, :-1], I[1:, 1:], I[:-1, 1:], I[:-1, :-1]], -1)
        if hole: a, b, c, d = hole; mk = ~((LO[:-1, :-1] >= a) & (LO[1:, 1:] <= c) & (LA[1:, 1:] >= b) & (LA[:-1, :-1] <= d)); F = F[mk]
        F = F.reshape(-1, 4); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(F), 4, 'i4')); U = np.stack([(LO - x0) / (x1 - x0), (LA - y0) / (y1 - y0)], -1).reshape(-1, 2); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', U[F.ravel()].astype('f4').ravel()); me.update(); me.validate(); me.shade_smooth()
        m = mat(name, rough=.95, tex=f'{TEXE}/{name}_rgb.jpg'); nt = m.node_tree; N, L = nt.nodes, nt.links; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEXE}/{name}_water.png'); t.image.colorspace_settings.name = 'Non-Color'; r = N.new('ShaderNodeMapRange'); r.inputs[3].default_value = .95; r.inputs[4].default_value = water_rough; L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], N['Principled BSDF'].inputs['Roughness']); q = N.new('ShaderNodeMapRange'); q.inputs[3].default_value = .12; q.inputs[4].default_value = .5; L.new(t.outputs[0], q.inputs[0]); L.new(q.outputs[0], N['Principled BSDF'].inputs['Specular IOR Level']); h_ = N.new('ShaderNodeHueSaturation'); h_.inputs['Hue'].default_value = .512; h_.inputs['Saturation'].default_value = 1.12; h_.inputs['Value'].default_value = 1.38; bc = N['Principled BSDF'].inputs['Base Color']; L.new(bc.links[0].from_socket, h_.inputs['Color']); L.new(h_.outputs[0], bc)
        me.materials.append(m); o = add(bpy.data.objects.new(name, me)); return o, m
def sun_dir(elev, azim, energy, color=(1, .955, .88), angle=.0093):
    """azim: compass direction the sun stands in"""
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = energy; l.angle = angle; l.color = color; o = add(bpy.data.objects.new('sun', l)); e, a = math.radians(elev), math.radians(azim); d = Vector((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e))); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o
