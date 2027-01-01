from pathlib import Path
import os,sys,json,re,subprocess,time,shutil,struct,hashlib
W=Path.cwd();R=W/'outputs/empire-earth-gold-customizations';S=W/'work/ageofai-update-afa962e8';F=Path(json.loads((W/'work/initiative-fixture.json').read_text())['root']);D=W/'work/hero-expansion'
sys.path.insert(0,str(S/'scripts/test'));import eectl
text=(R/'archive/scripts/validate_circle_ui.py').read_text();scope=dict(globals());exec(text[text.index('def rows('):text.index('reports=[]')],scope)

key='ee' if '--aoc' not in sys.argv else 'aoc';base=key=='ee';plan=json.loads((D/key/'plan.json').read_text());game=F/('Empire Earth' if base else 'Empire Earth - The Art of Conquest')
files=list((game/'Data/Saved Games').glob('NHHeroes*'+key+'*.ees'));file=max(files,key=lambda p:p.stat().st_mtime);before=hashlib.sha256(file.read_bytes()).hexdigest();s=scope['Session'](base,file.name)
try:
 live=scope['rows'](s.send('newh list 1'));assert {r['id'] for r in plan['units']}<={u['type'] for u in live}
 for r in plan['units']:
  u=next(v for v in live if v['type']==r['id']);assert 'model=1' in s.send(f"newh info {u['unit']}")
 assert before==hashlib.sha256(file.read_bytes()).hexdigest()
 report=dict(passed=True,game=key,all_types=len(plan['units']),save=file.name,sha256=before,original_save_unchanged=True,all_models_after_reload=True,dll_sha256=hashlib.sha256((game/'ageofai.dll').read_bytes()).hexdigest())
 (D/f'reload-{key}.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
finally:s.close()
