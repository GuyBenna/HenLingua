import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {F} from '../lib/fonts';
import {word} from '../lib/timeline';
import {inOut, mix, p} from '../lib/anim';
import {Captions, Flash, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
import {Illustration, Label} from '../lib/callout';

const ID = 'n6-clouds', LIME = '#D6FF3F', NAVY = '#07101F', G = 'contrast(1.08) saturate(1.3) brightness(1.06)';
const ROW: [number, number, string][] = [[0, 520, '50% 45%'], [520, 420, '50% 47%'], [940, 420, '50% 55%']];
export const N6Clouds: React.FC = () => {
  const {f, B, end} = useBeats(ID), go = B[0].at + B[0].voice, n = Math.floor((f - go) / 24), left = 3 - n, cut = B[1].from, x = p(f, cut, cut + 9, inOut);
  return (
    <AbsoluteFill style={{background: NAVY}}>
      {f < B[2].from && ROW.map(([y, h, pos], i) => { const me = i === 1, q = me ? x : 0, inn = p(f, -4, 4 + i * 3);
        return <div key={i} style={{position: 'absolute', left: 0, width: 1080, top: mix(y, 0, q), height: mix(h - 8, 1920, q), overflow: 'hidden', zIndex: me ? 2 : 1, transform: `translateX(${(1 - inn) * (i % 2 ? -300 : 300)}px)`}}>
          <Img src={staticFile(`img/cloud${i + 1}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: me ? `50% ${mix(43, 50, q)}%` : pos, filter: G, transform: `scale(${1.02 + 0.0011 * f + 0.25 * (1 - inn)})`}} />
          {f < cut + 3 && <div style={{position: 'absolute', right: 48, top: i === 0 ? 215 : 40, width: 150, height: 150, borderRadius: 80, background: LIME, color: NAVY, fontFamily: F.heebo, fontWeight: 900, fontSize: 112, lineHeight: '144px', textAlign: 'center'}}>{i + 1}</div>}</div>; })}
      {f >= go && f < cut && left > 0 && (() => { const t = (f - go) / 24 - n; return <svg width={1080} height={1920} style={{position: 'absolute', zIndex: 5}}><g transform={`translate(540,1560) scale(${1.25 + 0.35 * Math.exp(-t * 9)})`}><circle r={128} fill={NAVY} stroke="rgba(255,255,255,.25)" strokeWidth={20} /><circle r={128} fill="none" stroke={LIME} strokeWidth={20} pathLength={1} strokeDasharray={1} strokeDashoffset={t} transform="rotate(-90)" /><text y={58} textAnchor="middle" fill="#fff" fontFamily="Heebo" fontWeight={900} fontSize={168}>{left}</text></g></svg>; })()}
      {f >= cut + 3 && f < B[2].from && <div style={{position: 'absolute', zIndex: 3, left: 0, right: 0, top: 190, textAlign: 'center', fontFamily: F.heebo, fontWeight: 900, fontSize: 420, lineHeight: 1, color: LIME, WebkitTextStroke: `26px ${NAVY}`, paintOrder: 'stroke fill', transform: `scale(${mix(1.7, 1, p(f, cut + 3, cut + 9))})`}}>2</div>}
      <Shot src="n6-wave" from={B[2].from} to={B[3].from} filter={G} />
      <Shot src="n6-rotor" from={B[3].from} to={B[4].from} filter={G} />
      <Shot src="n6-fuji" from={B[4].from} to={B[5].from} filter={G} kick={[word(B[4], 'פירקו')]} />
      <Shot src="n6-avoid" from={B[5].from} to={end} filter={G} />
      <AbsoluteFill style={{zIndex: 4}}>
        <Vignette a={0.3} bottom={0.5} />
        <Label at={word(B[3], 'הרוטור')} out={B[4].from} y={230} size={64} bg="#E8330C">רוטור</Label>
        <Label at={word(B[4], 'גלי')} out={B[5].from} y={210} size={54} bg="rgba(7,16,31,.8)">הר פוג׳י, 5 במרץ 1966</Label>
        <Flash at={cut} d={6} o={0.7} />
        <Illustration y={155} />
        <Captions id={ID} hide={[[go + 3, cut]]} s={{font: F.heebo, size: 122, hot: LIME, stroke: 20, strokeColor: NAVY, top: 1385}} />
      </AbsoluteFill>
      <Voice id={ID} />
      <Music s="mx_quiz" id={ID} v={0.9} duck={0.6} to={cut} fade={1} /><Music s="mx_dark" id={ID} v={1} duck={0.65} from={cut + 6} />
      <Sfx at={0} s="whoosh" v={0.5} /><Sfx at={4} s="whoosh" v={0.35} rate={1.2} />{[0, 1, 2].map((i) => <Sfx key={i} at={go + i * 24} s="beep" v={0.55} />)}<Sfx at={go + 72} s="beep_hi" v={0.6} /><Sfx at={cut} s="boom" v={0.7} /><Sfx at={cut + 3} s="right" v={0.45} />
      <Sfx at={B[2].from} s="bed_wind" v={0.45} len={end - B[2].from} /><Sfx at={B[2].from} s="gust" v={0.5} /><Sfx at={B[3].from} s="whoosh_low" v={0.6} /><Sfx at={word(B[3], 'הרוטור') + 10} s="drop" v={0.4} /><Sfx at={B[4].from} s="bed_jet" v={0.25} len={B[5].from - B[4].from} /><Sfx at={word(B[4], 'באוויר') + 6} s="rip" v={0.3} /><Sfx at={word(B[4], 'באוויר') + 6} s="boom" v={0.35} /><Sfx at={B[5].from} s="whoosh" v={0.4} /><Sfx at={B[5].from} s="bed_prop" v={0.2} len={end - B[5].from} />
    </AbsoluteFill>
  );
};
