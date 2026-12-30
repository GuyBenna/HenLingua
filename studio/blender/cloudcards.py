"""Ray-marched cloud portraits with three separate lights, so a scene can relight them (sunset, storm flash) without rendering volumes.
python3 blender/cloudcards.py <kind><seed> ...   kinds: cu (fair-weather), tcu (towering), wall (storm base), wisp   -> tex/clouds/<name>.png
R = sun from upper left, G = light from behind, B = sky light from above, all square-root coded; A = coverage. Needs numpy, scipy, pillow."""
import sys, os, re, math, numpy as np; from PIL import Image; from scipy import ndimage as nd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'clouds'); os.makedirs(OUT, exist_ok=True)
def noise(rng, shape, cell):
    g = rng.random([max(3, int(math.ceil(s / cell)) + 3) for s in shape]).astype('f4'); z = nd.zoom(g, [(s / cell + 1) * 1.0 / (q - 1) * (q - 1) / (s / cell + 1) * cell for s, q in zip(shape, g.shape)], order=2, prefilter=False); return z[:shape[0], :shape[1], :shape[2]] - .5
def edges(n, w, rng):
    """soft fade at both ends, so a card never shows its frame"""
    x = np.arange(n) / (n - 1); q = np.clip(np.minimum(x, 1 - x) / w, 0, 1); return q * q * (3 - 2 * q)
