"""Ficha de cada heroi, em texto curto. Ver parse()."""
CLS={**{k:'melee' for k in 'sword broad gladius rapier cutlass knife khopesh saber club hammer axe pick fan claws batarang wrench disc katana'.split()},**{k:'two' for k in 'great buster slab'.split()},**{k:'spear' for k in 'spear lance trident bo'.split()},**{k:'staff' for k in 'staff orbstaff'.split()},**{k:'rifle' for k in 'rifle musket lever smg laser shotgun sniper crossbow'.split()},**{k:'pistol' for k in 'cannon palm pistol revolver flint ray bigpistol sling'.split()},**{k:'bow' for k in 'bow recurve'.split()}}
DEF=dict(fem=False,build='m',skin='skin',hair='brown',hs='short',hl=.12,fringe='f',beard=None,face=(),helm=None,top=('tunic','brown','tan'),arms=('none','brown',None),legs=('pants','dbrown',.42,'dbrown'),belt='dbrown',pc='sash',emblem=None,strap=None,scarf=None,tail=None,skirt=None,cape=None,capelen=.16,hood=False,hat=None,shield=None,pack=None,wings=None,ears=None,pads=None,wskin='sword',wcol=None,dual=False)
def num(x):
    try:return float(x)
    except ValueError:return x
def parse(t):
    s=dict(DEF)
    for w in t.split():
        k,_,v=w.partition('=');a=[num(x) if x!='-' else None for x in v.split(',')] if v else []
        if k in('f','m','muscle','slim','giant','child','armor','farmor'):s['build']=k;s['fem']=k in('f','farmor') or s['fem']
        elif k in('fem','dual','hood','sandal','shoes'):s[k]=True
        elif k=='hair':s['hair']=a[0];s['hs']=a[1] if len(a)>1 else 'short';s['hl']=a[2] if len(a)>2 else s['hl']
        elif k=='face':s['face']=tuple(a)
        elif k=='helm':s['helm']=(a[0],a[1],a[2] if len(a)>2 else a[1])
        elif k=='top':a+=['brown']*(len(a)<2);s['top']=(a[0],a[1],a[2] if len(a)>2 else a[1])
        elif k=='arms':s['arms']=(a[0],a[1] if len(a)>1 and a[1] else 'brown',a[2] if len(a)>2 else None)
        elif k=='legs':s['legs']=(a[0],a[1] or 'dbrown',a[2] if len(a)>2 else .42,a[3] if len(a)>3 else 'dbrown')
        elif k=='skirt':s['skirt']=(a[0],a[1],a[2],a[3] if len(a)>3 else None)
        elif k=='cape':s['cape']=(a[0],a[1] if len(a)>1 else None,a[2] if len(a)>2 else None)
        elif k in('hat','shield','pack'):s[k]=(a[0],a[1],a[2] if len(a)>2 else a[1])
        elif k=='emblem':s[k]=(a[0],a[1])
        elif k=='pads':s[k]=(a[0],a[1] if len(a)>1 else 1.)
        elif k=='w':s['wskin']=a[0];s['wcol']=a[1] if len(a)>1 else None
        elif k in s or k in('mc','lens','gc','hb','gem','eye','tie','buckle','inner','ls','orb','paint','wlen','scale','helmstripe','longglove','cls'):s[k]=a[0]
        else:raise ValueError(t+' :: '+w)
    s.setdefault('cls',CLS[s['wskin']])
    # de onde sai a pintura das ombreiras
    s['_padreg']=('HAT',.5,.60)
    if s['pads'] and not s['hat']:s['hat']=('none',s['pads'][0],s['pads'][0])
    elif s['pads']:s['_padreg']=('ARM',.3,.02)
    if s['hat'] and s['hat'][0]=='none':pass
    if s['hood'] and not s['cape'] and not s['hat']:s['hat']=('none',s['top'][1],s['top'][1])
    return s
