from pathlib import Path
import json,hashlib,shutil,subprocess,sys,tempfile,os
W=Path.cwd();R=W/'outputs/empire-earth-gold-customizations';G=Path('C:/Games/GOG/Empire Earth Gold');D=W/'work/hero-expansion';sha=lambda b:hashlib.sha256(b).hexdigest()
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process EE-AOC,'Empire Earth' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
completion=R/'reports/hero-expansion/completion.json';report=json.loads(completion.read_text());backup=G/report['backup'];planfile=backup/'plan.json';records=json.loads(planfile.read_text());manifestfile=R/'reports/installation-manifest.json';manifest=json.loads(manifestfile.read_text());changed={}
for key,folder in [('ee','Empire Earth'),('aoc','Empire Earth - The Art of Conquest')]:
 for r in json.loads((D/key/'plan.json').read_text())['units']:
  rel=folder+'/Data/Textures/but_'+r['model']+'.sst';rec=next(v for v in records if v['path']==rel);assert sha((G/rel).read_bytes())==rec['after_sha256'];data=(R/'assets/heroes/generated'/('but_'+r['model']+'.sst')).read_bytes();changed[rel]=data
# Keep the convenience DLL at the collection root consistent with both game folders.
root_data=(W/'work/ageofai-update-afa962e8/dll/ageofai-heroes-release.dll').read_bytes()
if not any(v['path']=='ageofai.dll' for v in records):
 old=(G/'ageofai.dll').read_bytes();assert sha(old)==next(v['sha256'] for v in manifest['files'] if v['path']=='ageofai.dll');(backup/'files/ageofai.dll').write_bytes(old);records.append(dict(path='ageofai.dll',before_sha256=sha(old),after_sha256=sha(root_data),new_file=False))
changed['ageofai.dll']=root_data
(backup/'portrait-update-before.json').write_text(json.dumps(records,indent=2)+'\n')
for rel,data in changed.items():
 target=G/rel;temp=target.with_name(target.name+'.portrait-tmp');temp.write_bytes(data);os.replace(temp,target)
for rec in records:
 if rec['path'] in changed:rec['after_sha256']=sha(changed[rec['path']])
for row in manifest['files']:
 if row['path'] in changed:row.update(bytes=len(changed[row['path']]),sha256=sha(changed[row['path']]))
planfile.write_text(json.dumps(records,indent=2)+'\n');manifest['mod_version']='0.4-dev';manifestfile.write_text(json.dumps(manifest,indent=2)+'\n')
restore=R/'archive/restoration/restore_before_new_horizons.py';args=[sys.executable,str(restore),'--game-root',str(G),'--backup',backup.name,'--repository-root',str(R)];assert json.loads(subprocess.check_output(args,text=True))['passed']
with tempfile.TemporaryDirectory(prefix='nh-portraits-restore-') as td:
 fg=Path(td)/'game';fr=Path(td)/'repo';(fr/'reports').mkdir(parents=True);shutil.copy2(manifestfile,fr/'reports/installation-manifest.json');shutil.copytree(backup,fg/backup.name)
 for rec in records:
  p=fg/rec['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(G/rec['path'],p)
 args=[sys.executable,str(restore),'--game-root',str(fg),'--backup',backup.name,'--repository-root',str(fr),'--apply'];assert json.loads(subprocess.check_output(args,text=True))['passed'];assert (fr/'reports/installation-manifest.json').read_bytes()==(backup/'installation-manifest-before.json').read_bytes();assert json.loads(subprocess.check_output(args,text=True))['files_to_restore']==0
report['portrait_icons']=True;report['installed_files']=len(records);report['root_dll_synchronized']=True;report['portrait_files_installed']=sum('but_nh_hero_' in rel for rel in changed);report['final_portrait_restore_test']=True;completion.write_text(json.dumps(report,indent=2)+'\n')
print('PASS portrait installation and complete rollback:',len(changed),'icons')
