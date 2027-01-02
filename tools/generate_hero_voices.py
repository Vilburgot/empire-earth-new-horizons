"""Render original English hero lines to the game's mono 22,050 Hz PCM format."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
SELECTION = [
    'I remember {place}. Where do you need me?',
    'If it means protecting {stake}, I am ready.',
    'I learned to listen near {place}. What do you hear?',
    'I have not forgotten {stake}. Give me the word.',
    'I would rather be near {place}, but I am here.',
]
ORDERS = [
    'Then I will {tactic}.',
    'Keep a path clear for {stake}. I will go first.',
    'I will go. I know the way around {place}.',
    'Give me a moment to {tactic}. Then follow.',
    'As long as {stake} can count on me, I will see this through.',
]
FEMALE_VOICE = 'Microsoft Zira Desktop'


def build_plan():
    heroes = json.loads((ROOT / 'assets/heroes/catalog.json').read_text(encoding='utf-8'))['units']
    briefs = [line.split('|') for line in (ROOT / 'audio/hero-voice-briefs.txt').read_text(encoding='utf-8').splitlines()
              if line and not line.startswith('#')]
    assert [b[0] for b in briefs] == [h['name'] for h in heroes]
    for hero, (name, place, stake, tactic) in zip(heroes, briefs):
        idx = hero['index']
        accent = ['en-us', 'en-gb', 'en-us', 'en-gb-scotland'][idx % 4]
        female = 'female' in hero['features']
        voice = FEMALE_VOICE if female else accent + '+m' + str(1 + idx % 4)
        for n, template in enumerate(SELECTION + ORDERS):
            yield dict(hero=name, index=idx, event='selection' if n < 5 else 'order',
                       file=f'hero-{idx:03d}-{n + 1:02d}.wav', language='en',
                       text=template.format(place=place, stake=stake, tactic=tactic),
                       voice=voice, voice_gender='female' if female else 'male',
                       pitch=42 + idx * 7 % 22, speed=150 + idx * 3 % 31,
                       games=['ee', 'aoc'] if idx < 140 else ['aoc'])


def write_pcm(row, raw, output):
    with wave.open(str(raw)) as src:
        assert (src.getnchannels(), src.getsampwidth(), src.getframerate()) == (1, 2, 22050)
        pcm = src.readframes(src.getnframes())
    clip = output / row['file']
    with wave.open(str(clip), 'wb') as dest:
        dest.setparams((1, 1, 22050, 0, 'NONE', 'not compressed'))
        dest.writeframes(bytes(n ^ 128 for n in pcm[1::2]))
    return dict(row, sha256=hashlib.sha256(clip.read_bytes()).hexdigest(), duration_ms=len(pcm) * 1000 // 44100)


def render(row, executable, output):
    with tempfile.TemporaryDirectory(prefix='nh-hero-speech-') as tmp:
        raw = Path(tmp) / 'speech.wav'
        subprocess.run([str(executable), '--path=' + str(executable.parent), '-v', row['voice'], '-p', str(row['pitch']), '-s', str(row['speed']),
                        '-w', str(raw), row['text']], check=True, cwd=executable.parent,
                       capture_output=True)
        return write_pcm(row, raw, output)


def render_female(rows, output):
    script = Path(__file__).with_name('render_hero_sapi.ps1')
    with tempfile.TemporaryDirectory(prefix='nh-hero-sapi-') as folder:
        raw = Path(folder)
        plan = raw / 'voices.json'
        plan.write_text(json.dumps(rows), encoding='ascii')
        subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(script), str(plan),
                        str(raw), FEMALE_VOICE], check=True)
        return [write_pcm(row, raw / row['file'], output) for row in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--espeak', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    plan = list(build_plan())
    assert len(plan) == len({row['text'] for row in plan}) == 1500
    female = [row for row in plan if row['voice_gender'] == 'female']
    male = [row for row in plan if row['voice_gender'] == 'male']
    with ThreadPoolExecutor(max_workers=5) as pool:
        female_job = pool.submit(render_female, female, output)
        rows = list(pool.map(lambda row: render(row, args.espeak.resolve(), output), male))
        rows.extend(female_job.result())
    rows.sort(key=lambda row: row['file'])
    (output / 'manifest.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    print('Generated', len(rows), 'clips')


if __name__ == '__main__':
    main()
