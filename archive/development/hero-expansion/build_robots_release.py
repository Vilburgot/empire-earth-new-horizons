"""Freeze the full 2.7.7 preview and keep the public 2.7.6 branch untouched."""
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

W=Path.cwd()
FULL='--armory' in sys.argv
BASE=W/'work/setup-build-2.7.7'
S=(W/'work/setup-build-2.7.7-public') if FULL else BASE
P=S/'payload'
U=W/'work'/('ageofai-robots' if FULL else 'ageofai-nh277')
R=W/'work/new-horizons-277'
D=W/'outputs/windows-setup'
VERSION='2.7.7'
REVISION='0dbb8919dae9dc8f6cbb5180f1f636cb599566da'
NAME='EmpireEarthNewHorizons-Setup-2.7.7'+('' if FULL else '-Preview')


def sha(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source,'sha256').hexdigest()


def archive(path, files, prefix=''):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,source in files:
            z.write(source,prefix+name)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None


def main():
    mpath=P/'manifest.json'
    m=json.loads(mpath.read_bytes())
    assert m['version']==VERSION
    m['upstream_commit']=REVISION
    entries={row['target']:row for row in m['runtime']}

    def add(target, source):
        row=entries.get(target)
        file=row['file'] if row else 'runtime/'+target
        path=P/file
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists() or not source.samefile(path):
            shutil.copyfile(source,path)
        checksum=sha(path)
        known=set(row.get('accepted_existing_sha256',[]))|{row['sha256']} if row else set()
        if row is None:
            row=dict(target=target,file=file)
            entries[target]=row
            m['runtime'].append(row)
        row.update(bytes=path.stat().st_size,sha256=checksum,accepted_existing_sha256=sorted(known|{checksum}))

    for name in ('ageofai.dll','ageofai_config.exe','ageofai_check.exe'):
        add(name,U/'dll'/name)
    for name in ('language.eeai','setup.eeai','texfix.eeai'):
        add('ageofai/'+name,U/'config'/name)
    for p in sorted((U/'config/personalities').rglob('*')):
        if p.is_file():
            add('ageofai/'+p.relative_to(U/'config').as_posix(),p)
    shutil.copyfile(U/'config/ageofai.ini',P/'runtime/default-ageofai.ini')
    add('ageofai/changelog.md',U/'docs/changelog.md')
    m['supported_ageofai_sha256'][entries['ageofai.dll']['sha256']]='New Horizons 2.7.7'
    upstream_files = subprocess.check_output(['git','ls-files','-z'],cwd=U).decode().split('\0')
    upstream_files += ['dll/game/api/newh_ui.c','dll/engine/wolverine.c','dll/game/api/hero_type_operands_ee.h']
    allow={'.c','.h','.cs','.json','.txt','.md','.sh','.py','.eeai','.ini','.rc','.xml','.spec','.expect'}
    source=S/'ageofai-corresponding-source.zip'
    items=sorted({name for name in upstream_files if name and (U/name).is_file() and
                  (Path(name).suffix.lower() in allow or Path(name).name in ('LICENSE','LICENSE-EXCEPTION'))})
    archive(source,[(name,U/name) for name in items], 'ageofai-source/')
    add('ageofai/source/ageofai-corresponding-source.zip',source)

    (R/'setup/version.py').write_text(f"VERSION = '{VERSION}'\n",encoding='utf8')
    shutil.copyfile(P/'compatibility/2.7.6.json',R/'setup/compatibility/2.7.6.json')
    (R/'audio/hero-voice-manifest.json').write_bytes((BASE/'hero-voice-manifest.json').read_bytes())
    scripts=('stage_nh277_core.py','stage_nh277_models.py','generate_nh277_prototypes.py','build_nh277_preview.py')
    if FULL:
        scripts+=('stage_nh277_stock_armory.py','generate_nh277_stock_style.py','benchmark_nh277_native_art.py',
                  'test_nh277_armory_native.py','test_nh277_express.py','make_robots.py','stage_robots_public.py','build_robots_release.py','test_robots.py')
    srcfiles=[]
    for name in scripts:
        path=R/'archive/development/hero-expansion'/name
        shutil.copyfile(W/'work'/name,path)
        srcfiles.append((path.relative_to(R).as_posix(),path))
    for directory in ('setup','installer'):
        for p in (R/directory).rglob('*'):
            if p.is_file() and p.suffix in allow and p.name!='manifest.json':
                srcfiles.append((p.relative_to(R).as_posix(),p))
    for p in (R/'reports').glob('release-2.7.7*md'):
        srcfiles.append((p.relative_to(R).as_posix(),p))
    srcfiles.append(('audio/hero-voice-manifest.json',R/'audio/hero-voice-manifest.json'))
    for p in (S/'model-prototypes').glob('*.png'):
        srcfiles.append(('model-prototypes/'+p.name,p))
    if FULL:
        for name in ('nh277-armor-roster.json','nh277-stock-model-benchmark.json'):
            path=R/'catalogs'/name
            shutil.copyfile(W/'work'/name,path)
            srcfiles.append((path.relative_to(R).as_posix(),path))
        for p in (BASE/'stock-style-art').glob('*.png'):
            srcfiles.append(('stock-style-art/'+p.name,p))
    srcfiles.append(("catalogs/robots-277.json",R/"catalogs/robots-277.json"))
    source=S/'customizations-installer-source.zip'
    archive(source,srcfiles)
    add('ageofai/source/customizations-installer-source.zip',source)
    raw=(json.dumps(m,indent=2)+'\n').encode()
    mpath.write_bytes(raw)
    (R/'setup/manifest.json').write_bytes(raw)
    with (S/'pyinstaller.log').open('w') as log:
        subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--paths',str(R/'installer'),
                        '--paths',str(R/'setup'),'--onefile','--windowed','--noupx','--name',NAME,
                        '--add-data',f'{P};payload','--distpath',str(D),'--workpath',str(S/'pyi'),
                        '--specpath',str(S),str(R/'setup/launcher.py')],stdout=log,stderr=log,check=True)
    exe=D/(NAME+'.exe')
    receipt=dict(version=VERSION,preview=not FULL,installer=exe.name,bytes=exe.stat().st_size,sha256=sha(exe),
                 upstream_commit=REVISION,ageofai_sha256=entries['ageofai.dll']['sha256'])
    (S/'preview-build.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    (D/('SHA256SUMS-2.7.7.txt' if FULL else 'SHA256SUMS-2.7.7-Preview.txt')).write_text(f'{receipt["sha256"]}  {exe.name}\n',encoding='ascii')
    print(json.dumps(receipt),flush=True)


if __name__=='__main__':
    main()
