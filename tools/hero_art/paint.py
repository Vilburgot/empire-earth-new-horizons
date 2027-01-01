"""Pintura das texturas dos herois: atlas 128x128 pintado a 4x e reduzido. Arte propria, sem arquivos do jogo."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
SS=4;SIZE=128
REG=dict(TF=(0,0,40,48),TB=(40,0,72,48),FACE=(72,0,112,44),HAIR=(112,0,128,44),ARM=(0,48,24,100),LEG=(24,48,52,104),FOOT=(24,104,52,128),
 CAPE=(52,48,88,96),SKIRT=(88,44,128,72),HAT=(88,72,128,96),SHIELD=(0,100,24,124),WEAPON=(52,96,128,112),MISC=(52,112,128,128))
C=dict(black=(40,40,46),white=(226,224,214),brown=(112,72,44),dbrown=(74,48,32),tan=(184,148,100),red=(172,36,34),dred=(112,24,28),blue=(48,80,160),dblue=(36,48,88),sky=(104,156,204),
 green=(62,112,56),dgreen=(44,70,42),olive=(104,104,60),gold=(214,168,58),steel=(160,170,180),dsteel=(98,106,118),gray=(128,130,132),dgray=(74,76,82),blond=(222,186,96),purple=(112,64,138),
 orange=(216,116,40),bronze=(176,120,60),pink=(216,140,160),bone=(220,206,170),teal=(44,128,128),cyan=(110,210,230),yellow=(226,196,52),ginger=(176,78,34),silver=(206,208,214),cream=(232,218,184),pc=(190,190,190),
 skin=(222,166,128),pale=(234,194,166),tanned=(196,136,96),dark=(122,80,56),brownskin=(158,104,70),navi=(74,126,176),hred=(178,46,40),orangeskin=(206,112,60),stone=(138,128,120),pinkpig=(226,160,146),zombie=(150,160,176),fur=(206,124,48),turian=(132,120,112))
def col(c): return np.array(C[c] if isinstance(c,str) else c,np.float32)
class Region:
    def __init__(s,atlas,name):
        x0,y0,x1,y1=[v*SS for v in REG[name]];s.a=atlas;s.sl=(slice(y0,y1),slice(x0,x1));s.w,s.h=x1-x0,y1-y0
    @property
    def px(s):return s.a.rgb[s.sl]
    def mask(s,pts,width=0,blur=0,kind='poly'):
        m=Image.new('L',(s.w,s.h),0);d=ImageDraw.Draw(m);q=[(x*s.w,y*s.h) for x,y in pts]
        if kind=='poly':d.polygon(q,fill=255)
        elif kind=='line':
            d.line(q,fill=255,width=max(1,int(width*SS)),joint='curve');r=width*SS/2
            for x,y in (q[0],q[-1]):d.ellipse((x-r,y-r,x+r,y+r),fill=255)
        elif kind=='ell':d.ellipse((q[0][0],q[0][1],q[1][0],q[1][1]),fill=255)
        if blur:m=m.filter(ImageFilter.GaussianBlur(blur*SS))
        return np.asarray(m,np.float32)[...,None]/255
    def put(s,m,c,op=1.):s.px[...]=s.px*(1-m*op)+col(c)*m*op;return s
    def mul(s,m,amt):s.px[...]=s.px*(1+m*amt);return s
    def fill(s,c):s.px[...]=col(c);return s
    def poly(s,p,c,blur=0,edge=.35):
        m=s.mask(p,blur=blur);s.put(m,c)
        if edge:s.mul(s.mask(list(p)+[p[0]],.9,.5,'line'),-edge)
        return s
    def line(s,p,w,c,blur=.15):return s.put(s.mask(p,w,blur,'line'),c)
    def ell(s,x,y,rx,ry,c,blur=.15,op=1.):return s.put(s.mask([(x-rx,y-ry),(x+rx,y+ry)],0,blur,'ell'),c,op)
    def ink(s,p,w,a,blur=.7):return s.mul(s.mask(p,w,blur,'line'),a)
    def blob(s,x,y,rx,ry,a,blur=1.5):return s.mul(s.mask([(x-rx,y-ry),(x+rx,y+ry)],0,blur,'ell'),a)
    def noise(s,nx,ny,amt):
        r=s.a.rng.normal(0,1,(max(2,ny),max(2,nx))).astype(np.float32)
        n=np.asarray(Image.fromarray(r).resize((s.w,s.h),Image.BICUBIC));s.px[...]*=1+amt*n[...,None];return s
    def folds(s,amt=.13,n=7):return s.noise(n,2,amt).noise(n*2,3,amt*.45)
    def grain(s,amt=.05):return s.noise(s.w//SS,s.h//SS,amt)
    def round(s,amt=.35,p=2):
        u=np.abs(np.linspace(-1,1,s.w))[None,:,None];s.px[...]*=1-amt*u**p;return s
    def vgrad(s,top=.08,bot=-.16):
        s.px[...]*=1+np.linspace(top,bot,s.h)[:,None,None];return s
    def rect(s,x0,y0,x1,y1,c,edge=.35):return s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,edge=edge)
    def band(s,y0,y1,c,edge=.4):return s.rect(-.02,y0,1.02,y1,c,edge)
    def metal(s,x=.36,amt=.35):return s.blob(x,.3,.12,.35,amt,2.5)
class Atlas:
    def __init__(s,seed):
        s.rng=np.random.default_rng(seed);n=SIZE*SS;s.rgb=np.zeros((n,n,3),np.float32);s.al=np.full((n,n),255,np.float32)
    def __getitem__(s,k):return Region(s,k)
    def cut(s,name):  # regiao recortada: comeca transparente
        r=s[name];s.al[r.sl]=0;return r
    def solid(s,r,m):a=s.al[r.sl];s.al[r.sl]=np.maximum(a,m[...,0]*255)
    def finish(s):
        """Sombra pintada e desgaste, como nas texturas originais: dobras escuras, bordas fechadas, manchas de pincel."""
        F,K,A,L,T=(s[k] for k in('TF','TB','ARM','LEG','FOOT'))
        for r in(F,K):r.round(.30,3);r.blob(.5,.60,.62,.07,-.20,3);r.blob(.5,.97,.7,.07,-.26,2.5);r.blob(.30,.20,.20,.09,.10,2.5)
        A.blob(.95,.5,.35,.6,-.22,3);A.ink([(0,.43),(1,.40)],2.2,-.24,1.2);A.blob(.28,.18,.2,.10,.14,2)
        L.blob(.95,.5,.30,.6,-.20,3);L.ink([(0,.52),(1,.50)],2.4,-.30,1.4);L.blob(.5,.02,.8,.07,-.28,2.5);L.blob(.18,.22,.2,.13,.14,2.5);L.blob(.22,.66,.18,.10,.12,2);L.blob(.5,1,.8,.05,-.28,1.5)
        T.blob(.5,.05,.7,.12,-.25,1.2)
        for k,a in dict(TF=.085,TB=.085,ARM=.07,LEG=.095,FOOT=.10,CAPE=.10,SKIRT=.10,HAT=.07,HAIR=.06).items():
            r=s[k];x,y=r.w//SS,r.h//SS;r.noise(x//7,y//9,a).noise(x//3,y//4,a*.75).noise(x,y,a*.35)
    def image(s):
        s.finish()
        rgb=Image.fromarray(np.clip(s.rgb,0,255).astype(np.uint8)).resize((SIZE,SIZE),Image.BOX)
        rgb=rgb.filter(ImageFilter.UnsharpMask(5,38,0)).filter(ImageFilter.UnsharpMask(.8,70,0));al=Image.fromarray(s.al.astype(np.uint8)).resize((SIZE,SIZE),Image.BOX).point(lambda v:255 if v>104 else 0)
        rgb.putalpha(al);return rgb
def shape(at,r,pts,c,edge=.4,hi=None):
    m=r.mask(pts);r.put(m,c);at.solid(r,m);r.mul(r.mask(list(pts)+[pts[0]],.7,.35,'line'),-edge)
def sl(at,r,p,w,c,edge=0):
    m=r.mask(p,w,0,'line');r.put(m,c);at.solid(r,m)
# ---------- rosto ----------
def face(at,s):
    f=at['FACE'];h=at['HAIR'];sk=col(s['skin']);hc=col(s['hair']);fem=s['fem'];X=s['face'];style=s['hs']
    f.fill(sk).round(.34,2.4).vgrad(.06,-.10).grain(.025);h.fill(sk*.86).grain(.04)
    # v: 0 topo da cabeca, .30 testa, .47 olhos, .62 nariz, .72 boca, .84 queixo, 1 pescoco
    f.blob(.5,.95,.5,.10,-.38,2);f.blob(.28,.63,.12,.09,.07,2);f.blob(.72,.63,.12,.09,.07,2)
    f.px[...]*=np.array([1,1,1]);f.put(f.mask([(.17,.58),(.34,.70)],0,2.2,'ell'),(214,104,88),.22 if fem else .13);f.put(f.mask([(.66,.58),(.83,.70)],0,2.2,'ell'),(214,104,88),.22 if fem else .13)
    eye=col(s.get('eye',(70,54,40)));y=.475
    for sx in(-1,1):
        x=.5+sx*.155;f.blob(x,y-.01,.115,.055,-.34,1.1);f.ell(x,y+.004,.074,.027,(238,234,226));f.ell(x-sx*.006,y+.004,.032,.029,eye);f.ell(x-sx*.006,y+.006,.015,.015,(16,14,14))
        f.line([(x-.08,y-.022),(x,y-.036),(x+.08,y-.020)],.9 if fem else .7,sk*.28)
        bc=hc*.62 if hc.sum()>330 else hc*.8;f.line([(x-sx*.075,y-.066),(x+sx*.02,y-.098),(x+sx*.095,y-.075)],.9 if fem else 1.6,bc,.3)
    f.ink([(.455,.49),(.45,.59),(.43,.625)],1.1,-.20);f.ink([(.50,.48),(.505,.60)],1.6,.13);f.ink([(.43,.637),(.50,.655),(.57,.637)],1.1,-.36,.45)
    lip=(176,62,62) if fem else sk*np.array([.76,.56,.54]);f.line([(.415,.728),(.5,.722),(.585,.728)],1.6 if fem else 1.1,lip,.25);f.ink([(.40,.727),(.5,.732),(.60,.727)],.55,-.45,.25);f.ink([(.44,.765),(.56,.765)],1.,-.17)
    f.ink([(.13,.62),(.25,.79),(.41,.865),(.59,.865),(.75,.79),(.87,.62)],1.6,-.26,1.2)
    if 'old' in X:
        for a in(.27,.31):f.ink([(.3,a),(.7,a)],.7,-.2,.4)
        f.ink([(.34,.63),(.30,.73)],.9,-.25,.4);f.ink([(.66,.63),(.70,.73)],.9,-.25,.4)
    b=s['beard']
    if b:
        bcol=hc*.85
        if b=='stubble':f.put(f.mask([(.08,.60),(.30,.70),(.40,.675),(.60,.675),(.70,.70),(.92,.60),(.86,.84),(.5,.90),(.14,.84)],blur=1.5),hc*.5,.36)
        if b in('full','long'):f.poly([(.05,.52),(.15,.64),(.33,.69),(.42,.672),(.58,.672),(.67,.69),(.85,.64),(.95,.52),(.92,.84),(.5,.99),(.08,.84)],bcol,.5,.1);f.line([(.42,.732),(.58,.732)],1.3,sk*np.array([.72,.5,.48]))
        if b in('goatee','musk'):f.line([(.34,.705),(.42,.682),(.5,.686),(.58,.682),(.66,.705)],1.9,bcol)
        if b=='goatee':f.poly([(.42,.77),(.58,.77),(.55,.89),(.45,.89)],bcol,.4,.1)
        if b=='chin':f.poly([(.36,.79),(.64,.79),(.58,.92),(.42,.92)],bcol,.5,.1)
        if b in('full','long'):
            for i in range(9):x=.14+i*.09;f.ink([(x,.76),(.5+(x-.5)*.8,.95)],.6,(-1)**i*.22,.3)
    if style!='bald':
        line={'f':[(0,0),(1,0),(1,.50),(.93,.38),(.84,.27),(.64,.215),(.42,.235),(.2,.27),(.08,.38),(0,.50)],'bangs':[(0,0),(1,0),(1,.62),(.93,.62),(.88,.38),(.78,.43),(.66,.36),(.55,.43),(.42,.35),(.3,.43),(.2,.36),(.10,.40),(.07,.62),(0,.62)],
              'back':[(0,0),(1,0),(1,.54),(.95,.50),(.91,.30),(.74,.19),(.5,.17),(.26,.19),(.09,.30),(.05,.50),(0,.54)]}[s['fringe']]
        f.poly(line,hc,.45,.18)
        m=f.mask(line,blur=.3)
        for i in range(13):x=i/12;f.mul(m*f.mask([(.5+(x-.5)*.5,0),(x,.5)],.8,.4,'line'),(-1)**i*.22)
        h.fill(hc);h.noise(9,2,.16)
        if s['hs'] in('short','spiky','mohawk','buzz'):h.rect(-.1,.66,1.1,1.1,sk*.80,edge=.2)
        if s['hs']=='mohawk':h.fill(sk*.9);h.rect(.35,-.1,.65,.9,hc,.1)
        h.vgrad(.1,-.25)
    if 'scar' in X:f.line([(.69,.38),(.64,.62)],.7,sk*np.array([1.05,.62,.58]))
    if 'paint' in X:pc=s.get('paint','red');[f.line([(x,.53),(x+.02*np.sign(x-.5),.68)],1.5,pc,.3) for x in(.24,.32,.68,.76)]
    if 'redstripe' in X:f.line([(.69,.02),(.66,.45)],2.2,(168,30,28),.3);f.line([(.67,.52),(.66,.74)],1.9,(168,30,28),.3)
    if 'mask_low' in X:
        mc=s.get('mc','black');f.poly([(0,.56),(.3,.565),(.5,.53),(.7,.565),(1,.56),(1,.90),(.5,.93),(0,.90)],mc,.2);f.ink([(.5,.55),(.5,.88)],1.2,.25);f.ink([(.2,.72),(.5,.76),(.8,.72)],.8,-.3);h.rect(-.1,.5,1.1,.85,mc)
    if 'mask_eyes' in X:
        mc=s.get('mc','black');f.poly([(0,.40),(.3,.375),(.5,.42),(.7,.375),(1,.40),(1,.53),(.72,.57),(.5,.52),(.28,.57),(0,.53)],mc,.15)
        for sx in(-1,1):f.ell(.5+sx*.155,y,.07,.026,s.get('lens',(238,238,232)))
        h.rect(-.1,.38,1.1,.50,mc)
    if 'blindfold' in X:f.band(.40,.545,'black');f.ink([(0,.45),(1,.45)],1,.35);h.rect(-.1,.4,1.1,.52,'black')
    if 'patch' in X:f.ell(.655,.475,.11,.06,(22,20,22));f.line([(.60,.42),(.1,.24)],1,(22,20,22));f.line([(.72,.44),(1,.34)],1,(22,20,22))
    if 'glasses' in X:
        g=s.get('gc',(18,18,22));
        for sx in(-1,1):f.ell(.5+sx*.16,.478,.128,.058,g);f.blob(.5+sx*.16-.04,.455,.04,.018,1.6 if col(g).sum()<200 else .3,.3)
        f.line([(.02,.46),(.98,.46)],.8,(30,30,34));h.line([(0,.46),(1,.46)],.8,(30,30,34))
    if 'specs' in X:
        for sx in(-1,1):
            f.line([(.5+sx*.155+.11*np.cos(a),.478+.05*np.sin(a)) for a in np.linspace(0,6.3,14)],.7,(70,60,50))
        f.line([(.44,.47),(.56,.47)],.7,(70,60,50))
    if 'headband' in X:f.band(.245,.325,s.get('hb','red'));h.rect(-.1,.245,1.1,.325,s.get('hb','red'));f.ink([(0,.27),(1,.27)],.7,.3)
    if 'tiara' in X:f.poly([(.05,.31),(.35,.29),(.5,.20),(.65,.29),(.95,.31),(.95,.35),(.5,.345),(.05,.35)],'gold');f.ell(.5,.295,.04,.03,s.get('gem',(190,30,40)))
    if 'dots' in X:
        for x in(.38,.5,.62):f.ell(x,.30,.03,.022,s.get('hb','gold'))
    if 'stripes' in X:
        for sx in(-1,1):f.line([(.5+sx*.45,.60),(.5+sx*.25,.64)],1.3,sk*.5);f.line([(.5+sx*.45,.70),(.5+sx*.28,.71)],1.3,sk*.5);f.line([(.5+sx*.1,.22),(.5+sx*.16,.36)],1.3,sk*.55)
    if 'freckles' in X:
        for x,yv in((.25,.6),(.31,.63),(.37,.6),(.63,.6),(.69,.63),(.75,.6)):f.ell(x,yv,.015,.011,sk*.72)
    if 'marks' in X:mk=col(s.get('paint','white'));f.poly([(.38,.16),(.62,.16),(.56,.36),(.44,.36)],mk,.3,.1);[f.poly([(.5+q*.2,.58),(.5+q*.42,.56),(.5+q*.36,.70)],mk,.3,.1) for q in(-1,1)]
def helm(at,s):
    """Capacetes e mascaras fechadas pintados na propria cabeca."""
    f=at['FACE'];h=at['HAIR'];k,c1,c2=s['helm'];a,b=col(c1),col(c2);sk=col(s['skin'])
    def base(c,metal=True):
        f.fill(c).round(.38,2).vgrad(.16,-.22).grain(.03);h.fill(c*.86).vgrad(.15,-.3)
        if metal:f.blob(.34,.18,.14,.10,.38,2);f.ink([(.5,0),(.5,.34)],1.1,.25)
    if k=='visor':   # soldado blindado: visor largo
        base(a);f.poly([(.12,.38),(.5,.32),(.88,.38),(.84,.58),(.62,.64),(.38,.64),(.16,.58)],b,.15,.55);f.blob(.34,.43,.16,.05,.6,1);f.poly([(.33,.70),(.67,.70),(.60,.90),(.40,.90)],a*.5,.2);[f.ink([(x,.72),(x,.88)],.8,.4,.2) for x in(.42,.5,.58)];f.ink([(.02,.66),(.3,.72)],1,-.4,.3);f.ink([(.98,.66),(.7,.72)],1,-.4,.3)
    elif k=='tvisor': # visor em T
        base(a);f.poly([(.14,.40),(.86,.40),(.82,.56),(.60,.60),(.57,.84),(.43,.84),(.40,.60),(.18,.56)],b,.15,.55);f.blob(.34,.45,.14,.035,.6,.7);h.ell(.5,.5,.35,.12,a*.6)
    elif k=='iron':
        base(a);f.poly([(.20,.30),(.38,.24),(.62,.24),(.80,.30),(.80,.66),(.66,.90),(.34,.90),(.20,.66)],b,.2,.45);f.blob(.38,.34,.12,.05,.3,1.2)
        for q in(-1,1):f.line([(.5+q*.07,.495),(.5+q*.24,.475)],2.1,(206,244,255),.3)
        f.ink([(.38,.75),(.62,.75)],.9,-.5,.3);f.ink([(.5,.24),(.5,.42)],.7,-.25,.3)
    elif k=='robo':
        base(a);f.band(.42,.525,(18,18,22));f.line([(.1,.465),(.9,.465)],.6,(130,40,40));f.poly([(.10,.57),(.90,.57),(.82,.84),(.5,.91),(.18,.84)],sk,.3);f.line([(.41,.735),(.59,.735)],1.2,sk*.62);f.ink([(.5,.58),(.5,.66)],1,-.25,.5)
    elif k=='bat':
        base(a,False);f.poly([(.24,.60),(.5,.565),(.76,.60),(.80,.80),(.62,.905),(.38,.905),(.20,.80)],sk,.25);f.line([(.40,.735),(.60,.735)],1.1,sk*.58)
        for q in(-1,1):f.line([(.5+q*.08,.49),(.5+q*.23,.465)],1.9,b,.25)
        f.ink([(.5,.40),(.5,.60)],1.5,.4);f.ink([(.2,.40),(.45,.46)],1.1,-.5,.4);f.ink([(.8,.40),(.55,.46)],1.1,-.5,.4)
    elif k=='cat':
        base(a,False)
        for q in(-1,1):f.line([(.5+q*.10,.50),(.5+q*.25,.455)],2.3,b,.25)
        f.ink([(.5,.1),(.5,.62)],1.2,.5);[f.line([(.5+q*.1,.72),(.5+q*.3,.80)],.7,b) for q in(-1,1)];f.line([(.3,.26),(.5,.34),(.7,.26)],.7,b)
    elif k=='wolv':
        base(a,False);f.poly([(.10,.10),(.42,.36),(.48,.56),(.30,.55),(.06,.42)],b,.2);f.poly([(.90,.10),(.58,.36),(.52,.56),(.70,.55),(.94,.42)],b,.2)
        for q in(-1,1):f.line([(.5+q*.09,.49),(.5+q*.24,.465)],1.9,'white',.25)
        f.poly([(.24,.62),(.5,.585),(.76,.62),(.78,.82),(.5,.92),(.22,.82)],sk,.3);f.line([(.41,.735),(.59,.735)],1.1,sk*.58);f.put(f.mask([(.24,.66),(.38,.68),(.38,.86),(.25,.80)],blur=1),(50,40,34),.6);f.put(f.mask([(.76,.66),(.62,.68),(.62,.86),(.75,.80)],blur=1),(50,40,34),.6)
    elif k=='ninja':
        base(a,False);f.poly([(.06,.40),(.94,.40),(.90,.545),(.5,.56),(.10,.545)],sk,.2)
        ey=col(s.get('eye',(60,46,36)))
        for q in(-1,1):x=.5+q*.155;f.ell(x,.478,.072,.026,(240,238,230));f.ell(x,.478,.03,.027,ey);f.line([(x-q*.08,.445),(x+q*.08,.425)],1.3,(40,30,26))
        f.poly([(.04,.56),(.5,.535),(.96,.56),(.90,.88),(.5,.94),(.10,.88)],b,.2);f.ink([(.5,.56),(.5,.90)],1.1,.35);[f.ink([(.3,z),(.7,z)],.8,-.4,.3) for z in(.70,.77,.84)]
    elif k=='greek':
        base(a);f.poly([(.14,.42),(.44,.42),(.47,.62),(.42,.66),(.42,.95),(.58,.95),(.58,.66),(.53,.62),(.56,.42),(.86,.42),(.84,.55),(.5,.60),(.16,.55)],(44,30,24),.25);f.poly([(.20,.44),(.43,.44),(.42,.53),(.22,.53)],sk*.7,.3,.1);f.poly([(.80,.44),(.57,.44),(.58,.53),(.78,.53)],sk*.7,.3,.1)
        for q in(-1,1):f.ell(.5+q*.16,.485,.05,.022,(236,232,220));f.ell(.5+q*.16,.485,.022,.022,(40,50,60))
        f.ink([(.12,.40),(.88,.40)],1,.5)
    elif k=='knight':
        base(a);f.band(.45,.50,(18,18,22));f.ink([(.5,.1),(.5,.95)],1.6,.45);[f.ell(.5+q*x,z,.018,.014,(20,20,24)) for q in(-1,1) for x in(.12,.22,.32) for z in(.66,.73,.80)];f.band(.40,.43,b)
    elif k=='mega':
        base(a);f.poly([(.17,.38),(.5,.33),(.83,.38),(.85,.70),(.5,.90),(.15,.70)],sk,.2);f.rect(.42,.02,.58,.26,b);h.ell(.5,.52,.42,.14,b)
        for q in(-1,1):x=.5+q*.15;f.ell(x,.50,.066,.055,(240,240,240));f.ell(x-q*.01,.505,.036,.05,(40,80,170));f.line([(x-.07,.43),(x+.07,.43)],1.2,(40,34,34))
        f.line([(.43,.74),(.57,.74)],1.,(150,80,70))
    elif k=='genji':
        base(a);f.poly([(.08,.42),(.5,.47),(.92,.42),(.88,.53),(.5,.57),(.12,.53)],(14,20,18),.15);f.line([(.16,.475),(.5,.52),(.84,.475)],1.7,b,.35);f.poly([(.25,.62),(.75,.62),(.64,.90),(.36,.90)],a*.6,.2);f.ink([(.5,.6),(.5,.9)],1,.4)
    elif k=='rocket':
        base(a);f.poly([(.16,.40),(.45,.44),(.43,.56),(.18,.55)],(24,20,18),.2);f.poly([(.84,.40),(.55,.44),(.57,.56),(.82,.55)],(24,20,18),.2);f.ink([(.5,0),(.5,.9)],2,.55);[f.ink([(.36,z),(.64,z)],.8,-.5,.3) for z in(.70,.76,.82)]
    elif k=='turian':
        base(a,False);f.poly([(.16,.42),(.84,.42),(.78,.56),(.22,.56)],(40,34,34),.3)
        for q in(-1,1):f.ell(.5+q*.16,.485,.055,.024,(120,190,230));f.poly([(.5+q*.10,.60),(.5+q*.44,.56),(.5+q*.34,.86),(.5+q*.18,.80)],b,.3);f.line([(.5+q*.03,.2),(.5+q*.10,.42)],1.6,a*.6)
        f.line([(.02,.47),(.44,.47)],1.6,(80,150,230))
    elif k=='rock':
        f.fill(a).grain(.10).noise(6,6,.14).round(.3);h.fill(a*.85).noise(3,7,.2)
        for p in([(.1,.2),(.4,.3),(.35,.05)],[(.9,.25),(.62,.32),(.7,.05)],[(.1,.75),(.3,.66),(.4,.95)],[(.9,.75),(.7,.66),(.6,.95)]):f.ink(p,1,-.5,.3)
        for q in(-1,1):f.blob(.5+q*.16,.47,.12,.05,-.6,.8);f.ell(.5+q*.16,.48,.045,.02,(236,214,150))
        f.ink([(.35,.74),(.65,.74)],1.6,-.6,.4)
    elif k=='bird':
        base(a,False);f.poly([(.34,.52),(.66,.52),(.56,.84),(.44,.84)],b,.2)
        for q in(-1,1):f.ell(.5+q*.2,.47,.09,.05,(236,214,70));f.ell(.5+q*.19,.475,.035,.03,(20,30,20));f.poly([(.5+q*.32,.55),(.5+q*.48,.55),(.5+q*.42,.72)],'red',.3)
        f.line([(.2,.38),(.45,.42)],1.5,'white');f.line([(.8,.38),(.55,.42)],1.5,'white')
    elif k=='catface' or k=='pig':
        base(a,False)
        if k=='catface':
            f.poly([(.3,.60),(.7,.60),(.64,.84),(.36,.84)],(238,206,160),.4,.1)
            for q in(-1,1):f.ell(.5+q*.17,.475,.09,.05,(190,220,90));f.ell(.5+q*.165,.475,.025,.042,(14,14,14));[f.line([(.5+q*.16,z),(.5+q*.42,z-.02)],.5,(240,230,210)) for z in(.68,.73)];[f.line([(.5+q*x,.12),(.5+q*x*1.2,.30)],1.3,a*.6) for x in(.06,.2)]
            f.poly([(.45,.60),(.55,.60),(.5,.655)],(190,90,90));f.ink([(.5,.66),(.5,.71),(.42,.75)],.7,-.5,.2)
        else:
            f.poly([(.34,.55),(.66,.55),(.66,.70),(.34,.70)],a*1.05,.4);[f.ell(.5+q*.07,.63,.03,.03,(120,60,56)) for q in(-1,1)];[f.ell(.5+q*.17,.455,.13,.065,(24,26,30)) for q in(-1,1)];f.line([(.3,.72),(.5,.71),(.7,.72)],2.,(96,60,40))
    if s.get('helmstripe'):f.rect(.45,-.02,.55,.34,s['helmstripe'])
# ---------- roupas ----------
def muscles(r,back=False,fem=False,k=1.):
    if back:
        r.ink([(.5,.08),(.5,.9)],1.4,-.30*k);r.blob(.28,.27,.17,.13,.12*k,3);r.blob(.72,.27,.17,.13,.12*k,3);r.ink([(.15,.34),(.38,.46)],1.3,-.25*k,1);r.ink([(.85,.34),(.62,.46)],1.3,-.25*k,1);return
    for q in(-1,1):
        r.blob(.5+q*.21,.26,.17,.10,.16*k,2.5);r.ink([(.5+q*.02,.37),(.5+q*.22,.41),(.5+q*.40,.33)],1.5,-.42*k,.9);r.ink([(.5+q*.06,.085),(.5+q*.36,.07)],1.1,-.25*k,.7);r.ink([(.5+q*.36,.45),(.5+q*.25,.72)],1.2,-.25*k,1)
        if not fem:[r.blob(.5+q*.085,z,.07,.04,.14*k,1) for z in(.48,.57,.66)];[r.ink([(.5,z),(.5+q*.17,z)],1,-.27*k,.5) for z in(.525,.615,.70)]
    r.ink([(.5,.15),(.5,.78)],1.1,-.34*k,.7)
def collar(r,c,skin,deep=.16):
    r.poly([(.33,-.02),(.67,-.02),(.5,deep)],skin,.15,.3);r.line([(.32,0),(.5,deep+.01),(.68,0)],1.9,c)
def torso(at,s):
    F,B=at['TF'],at['TB'];kind,c1,c2=s['top'];a,b=col(c1),col(c2);sk=col(s['skin']);fem=s['fem']
    def both(fn):fn(F,False);fn(B,True)
    cloth=lambda c,f=.13:both(lambda r,bk:r.fill(c).folds(f).vgrad(.08,-.14).round(.30))
    if kind=='bare':both(lambda r,bk:(r.fill(sk).round(.34).grain(.025),muscles(r,bk,fem)))
    elif kind=='fur':   # pele de animal num ombro
        both(lambda r,bk:(r.fill(sk).round(.34),muscles(r,bk,fem)))
        both(lambda r,bk:(r.poly([(-.02,-.02),(.40,-.02),(.62,.22),(1.02,.44),(1.02,1.02),(-.02,1.02)] if not bk else [(.60,-.02),(1.02,-.02),(1.02,1.02),(-.02,1.02),(-.02,.44),(.38,.22)],a,.3),r.grain(.07)))
        [F.ell(x,y,.035,.025,b) for x,y in((.15,.3),(.35,.45),(.7,.55),(.2,.62),(.5,.68),(.85,.66))];both(lambda r,bk:[r.ink([(x,.9),(x+.03,1)],.9,-.3,.3) for x in np.arange(.05,1,.12)])
    elif kind=='bikini':  # top simples de couro
        both(lambda r,bk:(r.fill(sk).round(.34).grain(.02),muscles(r,bk,True,.8)));both(lambda r,bk:(r.poly([(-.02,.20),(.2,.12),(.5,.20),(.8,.12),(1.02,.20),(1.02,.44),(.5,.46),(-.02,.44)],a,.2),r.line([(.2,.14),(.3,-.02)],2,a),r.line([(.8,.14),(.7,-.02)],2,a)));F.ink([(.5,.2),(.5,.45)],1,-.4);F.line([(0,.44),(.5,.455),(1,.44)],1.2,b)
    elif kind in('tunic','shirt','tee'):
        cloth(a);collar(F,b if kind=='tunic' else a*.8,sk,.17 if kind=='tunic' else .10)
        if kind=='shirt':F.ink([(.5,.1),(.5,.8)],1,-.4,.3);[F.ell(.53,z,.016,.012,(230,224,200)) for z in(.2,.33,.46,.59)];F.poly([(.14,.24),(.34,.24),(.34,.38),(.14,.38)],a*.95)
        if kind=='tunic':F.line([(.5,.17),(.5,.34)],1.,b);[F.line([(.44,z),(.56,z+.03)],.6,b) for z in(.2,.26)]
        if fem:F.ink([(.15,.40),(.5,.36),(.85,.40)],1.4,-.2,1.2)
    elif kind=='tank':
        both(lambda r,bk:(r.fill(sk).round(.3),muscles(r,bk,fem,.8)));both(lambda r,bk:(r.poly([(.18,-.02),(.32,-.02),(.38,.18),(.62,.18),(.68,-.02),(.82,-.02),(.86,.22),(1.02,.32),(1.02,1.02),(-.02,1.02),(-.02,.32),(.14,.22)],a,.15)));both(lambda r,bk:r.folds(.05).round(.16));F.ink([(.12,.40),(.5,.37),(.88,.40)],1.5,-.28,1);F.line([(.3,.5),(.5,.47)],.8,b)
    elif kind=='vest':  # colete aberto sobre camisa
        cloth(b);collar(F,b*.85,sk,.10);both(lambda r,bk:r.poly([(-.02,-.02),(.30,-.02),(.40,.30),(.42,.84),(-.02,.84)],a) if not bk else r.fill(a).folds(.1).round(.3));F.poly([(1.02,-.02),(.70,-.02),(.60,.30),(.58,.84),(1.02,.84)],a);F.noise(7,3,.08);F.ell(.37,.5,.02,.015,'gold');F.ell(.37,.62,.02,.015,'gold')
    elif kind in('jacket','coat','suit'):
        cloth(a,.10);F.poly([(.34,-.02),(.66,-.02),(.58,.5 if kind!='suit' else .44),(.5,.60),(.42,.5)],b,.15);F.noise(5,3,.05);F.poly([(.34,-.02),(.44,-.02),(.40,.10),(.5,.15),(.60,.10),(.56,-.02),(.66,-.02),(.60,.14),(.5,.19),(.40,.14)],b*1.0,0,.25)
        F.poly([(.46,-.02),(.54,-.02),(.52,.07),(.48,.07)],sk,0,.1)
        for q in(-1,1):F.poly([(.5+q*.17,-.02),(.5+q*.28,.12),(.5+q*.22,.19),(.5+q*.25,.25),(.5+q*.06,.55),(.5+q*.11,.3)],a*1.13,.1,.45)
        F.ink([(.5,.57),(.5,1)],1.1,-.45,.3);B.ink([(.5,.2),(.5,1)],.9,-.25,.4)
        if kind=='suit':F.poly([(.47,.09),(.53,.09),(.535,.42),(.5,.47),(.465,.42)],s.get('tie','dred'),0,.3);F.line([(.15,.27),(.28,.25)],1,'white')
        if kind!='suit':[F.ell(.40,z,.018,.014,'gold') for z in(.62,.72)];F.rect(.10,.60,.30,.64,a*.8);F.rect(.70,.60,.90,.64,a*.8)
    elif kind=='uniform':
        cloth(a,.09);F.poly([(.33,-.02),(.67,-.02),(.62,.10),(.38,.10)],b);F.ink([(.5,.1),(.5,1)],1,-.4,.3);[F.ell(.5,z,.022,.017,'gold') for z in np.arange(.17,.8,.11)]
        for q in(-1,1):F.rect(.5+q*.25-.10,.28,.5+q*.25+.10,.40,a*.93);F.ink([(.5+q*.15,.31),(.5+q*.35,.31)],.7,-.3,.3)
        F.line([(.16,.24),(.32,.24)],1.5,'red');F.ell(.24,.265,.02,.02,'gold')
    elif kind=='napoleon':
        cloth(a,.08);F.poly([(.26,.02),(.74,.02),(.62,.74),(.38,.74)],b,0,.4);[(F.line([(.3+.02*i,.10+i*.1),(.7-.02*i,.10+i*.1)],.9,'gold'),F.ell(.31+.015*i,.10+i*.1,.02,.016,'gold'),F.ell(.69-.015*i,.10+i*.1,.02,.016,'gold')) for i in range(6)];F.band(-.02,.04,'gold')
    elif kind=='robe':
        cloth(a,.12);F.poly([(.30,-.02),(.70,-.02),(.50,.26)],sk,.15,.2);F.poly([(.22,-.02),(.34,-.02),(.70,.62),(.60,.72)],b,0,.35);F.poly([(.78,-.02),(.66,-.02),(.47,.28),(.52,.36)],b,0,.35);B.line([(.3,0),(.5,.05),(.7,0)],2.2,b)
    elif kind=='gown':
        cloth(a,.09);F.poly([(.22,-.02),(.78,-.02),(.66,.14),(.5,.17),(.34,.14)],sk,.15,.2);F.line([(.20,0),(.34,.15),(.5,.18),(.66,.15),(.80,0)],1.6,b);F.ink([(.14,.40),(.5,.37),(.86,.40)],1.4,-.25,1);F.line([(.5,.2),(.5,.9)],1.3,b);[F.line([(.4,z),(.6,z+.05)],.6,b) for z in(.45,.55,.65)]
    elif kind=='plate':
        both(lambda r,bk:(r.fill(a).round(.38).vgrad(.15,-.2).grain(.04)));F.blob(.33,.25,.12,.10,.45,2);F.blob(.67,.25,.10,.09,.25,2);F.ink([(.5,.05),(.5,.60)],1.4,.38);[F.ink([(.10,.42+i*.10),(.5,.46+i*.10),(.90,.42+i*.10)],1.,-.45,.35) for i in range(4)];F.line([(.15,.05),(.5,.14),(.85,.05)],1.6,b);F.line([(.03,.40),(.5,.44),(.97,.40)],1.1,b);B.ink([(.5,.05),(.5,.9)],1.1,-.3);[B.ink([(.1,z),(.9,z)],.9,-.35,.35) for z in(.42,.54,.66)];B.blob(.35,.24,.14,.1,.3,2)
    elif kind=='cuirass':  # couraca musculada greco-romana
        both(lambda r,bk:(r.fill(a).round(.36).vgrad(.14,-.16).grain(.04),muscles(r,bk,fem,1.1)));F.blob(.32,.22,.11,.07,.4,1.4);both(lambda r,bk:(r.line([(.28,0),(.5,.07),(.72,0)],1.7,b),r.band(.80,.84,b)))
    elif kind=='mail':
        both(lambda r,bk:r.fill(a).round(.34).vgrad(.1,-.12));both(lambda r,bk:[r.ink([(0,z),(1,z)],.5,-.35,.1) for z in np.arange(.03,1,.045)]);both(lambda r,bk:r.grain(.16));F.poly([(.22,-.02),(.78,-.02),(.74,1.02),(.26,1.02)],b,.1);F.ink([(.4,.3),(.37,1)],1.2,-.2,.8);F.ink([(.62,.3),(.66,1)],1.2,-.2,.8);B.poly([(.22,-.02),(.78,-.02),(.78,1.02),(.22,1.02)],b,.1)
    elif kind=='leather':
        both(lambda r,bk:(r.fill(a).noise(8,8,.09).round(.36).vgrad(.1,-.16)));F.line([(.5,.10),(.5,.84)],1.1,a*.45);[F.line([(.44,z),(.56,z+.045)],.7,b) for z in np.arange(.14,.78,.09)];[F.ell(.5+q*x,.44,.016,.013,b) for q in(-1,1) for x in(.14,.24,.34)];F.ink([(.06,.42),(.94,.42)],1.3,-.35,.4);collar(F,a*.7,sk,.12);B.ink([(.06,.42),(.94,.42)],1.3,-.35,.4);F.blob(.32,.22,.12,.08,.2,2)
    elif kind=='suit2':  # traje colante de heroi
        both(lambda r,bk:(r.fill(a).round(.34).vgrad(.08,-.14).grain(.02),muscles(r,bk,fem,.75)))
        both(lambda r,bk:(r.poly([(-.02,.30),(.16,.44),(.20,1.02),(-.02,1.02)],b,.15,.3),r.poly([(1.02,.30),(.84,.44),(.80,1.02),(1.02,1.02)],b,.15,.3)))
        if fem:F.ink([(.15,.40),(.5,.37),(.85,.40)],1.4,-.25,1)
    elif kind=='power':  # armadura futurista em placas
        both(lambda r,bk:(r.fill(a).round(.34).vgrad(.14,-.2).grain(.03)))
        F.poly([(.06,.06),(.46,.10),(.46,.38),(.16,.42),(.04,.30)],a*1.12);F.poly([(.94,.06),(.54,.10),(.54,.38),(.84,.42),(.96,.30)],a*1.12);F.blob(.26,.18,.10,.06,.35,1.2);F.blob(.70,.18,.08,.05,.22,1.2)
        F.poly([(.30,.46),(.70,.46),(.64,.78),(.36,.78)],b);[F.ink([(.34,z),(.66,z)],.9,-.4,.3) for z in(.54,.62,.70)];F.poly([(.03,.48),(.25,.50),(.30,.78),(.08,.78)],a*.9);F.poly([(.97,.48),(.75,.50),(.70,.78),(.92,.78)],a*.9)
        B.poly([(.14,.08),(.86,.08),(.74,.44),(.26,.44)],a*1.08);B.rect(.34,.50,.66,.78,b);B.ink([(.5,.08),(.5,.44)],1,-.4,.3)
    elif kind=='tactical':
        cloth(a,.1);both(lambda r,bk:r.poly([(.12,.10),(.30,-.02),(.38,.12),(.62,.12),(.70,-.02),(.88,.10),(.90,.74),(.10,.74)],b,.1));[F.rect(x,.50,x+.19,.70,b*1.22) for x in(.14,.405,.67)];F.rect(.16,.22,.40,.36,b*1.15);F.ink([(.5,.12),(.5,.48)],1,-.4,.3);B.rect(.28,.25,.72,.55,b*1.15);collar(F,a*.8,sk,.08)
    elif kind=='rock':both(lambda r,bk:(r.fill(a).noise(5,6,.15).grain(.1).round(.3),[r.ink(p,1.1,-.5,.35) for p in([(0,.2),(.3,.3),(.5,.1),(.8,.28),(1,.2)],[(.3,.3),(.35,.55),(.1,.7)],[(.35,.55),(.65,.5),(.8,.28)],[(.65,.5),(.7,.8),(.95,.7)],[(.35,.55),(.45,.9)])]))
    # detalhes
    e=s['emblem']
    if e:
        k,c=e;y=.27
        if k=='star':F.poly([(.5+.17*(1 if i%2==0 else .42)*np.sin(i*np.pi/5),y-.13*(1 if i%2==0 else .42)*np.cos(i*np.pi/5)) for i in range(10)],c,0,.3)
        elif k=='skull':F.ell(.5,.24,.20,.14,c);F.poly([(.38,.32),(.62,.32),(.60,.56),(.55,.48),(.53,.60),(.5,.48),(.47,.60),(.45,.48),(.40,.56)],c,0,.2);[F.ell(.5+q*.085,.26,.06,.045,(20,20,22)) for q in(-1,1)]
        elif k=='bat':F.poly([(.14,.20),(.32,.24),(.42,.20),(.45,.15),(.5,.19),(.55,.15),(.58,.20),(.68,.24),(.86,.20),(.74,.38),(.60,.34),(.5,.42),(.40,.34),(.26,.38)],c,0,.2)
        elif k=='core':F.ell(.5,y,.13,.095,(70,90,110));F.ell(.5,y,.095,.07,c,.4);F.ell(.5,y,.05,.036,(255,255,255),.5)
        elif k=='cross':F.rect(.455,.14,.545,.52,c);F.rect(.33,.24,.67,.30,c)
        elif k=='eagle':F.poly([(.10,.14),(.34,.20),(.5,.14),(.66,.20),(.90,.14),(.76,.32),(.60,.33),(.5,.44),(.40,.33),(.24,.32)],c,0,.35)
        elif k=='spider':F.poly([(.5,.18),(.57,.24),(.5,.30),(.57,.38),(.43,.38),(.5,.30),(.43,.24)],c,0,.2)
        elif k=='stripe':F.line([(.80,-.02),(.72,.30)],2.4,c);F.line([(.72,-.02),(.64,.30)],.9,'white')
        elif k=='fleur':F.poly([(.5,.12),(.56,.26),(.70,.22),(.62,.36),(.56,.36),(.58,.46),(.42,.46),(.44,.36),(.38,.36),(.30,.22),(.44,.26)],c)
        elif k=='vstripes':[F.rect(.30+i*.1,.5,.35+i*.1,.86,c,.1) for i in range(5)]
        elif k=='x':F.line([(.1,.05),(.9,.7)],2,c);F.line([(.9,.05),(.1,.7)],2,c);F.ell(.5,.38,.07,.05,'steel');B.line([(.1,.05),(.9,.7)],2,c);B.line([(.9,.05),(.1,.7)],2,c)
        elif k=='checks':
            for r in(F,B):
                for i in range(6):
                    for j in range(7):
                        if (i+j)%2:r.rect(i/6,j/7*.86,(i+1)/6,(j+1)/7*.86,c,0)
                r.round(.3).folds(.05)
    if s['strap']:F.line([(.12,-.02),(.90,.74)],2.7,col(s['strap']));F.ink([(.15,-.02),(.93,.74)],.6,.3,.2);F.ell(.45,.30,.045,.035,'gold');B.line([(.88,-.02),(.10,.74)],2.7,col(s['strap']))
    if s['scarf']:c=s['scarf'];[r.poly([(.18,-.02),(.82,-.02),(.70,.13),(.5,.17),(.30,.13)],c,.1) for r in(F,B)];[F.ink([(.25,.03+i*.05),(.5,.07+i*.05),(.75,.03+i*.05)],.8,-.35,.3) for i in range(2)]
    # cintura: faixa na cor do jogador ou calca + cinto
    lc=col(s['legs'][1]) if s['legs'][0]!='bare' else a
    if kind in('bare','bikini','tank'):[r.rect(-.02,.80,1.02,1.02,lc if s['legs'][0]!='bare' else 'dbrown',.3) for r in(F,B)]
    if s['pc']=='sash':
        for r in(F,B):r.band(.86,1.02,lc,0);r.band(.625,.865,'pc',0);m=r.mask([(0,.625),(1,.625),(1,.865),(0,.865)]);[r.mul(m*r.mask([(x,.60),(x+.05,.89)],1.1,.4,'line'),-.34) for x in np.arange(.04,1,.13)];r.mul(m*r.mask([(0,.64),(1,.64)],1.6,.8,'line'),-.3)
    bc=s['belt']
    if bc:
        y0=.70 if s['pc']!='sash' else .545
        for r in(F,B):r.band(y0,y0+.07,bc,.45);r.ink([(0,y0+.02),(1,y0+.02)],.6,.25,.2)
        F.rect(.42,y0-.012,.58,y0+.082,s.get('buckle','gold'));F.rect(.46,y0+.015,.54,y0+.055,col(bc)*.6,.1)
def limbs(at,s):
    A,L,T=at['ARM'],at['LEG'],at['FOOT'];sk=col(s['skin']);kind,sc,gc=s['arms'];fem=s['fem']
    def skin(r,arm):
        r.fill(sk).grain(.025);u=np.linspace(0,1,r.w)[None,:,None];r.px[...]*=1.06-.26*u
        if arm:r.blob(.25,.22,.3,.10,.12*(.5 if fem else 1),2);r.ink([(0,.37),(1,.40)],1.2,-.22,1);r.blob(.3,.52,.3,.10,.08,2)
        else:r.blob(.1,.20,.4,.15,.08,3);r.ink([(0,.44),(.45,.47)],1.2,-.24,.8);r.blob(.05,.40,.25,.035,.14,1);r.blob(.9,.62,.25,.12,.08,2)
    skin(A,True);[A.ink([(x,.91),(x,1)],.5,-.35,.2) for x in(.2,.4,.6,.8)]
    E=.40;W=.80
    def sleeve(y,c):
        A.rect(-.05,-.05,1.05,y,c,.4);m=A.mask([(0,0),(1,0),(1,y),(0,y)]);n=Image.fromarray(at.rng.normal(0,1,(7,3)).astype(np.float32)).resize((A.w,A.h),Image.BICUBIC);A.mul(m,0);A.px[...]*=1+m*.10*np.asarray(n)[...,None];u=np.linspace(0,1,A.w)[None,:,None];A.px[...]*=1+m*(.06-.26*u)
    c=col(sc)
    if kind=='short':sleeve(.30,c);A.band(.285,.32,c*.7)
    elif kind=='long':sleeve(W,c);[A.ink([(0,z),(1,z+.03)],1,-.25,.6) for z in(.36,.42,.47)];A.band(W-.045,W,c*.75)
    elif kind=='armor':
        sleeve(W,c*.8);[A.rect(-.05,z,1.05,z+.115,c*1.05) for z in(.0,.13)];A.rect(-.05,.46,1.05,.78,c*1.05);A.blob(.3,.6,.15,.10,.4,1.2);A.blob(.3,.1,.2,.08,.3,1.2);A.band(.33,.43,c*.45)
    elif kind=='wraps':A.rect(-.05,.44,1.05,.82,c);[A.ink([(0,z),(1,z+.035)],.8,-.4,.3) for z in np.arange(.46,.82,.05)]
    elif kind=='bracer':A.rect(-.05,.50,1.05,.78,c);A.blob(.3,.6,.15,.08,.35,1);A.band(.50,.53,c*1.25);A.band(.75,.78,c*1.25)
    elif kind=='band':A.band(.20,.26,c)
    elif kind=='puff':sleeve(.27,c);[A.ink([(x,0),(x,.27)],1,-.3,.4) for x in(.2,.5,.8)];A.band(.25,.29,'white')
    elif kind=='bands':sleeve(W,c);[A.band(z,z+.05,col(gc) if gc else 'white') for z in(.12,.24,.52)]
    if gc and kind!='bands':
        A.rect(-.05,.70 if s.get('longglove') is None else s['longglove'],1.05,1.05,gc);A.band(.695,.735,col(gc)*1.2);[A.ink([(x,.91),(x,1)],.5,-.35,.2) for x in(.2,.4,.6,.8)]
    if s['pc']=='sleeve':
        A.rect(-.05,-.05,1.05,E-.02,'pc',0);m=A.mask([(0,0),(1,0),(1,E),(0,E)]);[A.mul(m*A.mask([(0,z),(1,z+.05)],1.3,.6,'line'),-.28) for z in(.08,.19,.30)];u=np.linspace(0,1,A.w)[None,:,None];A.px[...]*=1+m*(.12-.3*u);A.band(E-.055,E-.02,(110,110,110))
    # pernas
    k,lc,bh,bc=s['legs'];lc=col(lc);bc=col(bc);skin(L,False)
    if k!='bare':
        L.fill(lc);L.noise(4,6,.10);u=np.linspace(0,1,L.w)[None,:,None];L.px[...]*=1.06-.28*u;[L.ink([(0,z),(.8,z+.04)],1.1,-.22,.8) for z in(.06,.42,.48)];L.blob(.1,.40,.3,.05,.12,1)
        if k=='shorts':L.rect(-.05,.34,1.05,1.05,sk);L.blob(.05,.45,.25,.035,.1,1);L.band(.33,.36,lc*.7)
        if k=='stripe':L.rect(.44,-.02,.56,1.02,s.get('ls','gold'),.2)
        if k=='patch':L.rect(.1,.36,.55,.50,lc*.8)
        if k=='plate':[L.rect(-.05,a,1.05,b,lc*1.08) for a,b in((.02,.30),(.52,.92))];L.ell(.05,.42,.45,.075,lc*1.2);L.blob(.25,.15,.14,.10,.4,1.3);L.blob(.25,.68,.14,.12,.4,1.3);L.ink([(0,.33),(1,.33)],1.4,-.5,.4);L.ink([(0,.50),(1,.50)],1.4,-.5,.4)
        if k=='tights':L.blob(.2,.2,.2,.2,.14,3);L.blob(.3,.65,.2,.15,.14,2)
        if k=='check':[L.ink([(0,z),(1,z)],.5,-.35,.15) for z in np.arange(.05,1,.09)]
    if bh>0:
        y=1-bh;L.rect(-.05,y,1.05,1.05,bc);L.band(y,y+.05,bc*1.25);L.blob(.25,y+bh*.5,.14,bh*.3,.22,1.3);[L.ink([(0,z),(1,z+.03)],.9,-.3,.5) for z in(.86,.91)]
        if s.get('sandal'):
            L.rect(-.05,y,1.05,1.05,sk*.95,0);[L.line([(0,z),(1,z+(.05 if i%2 else -.05))],1.3,bc) for i,z in enumerate(np.arange(y+.02,1,.075))]
    T.fill(bc if bh>0 or s.get('shoes') else sk).vgrad(.16,-.28).grain(.03);T.band(.84,1.02,bc*.45 if bh>0 else sk*.7);T.blob(.3,.35,.2,.15,.25,1.3)
    if s.get('sandal'):T.fill(sk);[T.line([(0,z),(1,z)],1.6,bc) for z in(.2,.5)];T.band(.84,1.02,bc*.7)
def extras(at,s):
    if s['cape']:
        c=s['cape'];r=at['CAPE'];r.fill('pc' if s['pc']=='cape' else c[0]);r.noise(9,2,.15).noise(16,2,.06).vgrad(.08,-.18);[r.ink([(x,.1),(.5+(x-.5)*1.08,1)],1.6,-.25,1) for x in(.15,.34,.52,.70,.87)]
        if c[1]:r.line([(.02,.01),(.02,.98),(.98,.98),(.98,.01)],1.8,c[1]);
        if c[2]=='tatter':
            a=at.al[r.sl];h=int(r.h*.85);n=8
            for i in range(n):x0=int(i*r.w/n);x1=int((i+1)*r.w/n);d=at.rng.integers(0,int(r.h*.14));a[r.h-d:,x0:x1]=0
        elif c[2]=='checks':
            for i in range(6):
                for j in range(8):
                    if (i+j)%2:r.rect(i/6,j/8,(i+1)/6,(j+1)/8,(34,40,40),0)
        elif c[2]=='star':r.ell(.5,.4,.2,.15,c[1] or 'gold');r.ell(.5,.4,.13,.10,c[0])
        elif c[2]=='feather':[r.ink([(x,z),(x+.06,z+.06),(x+.12,z)],.9,-.45,.2) for z in np.arange(.1,1,.1) for x in np.arange(0,1,.125)]
        elif c[2]=='wings':r.poly([(.48,.2),(.1,.35),(.2,.42),(.14,.5),(.3,.52),(.48,.45)],'white');r.poly([(.52,.2),(.9,.35),(.8,.42),(.86,.5),(.7,.52),(.52,.45)],(60,90,160))
    if s['skirt']:
        k,ln,c,t=s['skirt'];r=at['SKIRT'];r.fill('pc' if s['pc']=='skirt' else c);r.noise(14,2,.10).vgrad(.1,-.2);t=col(t) if t else col(c)*.6
        n=14 if k in('pleat','kilt') else 9
        [r.ink([(x,0 if k!='robe' else .1),(x,1)],1.1 if k=='pleat' else 1.5,-.32,.5) for x in np.linspace(0.03,.97,n)]
        if k=='strips':
            for x in np.linspace(0,1,11):r.ink([(x,.15),(x,1)],1.1,-.65,.1)
            [r.ell(x,.82,.022,.05,t) for x in np.linspace(.05,.95,10)]
        elif k=='fur':r.grain(.08);a=at.al[r.sl];[a.__setitem__((slice(r.h-int(at.rng.integers(0,int(r.h*.2))),None),slice(int(i*r.w/16),int((i+1)*r.w/16))),0) for i in range(16)]
        elif k=='coat':r.rect(.465,-.02,.535,1.02,s.get('inner',(40,36,36)),.5);r.line([(.45,0),(.45,1)],.9,t);r.line([(.55,0),(.55,1)],.9,t);r.band(.93,1.02,t,.2)
        elif k=='plate':[r.band(z,z+.22,col(c)*1.05) for z in(.05,.33,.62)];r.noise(8,1,.1)
        elif k=='tabard':r.rect(-.02,-.02,.30,1.02,s.get('inner',(90,80,74)),.3);r.rect(.70,-.02,1.02,1.02,s.get('inner',(90,80,74)),.3)
        else:r.band(.88,1.02,t,.3)
        if s['pc']=='sash':
            v=.045/(.585-ln);r.band(-.02,v,'pc',.1);[r.ink([(x,0),(x+.02,v)],.8,-.3,.3) for x in np.arange(0,1,.07)]
        r.px[...]*=(1-.22*np.abs(np.cos(np.linspace(0,2*np.pi,r.w)))**4)[None,:,None]
    if s['hat']:
        k,c,b=s['hat'];r=at['HAT'];r.fill('pc' if s['pc']=='hat' else c).noise(6,4,.07).vgrad(.14,-.2)
        # metade de cima: copa; metade de baixo: aba
        r.band(.34,.48,'pc' if s['pc']=='hatband' else b);r.rect(-.02,.52,1.02,1.02,col(c if s['pc']!='hat' else 'pc')*.92,.3);r.noise(8,2,.06)
        if k=='helmet':r.blob(.35,.15,.1,.12,.5,1.2);r.ink([(.5,0),(.5,.5)],1.6,.4)
        if k=='leaf':[r.ell(x,.42,.05,.05,'green') for x in(.1,.3,.5,.7,.9)]
    if s['shield']:
        k,c,b=s['shield'];r=at['SHIELD'];r.fill(c);
        if k=='round':r.noise(5,5,.06);r.ell(.5,.5,.5,.5,b);r.ell(.5,.5,.42,.42,c);r.blob(.36,.32,.2,.16,.28,2);r.ell(.5,.5,.13,.13,b);r.blob(.46,.45,.05,.05,.7,.5)
        if k=='star':
            for q,cc in((.5,'red'),(.40,'white'),(.30,'red'),(.20,'blue')):r.ell(.5,.5,q,q,cc)
            r.poly([(.5+.19*(1 if i%2==0 else .42)*np.sin(i*np.pi/5),.5-.19*(1 if i%2==0 else .42)*np.cos(i*np.pi/5)) for i in range(10)],'white',0,.2);r.blob(.36,.30,.2,.14,.3,2)
        if k=='kite':
            at.al[r.sl]=0;p=[(.04,.06),(.5,0),(.96,.06),(.94,.5),(.5,1),(.06,.5)];shape(at,r,p,b);m=r.mask([(.12,.12),(.5,.07),(.88,.12),(.86,.48),(.5,.9),(.14,.48)]);r.put(m,c);r.ell(.5,.4,.15,.15,b);r.blob(.34,.28,.14,.2,.25,2)
    if s['pack']:
        k,c,b=s['pack'];r=at['SHIELD'] if not s['shield'] else at['HAT'];r.fill(c).noise(4,4,.07).vgrad(.12,-.2);r.band(.18,.28,b);r.band(.62,.72,b)
        if k=='jet':r.rect(.42,0,.58,1,col(b)*.8);r.ell(.25,.88,.14,.09,(40,30,26));r.ell(.75,.88,.14,.09,(40,30,26));r.blob(.22,.4,.08,.3,.5,1.3)
    if s['wings']:
        r=at.cut('MISC');c=col(s['wings']);shape(at,r,[(.02,.55),(.12,.10),(.45,.02),(.98,.10),(.86,.34),(.90,.50),(.74,.56),(.76,.74),(.58,.72),(.55,.92),(.38,.82),(.2,.95),(.05,.8)],c,.3);[r.ink([(.15+i*.03,.25+i*.07),(.9-i*.12,.25+i*.15)],.6,-.35,.2) for i in range(5)]
    weapon(at,s)
def weapon(at,s):
    k=s['wskin'];r=at.cut('WEAPON');r.fill((90,80,70));st,gd,wd,bk=col('steel'),col('gold'),col('brown'),col((52,52,58));c=col(s['wcol']) if s['wcol'] else None
    S=lambda p,cc,e=.4:shape(at,r,p,cc,e);LN=lambda p,w,cc:sl(at,r,p,w,cc)
    def blade(x0,x1,h,cc=st,guard=gd,g=.34,grip=wd,tip=.05,y=.5):
        S([(x0,y-h),(x1-tip,y-h),(x1,y),(x1-tip,y+h),(x0,y+h)],cc,.3);r.ink([(x0,y-h*.45),(x1-tip,y-h*.45)],1,.35,.2);r.ink([(x0,y+h*.5),(x1-tip,y+h*.5)],1,-.25,.2);LN([(.02,y),(x0,y)],2.2,grip);[r.ink([(a,y-.1),(a+.01,y+.1)],.6,-.5,.1) for a in np.arange(.03,x0-.01,.022)];S([(x0-.018,y-g),(x0+.018,y-g),(x0+.018,y+g),(x0-.018,y+g)],guard);S([(.0,y-.11),(.03,y-.11),(.03,y+.11),(0,y+.11)],guard)
    if k=='sword':blade(.17,1,.13,c if c is not None else st)
    elif k=='broad':blade(.17,1,.20,c if c is not None else st,g=.42)
    elif k=='gladius':blade(.24,1,.2,c if c is not None else st,g=.25,tip=.12)
    elif k=='rapier':blade(.15,1,.07,g=.30);S([(.10,.15),(.17,.12),(.17,.88),(.10,.85)],st)
    elif k=='katana':
        S([(.20,.42),(.6,.34),(.95,.42),(1,.56),(.95,.58),(.6,.52),(.20,.60)],c if c is not None else st,.2);r.ink([(.2,.55),(.6,.48),(.97,.56)],.8,.4,.2);LN([(.02,.55),(.20,.51)],2.4,bk);[r.ink([(a,.42),(a+.015,.62)],.7,1.2,.1) for a in np.arange(.03,.18,.03)];S([(.185,.28),(.21,.28),(.21,.74),(.185,.74)],gd)
    elif k=='cutlass':
        S([(.20,.35),(.6,.22),(.9,.18),(1,.30),(.9,.46),(.6,.56),(.20,.62)],c if c is not None else st,.3);r.ink([(.2,.45),(.9,.27)],1,.35,.2);LN([(.03,.5),(.2,.5)],2.2,wd);S([(.03,.5),(.05,.86),(.20,.86),(.20,.72),(.09,.72)],gd)
    elif k=='great':blade(.20,1,.24,c if c is not None else st,guard=col('dsteel'),g=.46,tip=.07)
    elif k=='buster':S([(.20,.12),(.93,.12),(1,.60),(.96,.88),(.20,.88)],st,.3);r.ink([(.2,.66),(.97,.66)],1,.45,.2);r.ink([(.2,.30),(.93,.30)],1.4,-.25,.4);LN([(.0,.5),(.20,.5)],2.8,bk);S([(.18,.08),(.225,.08),(.225,.92),(.18,.92)],gd);[r.ell(x,.3,.014,.07,(40,40,44)) for x in(.27,.32)]
    elif k=='slab':S([(.20,.10),(.90,.10),(1,.5),(.90,.90),(.20,.90)],col((92,94,100)),.4);r.grain(.1);r.ink([(.2,.5),(.97,.5)],1,.3,.3);LN([(0,.5),(.2,.5)],2.6,bk);S([(.17,.12),(.21,.12),(.21,.88),(.17,.88)],st)
    elif k=='knife':blade(.34,1,.24,c if c is not None else st,guard=col('dsteel'),g=.36,tip=.2)
    elif k=='khopesh':S([(.25,.44),(.5,.44),(.62,.10),(.86,.04),(1,.30),(.9,.30),(.78,.28),(.66,.62),(.5,.60),(.25,.60)],gd,.3);LN([(.02,.52),(.25,.52)],2.4,wd)
    elif k=='saber':
        LN([(.02,.5),(.18,.5)],3,st);[r.ink([(x,.35),(x,.65)],.8,-.5,.15) for x in(.06,.10,.14)];c={'green':(96,255,96),'blue':(70,150,255),'sky':(110,200,255),'white':(240,250,255)}.get(s['wcol'],c);m=r.mask([(.19,.5),(.98,.5)],6.,0,'line');r.put(m,c);at.solid(r,m);r.line([(.20,.5),(.97,.5)],1.3,(255,255,255),.5)
    elif k=='club':S([(0,.38),(.5,.28),(.8,.06),(.97,.12),(1,.5),(.97,.88),(.8,.94),(.5,.72),(0,.62)],wd);r.noise(3,5,.14);[r.ell(x,y,.015,.07,'bone') for x,y in((.75,.3),(.85,.6),(.92,.3),(.78,.75))]
    elif k in('hammer','axe','pick'):
        LN([(.0,.5),(.96,.5)],2.2,wd);[r.ink([(x,.4),(x+.02,.6)],.7,-.4,.1) for x in np.arange(.03,.2,.03)]
        if k=='axe':S([(.74,.44),(.80,.02),(.97,.0),(.99,.44),(.99,.56),(.92,.66),(.78,.60)],c if c is not None else st);r.ink([(.81,.07),(.96,.05)],1,.6,.2)
        else:S([(.76,.02),(1,.02),(1,.98),(.76,.98)],c if c is not None else st);r.blob(.84,.3,.05,.2,.4,.7);r.ink([(.78,.15),(.98,.15)],.8,-.3,.2);r.ink([(.78,.85),(.98,.85)],.8,-.3,.2)
    elif k in('spear','staff','orbstaff','bo','lance','trident','keystaff'):
        LN([(.0,.5),(.99 if k=='bo' else .90,.5)],1.6 if k!='lance' else 2.6,c if c is not None else wd)
        if k=='spear':S([(.84,.44),(.90,.24),(1,.5),(.90,.76),(.84,.56)],st);[r.ink([(x,.42),(x,.58)],1,.6,.1) for x in(.80,.82)]
        if k=='lance':S([(.86,.40),(.90,.2),(1,.5),(.90,.8),(.86,.6)],st)
        if k=='staff':S([(.86,.44),(.91,.08),(.97,.10),(1,.4),(.97,.80),(.91,.86),(.94,.6),(.95,.4),(.92,.3)],c if c is not None else wd)
        if k=='orbstaff':S([(.86,.3),(.90,.06),(.99,.06),(1,.3),(1,.7),(.99,.94),(.90,.94),(.86,.7)],gd);r.ell(.94,.5,.035,.26,s.get('orb',(200,40,60)),.2);r.ell(.93,.4,.012,.08,(255,240,240),.2)
        if k=='bo':[r.ink([(x,.4),(x,.6)],1.4,.7,.1) for x in(.03,.06,.94,.97)]
    elif k in('rifle','musket','lever','smg','laser','shotgun','sniper'):
        if k in('musket','lever','sniper'):
            S([(.0,.46),(.20,.36),(.34,.34),(.70,.34),(.70,.50),(.36,.56),(.22,.62),(.02,.90)],wd);r.noise(5,2,.08);LN([(.34,.33),(.99,.33)],1.3,bk*1.3);S([(.24,.28),(.38,.26),(.38,.50),(.25,.52)],bk*1.5);LN([(.27,.62),(.31,.72),(.35,.56)],.6,bk)
            if k=='sniper':LN([(.24,.12),(.46,.12)],2,bk)
        elif k=='laser':
            cc=c if c is not None else col('steel');S([(.02,.30),(.30,.18),(.72,.18),(.78,.32),(.78,.56),(.40,.62),(.34,.95),(.26,.95),(.26,.62),(.04,.74)],cc);LN([(.76,.40),(.98,.40)],2.2,bk);r.rect(.36,.28,.66,.40,s.get('orb',(90,210,240)),.3);r.ink([(.05,.35),(.7,.24)],.8,.4,.2)
        else:
            S([(.0,.28),(.22,.26),(.22,.52),(.02,.74)],bk*1.15);S([(.20,.22),(.58,.22),(.58,.52),(.20,.52)],bk*1.4);S([(.40,.50),(.48,.50),(.53,.98),(.44,.98)],bk*1.1);S([(.26,.50),(.31,.50),(.29,.84),(.23,.84)],bk);S([(.58,.26),(.78,.26),(.78,.46),(.58,.46)],wd if k=='shotgun' else bk*1.2);LN([(.76,.34),(.98,.34)],1.3,bk*1.2);LN([(.3,.12),(.48,.12)],1.2,bk);r.ink([(.2,.28),(.76,.28)],.8,.4,.2)
    elif k in('pistol','revolver','flint','ray','bigpistol'):
        cc=c if c is not None else (col('dsteel') if k!='flint' else wd)
        if k=='revolver':S([(.24,.18),(.98,.20),(.98,.40),(.55,.42),(.52,.58),(.26,.58)],col('steel'));S([(.06,.98),(.16,.30),(.34,.34),(.28,.98)],wd);r.ell(.42,.38,.09,.17,col('dsteel'));r.ink([(.3,.25),(.95,.27)],.9,.4,.2)
        elif k=='flint':S([(.18,.34),(.6,.26),(.98,.26),(.98,.44),(.5,.54),(.3,.98),(.10,.98),(.16,.6)],wd);LN([(.4,.24),(.98,.24)],1.6,col('steel'));S([(.30,.1),(.40,.1),(.42,.4),(.32,.4)],col('gold'))
        elif k=='ray':S([(.20,.16),(.72,.14),(.98,.28),(.98,.42),(.72,.54),(.36,.56),(.30,.98),(.10,.98),(.16,.5)],cc);r.rect(.40,.24,.80,.38,s.get('orb',(90,210,240)),.3)
        else:S([(.12,.16),(.98,.16),(.98,.46),(.36,.50),(.30,.98),(.08,.98),(.14,.5)],cc);r.ink([(.15,.24),(.95,.24)],1,.45,.2);r.ink([(.15,.40),(.95,.40)],.8,-.4,.2);S([(.10,.56),(.30,.56),(.28,.98),(.08,.98)],col('dbrown'))
    elif k=='crossbow':S([(.0,.40),(.3,.38),(.92,.40),(.92,.58),(.35,.62),(.05,.85)],wd);LN([(.82,.02),(.90,.5),(.82,.98)],1.8,st);LN([(.82,.03),(.45,.45),(.82,.97)],.6,'bone');LN([(.4,.36),(1,.36)],.9,st)
    elif k in('bow','recurve'):
        cc=c if c is not None else wd
        p=[(.01,.10),(.06,.04),(.18,.36),(.34,.80),(.44,.90),(.5,.84),(.56,.90),(.66,.80),(.82,.36),(.94,.04),(.99,.10)] if k=='recurve' else [(.01,.06),(.15,.45),(.32,.76),(.5,.88),(.68,.76),(.85,.45),(.99,.06)]
        LN(p,2.2,cc);r.ink(p,.8,.3,.2);LN([(.02,.06),(.98,.06)],.55,(232,226,206));S([(.45,.74),(.55,.74),(.55,.98),(.45,.98)],col('dbrown'))
        r.px[...]=r.px[::-1] if False else r.px
    elif k=='sling':LN([(.02,.5),(.5,.5)],2.6,wd);LN([(.5,.5),(.7,.1),(.95,.06)],2,wd);LN([(.5,.5),(.7,.9),(.95,.94)],2,wd);LN([(.93,.1),(.75,.5),(.93,.9)],.7,'dred')
    elif k=='fan':S([(.0,.45),(.5,.0),(.85,.05),(1,.5),(.85,.95),(.5,1),(0,.55)],c if c is not None else st);[r.ink([(.02,.5),(.5+.45*np.cos(t),.5+.48*np.sin(t))],.7,-.5,.15) for t in np.linspace(-1.5,1.5,7)]
    elif k=='claws':[S([(.0,y-.05),(.85,y-.07),(1,y+.02),(.85,y+.05),(0,y+.05)],c if c is not None else 'silver') for y in(.16,.5,.84)]
    elif k=='cannon':S([(0,.1),(.72,.1),(.72,.9),(0,.9)],c if c is not None else col('blue'));S([(.72,.0),(1,.0),(1,1),(.72,1)],col('steel'));r.ell(.86,.5,.06,.22,s.get('orb',(120,230,250)),.3)
    elif k=='palm':S([(0,.5),(.5,0),(1,.5),(.5,1)],col((150,225,250)),0);r.ell(.5,.5,.25,.25,(255,255,255),.6)
    elif k=='batarang':S([(.0,.55),(.3,.05),(.42,.35),(.5,.25),(.58,.35),(.7,.05),(1,.55),(.75,.5),(.62,.75),(.5,.6),(.38,.75),(.25,.5)],bk*1.2)
    elif k=='wrench':LN([(.05,.5),(.8,.5)],3,st);S([(.74,.2),(1,.0),(.95,.36),(.86,.5),(.95,.64),(1,1),(.74,.8)],st)
