import React from 'react';
import {AbsoluteFill} from 'remotion';
import line from '../data/track/p2-line.json';
import {p} from '../lib/anim';
import {Illustration} from '../lib/callout';
import {at, C, cap, Chip, Countdown, life, Num, Pin, steps, Tape, Track} from '../lib/hud';
import {word} from '../lib/timeline';
import {Captions, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
/** One climb from a Cessna to the highest a jet has flown. Facts: docs/research.md, p2. */
const ID = 'p2-lift', SRC = ['hook', 'cessna', 'jet', 'line', 'bird', 'record', 'down'], ALT = [63000, 14000, 41000, 63000, 85000, 123500, 10000];
const NAME: (React.ReactNode | null)[] = [null, 'ססנה 172', 'בואינג 737', null, 'SR-71 בלקבירד', 'מיג 25', null];
export const P2Lift: React.FC = () => {
  const {f, B, end} = useBeats(ID), ft = steps(f, ID, ALT), hot = ft > 62000 && ft < 64500 && (f < B[1].from - 3 || (f >= B[3].from && f < B[4].from - 3)), L = at(line as unknown as Track, 'line', f - B[3].from), G = at(line as unknown as Track, 'glass', f - B[3].from);
  const i = B.reduce((a, b) => (f >= b.from ? b.i : a), 0), t15 = word(B[2], '15'), rec = word(B[5], '123');
  return (
    <AbsoluteFill style={{background: '#030A16'}}>
      {SRC.map((s, k) => <Shot key={s} src={`p2-${s}`} from={k ? B[k].from : 0} to={k === 6 ? end : B[k].to} whip={k === 0 || k === 6 ? undefined : k === 1 ? 'up' : 'down'} />)}
      <Vignette a={0.3} bottom={0.55} />
      <Tape ft={ft} c={hot ? C.red : f >= B[6].from + 20 ? C.amber : C.ink} marks={[[63000, 'קו ארמסטרונג', C.red], [10000, 'חמצן', C.amber]]} o={p(f, 1, 6)} />
      {NAME[i] && <div key={i} style={{position: 'absolute', top: 205, left: 0, right: 0, textAlign: 'center', opacity: life(f, B[i].from + 3, B[i].to), transform: `translateY(${(1 - p(f, B[i].from + 3, B[i].from + 12)) * 24}px)`}}><Chip size={54}>{NAME[i]}</Chip></div>}
      <Countdown a={t15 - 3} z={B[2].to} x={770} y={470} from={15} r={165} />
      {f >= B[3].from && f < B[3].to && <><Pin a={word(B[3], 'קו', -4)} z={B[3].to} x={Math.min(820, Math.max(560, L.x))} y={L.y} dx={60} dy={-170} c={C.red} size={50} solid>קו ארמסטרונג</Pin><Pin a={word(B[3], 'רותחים', -4)} z={B[3].to} x={G.x + 60} y={G.y} dx={210} dy={250} c={C.cyan} size={48}>מים ב־<Num size={52} c={C.cyan}>37°</Num></Pin></>}
      {f >= rec - 3 && f < B[5].to && <div style={{position: 'absolute', top: 320, left: 340, right: 40, textAlign: 'center', opacity: life(f, rec - 3, B[5].to), transform: `scale(${1 + 0.12 * Math.exp(-Math.max(0, f - rec) / 3)})`}}><Num size={176} c={C.amber}>123,523</Num><div style={{marginTop: 18, opacity: p(f, word(B[5], '1977', -3), word(B[5], '1977', 5))}}><Chip c={C.amber} solid size={46}>שיא עולם מאז 1977</Chip></div></div>}
      <Illustration />
      <Captions id={ID} s={cap} />
      <Voice id={ID} />
      <Music s="mx_soar" id={ID} v={0.4} duck={0.5} mute={[[B[3].from - 3, B[3].from + 5], [B[6].from - 4, B[6].from + 8]]} />
      <Sfx at={0} s="hiss" v={0.45} /><Sfx at={0} s="boom" v={0.4} /><Sfx at={0} s="bed_wind" v={0.22} len={end} />
      {[1, 2, 3, 4, 5].map((k) => <React.Fragment key={k}><Sfx at={B[k].from - 4} s={k === 1 ? 'whoosh_down' : 'whoosh'} v={0.5} /><Sfx at={B[k].from + 14} s="thud" v={0.35} /></React.Fragment>)}
      <Sfx at={B[1].from} s="bed_prop" v={0.35} len={B[1].to - B[1].from} /><Sfx at={B[2].from} s="bed_jet" v={0.3} len={t15 - B[2].from} /><Sfx at={t15 - 3} s="heart" v={0.7} /><Sfx at={t15 + 30} s="heart" v={0.7} rate={1.2} /><Sfx at={B[3].from + 20} s="hiss" v={0.5} /><Sfx at={word(B[3], 'רותחים')} s="hiss" v={0.45} rate={0.8} /><Sfx at={B[4].from + 2} s="flyby" v={0.55} rate={1.3} /><Sfx at={B[5].from - 2} s="rise" v={0.4} /><Sfx at={rec} s="boom" v={0.55} />
      <Sfx at={B[6].from - 2} s="whoosh_down" v={0.7} /><Sfx at={B[6].from + 20} s="gust" v={0.5} /><Sfx at={B[6].from + 22} s="bed_prop" v={0.35} len={end - B[6].from - 22} /><Sfx at={word(B[6], '10,000')} s="pop" v={0.6} />
    </AbsoluteFill>
  );
};
