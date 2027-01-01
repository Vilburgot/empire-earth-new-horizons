"""Prepare the 150-unit expansion in isolation. Does not modify the installed game."""
from hero_tables import *
W=Path.cwd();R=W/'outputs/empire-earth-gold-customizations';OUT=W/'work/hero-expansion';OUT.mkdir(exist_ok=True)
catalog=json.loads((R/'assets/heroes/catalog.json').read_text())['units']
def patch_language(path,updates):
 pe=pefile.PE(str(path));blocks={}
 for id,text in updates.items():
  block=id//16+1
  if block not in blocks:blocks[block]=string_block(pe,block)
  assert blocks[block][id%16] in ['',text],(id,blocks[block][id%16]);blocks[block][id%16]=text
 pe.close();k=ctypes.WinDLL('kernel32',use_last_error=True)
 k.BeginUpdateResourceW.argtypes=[ctypes.c_wchar_p,ctypes.c_bool];k.BeginUpdateResourceW.restype=ctypes.c_void_p
 k.UpdateResourceW.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_ushort,ctypes.c_void_p,ctypes.c_uint];k.UpdateResourceW.restype=ctypes.c_bool
 k.EndUpdateResourceW.argtypes=[ctypes.c_void_p,ctypes.c_bool];k.EndUpdateResourceW.restype=ctypes.c_bool
 h=k.BeginUpdateResourceW(str(path),False);assert h
 try:
  for block,strings in blocks.items():
   raw=b''.join(struct.pack('<H',len(s.encode('utf-16le'))//2)+s.encode('utf-16le') for s in strings);buffer=ctypes.create_string_buffer(raw)
   assert k.UpdateResourceW(h,6,block,1033,buffer,len(raw))
 except BaseException:k.EndUpdateResourceW(h,True);raise
 assert k.EndUpdateResourceW(h,False)
def prepare(key,folder,schema):
 dat_read.DATS=str(W/schema);game=G/folder;dest=OUT/key;dest.mkdir(exist_ok=True)
 def read(n):
  p=game/'Data/db'/f'{n}.dat';return p.read_bytes() if p.exists() else ssa.resource(game/'Data/data.ssa',f'db/{n}.dat')
 def put(rel,data):p=dest/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 o=Table('dbobjects',read('dbobjects'));t=Table('dbtechtree',read('dbtechtree'),True);b=Table('dbbuttons',read('dbbuttons'));graphics=read('dbgraphics');grows=read_graphics(graphics);newg=[];strings={};plans=[]
 slots=[k for k in o.fields if k.startswith('dbtechtree.dat:0 #')];production={id:[o.by(id)[k] for k in slots if o.by(id)[k]>=0] for id in [34,54]}
 free=sorted(set(range(1,768 if key=='ee' else 891))-{r['ID'] for r in o.rows},key=lambda n:(n<724,n))
 assert len(free)>=(140 if key=='ee' else 150)
 # Keep the original archery building available; its original units keep their original availability.
 arch=t.by(o.by(54)['dbtechtree.dat:0']);arch.set(**{'Ending epoch':14 if key=='ee' else 15})
 used={(e,p):set() for e in range(15) for p in [34,54]}
 for e,p in used:
  for node in t.rows:
   if node['ID'] in production[p] and node['Starting epoch']<=e<=node['Ending epoch'] and node['dbbuttons.dat:0']>=0:
    used[e,p].add(b.by(node['dbbuttons.dat:0'])['Position'])
 for row in catalog[:140 if key=='ee' else 150]:
  row=dict(row);idx=row['index'];row['catalog_id']=row['id'];id=row['id']=free[idx];epoch=row['epoch'];weapon=row['weapon'];prod=row['producer'];name=row['name'];ranged=weapon in ['bow','crossbow','slingshot','staff','fan']
  # Native melee, archer and gun infantry attack implementations retain their normal projectile/impact rules.
  if ranged:donor=170
  elif weapon in ['rifle','pistol']:donor=31 if epoch<12 else 150
  else:donor=20 if epoch<3 else 24
  source=o.by(donor);node=t.by(source['dbtechtree.dat:0']);group=epoch
  tid=max(v['ID'] for v in t.groups[group])+1;bid=max(v['ID'] for v in b.rows)+1;gid=max(v['numbers'][1] for v in grows)+1+idx
  available=[p for p in range(1,41) if p not in used[epoch,prod]];assert available,(epoch,prod);position=available[0];used[epoch,prod].add(position)
  button=b.add(source['dbbuttons.dat:0'],bid,Name=name,Texture='textures\\but_'+row['model'],Position=position)
  hp=int((155+epoch*48)*(1.12 if 'armor' in row['features'] or 'muscle' in row['features'] else .94 if ranged else 1))
  damage=int((11+epoch*4)*(1.2 if weapon in ['greatsword','hammer','axe'] else .8 if ranged else 1))
  gold=100+epoch*20;iron=0 if epoch<2 else 50+epoch*15;food=110+epoch*12
  new=t.add(node['ID'],tid,group,Name=name,**{'Starting epoch':epoch,'Ending epoch':epoch,'Event ID':-1,'Object ID':id,'Is object?':1,'Language ID':row['description_string'],'dbbuttons.dat:0':bid,'Only in scenario':0,'Unlocked by tech':-1,'Unlocked by power':0,'Food cost':food,'Wood cost':60 if ranged else 0,'Stone cost':0,'Gold cost':gold,'Iron cost':iron,'Build time':45000+epoch*1500,'Last build object':prod,'Num of tech builders':1,'Hotkey ID':-1});new.extra=struct.pack('<i',prod)
  unit=o.add(donor,id,Name=name,Health=hp,Attack=damage,Speed=.45 if epoch<7 else .5,**{'Language ID':row['name_string'],'dbgraphics.dat:0':gid,'dbbuttons.dat:0':bid,'dbtechtree.dat:0':tid,'Num techs it can build':0,'Graphic size':.43,'Population count':2,'Build rate':0.,'Iron gather rate':0.,'Gold gather rate':0.,'Stone gather rate':0.,'Wood gather rate':0.,'Hunt gather rate':0.,'Forage gather rate':0.,'Farm gather rate':0.,'Carry capacity':0.,'Morale bonus':0})
  # The improvement table stays the donor's: the engine indexes dbupgrade.dat with it and never checks for -1.
  assert unit['Updrade ID']>0
  for slot in slots:unit.set(**{slot:-1})
  # Avoid inheriting swordsman's obsolete upgrade or scenario-power effects; clone native damage family.
  for field in ['dbareaeffect.dat:0','dbareaeffect.dat:0 #2','dbareaeffect.dat:0 #3','dbareaeffect.dat:0 #4']:unit.set(**{field:0})
  if ranged:unit.set(**{'Max range':4.5+min(epoch,12)*.18,'Min range':0.})
  if weapon in ['rifle','pistol']:unit.set(**{'Max range':5.5 if weapon=='rifle' else 3.8,'Min range':0.})
  production[prod].append(tid)
  original=next(g for g in grows if g['numbers'][1]==source['dbgraphics.dat:0']);gs=original['strings'][:];gs[0]=(name+'\0').encode();gs[1]=('models\\'+row['model']+'\0').encode();gs[2]=('textures\\'+row['model']+'\0').encode()
  for i in range(3,32):gs[i]=b'\0'
  fixed=bytearray(original['fixed']);label=name.encode();fixed[:100]=label+b'\0'*(100-len(label));struct.pack_into('<ii',fixed,100,max(v['numbers'][0] for v in grows)+1+idx,gid)
  for off,first,last,speed in [(120,14,21,110),(160,2,13,70),(200,0,1,500),(240,0,1,500),(280,22,27,140)]:struct.pack_into('<4i',fixed,off,1,first,last,speed)
  struct.pack_into('<i',fixed,144,18) # attack contact frame
  struct.pack_into('<2i',fixed,308,27,27) # corpse still frame
  # These heroes have no mining/carrying alternate models.
  fixed[368:648]=bytes(280)
  newg.append(b''.join(struct.pack('<I',len(s))+s for s in gs)+fixed)
  strings[row['name_string']]=name;strings[row['description_string']]=f"{name}. Inspired by {row['source']}. Recruit in {row['epoch_name']} at {'Barracks' if prod==34 else 'Archery Range'}. {hp} HP; {damage} attack; 2 population. Costs {food} food, {gold} gold, {iron} iron"+(', 60 wood.' if ranged else '.')
  plans.append(dict(**row,tech=tid,button=bid,position=position,graphic=gid,donor=donor,hp=hp,attack=damage,food=food,gold=gold,iron=iron,wood=60 if ranged else 0,build_time_ms=45000+epoch*1500))
 for prod,refs in production.items():
  assert len(refs)<=len(slots),(prod,len(refs));obj=o.by(prod);obj.set(**{'Num techs it can build':len(refs)})
  for i,slot in enumerate(slots):obj.set(**{slot:refs[i] if i<len(refs) else -1})
 # This loader's second pass walks by row index. Fill vacant indexed rows instead of
 # appending beyond the native table, and retain every existing defined object.
 defined={r['ID']:r for r in o.rows if r['ID']>=0};blank=o.rows[0]
 o.rows=[defined.get(i) or blank.clone() for i in range(max(defined)+1)];o.groups=[o.rows]
 for name,table in [('dbobjects',o),('dbbuttons',b),('dbtechtree',t)]:
  data=table.bytes();assert Table(name,data,name=='dbtechtree').bytes()==data;put('Data/db/'+name+'.dat',data)
 put('Data/db/dbgraphics.dat',struct.pack('<I',len(grows)+len(newg))+graphics[4:]+b''.join(newg));assert len(read_graphics((dest/'Data/db/dbgraphics.dat').read_bytes()))==len(grows)+len(plans)
 put('Language.dll',(game/'Language.dll').read_bytes());patch_language(dest/'Language.dll',strings)
 for row in plans:
  for ext,subdir,prefix in [('cem','Models',''),('sst','Textures',''),('sst','Textures','but_')]:
   filename=prefix+row['model']+'.'+ext;put('Data/'+subdir+'/'+filename,(R/'assets/heroes/generated'/filename).read_bytes())
 report=dict(game=key,units=plans,producer_counts={str(p):len(r) for p,r in production.items()},staged_only=True)
 (dest/'plan.json').write_text(json.dumps(report,indent=2)+'\n');print(key,len(plans),report['producer_counts'])
if __name__=='__main__':
 prepare('ee','Empire Earth','work/ageofai-source/local/games/ee/dats')
 prepare('aoc','Empire Earth - The Art of Conquest','work/dats-aoc')
