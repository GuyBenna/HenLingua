"""Everything the p-series scenes need that is not in the repository (blender/tex is git-ignored). Safe to run again: finished files are skipped.
pip install numpy pillow scipy rasterio
python blender/assets/get.py [models] [earth] [clouds]     credits: docs/credits.md"""
import os, sys, gzip, json, shutil, subprocess, urllib.request
A = os.path.dirname(os.path.abspath(__file__)); TEX = os.environ.get('TEX', os.path.join(A, '..', 'tex')); HF = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
MODELS = dict(c172='71b2f71ddeec483aaace932fa227d58a', b737='73d0cd0c03594c5d9c53235d74b429bf', sr71='908985d8ec544638bcd661bc315597ad', iss='f6e4f7ba571f4b33948ba1da23280ee0', mig25='afe67617c5294dce9056106a22f640ff', eagle='30203bf39e5145f19c79e83c550139d3')
# name: lon0 lat0 lon1 lat1, pixels per degree. The first two are wide maps; the rest are sharp pieces of ground (0.6-20 m a pixel).
WIDE = dict(israel=((33, 29, 37, 34), 2400, 10, 400), levant=((22, 20, 48, 42), 300, 7, 60))
SHARP = dict(galil=((35.15, 32.55, 35.85, 33.35), 11000), center=((34.55, 31.70, 35.30, 32.55), 11000), negev=((34.35, 29.35, 35.75, 31.65), 5500), nyc=((-74.30, 40.50, -73.70, 41.05), 11000))
get = lambda u: urllib.request.urlopen(u, timeout=300).read()
def models():
    d = f'{TEX}/models'; os.makedirs(d, exist_ok=True); need = {k: u for k, u in MODELS.items() if not os.path.exists(f'{d}/{u[:8]}.glb')}
    if need: P = json.loads(gzip.decompress(get(HF + 'object-paths.json.gz')))
    for k, u in need.items(): open(f'{d}/{u[:8]}.glb', 'wb').write(get(HF + P[u])); print('model', k, flush=True)
def earth():
    d = f'{TEX}/earth'; w = f'{TEX}/work'; os.makedirs(d, exist_ok=True); os.makedirs(f'{w}/dem', exist_ok=True); run = lambda f, *a: subprocess.run([sys.executable, f'{A}/{f}.py', *map(str, a)], cwd=w, check=True)
    for n, (b, px, z, dp) in WIDE.items():
        if not os.path.exists(f'{d}/{n}_rgb.jpg') or not os.path.exists(f'{w}/{n}_sea.npy'): run('fetch', n, *b, px); run('dem', n, *b, z, dp); run('grade', n, px)
    for n, (b, px) in SHARP.items():
        if not os.path.exists(f'{d}/{n}_rgb.jpg'): run('patch', n, *b, px); run('grade', n, px, *b)
    for n in (*WIDE, *SHARP):
        for e in ('_rgb.jpg', '_water.png', '_dem.npy'):
            if os.path.exists(f'{w}/{n}{e}'): shutil.copy(f'{w}/{n}{e}', d)
def clouds():
    need = [n for n in 'cu1 cu2 cu3 cu4 cu5 tcu1 tcu2 tcu3 wall2 wall3 wisp1 wisp2'.split() if not os.path.exists(f'{TEX}/clouds/{n}.png')]
    if need: subprocess.run([sys.executable, f'{A}/../cloudcards.py', *need], check=True)
    for n in need: soften(f'{TEX}/clouds/{n}.png')
def soften(p, deep=.17):
    """a cloud that grew into the border of its picture ends there in a straight line: eat that side away in an uneven, soft edge"""
    import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
    im = np.asarray(Image.open(p)).copy(); a = im[..., 3].astype('f4') / 255; h, w = a.shape; r = np.random.default_rng(4); keep = np.ones_like(a); y, x = np.mgrid[0:h, 0:w].astype('f4'); done = []
    n = sum(gaussian_filter(r.standard_normal((h, w)), s) * s * k for s, k in ((26, 1), (12, .55), (5, .3))); n = n / np.abs(n).max()
    for side, d, L in (('top', y, h), ('bottom', h - 1 - y, h), ('left', x, w), ('right', w - 1 - x, w)):
        if a[d < 26].max() > .5: q = np.clip((d / L - deep * (.55 + .6 * n)) / (deep * .45), 0, 1); keep *= q * q * (3 - 2 * q); done.append(side)
    if done: im[..., 3] = (a * keep * 255).astype('u1'); Image.fromarray(im).save(p); print('softened', os.path.basename(p), done)
if __name__ == '__main__':
    for s in sys.argv[1:] or ('models', 'earth', 'clouds'): globals()[s]()
