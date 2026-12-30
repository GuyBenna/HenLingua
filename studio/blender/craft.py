"""Aircraft built from code. Noses point to -X, Z is up, metres."""
from lib import *
from PIL import Image, ImageDraw, ImageFilter
TEX = os.path.join(HERE, 'tex')

def jet_texture(name, top=(236, 238, 240), belly=(176, 182, 190), stripe=(22, 58, 120), tail_x=.84, sw=8192, sh=2048, roofless=False):
    """u runs along the fuselage, v around it: v=0 right side (+Y... angle 0), .25 top, .5 left, .75 belly."""
    p, q = os.path.join(TEX, name + '.png'), os.path.join(TEX, name + '-r.png')
    im = Image.new('RGB', (sw, sh), top); d = ImageDraw.Draw(im); ro = Image.new('L', (sw, sh), 70); dr = ImageDraw.Draw(ro)
    Y = lambda a: sh - 1 - int(((a / 360) % 1) * sh)   # image rows are flipped against v
    d.rectangle([0, Y(338), sw, Y(202)], fill=belly)
    for a0, a1 in ((338, 343), (197, 202)): d.rectangle([0, min(Y(a0), Y(a1)), sw, max(Y(a0), Y(a1))], fill=stripe)
    d.polygon([(int(sw * tail_x), 0), (sw, 0), (sw, sh), (int(sw * tail_x), sh), (int(sw * (tail_x + .05)), sh // 2)], fill=stripe)
    for k in range(1, 26): x = int(sw * k / 26); d.line([(x, 0), (x, sh)], fill=tuple(int(c * .9) for c in top), width=2)
    for a in (60, 120, 25, 155): d.line([(0, Y(a)), (sw, Y(a))], fill=tuple(int(c * .92) for c in top), width=2)
    for side in (10, 170):
        y = Y(side); x = .165
        while x < .80:
            if not (.175 < x < .185):
                cx = int(x * sw); d.rounded_rectangle([cx - 13, y - 24, cx + 13, y + 24], 12, fill=(16, 20, 28), outline=(150, 156, 166), width=4); dr.rounded_rectangle([cx - 13, y - 24, cx + 13, y + 24], 12, fill=12)
            x += .0152
        for dx in (.137, .812):
            cx = int(dx * sw); y0, y1 = sorted((Y(side + 14), Y(side - 28))); d.rounded_rectangle([cx - 52, y0, cx + 52, y1], 22, outline=(120, 126, 136), width=6)
    im.save(p); ro.filter(ImageFilter.GaussianBlur(1)).save(q); return p, q

FUS = [(0, .04, .04, -.62), (.25, .38, .36, -.58), (.7, .68, .66, -.5), (1.4, 1.02, 1.0, -.4), (2.3, 1.36, 1.36, -.24), (3.3, 1.62, 1.68, -.1), (4.6, 1.82, 1.93, 0), (6.2, 1.88, 2.0, 0), (14, 1.88, 2.0, 0), (22, 1.88, 2.0, 0), (24.5, 1.8, 1.86, .14), (27, 1.52, 1.5, .5), (29.5, 1.12, 1.08, .92), (31.6, .7, .7, 1.28), (33.0, .32, .36, 1.55), (33.4, .14, .16, 1.62)]
def airliner(name='jet', tex=None, tail=(.02, .1, .32), engines=True, gear=False, parent=None, windshield=True, rings=150, winglets=True, slim=False):
    root = empty(name, parent=parent); tex = tex or jet_texture(name)
    body = mat(name + 'body', rough=.3, tex=tex[0], rough_tex=tex[1], coat=.6); grey = mat(name + 'wing', (.52, .55, .59), .35, .3, coat=.2); tailm = mat(name + 'tail', tail, .28, coat=.7); metal = mat(name + 'lip', (.85, .86, .88), .18, 1); dark = mat(name + 'dark', (.015, .016, .02), .5); wht = mat(name + 'nac', (.8, .82, .85), .3, coat=.6); shield = mat(name + 'shield', (.006, .008, .012), .06, coat=1)
    xs = [33.4 * (i / rings) ** 1.25 if i / rings < .12 else 33.4 * i / rings for i in range(rings + 1)]; xs = sorted(set(round(x, 3) for x in [0, .06, .14, .25, .4, .6, .85] + [x for x in xs if x > 1]))
    # uv follows true position so the texture keeps its scale
    R = [ring(x, w, h, z, 72) for x, w, h, z in smooth_table(FUS, xs)]; n = 72; V = [v for r in R for v in r]; F = []; 
    for i in range(len(R) - 1):
        for j in range(n - 1): a = i * n + j; F.append((a, a + 1, a + 1 + n, a + n))
        F.append((i * n + n - 1, i * n, (i + 1) * n, (i + 1) * n + n - 1))
    me = bpy.data.meshes.new(name + 'fus'); me.from_pydata(V, [], F + [tuple(range(n))]); uvl = me.uv_layers.new(name='uv')
    for p in me.polygons:
        js = [me.loops[l].vertex_index % n for l in p.loop_indices]; wrap = max(js) == n - 1 and min(js) == 0
        for l in p.loop_indices: vi = me.loops[l].vertex_index; j = vi % n; uvl.data[l].uv = (V[vi][0] / 33.4, (n if wrap and j == 0 else j) / n)
    f = add(bpy.data.objects.new(name + 'fus', me), root); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(body)
    if windshield:   # panes: thin shells just above the skin
        def pane(pts):   # (x, angle)
            tab = lambda x: smooth_table(FUS, [x])[0]; g = 6; A, B, C, D = pts; vs = []; fs = []
            for i in range(g + 1):
                for k in range(g + 1):
                    u, v = i / g, k / g; x = (A[0] * (1 - u) + B[0] * u) * (1 - v) + (D[0] * (1 - u) + C[0] * u) * v; a = math.radians((A[1] * (1 - u) + B[1] * u) * (1 - v) + (D[1] * (1 - u) + C[1] * u) * v); _, w, h, z = tab(x); vs.append((x, (w + .012) * math.cos(a), z + (h + .012) * math.sin(a)))
            for i in range(g):
                for k in range(g): q = i * (g + 1) + k; fs.append((q, q + 1, q + g + 2, q + g + 1))
            obj(name + 'pane', vs, fs, shield, True, root)
        for m in (lambda a: a, lambda a: 180 - a):
            pane([(1.62, m(86)), (1.72, m(56)), (2.45, m(60)), (2.32, m(86))]); pane([(1.78, m(52)), (2.25, m(27)), (2.95, m(36)), (2.52, m(57))]); pane([(2.36, m(26)), (3.05, m(24)), (3.35, m(37)), (3.02, m(37))])
    wing(name + 'w', [(1.5, 11.2, -1.15, 7.2, .13, 1), (5.2, 13.9, -.75, 4.7, .12, .5), (14.2, 18.9, .35, 1.6, .1, -1.5)], grey, root)
    for s in ((1, -1) if winglets else ()): loft(name + 'wl', [[(19.0 + .3 * c + dx * c, s * (14.2 + yy), .35 + zz + pz * c * .1) for dx, pz in naca(.1)] for yy, zz, c in ((0, 0, 1.55), (.12, .25, 1.4), (.3, 1.1, 1.0), (.5, 2.2, .5))], tailm, True, root)
    wing(name + 'ht', [(.5, 28.6, 1.15, 3.6, .1, 0), (6.3, 32.2, 1.7, 1.25, .09, 0)], grey, root)
    wing(name + 'vt', [(1.2, 24.4, 0, 7.0, .08, 0), (2.4, 26.9, 0, 5.2, .1, 0), (7.7, 31.4, 0, 1.9, .09, 0)], tailm, root, vertical=True)
    loft(name + 'fair', [ring(x, w, h, z, 32, 2.6) for x, w, h, z in ((10.2, .4, .2, -1.7), (11.5, 1.7, .55, -1.6), (14.5, 2.05, .75, -1.55), (18, 1.95, .65, -1.6), (20.4, .5, .2, -1.7))], mat(name + 'belly', (.45, .48, .53), .35, coat=.3), parent=root)
    fans = []
    if engines:
        for s in (1, -1):
            e = empty(name + 'eng', (10.2, s * 4.85, -1.95), root); e.scale = (1.35, .66, .66) if slim else (1, 1, 1); e.location.z += .35 * slim; lathe('nac', [(0.05, .84), (.35, 1.02), (1.1, 1.12), (2.2, 1.08), (3.3, .86), (3.3, .82), (2.4, .9)], wht, 56, parent=e); lathe('lip', [(.42, .80), (.18, .79), (.04, .83), (0, .88), (.05, .95), (.2, 1.0), (.36, 1.03)], metal, 56, parent=e); lathe('duct', [(.4, .8), (1.0, .8)], dark, 48, parent=e); lathe('core', [(3.0, .6), (4.0, .42), (4.0, .38), (3.6, .3), (4.5, .05)], mat(name + 'hot', (.25, .24, .23), .35, 1), 40, parent=e)
            fan = empty('fan', (.75, 0, 0), e); fans.append(fan); fm = mat(name + 'fan', (.1, .1, .12), .3, 1)
            for k in range(24): bl = loft('b', [[(dx * .22 * math.sin(tw) - .02, (dx - .5) * c, r) for dx in (0, .5, 1)] + [(dx * .22 * math.sin(tw) + .01, (dx - .5) * c, r) for dx in (1, .5, 0)] for r, c, tw in ((.2, .12, .5), (.5, .18, .9), (.79, .21, 1.3))], fm, True, fan); bl.rotation_euler = (math.radians(15 * k), 0, 0)
            lathe('spin', [(-.38, .01), (-.25, .1), (0, .22), (.1, .23)], mat(name + 'spin', (.05, .05, .06), .3), 32, parent=fan); disk = lathe('back', [(.12, .8), (.13, .01)], dark, 32, parent=fan)
            loft('pyl', [[(x + dx, y * .14, z) for dx, y in ((-1.4, 0), (-.6, 1), (1.2, 1), (2.4, 0), (1.2, -1), (-.6, -1))] for x, z in ((1.9, .95), (2.9, 1.75))], grey, True, e)
    if gear:
        tyre, strut = mat('tyre', (.02, .02, .022), .8), mat('strut', (.7, .72, .75), .3, .8)
        for x, y, r, w in ((4.2, 0, .36, .2), (15.6, 2.6, .55, .35), (15.6, -2.6, .55, .35)):
            tube('st', [(x, y, -1.4), (x, y, -3.1)], .1, strut, root)
            for k in (-1, 1): cyl('wh', r, w, (x, y + k * w * .85, -3.15), tyre, (90, 0, 0), root, bevel=.05); cyl('hub', r * .5, w + .02, (x, y + k * w * .85, -3.15), strut, (90, 0, 0), root)
    root['fans'] = len(fans); return root, fans, f

def fighter(name='f16', parent=None):
    root = empty(name, parent=parent); g1 = mat(name + 'a', (.2, .235, .28), .42, .15, bump=.03, bump_scale=6); g2 = mat(name + 'b', (.12, .15, .19), .45, .15); dark = mat(name + 'd', (.01, .01, .012), .5); hot = mat(name + 'n', (.16, .15, .15), .32, 1); can = mat(name + 'c', (.12, .09, .03), .04, coat=1, alpha=.42); radome = mat(name + 'r', (.09, .1, .12), .5)
    T = [(0, .01, .01, .02), (.5, .13, .13, .02), (1.3, .29, .3, .03), (2.3, .42, .45, .06), (3.4, .5, .52, .1), (4.6, .66, .58, .1), (6.2, .95, .64, .08), (8.2, 1.05, .66, .06), (10.4, .98, .66, .05), (12.4, .74, .66, .05), (13.6, .6, .6, .05)]
    loft(name + 'fus', [ring(x, w, h, z, 48, 2.3) for x, w, h, z in smooth_table(T, [i * 13.6 / 90 for i in range(91)])], g1, parent=root)
    loft(name + 'rad', [ring(x, w + .004, h + .004, z, 48, 2.3) for x, w, h, z in smooth_table(T, [i * 1.5 / 14 for i in range(15)])], radome, parent=root); tube('pit', [(-.9, 0, .02), (0, 0, .02)], .018, g1, root)
    lathe(name + 'noz', [(13.4, .6), (14.0, .58), (14.7, .46), (14.7, .42), (13.9, .5)], hot, 48, parent=root); lathe(name + 'glow', [(14.0, .47), (14.0, .01)], mat(name + 'g', (1, .35, .08), .5, emit=5), 32, parent=root)
    loft(name + 'int', [ring(x, w, h, z, 40, 3) for x, w, h, z in ((4.3, .52, .34, -.72), (4.32, .56, .37, -.72), (5.5, .6, .4, -.66), (7.6, .62, .42, -.55), (10.0, .5, .32, -.42))], g2, parent=root); loft(name + 'mouth', [ring(x, w, h, z, 40, 3) for x, w, h, z in ((4.29, .47, .29, -.72), (4.29, .46, .28, -.72))], dark, parent=root)
    C = [(2.35, .02, .02, .5), (2.8, .26, .22, .5), (3.5, .38, .48, .5), (4.3, .4, .56, .52), (5.2, .36, .44, .56), (6.2, .2, .2, .62), (6.8, .04, .04, .66)]; loft(name + 'can', [ring(x, w, h, z, 40) for x, w, h, z in smooth_table(C, [2.35 + i * 4.45 / 40 for i in range(41)])], can, parent=root)
    ball(name + 'hel', .15, (3.95, 0, .74), mat(name + 'h', (.75, .77, .8), .2, coat=1), parent=root); ball(name + 'vis', .125, (3.87, 0, .73), dark, parent=root); box(name + 'seat', (.25, .42, .75), (4.35, 0, .5), dark, .05, root, (0, 20, 0))
    wing(name + 'lerx', [(.3, 4.0, .08, 6.5, .02, 0), (1.05, 6.6, .06, 4.4, .03, 0)], g1, root); wing(name + 'w', [(.9, 6.5, .06, 4.5, .04, 0), (4.72, 9.3, .06, 1.25, .035, 0)], g1, root); wing(name + 'ht', [(.8, 11.4, 0, 2.6, .04, 0), (2.8, 13.0, -.2, .95, .035, 0)], g1, root); wing(name + 'vt', [(.5, 9.6, 0, 4.2, .05, 0), (1.0, 10.4, 0, 3.4, .05, 0), (3.6, 12.6, 0, 1.2, .04, 0)], g2, root, vertical=True)
    for s in (1, -1): v = loft(name + 'vf', [[(11.0 + u * 1.3 + .2 * k, s * (.62 + .25 * k) + q * .05, -.5 - .65 * k) for u, q in naca(.05)] for k in (0, 1)], g2, True, root); tube(name + 'aam', [(8.2, s * 4.85, .06), (11.0, s * 4.85, .06)], .065, mat(name + 'm', (.7, .72, .74), .4), root); tube(name + 'tank', [(7.0, s * 2.5, -.55), (7.3, s * 2.5, -.55), (10.8, s * 2.5, -.55), (11.2, s * 2.5, -.55)], .25, g1, root)
    return root

def cessna(name='c172', parent=None):
    root = empty(name, parent=parent); w = mat(name + 'w', (.86, .87, .88), .3, coat=.7); r = mat(name + 'r', (.7, .05, .03), .3, coat=.7); gl = mat(name + 'g', (.02, .03, .045), .06, coat=1); dk = mat(name + 'd', (.03, .03, .035), .5)
    T = [(0, .2, .2, 0), (.15, .36, .32, 0), (.9, .5, .45, .02), (1.7, .55, .52, .05), (2.0, .56, .72, .2), (3.6, .55, .74, .22), (4.6, .4, .48, .1), (6.4, .2, .26, .1), (7.6, .08, .2, .14)]
    loft(name + 'f', [ring(x, a, b, z, 40, 2.8) for x, a, b, z in smooth_table(T, [i * 7.6 / 60 for i in range(61)])], w, parent=root); loft(name + 'win', [ring(x, a, b, z, 40, 3) for x, a, b, z in ((1.62, .3, .1, .55), (1.95, .565, .3, .56), (3.5, .562, .31, .56), (4.1, .4, .16, .5))], gl, parent=root); loft(name + 'st', [ring(x, a + .006, .1, z, 40, 3) for x, a, b, z in smooth_table(T, [.3 + i * 6.8 / 50 for i in range(51)])], r, parent=root)
    wing(name + 'wing', [(0, 1.95, .95, 1.63, .12, 1), (2.6, 1.95, .98, 1.63, .12, 1), (5.4, 2.1, 1.05, 1.15, .12, -1)], w, root); wing(name + 'tip', [(5.15, 2.06, 1.047, 1.22, .13, -1), (5.5, 2.15, 1.055, 1.05, .12, -1)], r, root); wing(name + 'h', [(0, 6.5, .2, 1.3, .1, 0), (1.7, 6.8, .2, .8, .09, 0)], w, root); wing(name + 'v', [(.1, 5.9, 0, 1.7, .1, 0), (1.5, 6.9, 0, .8, .09, 0)], r, root, vertical=True)
    for s in (1, -1): tube('strut', [(2.4, s * .5, -.3), (2.45, s * 2.5, .93)], .035, w, root); tube('leg', [(3.0, s * .4, -.4), (3.1, s * 1.2, -.95)], .035, w, root); cyl('wh', .2, .14, (3.1, s * 1.25, -1.0), dk, (90, 0, 0), root, bevel=.04)
    tube('ng', [(.6, 0, -.3), (.55, 0, -.95)], .04, w, root); cyl('nw', .17, .12, (.55, 0, -1.0), dk, (90, 0, 0), root, bevel=.03); lathe('sp', [(-.28, .01), (-.15, .1), (.02, .15)], r, 24, parent=root)
    prop = empty('prop', (-.08, 0, 0), root)
    for k in (0, 180): b = box('bl', (.03, .13, .9), (0, 0, .48), dk, .012, prop); b.rotation_euler = (math.radians(k), 0, .35); b.location = (0, 0, .48 if k == 0 else -.48)
    return root, prop
def glider(name='glider', parent=None):
    root = empty(name, parent=parent); w = mat(name + 'w', (.93, .94, .95), .16, coat=1); r = mat(name + 'r', (.85, .1, .04), .25, coat=1); gl = mat(name + 'g', (.02, .03, .05), .05, coat=1)
    T = [(0, .02, .02, -.05), (.3, .2, .2, -.03), (1.1, .31, .39, .02), (2.0, .31, .42, .04), (3.0, .2, .26, .1), (4.2, .1, .12, .16), (6.8, .06, .08, .2)]
    loft(name + 'f', [ring(x, a, b, z, 36) for x, a, b, z in smooth_table(T, [i * 6.8 / 60 for i in range(61)])], w, parent=root); loft(name + 'c', [ring(x, a, b, z, 36) for x, a, b, z in smooth_table([(.35, .02, .02, .12), (.7, .2, .17, .18), (1.4, .27, .25, .24), (2.1, .2, .17, .3), (2.45, .03, .03, .34)], [.35 + i * 2.1 / 24 for i in range(25)])], gl, parent=root)
    wing(name + 'w', [(0, 2.0, .3, .9, .13, 1), (4.5, 2.05, .42, .75, .12, 0), (8.4, 2.35, .62, .4, .11, -1), (8.8, 2.55, .95, .2, .1, -1)], w, root); wing(name + 'wt', [(8.0, 2.3, .59, .45, .125, -1), (8.42, 2.355, .625, .4, .12, -1)], r, root); wing(name + 'v', [(.1, 6.0, 0, .95, .1, 0), (1.35, 6.35, 0, .6, .09, 0)], w, root, vertical=True); wing(name + 'h', [(0, 6.4, 1.42, .55, .09, 0), (1.25, 6.55, 1.42, .32, .09, 0)], w, root); return root
def shuttle(name='shuttle', parent=None):
    root = empty(name, parent=parent); w = mat(name + 'w', (.82, .83, .84), .55, bump=.05, bump_scale=2); k = mat(name + 'k', (.012, .013, .016), .5, bump=.05, bump_scale=2); gl = mat(name + 'g', (.01, .01, .015), .05, coat=1); e = mat(name + 'e', (.12, .11, .11), .35, 1)
    T = [(0, .15, .15, -.9), (.6, .95, .85, -.8), (1.8, 1.65, 1.5, -.5), (3.6, 2.2, 2.2, -.1), (6, 2.6, 2.75, .1), (9, 2.65, 2.85, .15), (26, 2.65, 2.85, .15), (32, 2.7, 2.9, .2), (33, 2.6, 2.7, .3)]
    rr = [ring(x, a, b, z, 56, 2.7) for x, a, b, z in smooth_table(T, [33 * (i / 80) for i in range(81)])]; f = loft(name + 'f', rr, w, parent=root); f.data.materials.append(k)
    for p in f.data.polygons:
        if p.center.z < -1.35 or p.center.x < 1.0: p.material_index = 1
    wv = wing(name + 'w', [(2.3, 9.5, -2.0, 22, .03, 0), (4.4, 17.5, -2.0, 14.2, .05, 0), (11.6, 25.5, -1.8, 6.2, .07, 0)], w, root)
    for o in wv:
        o.data.materials.append(k)
        for p in o.data.polygons:
            if p.normal.z < -.2 or p.center.x < 10.5: p.material_index = 1
    wing(name + 'v', [(2.6, 25.5, 0, 7.5, .08, 0), (10.8, 32.5, 0, 3.8, .07, 0)], w, root, vertical=True)
    for s in (1, -1): loft('oms', [ring(x, a, a, 2.6, 28, y=s * 1.9) for x, a in ((25.5, .1), (27, .8), (30, 1.15), (34, 1.1))], w, parent=root); lathe('nz', [(33, .45), (34.8, .95)], e, 32, parent=empty('n', (0, s * 1.35, .6), root))
    lathe('nz', [(33, .45), (35, .95)], e, 32, parent=empty('n', (0, 0, 2.6), root)); box('wind', (.7, 2.2, .55), (3.15, 0, 1.75), gl, .12, root, (0, -42, 0)); return root
