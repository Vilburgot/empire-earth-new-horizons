"""Walk the new production menus and verify two real recruitments in an isolated engine."""
import json,os,re,shutil,sys,time
from pathlib import Path
w=Path.cwd()
stage=w/'work/setup-build-2.7.7-armory'
base='ee' in sys.argv
key='ee' if base else 'aoc'
os.environ['NH_FIXTURE']=json.loads((w/'work/nh277-armory-fixture.json').read_bytes())['root']
src=(w/'work/validate_nh_next.py').read_text().split("if __name__")[0]
src=src.replace('exec(body)',"""body=body.replace('self.slot=26 if base else 27','self.slot=22 if base else 23').replace('nh-next-validation','nh-robot-native').replace('Empire Earth.exe','NH277-Armory-EE.exe').replace('EE-AOC.exe','NH277-Armory-AOC.exe').replace('start_epoch=0','start_epoch=12').replace('quit_minutes=30','quit_minutes=900')
exec(body)""")
exec(src)
from audit_nh_hero_buttons_lib import scan

game=F/('Empire Earth' if base else 'Empire Earth - The Art of Conquest')
alias=game/('NH277-Armory-EE.exe' if base else 'NH277-Armory-AOC.exe')
shutil.copy2(game/('Empire Earth.exe' if base else 'EE-AOC.exe'),alias)
shutil.copy2(w/'work/ageofai-robots/dll/ageofai.dll',game/'ageofai.dll')
expected={'recruits':json.loads((w/'work/robots-local'/key/'plan.json').read_bytes())}
recruits={int(k):v for k,v in expected['recruits'].items()}
s=Session(base)

def live():
    return [u for u in rows(s.send('newh list 1')) if u['hp']>0]

def first(type):
    return next((u for u in live() if u['type']==type),None)

def select(unit):
    s.send(f'goldmine select {unit}')
    s.wait(lambda:f'serial {unit} ' in s.send('selected'),10)

def check_menu(building,epoch):
    select(building['unit'])
    expected_here={i for i,r in recruits.items() if r['producer']==building['type'] and r['epochs'][0]<=epoch<=r['epochs'][1]}
    deadline=time.time()+12
    while True:
        current=list(scan(s).values())
        actual={i for i,r in recruits.items() if r['producer']==building['type'] and
                any(t.startswith('help=1 text='+r['name']+':') or
                    t.startswith('help=1 text='+r['name']+'.') for t in current)}
        if expected_here==actual:
            return len(actual)
        assert time.time()<deadline,(epoch,building['type'],[recruits[i]['name'] for i in expected_here-actual],
                                     [recruits[i]['name'] for i in actual-expected_here],current)
        time.sleep(.45)

try:
    print(s.send('status')[:800],flush=True)
    hero=s.units()[0]
    s.send('newh give 1 200000')
    s.send('resume')
    for ty,dx,dy in ((69,7,4),(586,11,4)):
        print(s.send(f"spawn 1 {ty} {hero['x']+dx} {hero['y']+dy} 1").strip(),flush=True)
    s.wait(lambda:all(first(i) for i in (69,586)),25)
    assert '1152 type table entries checked' in (s.out/'ageofai_log.csv').read_text(encoding='utf8',errors='replace')
    last=13 if base else 14
    for era in range(12,last+1):
        for p in [69,586]:
            print('menu',era,p,check_menu(first(p),era),flush=True)
            print(s.send(f'shot Robots{era}p{p}'),flush=True)
        active=[i for i,r in recruits.items() if r['epoch']==era]
        for j,id in enumerate(active):
            s.send(f"spawn 1 {id} {hero['x']+4+j%10*2} {hero['y']+8+(j//10)*2} 1")
        s.wait(lambda:set(active).issubset({u['type'] for u in live()}),20)
        units={u['type']:u for u in live()}
        for id in active:
            info=s.send(f"newh info {units[id]['unit']}")
            assert 'model=1' in info,(id,info)
        print('loaded',era,len(active),info,flush=True)
        if era==last:
            boss=units[active[-1]]
            select(boss['unit'])
            print(s.send(f"camera {boss['x']} {boss['y']}"),flush=True)
            time.sleep(1)
            print(s.send('shot Ultron'),flush=True)
            s.send(f"newh hurt {boss['unit']} 240000")
            s.wait(lambda:240000<first(active[-1])['hp']<250000,15)
            print("Regen",first(active[-1])['hp'],flush=True)
            prod=first(586)
            out=s.send(f"newh queue {prod['unit']} {active[-1]}")
            print('queue',out,flush=True)
            assert 'available=1 queueable=1' in out
            s.wait(lambda:len([u for u in live() if u['type']==active[-1]])>=2,130)
            print('Ultron recruited',flush=True)
        else:
            assert '->' in s.send('epochup 1')
            time.sleep(.8)
    print('PASS',key,flush=True)
finally:
    s.close()
