# real epoch advance: research bought at the Town Center / Capitol with a mouse click
src=open('work/test_hero_correction_native.py',encoding='utf8').read().split("if 'oldsave' in sys.argv:")[0]
exec(src)
if 'old' in sys.argv:
    plan=json.loads((R/f'reports/hero-expansion/plan-{key}.json').read_text())['units']
    for h in plan:h.setdefault('end_epoch',h['epoch'])
s=Session(base)
def click(i):
    ln=next(l for l in s.send(f'controls {i}').splitlines() if re.match(rf'\s*{i} ',l));_,x0,y0,x1,y1=map(int,re.match(r'\s*(\d+) \S+\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)',ln).groups())
    s.send(f'vmouse {(x0+x1)//2} {(y0+y1)//2}');time.sleep(.4);return s.send(f'vclick {(x0+x1)//2} {(y0+y1)//2}').strip()
try:
    h=s.units()[0]
    for j,(t,dx,dy) in enumerate(((34,7,5),(54,-9,5),(34,7,-8),(54,-9,-8),(34,0,12))):s.send(f"spawn 1 {t} {h['x']+dx} {h['y']+dy} 1")
    s.send('newh give 1 100000');s.send('resume');s.wait(lambda:sum(u['type'] in(34,54) for u in units(s))>=4,25);time.sleep(2)
    b=next(u for u in units(s) if u['type']==34);tc=next(u for u in units(s) if u['type']==41)
    print(key,'start',era,len(offered(pick(s,b['unit']))),len(want(era)))
    c=pick(s,tc['unit']);print([t[12:70] for t in c.values()])
    i=next(i for i,t in c.items() if re.search('Epoch|Advance| Age',t));print(c[i][:150],click(i));time.sleep(1)
    ep=lambda:s.send('newh info %d'%b['unit'])
    t0=time.time();got=set()
    while time.time()-t0<110:
        time.sleep(4);c=pick(s,b['unit']);g=offered(c)
        if g!=want(era) or any('Spearman' in t for t in c.values()):time.sleep(2);got=offered(pick(s,b['unit']));break
    print('after real advance',round(time.time()-t0),'s: heroes',len(got),'wanted',len(want(era+1)),'missing',sorted(want(era+1)-got)[:20],'extra',sorted(got-want(era+1)),[t[12:36] for t in c.values() if 'Inspired' not in t])
finally:s.close()
