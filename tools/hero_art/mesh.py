"""Corpo, acessorios, esqueleto e poses dos herois, na escala das unidades originais (altura 1, frente +Y, direita +X)."""
import numpy as np
from .paint import REG,SIZE
PI=np.pi
def uvr(name,u,v):
    x0,y0,x1,y1=REG[name];m=.6
    return ((x0+m+(x1-x0-2*m)*min(1,max(0,u)))/SIZE,(y0+m+(y1-y0-2*m)*min(1,max(0,v)))/SIZE)
class Mesh:
    def __init__(s):s.P=[];s.UV=[];s.W=[];s.G=[];s.T=[];s.PC=[];s.key={};s.grp=0
    def v(s,p,uv,w):
        p=tuple(float(x) for x in p);k=(s.grp,tuple(round(x,5) for x in p),tuple(round(x,5) for x in uv))
        if k not in s.key:s.key[k]=len(s.P);s.P.append(p);s.UV.append(uv);s.W.append(w);s.G.append((s.grp,k[1]))
        return s.key[k]
    def t(s,a,b,c,pc=False):
        if len({a,b,c})==3 and len({s.G[a],s.G[b],s.G[c]})==3:s.T.append((a,b,c));s.PC.append(pc)
    def q(s,a,b,c,d,pc=False):s.t(a,b,c,pc);s.t(a,c,d,pc)
    def tube(s,rings,uv,n=6,phase=0,pc=(),top=None,bot=None):
        """rings de baixo para cima: (centro xyz, rx, ry, pesos); uv(anel,angulo,meio)->(u,v)"""
        ang=[phase+i*2*PI/n for i in range(n)];P=[[(c[0]+rx*np.cos(a),c[1]+ry*np.sin(a),c[2]) for a in ang] for c,rx,ry,w in rings]
        for r in range(len(rings)-1):
            for i in range(n):
                j=(i+1)%n;mid=ang[i]+PI/n;V=lambda rr,k:s.v(P[rr][k],uv(rr,ang[k],mid),rings[rr][3]);s.q(V(r,i),V(r,j),V(r+1,j),V(r+1,i),r in pc)
        for cap,r in((top,len(rings)-1),(bot,0)):
            if cap is None:continue
            for i in range(n):
                j=(i+1)%n;mid=ang[i]+PI/n;a,b=(s.v(P[r][k],uv(r,ang[k],mid),rings[r][3]) for k in(i,j));c=s.v(cap[0],uv(cap[1],mid,mid),rings[r][3])
                s.t(a,b,c,(r if cap is top else -1) in pc) if cap is top else s.t(b,a,c)
    def sheet(s,G,uv,w,double=True,pc=False):
        """grade G[linha][coluna], frente voltada para +normal de (coluna x linha)"""
        for side in((0,1) if double else (0,)):
            s.grp+=1
            for r in range(len(G)-1):
                for c in range(len(G[0])-1):
                    V=lambda a,b:s.v(G[a][b],uv(a,b),w(a,b));k=[V(r,c),V(r+1,c),V(r+1,c+1),V(r,c+1)];s.q(*(k if side==0 else k[::-1]),pc)
def B(b):return {b:1.}
def build(s):
    m=Mesh();fem=s['fem'];k=s['build'];wide={'m':1,'muscle':1.15,'slim':.92,'f':.84,'giant':1.24,'child':.84,'armor':1.13,'farmor':.92}[k];deep={'m':1,'muscle':1.15,'slim':.92,'f':.92,'giant':1.25,'child':.9,'armor':1.18,'farmor':1.02}[k]
    limb={'m':1,'muscle':1.26,'slim':.9,'f':.80,'giant':1.38,'child':.84,'armor':1.25,'farmor':.95}[k];pcs=s['pc']
    hip=1.0 if not fem else 1.16;waist=1.0 if not fem else .94
    # torso
    m.grp+=1;R=[((0,0,.452),.074*hip,.058,B('pelvis')),((0,-.004,.505),.090*hip*(wide**.4),.068*deep**.5,B('pelvis')),((0,0,.585),.080*waist*wide**.8,.058*deep**.7,{'pelvis':.5,'chest':.5}),
       ((0,.008 if not fem else .014,.685),.114*wide,(.074 if not fem else .079)*deep,B('chest')),((0,-.004,.757),.126*wide,.058*deep,B('chest')),((0,-.006,.802),.046*wide**.5,.040,B('chest'))]
    z0,z1=.452,.802
    def uv(r,a,mid):
        front=np.sin(mid)>=0;z=R[r][0][2] if r<len(R) else z0;u=.5-.5*np.cos(a);u=u if front else 1-u
        return uvr('TF' if front else 'TB',u,(z1-z)/(z1-z0))
    m.tube(R,uv,6,0,pc=(1,) if pcs=='sash' else (),bot=((0,0,.435),0))
    sx=.131*wide;s['_sx']=sx
    # bracos
    vs=[0,.07,.40,.78,.90,1.]
    for q,S in((1,'R'),(-1,'L')):
        m.grp+=1;u_,f_=B('ua'+S),B('fa'+S);pad=s['pads'];x=q*sx
        A=[((x+q*.004,.008,.428),.021*limb**.5,.028,f_),((x,.002,.483),.0185*limb,.020*limb,f_),((x,0,.565),.0285*limb,.029*limb,f_),((x,-.004,.617),.027*limb,.029*limb,{'ua'+S:.5,'fa'+S:.5}),((x+q*.002,0,.725),.041*limb,.044*limb,u_),((x-q*.014,-.002,.773),.026*limb,.030*limb,{'ua'+S:.5,'chest':.5})]
        va=[.97,.78,.55,.40,.08,0]
        m.tube(A,lambda r,a,mid:uvr('ARM',.5-.5*np.sin(a),va[r] if r<9 else 1),4,0,pc=(3,4) if pcs=='sleeve' else (),bot=((x+q*.004,.012,.398),0))
        if pad:
            m.grp+=1;c,sz=pad if isinstance(pad,tuple) else (pad,1);z=.735
            g=[((x+q*.010,0,.700),.052*limb**.6*sz,.058*limb**.5*sz,{'ua'+S:.6,'chest':.4}),((x+q*.002,0,.775),.040*limb**.6*sz,.044*limb**.5*sz,{'ua'+S:.4,'chest':.6})]
            reg=s['_padreg'];m.tube(g,lambda r,a,mid:uvr(reg[0],reg[1]+.05*np.cos(a),reg[2]+(.10 if r==0 else .0)),5,PI/2,pc=(0,1) if pcs=='pads' else (),top=((x-q*.008,0,.775+.030*sz),1))
    # pernas
    lx=.046*hip;lk=s['legs'][0]
    thick=1.1 if lk in('plate','baggy') else 1.
    hidden=s['skirt'] and s['skirt'][1]<.24
    for q,S in((1,'R'),(-1,'L')):
        m.grp+=1;th,sh=B('th'+S),B('sh'+S);x=q*lx;l=limb**.7*thick
        g=[((x+q*.006,-.004,.065),.0190*l,.0235*l,sh),((x+q*.006,-.013,.190),.0345*l,.040*l,sh),((x+q*.004,.005,.275),.0295*l*(.9 if s['skirt'] else 1),.036*l*(.88 if s['skirt'] else 1),{'th'+S:.5,'sh'+S:.5}),((x+q*.001,0,.475),.045*l*(1.06 if fem else 1)*(.86 if s['skirt'] else 1),.058*l**.7*(.84 if s['skirt'] else 1),{'th'+S:.75,'pelvis':.25})]
        va=[1.,.70,.47,0]
        if hidden:g=g[:3];
        m.tube(g,lambda r,a,mid:uvr('LEG',.5-.5*np.sin(a),va[r]),5,PI/2+PI/5,pc=(2,) if pcs=='pants' else ())
        m.grp+=1;X=x+q*.006;w=.0215*l;top=[(X-w,.020,.072),(X+w,.020,.072),(X+w*.9,-.030,.075),(X-w*.9,-.030,.075)];bot=[(X-w*.8,.078,.0),(X+w*1.2,.073,.0),(X+w,-.036,.0),(X-w,-.036,.0)];mid_=[(X-w*.8,.073,.019),(X+w*1.15,.068,.019)]
        F=lambda p,u,v:m.v(p,uvr('FOOT',u,v),B('ft'+S))
        m.q(F(mid_[1],1,.72),F(mid_[0],0,.72),F(top[0],.1,.05),F(top[1],.9,.05));m.q(F(bot[1],1,.98),F(bot[0],0,.98),F(mid_[0],0,.72),F(mid_[1],1,.72))
        m.t(F(bot[2],.0,.98),F(bot[1],1,.98),F(top[2],.1,.05));m.q(F(bot[1],1,.98),F(mid_[1],1,.72),F(top[1],.5,.05),F(top[2],.1,.05))
        m.t(F(bot[0],1,.98),F(bot[3],0,.98),F(top[3],.1,.05));m.q(F(mid_[0],1,.72),F(bot[0],1,.98),F(top[3],.1,.05),F(top[0],.5,.05));m.q(F(bot[3],0,.98),F(bot[2],1,.98),F(top[2],.9,.05),F(top[3],.1,.05))
    head(m,s);clothes(m,s);arms(m,s)
    return m
