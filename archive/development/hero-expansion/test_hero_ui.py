from pathlib import Path
import json,sys,re,time
W=Path.cwd();exec(compile((W/'work/test_heroes_native.py').read_text().split('def test(')[0],__file__,'exec'))
base='--aoc' not in sys.argv;key='ee' if base else 'aoc';plan=json.loads((D/key/'plan.json').read_text());s=scope['Session'](base)
try:
 h=s.units()[0];s.send(f"spawn 1 34 {h['x']+6} {h['y']+4} 1");s.send('resume');s.wait(lambda:any(u['type']==34 for u in scope['rows'](s.send('newh list 1'))),15);s.send('pause');b=next(u for u in scope['rows'](s.send('newh list 1')) if u['type']==34)
 s.send(f"goldmine select {b['unit']}");time.sleep(.5);controls=s.send('controls');(D/f'ui-controls-{key}.txt').write_text(controls)
 helps=[]
 for line in controls.splitlines():
  m=re.match(r'\s*(\d+)\s',line)
  if m and 'EEUIFMGStatusButton@@' in line and 'mode 1' in line:helps.append(dict(index=int(m[1]),control=line,help=s.send('controls help '+m[1])))
 names=[r['name'] for r in plan['units'] if r['epoch']==0];assert all(any(name in h['help'] for h in helps) for name in names),helps
 (D/f'ui-helps-{key}.json').write_text(json.dumps(helps,indent=2)+'\n');s.send('shot HeroRecruitment'+key);print(controls[-18000:],flush=True)
finally:s.close()
