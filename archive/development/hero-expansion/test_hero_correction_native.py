"""Recruit by the real button from a late start, voices, epoch change, save and reload, pre-correction save."""
import os,sys,json,re,time,struct,shutil,subprocess
from pathlib import Path
src=Path('work/validate_nh_next.py').read_text();start=int(next((a[6:] for a in sys.argv if a.startswith('epoch=')),'6'))
era=start
exec(src.split("if __name__")[0].replace("exec(body)","body=body.replace('quit_minutes=30','quit_minutes=900').replace('start_epoch=0','start_epoch=%d')\nexec(body)"%start))
from probe_hero_builder_vector import Memory
from audit_nh_hero_buttons_lib import scan
key='ee' if 'ee' in sys.argv else 'aoc';base=key=='ee'
plan=json.loads((W/f'work/hero-correction-{os.environ.get("NH_STAGE","fixture")}/plan-{key}.json').read_text())['units']
by={h['id']:h for h in plan};out={'game':key,'start_epoch':era}
name=next((a[5:] for a in sys.argv if a.startswith('save=')),None)
def units(s):return rows(s.send('newh list 1'))
def pick(s,uid):
    # A building selected before it is finished keeps an empty panel, so select it again until it has buttons.
    c={};end=time.time()+20
    while time.time()<end:
        s.send(f'goldmine select {uid}');s.wait(lambda:f'serial {uid} ' in s.send('selected'));time.sleep(.5)
        c=scan(s);time.sleep(.2)
        if c and c==scan(s):break
    return c
def offered(c):return {h['name'] for h in plan if any(f"{h['name']}. Inspired by " in t for t in c.values())}
def want(e):return {h['name'] for h in plan if h['epoch']<=e<=h['end_epoch']}
if 'oldsave' in sys.argv:
    s=Session(base,name)
    try:
        b=next(u for u in units(s) if u['type']==34);e=int(re.search(r'epoch[= ](\d+)',s.send('status')+s.send('count 1')+s.send('goldmine status 1')+' epoch=-1')[1])
        got=offered(pick(s,b['unit']));old=[u for u in units(s) if u['type'] in by]
        s.send('resume');time.sleep(6);s.send('pause')
        out.update(offered=sorted(got),heroes_kept=len(old),after=len([u for u in units(s) if u['type'] in by]),exception='exception c0' in (s.out/'ageofai_log.csv').read_text(errors='replace'))
        print(json.dumps(out))
    finally:s.close()
    sys.exit()
s=Session(base);m=Memory(s.proc.pid)
try:
    h=s.units()[0];s.send(f"spawn 1 34 {h['x']+6} {h['y']+4} 1");s.send('newh give 1 100000');s.send('resume')
    s.wait(lambda:any(u['type']==34 for u in units(s)),20);b=next(u for u in units(s) if u['type']==34)
    time.sleep(1.5);c=pick(s,b['unit']);print(key,era,len(c),s.send('selected')[:200],[t[:40] for t in c.values()][:4],file=sys.stderr);assert offered(c)==want(era),(want(era)^offered(c))
    out['barracks_heroes']=len(offered(c));out['other_buttons']=sorted(t.splitlines()[0][:50] for t in c.values() if 'Inspired by' not in t)[:40]
    s.send(f"camera follow {h['x']} {h['y']}");time.sleep(.5);out['shot']=s.send(f'shot Barracks{key}{era:02d}').strip()[:200]
    vec=struct.unpack('<II',m.read(0x8d1f7c if base else 0x8e867c,8));n=(vec[1]-vec[0])//4;ptr=struct.unpack(f'<{n}I',m.read(vec[0],4*n));out['sound_records']=n
    handle=lambda i:m.number(ptr[i]+24)
    from stage_hero_correction import GAMES,DB,Table,dat_read
    dat_read.DATS=str(W/GAMES[key][2]);obj=Table('dbobjects',(s.game/DB/'dbobjects.dat').read_bytes())
    chosen=[next(x for x in plan if x['epoch']==era and ('female' in x['features'])==f) for f in (True,False)]
    out['recruited']=[]
    for x in chosen:
        before={u['unit'] for u in units(s)};c=pick(s,b['unit']);i=next(i for i,t in c.items() if f"{x['name']}. Inspired by " in t)
        ln=next(l for l in s.send(f'controls {i}').splitlines() if re.match(rf'\s*{i} ',l))
        _,x0,y0,x1,y1=map(int,re.match(r'\s*(\d+) \S+\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)',ln).groups());cx,cy=(x0+x1)//2,(y0+y1)//2
        stock=lambda:re.search(r'stock=(\S+)',s.send('goldmine status 1'))[1]
        before_stock=stock()
        for attempt in range(4):
            s.send(f'vmouse {cx} {cy}');time.sleep(.5);r=s.send(f'vclick {cx} {cy}').strip();time.sleep(1)
            if stock()!=before_stock:break
        assert stock()!=before_stock,(r,before_stock)
        s.send('resume');s.wait(lambda:any(u['unit'] not in before and u['type']==x['id'] for u in units(s)),60)
        u=next(u for u in units(s) if u['unit'] not in before and u['type']==x['id']);unit=obj.by(x['id'])
        sel=range(unit['Selection sound 1'],unit['Selection sound 1']+5);act=range(unit['Action sound 1'],unit['Action sound 1']+5)
        load=lambda r:[k for k,i in enumerate(r) if handle(i) not in (0,0xffffffff)]
        pre=(load(sel),load(act))
        for _ in range(3):
            s.send(f"goldmine select {b['unit']}");time.sleep(.3);s.send(f"goldmine select {u['unit']}");time.sleep(.5)
        s.send(f"camera {u['x']} {u['y']}");time.sleep(.5)
        for dx in (-60,60,-90,90):
            s.send(f'vmouse {400+dx} 300');time.sleep(.2);s.send(f'vclick {400+dx} 300 right');time.sleep(.6)
        out['recruited'].append(dict(name=x['name'],female='female' in x['features'],hp=u['hp'],button=r[:60],voice_before=pre,voice_after_select=(load(sel),load(act))))
    if era<(13 if base else 14):
        s.send('epochup 1');time.sleep(1);c=pick(s,b['unit']);assert offered(c)==want(era+1),want(era+1)^offered(c)
        assert all(any(u['type']==x['id'] for u in units(s)) for x in chosen);out['epoch_change']='old roster left the menu, recruited units kept'
    nm='NHHeroFix_'+key+str(time.time_ns());f=s.game/'Data/Saved Games'/(nm+'.ees');s.send('save '+nm);s.wait(lambda:f.exists() and f.stat().st_size>1024,25);time.sleep(2)
    assert 'exception c0' not in (s.out/'ageofai_log.csv').read_text(errors='replace')
finally:m.close();s.close()
s=Session(base,f.name)
try:
    b=next(u for u in units(s) if u['type']==34);got=offered(pick(s,b['unit']));e=min(era+1,13 if base else 14)
    assert got==want(e) and all(any(u['type']==x['id'] for u in units(s)) for x in chosen);out['reload']='passed'
finally:s.close()
out['passed']=True;print(json.dumps(out,indent=1))
