// Render to out/<id>.mp4 plus a poster frame: node scripts/render.mjs [concept-id ...]
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import {mkdirSync, readFileSync, statSync} from 'node:fs';
import path from 'node:path';
import {browserPath} from './browser.mjs';
const ids = process.argv.slice(2).length ? process.argv.slice(2) : JSON.parse(readFileSync('src/data/episodes.json', 'utf8')).map((e) => e.id);
const o = {serveUrl: await bundle({entryPoint: path.resolve('src/index.ts')}), browserExecutable: browserPath(), chromiumOptions: {gl: 'swangle'}};
mkdirSync('out', {recursive: true});
for (const id of ids) {
  const t = Date.now(), composition = await selectComposition({...o, id}), outputLocation = `out/${id}.mp4`;
  await renderMedia({...o, composition, codec: 'h264', crf: 22, pixelFormat: 'yuv420p', imageFormat: 'jpeg', jpegQuality: 92, audioBitrate: '192k', outputLocation, concurrency: +(process.env.CONCURRENCY ?? 0) || null});
  await renderStill({...o, composition, output: `out/${id}.jpg`, frame: Math.min(composition.durationInFrames - 1, Math.round(composition.durationInFrames * 0.62)), imageFormat: 'jpeg', scale: 0.5});
  console.log(id, (composition.durationInFrames / composition.fps).toFixed(1) + 's', (statSync(outputLocation).size / 1e6).toFixed(1) + 'MB', 'in', Math.round((Date.now() - t) / 1000) + 's');
}
