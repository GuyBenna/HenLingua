// Load narration: node scripts/voice.mjs <folder with <concept-id>/<line>.wav|mp3>
// Levels every line to the same loudness, writes public/vo/<id>/<n>.mp3 and re-measures durations.json (which times every scene).
import {execFileSync, spawnSync} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
const src = process.argv[2], TARGET = -16;
const eps = JSON.parse(readFileSync('src/data/episodes.json', 'utf8')), out = {};
for (const {id, lines} of eps) {
  mkdirSync(`public/vo/${id}`, {recursive: true});
  out[id] = lines.map((_, i) => {
    const to = `public/vo/${id}/${i}.mp3`, from = src && ['wav', 'mp3'].map((x) => `${src}/${id}/${i}.${x}`).find(existsSync);
    if (from) {
      const m = spawnSync('ffmpeg', ['-i', from, '-af', 'apad=pad_dur=3,ebur128', '-f', 'null', '-'], {encoding: 'utf8'}).stderr;
      const lufs = +m.split('Integrated loudness')[1].match(/I:\s+(-?[\d.]+)/)[1];
      execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', from, '-af', `volume=${TARGET - lufs}dB,alimiter=limit=0.89:level=0`, '-ar', '44100', '-ac', '1', '-b:a', '128k', to]);
    } else if (!existsSync(to)) throw new Error(`missing narration ${id}/${i}`);
    return +(+execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', to], {encoding: 'utf8'})).toFixed(3);
  });
  console.log(id, out[id].reduce((a, b) => a + b, 0).toFixed(1), 's of speech');
}
writeFileSync('src/data/durations.json', JSON.stringify(out, null, 1) + '\n');
