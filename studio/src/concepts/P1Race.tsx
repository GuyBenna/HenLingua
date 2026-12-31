import React from 'react';
import {AbsoluteFill} from 'remotion';
import board from '../data/track/p1-board.json';
import hook from '../data/track/p1-hook.json';
import {p} from '../lib/anim';
import {Illustration} from '../lib/callout';
import {at, C, cap, Chip, F, Figure, life, Num, Pin, Scrim, Track} from '../lib/hud';
import {word} from '../lib/timeline';
import {Captions, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
/** Four aircraft, one country: how long from Metula to Eilat. Facts: docs/research.md, p1. */
const ID = 'p1-race', hm = (n: number) => `${Math.floor(n / 60)}:${String(Math.floor(n % 60)).padStart(2, '0')}`;
const SRC = ['hook', 'cessna', 'jet', 'bird', 'station', 'board', 'head'];
export const P1Race: React.FC = () => {
  const {f, B, end} = useBeats(ID), M = board as unknown as Track, k5 = f - B[5].from, on5 = f >= B[5].from && f < B[6].from, H = at(hook as unknown as Track, 'eilat', f);
  const run = Math.max(0, Math.min(1, (k5 / 24 - 0.15) / 2.15)), q = run * run * run * (run * (run * 6 - 15) + 10), close = B[5].from + 2.4 * 24;
  return (
    <AbsoluteFill style={{background: '#04101E'}}>
      {SRC.map((s, i) => <Shot key={s} src={`p1-${s}`} from={i ? B[i].from : 0} to={i === 6 ? end : B[i].to} whip={i && i < 5 ? 'left' : i === 5 ? 'down' : undefined} />)}
      <Vignette a={0.3} bottom={0.55} /><Scrim />
      <Pin a={word(B[0], 'אילת', -4)} z={B[0].to} x={Math.max(120, Math.min(960, H.x))} y={H.y} dx={-170} dy={170} c={C.amber} size={52}>אילת <Num size={52} c={C.amber}>417</Num> ק״מ</Pin>
      <Figure a={B[1].from + 2} z={B[1].to} name="ססנה 172" to={110} fmt={hm} unit="שעות" hit={B[1].from + 19} />
      <Figure a={B[2].from + 2} z={B[2].to} name="בואינג 737" to={30} unit="דקות" hit={B[2].from + 19} />
      <Figure a={B[3].from + 2} z={B[3].to} name={<>SR-71 בלקבירד</>} to={7} unit="דקות" c={C.amber} hit={word(B[3], 'שבע')} dur={Math.max(12, word(B[3], 'שבע') - B[3].from)} />
      <Figure a={B[4].from + 2} z={B[4].to} name="תחנת החלל הבינלאומית" to={54} unit="שניות" c={C.cyan} hit={B[4].from + 19} />
      {on5 && <>
        <div style={{position: 'absolute', top: 190, left: 0, right: 0, textAlign: 'center', opacity: life(f, B[5].from + 2, B[6].from)}}><Num size={190}>{hm(q * 7 * 1.0)}</Num><div style={{fontFamily: F.heebo, fontWeight: 800, fontSize: 40, color: '#fff', marginTop: 14, textShadow: '0 2px 12px rgba(0,6,18,.8)'}}>דקות ממטולה</div></div>
        {([['sr71', 'בלקבירד', C.amber, 190, 0], ['b737', '737', C.ink, 190, 0], ['c172', 'ססנה', C.ink, -210, 0]] as const).map(([k, t, c, dx]) => { const z = at(M, k, k5); return z.y > 640 && z.y < 1290 ? <Pin key={k} a={B[5].from + 6} z={k === 'sr71' ? close + 6 : B[6].from} x={z.x} y={z.y} dx={dx} dy={-34} c={c} size={38} dot={false}>{t}</Pin> : null; })}
        {([['metula', 'מטולה', 210], ['eilat', 'אילת', -200], ['rosh', 'ראש פינה', 250]] as const).map(([k, t, dx]) => { const z = at(M, k, k5), a = k === 'rosh' ? word(B[5], 'לראש', -8) : B[5].from + 8; return z.y > 560 && z.y < 1300 ? <Pin key={k} a={a} z={k === 'eilat' ? close : B[6].from} x={z.x} y={z.y} dx={dx} dy={k === 'rosh' ? -50 : 40} c={k === 'rosh' ? C.red : 'rgba(255,255,255,.75)'} size={k === 'rosh' ? 46 : 34} solid={k === 'rosh'}>{t}</Pin> : null; })}</>}
      {f >= B[6].from && <div style={{position: 'absolute', top: 200, left: 0, right: 0, textAlign: 'center'}}>
        <div dir="rtl" style={{opacity: p(f, word(B[6], '120') - 3, word(B[6], '120') + 5), display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 20}}><Num size={190}>120</Num><span style={{fontFamily: F.heebo, fontWeight: 800, fontSize: 60, color: '#fff'}}>קשר</span></div>
        <div style={{margin: '22px auto', height: 4, background: '#fff', opacity: 0.8, width: 560 * p(f, word(B[6], 'שני') - 8, word(B[6], 'שני') + 2)}} />
        <div dir="rtl" style={{opacity: p(f, word(B[6], 'שני') - 3, word(B[6], 'שני') + 5), display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 20, transform: `scale(${1 + 0.1 * Math.exp(-Math.max(0, f - word(B[6], 'שני')) / 3)})`}}><Num size={230} c={C.amber}>2</Num><span style={{fontFamily: F.heebo, fontWeight: 800, fontSize: 66, color: C.amber}}>מייל בדקה</span></div></div>}
      <Illustration />
      <Captions id={ID} s={cap} />
      <Voice id={ID} />
      <Music s="mx_soar" id={ID} v={0.42} duck={0.5} mute={[[B[4].from - 4, B[4].from + 5]]} />
      <Sfx at={0} s="flyby" v={0.6} rate={1.5} /><Sfx at={0} s="bed_jet" v={0.25} len={B[0].to} /><Sfx at={word(B[0], 'אילת', -4)} s="pop" v={0.5} />
      <Sfx at={B[1].from} s="bed_prop" v={0.4} len={B[1].to - B[1].from} /><Sfx at={B[6].from} s="bed_prop" v={0.35} len={end - B[6].from} /><Sfx at={B[2].from} s="bed_jet" v={0.35} len={B[2].to - B[2].from} /><Sfx at={B[3].from + 1} s="flyby" v={0.65} rate={1.3} /><Sfx at={B[4].from} s="bed_wind" v={0.1} len={B[4].to - B[4].from} />
      {[1, 2, 3, 4, 5].map((i) => <React.Fragment key={i}><Sfx at={B[i].from - 4} s="whoosh" v={0.5} /><Sfx at={(i === 3 ? word(B[3], 'שבע') : B[i].from + 19)} s={i === 5 ? 'tick' : 'thud'} v={0.45} /></React.Fragment>)}
      <Sfx at={word(B[5], 'לראש', -8)} s="stamp" v={0.5} /><Sfx at={word(B[6], '120')} s="pop" v={0.6} /><Sfx at={word(B[6], 'שני')} s="right" v={0.45} />
    </AbsoluteFill>
  );
};
