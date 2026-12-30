import React from 'react';
import {AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Beat, beats, length, Word} from './timeline';
import {mix, p, rand} from './anim';

/** Narration for the whole episode. */
export const Voice: React.FC<{id: string}> = ({id}) => <>{beats(id).map((b) => <Sequence key={b.i} from={b.at} name={`קריינות ${b.i + 1}`}><Audio src={staticFile(`vo/${id}/${b.i}.mp3`)} /></Sequence>)}</>;
/** One sound effect. It steps back while someone is speaking, so a hit never eats a word. */
export const Sfx: React.FC<{at: number; s: string; v?: number; rate?: number; len?: number}> = ({at, s, v = 0.5, rate = 1, len}) => {
  const B = beats(useVideoConfig().id), from = Math.max(0, Math.round(at)), talk = (f: number) => B.some((b) => f >= b.at - 1 && f < b.at + b.voice - 2);
  return <Sequence from={from} durationInFrames={len} name={s}><Audio src={staticFile(`sfx/${s}.wav`)} volume={(f) => v * (talk(f + from) ? 0.6 : 1)} playbackRate={rate} /></Sequence>;
};
/** Music: drops under the voice, lifts in the gaps, and can stop dead for a beat (mute ranges). */
export const Music: React.FC<{s: string; id: string; v?: number; duck?: number; from?: number; to?: number; mute?: [number, number][]; fade?: number}> = ({s, id, v = 0.4, duck = 0.5, from = 0, to, mute = [], fade = 3}) => {
  const end = to ?? length(id), d = Math.max(2, end - from), B = beats(id);
  const vol = (f0: number) => {
    const f = f0 + from; let g = 1;
    for (const b of B) g = Math.min(g, interpolate(f, [b.at - 3, b.at + 1, b.at + b.voice - 2, b.at + b.voice + 4], [1, duck, duck, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
    for (const [a, z] of mute) g *= 1 - interpolate(f, [a - 2, a, z, z + 2], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return v * g * interpolate(f0, [0, fade, Math.max(fade + 1, d - 14), d], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  };
  return <Sequence from={from} durationInFrames={d} name={s}><Audio loop src={staticFile(`sfx/${s}.wav`)} volume={vol} /></Sequence>;
};
/** A rendered 3D shot, cut in at `from`. `zoom` adds a slow push, `kick` a hit of camera shake at given frames. */
export const Shot: React.FC<{src: string; from: number; to: number; start?: number; rate?: number; zoom?: [number, number]; origin?: string; kick?: number[]; filter?: string; whip?: 'up' | 'down' | 'left' | 'right'; children?: React.ReactNode}> = ({src, from, to, start = 0, rate = 1, zoom = [1, 1], origin = '50% 50%', kick = [], filter, whip, children}) => (
  <Sequence from={Math.round(from)} durationInFrames={Math.max(1, Math.round(to) - Math.round(from))} name={src}><ShotInner {...{src, from, to, start, rate, zoom, origin, kick, filter, whip}}>{children}</ShotInner></Sequence>
);
const ShotInner: React.FC<{src: string; from: number; to: number; start: number; rate: number; zoom: [number, number]; origin: string; kick: number[]; filter?: string; whip?: string; children?: React.ReactNode}> = ({src, from, to, start, rate, zoom, origin, kick, filter, whip, children}) => {
  const f = useCurrentFrame(), g = f + from; let k = 0; for (const a of kick) if (g >= a) k = Math.max(k, Math.exp(-(g - a) / 3.2));
  const z = mix(zoom[0], zoom[1], f / Math.max(1, to - from)) + k * 0.05, punch = whip ? 1.02 : 1 + 0.045 * Math.exp(-f / 2.2);
  const w = whip ? 1 - p(f, -1, 7) : 0, V = whip === 'up' || whip === 'down', sg = whip === 'up' || whip === 'left' ? -1 : 1, bl = w * 90;
  return <AbsoluteFill style={{overflow: 'hidden', background: '#000', ...(w > 0.01 ? {transform: V ? `translateY(${sg * w * 520}px) scale(1,${1 + w * 0.6})` : `translateX(${sg * w * 420}px) scale(${1 + w * 0.9},1)`, filter: 'url(#whip)'} : {})}}>{w > 0.01 && <svg width={0} height={0} style={{position: 'absolute'}}><filter id="whip" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={V ? `0 ${bl}` : `${bl} 0`} edgeMode="duplicate" /></filter></svg>}
    <AbsoluteFill style={{transform: `translate(${(rand(g) - 0.5) * 46 * k}px,${(rand(g + 9) - 0.5) * 46 * k}px) scale(${z * punch})`, transformOrigin: origin, filter}}>
      <OffthreadVideo muted src={staticFile(`3d/${src}.mp4`)} trimBefore={Math.round(start * 24)} playbackRate={rate} style={{width: 1080, height: 1920, objectFit: 'cover'}} />{children}
    </AbsoluteFill></AbsoluteFill>;
};
/** Groups of one to three words, big, on the beat of the voice. The spoken word lights up. */
export type CapStyle = {font: string; size: number; color?: string; hot: string; active?: string; weight?: number; top?: number; stroke?: number; strokeColor?: string; box?: string; upper?: boolean; max?: number; lineHeight?: number; glow?: string};
const groups = (ws: Word[], max: number) => {
  const out: Word[][] = [[]];
  ws.forEach((w) => { const g = out.at(-1)!, n = g.reduce((a, x) => a + x.t.length + 1, 0); if (g.length && (g.length >= 3 || n + w.t.length > max || /[.?!:,]$/.test(g.at(-1)!.t))) out.push([w]); else g.push(w); });
  return out;
};
export const Captions: React.FC<{id: string; s: CapStyle; hide?: [number, number][]}> = ({id, s, hide = []}) => {
  const f = useCurrentFrame(), b = beats(id).find((x) => f >= x.from && f < x.to); if (!b || hide.some(([a, z]) => f >= a && f < z)) return null;
  const G = groups(b.words, s.max ?? 15), n = G.reduce((k, g, i) => (f >= Math.round(g[0].at) - 1 ? i : k), 0), g = G[n], t0 = n === 0 ? b.from : Math.round(g[0].at) - 1, end = n === G.length - 1 ? Math.min(b.to, b.at + b.voice + (b.hold ? 4 : 20)) : 1e9;
  if (f >= end) return null;
  const cur = g.reduce((k, w, i) => (f >= Math.round(w.at) - 1 ? i : k), 0), pop = mix(0.82, 1, p(f, t0 - 1, t0 + 4)), len = g.reduce((a, x) => a + x.t.length + 1, 0), size = Math.min(s.size, (s.size * 13.5) / Math.max(10, len) * (s.font.includes('Karantina') ? 1.6 : 1));
  return (
    <div dir="rtl" style={{position: 'absolute', left: 40, right: 40, top: s.top ?? 1290, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: s.font, fontWeight: s.weight ?? 900, fontSize: size, lineHeight: s.lineHeight ?? 1.15, transform: `scale(${pop})`}}>
      <span style={s.box ? {background: s.box, padding: '0.04em 0.3em 0.1em', borderRadius: 18} : undefined}>
        {g.map((w, i) => { const on = i === cur, c = w.hot ? s.hot : on ? s.active ?? '#fff' : s.color ?? '#fff', q = on ? 1 + 0.07 * Math.exp(-Math.max(0, f - w.at) / 3) : 1;
          return <React.Fragment key={i}>{i > 0 && ' '}<span style={{display: 'inline-block', color: c, transform: `scale(${q})`, WebkitTextStroke: s.stroke ? `${s.stroke}px ${s.strokeColor ?? '#000'}` : undefined, paintOrder: 'stroke fill', textShadow: s.glow ?? '0 6px 26px rgba(0,0,0,.55)', opacity: f >= w.at - 2 || i <= cur ? 1 : 0.42}}>{w.t.replace(/[.,:]+$/, '')}</span></React.Fragment>; })}
      </span>
    </div>
  );
};
export const Vignette: React.FC<{a?: number; bottom?: number}> = ({a = 0.55, bottom = 0.5}) => <AbsoluteFill style={{background: `radial-gradient(120% 78% at 50% 44%, transparent 46%, rgba(0,0,0,${a}) 100%), linear-gradient(transparent 58%, rgba(0,0,0,${bottom}) 80%)`}} />;
export const Grain: React.FC<{o?: number}> = ({o = 0.1}) => { const f = useCurrentFrame(), k = Math.floor(f / 2); return <AbsoluteFill style={{opacity: o, mixBlendMode: 'overlay', backgroundImage: `url(${staticFile('img/grain.png')})`, backgroundPosition: `${(rand(k) * 512) | 0}px ${(rand(k + 7) * 512) | 0}px`}} />; };
export const Flash: React.FC<{at: number; c?: string; d?: number; o?: number}> = ({at, c = '#fff', d = 6, o = 0.85}) => { const f = useCurrentFrame(); return f < at || f > at + d ? null : <AbsoluteFill style={{background: c, opacity: o * (1 - (f - at) / d) ** 2}} />; };
export const useBeats = (id: string) => ({f: useCurrentFrame(), B: beats(id), end: length(id)});
export type {Beat};
