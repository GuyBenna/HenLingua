"""n4 'roof': transparent stills of a 737-200, whole and torn, later printed as paper cut-outs (scripts/paper.py)."""
from sets import *
W2, H2 = 2000, 900
s = reset(24, 3, exposure=.35); s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; world_color((.8, .85, .9), .7); sun((38, 0, 20), 4); s.render.resolution_x, s.render.resolution_y = W2, H2
tx = jet_texture('aloha', top=(235, 235, 232), belly=(150, 150, 150), stripe=(205, 90, 30)); jet, _, fus = airliner('al', tx, tail=(.75, .2, .05), winglets=False, slim=True); c = camera(50); c.data.type = 'ORTHO'; c.data.sensor_fit = 'HORIZONTAL'; c.data.ortho_scale = 36; c.location = (16.7, -60, 3.0); c.rotation_euler = (math.radians(88), 0, 0)
out_ = os.environ.get('OUT', os.path.join(HERE, 'tex')); X0, X1 = 5.3, 10.8
def still(n): s.render.filepath = os.path.join(out_, n); bpy.ops.render.render(write_still=True); print('STILL', n, flush=True)
def jag(up):   # cutter with a ragged lower edge
    r = random.Random(3); lo = [(X0 + (X1 - X0) * i / 22, -.05 + r.uniform(-.28, .28) - .25 * math.sin(i)) for i in range(23)]; P = lo + [(X1 + .25, 1.2), (X1, 2.6), (X0, 2.6), (X0 - .2, 1.2)]; return loft('cut', [[(x, y, z) for x, z in P] for y in (-3, 3)])
still('jet-whole.png'); whole = fus.data.copy(); m = fus.modifiers.new('s', 'SOLIDIFY'); m.thickness = .06; dk = mat('ins', (.10, .09, .08), .9); fus.data.materials.append(dk); m.material_offset = 1; m.material_offset_rim = 1; boolean(fus, jag(0)); mt = mat('rib', (.45, .46, .47), .5, .4)
box('fl', (6.2, 3.3, .08), (8.05, 0, -.45), dk, 0, jet)
for k in range(6):
    for y in (-1.3, -.8, .8, 1.3): q = seat((6.1 + k * .82, y, -.42), jet, (.05, .05, .06), 90)
for k in range(11): x = X0 + .1 + k * .53; tube('rb', [(x, 1.85 * math.cos(a), 1.98 * math.sin(a)) for a in (math.radians(v) for v in range(-20, 14, 3))], .035, mt, jet)
still('jet-torn.png')
for o in list(jet.children_recursive): o.hide_render = True
fus.data = whole; fus.hide_render = False; boolean(fus, jag(0), 'INTERSECT'); still('jet-roof.png')
