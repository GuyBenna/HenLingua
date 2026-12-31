"""Records narration in the channel's voice with VoxCPM2 (Apache-2.0). The voice was designed from a text description, it is nobody's real voice.
pip install voxcpm soundfile      then: python scripts/narrate.py <out folder> [id or id.line ...]     TAKES=2
Writes <out>/t<take>/<id>/<line>.wav. About 4 s of work per second of speech on 4 CPU cores with nothing else running.
Listen, keep the best take of each line as <folder>/<id>/<line>.wav, then: shape_voice.py (PITCH=0 TEMPO=1.03) and npm run voice."""
import sys, os, json, torch, soundfile as sf
torch.jit.script = getattr(torch.jit, 'script', lambda f, *a, **k: f)   # removed in newer torch, voxcpm still asks for it
from voxcpm import VoxCPM
HERE = os.path.dirname(os.path.abspath(__file__)); OUT, only = sys.argv[1], sys.argv[2:]; REF = f'{HERE}/../voice/narrator.wav'; TXT = open(f'{HERE}/../voice/narrator.txt').read().strip()
SAY = {'בלקבירד': 'בלק־בירד', 'ההדסון': 'האדסון'}   # spellings that are pronounced better
m = VoxCPM.from_pretrained(os.environ.get('MODEL', 'openbmb/VoxCPM2'), load_denoiser=False, optimize=False)
for k in range(int(os.environ.get('TAKES', 2))):
    for e in json.load(open(f'{HERE}/../src/data/episodes.json')):
        for i, l in enumerate(e['lines']):
            to = f"{OUT}/t{k}/{e['id']}/{i}.wav"; t = l['say']
            if os.path.exists(to) or (only and e['id'] not in only and f"{e['id']}.{i}" not in only): continue
            for a, b in SAY.items(): t = t.replace(a, b)
            os.makedirs(os.path.dirname(to), exist_ok=True); torch.manual_seed(1000 * k + i)
            w = m.generate(text=t, prompt_wav_path=REF, prompt_text=TXT, reference_wav_path=REF, cfg_value=2.0, inference_timesteps=16, max_len=int(6.25 * (len(t.split()) * .62 + 3)))
            sf.write(to, w, m.tts_model.sample_rate); print(e['id'], i, 'take', k, round(len(w) / m.tts_model.sample_rate, 2), 's', flush=True)
