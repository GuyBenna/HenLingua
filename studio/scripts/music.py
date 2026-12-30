"""Music beds and hit sounds for the second round of concepts, synthesised from scratch (no licences).
Run: python3 scripts/music.py   (needs numpy)   -> public/sfx/*.wav"""
import numpy as np, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from sfx import SR, T, lp, hp, bp, noise, env, save, sweep, whoosh, rng
def verb(x, d=1.8, wet=.3, bright=3500):
    ir = lp(noise(d), bright) * np.exp(-T(d) * 4.6 / d * 1.5); n = len(x) + len(ir); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n); y /= np.abs(y).max() + 1e-9; m = np.abs(x).max(); tail = y[len(x):]; y = y[:len(x)]; y[:len(tail)] += tail[:len(y)]; return x + y * m * wet   # tail wraps, so beds loop
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(x, y, at, g=1.):
    s = int(at * SR) % len(x); k = min(len(y), len(x) - s); x[s:s + k] += y[:k] * g
    if k < len(y): x[:len(y) - k] += y[k:] * g
def kick(f=48, d=.32, c=150): t = T(d); return np.sin(2 * np.pi * (f * t + c / 30 * (1 - np.exp(-t * 30)))) * np.exp(-t * 9) + hp(noise(d), 2000) * np.exp(-t * 160) * .3
def snare(d=.22): t = T(d); return bp(noise(d), 900, 7000) * np.exp(-t * 19) + .6 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26)
def hat(d=.05): return hp(noise(d), 7000) * np.exp(-T(d) * 80)
def snap(d=.14): return bp(noise(d), 1300, 3600) * (np.exp(-T(d) * 55) + .4 * np.exp(-np.abs(T(d) - .018) * 160))
def pluck(m, d=.5, dec=7, h=(1, .5, .25, .12)): t = T(d); return sum(a * np.sin(2 * np.pi * hz(m) * (i + 1) * t) * np.exp(-t * dec * (1 + i * .6)) for i, a in enumerate(h)) * env(len(t), .003, .03)
def marimba(m, d=.45): t = T(d); return (np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 9) + .35 * np.sin(2 * np.pi * hz(m) * 3.98 * t) * np.exp(-t * 30)) * env(len(t), .002, .03)
def saw(m, d, fc=700, dec=3): t = T(d); f = hz(m); return lp(sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 16)), fc) * np.exp(-t * dec) * env(len(t), .004, .03)
def epiano(m, d=1.6): t = T(d); f = hz(m); return np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t * 5) * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 2.2) * env(len(t), .004, .1)
def bars(bpm, n): b = 60 / bpm; return np.zeros(int(round(SR * b * 4 * n))), b

def dark():      # 88 bpm: sub pulse, clock, sparse low piano
    x, b = bars(88, 8); L = len(x) / SR; t = T(L)[:len(x)]
    for f, a in ((36.7, .8), (55, .45), (73.4, .3), (110.2, .12)): k = round(f * L) / L; x += a * .16 * np.sin(2 * np.pi * k * t) * (1 + .3 * np.sin(2 * np.pi * 2 / L * t))
    for i in range(32): add(x, kick(38, .5), i * b, .5 if i % 4 == 0 else 0); add(x, kick(38, .4), i * b + b * .5, .3 if i % 4 == 0 else 0); add(x, hat(.03), i * b, .22); add(x, hat(.03), i * b + b / 2, .10)
    y = np.zeros(len(x)); 
    for i, m in enumerate([62, 65, 69, 68, 62, 65, 70, 69]): add(y, pluck(m, 2.4, 2.2, (1, .4, .22, .1)), i * 4 * b, .42); add(y, pluck(m - 12, 2.4, 2), i * 4 * b, .35); add(y, pluck(m + 3 if i % 2 else m + 7, 1.8, 2.6), (i * 4 + 2.5) * b, .2)
    return x + verb(y, 3.2, .8, 2500)
def play():      # 116 bpm: marimba and snaps
    x, b = bars(116, 8); y = np.zeros(len(x)); ch = [(60, 63, 67, 72), (56, 60, 63, 68), (58, 62, 65, 70), (55, 59, 62, 67)]
    for bar in range(8):
        c = ch[bar % 4]
        for i, n in enumerate((0, 2, 1, 3, 2, 1, 3, 2)): add(y, marimba(c[n]), (bar * 4 + i / 2) * b, .5 if i in (0, 3, 6) else .32)
        for q, g in ((0, .9), (1.5, .6), (2, .8), (3.5, .5)): add(x, saw(c[0] - 24, .3, 420, 5), (bar * 4 + q) * b, .55 * g)
        for q in (0, 2, 2.5): add(x, kick(50, .25), (bar * 4 + q) * b, .7)
        for q in (1, 3): add(x, snap(), (bar * 4 + q) * b, .75)
        for q in range(8): add(x, hat(), (bar * 4 + q / 2) * b, .10 if q % 2 else .05)
    return x + verb(y, 1.1, .3)
