"""p1 'race': how long does it take to cross Israel? Real aircraft, real ground, true scale."""
from stage import *
D = seconds('p1-race'); HD = 187.3      # compass course Metula -> Eilat
METULA, EILAT, ROSH = (33.277, 35.578), (29.557, 34.952), (32.969, 35.542)
def track(E, f, h=0.0):
    """point at fraction f of the way, on the straight line"""
    a, b = METULA, EILAT; return Vector(E(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, h))
def slide(st, km, hd=HD): a = math.radians(hd); st.ground.location = (-km * math.sin(a), -km * math.cos(a), 0)
def around(o, dist, az, el, off=(0, 0, 0)):
    """camera spot: metres from the aircraft, azimuth clockwise from its tail, elevation"""
    a = math.radians(HD + 180 + az); e = math.radians(el); return Vector(o) + Vector((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e))) * dist / 1000 + Vector(off) / 1000
def hook():
    st = Stage(33.16, 35.56, 'galil', sun=(26, 262), exag=1.5, veil=.8); b = craft('sr71'); st.light(b, 9, 9, (22, 285), (38, 20)); H = 24.0
    def fr(t, u):
        q = u; fly(b, (0, 0, H), HD, 1.5, 4 * math.sin(t * 1.3)); slide(st, 6 * t); d = 54 + 24 * out(u); p = around(b.location, d, 24 - 34 * ease(u), 19 + 5 * u)
        fw = Vector((math.sin(math.radians(HD)), math.cos(math.radians(HD)), 0)); st.look(p, b.location + fw * .030 + Vector((0, 0, -.004 - .010 * u)), 30, roll=.05 * math.sin(t)); st.mark('sr71', b.location)
        for k, q_ in (('metula', METULA), ('eilat', EILAT)): st.mark(k, st.ground.location + Vector(st.E(*q_)))
    return st, fr
def cessna():
    st = Stage(33.06, 35.58, 'galil', sun=(24, 268), exag=1.35, veil=.85, exposure=.55, region=True); b = craft('c172'); st.light(b, .8, 2.5, (25, 330), (10, 60)); H = 1.9; import random; r = random.Random(4)
    for i in range(15): x = r.uniform(-9, 9); y = -r.uniform(4, 26); cloud(f'cu{i % 5 + 1}', (x + (3.5 if x > 0 else -3.5), y, 1.5 + r.uniform(-.12, .15)), r.uniform(1.6, 3.2), st.ground, flip=i % 2, haze=min(.75, -y * .026), k=(1.45, .35, .55))
    def fr(t, u):
        fly(b, (0, 0, H), HD, 2, 3 * math.sin(t * 1.1) - 2); b['prop'].rotation_euler.x = t * 11; slide(st, .10 * t); p = around(b.location, 19 - 2 * u, -36 + 16 * u, 13 + 2 * u); st.look(p, b.location + Vector((0, -.0012, -.0008)), 32, focus=.017, blur=3); st.mark('c172', b.location)
    return st, fr
def jet():
    st = Stage(32.22, 35.02, 'center', sun=(24, 266), exag=1.35, veil=.8, exposure=.5); b = craft('b737'); H = 10.6; import random; r = random.Random(9)
    for y in (-4.85, 4.85): contrail(b, (-3, y, -4.6), 900, .5, 7, .8)
    for i in range(26): x = r.uniform(-55, 60); y = r.uniform(-150, -12); cloud(f'cu{i % 5 + 1}', (x, y, 2.2), r.uniform(5, 11), st.ground, flip=i % 2, haze=min(.7, abs(y) * .006 + .12), k=(1.35, .3, .55))
    def fr(t, u): fly(b, (0, 0, H), HD, 2, -5 + 3 * u); slide(st, 1.1 * t); p = around(b.location, 74 - 8 * u, 146 - 14 * u, 13 - 3 * u); st.look(p, b.location + Vector((0, .002, -.001)), 36, focus=.07, blur=3); st.mark('b737', b.location)
    return st, fr
def bird():
    st = Stage(31.35, 35.25, 'negev', sun=(26, 258), exag=1.5, veil=.75, exposure=.45); b = craft('sr71'); st.light(b, 5, 4, (30, 40), (25, 190)); H = 25.9
    def fr(t, u):
        fly(b, (0, 0, H), HD, 2.5, 10 - 14 * ease(u)); slide(st, 9 * t); s_ = ease(u, 0, 1); p = around(b.location, 88 - 30 * s_, 168 - 120 * s_, 12 + 8 * math.sin(3.1 * u)); st.look(p, b.location + Vector((0, .001, -.002)), 34); st.mark('sr71', b.location)
    return st, fr