def head(m,s):
    H=B('head');m.grp+=1;big=1.10 if s['helm'] else 1.0;big*={'giant':1.0,'child':1.10}.get(s['build'],1.0)*(1.04 if s['fem'] else 1.06);jaw=.84 if s['fem'] else .96;cz=.800
    sc=lambda z:cz+(z-cz)*big
    R=[((0,-.008,.792),.032,.033,{'chest':.5,'head':.5}),((0,.006,sc(.826)),.040*big*jaw,.050*big*jaw**.5,H),((0,.004,sc(.872)),.051*big,.060*big,H),((0,.000,sc(.920)),.053*big,.063*big,H),((0,-.008,sc(.962)),.036*big,.046*big,H)]
    top=((0,-.010,sc(.974)),4);zt,zb=sc(.974),.792
    def uv(r,a,mid):
        z=R[r][0][2];v=(zt-z)/(zt-zb);d=np.degrees(mid)%360
        if 30<=d<=150:return uvr('FACE',.5-.5*np.cos(a)/np.cos(PI/6),v)
        A=(np.degrees(a)-150)%360;return uvr('HAIR',abs(A/240*2-1),v)
    m.tube(R,uv,6,PI/6,top=top)
    # nariz: o vertice frontal do anel do meio salta
    ny=.072*big+{'catface':.02,'bird':.04,'turian':.012,'pig':.014}.get(s['helm'][0] if s['helm'] else '',0)
    for i,p in enumerate(m.P):
        if m.G[i][0]==m.grp and abs(p[2]-sc(.872))<1e-4 and abs(p[0])<1e-4 and p[1]>0:m.P[i]=(0,ny,p[2]-.004);m.G[i]=(m.grp,('nose',))
    s['_hs']=(big,sc);hs=s['hs'];hv=lambda u,v:uvr('HAIR',u,v)
    cover=s['hat'] or s['helm'] or s['hood']
    def cap(grow=1.13,back=.845,front=.938,side=.885,toph=.985):
        m.grp+=1;n=6;ang=[PI/6+i*PI/3 for i in range(n)];low=[];mid=[]
        for a in ang:
            f=np.sin(a);z=front if f>.9 else side+.02 if f>.1 else side-.02 if f>-.9 else back
            low.append((.053*big*grow*np.cos(a),-.003+.063*big*grow*f,sc(z)));mid.append((.046*big*grow*np.cos(a),-.008+.054*big*grow*f,sc(.958)))
        t=(0,-.012,sc(toph))
        for i in range(n):
            j=(i+1)%n;u=lambda k:abs(((np.degrees(ang[k])-90)%360)/180-1);V=lambda p,k,v:m.v(p,hv(1-u(k),v),H)
            m.q(V(low[i],i,.50),V(low[j],j,.50),V(mid[j],j,.14),V(mid[i],i,.14));m.t(V(mid[i],i,.14),V(mid[j],j,.14),V(t,i,.0))
    def tail(pts,rad,w=None,n=4,pc=False):
        """mecha: pts de cima para baixo"""
        m.grp+=1;g=[((p[0],p[1],p[2]),r,r*.8,(w[i] if w else {'head':1.})) for i,(p,r) in enumerate(zip(pts,rad))][::-1];N=len(g)
        m.tube(g,lambda r,a,mid:hv(.5+.5*np.cos(a),.05+.55*(1-r/max(1,N-1))),n,PI/4,pc=tuple(range(N)) if pc else ())
    hc={'head':.4,'chest':.6};C_=B('chest')
    if hs not in('bald','buzz','mohawk') and not cover:cap(*((1.10,) if hs=='short' else (1.22,.80,.945,.86,1.0) if hs=='wild' else (1.16,.825,.938,.845) if hs=='bob' else (1.14,.835)))
    if hs in('long','wild') and not s['helm']:
        m.grp+=1;L=s['hl'];w=.060 if hs=='long' else .078;y=-.060*big;G=[[(-w*.9,y+.030,sc(.90)),(0,y-.014,sc(.905)),(w*.9,y+.030,sc(.90))],[(-w*1.1,y+.012,.80),(0,y-.030,.80),(w*1.1,y+.012,.80)],[(-w*.75,y-.004,.80-L),(0,y-.030,.795-L),(w*.75,y-.004,.80-L)]]
        m.sheet(G[::-1],lambda a,b:hv(b/2,[.62,.35,.1][a]),lambda a,b:[C_,hc,H][a])
    if hs in('pony','braid','topknot','twin','sidebraid') :
        L=s['hl']
        if hs=='pony':tail([(0,-.055,sc(.945)),(0,-.105,sc(.925)),(0,-.110,.82),(0,-.085,.80-L)],[.012,.026,.026,.006],[H,H,hc,C_])
        if hs=='braid':tail([(0,-.060,sc(.86)),(0,-.085,.77),(0,-.085,.80-L)],[.022,.018,.008],[H,hc,C_])
        if hs=='sidebraid':tail([(.045,-.02,sc(.85)),(.070,.060,.755),(.062,.085,.80-L)],[.020,.017,.008],[H,hc,C_])
        if hs=='topknot':tail([(0,-.03,sc(1.02)),(0,-.045,sc(1.0)),(0,-.03,sc(.96))],[.012,.026,.014])
        if hs=='twin':[tail([(q*.050,-.02,sc(.93)),(q*.085,-.03,sc(.89)),(q*.10,-.035,.80-L)],[.016,.022,.006],[H,H,hc]) for q in(-1,1)]
    if hs=='bun' and not cover:tail([(0,-.055,sc(.965)),(0,-.085,sc(.93)),(0,-.062,sc(.89))],[.010,.032,.012])
    if hs in('spiky','tall'):
        m.grp+=1
        K=[(.012,.038,.070,.018,.035,.034),(.036,.0,.060,.052,-.012,.036),(-.036,.005,.055,-.055,-.010,.036),(.018,-.042,.045,.030,-.065,.040),(-.022,-.040,.055,-.030,-.060,.040)] if hs=='spiky' else [(0,.018,.100,0,-.020,.046),(.014,-.022,.105,.006,-.030,.046),(-.016,-.020,.085,-.012,-.040,.046)]
        for x,y,h,dx,dy,r in K:
            m.grp+=1;z=sc(.935);a=[(x+r*np.cos(t),y+r*np.sin(t),z) for t in(PI/2,PI*7/6,PI*11/6)];tip=(x+dx,y+dy,z+h*.85)
            for i in range(3):m.t(m.v(a[i],hv(.2,.4),H),m.v(a[(i+1)%3],hv(.8,.4),H),m.v(tip,hv(.5,.02),H))
    if hs=='mohawk':
        m.grp+=1;G=[[(0,.058*big,sc(.94)),(0,0,sc(.968)),(0,-.065*big,sc(.92))],[(0,.065*big,sc(.985)),(0,0,sc(1.03)),(0,-.085*big,sc(.97))]];m.sheet(G,lambda a,b:hv(.5,.1+.3*a),lambda a,b:H)
    if s['beard']=='long':
        m.grp+=1;f=lambda u,v:uvr('FACE',u,v);G=[[(-.030,.050,.826),(0,.062,.820),(.030,.050,.826)],[(-.022,.062,.755),(0,.085,.740),(.022,.062,.755)]]
        for c in(0,1):m.q(*[m.v(G[a][b],f(.3+.2*b,.80+.1*a),hc if a else H) for a,b in((0,c),(1,c),(1,c+1),(0,c+1))][::-1])
        m.t(m.v(G[1][0],f(.3,.9),hc),m.v(G[1][2],f(.7,.9),hc),m.v((0,.05,.665),f(.5,.94),C_))
    def cone(x,y,z,tx,ty,tz,r,uvv,n=3,ph=PI/2):
        m.grp+=1;a=[(x+r*np.cos(ph+i*2*PI/n),y+r*.7*np.sin(ph+i*2*PI/n),z) for i in range(n)]
        for i in range(n):m.t(m.v(a[i],uvv(0),H),m.v(a[(i+1)%n],uvv(0),H),m.v((tx,ty,tz),uvv(1),H))
    e=s['ears']
    if e:
        hu=lambda t:hv(.5,.30-.2*t);fu=lambda t:uvr('FACE',.10,.66);bu=(lambda t:uvr('HAIR',.5,.12)) 
        for q in(-1,1):
            x=q*.05*big
            if e=='elf':
                m.grp+=1;a=[(x,.012,sc(.895)),(x,.0,sc(.862)),(q*.105,-.035,sc(.925))];I=[m.v(p,uvr('FACE',.2,.66),H) for p in a];m.t(*I);m.t(*I[::-1])
            if e=='cat':cone(q*.036*big,-.004,sc(.945),q*.050,-.008,sc(1.035),.022,hu)
            if e=='bat':cone(q*.037*big,.004,sc(.94),q*.042,-.006,sc(1.045),.016,bu)
            if e=='wolv':
                m.grp+=1;a=[(q*.040,.02,sc(.955)),(q*.052,-.03,sc(.90)),(q*.100,-.055,sc(1.03))];I=[m.v(p,uvr('HAIR',.5,.1),H) for p in a];m.t(*I);m.t(*I[::-1])
            if e=='stub':cone(q*.030,.040,sc(.935),q*.030,.072,sc(.945),.018,lambda t:uvr('FACE',.5,.20),5)
            if e=='lekku':
                m.grp+=1;g=[((q*.055,.040,.66),.008,.008,C_),((q*.062,.030,.77),.022,.020,hc),((q*.050,0,sc(.90)),.026,.030,H),((q*.046,-.008,sc(1.03)),.004,.004,H)];rg=lambda r,a,mid:uvr('HAT',.5+.4*np.cos(a),[.95,.6,.3,.05][r]);m.tube(g,rg,4,PI/4)
            if e=='quills':cone(q*.042,-.045,sc(.90),q*.075,-.14,sc(.95 if q>0 else .86),.022,hu,4);
            if e=='fins':
                m.grp+=1;a=[(q*.050,.015,sc(.93)),(q*.052,-.02,sc(.87)),(q*.066,-.05,sc(.99))];I=[m.v(p,uvr('HAIR',.5,.1),H) for p in a];m.t(*I);m.t(*I[::-1])
            if e=='disc':
                m.grp+=1;m.tube([((q*.052,0,sc(.855)),.010,.020,H),((q*.060,0,sc(.880)),.014,.026,H),((q*.052,0,sc(.905)),.010,.020,H)],lambda r,a,mid:uvr('HAIR',.5,.5),4,PI/4)
        if e=='dreads':
            for a in np.linspace(-1.1,1.1,7):cone(.045*np.sin(a),-.045*np.cos(a),sc(.915),.125*np.sin(a),-.11*np.cos(a)-.01,.79,.020,hu,3)
    hat(m,s,big,sc,H)
