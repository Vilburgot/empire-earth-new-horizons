"""Original stock-scale game models and painted texture sheets for New Horizons.

The dimensions specify miniature silhouettes. They are not real vehicle measurements.
"""
from __future__ import annotations

import json
import math
import random
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WORK = Path.cwd()
OUT = WORK / 'work/setup-build-2.7.7/stock-style-art'
ATLAS = 128
TILE = 32
SHADES = {
    'british': ((89,89,57),(115,110,76),(65,63,46)),
    'french': ((103,100,67),(132,122,82),(72,77,51)),
    'soviet': ((82,96,53),(104,116,66),(64,80,44)),
    'german': ((92,100,100),(114,117,112),(63,75,74)),
    'us': ((92,98,65),(118,119,78),(62,72,51)),
    'brazil': ((83,94,60),(104,111,72),(67,80,50)),
    'osorio': ((102,109,75),(111,118,81),(86,94,61)),
    'sand': ((139,124,92),(158,142,106),(100,88,68)),
    'modern': ((79,95,81),(107,122,102),(54,76,65)),
    'building': ((109,106,98),(147,144,131),(77,82,81)),
}


def trim(x,y,w,l,k):
    a,c=x-w/2,x+w/2
    d,e=y-l/2,y+l/2
    return [(a+k,d),(c-k,d),(c,d+k),(c,e-k),(c-k,e),(a+k,e),(a,e-k),(a,d+k)] if k else [
        (a,d),(c,d),(c,e),(a,e)]


class Mesh:
    def __init__(self):
        self.triangles=[]

    def polygon(self, pts, material, uv=None):
        if uv is None:
            uv=[(.06,.94),(.94,.94),(.94,.06),(.06,.06)] if len(pts)==4 else [
                (.5+.42*math.cos(math.tau*i/len(pts)),.5+.42*math.sin(math.tau*i/len(pts))) for i in range(len(pts))]
        for i in range(1,len(pts)-1):
            tri=(pts[0],pts[i],pts[i+1])
            self.triangles.append((tri,(uv[0],uv[i],uv[i+1]),material))

    def shell(self, lower,upper,lo,hi,panel,cap,base=False):
        assert len(lower)==len(upper)
        a=[(*p,lo) for p in lower]
        b=[(*p,hi) for p in upper]
        if base:
            self.polygon(a[::-1],panel)
        self.polygon(b,cap)
        for i in range(len(a)):
            j=(i+1)%len(a)
            self.polygon([a[i],a[j],b[j],b[i]],panel)

    def block(self,x,y,z,w,l,h,panel,cap=None,bevel=0):
        ring=trim(x,y,w,l,bevel)
        self.shell(ring,ring,z,z+h,panel,panel if cap is None else cap)

    def tube(self,x,y,z,length,radius,material):
        n=4 if radius<.024 or radius>.05 or material==3 else 5
        a=[(x+math.cos(math.tau*i/n)*radius,y,z+math.sin(math.tau*i/n)*radius) for i in range(n)]
        b=[(u,v+length,q) for u,v,q in a]
        self.polygon(b[::-1],material)
        for i in range(n):
            j=(i+1)%n
            self.polygon([a[i],b[i],b[j],a[j]],material)

    def wheel(self,x,y,z,width,radius,material):
        n=5
        a=[(x,y+math.cos(math.tau*i/n)*radius,z+math.sin(math.tau*i/n)*radius) for i in range(n)]
        b=[(u+width,v,q) for u,v,q in a]
        self.polygon(a[::-1] if x<0 else b,material)
        for i in range(n):
            j=(i+1)%n
            self.polygon([a[i],a[j],b[j],b[i]],3)


