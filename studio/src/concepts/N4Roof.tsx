import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {F} from '../lib/fonts';
import {word} from '../lib/timeline';
import {inOut, mix, p, rand} from '../lib/anim';
import {Captions, Flash, Music, Sfx, useBeats, Voice} from '../lib/ui';

const ID = 'n4-roof', INK = '#1D1A1F', RED = '#D7301F';
const lin = (t: number) => t;
/** A paper piece: placed by its centre, with a contact shadow. */
const Cut: React.FC<{s: string; x: number; y: number; w: number; r?: number; o?: number; sh?: number; style?: React.CSSProperties}> = ({s, x, y, w, r = 0, o = 1, sh = 14, style}) => (
  <Img src={staticFile(`img/${s}.webp`)} style={{position: 'absolute', left: x, top: y, width: w, transform: `translate(-50%,-50%) rotate(${r}deg)`, opacity: o, filter: `drop-shadow(${sh * 0.5}px ${sh}px ${sh * 0.8}px rgba(20,12,4,.42))`, ...style}} />
);
const Pen: React.FC<{d: string; t: number; c?: string; w?: number; len?: number; o?: number}> = ({d, t, c = RED, w = 13, len = 3000, o = 1}) => t <= 0 ? null : <path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" pathLength={len} strokeDasharray={len} strokeDashoffset={len * (1 - t)} opacity={o} filter="url(#rough)" />;
const Hand: React.FC<{x: number; y: number; s: number; children: React.ReactNode; c?: string; r?: number; o?: number; font?: string}> = ({x, y, s, children, c = INK, r = 0, o = 1, font = F.poster}) => <div dir="rtl" style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${r}deg)`, fontFamily: font, fontWeight: font === F.num ? 400 : 700, fontSize: s, lineHeight: 0.95, color: c, whiteSpace: 'nowrap', opacity: o}}>{children}</div>;

export const N4Roof: React.FC = () => {
  const {f: real, B} = useBeats(ID), f = Math.floor(real / 2) * 2, wob = (n: number, a = 0.5) => (rand(Math.floor(f / 4) + n * 17) - 0.5) * a; // cut-outs move on twos, like stop motion
  const n = B.reduce((k, b) => (real >= b.from ? b.i : k), 0), two = word(B[0], 'המטוס', -1), rip = word(B[2], 'נתלשים'), door = word(B[3], 'ורואה', -2), clip = word(B[4], 'כמו', -2), fly = p(f, door, door + 13, (t) => t ** 1.5); // the report: the door was gone, and behind it open sky
  const slam = (a: number) => mix(1.5, 1, p(f, a, a + 5)), cyc = f - B[4].from, breathe = 0.5 - 0.5 * Math.cos(cyc * 0.42), count = Math.round(89680 * p(f, word(B[4], '90,000') - 8, clip, lin));
  const snap = word(B[4], 'ושוב', 4), bend = f >= snap ? 34 : 26 * Math.sin((f - clip) * 0.75);
  const bg = [0, 0, 1, 1, 0, 1, 0][n];
  return (
    <AbsoluteFill style={{background: '#E8DEC8'}}>
      <Img src={staticFile(`img/${bg ? (n === 2 ? 'paper-red' : 'paper-dark') : 'paper'}.jpg`)} style={{position: 'absolute', width: 1080, height: 1920}} />
      <svg width={0} height={0}><defs><filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves={2} seed={Math.floor(f / 4) % 3} /><feDisplacementMap in="SourceGraphic" scale={7} /></filter></defs></svg>
      {n === 0 && <>
        <Cut s="aloha-side" x={mix(mix(168, 60, p(f, 0, two, lin)), 560, p(f, two, two + 7, inOut))} y={mix(790, 520, p(f, two, two + 7, inOut))} w={mix(mix(2950, 2640, p(f, 0, 5)), 1300, p(f, two, two + 7, inOut))} r={mix(-1.5, -3, p(f, two, two + 7)) + wob(1, 0.3)} style={{marginLeft: f < two ? 380 : 0}} />
        <svg width={1080} height={1920} style={{position: 'absolute'}}>{f < two ? <Pen d="M150,760 C120,430 520,300 800,420 C1040,520 1010,900 720,960 C420,1010 150,960 170,700" t={p(f, 6, 19, inOut)} w={20} /> : <Pen d="M360,520 C340,380 540,330 700,390 C800,440 760,600 600,610 C450,620 350,580 370,500" t={p(f, two + 8, two + 16)} w={13} />}</svg>
        {f >= two + 8 && <Cut s="aloha-front" x={540} y={985} w={900 * slam(two + 8)} r={3.5 + wob(2, 0.3)} />}
        {f >= two + 10 && <Hand x={300} y={196} s={46} r={-3} font={F.frank}>תצלומים: NTSB ו־FAA</Hand>}
      </>}
      {n === 1 && <>
        <Cut s="hawaii" x={540 + mix(45, 0, p(f, B[1].from, B[2].from, lin))} y={770} w={mix(1900, 1689, p(f, B[1].from, B[2].from, lin))} r={wob(3, 0.25)} style={{marginLeft: 70, marginTop: -36}} />
        <svg width={1080} height={1920} style={{position: 'absolute'}}><Pen d="M880,985 Q722,560 80,470" t={p(f, word(B[1], 'טיסת') - 4, B[2].from - 8, inOut) * 0.62} w={12} /></svg>
        {(() => { const t = p(f, word(B[1], 'טיסת') - 4, B[2].from - 8, inOut) * 0.62, u = 1 - t, x = u * u * 880 + 2 * u * t * 722 + t * t * 80, y = u * u * 985 + 2 * u * t * 560 + t * t * 470; return <Cut s="jet-whole" x={x} y={y - 20} w={330} r={mix(28, 9, t / 0.62) + wob(4, 2)} />; })()}
        <Hand x={860} y={1050} s={92}>הילו</Hand><Hand x={170} y={565} s={92}>הונולולו</Hand>
        <Hand x={540} y={mix(120, 285, p(f, word(B[1], '1988'), word(B[1], '1988') + 6))} s={190} c={RED} r={-3} font={F.num} o={f >= word(B[1], '1988') ? 1 : 0}>28.4.1988</Hand>
        {f >= word(B[1], '24,000') && <div style={{position: 'absolute', left: 60, top: 1090, background: INK, color: '#F4EEDD', padding: '6px 34px 14px', transform: `rotate(-3deg) scale(${slam(word(B[1], '24,000'))})`, fontFamily: F.num, fontWeight: 400, fontSize: 92, lineHeight: 1.2}}>24,000 ft</div>}
      </>}
      {n === 2 && (() => { const q = p(f, rip, rip + 20, (t) => 1 - (1 - t) ** 2), S = 2500, x = 1000, y = 730, gone = f >= rip, k = S / 1875, jx = gone ? (rand(f) - 0.5) * 30 * Math.exp(-(f - rip) / 6) : 0; return <>
        <Cut s={gone ? 'jet-torn' : 'jet-whole'} x={x + jx + mix(40, -30, p(f, B[2].from, B[3].from, lin))} y={y} w={S} r={-2 + wob(5, 0.3)} />
        {gone && <Cut s="jet-roof" x={x - S / 2 + (521 - 71 + 15) * k + q * 300} y={y - 40 + 0 * k - 60 - q * 950} w={350 * k} r={q * 150} sh={30} />}
        <svg width={1080} height={1920} style={{position: 'absolute'}}>{!gone && <><Pen d="M165,716 L165,650 L575,636 L575,702" t={p(f, B[2].from + 3, B[2].from + 14)} c="#F4EEDD" w={11} /></>}{gone && Array.from({length: 26}, (_, i) => { const a = rand(i) * 6.28, d = (f - rip) * (14 + 40 * rand(i + 50)); return <path key={i} d="M-16,-8 L14,-13 L18,9 L-12,12 Z" fill={i % 3 ? '#F4EEDD' : INK} transform={`translate(${380 + Math.cos(a) * d + (f - rip) * 9},${690 + Math.sin(a) * d * 0.8 + (f - rip) ** 2 * 0.5}) rotate(${i * 40 + f * 13})`} />; })}</svg>
        {!gone && <Hand x={370} y={540} s={190} c="#F4EEDD" r={-3} o={p(f, B[2].from + 5, B[2].from + 10)}>5.5 מטר</Hand>}</>; })()}
      {n === 3 && <>
        <div style={{position: 'absolute', left: 190, top: 270, width: 700, height: 960, overflow: 'hidden', background: '#000'}}><Img src={staticFile('img/cloud1.jpg')} style={{position: 'absolute', height: 1060, left: mix(-300, -240, p(f, B[3].from, B[4].from, lin)), top: -40, filter: 'saturate(1.25) contrast(1.05)'}} />
          <svg width={700} height={960} style={{position: 'absolute'}}>{[0, 1, 2].map((r) => [-1, 1].map((s) => <g key={`${r}${s}`} transform={`translate(${350 + s * (205 - r * 48)},${900 - r * 84}) scale(${1 - r * 0.24})`}><path d="M-84,120 V-90 Q-84,-124 -50,-124 H50 Q84,-124 84,-90 V120 Z" fill={INK} stroke="#F4EEDD" strokeWidth={9} /><rect x={-52} y={-108} width={104} height={48} rx={8} fill="#F4EEDD" /></g>))}
            <path d={`M0,960 V640 l40,-46 l24,58 l36,-20 l18,70 l30,20 V960 Z M700,960 V600 l-34,-30 l-26,72 l-30,-22 l-22,84 l-34,30 V960 Z`} fill="#CFC6B2" stroke="#F4EEDD" strokeWidth={8} /></svg></div>
        <div style={{position: 'absolute', left: 190, top: 270, width: 700, height: 960, background: '#48505E', border: '12px solid #F4EEDD', boxSizing: 'border-box', transform: `translate(${-520 * fly}px,${-1500 * fly + 260 * fly * fly}px) rotate(${-95 * fly}deg) scale(${1 + 0.25 * fly})`, boxShadow: '20px 20px 40px rgba(0,0,0,.5)'}}><div style={{position: 'absolute', right: 46, top: 480, width: 46, height: 46, borderRadius: 40, background: '#F4EEDD'}} /><div dir="rtl" style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', fontFamily: F.poster, fontWeight: 700, fontSize: 120, color: '#F4EEDD', lineHeight: 0.9}}>דלת<br />הקוקפיט</div></div>
        <svg width={1080} height={1920} style={{position: 'absolute'}}><path d="M178,1236 V258 H902 V1236" fill="none" stroke="#F4EEDD" strokeWidth={26} /></svg>
      </>}
      {n === 4 && f < clip && <>
        <svg width={1080} height={1920} style={{position: 'absolute'}}><g transform={`translate(540,790) rotate(${wob(6, 0.6)}) scale(1.12)`} style={{filter: 'drop-shadow(8px 16px 12px rgba(20,12,4,.35))'}}><circle r={mix(290, 345, breathe)} fill="#F8F3E6" stroke={INK} strokeWidth={26} /><circle r={mix(290, 345, breathe) - 34} fill="none" stroke={RED} strokeWidth={6} strokeDasharray="18 16" /><path d={`M${-mix(262, 316, breathe)},60 H${mix(262, 316, breathe)}`} stroke={INK} strokeWidth={14} />
          {[-1, 1].map((s) => [0, 1, 2].map((i) => <path key={`${s}${i}`} transform={`translate(${s * (90 + i * 62)},60)`} d="M-22,0 V-84 q0,-22 22,-22 t22,22 V0 Z" fill={INK} />))}
          {Array.from({length: 8}, (_, i) => <g key={i} transform={`rotate(${i * 45 + 22}) translate(0,${-mix(355, 420, breathe)}) scale(${breathe > 0.02 ? 0.5 + breathe * 0.7 : 0.4})`}><path d="M-9,40 V0 H-26 L0,-38 L26,0 H9 V40 Z" fill={RED} /></g>)}</g></svg>
        {f >= word(B[4], '90,000') - 10 && <Hand x={540} y={235} s={190} c={RED} r={-2} font={F.num}><span dir="ltr">{count.toLocaleString('en-US')}</span></Hand>}</>}
      {n === 4 && f >= clip && <svg width={1080} height={1920} style={{position: 'absolute'}}><g transform={`translate(540,${760}) scale(2.2) rotate(-24)`} fill="none" strokeLinecap="round" strokeWidth={17}>
        {([['#8C8478', 5], ['#3E4250', 0]] as const).map(([c, d], i) => <g key={i} stroke={c} transform={`translate(${d},${d + 2})`}><path d="M-40,20 V120 a40,40 0 0 0 80,0 V20" /><path d="M-14,20 V104 a14,14 0 0 0 28,0" opacity={0.001} /><g transform={`translate(${f >= snap ? (f - snap) * 3 : 0},${f >= snap ? -(f - snap) * 7 + 6 : 0}) rotate(${bend + (f >= snap ? (f - snap) * 7 : 0)} 0 20)`}><path d="M-40,18 V-110 a56,56 0 0 1 112,0 V60" /><path d="M40,18 V-86 a27,27 0 0 0 -54,0 V8" /></g></g>)}</g>
        {f >= snap && Array.from({length: 9}, (_, i) => <path key={i} transform={`translate(540,760) rotate(${i * 40 - 20}) translate(0,${-150 - (f - snap) * 9})`} d="M0,0 V-60" stroke={RED} strokeWidth={13} strokeLinecap="round" opacity={1 - p(f, snap + 5, snap + 14)} />)}</svg>}
      {n === 5 && <svg width={1080} height={1920} style={{position: 'absolute'}}>{Array.from({length: 95}, (_, i) => { const c = i % 10, r = Math.floor(i / 10), out = i === 4, x = 540 + (4.5 - c) * 92, y = 330 + r * 98, on = p(f, B[5].from + 1 + r, B[5].from + 5 + r); return <g key={i} transform={`translate(${x},${y}) scale(${on})`} opacity={out ? 1 : f >= word(B[5], '94') ? 1 : 0.55}><circle cy={-24} r={15} fill={out ? 'none' : '#F4EEDD'} stroke={out ? RED : 'none'} strokeWidth={5} /><path d="M-24,34 V12 q0,-18 24,-18 t24,18 V34 Z" fill={out ? 'none' : '#F4EEDD'} stroke={out ? RED : 'none'} strokeWidth={5} /></g>; })}</svg>}
      {n === 6 && <>
        <div style={{position: 'absolute', left: 90, top: 270, width: 900, height: 900, background: '#F8F3E6', transform: `rotate(${-2 + wob(8, 0.3)}deg) scale(${slam(B[6].from)})`, boxShadow: '14px 24px 40px rgba(30,18,6,.4)', backgroundImage: 'repeating-linear-gradient(transparent 0 97px, #B9C6D6 97px 100px)', borderTop: `86px solid ${INK}`, boxSizing: 'border-box'}}>
          <div dir="rtl" style={{position: 'absolute', top: -84, width: '100%', textAlign: 'center', color: '#F4EEDD', fontFamily: F.poster, fontWeight: 700, fontSize: 84, lineHeight: 1}}>ספר המטוס</div>
          {([['שעות טיסה', '35,496', 190], ['מחזורים', '89,680', 490]] as const).map(([a, b, y]) => <div key={a} dir="rtl" style={{position: 'absolute', top: y - 90, right: 84, left: 84, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', fontFamily: F.poster, fontWeight: 700, color: INK, lineHeight: 1}}><span style={{fontSize: 112}}>{a}</span><span dir="ltr" style={{fontSize: 108, fontWeight: 400, fontFamily: F.num}}>{b}</span></div>)}
          <svg width={900} height={814} style={{position: 'absolute', left: 0, top: 0}}><Pen d="M70,178 C260,140 560,208 830,158" t={p(f, word(B[6], 'בשעות'), word(B[6], 'בשעות') + 6)} w={18} /><Pen d="M30,480 C50,340 460,320 730,350 C910,380 900,600 620,612 C300,624 0,610 48,450" t={p(f, word(B[6], 'מחזורים') - 8, word(B[6], 'מחזורים') + 4, inOut)} w={18} /></svg></div></>}
      <AbsoluteFill style={{background: 'radial-gradient(130% 90% at 50% 42%, transparent 60%, rgba(30,16,4,.32))'}} />
      <Flash at={two + 8} d={3} o={0.5} />
      <Captions id={ID} s={{font: F.poster, weight: 700, size: 168, color: INK, active: INK, hot: RED, box: '#FBF6E9', top: 1330, lineHeight: 1, max: 15, glow: 'none'}} />
      <Voice id={ID} />
      <Music s="mx_lofi" id={ID} v={0.95} duck={0.62} mute={[[rip - 5, rip + 12], [B[5].from - 2, B[6].from]]} />
      <Sfx at={0} s="shutter" v={0.9} /><Sfx at={6} s="pencil" v={0.5} /><Sfx at={two} s="whoosh" v={0.4} /><Sfx at={two + 8} s="shutter" v={0.9} /><Sfx at={two + 9} s="stamp" v={0.6} />
      <Sfx at={B[1].from} s="paper" v={0.7} /><Sfx at={word(B[1], '1988')} s="stamp" v={0.55} /><Sfx at={word(B[1], '24,000')} s="stamp" v={0.55} /><Sfx at={word(B[1], 'טיסת')} s="bed_jet" v={0.18} len={50} />
      <Sfx at={B[2].from} s="paper" v={0.6} /><Sfx at={rip} s="rip" v={0.85} /><Sfx at={rip} s="explode" v={0.5} rate={1.2} /><Sfx at={rip + 4} s="gust" v={0.45} />
      <Sfx at={B[3].from} s="paper" v={0.6} /><Sfx at={door} s="clank" v={0.5} rate={0.7} /><Sfx at={door} s="rip" v={0.45} rate={1.2} /><Sfx at={door} s="gust" v={0.5} /><Sfx at={B[4].from} s="paper" v={0.6} />{[0, 1, 2, 3, 4, 5].map((i) => { const a = B[4].from + 7 + i * 15; return a < clip ? <Sfx key={i} at={a} s="hiss" v={0.16} len={8} /> : null; })}
      {[0, 1, 2, 3, 4].map((i) => clip + 2 + i * 8 < snap ? <Sfx key={i} at={clip + 2 + i * 8} s="click" v={0.5} rate={0.7} /> : null)}<Sfx at={snap} s="clank" v={0.6} rate={1.5} /><Sfx at={B[5].from - 3} s="drop" v={0.2} /><Sfx at={B[6].from} s="stamp" v={0.6} /><Sfx at={word(B[6], 'בשעות')} s="pencil" v={0.6} /><Sfx at={word(B[6], 'מחזורים') - 6} s="pencil" v={0.7} />
    </AbsoluteFill>
  );
};
