import React from 'react';
import {Audio, Sequence, staticFile, useCurrentFrame, interpolate} from 'remotion';
import {Beat, beats, length, voiceStart} from './timeline';
import {p} from './anim';

/** Narration for the whole episode. */
export const Voice: React.FC<{id: string}> = ({id}) => (
  <>{beats(id).map((b) => (
    <Sequence key={b.i} from={voiceStart(b)} name={`קריינות ${b.i + 1}`}><Audio src={staticFile(`vo/${id}/${b.i}.mp3`)} volume={1} /></Sequence>
  ))}</>
);
export const Sfx: React.FC<{at: number; s: string; v?: number; rate?: number}> = ({at, s, v = 0.5, rate = 1}) => (
  <Sequence from={Math.max(0, Math.round(at))} name={s}><Audio src={staticFile(`sfx/${s}.wav`)} volume={v} playbackRate={rate} /></Sequence>
);
/** Looping bed that ducks nothing: beds are mixed low enough to sit under the voice. */
export const Bed: React.FC<{s: string; id: string; v?: number; from?: number; to?: number; fade?: number}> = ({s, id, v = 0.12, from = 0, to, fade = 10}) => {
  const end = to ?? length(id), d = Math.max(1, end - from);
  return (
    <Sequence from={from} durationInFrames={d} name={s}>
      <Audio loop src={staticFile(`sfx/${s}.wav`)} volume={(f) => v * interpolate(f, [0, fade, Math.max(fade + 1, d - fade), Math.max(fade + 2, d)], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />
    </Sequence>
  );
};

/** Splits "text *key words*" into words. Punctuation that touches a key word stays glued to it, so it never wraps alone. */
export const words = (cap: string) => {
  const out: {t: string; hot: boolean}[][] = [[]];
  cap.split('*').forEach((seg, i) => seg.split(/(\s+)/).forEach((t) => {
    if (!t) return;
    if (/^\s+$/.test(t)) { if (out.at(-1)!.length) out.push([]); return; }
    out.at(-1)!.push({t, hot: i % 2 === 1});
  }));
  return out.filter((w) => w.length);
};
/** Captions that appear word by word with the voice. Style comes from each concept. */
export const Captions: React.FC<{id: string; style: React.CSSProperties; hot: React.CSSProperties; box?: React.CSSProperties; dim?: number; rise?: number}> = ({id, style, hot, box, dim = 0, rise = 14}) => {
  const f = useCurrentFrame(), b = beats(id).find((x) => f >= x.from && f < x.to);
  if (!b) return null;
  const ws = words(b.cap), n = ws.length, start = voiceStart(b);
  return (
    <div dir="rtl" style={{position: 'absolute', left: 90, right: 90, textAlign: 'center', textWrap: 'balance' as never, ...style}}>
      <span style={{...box, opacity: p(f, b.from, b.from + 4) * (1 - p(f, b.to - 4, b.to))}}>
        {ws.map((w, k) => {
          const t = p(f, start - 2 + (k / n) * b.voice * 0.86, start + 5 + (k / n) * b.voice * 0.86);
          return <React.Fragment key={k}>{k > 0 && ' '}<span style={{display: 'inline-block', whiteSpace: 'nowrap', opacity: dim + (1 - dim) * t, transform: `translateY(${(1 - t) * rise}px)`}}>
            {w.map((x, i) => <span key={i} style={x.hot ? hot : undefined}>{x.t}</span>)}
          </span></React.Fragment>;
        })}
      </span>
    </div>
  );
};
export const useBeat = (id: string) => { const f = useCurrentFrame(), bs = beats(id); return {f, bs, b: bs.find((x) => f >= x.from && f < x.to) ?? (bs.at(-1) as Beat)}; };