def station():
    st = Stage(29.6, 33.7, None, sun=(38, 215), exag=2, veil=.8, exposure=.35); K = 25; b = craft('iss', .001 * K); st.light(b, .6, 0, fill_dir=(-20, 200)); H = 415   # built K times too big and seen from K times farther: at this height a metre is too small for the renderer's numbers
    def fr(t, u): fly(b, (0, 0, H), 50, 0, 0); st.ground.location = (-30 * t, -26 * t, 0); a = math.radians(-14 + 14 * u); d = (.150 - .02 * u) * K; p = Vector((math.sin(a) * d * -.8, math.cos(a) * d * -.8, H + d * .42)); st.look(p, b.location + Vector((0, 0, -.014 * K)), 29, roll=-.08); st.mark('iss', b.location)
    return st, fr
def board():
    """the whole track from the north: who is where when the Blackbird is done"""
    st = Stage(31.5, 35.2, None, sun=(27, 262), exag=2.2, veil=.75, exposure=.5, step=1); E = st.E; hot = mat('ln', (0, 0, 0), 1, emit=1.7, emit_color=(1, .30, .01)); dim = mat('ln2', (1, 1, 1), .5, emit=1.0, alpha=.30); pts = [track(E, i / 120, 9) for i in range(121)]; base = tube('b', pts, .34, dim); base.visible_shadow = False; B_ = craft('sr71', .62, flame=False); C_ = craft('c172', 1.7); J_ = craft('b737', .42); F = dict(sr71=1.0, b737=99.2 / 417, c172=27.1 / 417); seg = [tube('s', [pts[i], pts[i + 1]], .62, hot, res=3) for i in range(120)]
    for o in seg + [m for r_ in (B_, C_, J_) for m in r_.children_recursive]: o.visible_shadow = False
    for r_ in (B_, C_, J_): st.light(r_, 5, 3, (35, 250), (50, 10))
    size = C_.scale[0]
    def fr(t, u):
        q = ease(t, .15, 2.3); z = ease(t, 2.4, D[5] - .5)
        for o in [base] + seg: o.location.z = -6.5 * z  # come down for the slanted close view, or height reads as distance flown
        for k, o in (('sr71', B_), ('b737', J_), ('c172', C_)): f = max(.004, F[k] * q); p = track(E, f, 9) + Vector((0, 0, mix(6 if k == 'sr71' else 10, -5.4, z))); fly(o, p, HD, 0, 0); st.mark(k, p)
        C_.scale = (size * mix(1, .5, z),) * 3
        for i, o in enumerate(seg): o.hide_render = i / 120 > q - .005
        for k, w in (('metula', METULA), ('eilat', EILAT), ('rosh', ROSH)): st.mark(k, E(*w, .5))
        a, b_ = track(E, -.16), track(E, .50); c_, d_ = track(E, -.16), track(E, .115); a.z = 430; c_.z = 92; b_.z = d_.z = 0; st.look(mix(a, c_, z), mix(b_, d_, z), mix(33, 35, z), roll=0)
    return st, fr
def head():
    st = Stage(33.10, 35.60, 'galil', sun=(19, 250), exag=1.2, veil=.85, exposure=.85, sun_col=(1, .80, .58), sun_k=1.9); b = craft('c172'); H = 1.35; import random; r = random.Random(12)
    for i in range(16): x = r.uniform(-14, 14); y = -r.uniform(5, 30); cloud(f'cu{i % 5 + 1}', (x, y, 1.75 + r.uniform(-.1, .15)), r.uniform(1.8, 3.6), st.ground, flip=i % 2, haze=min(.7, -y * .022), sun_col=(1, .74, .5), k=(1.4, .8, .5), haze_col=(.80, .66, .58))
    def fr(t, u): fly(b, (0, 0, H), HD, 2, 2 * math.sin(t)); b['prop'].rotation_euler.x = t * 11; slide(st, .10 * t); p = around(b.location, 17.5 + 3 * u, 36 + 10 * u, 10); st.look(p, b.location + Vector((0, -.0012, -.0006)), 32, focus=.017, blur=3); st.mark('c172', b.location)
    return st, fr
run(__file__, dict(hook=(D[0], hook), cessna=(D[1], cessna), jet=(D[2], jet), bird=(D[3], bird), station=(D[4], station), board=(D[5], board), head=(D[6], head)))
