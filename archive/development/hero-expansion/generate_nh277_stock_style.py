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
            uv=[(.08,.10),(.92,.10),(.92,.90),(.08,.90)] if len(pts)==4 else [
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
        n=6
        a=[(x+math.cos(math.tau*i/n)*radius,y,z+math.sin(math.tau*i/n)*radius) for i in range(n)]
        b=[(u,v+length,q) for u,v,q in a]
        self.polygon(b[::-1],material)
        for i in range(n):
            j=(i+1)%n
            self.polygon([a[i],b[i],b[j],a[j]],material)

    def wheel(self,x,y,z,width,radius,material):
        n=6
        a=[(x,y+math.cos(math.tau*i/n)*radius,z+math.sin(math.tau*i/n)*radius) for i in range(n)]
        b=[(u+width,v,q) for u,v,q in a]
        self.polygon(a[::-1] if x<0 else b,material)
        for i in range(n):
            j=(i+1)%n
            self.polygon([a[i],a[j],b[j],b[i]],3)


def tank_mesh(spec):
    w,l,h,turret,layout,nose,barrel,paint=spec
    m=Mesh()
    track=w*.228
    x=(w-track)/2
    wheels={'car4':2,'car6':3,'car8':4,'halftrack':2}.get(layout,0)
    if wheels:
        wheel_scale=l*.133 if wheels==2 else l*.105
        for side in (-1,1):
            for i in range(wheels):
                m.wheel(side*(w*.49)-track*.26,l*(-.365+.73*i/(wheels-1)),h*.21,track*.56,wheel_scale,4)
    else:
        for side in (-1,1):
            side_x=x*side
            ring=trim(side_x,-.025,track,l*.97,l*.042)
            m.shell(ring,ring,.015,h*.39,3,3)
            for side_visible in (-1,1):
                tx=side_x+side_visible*(track*.5+.001)
                m.polygon([(tx,-l*.44,.025),(tx,l*.44,.025),(tx,l*.44,h*.33),(tx,-l*.44,h*.33)],4)
    if layout=='diamond':
        lower=trim(0,0,w*.64,l*.91,l*.045)
        upper=trim(0,-.05,w*.62,l*.82,l*.10)
    elif layout=='halftrack':
        lower=trim(0,.025,w*.86,l*.96,l*.04)
        upper=trim(0,-.07,w*.75,l*.77,l*.05)
    else:
        lower=trim(0,-.02,w*.91,l*.94,l*.049)
        upper=trim(0,-.05,w*.86,l*.80,l*.051)
    m.shell(lower,upper,h*.19,h*.56,0,1)
    top=h*.56
    if nose=='stepped':
        m.shell(trim(0,l*.20,w*.78,l*.42,l*.032),trim(0,l*.18,w*.62,l*.37,l*.041),top,top+h*.15,2,1)
    width=w*(.69 if turret!='small' else .49)
    length=l*(.48 if turret in ('box','casemate','shield') else .35)
    center=l*(.06 if turret in ('cast','wedge','angular') else -.07)
    corner=length*(.185 if turret in ('cast','wedge','round') else .062)
    if turret=='sidegun':
        for side in (-1,1):
            m.block(side*w*.37,0,top-h*.10,w*.24,l*.34,h*.21,2,1)
            m.tube(side*w*.37,l*.17,top+h*.035,barrel*.58,.025,5)
    else:
        height=h*(.38 if turret!='casemate' else .28)
        lower=trim(0,center,width,length,corner)
        shift=-length*.08 if turret in ('wedge','angular') else 0
        upper=trim(0,center+shift,width*(.72 if turret in ('cast','wedge','round') else .91),
                   length*(.76 if turret in ('cast','wedge','angular') else .93),corner*.83)
        m.shell(lower,upper,top,top+height,2,1)
        m.tube(.015,center+length*.40,top+height*.46,barrel,.027 if layout!='car4' else .017,5)
        if turret in ('wedge','cast','angular'):
            m.block(-width*.24,center-length*.17,top+height*.98,width*.25,length*.30,h*.045,0,6)
    return m


def roof(m,x,y,z,w,l,h,mat):
    p=[(x-w/2,y-l/2,z),(x+w/2,y-l/2,z),(x+w/2,y+l/2,z),(x-w/2,y+l/2,z)]
    a=(x,y-l/2,z+h);b=(x,y+l/2,z+h)
    m.polygon([p[0],p[3],b,a],mat)
    m.polygon([p[1],a,b,p[2]],mat)
    m.polygon([p[0],a,p[1]],7)
    m.polygon([p[3],p[2],b],7)


def building_mesh(kind,tier):
    m=Mesh()
    factory=kind in ('siege','tank')
    w=1.46 if factory else 1.32
    d=1.30 if factory else 1.20
    m.block(0,0,0,w+.13,d+.12,.045,11,11,.035)
    sides=.36 if factory else .29
    panel=[7,8,9][tier]
    roofmat=[10,6,15][tier]
    width=w/2-sides/2
    for side in (-1,1):
        x=width*side
        m.block(x,-.08,.046,sides,d-.155,.48,panel)
        m.block(side*w/2,-.08,.06,.034,d-.119,.065,11)
        side_x=side*(w/2+.003)
        for y in (-.43,-.13,.17):
            m.polygon([(side_x,y-.082,.28),(side_x,y+.082,.28),(side_x,y+.082,.39),(side_x,y-.082,.39)],12)
        m.block(x,-d/2+.02,.19,sides*.88,.02,.23,13 if factory else 12)
    m.block(0,.34,.05,w-.02,.31,.42,panel)
    m.block(0,-.09,.485,w+.06,d-.08,.055,roofmat)
    if tier<2:
        roof(m,0,-.10,.54,w+.10,d-.045,.20 if tier==0 else .15,roofmat)
    else:
        m.shell(trim(0,-.12,w+.10,d-.06,.070),trim(0,-.15,w-.12,d-.27,.055),.52,.67,9,15)
        m.block(0,-.18,.672,.39,.42,.024,12)
    for x in (-.34,.34):
        m.block(x,-.32,.047,.055,.12,.35,11)
    m.block(0,-.43,.365,.77,.31,.035,roofmat)
    if kind=='archery':
        for x in (-.39,0,.39):
            m.block(x,.49,.045,.063,.055,.26,7)
            m.polygon([(x-.092,.521,.17),(x+.092,.521,.17),(x+.092,.521,.345),(x-.092,.521,.345)],14)
        m.polygon([(-.12,-.58,.385),(.12,-.58,.385),(.12,-.58,.48),(-.12,-.58,.48)],14)
    elif kind=='stable':
        for x in (-.43,-.14,.15,.44):
            m.block(x,.47,.046,.046,.04,.23,7)
        m.block(0,.47,.20,.89,.028,.042,7)
        m.block(0,.47,.13,.89,.028,.037,7)
    elif factory:
        for side in (-1,1):
            m.block(side*.47,.26,.72,.083,.082,.36 if tier==1 else .23,6)
            m.block(side*.47,.26,.72+(.36 if tier==1 else .23),.100,.100,.035,11,.0)
        for x in (-.19,.19):
            m.block(x,-.48,.047,.112,.36,.023,6)
    else:
        for x in (-.24,.24):
            m.polygon([(x-.076,-.55,.21),(x+.076,-.55,.21),(x+.076,-.55,.46),(x-.076,-.55,.46)],13)
    return m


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
    vertices={}
    order=[]
    for tri,uv,mat in mesh.triangles:
        n=normal(tri)
        for point,(u,v) in zip(tri,uv):
            tex=((mat%4+u)/4,(mat//4+1-v)/4)
            item=tuple(round(t,6) for t in (*point,*n,*tex))
            order.append(vertices.setdefault(item,len(vertices)))
    verts=list(vertices)
    n=len(mesh.triangles)
    b=bytearray(b'SSMF'+struct.pack('<HH7I',2,0,n,len(verts),0,1,1,0,1))
    b+=string('Scene Root')+struct.pack('<3f',0,0,.3)
    b+=struct.pack('<I',n)+struct.pack(f'<{n*3}I',*order)
    b+=string(name)+struct.pack('<5I',0,0,n,0,len(verts))+string(f'textures\\nh_stock_{paint}')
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
    scale=size*.78/max(high-low)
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
        strength=max(.67,min(1.25,.84+.11*n[0]-.25*n[1]+.41*n[2]))
        sample=texture[tile//4*32+ty,tile%4*32+tx]*strength
        pixels[good]=np.uint8(np.clip(sample[good],0,255))
        db[good]=z[good]
    return Image.fromarray(canvas)


def generate():
    OUT.mkdir(parents=True,exist_ok=True)
    sheets={paint:atlas(paint) for paint in SHADES}
    for paint,im in sheets.items():
        (OUT/f'nh_stock_{paint}.sst').write_bytes(sst(im))
    catalog=json.loads((WORK/'work/nh277-armor-roster.json').read_bytes())
    assets=[]
    for row in catalog:
        name=row['model'];spec=row['profile'];paint=spec[-1]
        assets.append((name,tank_mesh(spec),paint,row))
    for name in ('archery','stable','siege','tank','barracks'):
        for i,label in enumerate(('masonry','atomic','digital')):
            assets.append((f'nh_{name}_{label}',building_mesh(name,i),'building',
                           dict(building=name,phase=label)))
    report=[]
    for name,mesh,paint,row in assets:
        data,vertices=native_mesh(name,mesh,paint)
        triangle_count=len(mesh.triangles)
        limit=600 if 'building' in row else 220
        assert triangle_count<=limit,(name,triangle_count)
        (OUT/f'{name}.cem').write_bytes(data)
        thumb=icon(mesh,sheets[paint])
        (OUT/f'but_{name}.sst').write_bytes(sst(thumb.resize((64,64),Image.Resampling.LANCZOS)))
        if name in ('nh_engesa_osorio','nh_archery_atomic','nh_archery_digital','nh_tank_atomic','nh_stable_digital'):
            thumb.save(OUT/f'{name}.png')
        report.append(dict(row,model=name,texture=f'nh_stock_{paint}',triangles=triangle_count,vertices=vertices,frames=1))
    (OUT/'model-report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(len(assets),'meshes,',len(catalog),'armoured vehicles,',len(assets)-len(catalog),'building models')

if __name__=='__main__':
    generate()