def drive():     # 128 bpm: bass ostinato
    x, b = bars(128, 8); y = np.zeros(len(x))
    for bar in range(8):
        r = (33, 33, 36, 31)[bar % 4]
        for i in range(16): add(x, np.tanh(3 * saw(r + (12 if i in (3, 6, 11, 14) else 0), .13, 900, 9)), (bar * 4 + i / 4) * b, .34)
        for q in range(4): add(x, kick(46, .3), (bar * 4 + q) * b, 1.0); add(x, hat(.06), (bar * 4 + q + .5) * b, .3); add(x, snare(), (bar * 4 + q) * b, .55 if q in (1, 3) else 0)
        add(y, saw(r + 36, 1.6, 1500, 1.4) + saw(r + 43, 1.6, 1400, 1.4), bar * 4 * b, .16)
    return np.tanh(1.1 * (x + verb(y, 2, .6)))
def lofi():      # 86 bpm: dusty beat under a paper collage
    x, b = bars(86, 8); y = np.zeros(len(x)); ch = [(50, 57, 60, 65), (55, 58, 62, 65), (48, 55, 58, 63), (53, 57, 60, 64)]
    for bar in range(8):
        for q in (0, 2.5): [add(y, epiano(m, 1.7), (bar * 4 + q) * b + .012 * i, .22) for i, m in enumerate(ch[bar % 4])]
        for q, m in ((0, 0), (1.5, 0), (2.5, 7)): add(x, saw(ch[bar % 4][0] - 12 + m, .45, 300, 3), (bar * 4 + q) * b, .75)
        for q in (0, 1.75, 2.5): add(x, kick(50, .3), (bar * 4 + q) * b, .95)
        for q in (1, 3): add(x, snare(.2), (bar * 4 + q) * b, .55)
        for i in range(8): add(x, hat(), (bar * 4 + i / 2 + (.06 if i % 2 else 0)) * b, .14)
    cr = np.zeros(len(x)); cr[rng.integers(0, len(x), 260)] = rng.uniform(-1, 1, 260); return lp(x + verb(y, 1.4, .35), 6500) + hp(lp(cr, 6000), 900) * .5 + noise(len(x) / SR + .01)[:len(x)] * .004