def build(name):
    kind, seed = re.match(r'([a-z]+)(\d+)', name).groups(); rng = np.random.default_rng(int(seed) * 7 + dict(cu=1, tcu=2, wall=3, wisp=4)[kind]); X, Y, Z = dict(cu=(720, 300, 420), tcu=(560, 320, 760), wall=(900, 260, 460), wisp=(800, 160, 300))[kind]; h = 2; sh = (X // h, Y // h, Z // h); sdf = np.full(sh, 60., 'f4'); S = []
    cx, cy = X / 2, Y / 2
    if kind == 'cu': S = [(cx + rng.uniform(-.27, .27) * X, cy + rng.uniform(-.12, .12) * Y, Z * (.24 + .1 * rng.random()), rng.uniform(.13, .19) * Z) for _ in range(9)] + [(cx + rng.uniform(-.1, .1) * X, cy, Z * .42, Z * .21)]
    elif kind == 'tcu': S = [(cx + rng.uniform(-.2, .2) * X * (1 - .55 * t), cy + rng.uniform(-.1, .1) * Y, Z * (.14 + .62 * t), Z * (.125 - .035 * t) * rng.uniform(.85, 1.15)) for t in np.linspace(0, 1, 17)]
    elif kind == 'wall': S = [(X * u, cy + rng.uniform(-.1, .1) * Y, Z * (.42 + .16 * rng.random()), Z * rng.uniform(.17, .25)) for u in np.linspace(.12, .88, 13)]
    else: S = [(X * u, cy, Z * (.5 + .1 * rng.uniform(-1, 1)), Z * rng.uniform(.05, .11)) for u in np.linspace(.15, .85, 12)]
    lvl = S
    for q, n in ((.50, 13), (.46, 9)) if kind != 'wisp' else ((.6, 5),):   # cauliflower: bumps on bumps, mostly on top
        nx = []
        for x, y, z, r in lvl:
            for _ in range(n): d = rng.normal(size=3); d[2] = abs(d[2]) * (1 if rng.random() < .85 else -1); d /= np.linalg.norm(d); nx.append((x + d[0] * r * .93, y + d[1] * r * .93, z + d[2] * r * .93, r * q * rng.uniform(.7, 1.25)))
        S = S + nx; lvl = nx
    for x, y, z, r in S:
        m = r + 26; a = [max(0, int((c - m) / h)) for c in (x, y, z)]; b = [min(s, int((c + m) / h) + 1) for c, s in zip((x, y, z), sh)]
        if any(p >= q for p, q in zip(a, b)): continue
        g = np.ogrid[a[0]:b[0], a[1]:b[1], a[2]:b[2]]; d = np.sqrt((g[0] * h - x) ** 2 + (g[1] * h - y) ** 2 + (g[2] * h - z) ** 2).astype('f4') - r; w = sdf[a[0]:b[0], a[1]:b[1], a[2]:b[2]]; np.minimum(w, d, out=w)
    amp = dict(cu=1, tcu=1, wall=1.5, wisp=2.6)[kind]; e = sdf * -1
    for c, a in ((44, 26), (22, 15), (11, 9), (5, 6)): e += noise(rng, sh, c) * a * 2 * amp
    e = np.repeat(np.repeat(np.repeat(e, 2, 0), 2, 1), 2, 2); e = nd.uniform_filter(e, 3); e += (noise(rng, e.shape, 4.2) * 13 + rng.random(e.shape, 'f4') * 2.0 - 1.0) * amp; zz = np.arange(e.shape[2], dtype='f4')
    D = np.clip((e + 3) / 9, 0, 1); D = D * D * (3 - 2 * D); del e
    if kind != 'wisp': base = Z * dict(cu=.16, tcu=.07, wall=.24)[kind]; D *= np.clip((zz - base + 5 * np.sin(np.arange(D.shape[0]) / 37.)[:, None, None] + 9 * np.sin(np.arange(D.shape[0]) / 9.7 + 2)[:, None, None] * .3) / dict(cu=16, tcu=16, wall=60)[kind], 0, 1)
    ex = np.minimum(np.arange(D.shape[0]), D.shape[0] - 1 - np.arange(D.shape[0])); D *= np.clip(ex / 40, 0, 1)[:, None, None]; D *= np.clip((D.shape[2] - zz) / 30, 0, 1); k = dict(cu=.085, tcu=.085, wall=.045, wisp=.016)[kind]
    def light(dx, dy, up=True):
        """optical depth toward the light, marching slice by slice with a shear"""
        T = np.empty_like(D); acc = np.zeros(D.shape[:2], 'f4'); fx = fy = 0.
        for z in (range(D.shape[2] - 1, -1, -1) if up else range(D.shape[2])):
            fx += dx; fy += dy; ix, iy = int(fx), int(fy); fx -= ix; fy -= iy
            if ix: acc = np.roll(acc, ix, 0); acc[:ix if ix > 0 else None][:0] = 0
            if iy: acc = np.roll(acc, iy, 1)
            T[:, :, z] = acc; acc = acc + D[:, :, z]
        return T
    def soft(t, s): return sum(a * np.exp(-t * k * s * b) for a, b in ((.52, 1), (.28, .28), (.20, .07)))
    out = []; view = np.cumsum(D, 1); V = np.exp(-(view - D) * k); w = D * k * V; A = 1 - np.exp(-view[:, -1] * k); norm = np.maximum(w.sum(1), 1e-4); del view
    L1 = soft(light(.95, .75), 1.15); out.append((L1 * w).sum(1) / norm); del L1      # sun: from the left, above, in front
    L2 = soft(np.cumsum(D[:, ::-1], 1)[:, ::-1] - D, .8); out.append((L2 * w).sum(1) / norm); del L2      # from behind
    L3 = soft(nd.uniform_filter(light(0, 0), (21, 21, 1)), .28) * .75 + .25 * np.clip(zz / Z * 1.3, 0, 1); out.append((L3 * w).sum(1) / norm); del L3
    I = np.stack([np.sqrt(np.clip(o, 0, 1)) for o in out] + [np.clip(A * 1.02 - .01, 0, 1)], -1); I = nd.gaussian_filter(I, (.6, .6, 0)); I[..., 3] *= edges(I.shape[0], .16 if kind in ('wall', 'wisp') else .05, rng)[:, None] * edges(I.shape[1], .06, rng)[None, :]; Image.fromarray((I.transpose(1, 0, 2)[::-1] * 255 + .5).astype('u1'), 'RGBA').save(f'{OUT}/{name}.png'); print(name, I.shape, flush=True)
for n in sys.argv[1:]: build(n)
