from pathlib import Path
import json,sys,re,time,hashlib
W=Path.cwd();exec(compile((W/'work/test_heroes_native.py').read_text().split('def test(')[0],__file__,'exec'))
base='--aoc' not in sys.argv;key='ee' if base else 'aoc';plan=json.loads((D/key/'plan.json').read_text());s=scope['Session'](base)
try:
 h=s.units()[0]
 for j,r in enumerate(plan['units']):s.send(f"spawn 1 {r['id']} {h['x']-12+j%15*2} {h['y']-10+j//15*2} 1")
 s.send('resume');s.wait(lambda:{r['id'] for r in plan['units']}<={u['type'] for u in scope['rows'](s.send('newh list 1'))},40);s.send('pause')
 name='NHHeroesFinal_'+key+'_'+str(time.time_ns());file=s.game/'Data/Saved Games'/(name+'.ees');s.send('save '+name);s.wait(lambda:file.exists() and file.stat().st_size>1024,25);time.sleep(2)
 # The save command is asynchronous. Wait for the complete file before recording its digest.
 previous=None
 for _ in range(20):
  digest=hashlib.sha256(file.read_bytes()).hexdigest()
  if digest==previous:break
  previous=digest;time.sleep(.5)
 else:raise AssertionError('save did not settle')
finally:s.close()
before=hashlib.sha256(file.read_bytes()).hexdigest();s=scope['Session'](base,name+'.ees')
try:
 live=scope['rows'](s.send('newh list 1'));assert {r['id'] for r in plan['units']}<={u['type'] for u in live}
 for r in plan['units']:
  u=next(v for v in live if v['type']==r['id']);info=s.send(f"newh info {u['unit']}");assert 'model=1' in info,(r,info)
 after=hashlib.sha256(file.read_bytes()).hexdigest();assert before==after
 result=dict(passed=True,game=key,all_types=len(plan['units']),save=name,sha256=before,original_save_unchanged=True,all_models_after_reload=True,dll_sha256=hashlib.sha256((s.game/'ageofai.dll').read_bytes()).hexdigest());(D/f'reload-{key}.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
finally:s.close()
