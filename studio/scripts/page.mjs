// Build the comparison page into out/page: template + docs/research.md + the rendered videos.
import {marked} from 'marked';
import {copyFileSync, existsSync, mkdirSync, readFileSync, statSync, writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const ids = JSON.parse(readFileSync('src/data/episodes.json', 'utf8')).map((e) => e.id), len = {};
mkdirSync('out/page', {recursive: true});
for (const id of ids) {
  const light = `out/page/${id}.mp4`, src = `out/${id}.mp4`;
  copyFileSync(`out/${id}.jpg`, `out/page/${id}.jpg`);
  if (!existsSync(light) || statSync(light).mtimeMs < statSync(src).mtimeMs) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', `out/${id}.mp4`, '-vf', 'scale=720:-2', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-c:a', 'copy', '-movflags', '+faststart', `out/page/${id}.mp4`]);   // light copy for phones, the full file stays in out/
  len[id] = Math.round(+execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', `out/${id}.mp4`], {encoding: 'utf8'}));
}
const md = readFileSync('../docs/research.md', 'utf8').replace(/^# .*$/m, '## המחקר');
const html = marked.parse(md).replace(/<table>(?=\s*<thead>\s*<tr>(\s*<th[^>]*>[^<]*<\/th>){3}\s*<\/tr>)/g, '<table class="t3">');
writeFileSync('out/page/index.html', readFileSync('../docs/compare/template.html', 'utf8').replace('<!--RESEARCH-->', () => html).replace('/*LEN*/{}', JSON.stringify(len)));
console.log('out/page/index.html', len);
