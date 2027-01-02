from validate_nh_next import *
def scan(s):
    active={}
    for start in (55,115,175,235,295):
        for ln in s.send(f'controls {start}').splitlines()[1:61]:
            if 'EEUIFMGStatusButton@@' in ln and ' mode 1 ' in ln:
                idx=int(ln.split()[0])
                active[idx]=s.send(f'controls help {idx}').strip()
    return active
s=Session('ee' in sys.argv)
key='ee' if s.base else 'aoc'
try:
    report = (W/f'work/hero-correction-fixture/plan-{key}.json' if 'corrected' in sys.argv
              else R/f'reports/hero-expansion/plan-{key}.json')
    plan=json.loads(report.read_text())['units']
    h=s.units()[0]
    s.send(f"spawn 1 34 {h['x']+6} {h['y']+4} 1")
    s.send(f"spawn 1 54 {h['x']-6} {h['y']+4} 1")
    s.send('newh give 1 100000')
    s.send('resume')
    def units():return rows(s.send('newh list 1'))
    s.wait(lambda:sum(v['type'] in (34,54) for v in units())==2,20)
    for epoch in range(14 if s.base else 15):
        if epoch:print(s.send('epochup 1').strip(),flush=True)
        results=[]
        for prod in (34,54):
            unit=next(v for v in units() if v['type']==prod)
            s.send(f"goldmine select {unit['unit']}")
            s.wait(lambda:f"serial {unit['unit']} " in s.send('selected'))
            # The panel redraws a few frames after the selection: read until two scans in a row agree.
            time.sleep(.4);controls=scan(s);end=time.time()+8
            while time.time()<end:
                time.sleep(.3);again=scan(s)
                if again==controls and controls:break
                controls=again
            expected={h['name'] for h in plan if h['epoch']<=epoch<=h.get('end_epoch', h['epoch'])
                      and prod in h.get('producers', [h['producer']])}
            match={h['name'] for h in plan if any(f"{h['name']}. Inspired by " in text for text in controls.values())}
            results.append((prod, len(match), sorted(expected-match), sorted(match-expected)))
        print(epoch, results,flush=True)
finally:
    s.close()
