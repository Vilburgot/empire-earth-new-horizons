"""Original low-poly visuals for an Osório prototype and later Archery Ranges.

These are exterior game meshes. Dimensions are normalized to a game tile.
"""
from pathlib import Path
import math
import struct

from PIL import Image, ImageDraw

ROOT = Path.cwd()
OUT = ROOT / 'work/setup-build-2.7.7/model-prototypes'
PALETTE = [
    (84, 95, 65), (119, 127, 86), (66, 76, 55), (43, 46, 39),
    (127, 132, 121), (31, 36, 36), (171, 168, 140), (221, 181, 67),
    (137, 77, 59), (176, 134, 99), (104, 77, 53), (173, 178, 175),
    (51, 64, 67), (64, 122, 152), (140, 180, 199), (225, 232, 224),
]


class Mesh:
    def __init__(self):
        self.triangles = []

    def face(self, points, color):
        for index in range(1,len(points)-1):
            self.triangles.append((points[0],points[index],points[index+1],color))

    def hull(self, lower, upper, lower_z, upper_z, color):
        assert len(lower) == len(upper)
        low=[(*p,lower_z) for p in lower]
        high=[(*p,upper_z) for p in upper]
        self.face(low[::-1],color)
        self.face(high,color)
        for index in range(len(low)):
            end=(index+1)%len(low)
            self.face([low[index],low[end],high[end],high[index]],color)

    def box(self, x,y,z,w,l,h,color,bevel=0):
        self.hull(chamfer(x,y,w,l,bevel),chamfer(x,y,w,l,bevel),z,z+h,color)

    def cylinder_y(self, x,y,z,length,radius,color, sides=10):
        a=[(x+math.cos(math.tau*i/sides)*radius,y,z+math.sin(math.tau*i/sides)*radius) for i in range(sides)]
        b=[(px,py+length,pz) for px,py,pz in a]
        self.face(a,color)
        self.face(b[::-1],color)
        for i in range(sides):
            j=(i+1)%sides
            self.face([a[i],b[i],b[j],a[j]],color)

    def wheel(self,x,y,z,width,radius,color):
        sides=10
        a=[(x,y+math.cos(math.tau*i/sides)*radius,z+math.sin(math.tau*i/sides)*radius) for i in range(sides)]
        b=[(px+width,py,pz) for px,py,pz in a]
        self.face(a[::-1],color)
        self.face(b,color)
        for i in range(sides):
            j=(i+1)%sides
            self.face([a[i],a[j],b[j],b[i]],color)


def chamfer(x,y,w,l,b):
    a,c=x-w/2,x+w/2
    d,e=y-l/2,y+l/2
    if not b:
        return [(a,d),(c,d),(c,e),(a,e)]
    return [(a+b,d),(c-b,d),(c,d+b),(c,e-b),(c-b,e),(a+b,e),(a,e-b),(a,d+b)]


def osorio(phase):
    m=Mesh()
    for side in (-1,1):
        x=side*.364
        m.box(x,0,.012,.187,1.64,.19,3,.07)
        for i in range(6):
            y=-.58+i*.215
            m.wheel(x-.099,y,.115,.198,.102,3)
            m.wheel(x+side*.100-.009,y,.115,.018,.068,4)
        for i in range(12):
            y=-.67+(i+phase%1)*.116
            m.box(x,y,.022,.190,.016,.031,5)
        m.box(side*.365,-.01,.195,.187,1.35,.105,0,.015)
    m.hull(chamfer(0,-.03,.74,1.54,.085),chamfer(0,-.10,.83,1.43,.115),.13,.34,0)
    m.hull(chamfer(0,.28,.75,.83,.11),chamfer(0,.23,.69,.65,.10),.32,.39,1)
    lower=[(-.34,-.44),(.36,-.44),(.38,-.27),(.305,.21),(.18,.29),(-.23,.28),(-.34,.10),(-.37,-.17)]
    upper=[(-.27,-.39),(.30,-.39),(.31,-.25),(.23,.16),(.135,.22),(-.16,.21),(-.26,.09),(-.29,-.16)]
    m.hull(lower,upper,.337,.595,1)
    m.box(.113,-.128,.584,.195,.245,.028,2,.016)
    m.box(.138,-.157,.609,.101,.136,.022,0,.025)
    m.box(-.141,-.183,.590,.204,.192,.019,0,.015)
    m.box(.017,.195,.421,.234,.131,.12,2,.018)
    m.cylinder_y(.012,.28,.484,.96,.032,2)
    m.cylinder_y(.012,.61,.484,.205,.043,1)
    m.cylinder_y(.012,1.20,.484,.052,.038,3)
    m.box(-.275,-.428,.56,.018,.02,.40,3)
    for side in (-1,1):
        m.box(side*.24,.57,.322,.082,.067,.047,6,.009)
        for i in range(5):
            m.box(side*.16,-.59+i*.055,.337,.215,.024,.012,3)
    return m.triangles


