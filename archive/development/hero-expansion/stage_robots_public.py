from stage_nh277_stock_armory import *
D=W/'work/setup-build-2.7.7-public'
assets=W/'work/robots-local/assets'
P=D/'payload'
assert not P.exists()
shutil.copytree(STAGE/'payload',P)
m=json.loads((P/'manifest.json').read_bytes())
catalog=json.loads((assets.parent/'catalog.json').read_bytes())
games={key:G/info['folder'] for key,info in m['games'].items()}
def stage(key,folder,layout):
 dat_read.DATS=str(W/layout)
 source=STAGE/"staged"/folder

 out=D/key
 out.mkdir(exist_ok=True)
 def read(n):return (source/DB/(n+'.dat')).read_bytes()
 obj=Table('dbobjects',read('dbobjects'));buttons=Table('dbbuttons',read('dbbuttons'))
 tech=Table('dbtechtree',read('dbtechtree'),True)
 raw=read('dbgraphics');gr=read_graphics(raw)
 gid=max(r['numbers'][1] for r in gr);seq=max(r['numbers'][0] for r in gr)
 graphic=next(r for r in gr if r['numbers'][1]==753)
 bid=max(r['ID'] for r in buttons.rows)
 slots=[k for k in obj.fields if k.startswith('dbtechtree.dat:0 #')]
 menus={p:[obj.by(p)[k] for k in slots if obj.by(p)[k]>=0] for p in (69,586)}
 lang={};extra=[];plan={};last=14 if key=='aoc' else 13
 assert len(obj.rows)==960
 for i,r0 in enumerate(catalog[:30*(last-11)]):
  r=dict(catalog[-1] if i==59 and last==13 else r0)
  e=r['epoch']=r0['epoch'];p=r['producer'];name=r['name'];boss=name=='Ultron'
  id=960+i; lid=63800+i;lang[lid]=name
  position=([6,7,8,9,10,11,12,13,14,15,21,22,23,24,25])[i%15]
  donor=obj.by([161,269,269,161,269,269][r['role']])
  bid+=1;gid+=1;seq+=1
  buttons.add(donor['dbbuttons.dat:0'],bid,Name=name,Texture='textures\\but_'+r['model'],Position=position)
  tid=(e+1)*1000+len(tech.groups[e])-1
  node=tech.add(donor['dbtechtree.dat:0'],tid,e,Name=name,**{'Starting epoch':e,'Ending epoch':e,'Object ID':id,'Language ID':lid,'dbbuttons.dat:0':bid,'Event ID':-1,'Only in scenario':0,'Unlocked by tech':0,'Unlocked by power':0,'Food cost':0,'Wood cost':0,'Gold cost':r['gold'],'Iron cost':r['iron'],'Stone cost':0,'Build time':r['time'],'Last build object':p,'Num of tech builders':1,'Hotkey ID':-1})
  node.extra=struct.pack('<i',p)
  menus[p].append(tid)
  unit=obj.add(donor['ID'],id,Name=name,Health=r['hp'],Attack=r['attack'],Speed=r['speed'],**{'Language ID':lid,'dbgraphics.dat:0':gid,'dbbuttons.dat:0':bid,'dbtechtree.dat:0':tid,'Num techs it can build':0,'Graphic size':1.24 if boss else .78+.034*r['role'],'Max range':r['reach'],'Attack reload time':r['reload'],'Health regeneration':500 if boss else 0,**{s:-1 for s in slots}})
  strings=graphic['strings'][:]
  strings[:3]=[name.encode(),('models'+chr(92)+r['model']).encode(),('textures'+chr(92)+r['model']).encode()]
  fixed=bytearray(graphic['fixed']);fixed[:100]=name.encode().ljust(100,b'\0')
  struct.pack_into('<ii',fixed,100,seq,gid)
  extra.append(b''.join(struct.pack('<I',len(s))+s for s in strings)+fixed)
  plan[id]=dict(r,epochs=[e,e],position=position,tech=tid,graphic=gid)
 for p,ids in menus.items():
  assert len(ids)<len(slots)
  obj.by(p).set(**{'Num techs it can build':len(ids),**{s:ids[j] if j<len(ids) else -1 for j,s in enumerate(slots)}})
 dest=out/'Language.dll'
 shutil.copyfile(source/'Language.dll',dest)
 patch_language(dest,lang)
 files={'Language.dll':dest.read_bytes(),DB+'dbobjects.dat':obj.bytes(),DB+'dbtechtree.dat':tech.bytes(),DB+'dbbuttons.dat':buttons.bytes(),DB+'dbgraphics.dat':struct.pack('<I',len(gr)+len(extra))+raw[4:]+b''.join(extra)}
 for rel,data in files.items():
  f=out/rel;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(data)
  assert b'nh_gta_local_palette' not in data
  row=next(q for q in m['games'][key]['patches'] if q['target']==rel)
  baseline=(W/'work/release-baseline'/key/rel).read_bytes() if row['source']=='file' else None
  vanilla=original(row,games[key]/rel,games[key],games,baseline)
  assert digest((source/rel).read_bytes())==row['target_sha256']
  patch=bsdiff4.diff(vanilla,data)
  assert apply(vanilla,patch,len(data))==data
  (P/row['patch']).write_bytes(patch)
  row.update(target_sha256=digest(data),target_size=len(data),patch_sha256=digest(patch))
 (out/'plan.json').write_text(json.dumps(plan,indent=2))
 print(key,len(plan),len(obj.rows),gid)
for key,(folder,exe,layout) in GAMES.items():stage(key,folder,layout)

items={r['target']:r for r in m['runtime']}
for path in [BASE/'stock-style-art',assets]:
 for src in path.iterdir():
  if src.suffix not in ('.cem','.sst'):continue
  target='Data/'+('Models/' if src.suffix=='.cem' else 'Textures/')+src.name
  file='runtime/'+target
  if target not in items:
   assert 'nh_rbt_' in target
   items[target]=dict(target=target,file=file)
   m['runtime'].append(items[target])
  dest=P/file
  shutil.copyfile(src,dest)
  items[target].update(bytes=dest.stat().st_size,sha256=digest(dest.read_bytes()))
assert len([t for t in items if 'nh_rbt_' in t])==270
(P/'manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