def hat(m,s,big,sc,H):
    if s['hood']:
        m.grp+=1;c=lambda u,v:uvr('CAPE' if s['cape'] else 'HAT',.15+.7*u,v*.35);n=7;A=np.linspace(-PI*.28,PI*1.28,n)+0;pc=s['pc']=='cape' and bool(s['cape'])
        R=[[(.066*big*np.cos(a)*1.02,-.006+.073*big*np.sin(a),z) for a in A] for z in(sc(.820),sc(.905))];A2=A
        # abertura na frente: angulos contam a partir das costas
        R=[[(.070*big*np.sin(t),.000-.076*big*np.cos(t)+(.010 if abs(t)>2.2 else 0),z) for t in np.linspace(-2.45,2.45,n)] for z in(sc(.815),sc(.900))]
        R.append([(.050*big*np.sin(t),-.012-.058*big*np.cos(t)+(.020 if abs(t)>2.2 else 0),sc(.975)) for t in np.linspace(-2.45,2.45,n)])
        wt=[{'head':.5,'chest':.5},H,H]
        for r in(0,1):
            for i in range(n-1):m.q(*[m.v(R[a][b],c(b/(n-1),1-a/2),wt[a]) for a,b in((r,i),(r,i+1),(r+1,i+1),(r+1,i))],pc)
        t=(0,-.03,sc(1.003))
        for i in range(n-1):m.t(m.v(R[2][i],c(i/(n-1),.1),H),m.v(R[2][i+1],c((i+1)/(n-1),.1),H),m.v(t,c(.5,0),H),pc)
        m.t(m.v(R[2][n-1],c(1,.1),H),m.v(R[2][0],c(0,.1),H),m.v(t,c(.5,0),H),pc)
    if not s['hat']:return
    k=s['hat'][0];pc=s['pc']=='hat';hu=lambda u,v:uvr('HAT',u,v);U=lambda a:abs((((np.degrees(a)-90)%360)/180)-1)
    def crown(z0,z1,r0,r1,h=.012,dy=0,y0=-.004,band=True):
        m.grp+=1;R=[((0,y0,z0),r0*big,(r0+.008)*big,H)]
        if band:f=.30;R.append(((0,y0+dy*f,z0+(z1-z0)*f),(r0*(1-f)+r1*f)*big,((r0+.008)*(1-f)+(r1+.008)*f)*big,H))
        R.append(((0,y0+dy,z1),r1*big,(r1+.008)*big,H));va=[.46,.30,.05] if band else [.30,.05]
        m.tube(R,lambda r,a,mid:hu(U(a),va[min(r,len(R)-1)]),6,PI/6,pc=tuple(range(4)) if pc else ((0,) if s['pc']=='hatband' else ()),top=((0,y0+dy,z1+h),len(R)-1))
    def brim(z,ri,ro,lift=None,n=8,y0=-.004,el=1.12):
        m.grp+=1;A=[PI/8+i*2*PI/n for i in range(n)];I=[(ri*big*np.cos(a),y0+ri*1.12*big*np.sin(a),z) for a in A];lift=lift or (lambda a:0);O=[(ro*np.cos(a),y0+ro*el*np.sin(a),z+lift(a)) for a in A]
        for side in(0,1):
            m.grp+=1
            for i in range(n):
                j=(i+1)%n;V=lambda p,a,v:m.v(p,hu(U(a),v),H);q=[V(I[i],A[i],.56),V(O[i],A[i],.96),V(O[j],A[j],.96),V(I[j],A[j],.56)];m.q(*(q if side==0 else q[::-1]),pc)
    z=sc(.930)
    if k=='wide':crown(z,sc(1.0),.056,.044);brim(z+.004,.053,.118,lambda a:-.012+.022*abs(np.cos(a)))
    elif k=='cowboy':crown(z,sc(1.008),.057,.040);brim(z+.004,.054,.118,lambda a:.042*abs(np.cos(a))**2-.012)
    elif k=='fedora':crown(z,sc(1.0),.057,.043);brim(z+.004,.054,.094,lambda a:.012*abs(np.cos(a))-.012*np.sin(a))
    elif k=='flat':crown(z,sc(.985),.056,.053,.002);brim(z+.004,.054,.112)
    elif k=='wizard':crown(z,sc(1.115),.056,.014,.06,-.03);brim(z+.004,.053,.125,lambda a:-.010)
    elif k=='witch':crown(z,sc(1.06),.050,.022,.05,-.03)
    elif k=='tricorn':crown(z,sc(.985),.056,.046);brim(z+.002,.054,.108,lambda a:.010+.050*max(0,np.cos(3*(a-PI/2)+PI))**1)
    elif k=='straw':crown(z,sc(.975),.056,.046);brim(z+.002,.054,.135,lambda a:-.018)
    elif k=='cap':
        crown(z-.004,sc(.985),.057,.050,.004);m.grp+=1;v=[(-.045*big,.045*big,z),(0,.066*big,z+.002),(.045*big,.045*big,z),(-.030*big,.098*big,z-.012),(.030*big,.098*big,z-.012)];V=lambda i:m.v(v[i],hu(.3+.1*i,.8),H)
        for f in((0,3,1),(1,3,4),(1,4,2)):a=[V(i) for i in f];m.t(*a);m.t(*a[::-1])
    elif k=='officer':
        crown(z-.004,sc(.985),.056,.076,.006);m.grp+=1;v=[(-.045*big,.045*big,z),(0,.066*big,z+.002),(.045*big,.045*big,z),(-.028*big,.094*big,z-.018),(.028*big,.094*big,z-.018)];V=lambda i:m.v(v[i],hu(.3+.1*i,.40),H)
        for f in((0,3,1),(1,3,4),(1,4,2)):a=[V(i) for i in f];m.t(*a);m.t(*a[::-1])
    elif k=='beret':crown(z-.002,sc(.968),.057,.070,.012,-.008)
    elif k=='elfcap':
        crown(z-.006,sc(.990),.058,.046,.01,-.02,band=False);m.grp+=1;g=[((0,-.155,.80),.004,.004,H),((0,-.120,sc(.93)),.022,.022,H),((0,-.045,sc(.985)),.040,.030,H)];m.tube(g,lambda r,a,mid:hu(.5+.4*np.cos(a),[.05,.2,.4][r]),4,PI/4,pc=(0,1) if pc else ())
    elif k=='pointcap':
        crown(z-.004,sc(.980),.058,.034,.014,-.01);m.grp+=1;f=[(.05*big,-.02,z+.02),(.064*big,-.13,z+.085),(.058*big,-.10,z+.04)];I=[m.v(p,hu(.5,.9),H) for p in f];m.t(*I);m.t(*I[::-1])
    elif k=='helmet':crown(z-.030,sc(.985),.062,.044,.014)
    elif k=='winged':
        crown(z-.030,sc(.985),.061,.044,.014)
        for q in(-1,1):
            m.grp+=1;f=[(q*.064*big,.014,z-.005),(q*.066*big,-.022,z-.012),(q*.090*big,-.055,z+.075),(q*.082*big,-.02,z+.07)];I=[m.v(p,hu(.5,.62+.1*i),H) for i,p in enumerate(f)];m.q(*I);m.q(*I[::-1])
    elif k=='crest':
        crown(z-.030,sc(.985),.061,.044,.014);m.grp+=1;G=[[(0,.075*big,sc(.955)),(0,0,sc(.990)),(0,-.078*big,sc(.92))],[(0,.085*big,sc(1.02)),(0,0,sc(1.065)),(0,-.115*big,sc(.97))]];m.sheet(G,lambda a,b:hu(.1+.4*b,.95-.35*a),lambda a,b:H)
    elif k=='plume':
        crown(z,sc(.985),.056,.046);brim(z+.002,.054,.115,lambda a:.03*max(0,np.cos(a)));m.grp+=1;G=[[(.05,.02,z+.02),(.075,-.05,z+.05),(.07,-.13,z+.02)],[(.055,.0,z+.06),(.08,-.06,z+.10),(.07,-.15,z+.05)]];m.sheet(G,lambda a,b:hu(.2+.3*b,.42),lambda a,b:H)
    elif k=='keffiyeh':
        m.grp+=1;crown(z-.004,sc(.975),.060,.048,.012);G=[[(-.062,.020,sc(.935)),(-.050,-.060,sc(.935)),(.050,-.060,sc(.935)),(.062,.020,sc(.935))],[(-.100,.010,.745),(-.065,-.095,.70),(.065,-.095,.70),(.100,.010,.745)]];m.sheet(G[::-1],lambda a,b:hu(b/3,.95-.38*a),lambda a,b:[{'head':.3,'chest':.7},H][a],pc=pc)
    elif k=='bonehat':
        crown(z-.004,sc(.97),.060,.048,.012)
    elif k=='goggles':
        m.grp+=1;m.tube([((0,0,sc(.915)),.058*big,.069*big,H),((0,0,sc(.945)),.056*big,.067*big,H)],lambda r,a,mid:hu(U(a),.46-.12*r),6,PI/6)
    elif k=='deer':
        crown(z-.006,sc(.985),.058,.044,.012)
        for q in(-1,1):
            m.grp+=1;v=[(-.042*big,q*.050*big,z-.004),(.042*big,q*.050*big,z-.004),(0,q*.105*big,z-.016)];I=[m.v(p,hu(.5,.8),H) for p in v];m.t(*I);m.t(*I[::-1])
