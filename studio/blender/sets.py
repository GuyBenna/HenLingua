"""Shared sets: sky, cabin, door, cockpit, relief map."""
from craft import *

def cloudscape(z=-900, sea=(.012, .035, .06), haze=(.55, .66, .8), cover=.5, scale=1.0, far=26000, seed=0, land=False):
    """Sea (or land) far below with a broken cloud deck that fades into the haze."""
    for k, (zz, kind) in enumerate(((z - 600, 'sea'), (z, 'cloud'))):
        m = bpy.data.materials.new('deck' + kind); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); geo = N.new('ShaderNodeNewGeometry'); cam = N.new('ShaderNodeCameraData')
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale / 1000,) * 3; mp.inputs['Location'].default_value = (seed, seed * 2, 0); L.new(geo.outputs['Position'], mp.inputs[0])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.5 if kind == 'cloud' else 3; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62; n.inputs['Distortion'].default_value = .25; L.new(mp.outputs[0], n.inputs[0])
        d = N.new('ShaderNodeMapRange'); d.inputs[1].default_value = 1500; d.inputs[2].default_value = far; d.interpolation_type = 'SMOOTHSTEP'; L.new(cam.outputs['View Distance'], d.inputs[0])
        hz = N.new('ShaderNodeEmission'); hz.inputs[0].default_value = (*haze, 1); hz.inputs[1].default_value = 1; mx = N.new('ShaderNodeMixShader')
        if kind == 'sea':
            b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*sea, 1); b.inputs['Roughness'].default_value = .28 if not land else .9
            if land: r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .38; r.color_ramp.elements[0].color = (.05, .075, .03, 1); r.color_ramp.elements[1].position = .62; r.color_ramp.elements[1].color = (.2, .17, .1, 1); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
            L.new(d.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(hz.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
        else:
            b = N.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (.92, .93, .95, 1); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = 1 - cover - .06; r.inputs[2].default_value = 1 - cover + .12; r.interpolation_type = 'SMOOTHSTEP'; L.new(n.outputs[0], r.inputs[0])
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = 400; L.new(n.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
            em = N.new('ShaderNodeAddShader'); e2 = N.new('ShaderNodeEmission'); e2.inputs[0].default_value = (*haze, 1); e2.inputs[1].default_value = .22; L.new(b.outputs[0], em.inputs[0]); L.new(e2.outputs[0], em.inputs[1]); L.new(d.outputs[0], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(hz.outputs[0], mx.inputs[2])
            tr = N.new('ShaderNodeBsdfTransparent'); m2 = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], m2.inputs[0]); L.new(tr.outputs[0], m2.inputs[1]); L.new(mx.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], o.inputs[0])
        plane('deck' + kind, 160000, 160000, (0, 0, zz), m)
def puffs(n=14, box_=((-400, 400), (-300, 300), (-120, -30)), mat_=None, seed=3, r=(20, 60)):
    rnd = random.Random(seed); m = mat_ or mat('puff', (.95, .96, .98), 1, alpha=.55); P = []
    for i in range(n): P.append(ball('p', rnd.uniform(*r), [rnd.uniform(*b) for b in box_], m, (1.8, 1.2, .5), seg=16))
    return P

# ---------- cabin ----------
def seat(loc, parent=None, col=(.03, .06, .13), rot=0):
    m = bpy.data.materials.get('seatm') or mat('seatm', col, .75, bump=.15, bump_scale=300); g = bpy.data.materials.get('seatg') or mat('seatg', (.35, .37, .4), .4, .6); w = bpy.data.materials.get('seatw') or mat('seatw', (.75, .77, .8), .8); r = empty('seat', loc, parent); r.rotation_euler.z = math.radians(rot)
    box('sq', (.46, .46, .13), (0, 0, .44), m, .045, r); box('bk', (.46, .13, .74), (0, .24, .84), m, .05, r, (-9, 0, 0)); box('hd', (.34, .1, .2), (0, .3, 1.2), m, .045, r, (-6, 0, 0)); box('cl', (.3, .012, .17), (0, .243, 1.21), w, .004, r, (-6, 0, 0))
    for s in (-1, 1): box('ar', (.05, .38, .035), (s * .255, .05, .66), g, .012, r); tube('lg', [(s * .16, .1, 0), (s * .16, .1, .4)], .018, g, r)
    return r
def cabin(y0=-1.0, y1=9.0, windows=True, seats=True, light=1.0, door_gap=None, rows=None):
    """Aisle runs along +Y, floor at z=0, walls at x=±1.75."""
    wallm = mat('wall', (.72, .74, .77), .55, coat=.1); floor = mat('floor', (.045, .055, .08), .95, bump=.3, bump_scale=400); ceilm = mat('ceil', (.8, .81, .83), .6); trim = mat('trim', (.4, .42, .46), .4); sky = mat('skyw', (.5, .72, 1), 1, emit=3.0 * light); led = mat('led', (1, .95, .88), 1, emit=5 * light)
    prof = [(1.62, 0), (1.76, .5), (1.8, 1.0), (1.74, 1.45), (1.62, 1.75)]; bins = [(1.62, 1.68), (1.18, 1.72), (1.08, 1.86), (1.14, 2.06), (.95, 2.16)]; top = [(.95, 2.16), (.6, 2.24), (0, 2.27)]
    for s in (1, -1):
        def strip(p, m, a, b, nm): return obj(nm, [(s * x, y, z) for y in (a, b) for x, z in p], [(i, i + 1, i + 1 + len(p), i + len(p)) for i in range(len(p) - 1)], m)
        spans = [(y0, y1)] if not (door_gap and door_gap[0] == s) else [(y0, door_gap[1]), (door_gap[2], y1)]
        for a, b in spans: strip(prof, wallm, a, b, 'wall'); strip([(1.63, 0), (1.77, .16)], trim, a, b, 'dado')
        strip(bins, ceilm, y0 if not door_gap else door_gap[2] + .3, y1, 'bins'); strip(top, ceilm, y0, y1, 'ceil'); 
        tube('led', [(s * .98, y0, 2.13), (s * .98, y1, 2.13)], .016, led)
        if windows:
            y = (door_gap[2] + .75) if door_gap else y0 + .5
            while y < y1 - .3:
                for w_, h_, d_, m in ((.17, .235, .012, trim), (.125, .19, .02, sky)):
                    pts = [(w_ * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), h_ * math.copysign(abs(math.sin(a)) ** .55, math.sin(a))) for a in (2 * math.pi * i / 28 for i in range(28))]; obj('win', [(s * (1.8 - d_ - .02 * abs(q)), y + p, 1.08 + q) for p, q in pts], [tuple(range(28))], m, False)
                y += .52
    plane('floor', 3.6, y1 - y0, (0, (y0 + y1) / 2, 0), floor)
    if seats:
        y = (rows or (door_gap[2] + 1.0 if door_gap else y0 + .8)); k = 0
        while y < y1 - .5:
            for x in (-1.42, -.94, -.46, .46, .94, 1.42): seat((x, y, 0))
            y += .84
    return dict(led=led, sky=sky)

