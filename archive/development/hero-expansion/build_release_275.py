"""Build the cumulative 2.7.5 setup from 2.7.4 and the recompiled DLL."""
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

workspace = Path.cwd()
repo = workspace / 'outputs/empire-earth-gold-customizations'
previous = workspace / 'work/setup-build-2.7.4/payload'
stage = workspace / 'work/setup-build-2.7.5'
bundle = stage / 'payload'
source = workspace / 'work/ageofai-citizen-heroes-next'
runtime_paths = (
    'dll/engine/display.c', 'dll/engine/godmode.c', 'dll/engine/gold_initiative_ui.c',
    'dll/engine/select.c', 'dll/test/control.c',
)


def digest(path):
    return hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()


def refresh(bundle, entry):
    file = bundle / entry['file']
    before = entry['sha256']
    after = digest(file)
    entry.update(bytes=file.stat().st_size, sha256=after)
    entry['accepted_existing_sha256'] = sorted({*entry.get('accepted_existing_sha256', []), before, after})
    return after


def update_zip(original, updated, replacements):
    with zipfile.ZipFile(original) as old, zipfile.ZipFile(updated, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as new:
        for filename in old.namelist():
            if filename not in replacements:
                new.writestr(filename, old.read(filename))
        for filename, path in replacements.items():
            new.write(path, filename)
    with zipfile.ZipFile(updated) as new:
        assert new.testzip() is None


def main():
    shutil.copytree(previous, bundle, dirs_exist_ok=True)
    prior = (previous / 'manifest.json').read_bytes()
    manifest = json.loads(prior)
    assert manifest['version'] == '2.7.4'
    for root in (bundle, repo / 'setup'):
        (root / 'compatibility/2.7.4.json').write_bytes(prior)
    entries = {row['target']: row for row in manifest['runtime']}
    dll = entries['ageofai.dll']
    shutil.copyfile(source / 'dll/ageofai.dll', bundle / dll['file'])
    runtime_digest = refresh(bundle, dll)
    assert runtime_digest != json.loads(prior)['runtime'][manifest['runtime'].index(dll)]['sha256']
    manifest['supported_ageofai_sha256'][runtime_digest] = 'New Horizons 2.7.5'

    relative = entries['ageofai/source/ageofai-corresponding-source.zip']['file']
    updates = {'ageofai-source/' + name: source / name for name in runtime_paths}
    update_zip(previous / relative, bundle / relative, updates)
    refresh(bundle, entries['ageofai/source/ageofai-corresponding-source.zip'])

    relative = entries['ageofai/source/customizations-installer-source.zip']['file']
    updates = {name: repo / name for name in (
        'setup/version.py', 'docs/languages.json', 'docs/31-citizen-orders-and-naval-exploration.md',
        'docs/en/31-citizen-orders-and-naval-exploration.md',
        'archive/development/hero-expansion/build_release_275.py',
    )}
    update_zip(previous / relative, bundle / relative, updates)
    refresh(bundle, entries['ageofai/source/customizations-installer-source.zip'])

    manifest['version'] = '2.7.5'
    raw = (json.dumps(manifest, indent=2) + '\n').encode()
    (bundle / 'manifest.json').write_bytes(raw)
    (repo / 'setup/manifest.json').write_bytes(raw)
    name = 'EmpireEarthNewHorizons-Setup-2.7.5'
    dist = workspace / 'outputs/windows-setup'
    with (stage / 'pyinstaller.log').open('w') as log:
        subprocess.run(
            [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--paths', str(repo / 'installer'),
             '--paths', str(repo / 'setup'), '--onefile', '--windowed', '--noupx', '--name', name,
             '--add-data', f'{bundle};payload', '--distpath', str(dist), '--workpath', str(stage / 'pyi'),
             '--specpath', str(stage), str(repo / 'setup/launcher.py')], stdout=log, stderr=log, check=True,
        )
    installer = dist / f'{name}.exe'
    receipt_path = repo / 'reports/windows-setup-build.json'
    receipt = json.loads(receipt_path.read_bytes())
    receipt.update(version='2.7.5', file=installer.name, bytes=installer.stat().st_size,
                   sha256=digest(installer), ageofai_sha256=runtime_digest)
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
