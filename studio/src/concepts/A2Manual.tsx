import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {F} from '../lib/fonts';
import {beats, length, voiceStart} from '../lib/timeline';
import {inOut, keys, mix, p} from '../lib/anim';
import {Bed, Captions, Sfx, Voice} from '../lib/ui';

const ID = 'a2-stall-manual';
const INK = '#14203A', RULE = '#B9C4D4', RED = '#DE2A22', MARK = '#FFF04D', PAPER = '#FBFBF7';
const vs = (d: number) => 50 / Math.sqrt(Math.cos((d * Math.PI) / 180));
const CX = 170, CW = 760, CY = 1290, CH = 720; // chart box on the page
const X = (d: number) => CX + (d / 75) * CW, Y = (v: number) => CY + CH - ((v - 40) / 60) * CH;

/** Line drawing of a high-wing trainer, seen from the front. */
const Front: React.FC<{x: number; y: number; k: number; bank: number; w?: number}> = ({x, y, k, bank, w = 5}) => (
  <g transform={`translate(${x},${y}) rotate(${bank}) scale(${k})`} stroke={INK} strokeWidth={w / k} fill={PAPER} strokeLinejoin="round" strokeLinecap="round">
    <path d="M-250,-52 L0,-40 L250,-52 L250,-43 L0,-29 L-250,-43 Z" />
    <path d="M-118,-41 L-24,20 M118,-41 L24,20" fill="none" />
    <path d="M-26,-34 C-34,-12 -36,18 -24,34 C-14,44 14,44 24,34 C36,18 34,-12 26,-34 Z" />
    <path d="M-22,-28 L22,-28 L27,-8 L-27,-8 Z" fill="#DCE6F0" />
    <path d="M-18,38 L-48,66 M18,38 L48,66 M0,42 L0,64" fill="none" />
    <rect x={-55} y={58} width={11} height={22} rx={4} fill={INK} /><rect x={44} y={58} width={11} height={22} rx={4} fill={INK} /><rect x={-5} y={58} width={10} height={20} rx={4} fill={INK} />
    <circle cx={0} cy={10} r={7} fill={INK} /><path d="M0,10 L-10,-34 M0,10 L10,54" strokeWidth={(w + 3) / k} /><path d="M-60,0 h34 M26,0 h34" fill="none" />
    <path d="M0,-40 L0,-92" />
  </g>
);
/** A hand-drawn pencil stroke that draws itself. */
const Pencil: React.FC<{d: string; t: number; w?: number; len?: number; c?: string}> = ({d, t, w = 9, len = 1000, c = RED}) =>
  t <= 0 ? null : <path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" pathLength={len} strokeDasharray={`${len * t} ${len * 2}`} filter="url(#rough)" opacity={0.93} />;
const loop = (cx: number, cy: number, rx: number, ry: number) => {
  let d = ''; for (let i = 0; i <= 46; i++) { const a = -2.2 + (i / 40) * 6.283, g = 1 + 0.05 * Math.sin(i * 0.5) + i * 0.0016; d += `${i ? 'L' : 'M'}${(cx + Math.cos(a) * rx * g).toFixed(1)},${(cy + Math.sin(a) * ry * g).toFixed(1)}`; } return d;
};
const foilPts = Array.from({length: 41}, (_, i) => { const x = (1 - Math.cos((i / 40) * Math.PI)) / 2, t = 0.62 * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4), c = 0.02 * (x < 0.4 ? (0.8 * x - x * x) / 0.16 : (0.2 + 0.8 * x - x * x) / 0.36); return [x, c + t, c - t]; });
const foilPath = (L: number) => 'M' + [...foilPts.map(([x, u]) => `${(x - 0.3) * L},${-u * L}`), ...[...foilPts].reverse().map(([x, , l]) => `${(x - 0.3) * L},${-l * L}`)].join('L') + 'Z';

