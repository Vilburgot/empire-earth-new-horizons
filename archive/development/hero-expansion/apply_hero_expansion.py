"""Apply only after isolated native suites pass. Back up every replaced file first."""
from pathlib import Path
import json,hashlib,datetime,shutil,os,subprocess,sys,tempfile
W=Path.cwd();R=W/'outputs/empire-earth-gold-customizations';G=Path('C:/Games/GOG/Empire Earth Gold');D=W/'work/hero-expansion';S=W/'work/ageofai-update-afa962e8';F=Path(json.loads((W/'work/initiative-fixture.json').read_text())['root']);sha=lambda b:hashlib.sha256(b).hexdigest()
evidence={}
for key,n in [('ee',140),('aoc',150)]:
 for name in ['native','reload','behaviors','old-save']:
  p=D/f'{name}-{key}.json';item=json.loads(p.read_text());assert item['passed'],p;evidence[p.name]=item
 assert len(evidence[f'native-{key}.json']['cases'])==n
 assert evidence[f'reload-{key}.json']['all_types']==n and evidence[f'reload-{key}.json']['all_models_after_reload']
 helps=json.loads((D/f'ui-helps-{key}.json').read_text());plan=json.loads((D/key/'plan.json').read_text())
 assert all(any(row['name'] in h['help'] for h in helps) for row in plan['units'] if row['epoch']==0)
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process EE-AOC,'Empire Earth' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
mp=R/'reports/installation-manifest.json';before=mp.read_bytes();manifest=json.loads(before)
for row in manifest['files']:assert sha((G/row['path']).read_bytes())==row['sha256'],row['path']
plan={}
for key,folder in [('ee','Empire Earth'),('aoc','Empire Earth - The Art of Conquest')]:
 for p in (D/key).rglob('*'):
  if p.is_file() and p.name!='plan.json':
   rel=p.relative_to(D/key);assert p.read_bytes()==(F/folder/rel).read_bytes(),rel;plan[folder+'/'+rel.as_posix()]=p.read_bytes()
 dll=(S/'dll/ageofai-heroes-release.dll').read_bytes();assert dll==(F/folder/'ageofai.dll').read_bytes();plan[folder+'/ageofai.dll']=dll
backup=G/('backup-new-horizons-heroes-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));backup.mkdir();(backup/'installation-manifest-before.json').write_bytes(before);records=[]
for rel,data in sorted(plan.items()):
 p=G/rel;old=p.read_bytes() if p.exists() else None
 if old is not None:
  target=backup/'files'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(old)
 records.append(dict(path=rel,before_sha256=sha(old) if old is not None else None,after_sha256=sha(data),new_file=old is None))
(backup/'plan.json').write_text(json.dumps(records,indent=2)+'\n');done=[]
try:
 for rec in records:
  p=G/rec['path'];assert (sha(p.read_bytes()) if p.exists() else None)==rec['before_sha256'];p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.nh-hero-tmp');tmp.write_bytes(plan[rec['path']]);os.replace(tmp,p);done.append(rec)
 paths={r['path'] for r in manifest['files']}|set(plan);manifest['files']=[dict(path=rel,bytes=(G/rel).stat().st_size,sha256=sha((G/rel).read_bytes())) for rel in sorted(paths)];manifest['hero_expansion']=dict(ee=140,aoc=150,native_aoc_type_capacity=896,source='afa962e8 with local hero integration');mp.write_text(json.dumps(manifest,indent=2)+'\n')
except BaseException:
 for rec in reversed(done):
  p=G/rec['path']
  if rec['new_file']:p.unlink()
  else:shutil.copy2(backup/'files'/rec['path'],p)
 mp.write_bytes(before);raise
restore=R/'archive/restoration/restore_before_new_horizons.py';args=[sys.executable,str(restore),'--game-root',str(G),'--backup',backup.name,'--repository-root',str(R)];dry=json.loads(subprocess.check_output(args,text=True));assert dry['passed']
with tempfile.TemporaryDirectory(prefix='nh-hero-restore-') as td:
 fg=Path(td)/'game';fr=Path(td)/'repo';(fr/'reports').mkdir(parents=True);shutil.copy2(mp,fr/'reports/installation-manifest.json');shutil.copytree(backup,fg/backup.name)
 for rec in records:
  p=fg/rec['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(G/rec['path'],p)
 args=[sys.executable,str(restore),'--game-root',str(fg),'--backup',backup.name,'--repository-root',str(fr),'--apply'];restored=json.loads(subprocess.check_output(args,text=True));assert restored['passed'];assert (fr/'reports/installation-manifest.json').read_bytes()==before;assert json.loads(subprocess.check_output(args,text=True))['files_to_restore']==0
out=R/'reports/hero-expansion';out.mkdir(exist_ok=True)
for p in D.glob('*.json'):shutil.copy2(p,out/p.name)
for key in ['ee','aoc']:shutil.copy2(D/key/'plan.json',out/f'plan-{key}.json')
report=dict(passed=True,date=datetime.date.today().isoformat(),installed_files=len(records),backup=backup.name,dll_sha256=sha(dll),isolated_restore_passed=True,idempotent_restore_passed=True,real_restore_dry_run=True,public_release=False,evidence=list(evidence))
(out/'completion.json').write_text(json.dumps(report,indent=2)+'\n');(W/'outputs/Restore-before-heroes.ps1').write_text(f"param([switch]$Apply)\n$heroArgs=@('{restore.as_posix()}','--game-root','{G.as_posix()}','--backup','{backup.name}','--repository-root','{R.as_posix()}')\nif($Apply){{$heroArgs+='--apply'}}\n& '{sys.executable}' @heroArgs\n")
print(json.dumps(report,indent=2))
