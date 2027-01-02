"""2.7.4 payload = published 2.7.3 payload + the tested correction (6 files per game, 1,500 WAVs) + refreshed sources."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,shutil,subprocess,sys,wave,zipfile
import bsdiff4
W=Path.cwd();R=W/'outputs/empire-earth-gold-customizations'
sys.path[:0]=[str(R/'setup'),str(R/'installer')]
from engine import original,digest
P=W/'work/setup-build-2.7.3/payload';stage=W/'work/setup-build-2.7.4';B=stage/'payload'
if B.exists():shutil.rmtree(B)
shutil.copytree(P,B)
raw=(P/'manifest.json').read_bytes();m=json.loads(raw);assert m['version']=='2.7.3' and m==json.loads((R/'setup/compatibility/2.7.3.json').read_bytes() if (R/'setup/compatibility/2.7.3.json').exists() else (R/'setup/manifest.json').read_bytes())
for p in (B/'compatibility/2.7.3.json',R/'setup/compatibility/2.7.3.json'):p.write_bytes(raw)
install=Path('C:/Games/GOG/Empire Earth Gold');games={k:install/g['folder'] for k,g in m['games'].items()}
S=W/'work/hero-correction-fixture'
def job(a):
    k,item,rel=a;name=rel.rsplit('/',1)[-1];src=W/'work/release-baseline'/k/name
    vanilla=original(item,games[k]/rel,games[k],games,src.read_bytes() if item['source']=='file' else None)
    assert digest(bsdiff4.patch(vanilla,(P/item['patch']).read_bytes()))==item['target_sha256'],rel
    new=(S/m['games'][k]['folder']/rel).read_bytes()
    assert digest(new)==digest((games[k]/rel).read_bytes()),('differs from the installed, tested file',rel)
    patch=bsdiff4.diff(vanilla,new);assert bsdiff4.patch(vanilla,patch)==new
    (B/item['patch']).write_bytes(patch);item.update(target_sha256=digest(new),target_size=len(new),patch_sha256=digest(patch));return k+' '+rel
todo=[]
for k,g in m['games'].items():
    base=json.loads((S/f'baseline-{k}.json').read_text());idx={i['target']:i for i in g['patches']};todo+=[(k,idx[r],r) for r in base]
assert len(todo)==12
with ThreadPoolExecutor(6) as pool:print(*pool.map(job,todo),sep='\n',flush=True)
V=W/'work/hero-voice-corrected';audio={r['file']:r for r in m['audio']};changed=0
for line in json.loads((V/'manifest.json').read_text()):
    row=audio[line['file']];data=(V/line['file']).read_bytes();assert digest(data)==line['sha256'] and row['games']==line['games']
    with wave.open(str(V/line['file'])) as a:ch,w,rate,frames,_,_=a.getparams()
    assert (ch,w,rate)==(1,1,22050);changed+=row['sha256']!=line['sha256']
    (B/'audio/generated'/line['file']).write_bytes(data);row.update(bytes=len(data),sha256=line['sha256'],frames=frames,duration_seconds=frames/rate)
print('voices changed',changed)
rt={r['target']:r for r in m['runtime']};t='ageofai/source/customizations-installer-source.zip';row=rt[t];f=B/row['file']
dirs=['setup','installer','tools','tests','docs','catalogs','archive/development/hero-expansion']
track=set(subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=R).decode().split('\0'))
with zipfile.ZipFile(P/row['file']) as old:
    names=set(old.namelist())|{n for n in track if n and any(n.startswith(d+'/') for d in dirs)}|{'audio/hero-voice-briefs.txt'}
    names-={'setup/manifest.json'}
    with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for n in sorted(names):
            if n=='audio/hero-voice-manifest.json':z.write(V/'manifest.json',n)
            elif (R/n).is_file():z.write(R/n,n)
            elif n in old.namelist():z.writestr(n,old.read(n))
        z.write(Path(__file__),'tools/build_release_274.py')
prior=row['sha256'];data=f.read_bytes();row.update(sha256=digest(data),bytes=len(data));row['accepted_existing_sha256']=sorted({*row.get('accepted_existing_sha256',[]),prior,row['sha256']})
m['version']='2.7.4'
text=(json.dumps(m,indent=2)+'\n').encode();(B/'manifest.json').write_bytes(text);(R/'setup/manifest.json').write_bytes(text)
name='EmpireEarthNewHorizons-Setup-2.7.4'
with (stage/'pyinstaller.log').open('w') as log:
    subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--paths',str(R/'installer'),'--paths',str(R/'setup'),'--onefile','--windowed','--noupx','--name',name,'--add-data',f'{B};payload','--distpath',str(W/'outputs/windows-setup'),'--workpath',str(stage/'pyi'),'--specpath',str(stage),str(R/'setup/launcher.py')],check=True,stdout=log,stderr=log)
exe=W/f'outputs/windows-setup/{name}.exe';h=hashlib.sha256(exe.read_bytes()).hexdigest()
count=sum(len(g['patches']) for g in m['games'].values())
(R/'reports/windows-setup-build.json').write_text(json.dumps(dict(version='2.7.4',file=exe.name,bytes=exe.stat().st_size,sha256=h,patches=count,voices=len(m['audio']),voices_per_game={k:sum(k in r.get('games',['ee','aoc']) for r in m['audio']) for k in ('ee','aoc')},circular_icon_files=len([r for r in m['runtime'] if '/eegc/' in r['target']]),runtime_files=len(m['runtime']),offline=True,python_required_on_target=False,corresponding_source_embedded=True,unsigned=True,supports_manual_updates=True,state_format=2,network_update_checks=False),indent=2)+'\n')
print(exe.stat().st_size,h)
