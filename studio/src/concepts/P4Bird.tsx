import React from 'react';
import {AbsoluteFill} from 'remotion';
import climb from '../data/track/p4-climb.json';
import cut from '../data/track/p4-cutaway.json';
import nyc from '../data/track/p4-hudson.json';
import {p} from '../lib/anim';
import {Illustration} from '../lib/callout';
import {at, C, cap, Chip, F, Figure, life, Num, Pin, Scrim, Track} from '../lib/hud';
import {word} from '../lib/timeline';
import {Captions, Music, Sfx, Shot, useBeats, Vignette, Voice} from '../lib/ui';
/** What a jet engine does with a bird, and what a pilot does about a flock. Facts: docs/research.md, p4. */
const ID = 'p4-bird';
export const P4Bird: React.FC = () => {
  const {f, B, end} = useBeats(ID), H = at(nyc as unknown as Track, 'hit', f - B[4].from), D = at(nyc as unknown as Track, 'dart', f - B[4].from), X = at(cut as unknown as Track, 'core', f - B[1].from), Y = at(cut as unknown as Track, 'duct', f - B[1].from), J = at(climb as unknown as Track, 'c172', f - B[6].from);
  const fire = B[3].from + Math.round((B[3].to - B[3].from) * 0.56), hitF = B[4].from + Math.round((B[4].to - B[4].from) * 0.36), half = word(B[5], 'חצי'), river = word(B[4], 'בנהר', -4), core = word(B[1], 'לליבה', -6);
  return (
    <AbsoluteFill style={{background: '#04101E'}}>
      <Shot src="p4-hook" from={0} to={B[0].to} />
      <Shot src="p4-cutaway" from={B[1].from} to={B[1].to} whip="left" />
      <Shot src="p4-fine" from={B[2].from} to={B[2].to} whip="right" />
      <Shot src="p4-test" from={B[3].from} to={B[3].to} kick={[fire]} />
      <Shot src="p4-hudson" from={B[4].from} to={B[4].to} whip="down" />
      <Shot src="p4-flock" from={B[5].from} to={B[5].to} whip="up" />
      <Shot src="p4-climb" from={B[6].from} to={end} whip="left" />
      <Vignette a={0.3} bottom={0.55} /><Scrim o={0.4} />
      <Pin a={word(B[1], 'המניפה', -4)} z={word(B[1], 'החוצה', -4)} x={at(cut as unknown as Track, 'fan', f - B[1].from).x} y={at(cut as unknown as Track, 'fan', f - B[1].from).y - 130} dx={40} dy={-230} c={C.cyan} size={52} solid>המניפה</Pin>
      <Pin a={word(B[1], 'החוצה', -4)} z={core} x={Math.max(150, Y.x)} y={Y.y - 185} dx={60} dy={-210} c={C.cyan} size={52} solid>החוצה, מסביב</Pin>
      <Pin a={core} z={B[1].to} x={Math.max(150, X.x)} y={X.y} dx={90} dy={-330} c={C.amber} size={52} solid>הליבה</Pin>
      {f >= B[2].from && f < B[2].to && <div style={{position: 'absolute', top: 230, left: 0, right: 0, textAlign: 'center', opacity: life(f, word(B[2], 'המנוע', -4), B[2].to)}}><Chip size={56} c={C.green} solid>ממשיך לעבוד</Chip></div>}
      {f >= B[3].from && f < B[3].to && <div style={{position: 'absolute', top: 230, left: 0, right: 0, textAlign: 'center', opacity: life(f, B[3].from + 4, B[3].to)}}><Chip size={50}>מבחן תקינה · כוח מלא</Chip></div>}
      {f >= B[4].from && f < B[4].to && <div style={{position: 'absolute', top: 205, left: 0, right: 0, textAlign: 'center', opacity: life(f, B[4].from + 3, B[4].to)}}><Num size={150}>15.1.2009</Num><div style={{marginTop: 18}}><Chip size={44}>US Airways 1549 · ניו יורק</Chip></div></div>}
      {f < river && <Pin a={hitF - 2} z={Math.min(river, hitF + 44)} x={H.x} y={H.y} dx={Math.min(-60, 850 - H.x)} dy={190} c={C.red} size={48} solid>שני המנועים</Pin>}
      <Pin a={river} z={B[4].to} x={D.x} y={D.y} dx={70} dy={200} c={C.cyan} size={50} solid>נהר ההדסון</Pin>
      <Figure a={half - 5} z={B[5].to} y={210} to={500} from={120} unit="מיליון ציפורים" c={C.amber} size={210} hit={half + 14} sub={f >= word(B[5], 'פעמיים', -3) ? <Chip size={46}>פעמיים בשנה</Chip> : null} />
      <Pin a={word(B[6], 'מטפסים', -3)} z={end + 9} x={J.x + 130} y={J.y - 40} dx={120} dy={-190} c={C.green} size={56} solid>מטפסים ↑</Pin>
      <Illustration />
      <Captions id={ID} s={cap} />
      <Voice id={ID} />
      <Music s="mx_chase" id={ID} v={0.42} duck={0.5} mute={[[B[0].to - 10, B[1].from + 3], [hitF - 2, hitF + 16]]} />
      <Sfx at={0} s="bed_jet" v={0.45} len={B[0].to} /><Sfx at={0} s="gust" v={0.5} /><Sfx at={B[0].to - 30} s="rise" v={0.35} rate={1.5} /><Sfx at={B[1].from - 2} s="thud" v={0.6} />
      <Sfx at={B[1].from - 3} s="whoosh" v={0.5} /><Sfx at={B[1].from} s="spool_down" v={0.14} rate={1.4} /><Sfx at={word(B[1], 'החוצה', -4)} s="whoosh_low" v={0.45} /><Sfx at={core} s="chime" v={0.3} />
      <Sfx at={B[2].from - 4} s="whoosh" v={0.5} /><Sfx at={B[2].from} s="bed_jet" v={0.45} len={B[2].to - B[2].from} /><Sfx at={word(B[2], 'המנוע', -4)} s="right" v={0.35} />
      <Sfx at={B[3].from - 2} s="clank" v={0.45} /><Sfx at={B[3].from} s="bed_jet" v={0.4} rate={0.8} len={B[3].to - B[3].from} /><Sfx at={fire} s="explode" v={0.6} rate={1.6} /><Sfx at={fire} s="hiss" v={0.35} />
      <Sfx at={B[4].from - 4} s="whoosh_down" v={0.5} /><Sfx at={hitF} s="thud" v={0.7} /><Sfx at={hitF + 4} s="spool_down" v={0.4} /><Sfx at={river} s="pop" v={0.5} /><Sfx at={B[4].from} s="bed_wind" v={0.2} len={B[4].to - B[4].from} />
      <Sfx at={B[5].from - 4} s="whoosh" v={0.5} /><Sfx at={B[5].from} s="gust" v={0.4} /><Sfx at={half + 14} s="thud" v={0.45} /><Sfx at={B[6].from - 4} s="whoosh" v={0.5} /><Sfx at={B[6].from} s="bed_prop" v={0.4} len={end - B[6].from} /><Sfx at={word(B[6], 'מטפסים', -3)} s="rise" v={0.25} rate={1.7} /><Sfx at={word(B[6], 'הכי')} s="right" v={0.4} />
    </AbsoluteFill>
  );
};
