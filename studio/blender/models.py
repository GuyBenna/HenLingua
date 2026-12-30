"""Real aircraft models (Objaverse / Sketchfab, CC BY; credits in docs/credits.md), turned to one convention: nose +X, up +Z, metres."""
from lib import *
import numpy as np
DIR = os.path.join(HERE, 'tex', 'models')
# file, real length (m), yaw to bring the nose to +X (None = measure), pitch fix, gear line (parts that reach below this share of the length are wheels)
SPEC = dict(c172=('71b2f71d', 8.28, 180, 0, None), b737=('73d0cd0c', 39.5, None, 0, None), sr71=('908985d8', 32.74, None, 0, .045), iss=('f6e4f7ba', 109, 90, 0, None), mig25=('afe67617', 23.8, None, 0, .055), b787=('b6984cf3', 62.8, None, 0, None), concorde=('6d952903', 61.7, None, None, None), f15=('f874bffa', 19.43, 0, 0, None), engine=('74c6acee', 4.0, 0, 0, None), eagle=('30203bf3', 1.0, 0, 0, None), x15=('bf491206', 15.45, 180, 0, None))
FLIP = {'b737': 1, 'sr71': 1, 'mig25': 1, 'b787': 1, 'concorde': 1}
def load(kind, join=True, wheels=False, real=None):
    f, length, yaw, pitch, gear = SPEC[kind]; before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{DIR}/{f}.glb'); new = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update(); M = [o for o in new if o.type == 'MESH' and o.name.split('.')[0] != 'Icosphere']
    pts = lambda o: np.array([o.matrix_world @ v.co for v in o.data.vertices]).reshape(-1, 3)
    P = {o.name: pts(o) for o in M}; A = np.vstack(list(P.values())); lo, hi = A.min(0), A.max(0); L = (hi - lo).max()
    if gear is not None and not wheels:
        bad = [o for o in M if P[o.name][:, 2].min() - lo[2] < gear * L and np.ptp(P[o.name][:, :2], 0).max() < .3 * L]; M = [o for o in M if o not in bad]; A = np.vstack([P[o.name] for o in M])
    X = Matrix.Identity(3)
    if yaw is None:
        c = A.mean(0); _, _, v = np.linalg.svd((A - c)[::max(1, len(A) // 60000)], full_matrices=False); a = v[0] * np.sign(v[0][0] or 1); a = a / np.linalg.norm(a); yaw = -math.degrees(math.atan2(a[1], a[0])); X = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        if FLIP.get(kind, 0) and flip_needed(A, X): X = Matrix.Rotation(math.pi, 3, 'Z') @ X
        if pitch is None: b = X @ Vector(a if (X @ Vector(a)).x > 0 else -a); X = Matrix.Rotation(math.atan2(b.z, b.x), 3, 'Y') @ X
    else: X = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    B = A @ np.array(X).T; lo, hi = B.min(0), B.max(0); k = (real or length) / (hi - lo)[0]; mid = (lo + hi) / 2; T = Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-Vector(mid)) @ X.to_4x4(); root = empty(kind)
    WM = {o.name: T @ o.matrix_world for o in M}
    for o in M:
        w = WM[o.name]; me = o.data if o.data.users == 1 else o.data.copy(); o.data = me; o.parent = None; o.modifiers.clear() if not me.shape_keys else None; me.transform(w); o.matrix_world = Matrix.Identity(4); o.parent = root
    for o in new:
        if o not in M: bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    return root, M
def flip_needed(A, X):
    """the tail is the taller end"""
    B = A @ np.array(X).T; x = B[:, 0]; a, b = np.quantile(x, [.0, 1.]); s = (b - a) * .16; return B[x > b - s][:, 2].max() < B[x < a + s][:, 2].max() and False or B[x > b - s][:, 2].max() > B[x < a + s][:, 2].max()
def mats_of(M): return {m.name: m for o in M for m in o.data.materials if m}
def tune(M, rough=None, coat=None, metal=None, spec=None, sat=None):
    for m in mats_of(M).values():
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        for key, v in (('Roughness', rough), ('Coat Weight', coat), ('Metallic', metal), ('Specular IOR Level', spec)):
            if v is not None:
                for l in list(b.inputs[key].links): m.node_tree.links.remove(l)
                b.inputs[key].default_value = v
