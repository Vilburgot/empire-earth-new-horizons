"""Walk the new production menus and verify two real recruitments in an isolated engine."""
import json,os,re,shutil,sys,time
from pathlib import Path
w=Path.cwd()
stage=w/'work/setup-build-2.7.7-armory'
base='ee' in sys.argv
key='ee' if base else 'aoc'
os.environ['NH_FIXTURE']=json.loads((w/'work/nh277-armory-fixture.json').read_bytes())['root']
src=(w/'work/validate_nh_next.py').read_text().split("if __name__")[0]
src=src.replace('exec(body)',"""body=body.replace('self.slot=26 if base else 27','self.slot=22 if base else 23').replace('nh-next-validation','nh-armory-native').replace('Empire Earth.exe','NH277-Armory-EE.exe').replace('EE-AOC.exe','NH277-Armory-AOC.exe').replace('start_epoch=0','start_epoch=2').replace('quit_minutes=30','quit_minutes=900')
exec(body)""")
exec(src)
from audit_nh_hero_buttons_lib import scan

game=F/('Empire Earth' if base else 'Empire Earth - The Art of Conquest')
alias=game/('NH277-Armory-EE.exe' if base else 'NH277-Armory-AOC.exe')
shutil.copy2(game/('Empire Earth.exe' if base else 'EE-AOC.exe'),alias)
shutil.copy2(w/'work/ageofai-nh-armory/dll/ageofai.dll',game/'ageofai.dll')
expected=json.loads((stage/'armory-plan.json').read_bytes())[key]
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
    for ty,dx,dy in ((64,7,4),(63,11,4),(68,15,4),(54,7,10),(34,11,10)):
        print(s.send(f"spawn 1 {ty} {hero['x']+dx} {hero['y']+dy} 1").strip(),flush=True)
    s.wait(lambda:all(first(i) for i in (64,63,68,54,34)),20)
    assert '1024 type table entries checked' in (s.out/'ageofai_log.csv').read_text(encoding='utf8',errors='replace')
    best=13 if base else 14
    counts={}
    vis={}
    for era in range(2,best+1):
        counts[era]={'stable':check_menu(first(64),era)}
        if era in (7,9,12):
            vis[era]=[s.send(f"newh info {first(ty)['unit']}") for ty in (64,63,68,54,34)]
        if era>=9:
            counts[era].update(siege=check_menu(first(63),era),tank=check_menu(first(68),era))
        print(key,'era',era,counts[era],flush=True)
        if era in (2,11):
            id=next(i for i,r in recruits.items() if
                    (era==2 and r['name']=='Mounted Scout') or (era==11 and r['name']=='Engesa EE-T1 Osorio'))
            data=recruits[id]
            factory=first(data['producer'])
            assert s.send(f"newh queue {factory['unit']} {id}").startswith('available=1')
            s.wait(lambda:first(id),75)
            unit=first(id)
            print('Recruited:',data['name'],s.send(f"newh info {unit['unit']}"),flush=True)
            if era==11:
                s.send(f"camera {unit['x']} {unit['y']}")
                time.sleep(.5)
                print(s.send('shot NHArmoryOsorio'),flush=True)
        if era<best:
            assert '->' in s.send('epochup 1')
            time.sleep(.5)
    result=dict(edition=key,passed=True,native_menu_counts=counts,building_models=vis)
    (s.out/'model-validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('PASS',key,flush=True)
finally:
    s.close()