def race():      # 132 bpm: four on the floor with a rising arpeggio
    x, b = bars(132, 8); y = np.zeros(len(x)); ch = [(57, 60, 64, 69), (53, 57, 60, 65), (60, 64, 67, 72), (55, 59, 62, 67)]
    for bar in range(8):
        c = ch[bar % 4]
        for i in range(16): add(y, pluck(c[i % 4] + 12 * ((i // 4) % 2), .28, 11, (1, .7, .45, .3)), (bar * 4 + i / 4) * b, .30 if i % 4 else .42)
        for i in range(8): add(x, saw(c[0] - 24, .2, 600, 6), (bar * 4 + i / 2 + .25) * b, .5)
        for q in range(4): add(x, kick(50, .28), (bar * 4 + q) * b, 1.0); add(x, hat(.07), (bar * 4 + q + .5) * b, .34); add(x, snap(), (bar * 4 + q) * b, .7 if q in (1, 3) else 0)
    return np.tanh(x + verb(y, 1.2, .35))
def quiz():      # 120 bpm: tick, tock and a nervous bass
    x, b = bars(120, 4); y = np.zeros(len(x))
    for i in range(16): add(x, pluck(96 if i % 2 == 0 else 91, .08, 60), i * b, .55); add(x, saw(38 if i % 8 < 6 else 37, .35, 500, 5), i * b, .8); add(x, kick(44, .3), i * b, .7 if i % 2 == 0 else 0); add(x, hat(.03), (i + .5) * b, .22)
    for i, m in enumerate((74, 75, 74, 73)): add(y, pluck(m, 1.2, 3), i * 4 * b + b * 3, .22)
    return x + verb(y, 2, .7)
def pad(m, d, fc=1400, w=.006):   # three detuned saws, slow attack
    t = T(d); x = sum(sum(np.sin(2 * np.pi * hz(m) * (1 + q * w) * k * t + q * k) / k for k in range(1, 9)) for q in (-1, 0, 1)); return lp(x, fc) * env(len(t), .35, .6)
def pump(x, b, depth=.6):   # everything ducks under the kick
    t = np.arange(len(x)) / SR % b / b; return x * (1 - depth * np.exp(-t * 5.5))
def tom(f=70, d=.9): t = T(d); return (np.sin(2 * np.pi * (f * t + 1.6 * (1 - np.exp(-t * 18)))) * np.exp(-t * 5) + bp(noise(d), 150, 900) * np.exp(-t * 26) * .7)
def soar():      # 122 bpm: wide chords over a running pulse, for the race and the climb
    x, b = bars(122, 8); y = np.zeros(len(x)); z = np.zeros(len(x)); ch = [(45, 57, 60, 64, 67), (41, 53, 57, 60, 64), (48, 55, 60, 64, 71), (43, 55, 59, 62, 69)]
    for i in range(4):
        c = ch[i]
        for m in c[1:]: add(z, pad(m, b * 8.4, 1500 + 250 * i), i * 8 * b, .10)
        for k in range(32): add(y, pluck(c[1 + (k * 3) % 4] + 12 * (1 + (k // 8) % 2), .32, 9, (1, .55, .3, .15)), (i * 8 + k / 4) * b, (.24 if k % 4 else .36) * (.7 + .3 * math.sin(k / 5)))
        for k in range(16): add(x, saw(c[0] - 12 * (c[0] > 44), .24, 420, 5), (i * 8 + k / 2) * b, .55 if k % 2 else .35)
        for q in range(8): add(x, kick(47, .34, 170), (i * 8 + q) * b, 1.0); add(x, hat(.05), (i * 8 + q + .5) * b, .30); add(x, hat(.03), (i * 8 + q + .25) * b, .10); add(x, snap(), (i * 8 + q) * b, .55 if q % 2 else 0)
    return np.tanh(.95 * (x + pump(z + verb(z, 2.4, .4), b, .65) + pump(y, b, .3) + verb(y, 1.8, .45)))
def storm():     # 96 bpm: a drone that breathes, drums far away, a clock on top
    x, b = bars(96, 8); y = np.zeros(len(x)); z = np.zeros(len(x))
    for i, (r, m3) in enumerate(((38, 53), (38, 53), (34, 53), (36, 52))):
        for m in (r, r + 12, r + 19, m3, m3 + 7): add(z, pad(m, b * 8.6, 520 if m < 50 else 900, .009), i * 8 * b, .15 if m < 50 else .07)
        for k, g in ((0, 1), (1.5, .55), (2, .7), (4, .9), (5.5, .5), (6.5, .45), (7, .6), (7.5, .5)): add(y, tom(62 if g > .6 else 84), (i * 8 + k) * b, g * .8)
        for k in range(32): add(x, hat(.02), (i * 8 + k / 4) * b, .16 if k % 4 == 0 else .07)
        for k in range(16): add(x, saw(r, .22, 260, 6), (i * 8 + k / 2) * b, .55)
        add(y, pluck(m3 + 24, 1.8, 2.4), (i * 8 + 3) * b, .13); add(y, pluck(m3 + 23, 1.8, 2.4), (i * 8 + 7) * b, .10)
    return np.tanh(1.05 * (x + z + verb(z, 3, .3) + y * .9 + verb(y, 2.6, .55, 1800)))
def chase():     # 112 bpm: plucked strings, dry drums and a bass that keeps walking
    x, b = bars(112, 8); y = np.zeros(len(x)); z = np.zeros(len(x)); ch = [(38, 62, 65, 69), (36, 60, 64, 67), (34, 58, 62, 65), (33, 57, 61, 64)]
    for i in range(4):
        c = ch[i]
        for m in c[1:]: add(z, pad(m, b * 8.3, 800), i * 8 * b, .07)
        for k in range(32):
            if k % 8 in (0, 3, 4, 6, 7): add(y, pluck(c[1 + k % 3] + 12 * (k % 8 == 6), .20, 15, (1, .7, .5, .35)), (i * 8 + k / 4) * b, .34)
        for k, o in ((0, 0), (1.5, 0), (2, 12), (3, 7), (4, 0), (5.5, 0), (6, 12), (7, 10)): add(x, saw(c[0] + o, .28, 520, 5), (i * 8 + k) * b, .75)
        for q in range(8): add(x, kick(50, .28), (i * 8 + q) * b, .95 if q % 2 == 0 else 0); add(x, kick(50, .24), (i * 8 + q + .5) * b, .6 if q % 4 == 2 else 0); add(x, snare(), (i * 8 + q) * b, .34 if q % 2 else 0); add(x, hat(.035), (i * 8 + q + .5) * b, .22); add(x, hat(.02), (i * 8 + q + .25) * b, .08); add(x, hat(.02), (i * 8 + q + .75) * b, .10)
    return np.tanh(1.05 * (x + pump(z, b * 2, .4) + y + verb(y, 1.1, .3)))
if __name__ == '__main__':
    if sys.argv[1:]:   # only the named beds
        for n in sys.argv[1:]: save(n, globals()[n[3:]](), .7)
        sys.exit()
    for n, fn in dict(mx_dark=dark, mx_play=play, mx_drive=drive, mx_lofi=lofi, mx_race=race, mx_quiz=quiz, mx_soar=soar, mx_storm=storm, mx_chase=chase).items(): save(n, fn(), .7)
    t = T(.62); g = (np.sin(2 * np.pi * 1.0 * t * 4) > -.2).astype(float); one = bp(sum(np.sin(2 * np.pi * 395 * k * T(.34)) / k for k in range(1, 18)), 300, 4200) * env(len(T(.34)), .01, .03); save('horn', np.tile(np.concatenate([one, np.zeros(int(SR * .26))]), 4), .55)
    d = 2.4; t = T(d); c = 1.0; dop = 1 + .22 * np.tanh((c - t) * 4); a = 1 / (.12 + np.abs(t - c)) ** 1.1; n = noise(d); lo, hi = lp(n, 420), lp(n, 2600); w = 1 / (1 + np.exp((t - c) * 6)); save('flyby', (lo * 3.4 * (1 - w * .5) + hi * w + .12 * np.sin(2 * np.pi * np.cumsum(1350 * dop) / SR)) * a * env(len(t), .3, .8), .9)
    t = T(.7); save('thud', (np.sin(2 * np.pi * (55 * t + 3 * (1 - np.exp(-t * 30)))) * np.exp(-t * 9) + bp(noise(.7), 200, 1600) * np.exp(-t * 22) * 1.6 + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 16) * .10 for f in (311, 547, 893))), .9)
    t = T(1.4); save('clank', sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, q in ((523, 5), (1187, 7), (1913, 9), (2741, 12), (3877, 16))) + hp(noise(1.4), 2500) * np.exp(-t * 60) * 2, .7)
    t = T(2.6); save('explode', np.tanh(2.2 * (lp(noise(2.6), 240) * 9 * np.exp(-t * 2.4) + bp(noise(2.6), 400, 5000) * np.exp(-t * 9) * 1.8 + np.sin(2 * np.pi * np.cumsum(75 * np.exp(-t * 2.5) + 28) / SR) * np.exp(-t * 2.2))), .95)
    t = T(.05); save('click', hp(noise(.05), 1500) * np.exp(-t * 170) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 120) * .6, .7); save('pop', sweep(420, 980, .07) * env(len(T(.07)), .003, .04), .45)
    t = T(1.8); save('hiss', hp(noise(1.8), 2600) * np.exp(-t * 1.7) * env(len(t), .02, .4), .5); r = noise(1.1); t = T(1.1); save('rip', bp(r, 500, 6500) * (np.abs(np.sin(2 * np.pi * np.cumsum(28 + 60 * t) / SR)) ** .4) * env(len(t), .01, .3) + lp(noise(1.1), 200) * 3 * np.exp(-t * 4), .85)
    s = np.zeros(int(SR * .22)); 
    for at in (0, .07): k = hp(noise(.03), 1800) * np.exp(-T(.03) * 130); s[int(at * SR):int(at * SR) + len(k)] += k
    save('shutter', s, .7); t = T(.35); save('paper', bp(noise(.35), 1500, 8000) * np.abs(np.sin(2 * np.pi * 7 * t)) * env(len(t), .02, .12), .5)
    t = T(.9); save('right', sum(np.concatenate([np.zeros(int(SR * i * .09)), pluck(m, .9 - i * .09, 5)[:int(SR * .9) - int(SR * i * .09)]])[:len(t) - 2] for i, m in enumerate((72, 76, 79, 84))), .6)
    t = T(.16); save('beep', np.sin(2 * np.pi * 880 * t) * env(len(t), .004, .05), .5); t = T(.5); save('beep_hi', (np.sin(2 * np.pi * 1320 * t) + .4 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t * 7) * env(len(t), .004, .05), .55)
    t = T(1.5); save('heart', sum(np.concatenate([np.zeros(int(SR * a)), kick(42, .4)[:int(SR * .4)] * g, np.zeros(len(t))])[:len(t)] for a, g in ((0, 1), (.24, .7))), .9)
    t = T(2.2); save('drop', np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 1.6) + 26) / SR) * np.exp(-t * 1.3) * env(len(t), .01, .5), .9); save('rise', bp(noise(2.0), 300, 6000) * (T(2.0) / 2) ** 3 + sweep(120, 900, 2.0, 1.6) * (T(2.0) / 2) ** 2.5 * .5, .7)
    save('gust', whoosh(2.2, 180, 1200), .8)
