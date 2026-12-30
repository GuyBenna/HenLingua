import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {F} from '../lib/fonts';
import {beats, length, voiceStart} from '../lib/timeline';
import {inOut, keys, mix, p, rand} from '../lib/anim';
import {Bed, Captions, Sfx, Voice} from '../lib/ui';
import {JetFront, JetSide} from '../lib/jet';

const ID = 'b2-gimli-poster';
const INK = '#1B1F4A', RED = '#EF3E2B', ORG = '#FF8A1F', YEL = '#FFC72E', SKY = '#1FA9B8', PALE = '#FFF7E8', DEEP = '#0F6E86';
const CHEAT = [RED, ORG, YEL];
const BG = [RED, YEL, SKY, INK, SKY, ORG, PALE], TXT = [PALE, INK, PALE, PALE, INK, INK, INK], HOT = [YEL, RED, INK, YEL, PALE, PALE, RED];
const T: React.FC<{x: number; y: number; s: number; c: string; children: React.ReactNode; a?: 'start' | 'middle' | 'end'; o?: number; rtl?: boolean}> = ({x, y, s, c, children, a = 'middle', o = 1, rtl}) => (
  <text x={x} y={y} fontFamily="Karantina" fontWeight={700} fontSize={s} fill={c} textAnchor={a} opacity={o} direction={rtl ? 'rtl' : 'ltr'}>{children}</text>
);
const Fan: React.FC<{x: number; y: number; r: number; a: number; dead: number}> = ({x, y, r, a, dead}) => (
  <g transform={`translate(${x},${y})`}>
    <circle r={r + 34} fill={PALE} /><circle r={r + 6} fill={INK} />
    <g transform={`rotate(${a})`}>{Array.from({length: 18}, (_, i) => <path key={i} transform={`rotate(${i * 20})`} d={`M-5,-26 Q-26,${-r * 0.6} -14,${-r} L16,${-r} Q-2,${-r * 0.6} 7,-26 Z`} fill={dead > 0.5 ? '#3B4178' : i % 2 ? YEL : ORG} />)}</g>
    <circle r={34} fill={PALE} /><path d="M0,0 m-20,0 a20,20 0 0 1 20,-20 a10,10 0 0 1 0,20" fill="none" stroke={INK} strokeWidth={7} transform={`rotate(${a})`} />
  </g>
);
const Hills: React.FC<{shift?: number}> = ({shift = 0}) => (<g>
  <path d={`M-60,1010 Q160,${930 - shift * 6} 400,990 T860,960 T1160,1000 V1960 H-60 Z`} fill={DEEP} />
  <path d="M-60,1100 Q240,1020 560,1085 T1160,1060 V1960 H-60 Z" fill="#F29A2E" /><path d="M-60,1100 Q240,1020 560,1085 T1160,1060 V1090 Q900,1110 560,1112 T-60,1130 Z" fill={YEL} />
  {Array.from({length: 15}, (_, i) => <path key={i} d={`M${540 + (i - 7) * 26},1092 L${540 + (i - 7) * 210},1960`} stroke="#D9781C" strokeWidth={7} opacity={0.55} />)}
</g>);