def tank_mesh(spec,title):
    w,l,h,turret,layout,nose,barrel,paint=spec
    m=Mesh()
    def hull(x,y,z,a,b,c,mat=0,taper=.88):
        m.shell(trim(x,y,a,b,min(a,b)*.09),trim(x,y,a*taper,b*taper,min(a,b)*.075),z,z+c,mat,1)
    def track(x,y,a,b,c):
        # Six-sided track run, with upswept front and rear and continuous road wheels
        pts=[(-.39,.01),(.36,.01),(.50,.57),(.45,1),(-.46,1),(-.5,.46)]
        sides=[]
        for sign in (-1,1):
            side=[(x+sign*a/2,y+u*b,v*c) for u,v in pts]
            sides.append(side)
            if sign*x>0:
                uv=[(u+.5,.89-.78*v) for u,v in pts]
                m.polygon(side[::sign],4,uv[::sign])
        for i in range(6):
            j=(i+1)%6
            m.polygon([sides[0][i],sides[0][j],sides[1][j],sides[1][i]],3)
    def gun(x,y,z,b,r):
        m.tube(x,y,z,b,r,5)
        if b>.5:
            m.tube(x,y+b*.92,z,b*.092,r*1.33,3)
    wheels={'car4':2,'car6':3,'car8':4,'halftrack':1}.get(layout,0)
    for s in (-1,1):
        if not wheels:
            c=h*(.89 if layout=='diamond' else .43)
            track(w*.395*s,0,w*.21,l,c)
        else:
            if layout=='halftrack':track(w*.402*s,-.19*l,w*.185,l*.62,h*.41)
            radius=min(h*.248,l*(.113 if wheels<3 else .097))
            for i in range(wheels):
                y=l*(.32-.66*i/max(1,wheels-1))
                if wheels==4 and i in (1,2): y*=1.24
                m.wheel(w*(.452*s-.068),y,radius*.89,w*.136,radius,7)
    if layout=='diamond':
        hull(0,0,h*.16,w*.65,l*.86,h*.59)
        m.block(0,l*.25,h*.75,w*.51,l*.16,h*.25,2,1)
        for s in (-1,1):
            m.block(w*.51*s,0,h*.22,w*.30,l*.31,h*.42,0,1)
            gun(w*.584*s,l*.144,h*.44,barrel*1.08,.035)
        return m
    car=layout=='car4' and barrel<.5
    top=h*(.49 if car else .555)
    hull(0,-.015,h*.18,w*.87,l*.92,top-h*.18,0,.86 if not car else .94)
    if car and title!="Austin Series 2":
        m.block(0,l*.28,top,w*.56,l*.33,h*.137,0,1)
        m.block(0,l*.449,h*.248,w*.44,.016,h*.32,8)
        for s in (-1,1):m.block(s*w*.388,0,h*.463,w*.215,l*.89,.028,2,1)
    elif nose=='stepped':
        m.block(0,l*.265,top,w*.613,l*.227,h*.107,0,1)
    if title=='Austin Series 2':
        for s in (-1,1):
            hull(s*w*.218,-l*.089*s,top,w*.42,l*.225,h*.433,2)
            gun(s*w*.218,l*(.108-.089*s),h*.74,barrel,.016)
        return m
    if turret=='sidegun':
        m.block(0,-.02,top,w*.82,l*.67,h*.334,2,1)
        gun(w*.264,l*.30,h*.678,barrel*1.48,.023)
        return m
    cast=turret in ('round','cast')
    long=turret in ('box','casemate','shield')
    rear=title.startswith(('Merkava','BMP','M1128','Medium Mark','Renault','SU-76','M3 Half','Pierce','Garford'))
    y=l*(-.172 if rear else -.102 if car or nose=='stepped' else .056 if not long else 0)
    a=w*(.46 if turret=='small' else .77 if long or turret=='wedge' else .679)
    b=l*(.45 if long else .26 if car else .358)
    k=min(a,b)*(.29 if cast else .145 if turret=='wedge' else .072)
    ht=h*(.298 if turret=='casemate' else .431 if car else .369)
    slope=.694 if cast or turret=='wedge' else .859 if turret=='angular' else .948
    delta=-b*.083 if turret in ('wedge','angular') else 0
    lower=trim(0,y,a,b,k)
    upper=trim(0,y+delta,a*slope,b*slope,k*slope)
    if title.startswith(('Leopard','K2','Type 10')):
        upper[2:4]=[(a*.47,y+b*.05),(a*.28,y+b*.32)]
        upper[4:6]=[(-a*.28,y+b*.32),(-a*.47,y+b*.05)]
    if turret=='wedge':
        lower[2:4]=[(a*.5,y+b*.106),(a*.32,y+b*.54)]
        lower[4:6]=[(-a*.32,y+b*.54),(-a*.5,y+b*.106)]
    m.shell(lower,upper,top,top+ht,2,1)
    gun(0,y+b*.341,top+.48*ht,barrel,.017 if car else .027)
    if len(m.triangles)<=162 and (wheels or len(m.triangles)<=123):
        m.block(-a*.164,y-b*.119,top+ht,a*.291,b*.29,h*.058,2,6)
    if not wheels:
        m.block(0,y+b*.353,top+.26*ht,w*.202,b*.248,.478*ht,0,2)
        if not rear: m.block(0,-l*.301,top,w*.484,l*.179,.015,0,8)
        if barrel>.65:
            for s in (-1,1):m.block(s*w*.426,-.015,h*.32,w*.154,l*.856,h*.184,0,1)
    if title.startswith(('M1A2','Challenger','Leopard','Merkava','Leclerc','Type 99','Panther')):
        m.block(0,y-b*.52,top+.26*ht,a*.84,b*.206,ht*.48,8,0)
    elif title.startswith(('T-55','T-90','T-34')):
        for sign in (-1,1):
            m.tube(sign*w*.339,-l*.405,top+.026,l*.25,.053,0)
    elif title.startswith(('M2A3','Puma IFV','BMP-3','CV9040','FV510')):
        m.block(-a*.46,y,top+.45*ht,.122,.264,.102,8,0)
    elif title.startswith(('Pierce','M3 Half')):
        m.block(0,y+b*.40,top+.20*ht,a*1.15,.038,ht*1.14,0,1)
    return m

