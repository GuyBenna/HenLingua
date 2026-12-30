import React from 'react';
import {AbsoluteFill} from 'remotion';
import skin from '../data/track/p3-skin.json';
import {p} from '../lib/anim';
import {Illustration} from '../lib/callout';
import {at, C, cap, Chip, F, Figure, life, Num, Pin, Scrim, Track} from '../lib/hud';
import {word} from '../lib/timeline';
import {Captions, Flash, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
/** Lightning hits an airliner: where the current goes and why nobody inside feels it. Facts: docs/research.md, p3. */
const ID = 'p3-bolt', BLUE = '#A9C8FF';
export const P3Bolt: React.FC = () => {
  const {f, B, end} = useBeats(ID), cage = B[2].from + Math.round((B[2].to - B[2].from) * 0.44), K = skin as unknown as Track, ks = f - B[3].from, mesh = at(K, 'mesh', ks), carbon = at(K, 'carbon', ks), paint = at(K, 'paint', ks), k30 = word(B[1], '30,000'), out = word(B[1], 'ויוצאים', -3), hit = B[5].from + 10, far = word(B[6], '20');
  return (
    <AbsoluteFill style={{background: '#04081A'}}>
      <Shot src="p3-hook" from={0} to={B[0].to} kick={[1]} />
      <Shot src="p3-path" from={B[1].from} to={B[1].to} whip="right" />
      <Shot src="p3-inside" from={B[2].from} to={cage} kick={[word(B[2], 'בום')]} />
      <Shot src="p3-cage" from={cage} to={B[2].to} />
      <Shot src="p3-skin" from={B[3].from} to={B[3].to} whip="down" />
      <Shot src="p3-once" from={B[4].from} to={B[4].to} whip="left" />
      <Shot src="p3-trigger" from={B[5].from} to={B[5].to} />
      <Shot src="p3-away" from={B[6].from} to={end} whip="right" />
      <Flash at={0} o={0.55} d={5} c="#DDE8FF" /><Flash at={word(B[2], 'בום')} o={0.9} d={7} c="#DDE8FF" />
      <Vignette a={0.32} bottom={0.55} /><Scrim o={0.4} />
      <Figure a={k30 - 4} z={B[1].to} y={210} to={30000} from={12000} unit="אמפר" c={BLUE} hit={k30 + 12} dur={14} />
      {f >= out && f < B[1].to && <div style={{position: 'absolute', top: 500, left: 0, right: 0, textAlign: 'center', opacity: life(f, out, B[1].to)}}><Chip size={46}>אף <Num size={52} c={BLUE}>→</Num> זנב</Chip></div>}
      {f >= cage && f < B[2].to && <div style={{position: 'absolute', top: 260, left: 0, right: 0, textAlign: 'center', opacity: life(f, cage + 4, B[2].to)}}><Chip size={50}>הזרם נשאר <span style={{color: BLUE}}>בחוץ</span></Chip></div>}
      <Pin a={B[3].from + 12} z={B[3].to} x={paint.x - 330} y={paint.y + 18} dx={-60} dy={-140} size={42}>צבע</Pin>
      <Pin a={word(B[3], 'רשת', -4)} z={B[3].to} x={mesh.x - 330} y={mesh.y + 20} dx={-190} dy={-120} c={C.amber} size={52} solid>רשת מתכת</Pin>
      <Pin a={B[3].from + 20} z={B[3].to} x={carbon.x - 560} y={carbon.y + 40} dx={-110} dy={105} size={42}>סיבי פחמן</Pin>
      <Figure a={B[4].from + 3} z={B[4].to} y={220} name="לכל מטוס נוסעים" to={1} from={0} unit="ברק בשנה" c={C.amber} dur={6} hit={word(B[4], 'פעם')} />
      {f >= hit && f < B[5].to && <div style={{position: 'absolute', top: 210, left: 0, right: 0, textAlign: 'center', opacity: life(f, hit, B[5].to)}}><div dir="rtl" style={{display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 26}}><Num size={230} c={BLUE}>90%</Num></div><div style={{marginTop: 18}}><Chip size={46}>המטוס עצמו הצית אותם</Chip></div></div>}
      <Figure a={far - 4} z={end + 9} y={210} to={20} unit="מייל" c={C.amber} hit={far + 3} dur={9} name="מסופה חזקה" />
      <Illustration />
      <Captions id={ID} s={{...cap, hot: '#FFD84A', max: 16}} />
      <Voice id={ID} />
      <Music s="mx_storm" id={ID} v={0.62} duck={0.55} mute={[[word(B[2], 'בום') - 5, word(B[2], 'בום') + 12]]} />
      <Sfx at={0} s="thunder" v={0.85} /><Sfx at={0} s="explode" v={0.4} rate={1.2} /><Sfx at={0} s="bed_rain" v={0.16} len={B[3].from} /><Sfx at={0} s="bed_jet" v={0.2} len={B[2].from} />
      <Sfx at={B[1].from - 4} s="whoosh" v={0.5} /><Sfx at={B[1].from + 4} s="pulse_100" v={0.3} len={B[1].to - B[1].from - 4} /><Sfx at={k30 + 12} s="thud" v={0.4} />
      <Sfx at={word(B[2], 'בום')} s="boom" v={0.9} /><Sfx at={word(B[2], 'בום') + 1} s="thunder" v={0.35} rate={0.8} /><Sfx at={cage - 3} s="whoosh_low" v={0.5} /><Sfx at={cage} s="thunder" v={0.4} rate={1.3} />
      <Sfx at={B[3].from - 4} s="whoosh_down" v={0.5} />{[8, 13, 18, 23].map((k) => <Sfx key={k} at={B[3].from + k} s="tick" v={0.35} />)}<Sfx at={word(B[3], 'רשת', -4)} s="chime" v={0.35} />
      <Sfx at={B[4].from - 4} s="whoosh" v={0.5} /><Sfx at={word(B[4], 'פעם')} s="stamp" v={0.45} /><Sfx at={B[4].from + 8} s="thunder" v={0.3} rate={1.2} />
      <Sfx at={B[5].from - 14} s="rise" v={0.35} rate={1.6} /><Sfx at={hit} s="thunder" v={0.75} rate={1.1} /><Sfx at={hit} s="drop" v={0.4} />
      <Sfx at={B[6].from - 4} s="whoosh" v={0.5} /><Sfx at={B[6].from} s="bed_prop" v={0.4} len={end - B[6].from} /><Sfx at={far + 3} s="right" v={0.45} /><Sfx at={B[6].from + 20} s="thunder" v={0.18} rate={0.7} />
    </AbsoluteFill>
  );
};
