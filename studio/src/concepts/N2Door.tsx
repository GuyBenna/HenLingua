import React from 'react';
import {AbsoluteFill} from 'remotion';
import {F} from '../lib/fonts';
import {word} from '../lib/timeline';
import {Captions, Flash, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
import {Illustration, Label} from '../lib/callout';

const ID = 'n2-door', YEL = '#FFD60A', POP = 'contrast(1.06) saturate(1.22)';
export const N2Door: React.FC = () => {
  const {f, B, end} = useBeats(ID), land = Array.from({length: 6}, (_, i) => B[2].from + Math.round((0.35 + 0.32 + i * 0.42) * 24)), n = land.filter((x) => f >= x).length, last = land.filter((x) => f >= x).at(-1) ?? 0;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Shot src="n2-hook" from={0} to={B[1].from} filter={POP} />
      <Shot src="n2-pull" from={B[1].from} to={B[2].from} filter={POP} kick={[B[1].from]} />
      <Shot src="n2-cars" from={B[2].from} to={B[3].from} filter={POP} kick={land} />
      <Shot src="n2-plug" from={B[3].from} to={B[4].from} filter={POP} kick={[B[3].from + 36]} />
      <Shot src="n2-open" from={B[4].from} to={B[5].from} filter={POP} kick={[B[4].from + 24]} />
      <Shot src="n2-equal" from={B[5].from} to={B[6].from} filter={POP} />
      <Shot src="n2-gauge" from={B[6].from} to={end} filter={POP} />
      <Vignette a={0.35} bottom={0.42} />
      {n > 0 && f < B[3].from && <div dir="ltr" style={{position: 'absolute', top: 190, left: 0, right: 0, textAlign: 'center', fontFamily: F.heebo, fontWeight: 900, fontSize: 210, lineHeight: 1, color: n === 6 ? YEL : '#fff', WebkitTextStroke: '18px #0A0F1A', paintOrder: 'stroke fill', transform: `scale(${1 + 0.22 * Math.exp(-(f - last) / 3)})`}}>{(n * 1.5).toFixed(1).replace('.0', '')}<span style={{fontSize: 96, marginLeft: 22}}>טון</span></div>}
      {f >= B[3].from + 14 && f < B[4].from && <><Label at={B[3].from + 14} out={B[4].from} y={330} size={50} bg="#1F6FE5">בחוץ: לחץ נמוך</Label><Label at={B[3].from + 18} out={B[3].from + 52} y={1180} size={50} bg="#E8480C">בתוך התא: לחץ גבוה</Label></>}
      <Label at={word(B[4], '2023')} out={B[5].from} y={200} size={54} bg="rgba(8,12,20,.78)">דאגו, מאי 2023</Label>
      <Label at={B[5].from + 10} out={B[6].from} y={330} size={54} bg="#118A4A">לחץ שווה</Label>
      <Flash at={B[4].from + 22} d={5} o={0.5} />
      <Illustration />
      <Captions id={ID} s={{font: F.heebo, size: 128, hot: YEL, active: '#fff', stroke: 22, strokeColor: '#080B12', top: 1290}} />
      <Voice id={ID} />
      <Music s="mx_play" id={ID} v={0.85} duck={0.6} mute={[[B[1].from - 5, B[1].from + 16], [B[4].from + 18, B[4].from + 34]]} />
      <Sfx at={0} s="bed_jet" v={0.2} len={B[2].from} /><Sfx at={2} s="whoosh" v={0.4} /><Sfx at={word(B[0], 'בידית')} s="clank" v={0.35} /><Sfx at={B[1].from} s="thud" v={0.8} />{[14, 30].map((x) => <Sfx key={x} at={B[1].from + x} s="clank" v={0.4} rate={0.8} />)}
      {land.map((x, i) => <Sfx key={x} at={x} s="thud" v={0.85} rate={1 - i * 0.05} />)}<Sfx at={word(B[2], 'רכבים')} s="right" v={0.25} />
      <Sfx at={B[3].from} s="whoosh" v={0.45} /><Sfx at={B[3].from + 36} s="thud" v={0.8} /><Sfx at={B[3].from + 56} s="hiss" v={0.25} />
      <Sfx at={B[4].from} s="bed_wind" v={0.35} len={B[5].from - B[4].from} /><Sfx at={B[4].from + 22} s="explode" v={0.5} rate={1.5} /><Sfx at={B[4].from + 24} s="gust" v={0.8} /><Sfx at={B[5].from} s="whoosh_low" v={0.4} /><Sfx at={word(B[5], 'משתחרר')} s="pop" v={0.7} /><Sfx at={B[6].from} s="spool_down" v={0.18} rate={1.3} /><Sfx at={B[6].from + 55} s="right" v={0.5} />
    </AbsoluteFill>
  );
};
