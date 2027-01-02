from pathlib import Path
import json, struct, sys, statistics
w=Path.cwd()
sys.path[:0]=[str(w/'work'),str(w/'outputs/empire-earth-gold-customizations/installer')]
from inspect_mining import read_graphics
from stage_hero_correction import G,GAMES,DB,dat_read,Table
from ssa import resource
ids=(2,11,34,54,60,63,64,68,136,139,146,153,154,155,157,385,388,392,602,603,626,663)
r={}
for key,(folder,_,schema) in GAMES.items():
 game=G/folder
 objs=Table('dbobjects',(game/DB/'dbobjects.dat').read_bytes()) if not dat_read.__dict__.update(DATS=str(w/schema)) else None
 rows={v['numbers'][1]:v for v in read_graphics((game/DB/'dbgraphics.dat').read_bytes())}
 entries=[]
 for id in ids:
  obj=objs.by(id)
  gfx=rows[obj['dbgraphics.dat:0']]
  model_name=gfx['strings'][1].strip(b'\0').decode('latin1')
  if model_name:
   extracted=None
   for archive in (game/'Data/data.ssa',G/'Empire Earth/Data/data.ssa'):
    for suffix in ('','.cem'):
     extracted=resource(archive,model_name+suffix)
     if extracted:break
    if extracted:break
   if extracted and extracted[:4]==b'SSMF':
    major,minor,poly,verts,mats,meshes,frames,_,_=struct.unpack_from('<HH7I',extracted,4)
    entries.append(dict(id=id,object=obj['Name'],graphic=gfx['name'],model=model_name,triangles=poly,vertices=verts,
                        frames=frames,version=[major,minor],in_game_scale=obj['Graphic size']))
   else:entries.append(dict(id=id,object=obj['Name'],graphic=gfx['name'],model=model_name,found=False))
 r[key]=entries
 for entry in entries: print(key,entry,flush=True)
(w/'work/nh277-stock-model-benchmark.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf8')
