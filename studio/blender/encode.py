"""Rendered frames -> clips for the edit. python3 blender/encode.py [scene/shot ...]
scene/shot@17-54 makes a half-speed clip of those frames: <scene>-<shot>-slow.mp4
Shots rendered on every second frame are filled in with motion-compensated interpolation; where the camera moves fast, render the odd frames too. -> public/3d/<scene>-<shot>.mp4"""
import os, sys, glob, subprocess, shutil, tempfile
H = os.path.dirname(os.path.abspath(__file__)); SRC, OUT = f'{H}/../out/3d', f'{H}/../public/3d'; os.makedirs(OUT, exist_ok=True)
LIFT = {'n3/walk': 'eq=gamma=1.5:contrast=1.08:saturation=1.15,', **{f'n2/{s}': 'eq=gamma=1.35:contrast=1.1:saturation=1.1,' for s in ('plug', 'equal')}}   # shots that came out too dark for a phone
# the p-series gets a finishing grade: light blooms around bright things, and a little more colour and contrast
BLOOM = "format=gbrp,split[a][b];[b]curves=all='0/0 0.70/0 1/1',gblur=sigma={s}:steps=2,eq=saturation=1.6[c];[a][c]blend=all_mode=screen:all_opacity={o},eq=contrast=1.08:saturation=1.16,"
def grade(d): return BLOOM.format(s=34, o=.85) if d.startswith('p3') else BLOOM.format(s=22, o=.35) if d[0] == 'p' else LIFT.get(d, '')
for d in sys.argv[1:] or [os.path.relpath(x[:-5], SRC) for x in sorted(glob.glob(f'{SRC}/*/*/done'))]:
    d, _, cut = d.partition('@')
    if cut:
        a, b = map(int, cut.split('-')); to = f"{OUT}/{d.replace('/', '-')}-slow.mp4"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-start_number', str(a), '-i', f'{SRC}/{d}/%04d.jpg', '-vf', 'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,unsharp=5:5:0.45:5:5:0', '-frames:v', str((b - a) * 2), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', to], check=True); print(to, flush=True); continue
    F = sorted(glob.glob(f'{SRC}/{d}/*.jpg')); N = int(open(f'{SRC}/{d}/done').read()) if os.path.exists(f'{SRC}/{d}/done') else len(F); idx = [int(os.path.basename(f)[:4]) for f in F]; half = len(idx) < N; to = f"{OUT}/{d.replace('/', '-')}.mp4"
    with tempfile.TemporaryDirectory() as t:
        for k, f in enumerate(f for f, i in zip(F, idx) if not half or i % 2 == 0): os.symlink(os.path.abspath(f), f'{t}/{k:04d}.jpg')
        if half:   # fill in the gaps, then put every frame that was really rendered back in its place
            os.mkdir(f'{t}/all'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i', f'{t}/%04d.jpg', '-vf', 'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop_duration=0.2', '-frames:v', str(N), '-start_number', '0', '-q:v', '1', f'{t}/all/%04d.jpg'], check=True)
            for f in F: shutil.copy(f, f'{t}/all/')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', f"{t}/{'all/' if half else ''}%04d.jpg", '-vf', 'scale=1080:1920:flags=lanczos,' + grade(d) + 'unsharp=5:5:0.45:5:5:0', '-frames:v', str(N), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', to], check=True)
    print(d, len(F), 'frames', '(x2)' if half else '', f'{os.path.getsize(to) / 1e6:.1f}MB', flush=True)
