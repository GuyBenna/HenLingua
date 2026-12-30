import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {F} from '../lib/fonts';
import {beats, length, voiceStart} from '../lib/timeline';
import {inOut, keys, mix, p, rand} from '../lib/anim';
import {Bed, Captions, Sfx, Voice} from '../lib/ui';

const ID = 'b1-gimli-cockpit';
const W = '#F2F1EA', AMB = '#FFB31A', RED = '#FF4136', GRN = '#4CF08A', PANEL = '#4A4F52';
const pol = (r: number, a: number) => [Math.sin((a * Math.PI) / 180) * r, -Math.cos((a * Math.PI) / 180) * r];
const arc = (r: number, a0: number, a1: number) => { const [x0, y0] = pol(r, a0), [x1, y1] = pol(r, a1); return `M${x0},${y0} A${r},${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1},${y1}`; };
const Num: React.FC<{x: number; y: number; s: number; c?: string; a?: 'start' | 'middle' | 'end'; children: React.ReactNode; w?: number}> = ({x, y, s, c = W, a = 'middle', children, w = 700}) => (
  <text x={x} y={y} fontFamily="B612" fontWeight={w} fontSize={s} fill={c} textAnchor={a} dominantBaseline="central">{children}</text>
);
const Heb: React.FC<{x: number; y: number; s: number; c?: string; children: React.ReactNode; o?: number}> = ({x, y, s, c = W, children, o = 1}) => (
  <text x={x} y={y} fontFamily="IBM Plex Sans Hebrew" fontWeight={700} fontSize={s} fill={c} textAnchor="middle" dominantBaseline="central" direction="rtl" opacity={o}>{children}</text>
);
const Screw: React.FC<{x: number; y: number; a: number}> = ({x, y, a}) => (<g transform={`translate(${x},${y}) rotate(${a})`}><circle r={17} fill="#33373a" /><circle r={14} fill="#85898b" /><circle r={14} fill="url(#screw)" /><path d="M-10,0 H10 M0,-10 V10" stroke="#2a2d2f" strokeWidth={4.5} /></g>);
/** Round instrument: bezel, glass, and whatever goes inside. */
const Dial: React.FC<{x: number; y: number; r: number; id: string; children: React.ReactNode}> = ({x, y, r, id, children}) => (
  <g transform={`translate(${x},${y})`}>
    <circle r={r + 42} fill="#1b1d1f" /><circle r={r + 40} fill="url(#bezel)" /><circle r={r + 12} fill="#050606" />
    {[45, 135, 225, 315].map((a) => { const [q, w] = pol(r + 27, a); return <circle key={a} cx={q} cy={w} r={8} fill="#5e6467" stroke="#1b1d1f" strokeWidth={3} />; })}
    <clipPath id={`clip-${id}`}><circle r={r} /></clipPath>
    <g clipPath={`url(#clip-${id})`}><circle r={r} fill="#0c0d0e" />{children}</g>
    <path d={arc(r - 6, -58, 12)} stroke="rgba(255,255,255,.11)" strokeWidth={r * 0.1} fill="none" strokeLinecap="round" transform={`scale(.93)`} />
  </g>
);
const Hand: React.FC<{a: number; l: number; w: number; tail?: number; c?: string}> = ({a, l, w, tail = 30, c = W}) => (
  <g transform={`rotate(${a})`}><path d={`M${-w / 2},${tail} L${-w / 2},${-l * 0.82} L0,${-l} L${w / 2},${-l * 0.82} L${w / 2},${tail} Z`} fill={c} stroke="#000" strokeWidth={2} /></g>
);
const Altimeter: React.FC<{ft: number; r: number}> = ({ft, r}) => (<>
  {Array.from({length: 50}, (_, i) => { const a = i * 7.2, big = i % 5 === 0, [x0, y0] = pol(r - 8, a), [x1, y1] = pol(r - (big ? 40 : 24), a); return <line key={i} x1={x0} y1={y0} x2={x1} y2={y1} stroke={W} strokeWidth={big ? 7 : 3.5} />; })}
  {Array.from({length: 10}, (_, i) => { const [x, y] = pol(r - 72, i * 36); return <Num key={i} x={x} y={y} s={50}>{i}</Num>; })}
  <rect x={-66} y={24} width={132} height={46} fill="#000" stroke="#777" strokeWidth={3} /><Num x={0} y={48} s={34}>{Math.max(0, Math.round(ft / 20) * 20).toLocaleString('en-US')}</Num>
  <Num x={0} y={-r * 0.3} s={26}>ALT FT</Num>
  <Hand a={(ft / 10000) * 36} l={r * 0.52} w={20} /><Hand a={((ft % 1000) / 1000) * 360} l={r * 0.86} w={11} /><circle r={17} fill="#26292b" stroke="#000" strokeWidth={3} />
</>);
const AIR: [number, number][] = [[60, 20], [100, 60], [150, 112], [200, 164], [250, 212], [300, 256], [350, 298], [400, 338]];
const airA = (k: number) => { if (k <= 60) return (k / 60) * 20; for (let i = 1; i < AIR.length; i++) if (k <= AIR[i][0]) return mix(AIR[i - 1][1], AIR[i][1], (k - AIR[i - 1][0]) / (AIR[i][0] - AIR[i - 1][0])); return 338; };
const Airspeed: React.FC<{kt: number; r: number}> = ({kt, r}) => (<>
  {Array.from({length: 35}, (_, i) => 60 + i * 10).map((k) => { const big = k % 50 === 0, a = airA(k), [x0, y0] = pol(r - 8, a), [x1, y1] = pol(r - (big ? 40 : 24), a); return <line key={k} x1={x0} y1={y0} x2={x1} y2={y1} stroke={W} strokeWidth={big ? 7 : 3.5} />; })}
  {[100, 150, 200, 250, 300, 350, 400].map((k) => { const [x, y] = pol(r - 76, airA(k)); return <Num key={k} x={x} y={y} s={36}>{k}</Num>; })}
  <Num x={0} y={-r * 0.24} s={26}>KNOTS</Num><Hand a={airA(kt)} l={r * 0.86} w={13} /><circle r={17} fill="#26292b" stroke="#000" strokeWidth={3} />
</>);
const Attitude: React.FC<{bank: number; pitch: number; r: number; ball: number}> = ({bank, pitch, r, ball}) => (<>
  <g transform={`rotate(${-bank})`}>
    <g transform={`translate(0,${pitch * 9})`}>
      <rect x={-900} y={-1400} width={1800} height={1400} fill="#2C7CC2" /><rect x={-900} y={0} width={1800} height={1400} fill="#6B4423" /><rect x={-900} y={-4} width={1800} height={8} fill={W} />
      {[-10, 10].map((d) => <g key={d}><line x1={-78} x2={78} y1={-d * 9} y2={-d * 9} stroke={W} strokeWidth={6} /><Num x={-112} y={-d * 9} s={32}>{Math.abs(d)}</Num><Num x={112} y={-d * 9} s={32}>{Math.abs(d)}</Num></g>)}
      {[-15, -5, 5, 15].map((d) => <line key={d} x1={-38} x2={38} y1={-d * 9} y2={-d * 9} stroke={W} strokeWidth={4} />)}
    </g>
    {[-60, -45, -30, -20, -10, 10, 20, 30, 45, 60].map((a) => { const [x0, y0] = pol(r - 6, a), [x1, y1] = pol(r - (a % 30 === 0 ? 50 : 32), a); return <line key={a} x1={x0} y1={y0} x2={x1} y2={y1} stroke={W} strokeWidth={a % 30 === 0 ? 9 : 5} />; })}
    <path d={`M0,${-r + 52} l-20,-46 h40 z`} fill={W} />
  </g>
  <path d={`M0,${-r + 58} l-19,40 h38 z`} fill={AMB} />
  <path d="M-190,0 H-70 V30 M190,0 H70 V30" stroke="#000" strokeWidth={24} fill="none" /><path d="M-190,0 H-70 V30 M190,0 H70 V30" stroke={AMB} strokeWidth={14} fill="none" /><circle r={11} fill={AMB} stroke="#000" strokeWidth={4} />
  <g transform={`translate(0,${r - 66})`}><path d="M-150,-26 Q0,14 150,-26 L150,18 Q0,58 -150,18 Z" fill="#E9E6D6" stroke="#000" strokeWidth={4} /><path d="M-27,-14 V44 M27,-14 V44" stroke="#111" strokeWidth={6} /><circle cx={ball * 104} cy={16 - ball * ball * 26} r={22} fill="#101214" /></g>
</>);
const N1: React.FC<{x: number; n: number}> = ({x, n}) => { const a = -120 + (n / 110) * 220, out = n < 25; return (
  <g transform={`translate(${x},300)`}>
    <path d={arc(150, -120, 100)} stroke={W} strokeWidth={7} fill="none" /><path d={arc(150, 86, 100)} stroke={RED} strokeWidth={12} fill="none" />
    {n > 2 && <path d={`M0,0 L${pol(146, -120)} A146,146 0 ${a + 120 > 180 ? 1 : 0} 1 ${pol(146, a)} Z`} fill={out ? 'rgba(255,65,54,.25)' : 'rgba(242,241,234,.17)'} />}
    <line x1={0} y1={0} x2={pol(150, a)[0]} y2={pol(150, a)[1]} stroke={out ? RED : W} strokeWidth={9} />
    <rect x={14} y={-126} width={150} height={66} fill="#000" stroke={out ? RED : W} strokeWidth={4} /><Num x={150} y={-92} s={46} a="end" c={out ? RED : W}>{n.toFixed(1)}</Num>
  </g>); };

