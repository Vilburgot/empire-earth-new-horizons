"""Original procedural fan-art meshes. Standard library plus Pillow; no downloaded models."""
from pathlib import Path
import math,struct,json,hashlib
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];D=R/'assets/heroes';A=D/'generated';A.mkdir(exist_ok=True)
COLORS={'black':(28,30,38),'white':(222,222,210),'brown':(103,66,43),'tan':(171,133,89),'red':(154,36,36),'blue':(43,70,132),'green':(52,99,66),'gold':(193,153,59),'steel':(148,163,169),'gray':(100,108,111),'blond':(208,179,86),'purple':(105,57,123),'orange':(201,103,39),'bronze':(143,98,54),'pink':(195,118,153),'bone':(211,198,163)}
def ustr(s):
 b=s.encode()+b'\0';return struct.pack('<I',len(b))+b
def sst(im):
 im=im.convert('RGBA');w,h=im.size
 return struct.pack('<BBIII',0,1,1,w,h)+b'\0'+struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,0x28)+im.tobytes('raw','BGRA')
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):
 l=math.sqrt(sum(x*x for x in a)) or 1;return tuple(x/l for x in a)
def mesh(row,frame):
 out=[];features=row['features'];weapon=row['weapon'];female='female' in features;heavy=any(x in features for x in ['muscle','giant','armor']);width=.125 if heavy else .098 if female else .11
 walk=math.sin((frame-2)*math.tau/12) if 2<=frame<14 else 0
 attack=math.sin((frame-14)*math.pi/7) if 14<=frame<22 else 0
 bob=.008*abs(walk);sway=.006*math.sin(frame*math.pi) if frame<2 else 0
 def point(p,bone):
  x,y,z=p
  if bone.startswith('leg'):
   angle=walk*.48*(1 if bone.endswith('r') else -1);py,pz=y,z-.44;y=py*math.cos(angle)-pz*math.sin(angle);z=.44+py*math.sin(angle)+pz*math.cos(angle)
  if bone.startswith('arm'):
   angle=-walk*.38*(1 if bone.endswith('r') else -1)
   if 14<=frame<22:angle=(-1.1+1.8*attack) if bone.endswith('r') else -.4*attack
   py,pz=y,z-.72;y=py*math.cos(angle)-pz*math.sin(angle);z=.72+py*math.sin(angle)+pz*math.cos(angle)
  z+=bob+sway
  if frame>=22:
   angle=(frame-22)/5*math.pi/2;y,z=y*math.cos(angle)-(z-.05)*math.sin(angle),.05+y*math.sin(angle)+(z-.05)*math.cos(angle)
  scale=1.12 if 'giant' in features else 1.04 if 'muscle' in features else 1
  return (x*scale,y*scale,z*scale)
 def tri(a,b,c,color,bone='body'):
  out.append(([point(p,bone) for p in [a,b,c]],color))
 def tube(a,b,r1,r2,color,bone='body',n=5):
  axis=norm(sub(b,a));u=norm(cross(axis,(0,1,0) if abs(axis[1])<.9 else (1,0,0)));v=cross(axis,u)
  rings=[[(p[0]+r*(u[0]*math.cos(i*math.tau/n)+v[0]*math.sin(i*math.tau/n)),p[1]+r*(u[1]*math.cos(i*math.tau/n)+v[1]*math.sin(i*math.tau/n)),p[2]+r*(u[2]*math.cos(i*math.tau/n)+v[2]*math.sin(i*math.tau/n))) for i in range(n)] for p,r in [(a,r1),(b,r2)]]
  for i in range(n):
   j=(i+1)%n;tri(rings[0][i],rings[0][j],rings[1][j],color,bone);tri(rings[0][i],rings[1][j],rings[1][i],color,bone)
  for ring,center,reverse in [(rings[0],a,True),(rings[1],b,False)]:
   for i in range(1,n-1):
    ids=[0,i,i+1];ids.reverse() if reverse else None;tri(*(ring[k] for k in ids),color,bone)
 def ell(c,r,col,bone='body',n=6):
  rings=[]
  for z,rad in [(-.8,.48),(-.4,.94),(.45,.86),(.85,.42)]:rings.append([(c[0]+r[0]*rad*math.cos(i*math.tau/n),c[1]+r[1]*rad*math.sin(i*math.tau/n),c[2]+r[2]*z) for i in range(n)])
  for first,second in zip(rings,rings[1:]):
   for i in range(n):j=(i+1)%n;tri(first[i],first[j],second[j],col,bone);tri(first[i],second[j],second[i],col,bone)
  for ring,reverse in [(rings[0],True),(rings[-1],False)]:
   for i in range(1,n-1):
    ids=[0,i,i+1];ids.reverse() if reverse else None;tri(*(ring[k] for k in ids),col,bone)
 # A tapered torso, separated shoulder/forearm and thigh/shin segments avoid box-shaped bodies.
 tube((0,0,.43),(0,0,.70),width*.75,width,0,n=6)
 tube((0,0,.39),(0,0,.46),width*.8,width*.75,2,n=6)
 for side,suffix in [(-1,'l'),(1,'r')]:
  x=side*.065
  tube((x,0,.43),(x,.012,.245),.05,.037,0,'leg'+suffix,n=4)
  tube((x,.012,.245),(x,0,.065),.036,.027,3,'leg'+suffix,n=4)
  tube((x,-.01,.045),(x,.065,.04),.038,.03,3,'leg'+suffix,n=4)
  tube((side*width,0,.69),(side*(width+.035),.005,.55),.043 if heavy else .033,.027,0,'arm'+suffix,n=4)
  tube((side*(width+.035),.005,.55),(side*(width+.045),.06,.43),.027,.022,4,'arm'+suffix,n=4)
  ell((side*(width+.045),.06,.425),(.026,.03,.034),4,'arm'+suffix,n=4)
 tube((0,0,.70),(0,0,.765),.031,.03,4,n=5)
 ell((0,.005,.835),(.072,.064,.095),4,n=6)
 # Nose and eyes face +Y; models have actual facial geometry at the original game's scale.
 tri((-.012,.064,.826),(.012,.064,.826),(0,.09,.81),4)
 for x in [-.026,.026]:
  tri((x-.009,.063,.847),(x+.009,.063,.847),(x,.067,.84),3)
 if 'helmet' in features or 'mask' in features or 'rock' in features:ell((0,-.002,.868),(.078,.07,.068),0,n=6)
 else:
  tube((0,-.005,.87),(0,-.008,.919),.07,.04,1,n=6)
 if 'hair' in features or 'braid' in features:
  tube((0,-.055,.87),(0,-.068,.65 if female else .71),.052,.027,1,n=5)
 if 'beard' in features:tube((0,.041,.815),(0,.028,.751),.042,.012,1,n=5)
 if any(x in features for x in ['headband','tiara']):tube((0,0,.861),(0,0,.878),.074,.073,2,n=6)
 if 'hat' in features:
  tube((0,0,.913),(0,0,.924),.14,.14,0,n=7);tube((0,0,.92),(0,0,.984),.067,.05,0,n=6)
 if 'cap' in features:tube((0,-.01,.891),(0,-.062,.995),.079,.005,0,n=6)
 if 'hood' in features:ell((0,-.018,.856),(.089,.076,.105),0,n=6)
 if 'skirt' in features:tube((0,0,.49),(0,0,.28),width*.85,width*1.15,0,n=6)
 if 'cape' in features or 'coat' in features:
  a=(-width,-.04,.71);b=(width,-.04,.71);c=(width*1.45,-.11,.24);d=(-width*1.45,-.11,.24)
  tri(a,b,c,2);tri(a,c,d,2);tri(c,b,a,2);tri(d,c,a,2)
 if 'shield' in features or weapon=='shield':tube((-.19,.02,.57),(-.19,.07,.57),.13,.13,2,'arml',n=8)
 if 'ears' in features or 'horns' in features:
  for side in [-1,1]:tube((side*.055,0,.89),(side*.103,-.015,.98),.022,.001,2,n=4)
 if 'wings' in features:
  for side in [-1,1]:tri((side*.07,-.02,.7),(side*.33,-.02,.9),(side*.25,-.04,.5),5)
 if 'pack' in features:tube((0,-.075,.51),(0,-.075,.71),.07,.07,2,n=5)
 hand=(width+.045,.06,.43)
 if weapon in ['sword','greatsword','knife','saber']:
  length={'knife':.18,'sword':.4,'greatsword':.58,'saber':.47}[weapon];blade=6 if weapon=='saber' else 5
  tube(hand,(hand[0],.085,.53),.014,.014,3,'armr',n=4)
  tube((hand[0]-.045,.085,.53),(hand[0]+.045,.085,.53),.013,.013,2,'armr',n=4)
  tube((hand[0],.085,.53),(hand[0],.095,.53+length),.035 if weapon=='greatsword' else .018,.001,blade,'armr',n=4)
 elif weapon in ['spear','staff']:
  tube((hand[0],.06,.14),(hand[0],.06,1.13),.012,.012,1,'armr',n=4);tube((hand[0],.06,1.1),(hand[0],.06,1.26),.04,.001,6 if weapon=='staff' else 5,'armr',n=4)
 elif weapon in ['club','hammer','axe']:
  tube(hand,(hand[0],.08,.8),.015,.018,1,'armr',n=4)
  if weapon=='club':ell((hand[0],.08,.82),(.045,.045,.1),1,'armr',n=4)
  else:tube((hand[0]-.09,.08,.81),(hand[0]+.09,.08,.81),.055 if weapon=='hammer' else .025,.055,5,'armr',n=4)
 elif weapon in ['rifle','pistol','crossbow']:
  tube((hand[0],.02,.49),(hand[0],.31 if weapon=='rifle' else .22,.49),.025,.016,5,'armr',n=4)
  tube(hand,(hand[0],.095,.51),.02,.02,3,'armr',n=4)
  if weapon=='crossbow':tube((hand[0]-.13,.16,.49),(hand[0]+.13,.16,.49),.015,.015,1,'armr',n=4)
 elif weapon in ['bow','slingshot','fan']:
  for a,b in [((hand[0],.04,.42),(hand[0],.16,.64)),((hand[0],.16,.64),(hand[0],.04,.83))]:tube(a,b,.014,.012,2,'armr',n=4)
  tube((hand[0],.04,.42),(hand[0],.04,.83),.003,.003,5,'armr',n=3)
 elif weapon=='claws':
  for dx in [-.018,0,.018]:tube((hand[0]+dx,.06,.43),(hand[0]+dx,.21,.46),.006,.001,5,'armr',n=3)
 return out
