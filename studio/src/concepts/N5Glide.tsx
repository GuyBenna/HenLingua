import React from 'react';
import {AbsoluteFill} from 'remotion';
import track from '../data/glide-track.json';
import {F} from '../lib/fonts';
import {word} from '../lib/timeline';
import {p} from '../lib/anim';
import {Illustration} from '../lib/callout';
import {Captions, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';

const ID = 'n5-glide', TR = track as unknown as Record<string, [number, number, number]>[];
const AC = [['shuttle', 'מעבורת החלל', 14, '#FF4B2B', 2], ['c172', 'ססנה 172', 27, '#FFB20F', 3], ['b737', 'בואינג 737', 52, '#3BA0FF', 4], ['glider', 'דאון', 120, '#3DF58A', 5]] as const;
const CITY: [string, string, number][] = [['c_tlv', 'תל אביב', 0], ['c_herzliya', 'הרצליה', 2], ['c_netanya', 'נתניה', 3], ['c_caesarea', 'קיסריה', 4], ['c_haifa', 'חיפה', 5], ['c_rosh', 'ראש הנקרה', 5]];
export const N5Glide: React.FC = () => {
  const {f, B, end} = useBeats(ID), T = TR[Math.min(TR.length - 1, f)], at = (k: string) => { const [x, y, z] = T[k]; return {x: x * 1080, y: y * 1920, on: z > 0 && x > -0.05 && x < 1.05 && y > 0.04 && y < 0.8}; };
  const landed = (l: number, k: string) => B[l].from + Math.round((k === 'glider' ? 2.6 : 1.15) * 24) - 3, last = f >= B[6].from;
  return (
    <AbsoluteFill style={{background: '#04101E'}}>
      <Shot src="n5-map" from={0} to={end} filter="contrast(1.07) saturate(1.15)" kick={AC.map(([k, , , , l]) => landed(l, k))} />
      <Vignette a={0.35} bottom={0.5} />
      {f > B[1].from + 6 && CITY.map(([k, t, l]) => { const q = at(k), o = q.on && q.y < 1270 ? p(f, l === 0 ? B[1].from + 10 : l === 5 ? word(B[5], 'ראש') - 30 : B[l].from, (l === 0 ? B[1].from + 10 : l === 5 ? word(B[5], 'ראש') - 30 : B[l].from) + 8) : 0;
        return <div key={k} dir="rtl" style={{position: 'absolute', left: q.x, top: q.y, opacity: o, fontFamily: F.heebo, fontWeight: 800, fontSize: 50, lineHeight: 1, color: '#fff', textShadow: '0 2px 10px rgba(0,0,0,.95), 0 0 3px #000', whiteSpace: 'nowrap', transform: 'translate(16px,-50%)'}}><span style={{position: 'absolute', left: -30, top: 15, width: 18, height: 18, borderRadius: 9, background: '#fff', border: '4px solid #0A1626'}} />{t}</div>; })}
      {AC.map(([k, name, km, c, l], i) => { const q = at(k), t0 = B[l].from - 3, t1 = landed(l, k), g = p(f, t0, t1, (t) => t * t * t * (t * (t * 6 - 15) + 10)), done = f >= t1, intro = f < B[1].from + 18;
        if (!q.on) return null; const show = intro ? p(f, 5 + i * 4, 11 + i * 4) : last ? 1 : f >= t0 && (f < (B[l + 1]?.from ?? end) - 2) ? 1 : 0;
        return <div key={k} dir="rtl" style={{position: 'absolute', left: Math.max(130, Math.min(950, q.x)), top: q.y - (intro ? 74 - (i % 2) * -64 : last ? 60 : 130), transform: `translate(-50%,-50%) scale(${1 + (done && !last ? 0.25 * Math.exp(-(f - t1) / 3) : 0)})`, opacity: show, whiteSpace: 'nowrap', fontFamily: F.heebo, fontWeight: 900, fontSize: intro ? 38 : last ? 40 : 84, lineHeight: 1, color: intro || last ? '#0A1220' : '#fff', background: intro || last ? c : undefined, padding: intro || last ? '.2em .45em .26em' : undefined, borderRadius: 14, WebkitTextStroke: intro || last ? undefined : '14px #081020', paintOrder: 'stroke fill'}}>{!intro && !last && <div style={{fontSize: 40, WebkitTextStroke: 0, background: c, color: '#0A1220', borderRadius: 12, padding: '.18em .5em .24em', width: 'max-content', margin: '0 auto 10px'}}>{name}</div>}{intro ? name : <span dir="rtl">{Math.round(km * (last ? 1 : g))} ק״מ</span>}</div>; })}
      {f >= B[1].from && f < B[2].from && <div dir="ltr" style={{position: 'absolute', top: 190, left: 0, right: 0, textAlign: 'center', fontFamily: F.heebo, fontWeight: 900, fontSize: 170, color: '#fff', lineHeight: 1, WebkitTextStroke: '16px #081020', paintOrder: 'stroke fill', transform: `scale(${0.8 + 0.2 * p(f, B[1].from, B[1].from + 6)})`}}>10,000<span style={{fontSize: 70, marginLeft: 16}}>ft</span></div>}
      <Illustration />
      <Captions id={ID} s={{font: F.heebo, size: 124, hot: '#FFD60A', stroke: 20, strokeColor: '#06101E', top: 1320}} />
      <Voice id={ID} />
      <Music s="mx_race" id={ID} v={0.42} duck={0.55} mute={[[B[6].from - 3, B[6].from + 6]]} />
      <Sfx at={0} s="power_off" v={0.45} /><Sfx at={2} s="spool_down" v={0.45} /><Sfx at={0} s="bed_wind" v={0.3} len={end} /><Sfx at={word(B[0], 'מי')} s="whoosh" v={0.4} /><Sfx at={B[1].from} s="gust" v={0.5} />
      {AC.map(([k, , , , l]) => <React.Fragment key={k}><Sfx at={B[l].from - 4} s="whoosh" v={0.5} /><Sfx at={landed(l, k)} s="thud" v={0.4} /></React.Fragment>)}<Sfx at={landed(5, 'glider') + 2} s="right" v={0.5} /><Sfx at={B[6].from} s="boom" v={0.45} /><Sfx at={word(B[6], '1,000')} s="pop" v={0.6} /><Sfx at={word(B[6], 'מייל')} s="pop" v={0.6} rate={1.3} />
    </AbsoluteFill>
  );
};
