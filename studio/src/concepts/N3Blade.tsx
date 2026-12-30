import React from 'react';
import {AbsoluteFill} from 'remotion';
import {F} from '../lib/fonts';
import {word} from '../lib/timeline';
import {Captions, Flash, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
import {Callout, Illustration, Label} from '../lib/callout';

const ID = 'n3-blade', ORG = '#FF7A1A', G = 'contrast(1.08) saturate(1.12)';
export const N3Blade: React.FC = () => {
  const {B, end} = useBeats(ID), rel = B[2].from + 17, hit = B[3].from + 12;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Shot src="n3-hook" from={0} to={B[1].from} filter={G} />
      <Shot src="n3-charge" from={B[1].from} to={B[2].from} filter={G} />
      <Shot src="n3-release" from={B[2].from} to={rel} filter={G} />
      <Shot src="n3-release-slow" from={rel} to={B[3].from} filter={G} kick={[rel]} />
      <Shot src="n3-ring" from={B[3].from} to={B[4].from} filter={G} kick={[hit]} />
      <Shot src="n3-stand" from={B[4].from} to={B[5].from} filter={G} />
      <Shot src="n3-crack" from={B[5].from} to={B[6].from} filter={G} />
      <Shot src="n3-walk" from={B[6].from} to={end} filter={`${G} brightness(1.25)`} />
      <Vignette a={0.5} bottom={0.55} />
      <Callout at={word(B[1], 'מטען') + 26} out={B[2].from - 2} from={[508, 1165]} to={[392, 940]} side="l" text="מטען נפץ" c={ORG} size={56} />
      <Label at={word(B[2], 'מהירות')} out={B[3].from} y={230} size={60} bg="rgba(8,12,20,.78)" border={`3px solid ${ORG}`} font={F.plex}>קצה הלהב: מעל מאך 1</Label>
      <Callout at={word(B[3], 'חייבת') - 3} out={B[4].from - 2} from={[600, 1050]} to={[720, 1160]} text="טבעת בלימה" c={ORG} size={52} />
      <Label at={word(B[5], '2018')} out={B[6].from} y={230} size={56} bg="rgba(8,12,20,.78)" font={F.plex}>סאות׳ווסט 1380</Label>
      <Flash at={rel} d={8} c="#FFE0B0" o={0.95} /><Flash at={hit} d={6} c="#FFD9A0" o={0.6} />
      <Illustration />
      <Captions id={ID} s={{font: F.plex, size: 120, weight: 700, hot: ORG, stroke: 14, strokeColor: 'rgba(5,8,14,.92)', top: 1300}} />
      <Voice id={ID} />
      <Music s="mx_drive" id={ID} v={0.42} duck={0.5} mute={[[B[2].from - 2, B[3].from], [B[5].from - 2, B[6].from]]} />
      <Music s="mx_dark" id={ID} v={0.9} duck={0.7} from={B[5].from} to={B[6].from} />
      <Sfx at={0} s="riser" v={0.55} /><Sfx at={0} s="bed_jet" v={0.4} len={B[2].from} /><Sfx at={word(B[0], 'בכוונה')} s="drop" v={0.6} /><Sfx at={B[1].from} s="whoosh" v={0.4} />{[30, 42, 54, 66].map((x) => <Sfx key={x} at={B[1].from + x} s="beep" v={0.3} />)}
      <Sfx at={rel} s="explode" v={1} /><Sfx at={rel + 6} s="clank" v={0.5} rate={0.6} /><Sfx at={rel + 20} s="whoosh_low" v={0.5} rate={0.8} /><Sfx at={hit} s="clank" v={0.9} rate={0.7} /><Sfx at={hit} s="boom" v={0.8} /><Sfx at={hit + 8} s="rip" v={0.35} />
      <Sfx at={B[4].from} s="spool_down" v={0.45} /><Sfx at={B[5].from} s="drop" v={0.5} /><Sfx at={word(B[5], 'סדק')} s="rip" v={0.28} rate={0.7} /><Sfx at={B[6].from} s="whoosh" v={0.35} /><Sfx at={B[6].from + 8} s="click" v={0.8} />
    </AbsoluteFill>
  );
};