export const B2Poster: React.FC = () => {
  const f = useCurrentFrame(), B = beats(ID), s = (i: number) => B[i].from, v = (i: number, t: number) => voiceStart(B[i]) + B[i].voice * t, end = length(ID);
  // The picture changes while the airline stripes cover the frame, a few frames before each line begins.
  const cut = (i: number) => (i === 0 ? 0 : s(i) - 2);
  const n = B.reduce((k, b) => (f >= cut(b.i) ? b.i : k), 0), t0 = f - cut(n);
  const slam = (a: number, from = 1.6) => mix(from, 1, p(f, a, a + 8)), show = (a: number) => (f >= a ? 1 : 0);
  const dead1 = p(f, v(0, 0.55), v(0, 0.9)), dead2 = p(f, v(0, 0.72), v(0, 1.05));
  const spin = (a: number, b: number) => { let q = 0; for (let k = 0; k < f; k++) q += 23 * (1 - p(k, a, b, (t) => t)); return q; };
  const slipCut = v(4, 0.62), gl = p(f, s(4), slipCut, (t) => t);
  const scene = [
    <g key={0}>
      <g transform={`translate(540,915) scale(${mix(1.12, 1, p(f, 0, 10))})`}><T x={0} y={0} s={860} c={YEL}>1.77</T></g>
      <g transform={`translate(${mix(880, 90, p(f, 0, 70, (t) => t))},262) scale(.86)`}><JetSide body={PALE} stripes={CHEAT} fin={ORG} wing="#E9DCC3" engine="#E9DCC3" flat glass={INK} /></g>
      <Fan x={300} y={1130} r={150} a={spin(v(0, 0.5), v(0, 0.95))} dead={dead1} /><Fan x={780} y={1130} r={150} a={spin(v(0, 0.7), v(0, 1.1))} dead={dead2} />
    </g>,
    <g key={1}>
      <T x={540} y={560} s={430} c={RED}>1983</T>
      <g transform={`translate(0,${mix(700, 0, p(f, s(1) + 8, s(1) + 24))})`}>
        <path d="M120,760 h380 v470 h-380 z" fill={INK} /><ellipse cx={310} cy={1230} rx={190} ry={52} fill={INK} /><ellipse cx={310} cy={760} rx={190} ry={52} fill="#343A78" /><ellipse cx={400} cy={750} rx={34} ry={11} fill={YEL} />
        <path d={`M120,${mix(1200, 880, p(f, v(1, 0.35), v(1, 0.62), inOut))} q95,44 190,44 t190,-44 V1230 a190,52 0 0 1 -380,0 Z`} fill={SKY} /><T x={310} y={1150} s={190} c={PALE} rtl>ליטר</T>
      </g>
      <g transform={`translate(0,${mix(900, 0, p(f, v(1, 0.6), v(1, 0.6) + 16))})`}><path d="M690,900 a80,80 0 1 1 160,0" fill="none" stroke={INK} strokeWidth={40} /><path d="M650,890 h240 l80,392 h-400 z" fill={RED} /><path d="M770,890 h120 l80,392 h-200 z" fill="#C92D1D" /><T x={770} y={1160} s={210} c={PALE} rtl>ק״ג</T></g>
    </g>,
    <g key={2}>
      <g transform={`translate(${mix(0, 0, 0)},${mix(0, -290, p(f, v(2, 0.45), v(2, 0.53), inOut))}) `}><g transform={`translate(540,880) scale(${mix(1, 0.56, p(f, v(2, 0.45), v(2, 0.53), inOut)) * slam(s(2) + 2)})`}><T x={0} y={0} s={820} c={PALE}>0.8</T><T x={0} y={150} s={150} c={INK} rtl>ק״ג לליטר</T></g></g>
      {show(v(2, 0.56)) === 1 && <g transform={`translate(${540 + (rand(f) - 0.5) * 26 * Math.exp(-(f - v(2, 0.56)) / 5)},1130) scale(${slam(v(2, 0.56), 2.2)})`}><rect x={-470} y={-430} width={940} height={500} fill={RED} /><T x={0} y={-8} s={600} c={YEL}>1.77</T></g>}
      {show(v(2, 0.86)) === 1 && <T x={540} y={1300} s={150} c={INK} rtl>ליברות לליטר</T>}
    </g>,
    <g key={3}>
      <circle cx={540} cy={830} r={mix(350, 390, p(f, s(3), s(4)))} fill={RED} />{[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={100} y={880 + i * 56} width={880} height={12 + i * 6} fill={INK} />)}
      {[[150, 480], [900, 620], [240, 1080], [820, 330], [960, 1010], [110, 740], [620, 300]].map(([x, y], i) => <path key={i} transform={`translate(${x},${y}) scale(${1 + rand(i)})`} d="M0,-14 L4,-4 L14,0 L4,4 L0,14 L-4,4 L-14,0 L-4,-4 Z" fill={PALE} />)}
      <T x={540} y={400} s={330} c={YEL}>41,000</T>
      <g transform={`translate(${mix(190, 70, p(f, s(3), s(4), (t) => t))},${730 + p(f, v(3, 0.6), s(4) + 10, inOut) * 90}) rotate(${-7 * p(f, v(3, 0.6), s(4), inOut)}) scale(.88)`}><JetSide body={PALE} stripes={CHEAT} fin={YEL} wing="#D8CDBB" engine="#D8CDBB" flat glass={INK} /></g>
    </g>,
    f < slipCut ? <g key={4}>
      <circle cx={250} cy={600} r={210} fill={YEL} /><g fill={PALE}><path d="M620,420 h300 a44,44 0 0 0 0,-88 h-40 a90,90 0 0 0 -170,-26 a60,60 0 0 0 -90,114 Z" transform={`translate(${-gl * 60},0)`} /></g><Hills shift={gl} />
      <path d="M1080,330 Q560,540 60,1010" stroke={PALE} strokeWidth={9} strokeDasharray="4 30" strokeLinecap="round" fill="none" /><T x={800} y={760} s={300} c={INK}>{`${Math.round(gl * 17)}`}</T><T x={800} y={860} s={120} c={INK} rtl>דקות</T>
      <g transform={`translate(${mix(760, 120, gl)},${mix(440, 860, gl)}) rotate(-24) scale(${mix(0.42, 0.54, gl)})`}><JetSide body={PALE} stripes={CHEAT} fin={RED} wing="#E4D8C2" engine="#E4D8C2" flat glass={INK} /></g>
    </g> : <g key={41}>
      {Array.from({length: 24}, (_, i) => <path key={i} transform={`translate(540,760) rotate(${i * 15 + f * 0.25})`} d="M0,0 L-110,-1700 L110,-1700 Z" fill={i % 2 ? '#38BCC8' : SKY} />)}
      <T x={540} y={430} s={430} c={PALE} rtl>סליפ</T>
      <g transform={`translate(${540 + Math.sin(f / 9) * 8},880) rotate(${-22 * p(f, slipCut + 4, slipCut + 20, inOut)}) scale(${mix(0.86, 1.04, p(f, slipCut, s(5), (t) => t))})`}><JetFront body={PALE} dark={INK} wing="#E4D8C2" stripe={RED} /></g>
    </g>,
    <g key={5}>
      <circle cx={540} cy={690} r={300} fill={YEL} /><path d="M-10,860 H1090 V1960 H-10 Z" fill="#C95F12" /><path d="M430,860 L650,860 L1240,1960 L-160,1960 Z" fill={INK} />
      {Array.from({length: 9}, (_, i) => { const z = ((i + (f * 0.05) % 1) / 9) ** 2.4, y = 860 + z * 1100, h = 8 + z * 120; return <path key={i} d={`M${540 - 3 - z * 20},${y} h${6 + z * 40} l${z * 6},${h} h${-6 - z * 52} Z`} fill={PALE} />; })}
      <g transform="translate(118,560)"><rect x={-14} y={0} width={28} height={640} fill={INK} /><rect x={-58} y={-20} width={116} height={390} rx={20} fill={INK} />{[RED, YEL, YEL, '#3BD16F'].map((c, i) => <circle key={i} cx={0} cy={36 + i * 92} r={34} fill={f > s(5) + 10 + i * 9 ? c : '#3B4178'} />)}</g>
      <g transform={`translate(540,${mix(560, 720, p(f, s(5), s(6), (t) => t))}) rotate(${-9 + 9 * p(f, s(5), v(5, 0.8), inOut)}) scale(${mix(0.4, 0.98, p(f, s(5), s(6), (t) => t * t))})`}><JetFront body={PALE} dark={INK} wing="#E4D8C2" stripe={RED} gear /></g>
      {[[330, 1170, RED], [760, 1170, SKY]].map(([x, y, c], i) => <g key={i} transform={`translate(${x},${y}) scale(.95)`}><path d="M-120,60 L-104,-14 Q-90,-34 -60,-36 L-46,-84 Q-40,-98 -24,-98 H24 Q40,-98 46,-84 L60,-36 Q90,-34 104,-14 L120,60 Z" fill={c as string} /><path d="M-36,-44 L-28,-80 H28 L36,-44 Z" fill={INK} /><rect x={-132} y={18} width={52} height={74} rx={12} fill="#0B0D26" /><rect x={80} y={18} width={52} height={74} rx={12} fill="#0B0D26" /><rect x={-92} y={0} width={44} height={20} rx={6} fill={YEL} /><rect x={48} y={0} width={44} height={20} rx={6} fill={YEL} /></g>)}
    </g>,
    <g key={6}>
      <clipPath id="pf"><rect x={96} y={210} width={888} height={1060} /></clipPath>
      <g clipPath="url(#pf)"><rect width={1080} height={1920} fill={SKY} /><circle cx={540} cy={820} r={320} fill={RED} /><g transform="translate(0,-40)"><Hills /></g>
        {CHEAT.map((c, i) => { const q = p(f, s(6) + 4, s(6) + 34, inOut), x = mix(1300, 640, q), y = mix(420, 664, q); return <path key={i} d={`M1500,${330 + i * 34} L${x},${y + i * 25} v26 L1500,${365 + i * 34} Z`} fill={c} />; })}
        <g transform={`translate(${mix(1100, 150, p(f, s(6) + 4, s(6) + 34, inOut))},${mix(500, 850, p(f, s(6) + 4, s(6) + 34, inOut))}) rotate(-20) scale(.62)`}><JetSide body={PALE} stripes={CHEAT} fin={INK} wing="#E4D8C2" engine="#E4D8C2" flat glass={INK} /></g>
      </g>
      <T x={540} y={520} s={mix(262, 226, p(f, v(6, 0.6), v(6, 0.72)))} c={PALE} rtl o={p(f, v(6, 0.6), v(6, 0.66))}>הדאון מגימלי</T>
      <rect x={96} y={210} width={888} height={1060} fill="none" stroke={INK} strokeWidth={10} />
    </g>,
  ][n];
  const wipe = (i: number) => {
    const t = (f - (cut(i) - 9)) / 20; if (i === 0 || t < 0 || t > 1) return null;
    return <g key={i} transform={`translate(${mix(1500, -3300, t)},0)`}>{[...CHEAT, BG[i]].map((c, k) => <path key={k} d={`M${k * 330 + 260},-20 h${k === 3 ? 1300 : 340} l-260,1960 h${k === 3 ? -1300 : -340} Z`} fill={c} />)}</g>;
  };
  return (
    <AbsoluteFill style={{background: BG[n]}}>
      <svg width={1080} height={1920}>
        <defs><filter id="grain2" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={Math.floor(f / 4)} /><feColorMatrix values="0 0 0 0 .1  0 0 0 0 .08  0 0 0 0 .2  0 0 0 .24 -.03" /></filter></defs>
        <g transform={`translate(${(1 - Math.min(1, t0 / 8)) * 0},0)`}>{scene}</g>
        {n !== 6 && <rect x={0} y={1320} width={1080} height={600} fill={BG[n]} />}
        {B.map((b) => wipe(b.i))}
        <rect width={1080} height={1920} filter="url(#grain2)" />
      </svg>
      <Captions id={ID} rise={20} style={{top: 1348, left: 80, right: 80, fontFamily: F.poster, fontWeight: 700, fontSize: 122, lineHeight: 0.92, color: TXT[n]}} hot={{color: HOT[n]}} />
      <Voice id={ID} />
      <Bed s="pulse_100" id={ID} v={0.3} /><Bed s="pad_open" id={ID} v={0.15} from={s(3)} /><Bed s="bed_wind" id={ID} v={0.14} from={s(3)} to={s(5) + 20} />
      {B.slice(1).map((b) => <Sfx key={b.i} at={cut(b.i) - 9} s="whoosh" v={0.45} />)}
      <Sfx at={0} s="stamp" v={0.6} /><Sfx at={v(0, 0.5)} s="spool_down" v={0.4} /><Sfx at={v(1, 0.6)} s="stamp" v={0.6} /><Sfx at={v(2, 0.56)} s="boom" v={0.75} /><Sfx at={v(3, 0.55)} s="power_off" v={0.45} /><Sfx at={slipCut} s="whoosh_low" v={0.55} />
      {[0, 1, 2, 3].map((i) => <Sfx key={i} at={s(5) + 10 + i * 9} s="blip" v={0.3} rate={i === 3 ? 1.5 : 1} />)}<Sfx at={s(6) - 8} s="touchdown" v={0.55} /><Sfx at={v(6, 0.6)} s="boom" v={0.6} /><Sfx at={end - 32} s="chime" v={0.3} />
    </AbsoluteFill>
  );
};
