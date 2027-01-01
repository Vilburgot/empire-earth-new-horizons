from pathlib import Path
import os,sys,json,re,subprocess,time,shutil,struct,hashlib
W=Path.cwd();R=W/'outputs/empire-earth-gold-customizations';S=W/'work/ageofai-update-afa962e8';F=Path(json.loads((W/'work/initiative-fixture.json').read_text())['root']);D=W/'work/hero-expansion'
sys.path.insert(0,str(S/'scripts/test'));import eectl
text=(R/'archive/scripts/validate_circle_ui.py').read_text();scope=dict(globals());exec(text[text.index('def rows('):text.index('reports=[]')],scope)
def test(base=True,full=False):
 key='ee' if base else 'aoc';folder='Empire Earth' if base else 'Empire Earth - The Art of Conquest';plan=json.loads((D/key/'plan.json').read_text());game=F/folder
 for p in (D/key).rglob('*'):
  if p.is_file() and p.name!='plan.json':
   target=game/p.relative_to(D/key);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
 s=scope['Session'](base);results=[]
 try:
  def units():return scope['rows'](s.send('newh list 1'))
  def advance(ms):
   now=int(re.search(r'time_ms=(\d+)',s.send('status'))[1]);s.send('resume');s.wait(lambda:int(re.search(r'time_ms=(\d+)',s.send('status'))[1])>=now+ms,20);s.send('pause')
  def spawn(t,x,y):
   old={u['unit'] for u in units()};s.send(f'spawn 1 {t} {x} {y} 1');s.send('resume');s.wait(lambda:any(u['unit'] not in old and u['type']==t for u in units()),12);s.send('pause');return next(u for u in units() if u['unit'] not in old and u['type']==t)
  man=s.units()[0];x,y=man['x'],man['y'];producers={34:spawn(34,x+7,y+7)};s.send('newh give 1 100000')
  for epoch in range((14 if base else 15) if full else 1):
   if epoch:
    assert '->' in s.send('epochup 1')
   if epoch==1:producers[54]=spawn(54,x-7,y+7)
   epochrows=[r for r in plan['units'] if r['epoch']==epoch]
   old={u['unit'] for u in units()}
   for j,r in enumerate(epochrows):s.send(f"spawn 1 {r['id']} {x-5+(j%5)*2} {y-4+(j//5)*3} 1")
   s.send('resume');s.wait(lambda:all(any(u['unit'] not in old and u['type']==r['id'] for u in units()) for r in epochrows),20);s.send('pause')
   batch={u['type']:u for u in units() if u['unit'] not in old}
   for j,r in enumerate(epochrows):
    u=batch[r['id']]
    info=s.send(f"newh info {u['unit']}");assert 'model=1' in info,(r,info)
    reply=s.send(f"newh queue {producers[r['producer']]['unit']} {r['id']}");assert 'available=1' in reply and 'queueable=1' in reply,(r,reply)
    results.append(dict(name=r['name'],epoch=epoch,id=r['id'],unit=u['unit'],model=True,queue=reply,info=info))
   advance(2500)
   s.send(f"camera follow {x} {y}");s.send('camera zoom 0.8');s.send('camera view 0');s.send('vmouse 790 28');time.sleep(.5);s.send(f'shot Heroes{key}{epoch:02d}')
   print(key,'epoch',epoch,'models+queue',len(results),flush=True)
  name='NHHeroes_'+key+'_'+str(time.time_ns());s.send('save '+name);save=game/'Data/Saved Games'/f'{name}.ees';s.wait(lambda:save.exists() and save.stat().st_size>1024,20);time.sleep(2)
  saved_types=sorted({r['id'] for r in results});save_hash=hashlib.sha256(save.read_bytes()).hexdigest()
  result=dict(passed=True,game=key,cases=results,full=full,save=name,saved_types=saved_types,save_sha256=save_hash)
  (D/f'native-{key}.json').write_text(json.dumps(result,indent=2)+'\n')
 finally:s.close()
 if full:
  loaded=scope['Session'](base,name+'.ees')
  try:
   live=scope['rows'](loaded.send('newh list 1'));assert set(saved_types)<={u['type'] for u in live}
   assert hashlib.sha256(save.read_bytes()).hexdigest()==save_hash
   result['save_reload_all_types']=True;(D/f'native-{key}.json').write_text(json.dumps(result,indent=2)+'\n');print(key,'save/reload passed',flush=True)
  finally:loaded.close()
if __name__=='__main__':test('--aoc' not in sys.argv,'--full' in sys.argv)
