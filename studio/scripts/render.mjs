// Render to out/<id>.mp4 plus a poster frame: node scripts/render.mjs [concept-id ...]     TO=220 renders only the first 220 frames, to out/<id>-preview.mp4
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import {spawnSync, execFileSync} from 'node:child_process';
import {mkdirSync, readFileSync, rmSync, statSync} from 'node:fs';
import path from 'node:path';
import {browserPath} from './browser.mjs';
const ids = process.argv.slice(2).length ? process.argv.slice(2) : JSON.parse(readFileSync('src/data/episodes.json', 'utf8')).map((e) => e.id);
const o = {serveUrl: await bundle({entryPoint: path.resolve('src/index.ts')}), browserExecutable: browserPath(), chromiumOptions: {gl: 'swangle'}};
mkdirSync('out', {recursive: true});
const POSTER = {'n1-ghost': 90, 'n2-door': 60, 'n3-blade': 190, 'n4-roof': 74, 'n5-glide': 40, 'n6-clouds': 24, 'p3-bolt': 2, 'p4-bird': 64};
for (const id of ids) {
  const t = Date.now(), composition = await selectComposition({...o, id}), outputLocation = `out/${id}.raw.mp4`, to = +(process.env.TO ?? 0), final = `out/${id}${to ? '-preview' : ''}.mp4`;
  await renderMedia({...o, composition, codec: 'h264', frameRange: to ? [0, to - 1] : null, crf: 22, pixelFormat: 'yuv420p', imageFormat: 'jpeg', jpegQuality: 92, audioBitrate: '192k', outputLocation, concurrency: +(process.env.CONCURRENCY ?? 0) || null});
  // Master: every video at -14 LUFS with peaks under -1 dB, so none is quieter than its neighbours in a feed.
  const lufs = +spawnSync('ffmpeg', ['-i', outputLocation, '-vn', '-af', 'ebur128', '-f', 'null', '-'], {encoding: 'utf8'}).stderr.split('Integrated loudness')[1].match(/I:\s+(-?[\d.]+)/)[1];
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', outputLocation, '-c:v', 'copy', '-af', `volume=${(-14 - lufs).toFixed(2)}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=0,aresample=48000`, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final]); rmSync(outputLocation);
  await renderStill({...o, composition, output: `out/${id}.jpg`, frame: POSTER[id] ?? 20, imageFormat: 'jpeg', scale: 0.5});
  console.log(id, (composition.durationInFrames / composition.fps).toFixed(1) + 's', (statSync(final).size / 1e6).toFixed(1) + 'MB', 'in', Math.round((Date.now() - t) / 1000) + 's');
}