/** Flow lines over the section: attached at low angle of attack, separated past the critical angle. */
const Flow: React.FC<{aoa: number; sep: number; f: number}> = ({aoa, sep, f}) => (
  <g fill="none" stroke="#2F6DB5" strokeWidth={5} strokeLinecap="round">
    {[-170, -120, -78, -42, 42, 84, 130].map((y0, j) => {
      const up = y0 < 0, a = (aoa * Math.PI) / 180; let d = '';
      for (let i = 0; i <= 60; i++) {
        const x = -430 + i * 15, u = (x + 150) / 500; // 0..1 along the chord
        const body = u > -0.35 && u < 1.6 ? Math.exp(-((u - 0.22) ** 2) / 0.09) * (up ? -62 : 14) * Math.exp(-Math.abs(y0) / 170) : 0;
        const wash = Math.max(0, u - 0.05) * 500 * Math.sin(a) * (up ? 0.95 * (1 - sep * 0.92) : 0.95) * Math.exp(-Math.abs(y0) / 420);
        const stag = -Math.exp(-((u + 0.12) ** 2) / 0.03) * 30 * Math.sin(a) * 2;
        const curl = up && u > 0.25 ? sep * Math.sin(u * 13 - f * 0.34 + j * 1.7) * 22 * Math.min(1, (u - 0.25) * 2.4) * Math.exp(-(Math.abs(y0) - 42) / 95) : 0;
        d += `${i ? 'L' : 'M'}${x},${(y0 + body + wash + stag + curl).toFixed(1)}`;
      }
      return <path key={j} d={d} strokeDasharray="46 18" strokeDashoffset={-f * 9} opacity={up && sep > 0.5 ? 0.95 : 0.8} />;
    })}
  </g>
);