def clothes(m,s):
    C_=B('chest');P_=B('pelvis');fem=s['fem'];wide=s['_sx']/.131
    if s['skirt']:
        k,ln,c,t=s['skirt'];m.grp+=1;flare={'robe':1.0,'coat':1.02,'tabard':.92}.get(k,1.06);H=.585-ln;hw=.086*(1.1 if fem else 1)*wide**.4;n=8
        def W(a,f):
            x=np.cos(a);q=.86*f;r=max(0,min(1,.5+x*.9));return {'pelvis':1-q,'thR':q*r,'thL':q*(1-r)}
        ang=[i*2*PI/n for i in range(n)];sash=s['pc']=='sash';Z=[.585,.54 if sash else .47,ln];rx=[hw*1.02,hw*(1.12 if sash else 1.24),hw*(1.24+H*1.05*flare)]
        for r in range(len(Z)-1):
            for i in range(n):
                j=(i+1)%n
                def V(rr,kk):
                    a=ang[kk];u=(ang[i]+(0 if kk==i else 2*PI/n))/(2*PI);u=(1.25-u)%1.0 if not(kk==j and abs(((1.25-u)%1.0))<1e-6 and False) else 1
                    return m.v((rx[rr]*np.cos(a),rx[rr]*.88*np.sin(a),Z[rr]),uvr('SKIRT',u2(ang[i]+(0 if kk==i else 2*PI/n),ang[i]+PI/n),(Z[0]-Z[rr])/(Z[0]-Z[-1])),W(a,(Z[0]-Z[rr])/.33 if Z[rr]>.25 else 1))
                def u2(a,mid):
                    # costura atras: frente (90 graus) em u=.5
                    d=(a-PI/2)/(2*PI);d-=round((mid-PI/2)/(2*PI));return .5-d
                m.q(V(r+1,i),V(r+1,j),V(r,j),V(r,i),s['pc']=='skirt' or (sash and r==0))
    if s['cape']:
        zt=.770;zb=s['capelen'];w=.100*wide;D=[0,.5,1];bones=[C_,{'chest':.5,'cape':.5},B('cape')];G=[]
        for i,f in enumerate(D):
            z=zt+(zb-zt)*f;ww=w*(1+.52*f);y=-.074-(.060 if not s['skirt'] else .060+.11*max(0,.585-s['skirt'][1]))*f-.014*(f==.5)-.02*(s['build'] in('muscle','armor','giant'))
            G.append([(-ww,y+.030+.01*f,z),(0,y-.016,z),(ww,y+.030+.01*f,z)])
        m.sheet(G[::-1],lambda a,b:uvr('CAPE',b/2,1-a/2),lambda a,b:bones[::-1][a],pc=s['pc']=='cape')
    if s['tail']:   # cachecol ou faixa solta
        c=s['tail'];m.grp+=1;G=[[(.03,-.050,.775),(.070,-.055,.770)],[(.045,-.095,.66),(.095,-.10,.655)],[(.05,-.13,.54),(.10,-.135,.55)]];m.sheet(G[::-1],lambda a,b:uvr('SKIRT' if not s['skirt'] else 'HAIR',.2+.2*b,.1+.35*a),lambda a,b:[B('cape'),{'chest':.5,'cape':.5},C_][a],pc=s['pc']=='scarf')
    if s['pack']:
        k=s['pack'][0];reg='SHIELD' if not s['shield'] else 'HAT';m.grp+=1
        if k=='quiver':
            a=np.array([.055,-.085,.60]);b=np.array([-.065,-.085,.845]);r=.022;m.tube([((a[0],a[1],a[2]),r,r*.8,C_),((b[0],b[1],b[2]),r*1.1,r*.9,C_)],lambda rr,an,mid:uvr(reg,.5+.45*np.cos(an),.95-.8*rr),4,PI/4,top=((b[0]-.012,b[1],b[2]+.045),1))
        else:
            w,d,z0,z1={'bag':(.062,.060,.575,.765),'jet':(.070,.065,.585,.800),'small':(.045,.040,.62,.75)}[k];y=-.055;f=[(-w,y),(w,y),(w*.9,y-d),(-w*.9,y-d)];V=lambda i,z,u:m.v((f[i][0],f[i][1],z),uvr(reg,u,(z1-z)/(z1-z0)),C_)
            for i,j,a,b in((2,3,1,0),(1,2,.2,0),(3,0,0,.2)):
                m.grp+=1;m.q(V(j,z0,b),V(i,z0,a),V(i,z1,a),V(j,z1,b)) if False else m.q(V(i,z0,a),V(i,z1,a),V(j,z1,b),V(j,z0,b))
            m.grp+=1;m.q(V(0,z1,0),V(1,z1,1),V(2,z1,1),V(3,z1,0)) if False else m.q(V(3,z1,0),V(2,z1,1),V(1,z1,1),V(0,z1,0))
    if s['wings']:
        for q in(-1,1):
            m.grp+=1;p=[(q*.03,-.062,.63),(q*.03,-.062,.79),(q*.31,-.14,.93),(q*.29,-.15,.62)];uvs=[(0,.9),(0,.3),(1,0),(.95,1)];I=[m.v(a,uvr('MISC',*u),C_) for a,u in zip(p,uvs)];m.q(*I);m.q(*I[::-1])