def render(tris,palette,size=96,portrait=False):
 im=Image.new('RGB',(size,size),(41,43,49));zbuf=[-1e9]*(size*size);pix=im.load()
 for verts,col in tris:
  n=norm(cross(sub(verts[1],verts[0]),sub(verts[2],verts[0])));light=(.65 if portrait else .4)+(.35 if portrait else .6)*max(0,sum(a*b for a,b in zip(n,(-.4,.4,.8))))
  color=tuple(int(min(255,c*light)) for c in palette[col]);factor=2.4 if portrait else .77;offset=2.1 if portrait else .89;pts=[((x*.82-y*.57)*size*factor+size*.5,(x*.25+y*.36-z*.92)*size*factor+size*offset,x*.51+y*.74+z*.43) for x,y,z in verts]
  (ax,ay,az),(bx,by,bz),(cx,cy,cz)=pts;den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
  if abs(den)<1e-7:continue
  for yy in range(max(0,int(min(ay,by,cy))),min(size,int(max(ay,by,cy))+1)):
   for xx in range(max(0,int(min(ax,bx,cx))),min(size,int(max(ax,bx,cx))+1)):
    a=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/den;b=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/den;c=1-a-b;depth=a*az+b*bz+c*cz
    if min(a,b,c)>=0 and depth>zbuf[yy*size+xx]:zbuf[yy*size+xx]=depth;pix[xx,yy]=color
 return im
