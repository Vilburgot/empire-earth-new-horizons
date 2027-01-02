from generate_nh277_stock_style import Mesh,trim,normal,icon,sst,string
from PIL import Image,ImageDraw
import numpy as np, math,struct,json
from pathlib import Path
D=Path('work/robots-local')
A=D/'assets'
A.mkdir(exist_ok=True,parents=True)
names=[
'Rivet Piston Ember Flint Torch Anvil Forge Bastion Rampart Hammer Sledge Quake Breaker Grizzly Bulwark Echo Prism Needle Vector Cipher Beacon Shard Comet Raptor Pulse Vortex Magnet Tempestus Overclock Mainframe',
'Quark Muon Neutron Isotope Photon Carbide Mantle Obsidian Onyx Tungsten Caldera Landslide Furnace Bedrock Monolith Glimmer Spectre Mirage Parallax Halogen Helix Spindle Swarm Quartz Crystal Cascade Reactor Aurora Dynamo Singularity',
'Pulsar Meteor Eclipse Zenith Quasar Aphelion Solstice Nebula Zodiac Orbit Typhoon Rift Stratos Meteorite Supernova Perihelion Umbra Corona Plasma Meridian Horizon Stellar Gravity Transit Astrolabe Eclipsefall Magnetar Equinox Starforge Ultron']
roles=['Recon','Sentinel','Siege','Stalker','Lancer','Titan']
catalog=[]
for era,line in enumerate(names):
 assert len(line.split())==30
 for j,word in enumerate(line.split()):
  n=era*30+j
  role=j//5; rank=j%5; boss=n==89
  cost=(180+era*135+rank*49+[0,95,165,55,105,205][role])
  catalog.append(dict(name=word+' '+roles[role] if not boss else word,model=f'nh_rbt_{n:02}',epoch=era+12,
    producer=69 if j<15 else 586,role=role,variant=rank,
    hp=250000 if boss else int(([820,2100,1550,1020,1260,2800][role]+rank*126)*(1+.52*era)),
    attack=2500 if boss else int(([62,97,181,75,115,168][role]+rank*11)*(1+.45*era)),
    reach=13 if boss else [5,4,9,6,8,6][role]+rank%2,
    speed=1.45 if boss else [1.25,.72,.55,1.13,.87,.64][role]+.025*era,
    reload=.65 if boss else [1.24,1.7,3.3,1.15,1.9,2.18][role],
    gold=25000 if boss else cost,iron=30000 if boss else cost+80+25*role,time=180000 if boss else 20000+cost*38))
