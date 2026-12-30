import React from 'react';
import {useCurrentFrame} from 'remotion';
import {F} from './fonts';
import {beats, FPS} from './timeline';
import {mix, p} from './anim';
/** The graphic language of the p-series: thin lines, glass chips, tall figures. Everything sits above y=1300. */
export const C = {ink: '#F7FAFF', amber: '#FFC530', cyan: '#7FE4FF', red: '#FF5B3D', green: '#5CF2A0', glass: 'rgba(5,12,26,.58)', edge: 'rgba(255,255,255,.22)'};
const shade = '0 2px 4px rgba(0,6,18,.55), 0 6px 30px rgba(0,6,18,.55)';
export type Track = Record<string, number[][]>;
/** where a tracked point is on the screen, in pixels, `k` frames into its shot */
export const at = (T: Track, key: string, k: number) => { const a = T[key], q = a[Math.max(0, Math.min(a.length - 1, Math.round(k)))]; return {x: q[0] * 1080, y: q[1] * 1920, z: q[2]}; };
/** 0..1 while an element is on: eases in at `a`, out at `z` */
export const life = (f: number, a: number, z: number, i = 9, o = 5) => p(f, a, a + i) * (1 - p(f, z - o, z));
const Num: React.FC<{children: React.ReactNode; size: number; c?: string; style?: React.CSSProperties}> = ({children, size, c = C.ink, style}) => <span dir="ltr" style={{fontFamily: F.barlow, fontWeight: 700, fontSize: size, lineHeight: 0.86, letterSpacing: '-.012em', color: c, fontVariantNumeric: 'tabular-nums', textShadow: shade, ...style}}>{children}</span>;
export const Chip: React.FC<{children: React.ReactNode; c?: string; size?: number; solid?: boolean; style?: React.CSSProperties}> = ({children, c = C.ink, size = 42, solid, style}) => <span dir="rtl" style={{display: 'inline-flex', alignItems: 'center', gap: '.4em', fontFamily: F.heebo, fontWeight: 800, fontSize: size, lineHeight: 1, padding: '.32em .62em .38em', borderRadius: 999, whiteSpace: 'nowrap', color: solid ? '#071020' : c, background: solid ? c : C.glass, border: solid ? 'none' : `2px solid ${C.edge}`, boxShadow: '0 8px 30px rgba(0,6,18,.35)', ...style}}>{children}</span>;
/** Headline figure: chip with the name, a tall number that rolls up, a unit. Centred. */
export const Figure: React.FC<{a: number; z: number; y?: number; name?: React.ReactNode; to: number; from?: number; dur?: number; fmt?: (n: number) => string; unit?: string; c?: string; size?: number; sub?: React.ReactNode; hit?: number}> = ({a, z, y = 200, name, to, from = 0, dur = 18, fmt = (n) => Math.round(n).toLocaleString('en-US'), unit, c = C.ink, size = 230, sub, hit}) => {
  const f = useCurrentFrame(); if (f < a || f >= z) return null; const q = life(f, a, z), t = p(f, a + 1, a + dur), bump = hit !== undefined && f >= hit ? 0.09 * Math.exp(-(f - hit) / 3) : 0;
  return <div style={{position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center', opacity: q, transform: `translateY(${(1 - p(f, a, a + 9)) * 36}px) scale(${1 + bump})`, transformOrigin: '50% 40%'}}>
    {name && <div style={{marginBottom: 22}}><Chip>{name}</Chip></div>}
    <div dir="rtl" style={{display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: size * 0.1}}><Num size={size} c={c}>{fmt(mix(from, to, t))}</Num>{unit && <span style={{fontFamily: F.heebo, fontWeight: 800, fontSize: size * 0.29, color: c, textShadow: shade}}>{unit}</span>}</div>
    {sub && <div style={{marginTop: 20}}>{sub}</div>}
  </div>;
};
/** A label tied to a point in the 3D scene: ring, hairline, text. */
export const Pin: React.FC<{a: number; z: number; x: number; y: number; dx?: number; dy?: number; children: React.ReactNode; c?: string; size?: number; dot?: boolean; solid?: boolean}> = ({a, z, x, y, dx = 0, dy = -150, children, c = C.ink, size = 40, dot = true, solid}) => {
  const f = useCurrentFrame(); if (f < a || f >= z) return null; const o = 1 - p(f, z - 5, z), g = p(f, a, a + 8), t = p(f, a + 5, a + 12), L = Math.hypot(dx, dy), ex = x + dx * g, ey = y + dy * g, pulse = ((f - a) % 24) / 24;
  return <><svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: o, overflow: 'visible'}}>{dot && <><circle cx={x} cy={y} r={9 + 26 * pulse} fill="none" stroke={c} strokeWidth={3} opacity={(1 - pulse) * 0.8} /><circle cx={x} cy={y} r={8} fill={c} /></>}{L > 40 && <path d={`M${x} ${y} L${ex} ${ey}`} stroke={c} strokeWidth={3.5} opacity={0.95} />}</svg>
    <div style={{position: 'absolute', left: Math.max(150, Math.min(930, x + dx)), top: y + dy, transform: `translate(-50%,${dy <= 0 ? '-100%' : '0'}) translateY(${(1 - t) * (dy <= 0 ? 16 : -16)}px)`, opacity: t * o}}><Chip size={size} c={solid ? c : C.ink} solid={solid} style={solid ? undefined : {borderColor: c}}>{children}</Chip></div></>;
};
/** Seconds draining from a ring. */
export const Countdown: React.FC<{a: number; z: number; x: number; y: number; from: number; r?: number}> = ({a, z, x, y, from, r = 150}) => {
  const f = useCurrentFrame(); if (f < a || f >= z) return null; const q = life(f, a, z), n = Math.max(0, from * (1 - (f - a - 4) / (z - a - 10))), c = n > from * 0.45 ? C.amber : C.red, L = 2 * Math.PI * r;
  return <div style={{position: 'absolute', left: x - r - 20, top: y - r - 20, width: 2 * r + 40, height: 2 * r + 40, opacity: q, transform: `scale(${0.8 + 0.2 * p(f, a, a + 9)})`}}><svg width={2 * r + 40} height={2 * r + 40}><circle cx={r + 20} cy={r + 20} r={r + 8} fill="rgba(5,12,26,.62)" /><circle cx={r + 20} cy={r + 20} r={r} fill="none" stroke="rgba(255,255,255,.16)" strokeWidth={14} /><circle cx={r + 20} cy={r + 20} r={r} fill="none" stroke={c} strokeWidth={14} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - Math.min(1, n / from))} transform={`rotate(-90 ${r + 20} ${r + 20})`} /></svg>
    <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}><Num size={r * 1.12} c={c}>{Math.min(from, Math.ceil(n))}</Num><span style={{fontFamily: F.heebo, fontWeight: 800, fontSize: r * 0.25, color: '#fff', marginTop: 8}}>שניות</span></div></div>;
};
/** Altimeter tape on the left edge. `marks` are named heights. */
export const Tape: React.FC<{ft: number; marks?: [number, string, string][]; o?: number; top?: number; h?: number; span?: number; c?: string}> = ({ft, marks = [], o = 1, top = 330, h = 860, span = 26000, c = C.ink}) => {
  const y = (v: number) => h / 2 - ((v - ft) / span) * h, T: React.ReactNode[] = [];
  for (let v = Math.max(0, Math.ceil((ft - span / 2) / 1000) * 1000); v <= ft + span / 2; v += 1000) { const big = v % 5000 === 0, e = Math.min(1, Math.min(y(v), h - y(v)) / 130); if (e > 0) T.push(<g key={v} opacity={e}><rect x={0} y={y(v) - 2} width={big ? 44 : 22} height={4} fill="#fff" />{big && Math.abs(y(v) - h / 2) > 74 && <text x={56} y={y(v) + 12} fill="#fff" fontFamily="Barlow Condensed" fontWeight={600} fontSize={36}>{v.toLocaleString('en-US')}</text>}</g>); }
  return <div style={{position: 'absolute', left: 44, top, width: 330, height: h, opacity: o}}><svg width={330} height={h} style={{overflow: 'visible', filter: 'drop-shadow(0 2px 6px rgba(0,6,18,.7))'}}><rect x={-3} y={0} width={5} height={h} fill="#fff" opacity={0.55} />{T}{marks.map(([v, t, k]) => { const q = y(v), e = Math.min(1, Math.min(q, h - q) / 90); return e > 0 && Math.abs(q - h / 2) > 64 ? <g key={v} opacity={e}><rect x={0} y={q - 4} width={150} height={8} rx={4} fill={k} /><text x={164} y={q + 12} fill={k} fontFamily="Heebo" fontWeight={800} fontSize={34} direction="rtl" textAnchor="end">{t}</text></g> : null; })}</svg>
    <div style={{position: 'absolute', left: -6, top: h / 2 - 52, height: 104, display: 'flex', alignItems: 'center'}}><svg width={26} height={104}><path d="M26 0 L0 52 L26 104Z" fill={c === C.ink ? '#071020' : c} opacity={0.92} /></svg><div style={{height: 104, background: c === C.ink ? 'rgba(7,16,32,.92)' : c, borderRadius: '0 16px 16px 0', padding: '0 22px 0 8px', display: 'flex', alignItems: 'center', gap: 10}}><Num size={84} c={c === C.ink ? '#fff' : '#071020'} style={{textShadow: 'none'}}>{(Math.round(ft / 100) * 100).toLocaleString('en-US')}</Num><span style={{fontFamily: F.barlow, fontWeight: 600, fontSize: 40, color: c === C.ink ? '#B9C7DC' : '#071020'}}>ft</span></div></div></div>;
};
/** Darkens the sky behind the figures, so white and amber read on clouds. */
export const Scrim: React.FC<{o?: number; left?: boolean}> = ({o = 0.5, left}) => <div style={{position: 'absolute', inset: 0, background: `linear-gradient(rgba(4,10,24,${o}) 8%, rgba(4,10,24,${o * 0.7}) 24%, transparent 42%)${left ? ', linear-gradient(to right, rgba(4,10,24,.62), rgba(4,10,24,.38) 17%, transparent 31%)' : ''}`}} />;
/** steps through values, moving fast at the start of each line */
export const steps = (f: number, id: string, vals: number[], dur = 22) => { const B = beats(id); let v = vals[0]; for (let i = 1; i < vals.length; i++) v = mix(v, vals[i], p(f, B[i].from - 3, B[i].from + dur, (t) => 1 - (1 - t) ** 4)); return v; };
export const cap = {font: F.heebo, size: 118, hot: C.amber, stroke: 15, strokeColor: 'rgba(4,10,22,.92)', top: 1330, glow: '0 8px 30px rgba(0,6,18,.6)'};
export {F, FPS, Num};