LEN=dict(sword=.50,broad=.52,gladius=.40,rapier=.54,katana=.54,cutlass=.48,great=.74,buster=.78,slab=.84,knife=.25,khopesh=.48,saber=.58,club=.46,hammer=.38,axe=.46,pick=.42,spear=1.02,staff=1.05,orbstaff=1.0,bo=.98,lance=1.15,trident=1.0,rifle=.46,smg=.34,musket=.58,lever=.52,sniper=.62,laser=.46,shotgun=.48,pistol=.16,revolver=.18,flint=.20,ray=.17,bigpistol=.24,crossbow=.42,bow=.72,recurve=.66,sling=.20,cannon=.24,palm=.07,fan=.24,claws=.20,batarang=.20,wrench=.28,disc=.36)
WID=dict(sword=.105,broad=.12,gladius=.10,rapier=.10,katana=.09,cutlass=.12,great=.16,buster=.16,slab=.17,knife=.07,khopesh=.16,saber=.085,club=.13,hammer=.17,axe=.20,pick=.16,spear=.085,staff=.12,orbstaff=.10,bo=.045,lance=.07,trident=.14,rifle=.13,smg=.13,musket=.095,lever=.10,sniper=.12,laser=.14,shotgun=.11,pistol=.095,revolver=.10,flint=.095,ray=.10,bigpistol=.12,crossbow=.26,bow=.17,recurve=.17,sling=.12,cannon=.09,palm=.07,fan=.26,claws=.075,batarang=.12,wrench=.08)
GRIP=dict(sword=.09,broad=.09,gladius=.12,rapier=.08,katana=.11,cutlass=.11,great=.13,buster=.12,slab=.12,knife=.17,khopesh=.12,saber=.10,club=.10,hammer=.12,axe=.12,pick=.12,spear=.52,staff=.56,orbstaff=.56,bo=.50,lance=.38,trident=.5,rifle=.30,smg=.30,musket=.28,lever=.28,sniper=.30,laser=.28,shotgun=.28,pistol=.18,revolver=.18,flint=.16,ray=.18,bigpistol=.15,crossbow=.25,bow=.5,recurve=.5,sling=.15,cannon=.62,palm=.0,fan=.02,claws=-.05,batarang=.5,wrench=.25,disc=.5)
THICK=('rifle','smg','musket','lever','sniper','laser','shotgun','pistol','revolver','flint','ray','bigpistol')
def arms(m,s):
    """Armas no referencial proprio: x ao longo, z largura, y espessura; ossos 'wR' e 'wL'."""
    k=s['wskin'];cls=s['cls'];where=['wR'] if cls!='bow' else ['wL']
    if s['dual']:where=['wR','wL']
    for b in where:
        w=B(b);L=LEN[k]*s.get('wlen',1)
        if k=='disc':
            m.grp+=1;r=L/2;n=8;c=m.v((0,.030,0),uvr('SHIELD',.5,.5),w);rim=[m.v((r*np.cos(a),0,r*np.sin(a)),uvr('SHIELD',.5+.5*np.cos(a),.5-.5*np.sin(a)),w) for a in np.arange(n)*2*PI/n]
            for i in range(n):m.t(rim[(i+1)%n],rim[i],c)
            m.grp+=1;rb=[m.v(m.P[i],m.UV[i],w) for i in rim]
            for i in range(1,n-1):m.t(rb[0],rb[i],rb[i+1])
            continue
        x0=-GRIP[k]*L;x1=x0+L;h=WID[k]*(s.get('wlen',1)**.5)/2;zc=-h*.35 if k in THICK or k=='crossbow' else 0
        def quad(y,flip,x0=x0,x1=x1,tap=0):
            m.grp+=1;p=[(x0,y,zc-h),(x1,y*(1-tap),zc-h),(x1,y*(1-tap),zc+h),(x0,y,zc+h)];u=[(0,1),(1,1),(1,0),(0,0)];I=[m.v(a,uvr('WEAPON',*b_),w) for a,b_ in zip(p,u)];m.q(*(I if not flip else I[::-1]))
        if k in THICK:
            t=.009 if k in('pistol','revolver','flint','ray') else .013;quad(-t,False);quad(t,True);m.grp+=1
            top=zc+h*{'rifle':.50,'smg':.50,'musket':.32,'lever':.32,'sniper':.32,'laser':.62,'shotgun':.50}.get(k,.66);a0,a1=x0+L*.12,x0+L*(.72 if k in('rifle','smg','shotgun','laser') else .97);I=[m.v(a,uvr('WEAPON',u,.30),w) for a,u in(((a0,-t,top),.2),((a1,-t,top),.65),((a1,t,top),.65),((a0,t,top),.2))];m.q(*I)
        elif k in('hammer',):
            quad(0,False,x1=x0+L*.80);I=len(m.P)
            X0,X1=x0+L*.74,x1;yy=.035;f=lambda x,y,z,u,v:m.v((x,y,z),uvr('WEAPON',u,v),w)
            for y,fl in((-yy,0),(yy,1)):
                m.grp+=1;q=[f(X0,y,-h,.78,.95),f(X1,y,-h,.98,.95),f(X1,y,h,.98,.05),f(X0,y,h,.78,.05)];m.q(*(q if not fl else q[::-1]))
            m.grp+=1;m.q(f(X1,-yy,-h,.8,.9),f(X1,yy,-h,.97,.9),f(X1,yy,h,.97,.1),f(X1,-yy,h,.8,.1));m.grp+=1;m.q(f(X0,yy,-h,.8,.9),f(X0,-yy,-h,.97,.9),f(X0,-yy,h,.97,.1),f(X0,yy,h,.8,.1))
            for z,fl in((h,0),(-h,1)):
                m.grp+=1;q=[f(X0,-yy,z,.8,.2),f(X1,-yy,z,.97,.2),f(X1,yy,z,.97,.8),f(X0,yy,z,.8,.8)];m.q(*(q if not fl else q[::-1]))
        elif k=='cannon':
            m.grp+=1;n=6;A=np.arange(n)*2*PI/n;G=[[(x,r_*np.cos(a),r_*np.sin(a)) for a in A] for x,r_ in((x0,.030),(x0+L*.72,.042),(x1,.036))];V=lambda r,k_:m.v(G[r][k_%n],uvr('WEAPON',[.02,.70,.97][r],.5-.4*np.sin(A[k_%n])),w)
            for r in(0,1):
                for i in range(n):m.q(V(r,i),V(r+1,i),V(r+1,i+1),V(r,i+1))
            m.grp+=1;c=m.v((x1-.004,0,0),uvr('WEAPON',.86,.5),w);E_=[m.v(p,uvr('WEAPON',.86+.05*np.cos(a),.5+.2*np.sin(a)),w) for p,a in zip(G[2],A)]
            for i in range(n):m.t(c,E_[i],E_[(i+1)%n])
        elif k=='club':
            m.grp+=1;g=[];n=4
            for x,r in((x0,.012),(x0+L*.45,.020),(x0+L*.85,.045),(x1,.026)):g.append([(x,r*np.cos(a),r*np.sin(a)) for a in np.arange(n)*2*PI/n])
            for r in range(3):
                for i in range(n):
                    j=(i+1)%n;V=lambda rr,kk,vv:m.v(g[rr][kk],uvr('WEAPON',[.02,.45,.82,.97][rr],[.38,.5,.62,.5][kk]),w);m.q(V(r,j,0),V(r+1,j,0),V(r+1,i,0),V(r,i,0)) if False else m.q(V(r,i,0),V(r+1,i,0),V(r+1,j,0),V(r,j,0))
            m.q(*[m.v(g[3][i],uvr('WEAPON',.95,.4+.05*i),w) for i in range(n)])
        else:
            quad(0,False);quad(0,True)
            if k in('spear','staff','orbstaff','bo','lance','sword','broad','great','buster','slab','katana','saber','rapier','gladius','axe'):  # fio visivel tambem de frente
                if k not in('axe',):
                    hh=.006 if k not in('slab','buster','saber') else .011;v0=.5
                    for fl in(0,1):
                        m.grp+=1;q=[m.v(a,uvr('WEAPON',u,.5+d),w) for a,u,d in(((x0,-hh,0),0,.04),((x1-L*.03,-hh,0),.97,.04),((x1-L*.03,hh,0),.97,-.04),((x0,hh,0),0,-.04))];m.q(*(q if not fl else q[::-1]))
    if s['shield']  and k!='disc':
        kk=s['shield'][0];w=B('shd');r=.145 if kk!='kite' else .15
        if kk=='kite':
            m.grp+=1;G=[[(-.105,0,.17),(0,.030,.18),(.105,0,.17)],[(-.10,0,-.02),(0,.034,-.02),(.10,0,-.02)],[(-.06,0,-.15),(0,.018,-.20),(.06,0,-.15)]];m.sheet(G,lambda a,b:uvr('SHIELD',[1,.5,0][b],[0,.5,1][a] if b==1 else [.03,.5,.86][a]),lambda a,b:w,pc=s['pc']=='shield')
        else:
            m.grp+=1;n=8;c=m.v((0,.035,0),uvr('SHIELD',.5,.5),w);rim=[m.v((r*np.cos(a),0,r*np.sin(a)),uvr('SHIELD',.5-.5*np.cos(a),.5-.5*np.sin(a)),w) for a in np.arange(n)*2*PI/n]
            for i in range(n):m.t(rim[(i+1)%n],rim[i],c,s['pc']=='shield')
            m.grp+=1;rb=[m.v(m.P[i],uvr('SHIELD',.5+.3*np.cos(a),.5),w) for i,a in zip(rim,np.arange(n)*2*PI/n)]
            for i in range(1,n-1):m.t(rb[0],rb[i],rb[i+1])