export const A2Manual: React.FC = () => {
  const f = useCurrentFrame(), B = beats(ID), s = (i: number) => B[i].from, v = (i: number, t: number) => voiceStart(B[i]) + B[i].voice * t;
  // Rostrum camera: which point of the page sits in the middle of the frame, and how close.
  const cx = keys(f, [[0, 400], [s(1) - 6, 430], [s(1) + 16, 540], [s(2) - 8, 540], [s(2) + 16, 540], [s(5) - 8, 556], [s(5) + 18, 540], [s(6) - 8, 540], [s(6) + 18, 540]]);
  const cy = keys(f, [[0, 560], [s(1) - 6, 552], [s(1) + 16, 850], [s(2) - 8, 862], [s(2) + 18, 1640], [s(5) - 8, 1650], [s(5) + 20, 2560], [s(6) - 8, 2566], [s(6) + 20, 3290], [length(ID), 3300]]);
  const z = keys(f, [[0, 1.62], [s(1) - 6, 1.5], [s(1) + 16, 1.12], [s(2) + 18, 1.06], [s(5) - 8, 1.1], [s(5) + 20, 1.04], [length(ID), 1.1]]);
  const tilt = keys(f, [[0, -2.4], [s(1) + 16, 0.6], [s(2) + 18, -0.5], [s(5) + 20, 0.7], [s(6) + 20, -0.6]]);
  const bank = keys(f, [[s(1), 0], [v(2, -0.05), 0], [v(2, 0.55), 30], [v(3, -0.05), 30], [v(3, 0.5), 45], [v(4, -0.05), 45], [v(4, 0.55), 60]]);
  const curve = p(f, s(2) - 2, s(2) + 26, inOut), on = p(f, s(2) + 4, s(2) + 14);
  const curveD = 'M' + Array.from({length: 73}, (_, i) => `${X(i)},${Y(vs(i))}`).join('L');
  const aoa = keys(f, [[s(5), 5], [v(5, 0.55), 18]]), sep = p(f, v(5, 0.38), v(5, 0.62));
  const stamps: [number, number, number][] = [[2, 30, 54], [3, 45, 59], [4, 60, 71]];
  const T: React.FC<{x: number; y: number; s: number; w?: number; a?: 'start' | 'middle' | 'end'; c?: string; children: React.ReactNode; o?: number; ltr?: boolean}> = ({x, y, s: size, w = 600, a = 'middle', c = INK, children, o = 1, ltr}) => (
    <text x={x} y={y} fontFamily="Assistant" fontWeight={w} fontSize={size} textAnchor={a} fill={c} opacity={o} direction={ltr ? 'ltr' : 'rtl'}>{children}</text>
  );
  const warn = f >= s(6);
  return (
    <AbsoluteFill style={{background: '#8E979F'}}>
      <div style={{position: 'absolute', width: 1080, height: 4600, transformOrigin: '0 0', transform: `translate(540px, 760px) rotate(${tilt}deg) scale(${z}) translate(${-cx}px, ${-cy}px)`, background: PAPER, boxShadow: '0 0 90px rgba(20,28,40,.5)'}}>
        <svg width={1080} height={4600} viewBox="0 0 1080 4600">
          <defs>
            <filter id="rough" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves={3} seed={4} /><feDisplacementMap in="SourceGraphic" scale={7} /></filter>
            <filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves={2} seed={9} /><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .36  0 0 0 0 .4  0 0 0 .11 0" /></filter>
          </defs>
          <rect width={1080} height={4600} filter="url(#paper)" />
          {/* header */}
          <rect x={90} y={196} width={900} height={6} fill={INK} /><T x={990} y={176} s={34} w={800} a="start">פרק 5 · ביצועים</T><T x={90} y={176} s={30} a="end" ltr>5-12</T>
          <T x={990} y={290} s={64} w={800} a="start">5.3 מהירויות הזדקרות</T>
          {/* table */}
          <g>
            <rect x={90} y={350} width={900} height={330} fill="none" stroke={INK} strokeWidth={4} />
            <rect x={90} y={350} width={900} height={78} fill={INK} />
            <T x={860} y={402} s={36} w={800} c={PAPER}>תצורה</T><T x={560} y={402} s={36} w={800} c={PAPER}>הטיה</T><T x={250} y={402} s={36} w={800} c={PAPER}>מהירות</T>
            <T x={860} y={518} s={42} w={600}>מדפים 0°</T><T x={250} y={530} s={72} w={800} ltr>50 KT</T>
            <rect x={490} y={458} width={140 * p(f, s(1) + 6, s(1) + 22, inOut)} height={76} fill={MARK} style={{mixBlendMode: 'multiply'}} /><T x={560} y={522} s={62} w={800} ltr>0°</T>
            <line x1={90} x2={990} y1={556} y2={556} stroke={INK} strokeWidth={3} />
            <T x={860} y={634} s={42} w={600}>מדפים 30°</T><T x={250} y={644} s={62} w={600} ltr>44 KT</T><T x={560} y={642} s={62} w={600} ltr>0°</T>
            <line x1={410} x2={410} y1={350} y2={680} stroke={INK} strokeWidth={3} /><line x1={700} x2={700} y1={350} y2={680} stroke={INK} strokeWidth={3} />
          </g>
          <Pencil d={loop(252, 506, 150, 62)} t={p(f, v(0, 0.45), v(0, 0.8), inOut)} w={9} />
          <T x={990} y={742} s={30} a="start" c="#5A677D">משקל מרבי, אף־מטוס בגבול קדמי. ערכים לדוגמה.</T>
          {/* level flight */}
          <Front x={540} y={930} k={1.55} bank={0} /><line x1={110} x2={970} y1={935} y2={935} stroke={RED} strokeWidth={4} strokeDasharray="20 14" opacity={p(f, s(1) + 10, s(1) + 24)} />
          <T x={540} y={1120} s={34} c="#5A677D">איור 5-3. טיסה ישרה, 1G</T>
          {/* chart */}
          <T x={990} y={1222} s={46} w={800} a="start">איור 5-4. הזדקרות מול זווית הטיה</T>
          <g>
            {Array.from({length: 16}, (_, i) => <line key={i} x1={X(i * 5)} x2={X(i * 5)} y1={CY} y2={CY + CH} stroke={RULE} strokeWidth={i % 3 === 0 ? 3 : 1.2} />)}
            {Array.from({length: 13}, (_, i) => <line key={i} x1={CX} x2={CX + CW} y1={Y(40 + i * 5)} y2={Y(40 + i * 5)} stroke={RULE} strokeWidth={i % 2 === 0 ? 3 : 1.2} />)}
            <rect x={CX} y={CY} width={CW} height={CH} fill="none" stroke={INK} strokeWidth={5} />
            {[0, 15, 30, 45, 60, 75].map((d) => <T key={d} x={X(d)} y={CY + CH + 50} s={38} w={800} ltr>{d}°</T>)}
            {[40, 50, 60, 70, 80, 90, 100].map((k) => <T key={k} x={CX - 18} y={Y(k) + 13} s={38} w={800} a="end" ltr>{k}</T>)}
            <T x={CX + CW / 2} y={CY + CH + 106} s={36} w={600}>זווית הטיה</T>
            <text transform={`translate(${CX - 98},${CY + CH / 2}) rotate(-90)`} textAnchor="middle" fontFamily="Assistant" fontWeight={600} fontSize={36} fill={INK} direction="rtl">מהירות הזדקרות (קשר)</text>
            <path d={curveD} fill="none" stroke={INK} strokeWidth={11} pathLength={1} strokeDasharray={`${curve} 2`} />
          </g>
          <g opacity={on}>
            <rect x={232} y={CY + 34} width={390} height={300} fill={PAPER} stroke={INK} strokeWidth={4} />
            <line x1={250} x2={604} y1={CY + 186} y2={CY + 186} stroke={RED} strokeWidth={3} strokeDasharray="14 10" /><Front x={427} y={CY + 190} k={0.68} bank={bank} w={4} />
            <path d={`M${X(bank)},${CY + CH} V${Y(vs(bank))} H${CX}`} fill="none" stroke={RED} strokeWidth={6} strokeDasharray="18 12" />
            <circle cx={X(bank)} cy={Y(vs(bank))} r={19} fill={RED} stroke={PAPER} strokeWidth={6} />
          </g>
          {stamps.map(([i, d, k]) => {
            const t = p(f, v(i, 0.42), v(i, 0.42) + 9);
            return t > 0 && <g key={i} transform={`translate(${X(d) + 94},${Y(vs(d)) + 74}) scale(${mix(1.7, 1, t)})`} opacity={t}><rect x={-64} y={-62} width={128} height={84} rx={8} fill={RED} /><T x={0} y={4} s={74} w={800} c="#fff" ltr>{k}</T></g>;
          })}
          {/* angle of attack */}
          <T x={990} y={2250} s={46} w={800} a="start">איור 5-5. זווית התקפה קריטית</T>
          <g transform="translate(540,2590)">
            <Flow aoa={aoa} sep={sep} f={f} />
            <g transform={`rotate(${aoa}) translate(0,0)`}><path d={foilPath(560)} fill={PAPER} stroke={INK} strokeWidth={7} strokeLinejoin="round" /><line x1={-230} x2={420} y1={0} y2={0} stroke={INK} strokeWidth={3} strokeDasharray="16 10" /></g>
            <line x1={-420} x2={430} y1={0} y2={0} stroke={RED} strokeWidth={4} strokeDasharray="20 14" />
            <T x={-330} y={-232} s={96} w={800} c={sep > 0.5 ? RED : INK} ltr>{Math.round(aoa)}°</T>
            <T x={250} y={-246} s={56} w={800} c={RED} o={sep}>הזרימה ניתקת</T>
          </g>
          {/* base to final */}
          <T x={990} y={2930} s={46} w={800} a="start">איור 5-6. פנייה לפיינל, מבט מלמעלה</T>
          <g transform="translate(0,2980)">
            <rect x={486} y={-10} width={108} height={300} fill="#5B6472" stroke={INK} strokeWidth={5} /><path d="M540,20 V270" stroke="#fff" strokeWidth={7} strokeDasharray="34 22" /><path d="M503,268 h16 M527,268 h12 M545,268 h12 M563,268 h14" stroke="#fff" strokeWidth={22} />
            <path d="M540,300 V690" stroke={INK} strokeWidth={4} strokeDasharray="20 14" />
            <path d="M960,600 H700 Q470,600 452,470" fill="none" stroke={INK} strokeWidth={9} pathLength={1} strokeDasharray={`${p(f, s(6) + 4, v(6, 0.32), inOut)} 2`} />
            <Pencil d="M452,470 Q444,400 500,372 Q560,350 566,420" t={p(f, v(6, 0.42), v(6, 0.54), inOut)} w={10} />
            <Pencil d="M470,340 L600,470 M600,335 L466,474" t={p(f, v(6, 0.56), v(6, 0.68), inOut)} w={13} />
            <path d="M452,470 Q430,330 392,210 Q360,100 392,-20" fill="none" stroke="#1F7A3F" strokeWidth={13} strokeLinecap="round" pathLength={1} strokeDasharray={`${p(f, v(6, 0.72), v(6, 0.98), inOut)} 2`} opacity={p(f, v(6, 0.72), v(6, 0.74))} />
            <T x={214} y={150} s={52} w={800} c="#1F7A3F" o={p(f, v(6, 0.86), v(6, 0.96))}>הולכים סביב</T><T x={770} y={420} s={52} w={800} c={RED} o={p(f, v(6, 0.56), v(6, 0.66))}>לא מהדקים</T>
            <T x={850} y={572} s={36} w={600}>רגל בסיס</T><T x={625} y={690} s={36} w={600}>ציר</T>
          </g>
        </svg>
      </div>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 55%, rgba(18,26,40,.34))'}} />
      <div dir="rtl" style={{position: 'absolute', left: 70, right: 70, top: 1318, minHeight: 236, background: PAPER, border: `7px solid ${warn ? RED : INK}`, boxShadow: '0 16px 50px rgba(18,26,40,.35)'}}>
        <div style={{background: warn ? RED : INK, color: PAPER, fontFamily: F.assistant, fontWeight: 800, fontSize: 40, textAlign: 'center', padding: '4px 0 8px'}}>{warn ? 'אזהרה' : 'הערה'}</div>
        <div style={{height: warn ? 236 : 168}} />
      </div>
      <Captions id={ID} dim={0.12} rise={0} style={{top: 1402, left: 100, right: 100, fontFamily: F.assistant, fontWeight: 800, fontSize: 66, lineHeight: 1.08, color: INK}} hot={{color: RED}} />
      <Voice id={ID} />
      <Bed s="pad_open" id={ID} v={0.13} />
      <Sfx at={v(0, 0.45)} s="pencil" v={0.55} /><Sfx at={s(1) + 5} s="pencil" v={0.35} rate={0.8} /><Sfx at={s(1) - 4} s="whoosh" v={0.2} /><Sfx at={s(2) - 6} s="whoosh" v={0.28} />
      {stamps.map(([i], k) => <Sfx key={i} at={v(i, 0.42)} s="stamp" v={0.55 + k * 0.12} />)}
      <Sfx at={s(5) - 6} s="whoosh" v={0.28} /><Sfx at={v(5, 0.4)} s="stall_horn" v={0.2} /><Sfx at={s(6) - 6} s="whoosh" v={0.28} />
      <Sfx at={v(6, 0.42)} s="pencil" v={0.5} /><Sfx at={v(6, 0.57)} s="pencil" v={0.6} rate={1.2} /><Sfx at={v(6, 0.72)} s="whoosh_low" v={0.4} />
    </AbsoluteFill>
  );
};
