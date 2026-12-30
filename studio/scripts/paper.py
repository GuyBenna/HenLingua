"""Paper assets for the archive collage: textures, halftone prints and torn cut-outs.
python3 scripts/paper.py <photo folder>   (numpy, pillow)   -> public/img/*"""
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../public/img/'; TEX = H + '/../blender/tex/'; PH = sys.argv[1] + '/'; os.makedirs(OUT, exist_ok=True); R = np.random.default_rng(3)
def fbm(h, w, base=4, oct_=5):
    a = np.zeros((h, w))
    for k in range(oct_): n = base * 2 ** k; g = R.random((max(2, h * n // max(h, w) + 2), max(2, w * n // max(h, w) + 2))).astype('f4'); a += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) / 2 ** k
    return (a - a.min()) / (a.max() - a.min())
def sheet(w, h, c, fib=900):
    n = fbm(h, w, 5, 6); im = np.array(c)[None, None] * (.93 + .1 * n[..., None]) + R.normal(0, 3.2, (h, w, 1)); im = Image.fromarray(im.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(fib): x, y, a = R.uniform(0, w), R.uniform(0, h), R.uniform(0, 6.28); L = R.uniform(6, 26); d.line([x, y, x + L * np.cos(a), y + L * np.sin(a)], fill=(90, 70, 40, int(R.uniform(8, 26))) if R.random() < .6 else (255, 255, 255, 40), width=1)
    return im
sheet(1080, 1920, (232, 222, 200)).save(OUT + 'paper.jpg', quality=88); sheet(1080, 1920, (30, 36, 46), 500).save(OUT + 'paper-dark.jpg', quality=88); sheet(1080, 1920, (201, 62, 40), 600).save(OUT + 'paper-red.jpg', quality=88)
Image.fromarray(R.normal(128, 46, (512, 512)).clip(0, 255).astype('u1')).save(OUT + 'grain.png')
def halftone(g, step=5, ang=22):
    """classic AM screen, softened so it survives video compression"""
    h, w = g.shape; y, x = np.mgrid[0:h, 0:w]; a = np.deg2rad(ang); u, v = (x * np.cos(a) + y * np.sin(a)) * np.pi / step, (-x * np.sin(a) + y * np.cos(a)) * np.pi / step; s = (np.cos(u) * np.cos(v) + 1) / 2; return np.clip((g - s) * 2.6 + .5, 0, 1)
def tone(g): g = np.asarray(ImageOps.autocontrast(g, cutoff=1)).astype(float) / 255; return np.clip((g - .5) * 1.12 + .54, 0, 1)
def printed(im, w, step, mixk=.42, ink=(24, 22, 26), pap=(240, 232, 214)):
    im = im.convert('L'); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 120, 2)); g = tone(im); q = (1 - mixk) * g + mixk * halftone(g, step); return Image.fromarray((np.array(ink) * (1 - q[..., None]) + np.array(pap) * q[..., None]).astype('u1'))
def torn(im, m=26, amp=16):
    """white torn border with an alpha edge"""
    w, h = im.size; W, HH = w + 2 * m, h + 2 * m; y, x = np.mgrid[0:HH, 0:W]; d = np.minimum.reduce([x, y, W - 1 - x, HH - 1 - y]).astype(float); n = fbm(HH, W, 26, 4) * amp + R.normal(0, .8, (HH, W)); a = np.clip((d - n) * 1.2, 0, 1); base = np.full((HH, W, 3), 246.) - 14 * fbm(HH, W, 40, 3)[..., None]; base[m:-m, m:-m] = np.asarray(im); e = np.clip((d - n - m * .55) / 3, 0, 1)[..., None]; base = 247 * (1 - e) + base * e; return Image.fromarray(np.dstack([base, a * 255]).astype('u1'), 'RGBA')
def cut(im, border=9, step=5, w=None, mixk=.4):
    """scissor cut-out: halftone body with a white paper rim"""
    if w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    im = im.crop(im.getbbox()); im = ImageOps.expand(im, border + 6, (0, 0, 0, 0)); a = im.getchannel('A'); g = Image.new('L', im.size, 255); g.paste(im.convert('L'), mask=a); g = np.asarray(ImageOps.autocontrast(g, cutoff=1)).astype(float) / 255; q = (1 - mixk) * g + mixk * halftone(g, step); body = np.array((28, 25, 28)) * (1 - q[..., None]) + np.array((244, 238, 222)) * q[..., None]
    k = np.asarray(a).astype(float) / 255; rim = np.asarray(a.filter(ImageFilter.MaxFilter(border * 2 + 1)).filter(ImageFilter.GaussianBlur(1.4))).astype(float) / 255; rgb = 250 * (1 - k[..., None]) + body * k[..., None]; return Image.fromarray(np.dstack([rgb, rim * 255]).astype('u1'), 'RGBA')
if os.path.exists(PH + 'al1.jpg'):
    torn(printed(Image.open(PH + 'al1.jpg').crop((0, 60, 1000, 500)), 2300, 5)).save(OUT + 'aloha-side.webp', quality=84); torn(printed(Image.open(PH + 'al2.jpg'), 1240, 4)).save(OUT + 'aloha-front.webp', quality=84)
S = {n: Image.open(TEX + f'jet-{n}.png') for n in ('whole', 'torn', 'roof')}; bb = S['whole'].getbbox(); print('jet box', bb)
for n, im in S.items(): c = im.getbbox(); cut(im).save(OUT + f'jet-{n}.webp', quality=88); print(n, c)
# Hawaii from elevation tiles
def dem(z, x0, x1, y0, y1):
    import subprocess; os.makedirs(TEX + 'dem', exist_ok=True); rows = []
    for y in range(y0, y1 + 1):
        r = []
        for x in range(x0, x1 + 1):
            p = f'{TEX}dem/{z}-{x}-{y}.png'
            if not os.path.exists(p): subprocess.run(['curl', '-s', '-f', '--retry', '3', '-m', '30', '-o', p, f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'], check=True)
            a = np.asarray(Image.open(p).convert('RGB')).astype(float); r.append(a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768)
        rows.append(np.hstack(r))
    return np.vstack(rows)
import math
def merc(la, lo, z): n = 2 ** z; return (lo + 180) / 360 * n, (1 - math.log(math.tan(math.radians(la)) + 1 / math.cos(math.radians(la))) / math.pi) / 2 * n
Z = 8; x0, x1 = int(merc(20, -158.6, Z)[0]), int(merc(20, -154.5, Z)[0]); y0, y1 = int(merc(22.0, -156, Z)[1]), int(merc(18.7, -156, Z)[1]); D = dem(Z, x0, x1, y0, y1); L = Image.fromarray(D.astype('f4')); k = 2.2; L = np.asarray(L.resize((int(D.shape[1] * k), int(D.shape[0] * k)), Image.BICUBIC)); gy, gx = np.gradient(L); sh = np.clip(.78 + (gx + gy) / 260, .35, 1.15); land = L > 4; rgb = np.array((214, 178, 116))[None, None] * sh[..., None]; a = Image.fromarray((land * 255).astype('u1')); rim = np.asarray(a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.3))); la_ = np.asarray(a.filter(ImageFilter.GaussianBlur(.8))).astype(float)[..., None] / 255
Image.fromarray(np.dstack([250 * (1 - la_) + rgb * la_, rim]).clip(0, 255).astype('u1'), 'RGBA').save(OUT + 'hawaii.webp', quality=88); print('hawaii', L.shape[::-1], {n: tuple(round((a - b) * 256 * k) for a, b in zip(merc(*q, Z), (x0, y0))) for n, q in dict(hilo=(19.72, -155.05), honolulu=(21.32, -157.92), kahului=(20.90, -156.43), event=(20.62, -156.05)).items()})