def generate():
 rows=json.loads((D/'catalog.json').read_text())['units'];reports=[];sheet=Image.new('RGB',(10*112,15*128),(26,28,34));sd=ImageDraw.Draw(sheet)
 for row in rows:
  colors=[COLORS[x] for x in row['palette']]+[COLORS['black'],(191,142,108),COLORS['steel'],COLORS[row['palette'][2]],(229,218,190)]
  if row['name'] in ['Korg','Hellboy','Neytiri','Ahsoka Tano']:colors[4]={'Korg':COLORS['gray'],'Hellboy':COLORS['red'],'Neytiri':COLORS['blue'],'Ahsoka Tano':COLORS['orange']}[row['name']]
  atlas=Image.new('RGBA',(128,16));d=ImageDraw.Draw(atlas)
  for i,col in enumerate(colors):d.rectangle((i*16,0,i*16+15,15),fill=(*col,255))
  name=row['model'];(A/f'{name}.sst').write_bytes(sst(atlas))
  tris=mesh(row,0);pc=len(tris);vc=pc*3;assert pc<=550,pc
  raw=bytearray(b'SSMF'+struct.pack('<HH7I',2,0,pc,vc,5,1,28,0,1))+ustr(row['name'])+struct.pack('<3f',0,0,.45)+struct.pack('<I',pc)+struct.pack('<%dI'%vc,*range(vc))
  raw+=ustr('hero')+struct.pack('<5I',0,0,pc,0,vc)+ustr('textures\\'+name)
  for tag in ['attack','impact_00','impact_01','water_ripple_00','weapon_mount_00']:raw+=ustr(tag)
  for frame in range(28):
   ts=mesh(row,frame);assert len(ts)==pc;data=[];coords=[]
   for verts,col in ts:
    n=norm(cross(sub(verts[1],verts[0]),sub(verts[2],verts[0])))
    for p in verts:coords.append(p);data.extend((*p,*n,(col*16+8)/128,.5))
   box=[min(p[i] for p in coords) for i in range(3)]+[max(p[i] for p in coords) for i in range(3)]
   raw+=struct.pack('<f',1.5)+struct.pack('<%df'%len(data),*data)+struct.pack('<15f',0,.12,.7,0,0,.8,0,0,.5,0,0,.025,.14,.16,.5)+struct.pack('<16f',1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1)+struct.pack('<6f',*box)
  (A/f'{name}.cem').write_bytes(raw);icon=render(tris,colors,portrait=True).resize((64,64),Image.Resampling.LANCZOS);dr=ImageDraw.Draw(icon);dr.rectangle((0,0,63,63),outline=(176,171,145),width=2);dr.line((2,61,61,61),fill=(18,18,21),width=2)
  (A/f'but_{name}.sst').write_bytes(sst(icon));(A/f'but_{name}.png').write_bytes(b'') if False else None
  x=(row['index']%10)*112;y=(row['index']//10)*128;sheet.paste(render(tris,colors), (x+8,y));sd.text((x+3,y+96),row['name'][:18],fill=(230,228,216));sd.text((x+3,y+111),str(row['epoch'])+' / '+str(pc)+' tris',fill=(160,168,176))
  reports.append(dict(id=row['id'],name=row['name'],triangles=pc,frames=28,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
  if row['index']%10==9:print('epoch',row['epoch'],'done',flush=True)
 sheet.save(D/'roster-preview.png');(D/'models.json').write_text(json.dumps(reports,indent=2)+'\n');print('range',min(r['triangles'] for r in reports),max(r['triangles'] for r in reports))
if __name__=='__main__':generate()
