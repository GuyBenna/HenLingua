import React from 'react';
import {AbsoluteFill} from 'remotion';
import {F} from '../lib/fonts';
import {word} from '../lib/timeline';
import {p} from '../lib/anim';
import {Captions, Flash, Grain, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
import {Illustration, Label} from '../lib/callout';

const ID = 'n1-ghost', RED = '#FF4A35', GRADE = 'brightness(1.22) contrast(1.08) saturate(1.02)';
export const N1Ghost: React.FC = () => {
  const {f, B, end} = useBeats(ID), cut = word(B[0], 'בתא', -2), same = word(B[3], 'אותו'), wrong = word(B[3], 'מחפשים'), fuel = word(B[5], 'הטיפה'), none = word(B[5], 'איש', -2);
  const fade = p(f, B[4].from + 6, B[5].from, (t) => t), dead = p(f, none, none + 14);
  const card = (x: number, t: string, on: string | null, sub: string) => (
    <div dir="rtl" style={{position: 'absolute', left: x, top: 420, width: 430, height: 210, borderRadius: 26, background: on ? on : 'rgba(10,14,22,.8)', border: '4px solid rgba(255,255,255,.35)', display: 'flex', flexDirection: 'column', justifyContent: 'center', textAlign: 'center', fontFamily: F.heebo, color: '#fff', opacity: p(f, same + 6, same + 13), transform: `translateY(${(1 - p(f, same + 6, same + 13)) * 40}px)`}}>
      <div style={{fontWeight: 900, fontSize: 60, lineHeight: 1.1}}>{t}</div>{on && <div style={{fontWeight: 500, fontSize: 38, marginTop: 8}}>{sub}</div>}</div>);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Shot src="n1-hook" from={0} to={cut} filter={GRADE} />
      <Shot src="n1-window" from={cut} to={B[1].from} filter={GRADE} />
      <Shot src="n1-top" from={B[1].from} to={B[2].from} filter={GRADE} />
      <Shot src="n1-knob" from={B[2].from} to={B[3].from} filter={GRADE} />
      <Shot src="n1-pilots" from={B[3].from} to={B[4].from} filter={GRADE} />
      <Shot src="n1-slump" from={B[4].from} to={B[5].from} filter={`${GRADE} blur(${(5 + fade * 14).toFixed(1)}px) brightness(${(1 - fade * 0.75).toFixed(2)})`} />
      <Shot src="n1-alone" from={B[5].from} to={B[6].from} filter={`${GRADE} brightness(${(1 - dead * 0.62).toFixed(2)}) saturate(${(1 - dead * 0.8).toFixed(2)})`} />
      <Shot src="n1-mask" from={B[6].from} to={end} filter={GRADE} />
      {f >= B[4].from && f < B[5].from && <AbsoluteFill style={{background: `radial-gradient(${(95 - fade * 60).toFixed(0)}% ${(62 - fade * 38).toFixed(0)}% at 46% 36%, transparent 30%, rgba(0,0,0,.93) 100%)`}} />}
      <Vignette a={0.5} bottom={0.5} />
      {f >= B[1].from && f < B[2].from && (() => { const go = p(f, B[1].from + 6, B[2].from + 30, (x) => x), y = 1130 - 760 * go; return <svg width={1080} height={1920} style={{position: 'absolute', opacity: p(f, B[1].from + 2, B[1].from + 8)}}>
        <rect x={56} y={318} width={16} height={864} rx={8} fill="rgba(6,12,22,.7)" /><path d="M64,1170 V330" stroke="rgba(255,255,255,.55)" strokeWidth={5} strokeDasharray="3 20" strokeLinecap="round" /><path d={`M64,1170 V${y}`} stroke={RED} strokeWidth={9} strokeLinecap="round" /><circle cx={64} cy={y} r={17} fill="#fff" stroke={RED} strokeWidth={7} />
        {([[1170, 'לרנקה'], [330, 'אתונה']] as const).map(([cy, name]) => <g key={name}><circle cx={64} cy={cy} r={13} fill={RED} /><rect x={96} y={cy - 38} width={176} height={76} rx={38} fill="rgba(6,12,22,.78)" /><text x={184} y={cy + 17} fill="#fff" fontFamily="Heebo" fontWeight={800} fontSize={48} textAnchor="middle">{name}</text></g>)}</svg>; })()}
      <Label at={word(B[1], 'אוגוסט')} out={B[2].from} y={190} x={540} size={56} font={F.heebo}>הליוס 522</Label>
      {f >= same && f < B[4].from && <>
        <svg width={1080} height={400} style={{position: 'absolute', top: 210}}>{Array.from({length: 23}, (_, i) => { const h = (24 + 90 * Math.abs(Math.sin(i * 1.7 + f * 0.9)) * (f % 13 < 8 ? 1 : 0.12)) * p(f, same, same + 6); return <rect key={i} x={540 + (i - 11) * 24 - 6} y={95 - h / 2} width={12} height={h} rx={6} fill={RED} />; })}</svg>
        {card(80, 'דיחוס התא', f >= wrong ? 'rgba(214,40,24,.92)' : null, 'כאן הבעיה')}{card(570, 'תצורת המראה', f >= wrong ? 'rgba(70,78,92,.92)' : null, 'כאן מחפשים')}</>}
      <Label at={B[5].from + 5} out={fuel} y={230} size={50} border="3px solid rgba(80,255,150,.6)"><span style={{color: '#5CF59B', opacity: f % 20 < 12 ? 1 : 0.3}}>●</span> טייס אוטומטי</Label>
      <Label at={fuel} out={none} y={230} size={50} bg="rgba(190,30,15,.85)">הדלק נגמר</Label>
      <Grain o={0.16} /><Flash at={cut} o={0.35} d={5} />
      <Illustration />
      <Captions id={ID} s={{font: F.heebo, size: 116, hot: RED, weight: 900, top: 1300, color: '#F4F1EA'}} />
      <Voice id={ID} />
      <Music s="mx_dark" id={ID} v={0.95} duck={0.62} mute={[[cut - 2, cut + 9], [none - 2, B[6].from]]} />
      <Sfx at={0} s="flyby" v={0.75} rate={1.15} /><Sfx at={0} s="bed_jet" v={0.22} len={B[2].from} /><Sfx at={cut - 14} s="rise" v={0.18} rate={1.6} len={14} /><Sfx at={cut} s="drop" v={0.8} /><Sfx at={cut + 12} s="heart" v={0.8} />
      <Sfx at={B[1].from} s="gust" v={0.4} /><Sfx at={B[2].from} s="drop" v={0.35} /><Sfx at={word(B[2], 'ידני')} s="click" v={0.9} /><Sfx at={word(B[2], 'בבורר')} s="click" v={0.5} />
      <Sfx at={B[3].from} s="horn" v={0.42} /><Sfx at={B[3].from + 57} s="horn" v={0.22} /><Sfx at={wrong} s="stamp" v={0.55} />
      <Sfx at={B[4].from} s="heart" v={0.9} /><Sfx at={B[4].from + 4} s="whoosh_low" v={0.5} /><Sfx at={B[5].from} s="bed_wind" v={0.4} len={B[6].from - B[5].from} /><Sfx at={fuel} s="spool_down" v={0.5} /><Sfx at={B[6].from} s="boom" v={0.55} /><Sfx at={word(B[6], 'מסכה')} s="hiss" v={0.4} />
    </AbsoluteFill>
  );
};
