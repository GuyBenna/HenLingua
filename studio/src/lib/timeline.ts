import episodes from '../data/episodes.json';
import durations from '../data/durations.json';
import timings from '../data/words.json';

export const FPS = 24;
const LEAD = 2, GAP = 3, TAIL = 26; // frames before the first line, between lines, after the last. No intro: the hook is the first frame.
type Line = {say: string; cap: string; hold?: number};
export type Word = {t: string; hot: boolean; at: number; end: number}; // frames, absolute
export type Beat = Line & {i: number; from: number; to: number; at: number; voice: number; words: Word[]};
export const episode = (id: string) => (episodes as {id: string; title: string; lines: Line[]}[]).find((e) => e.id === id)!;
/** "text *key words*" -> words; a star toggles emphasis, punctuation stays on its word. */
export const captionWords = (cap: string) => {
  let on = false;
  return cap.split(/\s+/).map((tok) => { let hot = on, t = ''; for (const ch of tok) if (ch === '*') { on = !on; if (on) hot = true; } else t += ch; return {t, hot}; });
};
const cache: Record<string, Beat[]> = {};
/** The measured narration sets every cut: swap the voice and the film re-times itself. */
export const beats = (id: string): Beat[] => cache[id] ??= (() => {
  const d = (durations as Record<string, number[]>)[id], w = (timings as unknown as Record<string, [number, number][][]>)[id]; let f = 0;
  return episode(id).lines.map((l, i, all) => {
    const at = i === 0 ? LEAD : f, voice = Math.ceil(d[i] * FPS), to = at + voice + Math.round((l.hold ?? 0) * FPS) + (i === all.length - 1 ? TAIL : GAP);
    const last = w[i].at(-1)![1], q = (last > d[i] || last < d[i] * 0.7 ? d[i] / last : 1) * FPS; // timings from another recording: stretch them to fit
    const b = {...l, i, from: f, to, at, voice, words: captionWords(l.cap).map((x, k) => ({...x, at: at + w[i][k][0] * q, end: at + w[i][k][1] * q}))};
    f = to; return b;
  });
})();
export const length = (id: string) => beats(id).at(-1)!.to;
/** Frame at which a caption word is spoken: word(B[2], 'טון') */
export const word = (b: Beat, s: string, shift = 0) => Math.round((b.words.find((w) => w.t.includes(s)) ?? b.words[0]).at) + shift;