(D/'catalog.json').write_text(json.dumps(catalog,indent=2))
def sheet(r):
 k=r['variant'];e=r['epoch']-12
 base=[(147,128,82),(98,138,157),(162,91,62),(116,146,109),(154,148,153)][k]
 if r['name']=='Ultron':base=(139,155,169)
 a=Image.new('RGB',(128,128))
 for i,col in enumerate([base,(162,170,177),(213,213,213),(43,49,55),(245,66,19) if r['name']=='Ultron' else [(255,180,38),(50,240,233),(206,106,255)][e],(80,90,97),(236,234,217),(25,26,29)]):
  y,x=np.mgrid[0:32,0:32]
  z=30*np.sin(x*.2)+23*np.cos(y*.142)+54*np.exp(-((x-10)**2)/9)-30*(y>26)
  if i==4:z=z*.27
  if not r["name"]=="Ultron" and i in (0,1,3,5):z=z*.72-17
  t=Image.fromarray(np.clip(np.array(col)+z[:,:,None],0,255).astype('uint8'))
  p=ImageDraw.Draw(t)
  if i in (0,3,5) and r["name"]!="Ultron":
   p.rectangle((2,3,29,28),outline=(54,57,57))
   for b in (5,26):p.line((4,b,27,b),fill=(193,194,170))
  if i==5:
   for b in range(8,26,4):p.line((6,b,25,b),fill=(27,26,27),width=2)
  a.paste(t,((i%4)*32,(i//4)*32))
 return a
def make(r):
 m=Mesh();groups=[]
 role,k,e=r['role'],r['variant'],r['epoch']-12
 boss=r['name']=='Ultron'
 def group(g):groups.extend([g]*(len(m.triangles)-len(groups)))
 # rings (height, transverse radius, depth radius, x, y) in world space
 def shell(rows,mat,n=6,cap=True):
  if boss:n=min(n,6)
  elif n==8:n=7
  prev=None
  for i,(z,w,d,x,y) in enumerate(rows):
   pts=[(x+w*math.cos((j+.5)*math.tau/n),y+d*math.sin((j+.5)*math.tau/n),z) for j in range(n)]
   if prev is not None:
    for j in range(n):
     a=(j+1)%n
     m.polygon([prev[j],prev[a],pts[a],pts[j]],mat if type(mat)==int else mat[i-1])
   elif cap and z>.005 and (z>.86 or w>.145):m.polygon(pts[::-1],3)
   prev=pts
  if cap and (z>.85 or w>.078 or z<.12 or spider or z>.52 and not boss):m.polygon(pts,1 if mat not in (3,4,7) else mat)
 def rod(a,b,w,d,c,n=5):
  if n==5:n=4
  x,y,z=a;X,Y,Z=b
  if z>Z:x,y,z,X,Y,Z,w,d=X,Y,Z,x,y,z,d,w
  L=math.dist(a,b);u=((X-x)/L,(Y-y)/L,(Z-z)/L)
  h=math.hypot(u[1],u[2]);v=(0,u[2]/h,-u[1]/h) if h else (0,1,0)
  t=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
  rings=[]
  for p,q in ((a,w),(b,d)) if a[2]<=b[2] else ((b,w),(a,d)):
   rings.append([tuple(p[i]+q*(v[i]*math.cos(j*math.tau/n)+t[i]*math.sin(j*math.tau/n)) for i in range(3)) for j in range(n)])
  lo,hi=rings
  for j in range(n):
   a=(j+1)%n
   m.polygon([lo[j],lo[a],hi[a],hi[j]],c)
  if c==7 or max(w,d)>.032:m.polygon(hi,4 if c==7 else c)
 def lens(x,y,z,w,h,c):
  m.polygon([(x-w,y,z),(x-.64*w,y+.005,z-h),(x+.64*w,y+.005,z-h),(x+w,y,z),(x+.66*w,y+.005,z+h),(x-.66*w,y+.005,z+h)],c)
 def blade(a,b,c,w,mat):
  mid=tuple((x+y+z)/3 for x,y,z in zip(a,b,c))
  for side in (-1,1):
   p=(mid[0],mid[1]+w*side,mid[2])
   for i,j in ((a,b),(b,c),(c,a)):m.polygon([i,j,p] if side>0 else [j,i,p],mat)
 # Chrome humanoid, segmented breastplate, floating collar and double forearm blades
 spider=role in (2,3)
 if boss:
  shell([(.552,.062,.056,0,0),(.631,.146,.092,0,-.016),(.718,.092,.062,0,-.022),(.812,.113,.079,0,-.012),(.935,.196,.124,0,.005),(.991,.179,.088,0,-.009),(1.014,.074,.064,0,0)],[0,1,5,0,1,0],8)
  shell([(1.004,.048,.042,0,0),(1.042,.053,.045,0,.008),(1.072,.043,.047,0,.018)],3)
  shell([(1.036,.037,.054,0,.052),(1.094,.073,.081,0,.046),(1.158,.069,.073,0,.032),(1.191,.037,.043,0,.024)],[1,0,1],8)
  lens(0,.129,1.111,.056,.023,7)
  lens(0,.119,1.063,.033,.016,5)
  for s in (-1,1):
   lens(.029*s,.137,1.114,.019,.006,4)
   shell([(.857,.047,.024,s*.074,.081),(.929,.095,.047,s*.085,.088),(.971,.072,.029,s*.086,.065)],1)
   for j in range(3):
    z=.838+j*.037
    rod((s*(.087+j*.012),.082,z),(s*(.129+j*.016),.052,z+.015),.009,.012,3,4)
   rod((s*.034,.072,.681),(s*.045,.086,.82),.017,.012,1)
   rod((s*.072,.025,1.09),(s*.075,.021,1.14),.012,.009,2,4)
  group(0)
  for s in (-1,1):
   shell([(.321,.043,.043,s*.109,.044),(.495,.083,.084,s*.103,.004),(.604,.075,.082,s*.072,-.009),(.641,.051,.046,s*.066,-.018)],0)
   rod((s*.109,.041,.285),(s*.109,.058,.346),.043,.046,3)
   shell([(.069,.034,.034,s*.138,-.028),(.185,.046,.049,s*.129,-.025),(.259,.064,.066,s*.114,-.012),(.308,.038,.04,s*.111,.035)],[5,1,0])
   shell([(.278,.022,.022,s*.109,.076),(.319,.048,.033,s*.109,.083),(.351,.033,.024,s*.11,.07)],1,5)
   shell([(.003,.057,.101,s*.139,.029),(.045,.054,.103,s*.139,.026),(.092,.033,.048,s*.139,-.017)],[3,0])
   rod((s*.138,.014,.092),(s*.116,.056,.251),.009,.021,1,4)
   group(s)
   shell([(.895,.043,.042,s*.233,-.019),(.969,.087,.095,s*.214,-.012),(1.018,.045,.062,s*.192,-.013)],1)
   shell([(.728,.039,.044,s*.295,-.064),(.845,.063,.069,s*.255,-.024),(.934,.051,.053,s*.227,-.012)],0)
   rod((s*.295,-.065,.718),(s*.279,-.042,.762),.041,.042,3)
   shell([(.574,.034,.042,s*.287,.124),(.692,.069,.076,s*.306,.008),(.738,.046,.043,s*.294,-.052)],1)
   rod((s*.283,.113,.592),(s*.281,.179,.544),.034,.039,5)
   for z,y in ((.616,.082),(.718,-.025)):
    blade((s*.34,y,z+.034),(s*.335,y,z-.032),(s*.352,y+.264,z+.025),.023,1)
   group(s*2)
  return m,groups
 # Four articulated ground frames, a siege crawler and a low slung spider.
 spider=role in (2,3)
 heavy=role in (1,5)
 h=[.475,.421,.236,.297,.561,.492][role]+e*.022
 w=[.129,.229,.267,.151,.137,.268][role]*(.91+k*.041)
 deep=[.112,.161,.26,.191,.118,.185][role]
 z=h+[.214,.305,.155,.139,.261,.354][role]
 shell([(h-.055,w*.53,deep*.59,0,-.042),(h+.009,w*.76,deep*.72,0,-.027),(z-.061,w*1.12,deep,0,.011),(z,w*.74,deep*.86,0,-.02)],[3,0,1],8)
 lens(0,deep+.011,z-.07,w*.66,.041,3)
 lens(0,deep+.021,z-.071,w*.46,.009,4)
 if not spider:
  shell([(z-.016,.063,.074,0,.021),(z+.077,.099,.089,0,.037),(z+.117+e*.013,.056,.057,0,.018)],[3,1],6)
  lens(0,.13,z+.061,.069,.021,7);lens(0,.137,z+.062,.05,.01,4)
 else:
  shell([(z-.01,.128,.143,0,-.051),(z+.079,.088,.115,0,-.079)],5)
 if k==1 or k==4:rod((-.072,-.08,z-.037),(-.107,-.128,z+.188),.015,.004,3,4)
 if k==2 or k==3:rod((0,-deep*.7,z-.045),(0,-deep-.046,z+.083),.078,.055,5)
 for s in (-1,1):
  if role==2:
   x=s*.099
   rod((x,-.212,z+.049),(x,.507,z+.197),.071,.032,3)
   rod((x,.433,z+.182),(x,.534,z+.202),.046,.044,0)
  if role==0 or e==2:
   blade((s*w*.45,-.09,h),(s*w,-.128,z+.048),(s*(w+.148+.023*k),-.281,z+.13+.067*e),.047,0)
  if role==4 and s==1:
   rod((w,-.15,z+.022),(w,.625,z+.122),.057,.018,5)
   rod((w,.509,z+.107),(w,.654,z+.124),.024,.023,7)
  if role==5:
   rod((s*.198,-.18,z-.089),(s*.246,.105,z+.092),.114,.104,5,6)
   for i in (-1,1):rod((s*.236+.037*i,.064,z+.059),(s*.246+.037*i,.128,z+.106),.027,.024,7,4)
 group(0)
 for s in (-1,1):
  if spider:
   for q in (-1,1):
    a=(s*w*.62,q*.108,h+.026);b=(s*(w+.097),q*.203,h+.077);c=(s*(w+.168),q*.283,.037)
    rod(a,b,.061,.049,0);rod(b,c,.057,.017,3)
    rod(b,(s*(w+.138),q*.249,h*.45),.067,.039,2)
    rod(c,(c[0],c[1]+.024,.003),.026,.047,5)
  else:
   hip=w*.468;foot=hip+.063
   shell([(h*.51,.04,.048,s*foot,.098),(h*.74,.055+w*.112,.078,s*(hip+.034),.018),(h,.047+w*.094,.063,s*hip,-.052)],[0,5],5)
   rod((s*foot,.082,h*.58),(s*foot,-.064,.122),.058,.038,3)
   rod((s*foot,.081,h*.58),(s*foot,-.015,.166),.067,.051,1)
   rod((s*foot,-.064,.137),(s*foot,.027,.028),.029,.053,5)
   shell([(.002,.068,.119,s*foot,.059),(.065,.047,.079,s*foot,.017)],0,5)
  group(s)
  x=s*(w+.051)
  if spider:
   rod((s*w*.52,-.026,h+.038),(s*w*.711,.256,z+.012),.047,.024,7)
  else:
   shell([(z-.144,.054,.079,x,.008),(z-.028,.103 if heavy else .078,.111,x,.0),(z+.053,.061,.066,x-.025*s,-.035)],[2,0],6)
   rod((x,.03,z-.053),(x*1.184,-.049,h+.022),.054,.038,3)
   barrel=.227+.046*k+(.116 if role==4 else 0)
   if role==1 and s<0:
    shell([(h-.153,.074,.047,x,.139),(h+.064,.164,.068,x,.158),(z,.116,.039,x,.118)],[0,2])
   else:
    rod((x*1.184,-.038,h+.022),(x,.15,h+.08),.066,.082,0)
    rod((x,.129,h+.077),(x,barrel,h+.129),.048,.027,7)
    if k in (1,3):rod((x,.115,h+.126),(x,barrel,h+.179),.036,.022,5)
  if spider:x=s*w*.65
  if e==1:rod((x,-.107,z-.139),(x,-.124,z+.097),.041,.024,1)
  if e==2:blade((x,0,z-.131),(x,.044,z+.056),(x+s*.1,-.061,z+.198),.028,2)
  group(s*2)
 return m,groups
def pack(r,m,groups):
 order=[];verts=[];parts=[]
 for team in (False,True):
  v={};start=len(order)//3
  for (pts,uv,k),g in zip(m.triangles,groups):
   if (k==2)!=team:continue
   nn=normal(pts)
   for p,(u,z) in zip(pts,uv):
    order.append(v.setdefault((*p,*nn,(k%4+u)/4,(k//4+1-z)/4,g),len(v)))
  parts.append((start,len(order)//3-start,len(verts),len(v)));verts.extend(v)
 n=len(order)//3
 assert all(t[1]>0 for t in parts) and n<900 and len(groups)==len(m.triangles)
 tags=['attack','impact_00','impact_01','water_ripple_00','weapon_mount_00']
 b=bytearray(b'SSMF'+struct.pack('<HH7I',2,0,n,len(verts),len(tags),2,32,0,1))
 b+=string(r['model'])+struct.pack('<3fI',0,0,.5,n)+np.asarray(order,'<u4').tobytes()
 for label,part in zip(('','player color'),parts):b+=string(label)+struct.pack('<5I',0,*part)+string('textures\\'+r['model'])
 for tag in tags:b+=string(tag)
 a=np.array(verts);g=a[:,8];arm=abs(g)==2;leg=abs(g)==1
 for f in range(32):
  v=a[:,:8].copy()
  if f<=16:
   phase=(f-1)*math.tau/16 if f else 0
   stride=g[leg]*np.where(a[leg,1]<0,-1,1) if r['role'] in (2,3) else g[leg]
   v[leg,1]+=.123*stride*math.sin(phase)*np.clip(1-v[leg,2]/.55,0,1)
   v[leg,2]+=.072*np.maximum(0,stride*math.cos(phase))*np.clip(1-v[leg,2]/.55,0,1) if f else 0
   v[arm,1]-=.032*g[arm]*math.sin(phase)
   v[~leg,2]+=.016*abs(math.sin(phase))
  elif f<=22:
   if r['name']=='Ultron':
    angle=[.42,1.25,1.28,1.18,.87,.38][f-17]
    rot=np.array([[1,0,0],[0,math.cos(angle),-math.sin(angle)],[0,math.sin(angle),math.cos(angle)]])
    pivot=np.array([0,0,.949])
    v[arm,:3]=(v[arm,:3]-pivot)@rot.T+pivot
    v[arm,3:6]=v[arm,3:6]@rot.T
   v[arm,1]-=[0,.09,.061,.04,.018,0][f-17]
   v[~leg,2]+=.013*math.sin((f-17)*math.pi/5)
  else:
   theta=(f-23)*math.pi/16
   rot=np.array([[1,0,0],[0,math.cos(theta),-math.sin(theta)],[0,math.sin(theta),math.cos(theta)]])
   v[:,:3]=v[:,:3]@rot.T;v[:,3:6]=v[:,3:6]@rot.T
   v[:,2]-=v[:,2].min()
  muzzle=v[arm,:3][v[arm,1].argmax()]
  b+=struct.pack('<f',1.65)+v.astype('<f4').tobytes()+np.array([muzzle,[0,0,.44],[0,0,.65],[0,0,0],muzzle],'<f4').tobytes()+np.eye(4,dtype='<f4').tobytes()+np.r_[v[:,:3].min(0),v[:,:3].max(0)].astype('<f4').tobytes()
 return b,n
if __name__=='__main__':
 for r in catalog:
  m,g=make(r);raw,n=pack(r,m,g)
  t=sheet(r);name=r['model']
  (A/(name+'.cem')).write_bytes(raw)
  (A/(name+'.sst')).write_bytes(sst(t))
  ImageDraw.Draw(t).rectangle((64,0,95,31),(55,94,213))
  im=icon(m,t,160)
  im.save(D/(name+'.png'))
  (A/('but_'+name+'.sst')).write_bytes(sst(im.resize((64,64),Image.Resampling.LANCZOS)))
  r['triangles']=n
 (D/'catalog.json').write_text(json.dumps(catalog,indent=2))
 print('OK',len(catalog))