# ================= poses =================
def rx(a):c,n=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-n],[0,n,c]])
def ry(a):c,n=np.cos(a),np.sin(a);return np.array([[c,0,n],[0,1,0],[-n,0,c]])
def rz(a):c,n=np.cos(a),np.sin(a);return np.array([[c,-n,0],[n,c,0],[0,0,1]])
nz=lambda v:np.array(v,float)/(np.linalg.norm(v)+1e-9)
D=dict(lean=3,yaw=0,roll=0,pyaw=0,hp=0,hy=0,thR=17,knR=-21,thL=-6,knL=-15,spread=6,RH=(.20,.07,.47),LH=(-.20,.05,.46),RE=(.55,-1,-.35),LE=(-.55,-1,-.35),wd=(0,1,.15),wu=(0,0,1),wd2=(0,1,.15),wu2=(0,0,1),cape=0,grip=0,drop=0.,ly=0.,lz=0.)
def P(**k):d=dict(D);d.update(k);return {a:np.array(b,float) for a,b in d.items()}
def mix(a,b,t):return {k:a[k]*(1-t)+b[k]*t for k in a}
def keys(ks,x):
    for (x0,a),(x1,b) in zip(ks,ks[1:]):
        if x<=x1:t=(x-x0)/(x1-x0);return mix(a,b,t*t*(3-2*t))
    return ks[-1][1]
