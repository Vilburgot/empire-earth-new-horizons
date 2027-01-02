"""Build New Horizons 2.7.6 from the official 2.7.5 payload and validated staging inputs.

Run from the project workspace with the setup Python environment. The only game
inputs are the supported vanilla archives and the verified original Language.dlls.
"""
import json
import os
import shutil
import subprocess
import sys
import wave
from collections import Counter
from pathlib import Path

from build_release_275 import digest, refresh, update_zip

WORKSPACE = Path.cwd()
REPO = WORKSPACE / 'outputs/empire-earth-gold-customizations'
WORK = WORKSPACE / 'work'
STAGE = WORK / 'setup-build-2.7.6'
PRIOR = WORK / 'setup-build-2.7.5/payload'
PAYLOAD = STAGE / 'payload'
VANILLA = Path('C:/Games/GOG/Empire Earth Gold')
PATCHED = ('Language.dll', *(f'Data/db/{name}.dat' for name in
           ('dbobjects', 'dbtechtree', 'dbbuttons', 'dbeffects', 'dbevents')))
ART = 'assets/ui/citizen-initiative/idle-rally-art.png'
sys.path[:0] = [str(REPO / 'installer'), str(REPO / 'setup')]

import bsdiff4
from engine import apply, digest as sha, original, resource
from rally_icon import LIGHT, make_texture


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def university(manifest, games):
    public = STAGE / 'public-275'
    output = STAGE / 'university'
    baselines = {}
    for edition, info in manifest['games'].items():
        for row in info['patches']:
            rel = row['target']
            if rel not in PATCHED:
                continue
            baseline = (WORK / 'release-baseline' / edition / rel).read_bytes() if row['source'] == 'file' else None
            vanilla = original(row, games[edition] / rel, games[edition], games, baseline)
            previous = (PRIOR / row['patch']).read_bytes()
            assert sha(previous) == row['patch_sha256'], rel
            restored = apply(vanilla, previous, row['target_size'])
            assert sha(restored) == row['target_sha256'] and b'nh_gta_local_palette' not in restored, rel
            path = public / info['folder'] / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(restored)
            baselines[edition, rel] = vanilla
    assert len(baselines) == 12
    subprocess.run([sys.executable, str(Path(__file__).with_name('stage_nh_university.py')), str(public), str(output)],
                   env=os.environ | {'PYTHONPATH': str(WORK)}, check=True)
    parity = {}
    for edition, info in manifest['games'].items():
        plan = output / f'plan-{edition}.json'
        reference = WORK / 'university-stage' / plan.name
        assert json.loads(plan.read_bytes())['techs'] == json.loads(reference.read_bytes())['techs'], edition
        parity[edition] = {}
        for row in info['patches']:
            rel = row['target']
            if rel not in PATCHED:
                continue
            path = output / info['folder'] / rel
            data = path.read_bytes()
            assert b'nh_gta_local_palette' not in data
            parity[edition][rel] = data == (WORK / 'university-stage' / info['folder'] / rel).read_bytes()
            vanilla = baselines[edition, rel]
            patch = bsdiff4.diff(vanilla, data)
            assert apply(vanilla, patch, len(data)) == data, rel
            (PAYLOAD / row['patch']).write_bytes(patch)
            row.update(target_sha256=sha(data), target_size=len(data), patch_sha256=sha(patch))
    dump(STAGE / 'university-native-parity.json', parity)
    print('University database parity:', parity, flush=True)


def voices(manifest):
    source = WORK / 'hero-voice-piper-cast'
    catalog = source / 'manifest.json'
    rows = {row['file']: row for row in json.loads(catalog.read_bytes()) if row['voice'].startswith('Piper')}
    cast = Counter(row['voice'] for row in rows.values())
    assert len(rows) == 520 and len(cast) == 52 and set(cast.values()) == {10}
    applied = set()
    for item in manifest['audio']:
        name = item['file']
        if name not in rows:
            continue
        row = rows[name]
        path = source / name
        assert row['games'] == item['games'] and digest(path) == row['sha256'] != item['sha256']
        with wave.open(str(path)) as clip:
            assert (clip.getnchannels(), clip.getsampwidth(), clip.getframerate()) == (1, 1, 22050)
            frames = clip.getnframes()
        shutil.copyfile(path, PAYLOAD / 'audio/generated' / name)
        item.update(sha256=row['sha256'], bytes=path.stat().st_size, frames=frames, duration_seconds=frames / 22050)
        applied.add(name)
    assert applied == rows.keys()
    shutil.copyfile(catalog, REPO / 'audio/hero-voice-manifest.json')


