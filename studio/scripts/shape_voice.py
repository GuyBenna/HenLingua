"""Shapes raw narration into the channel's sound: deep, close and a little fast. Also aligns every caption word to the voice.
python3 scripts/shape_voice.py <raw folder> <asr json> <out folder>   (needs numpy, librosa, soundfile, ffmpeg with rubberband)
raw: <id>/<line>.wav   asr json: {"n1.0": {"f0": 110, "words": [[start, end, "word"], ...]}}"""
import sys, json, re, os, subprocess, difflib
import soundfile as sf
RAW, ASR, OUT = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); TEMPO, PITCH = float(os.environ.get('TEMPO', 1.13)), float(os.environ.get('PITCH', 106))
E = json.load(open(f'{HERE}/../src/data/episodes.json')); A = json.load(open(ASR)); WJ = f'{HERE}/../src/data/words.json'; T = json.load(open(WJ)) if os.path.exists(WJ) else {}   # episodes without new recordings keep their timing
clean = lambda s: re.sub(r'[^א-תA-Za-z0-9]', '', s).replace('וו', 'ו').replace('יי', 'י')
for e in E:
    if not os.path.exists(f"{RAW}/{e['id']}/0.wav"): continue
    os.makedirs(f"{OUT}/{e['id']}", exist_ok=True); T[e['id']] = []
    for i, l in enumerate(e['lines']):
        r = A.get(f"{e['id'][:2]}.{i}"); src = f"{RAW}/{e['id']}/{i}.wav"
        if not r or not os.path.exists(src): print('missing', e['id'], i); T[e['id']].append(None); continue
        d = sf.info(src).duration; k = min(1.04, max(.80, PITCH / r['f0'])) if PITCH else 1; to = f"{OUT}/{e['id']}/{i}.wav"
        # PITCH=0: the voice is already deep and natural, so it is only cleaned up, never shifted
        natural = f"atempo={TEMPO},highpass=f=55,equalizer=f=300:t=q:w=1:g=-1.5,equalizer=f=3600:t=q:w=.8:g=1.5,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=120:makeup=1.5"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af', natural if not PITCH else f"rubberband=tempo={TEMPO}:pitch={k:.4f}:formant=preserved:pitchq=quality,highpass=f=55,equalizer=f=120:t=q:w=.9:g=3.5,equalizer=f=320:t=q:w=1:g=-2,equalizer=f=3400:t=q:w=.8:g=2.5,acompressor=threshold=-22dB:ratio=3.2:attack=6:release=90:makeup=2", '-ar', '44100', to], check=True)
        dur = sf.info(to).duration; q = dur / d; cap = [w.replace('*', '') for w in l['cap'].split()]; aw = [(s * q, en * q, clean(w)) for s, en, w in r['words']]; n, m = len(cap), len(aw)
        # monotone alignment by spelling; words the recogniser wrote differently are spread between their neighbours
        S = [[0.0] * (m + 1) for _ in range(n + 1)]; B = {}
        for a in range(1, n + 1):
            for b in range(1, m + 1):
                z = difflib.SequenceMatcher(None, clean(cap[a - 1]), aw[b - 1][2]).ratio(); o = [(S[a - 1][b], (a - 1, b, 0)), (S[a][b - 1], (a, b - 1, 0))] + ([(S[a - 1][b - 1] + z, (a - 1, b - 1, 1))] if z > .55 else []); S[a][b], B[a, b] = max(o, key=lambda x: x[0])
        at = [None] * n; a, b = n, m
        while a and b:
            x, y, hit = B[a, b]
            if hit: at[a - 1] = aw[b - 1][:2]
            a, b = x, y
        W = [max(1, len(clean(c))) for c in cap]; j = 0
        while j < n:
            if at[j]: j += 1; continue
            z = j
            while z < n and not at[z]: z += 1
            s0 = at[j - 1][1] if j else 0.0; s1 = at[z][0] if z < n else dur; tot = sum(W[j:z]); s = s0
            for x in range(j, z): w = (s1 - s0) * W[x] / tot; at[x] = (s, s + w); s += w
            j = z
        T[e['id']].append([[round(max(0, s), 3), round(min(dur, en), 3)] for s, en in at]); print(e['id'], i, f'{dur:.2f}s', f"{len(l['say'].split()) / dur:.1f} w/s", f'pitch x{k:.2f}', sum(1 for x in B.values() if x[2]) and '', ' '.join(f'{c}@{s:.1f}' for c, (s, _) in zip(cap, at)))
json.dump(T, open(f'{HERE}/../src/data/words.json', 'w'), ensure_ascii=False)