def poses(s):
    c=s['cls'];g=.17
    if c=='melee':
        I=P(RH=(.215,.10,.52),wd=(-.10,.80,.55),wu=(0,-.55,.8),LH=(-.205,.06,.47),yaw=-6)
        if s['shield']:I.update(LH=np.array((-.165,.13,.56)))
        if s['dual']:I.update(LH=np.array((-.215,.10,.52)),wd2=np.array((.10,.80,.55)),wu2=np.array((0,-.55,.8)))
        A=[(0,I),(2,P(RH=(.21,-.03,.90),wd=(.1,-.55,.85),wu=(0,-.85,-.5),LH=(-.17,.17,.62),yaw=26,lean=-6,thR=-16,thL=16,knL=-14,cape=-4)),(4,P(RH=(.04,.27,.64),wd=(-.25,1,-.05),wu=(-.2,0,1),LH=(-.24,-.02,.56),yaw=-24,lean=13,thR=24,knR=-26,thL=-20,cape=12)),(5.5,P(RH=(-.06,.20,.50),wd=(-.75,.6,-.5),wu=(.3,.6,.7),LH=(-.24,-.05,.55),yaw=-34,lean=15,thR=22,knR=-26,thL=-20,cape=8)),(7,I)]
        if s['shield']:A[1][1]['LH']=np.array((-.12,.17,.64));A[2][1]['LH']=np.array((-.20,.09,.60));A[3][1]['LH']=np.array((-.20,.08,.58))
        if s['dual']:
            A[1][1].update(LH=np.array((-.22,.02,.66)),wd2=np.array((-.5,.5,.6)));A[2][1].update(LH=np.array((-.22,-.02,.62)),wd2=np.array((-.5,.3,.8)));A[3][1].update(LH=np.array((.02,.25,.66)),wd2=np.array((.3,1,0.)))
    elif c=='two':
        I=P(RH=(.11,.15,.53),LH=(.04,.155,.48),wd=(.30,.10,1),wu=(0,-1,.1),yaw=-8);I['grip']=np.array(-.075)
        K=lambda **k:{**P(**k),'grip':np.array(-.075)}
        A=[(0,I),(2,K(RH=(.10,.03,.93),LH=(.06,.05,.88),wd=(.25,-.75,.55),wu=(0,-.6,-.8),yaw=22,lean=-9,thR=-18,thL=18,knL=-16,cape=-4)),(4,K(RH=(.02,.27,.60),LH=(0,.2,.6),wd=(-.12,1,-.12),wu=(0,.1,1),yaw=-16,lean=17,thR=26,knR=-30,thL=-22,cape=14)),(5.5,K(RH=(-.04,.22,.46),LH=(0,.2,.5),wd=(-.5,.8,-.5),wu=(0,.5,.8),yaw=-24,lean=19,thR=26,knR=-30,thL=-22,cape=8)),(7,I)]
    elif c=='spear':
        I=P(RH=(.205,.11,.58),wd=(-.04,.12,1),wu=(0,-1,.1),LH=(-.20,.05,.46),yaw=-4)
        if s['shield']:I.update(LH=np.array((-.165,.13,.56)))
        l=(-.165,.14,.60) if s['shield'] else (-.03,.20,.60)
        A=[(0,I),(2,P(RH=(.19,-.13,.66),wd=(-.10,1,.02),LH=l,yaw=32,lean=-4,thR=-18,thL=18,knL=-14,cape=-3)),(4,P(RH=(.06,.25,.67),wd=(-.06,1,-.05),LH=(-.22,.02,.58),yaw=-28,lean=15,thR=26,knR=-28,thL=-22,cape=12)),(5.2,P(RH=(.08,.20,.65),wd=(-.06,1,-.02),LH=(-.22,.02,.58),yaw=-20,lean=11,thR=22,knR=-24,thL=-20,cape=8)),(7,I)]
    elif c=='staff':
        I=P(RH=(.205,.11,.58),wd=(-.04,.10,1),wu=(0,-1,.1),LH=(-.20,.05,.46),yaw=-4)
        A=[(0,I),(2,P(RH=(.18,.02,.80),wd=(.05,-.25,1),wu=(0,-1,-.2),LH=(-.20,.12,.66),yaw=20,lean=-8,thR=-12,thL=12,cape=-4)),(4,P(RH=(.08,.28,.74),wd=(-.05,.85,.50),wu=(0,-.5,.8),LH=(-.20,.18,.76),yaw=-18,lean=9,thR=18,knR=-20,thL=-16,cape=12)),(5.5,P(RH=(.08,.27,.73),wd=(-.05,.85,.50),wu=(0,-.5,.8),LH=(-.20,.18,.76),yaw=-16,lean=8,thR=18,knR=-20,thL=-16,cape=8)),(7,I)]
    elif c=='rifle':
        I={**P(RH=(.125,.115,.545),wd=(-.72,.42,.50),wu=(.45,.15,.85),yaw=-4),'grip':np.array(g)}
        a={**P(RH=(.085,.15,.745),wd=(-.02,1,0),wu=(0,0,1),RE=(.9,-.5,-.6),LE=(-.5,-.2,-1),yaw=26,hy=-20,lean=5,thR=-16,knR=-4,thL=16,knL=-14),'grip':np.array(g)};b=dict(a);b['RH']=np.array((.085,.118,.755));b['wd']=np.array((-.02,1,.09));b['lean']=np.array(1.);A=[(0,I),(2.4,a),(3.6,a),(4,b),(5.2,a),(7,I)]
    elif c=='pistol':
        I=P(RH=(.215,.12,.53),wd=(-.10,.9,-.35),wu=(0,.35,.9),LH=(-.20,.05,.46))
        a=P(RH=(.055,.315,.765),wd=(0,1,0),LH=(-.19,.0,.50),yaw=-6 if s['dual'] else 14,lean=2,thR=-12,thL=14,knL=-12);
        if s['dual']:I.update(LH=np.array((-.215,.12,.53)),wd2=np.array((.10,.9,-.35)),wu2=np.array((0,.35,.9)));a.update(LH=np.array((-.065,.315,.765)),wd2=np.array((0,1.,0)),yaw=np.array(0.))
        b=dict(a);b['RH']=np.array((.055,.285,.785));b['wd']=np.array((0,1,.32));b['lean']=np.array(-2.)
        if s['dual']:b.update(LH=np.array((-.065,.285,.785)),wd2=np.array((0,1,.32)))
        A=[(0,I),(2.2,a),(3.6,a),(4,b),(5.2,a),(7,I)]
    elif c=='bow':
        I=P(LH=(-.205,.12,.55),RH=(.20,.06,.47),wd2=(.0,-.45,1),wu2=(-.15,.9,.4))
        a=P(LH=(-.05,.33,.745),RH=(.0,.24,.745),wd2=(.10,0,1),wu2=(0,1,0),RE=(1,-.4,.1),yaw=-38,hy=34,thR=-14,thL=16,knL=-12);b=dict(a);b['RH']=np.array((.085,.045,.755));b['yaw']=np.array(-46.);b['hy']=np.array(42.);r=dict(b);r['RH']=np.array((.17,-.03,.745));A=[(0,I),(1.6,a),(3.5,b),(4,r),(5.2,r),(7,I)]
    out=[]
    for f in range(28):
        if f<2:p=mix(I,I,0);p['lean']=p['lean']+(1.2 if f else 0);p['lz']=np.array(-.003*f)
        elif f<14:
            ph=(f-2)/12*2*PI;p=mix(I,I,0);S_,K_=np.sin(ph),np.cos(ph);fem=s['fem'];amp=25 if fem else 29
            p.update(thR=np.array(amp*S_+4),knR=np.array(-8-44*max(0,K_)),thL=np.array(-amp*S_+4),knL=np.array(-8-44*max(0,-K_)),yaw=p['yaw']+9*S_,pyaw=np.array(-5.*S_),lean=np.array(4.),spread=np.array(1.5),cape=np.array(9+3*np.sin(2*ph)))
            sw=np.array([0,.085,0])*S_;lift=np.array([0,0,.022])
            if c in('melee','pistol'):
                p['RH']=p['RH']-sw*.65+lift*max(0,-S_)
                p['LH']=p['LH']+(sw*(.25 if s['shield'] else .65 if s['dual'] else 1.25))+lift*max(0,S_)
            elif c in('spear','staff'):p['RH']=p['RH']-sw*.35;p['LH']=p['LH']+sw*1.25+lift*max(0,S_)
            elif c=='bow':p['RH']=p['RH']-sw*1.25+lift*max(0,-S_);p['LH']=p['LH']+sw*.5
            else:p['RH']=p['RH']+np.array([0,0,.006*np.sin(2*ph)])
        elif f<22:p=keys(A,f-14);
        else:
            t=(f-22)/5;F=P(lean=-4,roll=6,RH=(.30,.06,.60),LH=(-.30,.02,.66),wd=(.5,0,1),wu=(0,1,0),wd2=(-.5,0,1),wu2=(0,1,0),thR=14,knR=-26,thL=4,knL=-10,spread=9,hp=6,hy=18);h=mix(I,P(lean=-14,RH=(.27,.12,.70),LH=(-.27,.12,.72),wd=(.4,.3,1),thR=22,knR=-50,thL=10,knL=-46),1)
            p=keys([(0,I),(1.6,h),(5,F)],f-22);p['drop']=np.array([0,.10,.34,.66,.90,1.][f-22])
            if c=='two' or c=='rifle':p['grip']=np.array(0.)
        out.append(p)
    return out