DOOR = (.86, 1.84)
def door(parent=None, wedge=.0, paint=(.74, .76, .79), inside=True, pivot=True):
    """Plug door in the XZ plane, inner face towards -Y... origin at its centre bottom."""
    w, h = DOOR; r = empty('door', parent=parent); m = mat('doorm', paint, .45, coat=.15); g = mat('doorg', (.45, .47, .5), .35, .7); red = mat('handle', (.62, .03, .02), .3, coat=.6); wm = mat('dwin', (.45, .7, 1), 1, emit=4); dk = mat('ddark', (.06, .065, .07), .6)
    P = lambda W_, H_, y: [(W_ / 2 * math.copysign(abs(math.cos(a)) ** .28, math.cos(a)), y, h / 2 + H_ / 2 * math.copysign(abs(math.sin(a)) ** .28, math.sin(a))) for a in (2 * math.pi * i / 64 for i in range(64))]
    loft('slab', [P(w - .03, h - .03, -.005), P(w, h, .01), P(w - wedge, h - wedge, .13), P(w - wedge - .02, h - wedge - .02, .14)], m, parent=r, sharp=50)
    loft('pan', [P(w * .8, h * .42, -.03), P(w * .82, h * .44, 0)], mat('doorp', tuple(c * .92 for c in paint), .5), parent=r).location.z = -h * .22
    for a, b, y, mm in ((.27, .34, -.02, g), (.2, .27, -.035, wm)): q = loft('dw', [P(a, b, y), P(a, b, y + .03)], mm, parent=r); q.location.z = h * .27
    hub = empty('hub', (0, -.05, h * .58), r); cyl('boss', .085, .06, (0, 0, 0), g, (90, 0, 0), hub, bevel=.012); cyl('cup', .16, .02, (0, .03, 0), dk, (90, 0, 0), hub, bevel=.005)
    tube('arm', [(0, -.045, 0), (.05, -.05, 0), (.27, -.055, 0)], .022, red, hub); tube('grip', [(.24, -.055, 0), (.4, -.055, 0)], .028, red, hub)
    return r, hub
