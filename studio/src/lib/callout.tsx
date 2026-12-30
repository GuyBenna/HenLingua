import React from 'react';
import {staticFile, Img, useCurrentFrame} from 'remotion';
import {F} from './fonts';
import {p} from './anim';
/** Leader line that draws itself from a point to a label. */
export const Callout: React.FC<{at: number; out: number; from: [number, number]; to: [number, number]; text: string; c?: string; side?: 'l' | 'r'; size?: number; font?: string}> = ({at, out, from, to, text, c = '#fff', side = 'r', size = 50, font = F.plex}) => {
  const f = useCurrentFrame(); if (f < at || f > out) return null; const q = p(f, at, at + 9), t = p(f, at + 6, at + 13), L = Math.hypot(to[0] - from[0], to[1] - from[1]) + 60, w = side === 'r' ? 60 : -60, o = 1 - p(f, out - 4, out);
  return <><svg width={1080} height={1920} style={{position: 'absolute', opacity: o}}><circle cx={from[0]} cy={from[1]} r={9 + 14 * (1 - q)} fill="none" stroke={c} strokeWidth={5} /><circle cx={from[0]} cy={from[1]} r={6} fill={c} /><path d={`M${from} L${to} h${w}`} fill="none" stroke={c} strokeWidth={5} strokeDasharray={L} strokeDashoffset={L * (1 - q)} /></svg>
    <div dir="rtl" style={{position: 'absolute', top: to[1] - size * 0.72, ...(side === 'r' ? {left: to[0] + 76} : {right: 1080 - to[0] + 76}), fontFamily: font, fontWeight: 700, fontSize: size, lineHeight: 1.1, color: '#fff', whiteSpace: 'nowrap', opacity: t * o, transform: `translateX(${(1 - t) * (side === 'r' ? -20 : 20)}px)`, textShadow: '0 3px 16px rgba(0,0,0,.8)'}}>{text}</div></>;
};
export const Label: React.FC<{at: number; out: number; y: number; children: React.ReactNode; c?: string; bg?: string; size?: number; font?: string; x?: number; border?: string}> = ({at, out, y, children, c = '#fff', bg = 'rgba(8,12,20,.72)', size = 54, font = F.heebo, x = 540, border}) => {
  const f = useCurrentFrame(); if (f < at || f >= out) return null; const q = p(f, at, at + 7);
  return <div dir="rtl" style={{position: 'absolute', top: y, left: x, transform: `translate(-50%,${(1 - q) * -26}px)`, opacity: q, background: bg, color: c, fontFamily: font, fontWeight: 800, fontSize: size, lineHeight: 1.1, padding: '.28em .6em .34em', borderRadius: 999, whiteSpace: 'nowrap', border}}>{children}</div>;
};
/** Rendered scenes are marked as illustration, never passed off as footage. */
export const Illustration: React.FC<{y?: number}> = ({y = 150}) => <div dir="rtl" style={{position: 'absolute', top: y - 8, right: 46, fontFamily: F.assistant, fontWeight: 600, fontSize: 30, lineHeight: 1, padding: '7px 14px 10px', borderRadius: 20, background: 'rgba(6,10,18,.38)', color: 'rgba(255,255,255,.85)'}}>המחשה</div>;
export const Pic: React.FC<{s: string; style?: React.CSSProperties}> = ({s, style}) => <Img src={staticFile(`img/${s}`)} style={{position: 'absolute', ...style}} />;