def vehicle_sheet(paint):
    t=atlas(paint)
    p=ImageDraw.Draw(t)
    for r,c in zip((15,12,9,7,4,2),('#13130f','#302f29','#181816','#84836b','#4c503b','#b3ad89')):
        p.ellipse((112-r,48-r,112+r,48+r),c)
    for x in range(1,31,3):
        p.line((x,66,x,93),'#1a1b15',2)
        p.line((x+1,66,x+1,93),'#918c76')
    p.rectangle((1,33,30,62),fill='#312f28')
    for y in (35,59):
        p.line((1,y,30,y),'#8b8675',2)
        for x in range(1,31,3):p.point((x,y),'#272720')
    for x in (4,10,16,22,28):
        for r,c in ((3,'#15150f'),(2,'#a09e7c'),(1,'#413d30')):
            p.ellipse((x-r,48-3*r,x+r,48+3*r),c)
    if paint!='osorio':
        for x in (4,36,68):
            for y,c in ((3,'#a0997c'),(27,'#393932')):
                p.line((x,y,x+23,y),c)
        p.rectangle((76,12,83,15),fill='#21231f',outline='#b7af92')
        p.ellipse((69,36,90,58),outline='#23241b',width=2)
        p.line((72,40,87,40),'#b3b095')
    for x in range(64,96):
        for y in range(32):
            a=int(sum(t.getpixel((x,y)))/3)
            t.putpixel((x,y),(min(244,a+82),)*3)
    return t

def roof(m,x,y,z,w,l,h,mat):
    a,b=x-w/2,x+w/2
    c,d=y-l/2,y+l/2
    p,q,r,s=(a,c,z),(b,c,z),(b,d,z),(a,d,z)
    u,v=(x,c,z+h),(x,d,z+h)
    m.polygon([p,u,v,s],mat)
    m.polygon([q,r,v,u],mat)
    m.polygon([p,q,u],7)
    m.polygon([r,s,v],7)