def flag(entries, games):
    atlas = resource(games['ee'] / 'Data/data.ssa', r'textures\mgbevels.sst')
    art = (REPO / ART).read_bytes()
    file = 'art/idle-rally-art.png'
    (PAYLOAD / file).parent.mkdir(exist_ok=True)
    (PAYLOAD / file).write_bytes(art)
    for state in LIGHT:
        name = f'idle-rally-{state}.sst'
        row = entries[f'Data/Textures/eegc/{name}']
        texture = make_texture(art, atlas, state)
        assert texture == (WORK / 'idle-rally-art-corrected' / name).read_bytes(), state
        old_asset = (PAYLOAD / row['file']).resolve()
        old_asset.relative_to(PAYLOAD.resolve())
        old_asset.unlink()
        row.update(file=file, sha256=sha(texture), bytes=len(texture), art_sha256=sha(art), rally_state=state,
                   rally_atlas=dict(source='archive', resource=r'textures\mgbevels.sst', source_sha256=sha(atlas)))
        row['accepted_existing_sha256'] = sorted({*row['accepted_existing_sha256'], row['sha256']})


def main():
    shutil.copytree(PRIOR, PAYLOAD, dirs_exist_ok=True)
    prior = (PRIOR / 'manifest.json').read_bytes()
    manifest = json.loads(prior)
    assert manifest['version'] == '2.7.5'
    for root in (PAYLOAD, REPO / 'setup'):
        (root / 'compatibility/2.7.5.json').write_bytes(prior)
    games = {key: VANILLA / value['folder'] for key, value in manifest['games'].items()}
    entries = {row['target']: row for row in manifest['runtime']}
    university(manifest, games)
    voices(manifest)
    flag(entries, games)
    for name in ('Pillow-LICENSE.txt', 'README.md', 'README.en.md'):
        src = REPO / 'setup/licenses' / name
        relative = f'ageofai/licenses/{name}'
        existing = entries.get(relative)
        target = PAYLOAD / 'runtime' / relative
        shutil.copyfile(src, target)
        if existing:
            refresh(PAYLOAD, existing)
        else:
            file_hash = digest(target)
            manifest['runtime'].append(dict(target=relative, file='runtime/' + relative, sha256=file_hash,
                                            bytes=target.stat().st_size, accepted_existing_sha256=[file_hash]))
    item = entries['ageofai/source/customizations-installer-source.zip']
    relative = item['file']
    paths = [
        'installer/rally_icon.py', 'setup/engine.py', 'setup/version.py', 'setup/compatibility/2.7.5.json',
        'tools/build_idle_rally_icon.py', 'tools/render_hero_piper.py', 'tests/test_windows_setup_integration.py',
        'setup/licenses/Pillow-LICENSE.txt', 'setup/licenses/README.md', 'setup/licenses/README.en.md',
        'audio/hero-voice-manifest.json', 'catalogs/university-research.tsv', ART,
        'docs/languages.json', 'docs/README.md', 'docs/README.pt-BR.md',
        'README.md', 'README.pt-BR.md', 'INSTALL.md', 'INSTALL.pt-BR.md', 'CHANGELOG.md', 'CHANGELOG.pt-BR.md',
    ]
    for language in ('docs', 'docs/en'):
        paths.extend(f'{language}/{file}' for file in ('23-guia-de-funcoes-e-jogabilidade.md',
                     '31-citizen-orders-and-naval-exploration.md', '32-pesquisas-da-universidade.md'))
    paths.extend(f'reports/release-2.7.6-notes{suffix}.md' for suffix in ('', '.pt-BR'))
    for script in (Path(__file__), Path(__file__).with_name('stage_nh_university.py')):
        paths.append(script.resolve().relative_to(REPO.resolve()).as_posix())
    update_zip(PRIOR / relative, PAYLOAD / relative, {name: REPO / name for name in paths})
    refresh(PAYLOAD, item)
    manifest['version'] = '2.7.6'
    dump(PAYLOAD / 'manifest.json', manifest)
    dump(REPO / 'setup/manifest.json', manifest)
    name = 'EmpireEarthNewHorizons-Setup-2.7.6'
    dist = WORKSPACE / 'outputs/windows-setup'
    with (STAGE / 'pyinstaller.log').open('w') as log:
        subprocess.run(
            [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--paths', str(REPO / 'installer'),
             '--paths', str(REPO / 'setup'), '--onefile', '--windowed', '--noupx', '--name', name,
             '--add-data', f'{PAYLOAD};payload', '--distpath', str(dist), '--workpath', str(STAGE / 'pyi'),
             '--specpath', str(STAGE), str(REPO / 'setup/launcher.py')], stdout=log, stderr=log, check=True,
        )
    installer = dist / f'{name}.exe'
    receipt_path = REPO / 'reports/windows-setup-build.json'
    receipt = json.loads(receipt_path.read_bytes())
    receipt.update(version='2.7.6', file=installer.name, bytes=installer.stat().st_size,
                   sha256=digest(installer), revoiced_hero_lines=520, revoiced_heroines=52,
                   runtime_files=len(manifest['runtime']), university_technologies={'ee': 120, 'aoc': 130}, locally_rendered_rally_states=3)
    assert receipt['ageofai_sha256'] == entries['ageofai.dll']['sha256']
    dump(receipt_path, receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
