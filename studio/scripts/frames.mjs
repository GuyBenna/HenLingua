// Contact sheet for quick visual checks: node scripts/frames.mjs <concept-id> [count | f1,f2,f3] [out.jpg]
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition, openBrowser} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, existsSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {browserPath} from './browser.mjs';

const [id, spec = '12', out = `out/${id}-frames.jpg`] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const browserExecutable = browserPath(), chromiumOptions = {gl: 'swangle'};
const comp = await selectComposition({serveUrl, id, browserExecutable, chromiumOptions});
const n = comp.durationInFrames;
const frames = spec.includes(',') ? spec.split(',').map(Number) : Array.from({length: +spec}, (_, i) => Math.floor(((i + 0.5) * n) / +spec));
const dir = mkdtempSync(path.join(tmpdir(), 'frames-')), browser = await openBrowser('chrome', {browserExecutable, chromiumOptions});
const queue = frames.map((frame, i) => ({frame, i}));
await Promise.all([0, 1, 2].map(async () => {
  for (let q; (q = queue.shift()); ) await renderStill({composition: comp, serveUrl, output: `${dir}/${String(q.i).padStart(3, '0')}.jpeg`, frame: Math.min(q.frame, n - 1), scale: frames.length <= 4 ? 0.6 : 0.36, imageFormat: 'jpeg', puppeteerInstance: browser, browserExecutable, chromiumOptions});
}));
await browser.close({silent: true});
const cols = Math.min(6, frames.length), rows = Math.ceil(frames.length / cols);
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', `${dir}/%03d.jpeg`, '-vf', `tile=${cols}x${rows}:padding=6`, '-frames:v', '1', out]);
console.log(out, 'frames', frames.join(','), 'of', n);