def building_mesh(kind,tier):
    m=Mesh()
    B=m.block
    wall=[7,8,9][tier]
    tile=[10,6,15][tier]
    B(0,0,-.012,1.06,1.06,.042,11,11,.04)
    for i,(pts,uv,mat) in enumerate(m.triangles):
        if all(z>.029 for x,y,z in pts):
            m.triangles[i]=(pts,[(.5+x*.83,.5+y*.83) for x,y,z in pts],mat)
    def hall(x,y,w,d,h,gable=True):
        B(x,y,.03,w,d,h,wall,11)
        B(x,y,.03,w+.014,d+.014,.04,11)
        B(x,y,h+.02,w+.026,d+.026,.025,2,tile)
        if gable and tier!=2:
            roof(m,x,y,h+.045,w+.04,d+.04,w*.33,tile)
        else:
            m.shell(trim(x,y,w+.015,d+.015,.032),trim(x,y,w-.04,d-.04,.03),h+.045,h+.099,9,tile)
            B(x,y,h+.099,w*.55,d*.60,.012,6,12)
    def gate(x,y,w,h):
        B(x,y,.034,w,.022,h,13)
        for i in (-1,1): B(x+i*w*.51,y,.03,.021,.038,h+.02,6)
        B(x,y,.03+h,w+.05,.043,.024,6)
    def stack(x,y,h):
        m.shell(trim(x,y,.103,.103,.028),trim(x,y,.061,.061,.018),.25,h,wall,3)
        for z in (h-.12,h-.028): B(x,y,z,.077,.077,.028,6,3)
    def fence(a,b,y):
        for x in (a,(a+b)/2,b): B(x,y,.03,.022,.022,.125,7)
        for z in (.07,.127): B((a+b)/2,y,z,b-a,.016,.018,13)
    if kind=='archery':
        # Side pavilion, open firing lanes and a sheltered target gallery.
        hall(-.341,0,.289,.894,.247)
        gate(-.34,.451,.165,.167)
        B(.137,-.415,.03,.676,.112,.221,wall)
        B(.14,-.385,.251,.717,.218,.024,tile)
        for x in (-.083,.14,.363):
            B(x,-.335,.065,.032,.04,.169,7)
            B(x,-.304,.081,.161,.021,.156,14,6)
            B(x,.115,.031,.012,.735,.006,10)
            B(x,.335,.036,.17,.095,.047,13)
        for y in (-.23,.06,.39): B(.475,y,.03,.029,.032,.167,6)
        for z in (.085,.157): B(.475,.08,z,.02,.65,.017,7)
        if tier==2:
            for x in (-.14,.425): B(x,.31,.05,.022,.03,.192,6)
            B(.14,.314,.242,.61,.166,.025,9,12)
    elif kind=='stable':
        hall(-.266,-.119,.401,.67,.236)
        hall(.214,-.30,.502,.30,.205)
        for x in (-.366,-.17): gate(x,.219,.138,.157)
        fence(-.46,.051,.462)
        fence(.216,.47,.462)
        for y in (-.13,.14,.434): B(.47,y,.03,.023,.023,.125,7)
        for z in (.07,.127): B(.47,.15,z,.018,.60,.018,13)
        B(.237,-.087,.03,.261,.077,.063,7,12)
        for x in (.101,.342): B(x,-.135,.03,.023,.025,.19,7)
        B(.213,-.112,.22,.324,.103,.015,tile)
    elif kind=='barracks':
        for x in (-.31,.31):
            hall(x,-.035,.29,.804,.272)
            gate(x,.37,.144,.166)
            for y in (-.321,-.095,.131): B(x+(.146 if x>0 else -.146),y,.161,.016,.153,.088,12)
        hall(0,-.306,.319,.31,.405,False)
        B(0,.416,.03,.019,.019,.49,6)
        B(.082,.416,.396,.16,.009,.106,2)
        for i in range(3): B(0,-.085-i*.023,.03+i*.015,.252,.046,.016,11)
    else:
        siege=kind=='siege'
        if siege:
            hall(-.267,-.03,.39,.812,.349)
            gate(-.267,.38,.258,.24)
            hall(.167,-.269,.448,.348,.285,False)
            for x,h in ((.065,.837),(.272,.696)):stack(x,-.305,h)
            # Field gun pointing into the yard
            for x in (.128,.272): m.wheel(x,.164,.095,.029,.074,4)
            B(.215,.109,.097,.15,.263,.06,6)
            m.tube(.215,.119,.166,.326,.028,5)
            B(.215,.164,.128,.201,.026,.113,6)
            for i in range(3): B(.423,.03+i*.096,.03,.069,.083,.075,13)
        else:
            for x in (-.219,.219):
                hall(x,-.102,.406,.676,.344)
                gate(x,.236,.302,.245)
                for t in (-.105,.105): B(x+t,.368,.031,.036,.25,.012,6)
            # Travelling overhead gantry with an offset hoist
            for x in (-.445,.445): B(x,.38,.03,.041,.065,.435,6)
            B(0,.38,.465,.953,.081,.065,6,2)
            B(.137,.38,.436,.124,.104,.056,2)
            B(.137,.38,.296,.012,.014,.14,3)
            B(.137,.38,.281,.049,.032,.023,5)
            stack(-.319,-.336,.714)
            B(.22,-.23,.35,.227,.216,.202,8,6)
    return m

