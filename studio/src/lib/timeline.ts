import episodes from '../data/episodes.json';
import durations from '../data/durations.json';

export const FPS = 30;
const LEAD = 8, GAP = 6, TAIL = 34; // frames before the first line, between lines, after the last
type Line = {say: string; cap: string};
export type Beat = Line & {i: number; from: number; to: number; voice: number};
export const episode = (id: string) => (episodes as {id: string; title: string; topic: string; lines: Line[]}[]).find((e) => e.id === id)!;

/** Turns the measured length of each narration file into frame ranges. Swap the voice, and every scene re-times itself. */
export const beats = (id: string): Beat[] => {
  const d = (durations as Record<string, number[]>)[id];
  let f = LEAD;
  return episode(id).lines.map((l, i, all) => {
    const voice = Math.ceil(d[i] * FPS), from = i === 0 ? 0 : f, end = f + voice;
    const b = {...l, i, from, to: end + (i === all.length - 1 ? TAIL : GAP), voice};
    f = b.to;
    return b;
  });
};
export const length = (id: string) => beats(id).at(-1)!.to;
export const voiceStart = (b: Beat) => (b.i === 0 ? LEAD : b.from);
