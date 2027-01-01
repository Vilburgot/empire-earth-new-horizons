from pathlib import Path
import json,sys,re,time,hashlib
W=Path.cwd();exec(compile((W/'work/test_heroes_native.py').read_text().split('def test(')[0],__file__,'exec'))
base='--aoc' not in sys.argv;key='ee' if base else 'aoc';name='NHPreAfa962e8_'+key+'.ees';game=F/('Empire Earth' if base else 'Empire Earth - The Art of Conquest');files=[game/'Data/Saved Games'/name,game/'Data/Saved Games'/(name+'.ageofai')];before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.exists()};s=scope['Session'](base,name)
try:
 plan=json.loads((D/key/'plan.json').read_text());row=next(r for r in plan['units'] if r['id']>=(760 if base else 871));h=s.units()[0];old=scope['rows'](s.send('newh list 1'));s.send(f"spawn 1 {row['id']} {h['x']+5} {h['y']} 1");s.send('resume');s.wait(lambda:any(u['type']==row['id'] for u in scope['rows'](s.send('newh list 1'))),20);s.send('pause');u=next(u for u in scope['rows'](s.send('newh list 1')) if u['type']==row['id']);info=s.send(f"newh info {u['unit']}");assert 'model=1' in info
 name2='NHOldSaveHero_'+key+'_'+str(time.time_ns());s.send('save '+name2);s.wait(lambda:(game/'Data/Saved Games'/(name2+'.ees')).exists(),20)
 result=dict(passed=True,game=key,old_save=name,new_unit=row['name'],new_id=row['id'],info=info,originals_unchanged=all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in before.items()));assert result['originals_unchanged'];(D/f'old-save-{key}.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
finally:s.close()