def ik(sh,t,a,b,hint):
    d=t-sh;L=np.linalg.norm(d);L2=min(max(L,abs(a-b)+.01),(a+b)*.998);d=d/(L+1e-9);x=(a*a-b*b+L2*L2)/(2*L2);h=np.sqrt(max(a*a-x*x,0));n=hint-d*(hint@d);n=nz(n);el=sh+d*x+n*h;return el,sh+d*L2,n
def basis(dirn,back):
    z=-nz(dirn);y=-back;y=nz(y-z*(y@z));x=np.cross(y,z);return np.stack([x,y,z],1)
def skin(m,s):
    """28 quadros: posicoes, normais e pontos de ancoragem."""
    P0=np.array(m.P);T=np.array(m.T);bones=sorted({b for w in m.W for b in w});Wm=np.zeros((len(P0),len(bones)))
    for i,w in enumerate(m.W):
        for b,x in w.items():Wm[i,bones.index(b)]=x
    Wm/=Wm.sum(1,keepdims=True)
    weld={};gi=np.array([weld.setdefault(g,len(weld)) for g in m.G]);sx=s['_sx'];lx=.046*(1.16 if s['fem'] else 1);fr=[];tags=[];iswp=np.array([any(b in('wR','wL','shd') for b in w) for w in m.W]);r=np.radians;scale={'giant':1.10,'child':.82,'muscle':1.03,'armor':1.04}.get(s['build'],.975 if s['fem'] else 1.)*s.get('scale',1.)
    for p in poses(s):
        X={};pr=rz(r(p['pyaw']));pv=np.array([0,0,.50]);at=lambda R,piv,new:(R,new-R@piv)
        X['pelvis']=at(pr,pv,pv);cp=np.array([0,0,.575]);cr=rz(r(p['yaw']))@rx(-r(p['lean']))@ry(r(p['roll']));X['chest']=at(cr,cp,pr@(cp-pv)+pv)
        ap=lambda x,v:x[0]@np.array(v,float)+x[1]
        hp=np.array([0,0,.795]);hr=rz(r(p['yaw']*.35+p['hy']*.9 if True else 0))@rx(-r(p['hp']+p['lean']*.3));X['head']=at(hr,hp,ap(X['chest'],hp))
        kp=np.array([0,-.06,.77]);X['cape']=at(cr@rx(-r(0))@rx(r(-p['cape']*(.7 if p['cape']>10 or p['lean']>5 else 1.5))+max(0,r(p['lean']))),kp,ap(X['chest'],kp))
        for S,q,th,kn in(('R',1,p['thR'],p['knR']),('L',-1,p['thL'],p['knL'])):
            hj=np.array([q*lx,0,.485]);R=pr@ry(-r(q*p['spread']))@rx(r(th));X['th'+S]=at(R,hj,ap(X['pelvis'],hj));kj=np.array([q*lx,0,.275]);X['sh'+S]=at(R@rx(r(kn)),kj,ap(X['th'+S],kj));aj=np.array([q*lx,-.005,.065]);X['ft'+S]=at(R@rx(r(kn-(.75*(th+kn) if p['drop']==0 else 0))),aj,ap(X['sh'+S],aj))
        wd,wu=nz(p['wd']),np.array(p['wu'],float);wu=nz(wu-wd*(wu@wd));WR=np.stack([wd,np.cross(wu,wd),wu],1);RH=np.array(p['RH']);LH=np.array(p['LH'])
        if s['build'] in('f','farmor','child'):RH=RH*np.array([.90,1,1]);LH=LH*np.array([.90,1,1])
        if s['build'] in('muscle','armor','giant'):RH=RH+np.array([.02,0,0])*(RH[0]>.15);LH=LH-np.array([.02,0,0])*(LH[0]<-.15)
        hand={}
        for S,q,tg,hint in(('R',1,RH,p['RE']),('L',-1,LH,p['LE'])):
            if S=='L' and abs(p['grip'])>.01:tg=hand['R']+wd*p['grip']+ (np.array([0,0,-.012]) if p['grip']>0 else 0)
            sj=np.array([q*sx,0,.748]);sh=ap(X['chest'],sj);el,h,bk=ik(sh,tg,.131,.180,nz(hint));X['ua'+S]=at(basis(el-sh,bk),sj,sh);ej=np.array([q*sx,0,.617]);X['fa'+S]=at(basis(h-el,bk),ej,el);hand[S]=h
        X['wR']=(WR,hand['R']);d2,u2=nz(p['wd2']),np.array(p['wu2'],float);u2=nz(u2-d2*(u2@d2));W2=np.stack([d2,np.cross(u2,d2),u2],1);X['wL']=(W2,hand['L'])
        fa=X['faL'][0];n=nz(np.array([-.45,1,.05]) if p['drop']<.3 else np.array([-.5,1.,0]));up=nz(np.array([0,0,1.])-n*n[2]);X['shd']=(np.stack([np.cross(n,up),n,up],1),hand['L']+n*.035+np.array([0,0,.01]))
        if s['wskin']=='disc':
            n=nz(np.array([.5,1,.05])) if p['yaw']<20 else nz(np.array([1,.3,.2]));up=nz(np.array([0,0,1.])-n*n[2]);X['wR']=(np.stack([np.cross(n,up),n,up],1),hand['R']+n*.03)
        V=np.zeros_like(P0)
        for i,b in enumerate(bones):
            w=Wm[:,i]
            if w.any():V+=w[:,None]*(P0@X[b][0].T+X[b][1])
        dr=float(p['drop']);tg=[ap(X['chest'],(0,.07,.68)),ap(X['chest'],(.02,.09,.69)),ap(X['chest'],(-.03,.05,.74)),np.zeros(3)];L=LEN[s['wskin']]*s.get('wlen',1);hb='wL' if s['cls']=='bow' else 'wR';tip=X[hb][0]@np.array([L*(1-GRIP[s['wskin']])*.97 if s['cls']!='bow' else 0,0,0])+X[hb][1];tg.append(tip);tg=np.array(tg)
        if dr>0:
            R=rx(r(88*dr));o=np.array([0,-.05,.06]);V=(V-o)@R.T+o;tg=(tg-o)@R.T+o;tg[3]=0
        body=V[~iswp];V[:,2]-=body[:,2].min() if dr==0 else np.percentile(body[:,2],6);tg[:,2]-=0
        if dr==0:tg[:,2]-=0
        if dr>0:V[:,2]=np.maximum(V[:,2],.004+.002*(np.arange(len(V))%3))
        V=V*scale;tg=tg*scale;tg[3]=(0,0,.02)
        fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);a=np.zeros((len(weld),3))
        for c_ in range(3):np.add.at(a,gi[T[:,c_]],fn)
        N=a[gi];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;bad=np.linalg.norm(N,axis=1)<.5;N[bad]=(0,0,1);fr.append((V,N));tags.append(tg)
    return fr,tags
