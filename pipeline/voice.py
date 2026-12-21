"""Usage: python3 voice.py <scripts_module.py> <out_dir>
scripts module defines S = {name: dict(voice=..., lines=[(key, text, speed), ...])}
Writes <out_dir>/<name>/l<i>.wav and meta.json. Kokoro voices: af_heart, af_bella, af_nicole, am_michael, am_adam, am_puck, bm_george, bm_lewis, bf_emma."""
import json, subprocess, os, sys, importlib.util
import soundfile as sf
from kokoro_onnx import Kokoro
K = os.environ.get('KOKORO', '/home/claude/kokoro')
k = Kokoro(f"{K}/kokoro-v1.0.int8.onnx", f"{K}/voices-v1.0.bin")
spec = importlib.util.spec_from_file_location('scr', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
out = sys.argv[2]
for name, sp in m.S.items():
    d = f'{out}/{name}'; os.makedirs(d, exist_ok=True); meta = []
    for i, (key, txt, spd) in enumerate(sp['lines']):
        a, sr = k.create(txt, voice=sp['voice'], speed=spd, lang='en-gb' if sp['voice'][0] == 'b' else 'en-us')
        sf.write(f'{d}/raw.wav', a, sr)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/raw.wav', '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2,loudnorm=I=-15:TP=-1.5,aresample=44100', '-ac', '1', f'{d}/l{i}.wav'], check=True)
        du = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{d}/l{i}.wav']))
        meta.append((key, txt, du))
    json.dump(meta, open(f'{d}/meta.json', 'w')); print(name, round(sum(x[2] for x in meta), 1))