export const B1Cockpit: React.FC = () => {
  const f = useCurrentFrame(), B = beats(ID), s = (i: number) => B[i].from, v = (i: number, t: number) => voiceStart(B[i]) + B[i].voice * t, end = length(ID);
  const n1 = keys(f, [[0, 88], [v(0, 0.25), 86], [v(0, 1.0), 14], [s(1) + 30, 4]], (t) => 1 - (1 - t) ** 2), n2 = keys(f, [[0, 88], [v(0, 0.45), 87], [s(1) + 6, 16], [s(1) + 40, 4]], (t) => 1 - (1 - t) ** 2);
  const off = v(1, 0.72), dead = f >= off ? 1 : 0, glow = f >= off ? Math.exp(-(f - off) / 7) : 0, blink = Math.floor(f / 7) % 2 === 0;
  const fuel = f >= s(2) && f < s(3), stby = f >= s(3), flash = f >= off && f < off + 3;
  const slide = p(f, s(3) - 3, s(3) + 18, inOut), ctl = p(f, s(5) - 4, s(5) + 14, inOut) * (1 - p(f, s(6) - 6, s(6) + 8, inOut)), done = f >= s(6);
  const alt = keys(f, [[s(3), 28500], [s(4), 5200], [s(5), 3400], [s(6), 900], [s(6) + 18, 0]], (t) => t), kt = keys(f, [[s(3), 220], [s(5), 210], [s(6), 184], [s(6) + 18, 172], [end, 0]], (t) => t);
  const slip = p(f, v(4, 0.7), v(4, 1.05), inOut) * (1 - p(f, s(6) - 10, s(6) + 6, inOut)), bank = -19 * slip + Math.sin(f / 17) * 1.4, ball = -0.82 * slip + Math.sin(f / 13) * 0.05;
  const shake = done && f > s(6) + 16 ? (rand(f) - 0.5) * 13 * Math.exp(-(f - s(6) - 16) / 13) : (rand(f) - 0.5) * 1.6;
  const clock = Math.max(0, Math.round(mix(17 * 60, 0, p(f, s(3) + 4, s(6) + 16, (t) => t))));
  const lit = Math.floor(69 * p(f, v(6, 0.3), v(6, 1), (t) => t));
  const kg = p(f, v(2, 0.05), v(2, 0.2)), lb = p(f, v(2, 0.36), v(2, 0.42)), half = p(f, v(2, 0.72), v(2, 1), inOut);
  return (
    <AbsoluteFill style={{background: '#0a0b0c'}}>
      <svg width={1080} height={1920} style={{transform: `translate(${shake}px,${shake * 0.7}px)`}}>
        <defs>
          <linearGradient id="bezel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#7d8386" /><stop offset=".5" stopColor="#3b4042" /><stop offset="1" stopColor="#24282a" /></linearGradient>
          <linearGradient id="screw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="rgba(255,255,255,.4)" /><stop offset="1" stopColor="rgba(0,0,0,.4)" /></linearGradient>
          <linearGradient id="pan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#5a6064" /><stop offset=".6" stopColor="#464b4e" /><stop offset="1" stopColor="#23272a" /></linearGradient>
          <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves={2} /><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .22 0" /></filter>
          <filter id="crt" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        </defs>
        <rect x={-20} y={-20} width={1120} height={1960} fill={PANEL} /><rect x={-20} y={-20} width={1120} height={1960} fill="url(#pan)" /><rect x={-20} y={-20} width={1120} height={1960} filter="url(#grain)" />
        <path d="M-20,1290 H1100 M-20,150 H1100" stroke="#25292b" strokeWidth={8} /><path d="M-20,1296 H1100 M-20,156 H1100" stroke="rgba(255,255,255,.12)" strokeWidth={3} />
        {[[52, 100], [1028, 100], [52, 1345], [1028, 1345], [52, 206], [1028, 206]].map(([x, y], i) => <Screw key={i} x={x} y={y} a={i * 37} />)}

        {/* engine display, until the generators drop off with the engines */}
        <g transform={`translate(0,${-1250 * slide})`}>
          <rect x={92} y={208} width={896} height={1030} rx={42} fill="#15181a" stroke="#6b7174" strokeWidth={5} /><rect x={138} y={254} width={804} height={938} rx={22} fill="#020303" />
          <g transform="translate(0,170)" opacity={dead && !fuel ? glow * 0.7 : 1} filter="url(#crt)">
            {!fuel && <>
              <N1 x={345} n={n1} /><N1 x={735} n={n2} /><Num x={540} y={318} s={38} c="#6FD3FF">N1</Num>
              <Num x={200} y={560} s={54} a="start" c={n1 < 40 ? (blink || dead ? RED : '#7a1f1a') : '#1d1d1d'}>L ENG FAIL</Num><Num x={200} y={640} s={54} a="start" c={n2 < 40 ? (blink || dead ? RED : '#7a1f1a') : '#1d1d1d'}>R ENG FAIL</Num>
              {f > 6 && <Num x={200} y={740} s={44} a="start" c={AMB}>L FUEL PRESS</Num>}{f > 14 && <Num x={200} y={808} s={44} a="start" c={AMB}>R FUEL PRESS</Num>}
              <Num x={200} y={925} s={44} a="start" c="#6FD3FF">ALT</Num><Num x={880} y={925} s={62} a="end">{(41000 - Math.max(0, f - 20) * 9).toLocaleString('en-US')}</Num>
            </>}
          </g>
          {fuel && <g filter="url(#crt)">
            <g opacity={kg}><Heb x={540} y={352} s={62} c={GRN}>נדרש</Heb><Num x={440} y={468} s={136} c={GRN}>22,300</Num><Num x={800} y={478} s={96} c={GRN}>KG</Num></g>
            <g opacity={lb}><Heb x={540} y={654} s={62} c={AMB}>תודלק</Heb><Num x={440} y={770} s={136} c={AMB}>22,300</Num><Num x={800} y={780} s={96} c={AMB}>LB</Num><rect x={712} y={712} width={176} height={132} fill="none" stroke={RED} strokeWidth={10} opacity={blink ? 1 : 0.25} /></g>
            <g opacity={p(f, v(2, 0.6), v(2, 0.68))}><rect x={200} y={960} width={680} height={96} fill="none" stroke={W} strokeWidth={6} /><rect x={208} y={968} width={664 * mix(1, 0.453, half)} height={80} fill={half > 0.5 ? AMB : GRN} /><line x1={540} x2={540} y1={940} y2={1076} stroke={W} strokeWidth={5} strokeDasharray="12 9" /><Heb x={540} y={1124} s={50}>חצי מהכמות</Heb></g>
          </g>}
          {!fuel && dead === 1 && <rect x={138} y={254} width={804} height={938} rx={22} fill={flash ? 'rgba(220,240,255,.75)' : 'none'} />}
          <path d="M160,276 L520,276 L240,1170 L160,1170 Z" fill="rgba(255,255,255,.035)" />
        </g>

        {/* standby instruments */}
        {f > s(3) - 6 && <g transform={`translate(0,${1500 * (1 - slide)})`}>
          <Dial x={540} y={508} r={262} id="att"><Attitude bank={bank} pitch={-2} r={262} ball={ball} /></Dial>
          <g transform={`translate(0,${620 * ctl})`} opacity={done ? 1 - p(f, s(6) + 22, s(6) + 32) : 1 - ctl}>
            <Dial x={290} y={1052} r={182} id="air"><Airspeed kt={kt} r={182} /></Dial><Dial x={790} y={1052} r={182} id="alt"><Altimeter ft={alt} r={182} /></Dial>
          </g>
          {!ctl && !done && <g><rect x={420} y={846} width={240} height={92} rx={12} fill="#000" stroke="#777" strokeWidth={4} /><Num x={540} y={893} s={62} c={AMB}>{`${String(Math.floor(clock / 60)).padStart(2, '0')}:${String(clock % 60).padStart(2, '0')}`}</Num></g>}
          {ctl > 0 && <g opacity={ctl} transform={`translate(0,${200 * (1 - ctl)})`}>
            <rect x={92} y={830} width={896} height={420} rx={26} fill="#1b1e20" stroke="#6b7174" strokeWidth={4} />
            <g transform={`translate(740,1014) rotate(${-46 * p(f, s(5), s(5) + 22, inOut)})`}><path d="M-128,-70 Q-140,46 -52,46 H52 Q140,46 128,-70" fill="none" stroke="#0a0b0c" strokeWidth={50} strokeLinecap="round" /><path d="M-128,-70 Q-140,46 -52,46 H52 Q140,46 128,-70" fill="none" stroke="#8b9194" strokeWidth={36} strokeLinecap="round" /><rect x={-46} y={12} width={92} height={68} rx={12} fill="#8b9194" stroke="#0a0b0c" strokeWidth={6} /></g>
            <Heb x={740} y={1186} s={54} c={W}>מאזנות: שמאלה</Heb>
            {[0, 1].map((k) => { const t = p(f, v(5, 0.38), v(5, 0.55), inOut), right = k === 1, d = right ? t : -t; return <g key={k} transform={`translate(${right ? 408 : 218},${1000 - d * 34}) scale(${1 - d * 0.12})`}><rect x={-68} y={-94} width={136} height={188} rx={16} fill={right && t > 0.3 ? AMB : '#8b9194'} stroke="#0a0b0c" strokeWidth={7} />{[-56, -28, 0, 28, 56].map((y) => <line key={y} x1={-48} x2={48} y1={y} y2={y} stroke="#0a0b0c" strokeWidth={8} opacity={0.5} />)}</g>; })}
            <Heb x={313} y={1186} s={54} c={AMB} o={p(f, v(5, 0.36), v(5, 0.46))}>הגה כיוון: ימינה</Heb>
          </g>}
          {done && <g opacity={p(f, s(6) + 24, s(6) + 34)}>
            <rect x={92} y={830} width={896} height={420} rx={26} fill="#111415" stroke="#6b7174" strokeWidth={4} />
            {Array.from({length: 69}, (_, i) => { const on = i < lit; return <rect key={i} x={134 + (i % 12) * 68.5} y={868 + Math.floor(i / 12) * 59} width={52} height={42} rx={7} fill={on ? GRN : '#262b2c'} stroke="#000" strokeWidth={4} />; })}
            <Num x={862} y={1184} s={62} c={GRN}>{lit}/69</Num>
          </g>}
        </g>}
        <rect x={-20} y={-20} width={1120} height={1960} fill="#000" opacity={f < s(3) ? (dead && !fuel ? 0.5 : 0) : 0} />
      </svg>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 38%, rgba(0,0,0,0) 45%, rgba(0,0,0,.62)), linear-gradient(180deg, rgba(0,0,0,0) 66%, rgba(0,0,0,.72) 78%)'}} />
      <Captions id={ID} style={{top: 1392, fontFamily: F.plex, fontWeight: 700, fontSize: 72, lineHeight: 1.16, color: W}} hot={{color: AMB}} />
      <Voice id={ID} />
      <Bed s="bed_jet" id={ID} v={0.34} to={Math.round(v(0, 0.9))} fade={16} /><Bed s="bed_wind" id={ID} v={0.17} from={s(0) + 20} to={s(6) + 16} fade={30} /><Bed s="pad_dark" id={ID} v={0.22} from={s(1)} />
      <Sfx at={v(0, 0.3)} s="spool_down" v={0.4} /><Sfx at={v(0, 0.6)} s="caution" v={0.16} /><Sfx at={off} s="power_off" v={0.6} /><Sfx at={v(2, 0.05)} s="blip" v={0.4} /><Sfx at={v(2, 0.36)} s="blip" v={0.4} rate={0.8} /><Sfx at={v(2, 0.72)} s="whoosh_down" v={0.3} />
      <Sfx at={s(3) - 3} s="whoosh_low" v={0.45} /><Sfx at={v(4, 0.7)} s="whoosh_low" v={0.5} rate={0.8} /><Sfx at={s(5)} s="stamp" v={0.4} /><Sfx at={v(5, 0.4)} s="stamp" v={0.5} />
      <Sfx at={s(6) + 14} s="touchdown" v={0.75} />{Array.from({length: 12}, (_, i) => <Sfx key={i} at={mix(v(6, 0.3), v(6, 1), i / 11)} s="tick" v={0.25} />)}<Sfx at={v(6, 1)} s="chime" v={0.45} />
    </AbsoluteFill>
  );
};
