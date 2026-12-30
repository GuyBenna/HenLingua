import {Easing, interpolate} from 'remotion';
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
/** 0→1 between two frames, clamped. */
export const p = (f: number, a: number, b: number, e: (n: number) => number = ease) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const keys = (f: number, ks: [number, number][], e: (n: number) => number = inOut) => {
  if (f <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (f <= ks[i][0]) return mix(ks[i - 1][1], ks[i][1], p(f, ks[i - 1][0], ks[i][0], e));
  return ks.at(-1)![1];
};
export const rand = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