def architecture():
    sheet=Image.new('RGB',(256,256))
    rng=random.Random(277)
    for k,c in enumerate([(80,80,75)]*3+[(32,29,23),(49,46,36),(53,56,47),(76,83,87),(139,76,45),(157,145,119),(144,161,170),(139,59,31),(110,103,85),(32,53,62),(100,68,41),(142,109,61),(62,89,113)]):
        def tint(d):return tuple(max(0,min(255,v+d)) for v in c)
        t=Image.new('RGB',(64,64),c)
        p=ImageDraw.Draw(t)
        if k==2:
            p.rectangle((0,0,63,63),(205,205,205))
        if k in (7,8,11):
            h={7:5,8:10,11:16}[k]
            for j,y in enumerate(range(0,64,h)):
                for x in range(-(j%2)*h,64,h*2):
                    p.rectangle((x,y,x+2*h-1,y+h-1),tint(rng.randint(-17,14)),tint(-39))
                    p.line((x+1,y+1,x+2*h-2,y+1),tint(23))
        if k in (7,8,9,12):
            for x in range(5,57,14):
                p.rectangle((x,16,x+11,38),(29,24,21),(226,204,156))
                for j in (0,1):
                    for a in (0,1):
                        p.rectangle((x+2+a*5,18+j*10,x+5+a*5,25+j*10),(67+25*j,92+20*j,106+23*j))
                p.line((x,39,x+12,39),(42,34,30),2)
            for y in (5,47,58):
                p.line((0,y,63,y),tint(-54),2)
                p.line((0,y+1,63,y+1),tint(42))
        if k in (6,10,15,13):
            for x in range(0,64,6):
                p.line((x,0,x,63),tint(-47),2)
                p.line((x+2,0,x+2,63),tint(46))
            for y in range(0,64,8 if k==10 else 24):
                p.line((0,y,63,y),tint(-30))
                p.line((0,y+1,63,y+1),tint(24))
            if k==13:
                for x in (6,32,57): p.line((x,4,x,60),tint(-56),3)
                for y in (6,55):p.line((3,y,60,y),tint(-45),4)
        if k in (14,4):
            for r,col in zip((26,24,19,13,8,4),([(42,35,21),(229,214,161),(44,46,48),(228,211,163),(159,41,21),(241,208,116)] if k==14 else [tint(v) for v in (-31,27,-12,12,-24,42)])):
                p.ellipse((32-r,32-r,32+r,32+r),col)
        arr=np.array(t,dtype=float)
        arr+=np.random.default_rng(k).normal(0,7,(64,64,1))
        arr-=np.maximum(0,np.arange(64)[:,None,None]-45)*1.8
        sheet.paste(Image.fromarray(np.uint8(np.clip(arr,0,255))),(64*(k%4),64*(k//4)))
    return sheet

def atlas(paint):
    dark,light,shadow=SHADES[paint]
    rng=random.Random(paint)
    sheet=Image.new('RGB',(ATLAS,ATLAS))
    for mat in range(16):
        colors=[dark,light,shadow,(47,49,45),(70,74,62),(49,53,46),(87,90,85),(145,115,82),
                (145,143,133),(118,143,152),(102,77,62),(82,82,77),(70,111,125),(90,72,62),
                (147,128,86),(88,107,116)]
        tint=colors[mat]
        tile=Image.new('RGB',(32,32),tint)
        pixels=tile.load()
        for y in range(32):
            for x in range(32):
                grain=0 if paint=='osorio' else rng.randrange(-9,10)+(8-y//3)
                pixels[x,y]=tuple(max(0,min(255,c+grain)) for c in tint)
        draw=ImageDraw.Draw(tile)
        bright=tuple(min(255,c+15) for c in tint)
        shade=tuple(max(0,c-26) for c in tint)
        if paint=='osorio':
            if mat in (0,2):
                draw.line((3,24,28,24),fill=shade)
            if mat==4:
                for x in (5,12,19,26):
                    draw.ellipse((x-3,12,x+2,23),fill=shade)
        elif mat in (0,2):
            for y in (4,26):
                draw.line((2,y,29,y),fill=shade)
                for x in (4,12,20,28):
                    draw.point((x,y+1),fill=bright)
            if mat==2:
                draw.rectangle((11,11,20,15),outline=shade)
        elif mat==3:
            for x in range(4,32,5):
                draw.rectangle((x,5,x+2,27),outline=bright)
        elif mat==4:
            for x in (5,12,19,26):
                draw.ellipse((x-4,10,x+3,25),fill=shade,outline=bright)
                draw.ellipse((x-2,15,x+1,20),fill=tint)
        elif mat in (7,8):
            for y in range(1,32,6):
                draw.line((0,y,31,y),fill=shade)
                for x in range(0 if y%4<2 else 7,32,13):
                    draw.line((x,y,x,y+4),fill=shade)
        elif mat in (10,15):
            for x in range(3,32,7):
                draw.line((x,0,x,31),fill=shade)
                draw.line((x+1,0,x+1,31),fill=bright)
        elif mat==12:
            draw.rectangle((1,1,30,30),outline=shade,width=2)
            draw.line((16,2,16,30),fill=shade,width=2)
            draw.line((4,11,12,6),fill=bright,width=2)
        elif mat==13:
            for x in range(4,31,5):
                draw.line((x,2,x,30),fill=shade)
            draw.rectangle((1,1,30,30),outline=bright)
        elif mat==14:
            for k,c in ((13,(195,176,123)),(9,(127,95,71)),(6,(176,159,117)),(3,(127,71,62))):
                draw.ellipse((16-k,16-k,16+k,16+k),fill=c)
        sheet.paste(tile,(mat%4*TILE,mat//4*TILE))
    return sheet


def string(s):
    b=s.encode('ascii')+b'\0'
    return struct.pack('<I',len(b))+b


def normal(tri):
    a,b,c=tri
    u=[b[i]-a[i] for i in range(3)]
    v=[c[i]-a[i] for i in range(3)]
    n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    norm=math.sqrt(sum(v*v for v in n)) or 1
    return tuple(v/norm for v in n)


def native_mesh(name,mesh,paint):
    order=[]
    verts=[]
    parts=[]
    for team in (False,True):
        vertices={}
        start=len(order)//3
        for tri,uv,mat in mesh.triangles:
            n=normal(tri)
            if (mat==2)!=team:continue
            assert math.isclose(math.hypot(*n),1)
            for point,(u,v) in zip(tri,uv):
                tex=((mat%4+u)/4,(mat//4+1-v)/4)
                item=tuple(round(t,6) for t in (*point,*n,*tex))
                order.append(vertices.setdefault(item,len(vertices)))
        count=len(order)//3-start
        assert count and max(order[start*3:])<len(vertices),name
        parts.append((start,count,len(verts),len(vertices)))
        verts.extend(vertices)
    n=len(mesh.triangles)
    b=bytearray(b'SSMF'+struct.pack('<HH7I',2,0,n,len(verts),0,2,1,0,1))
    b+=string(name)+struct.pack('<3f',0,0,.3)
    b+=struct.pack('<I',n)+struct.pack(f'<{n*3}I',*order)
    for label,part in zip(('','player color'),parts):
        b+=string(label)+struct.pack('<5I',0,*part)+string('textures'+chr(92)+'nh_stock_'+paint)
    flat=[f for row in verts for f in row]
    bounds=[min(v[i] for v in verts) for i in range(3)]+[max(v[i] for v in verts) for i in range(3)]
    b+=struct.pack('<f',max(bounds[i+3]-bounds[i] for i in range(3)))
    b+=struct.pack(f'<{len(flat)}f',*flat)
    b+=struct.pack('<16f6f',1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1,*bounds)
    return bytes(b),len(verts)


def sst(im):
    im=im.convert('RGBA')
    w,h=im.size
    return struct.pack('<BBIIIB',0,1,1,w,h,0)+struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,40)+im.tobytes('raw','BGRA')


def icon(mesh,sheet,size=256):
    texture=np.asarray(sheet)
    def project(p):
        return np.asarray((p[0]-.68*p[1], .31*p[0]+.43*p[1]-.90*p[2], .612*p[0]+.90*p[1]+.641*p[2]))
    converted=[(np.asarray([project(p) for p in xyz]),np.asarray(uv),tile,normal(xyz))
               for xyz,uv,tile in mesh.triangles]
    flat=np.concatenate([a for a,_,_,_ in converted],axis=0)
    low=flat[:,:2].min(axis=0)
    high=flat[:,:2].max(axis=0)
    scale=size*.89/max(high-low)
    origin=np.asarray((size*.5,size*.49))-(low+high)*.5*scale
    y,x=np.ogrid[:size,:size]
    glow=np.maximum(0, 1-((x-size*.46)/(size*.70))**2-((y-size*.38)/(size*.63))**2)
    shadow=np.maximum(0,1-((x-size*.52)/(size*.45))**2-((y-size*.74)/(size*.13))**2)
    canvas=np.uint8(np.clip(np.asarray([43.,53.,62.])+glow[:,:,None]*np.asarray([25.,24.,21.])
                           -shadow[:,:,None]*np.asarray([14.,16.,17.]),0,255))
    depth=np.full((size,size),-np.inf)
    for projected,uv,tile,n in converted:
        tile=int(tile)
        xy=projected[:,:2]*scale+origin
        ax,ay=xy[0]; bx,by=xy[1]; cx,cy=xy[2]
        divisor=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(divisor)<.001:
            continue
        x0,y0=np.maximum(0,np.floor(xy.min(axis=0)).astype(int))
        x1,y1=np.minimum(size-1,np.ceil(xy.max(axis=0)).astype(int))
        ys,xs=np.ogrid[y0:y1+1,x0:x1+1]
        u=((by-cy)*(xs+.5-cx)+(cx-bx)*(ys+.5-cy))/divisor
        v=((cy-ay)*(xs+.5-cx)+(ax-cx)*(ys+.5-cy))/divisor
        t=1-u-v
        z=projected[0,2]*u+projected[1,2]*v+projected[2,2]*t
        db=depth[y0:y1+1,x0:x1+1]
        good=(u>=-.001)&(v>=-.001)&(t>=-.001)&(z>=db)
        if not np.any(good):
            continue
        pixels=canvas[y0:y1+1,x0:x1+1]
        tx=np.minimum(31,np.maximum(0,(32*(uv[0,0]*u+uv[1,0]*v+uv[2,0]*t)).astype(int)))
        ty=np.minimum(31,np.maximum(0,(32*(uv[0,1]*u+uv[1,1]*v+uv[2,1]*t)).astype(int)))
        strength=max(.76,min(1.46,.99+.11*n[0]-.25*n[1]+.41*n[2]))
        sample=texture[tile//4*32+ty,tile%4*32+tx]*strength
        pixels[good]=np.uint8(np.clip(sample[good],0,255))
        db[good]=z[good]
    return Image.fromarray(canvas)


def generate():
    OUT.mkdir(parents=True,exist_ok=True)
    sheets={paint:architecture() if paint=="building" else vehicle_sheet(paint) for paint in SHADES}
    for paint,im in sheets.items():
        (OUT/f'nh_stock_{paint}.sst').write_bytes(sst(im))
    roster=WORK/'work/nh277-armor-roster.json'
    if not roster.is_file(): roster=WORK/'catalogs/nh277-armor-roster.json'
    catalog=json.loads(roster.read_bytes())
    assets=[]
    for row in catalog:
        name=row['model'];spec=row['profile'];paint=spec[-1]
        mesh=tank_mesh(spec,row["title"])
        # Limit team color to turret shoulders, leaving the armor plate visible.
        for i,(pts,uv,k) in enumerate(mesh.triangles):
            x,y,z=normal(pts)
            if k==2 and (abs(x)<.14 or abs(y)<.14) and y>-.98 and row['profile'][3]!='sidegun':
                mesh.triangles[i]=(pts,uv,0)
        if not any(k==2 for _,_,k in mesh.triangles): raise ValueError(row['title'])
        scale=.77 if row["first_epoch"]>9 else .86
        mesh.triangles=[([tuple(c*scale for c in v) for v in pts],uv,k) for pts,uv,k in mesh.triangles]
        assert all(sum(x*x for x in normal(tri))>.99 for tri,_,_ in mesh.triangles)
        assets.append((name,mesh,paint,row))
    for name in ('archery','stable','siege','tank','barracks'):
        for i,label in enumerate(('masonry','atomic','digital')):
            assets.append((f'nh_{name}_{label}',building_mesh(name,i),'building',
                           dict(building=name,phase=label)))
    report=[]
    for name,mesh,paint,row in assets:
        data,vertices=native_mesh(name,mesh,paint)
        triangle_count=len(mesh.triangles)
        limit=600 if 'building' in row else 174
        assert triangle_count<=limit,(name,triangle_count)
        (OUT/f'{name}.cem').write_bytes(data)
        preview=sheets[paint].resize((128,128))
        for x in range(64,96):
            for y in range(32):
                v=preview.getpixel((x,y))[0]
                preview.putpixel((x,y),(int(.24*v),int(.42*v),v))
        thumb=icon(mesh,preview)
        (OUT/f'but_{name}.sst').write_bytes(sst(thumb.resize((64,64),Image.Resampling.LANCZOS)))
        thumb.save(OUT/f'{name}.png')
        report.append(dict(row,model=name,texture=f'nh_stock_{paint}',triangles=triangle_count,vertices=vertices,frames=1))
    (OUT/'model-report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(len(assets),'meshes,',len(catalog),'armoured vehicles,',len(assets)-len(catalog),'building models')

if __name__=='__main__':
    generate()