def doorframe(parent=None, wall=(.72, .74, .77), size=3.2, height=2.3, gap=.0, depth=.16):
    """Wall with an opening for the door, inner face at y=0."""
    w, h = DOOR; m = bpy.data.materials.get('wall') or mat('wall', wall, .55); o = box('frame', (size, depth, height), (0, depth / 2 + .012, height / 2), m, 0, parent); c = empty('c'); P = [(w + gap) / 2, (h + gap) / 2]
    k = loft('cut', [[(P[0] * math.copysign(abs(math.cos(a)) ** .28, math.cos(a)), y, h / 2 + P[1] * math.copysign(abs(math.sin(a)) ** .28, math.sin(a))) for a in (2 * math.pi * i / 64 for i in range(64))] for y in (-.2, .5)]); bpy.data.objects.remove(c); bpy.context.view_layer.update(); return boolean(o, k)
def text(s, size, loc, material, rot=(90, 0, 0), parent=None, font=None, extrude=.002, align='CENTER'):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = extrude; c.align_x = align; c.align_y = 'CENTER'
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    o = add(bpy.data.objects.new('t', c), parent); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; c.materials.append(material); return o
SKIN, GREY = (.62, .43, .33), (.5, .52, .55)
def clothes(tag, top, bottom, skin=SKIN, shoe=(.03, .03, .035)): return dict(skin=mat(tag + 's', skin, .5, coat=.08), top=mat(tag + 't', top, .85, bump=.1, bump_scale=120), bottom=mat(tag + 'b', bottom, .85, bump=.1, bump_scale=120), shoe=mat(tag + 'f', shoe, .35, coat=.4))
def seated(dx=0, slump=0.0, side=0.0, hands='lap'):
    """Sitting pose facing -Y on a seat whose centre is the origin."""
    s = slump; j = dict(hip=(dx, .1, .6), chest=(dx + side * .1, .14 - .16 * s, .94 - .05 * s), neck=(dx + side * .2, .13 - .33 * s, 1.14 - .12 * s), head=(dx + side * .3, .09 - .46 * s, 1.29 - .22 * s), hpL=(dx - .1, .08, .56), hpR=(dx + .1, .08, .56), knL=(dx - .13, -.38, .56), knR=(dx + .13, -.38, .56), anL=(dx - .13, -.42, .1), anR=(dx + .13, -.42, .1))
    for k, q in (('L', -1), ('R', 1)):
        sh = (dx + q * .19 + side * .15, .13 - .27 * s, 1.07 - .1 * s); j['sh' + k] = sh
        if hands == 'yoke': j['el' + k] = (dx + q * .28, -.05, .86); j['wr' + k] = (dx + q * .15, -.34, .82)
        elif hands == 'hang': j['el' + k] = (dx + q * .26 + side * .12, -.12 - .1 * s, .78); j['wr' + k] = (dx + q * .24 + side * .1, -.2 - .1 * s, .54)
        else: j['el' + k] = (dx + q * .26, .02, .8); j['wr' + k] = (dx + q * .1, -.18, .66)
    return j

# ---------- relief map ----------
def dem(z, x0, x1, y0, y1):
    import subprocess, numpy as np
    d = os.path.join(TEX, 'dem'); os.makedirs(d, exist_ok=True); rows = []
    for y in range(y0, y1 + 1):
        row = []
        for x in range(x0, x1 + 1):
            p = f'{d}/{z}-{x}-{y}.png'
            if not os.path.exists(p): subprocess.run(['curl', '-s', '-f', '--retry', '3', '-o', p, f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'], check=True)
            a = np.asarray(Image.open(p).convert('RGB')).astype(float); row.append(a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768)
        rows.append(np.hstack(row))
    return np.vstack(rows)
def merc(lat, lon, z): n = 2 ** z; return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