def rangehouse(tier):
    m=Mesh()
    wall,roof,wood=((9,8,10),(11,12,10),(14,12,13))[tier]
    m.box(0,0,0,1.55,1.37,.065,10,.045)
    m.box(0,-.25,.065,1.34,.79,.07,12,.029)
    m.box(-.46,-.23,.13,.45,.79,.38,wall,.022)
    m.box(.46,-.23,.13,.45,.79,.38,wall,.022)
    m.box(0,-.39,.13,.475,.36,.30,wall,.014)
    m.hull(chamfer(0,-.28,1.51,.85,.06),chamfer(0,-.31,1.24,.53,.045),.50,.65,roof)
    m.box(0,-.69,.46,.45,.11,.05,roof,.02)
    m.box(0,-.582,.155,.232,.027,.292,5,.015)
    for x in (-.143,.143):
        m.box(x,-.60,.14,.048,.064,.313,wood)
    m.box(0,-.67,.076,.34,.125,.056,12,.024)
    for x in (-.46,.46):
        m.box(x,-.638,.322,.234,.024,.107,13 if tier else 5,.012)
        for dx in (-.12,0,.12):
            m.box(x+dx,-.656,.296,.016,.023,.162,wood)
        m.box(x,-.663,.292,.266,.018,.022,wood)
    for side in (-1,1):
        x=side*.686
        for y in (-.54,-.30,-.055):
            m.box(x,y,.295,.024,.14,.117,13 if tier else 5)
            for iy in (-.08,.08):
                m.box(x+side*.017,y+iy,.275,.018,.021,.155,wood)
            m.box(x+side*.016,y,.269,.018,.174,.021,wood)
        m.box(x,.02,.13,.029,.27,.033,wood)
    for x in (-.60,-.31,.31,.60):
        m.box(x,.23,.07,.067,.10,.36,wood)
    m.box(0,.09,.414,1.31,.46,.068,roof,.021)
    for x in (-.38,0,.38):
        m.box(x,.45,.067,.11,.095,.37,wood)
        m.cylinder_y(x,.50,.31,.04,.131,6)
        m.cylinder_y(x,.541,.31,.018,.084,8)
        m.cylinder_y(x,.56,.31,.014,.038,7)
    if tier==0:
        for x in (-.46,.46):
            m.box(x,-.31,.611,.35,.29,.052,8,.03)
    else:
        for x in (-.48,.48):
            m.box(x,-.34,.642,.27,.21,.053,13,.025)
            for dx in (-.085,0,.085):
                m.box(x+dx,-.34,.693,.013,.209,.011,12)
    if tier==2:
        m.box(0,-.33,.644,.346,.246,.053,13,.035)
        m.box(0,-.33,.695,.08,.07,.211,12)
        m.box(0,-.33,.905,.45,.077,.036,14)
    else:
        m.box(.379,-.137,.635,.12,.124,.074,wood,.012)
    return m.triangles


def ustr(value):
    raw=value.encode('ascii')+b'\0'
    return struct.pack('<I',len(raw))+raw


def cem(name, frames):
    n=len(frames[0])
    vertices=n*3
    result=bytearray(b'SSMF'+struct.pack('<HH7I',2,0,n,vertices,0,1,len(frames),0,1))
    result+=ustr('Scene Root')+struct.pack('<3f',0,0,.3)
    result+=struct.pack('<I',n)+struct.pack(f'<{vertices}I',*range(vertices))
    result+=ustr(name)+struct.pack('<5I',0,0,n,0,vertices)+ustr(r'textures\nh_armory_palette')
    for frame in frames:
        assert len(frame)==n
        points=[]
        packed=[]
        for a,b,c,k in frame:
            ab=[b[i]-a[i] for i in range(3)]
            ac=[c[i]-a[i] for i in range(3)]
            normal=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]]
            length=math.sqrt(sum(x*x for x in normal)) or 1
            uv=((k%4+.5)/4,(k//4+.5)/4)
            for point in (a,b,c):
                points.append(point)
                packed.extend((*point,*(x/length for x in normal),*uv))
        bounds=[min(p[i] for p in points) for i in range(3)]+[max(p[i] for p in points) for i in range(3)]
        result+=struct.pack('<f',1.3)+struct.pack(f'<{len(packed)}f',*packed)
        result+=struct.pack('<16f6f',1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1,*bounds)
    return result


def sst(image):
    im=image.convert('RGBA')
    w,h=im.size
    return struct.pack('<BBIIIB',0,1,1,w,h,0)+struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,40)+im.tobytes('raw','BGRA')


def preview(mesh):
    im=Image.new('RGB',(512,384),(47,59,64))
    draw=ImageDraw.Draw(im)
    def project(p):
        return (256+134*(p[0]-.71*p[1]),258+134*(.36*p[0]+.44*p[1]-.87*p[2]))
    draw.ellipse((132,179,392,293),fill=(36,46,51))
    for a,b,c,k in sorted(mesh,key=lambda f:sum(.71*p[0]+p[1]+.8*p[2] for p in f[:3])):
        ab=[b[i]-a[i] for i in range(3)]
        ac=[c[i]-a[i] for i in range(3)]
        normal=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
        light=max(.62,min(1.22,.75+sum(x*y for x,y in zip(normal,(-.21,-.28,.69)))/(math.sqrt(sum(x*x for x in normal)) or 1)))
        draw.polygon([project(p) for p in (a,b,c)],fill=tuple(min(255,int(v*light)) for v in PALETTE[k]))
    return im


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    palette=Image.new('RGB',(64,64))
    draw=ImageDraw.Draw(palette)
    for i,color in enumerate(PALETTE):
        x,y=i%4*16,i//4*16
        draw.rectangle((x,y,x+15,y+15),fill=color)
    (OUT/'nh_armory_palette.sst').write_bytes(sst(palette))
    models={'nh_engesa_osorio': [osorio(i/12) for i in range(12)] * 2}
    models.update({f'nh_range_{era}':[rangehouse(tier)]*24 for tier,era in enumerate(('imperial','modern','digital'))})
    for name,frames in models.items():
        (OUT/f'{name}.cem').write_bytes(cem(name,frames))
        im=preview(frames[0])
        im.save(OUT/f'{name}.png')
        (OUT/f'but_{name}.sst').write_bytes(sst(im.resize((64,64),Image.Resampling.LANCZOS)))
        print(name,len(frames),len(frames[0]),'triangles')

if __name__=='__main__':
    main()
