"""Check the original hero assets and archived integration without launching the game."""
from pathlib import Path
import json,struct,hashlib,math
R=Path(__file__).resolve().parents[1];D=R/'assets/heroes'
def verify():
 rows=json.loads((D/'catalog.json').read_text())['units'];models=json.loads((D/'models.json').read_text());assert len(rows)==len(models)==150
 assert len({r['name'] for r in rows})==150
 for epoch in range(15):assert sum(r['epoch']==epoch for r in rows)==10
 for row,report in zip(rows,models):
  name=row['model'];raw=(D/'generated'/f'{name}.cem').read_bytes();assert hashlib.sha256(raw).hexdigest()==report['sha256'];assert raw[:4]==b'SSMF'
  pc,vc,tags,mats,frames,children,lods=struct.unpack_from('<7I',raw,8);assert (tags,mats,frames,children,lods)==(5,2,28,0,1);assert 150<=pc<=450 and pc==report['triangles'] and vc==report['vertices'];pos=36
  def string():
   nonlocal pos
   n=struct.unpack_from('<I',raw,pos)[0];pos+=4;value=raw[pos:pos+n].rstrip(b'\0').decode();pos+=n;return value
  assert string()==row['name'];pos+=12;assert struct.unpack_from('<I',raw,pos)[0]==pc;pos+=4;indices=struct.unpack_from('<%dI'%(pc*3),raw,pos);pos+=pc*12;tri=vert=0
  for label in ['','player color']:
   assert string()==label;image,t0,tn,v0,vn=struct.unpack_from('<5I',raw,pos);pos+=20;assert (image,t0,v0)==(0,tri,vert) and tn and max(indices[t0*3:(t0+tn)*3])<vn;tri+=tn;vert+=vn;assert string()=='textures\\'+name
  assert (tri,vert)==(pc,vc)
  for tag in ['attack','impact_00','impact_01','water_ripple_00','weapon_mount_00']:assert string()==tag
  size=4+vc*32+tags*12+64+24;assert pos+frames*size==len(raw)
  for frame in range(frames):
   at=pos+frame*size;v=struct.unpack_from('<%df'%(vc*8),raw,at+4);assert all(math.isfinite(q) for q in v);assert all(abs(math.hypot(*v[i*8+3:i*8+6])-1)<.01 for i in range(vc));assert all(0<=v[i*8+k]<=1 for i in range(vc) for k in (6,7))
   z=v[2::8];assert min(z)>-.35 and max(z)<2
  assert 61000<=row['name_string']<65536 and 62000<=row['description_string']<65536
  for file,w,h in [(name+'.sst',128,128),('but_'+name+'.sst',64,64)]:
   data=(D/'generated'/file).read_bytes();assert struct.unpack_from('<BBIII',data)==(0,1,1,w,h);assert len(data)==33+w*h*4
 source=R/'archive/source/new-horizons-heroes-afa962e8';manifest=json.loads((source/'manifest.json').read_text())
 for file in manifest['files']:assert hashlib.sha256((source/file['path']).read_bytes()).hexdigest()==file['sha256']
 assert hashlib.sha256((source/'new-horizons.patch').read_bytes()).hexdigest()==manifest['patch_sha256']
 report=dict(passed=True,units=150,ee_units=140,aoc_units=150,models=150,icons=150,textures=150,frames_per_model=28,triangles_min=min(m['triangles'] for m in models),triangles_max=max(m['triangles'] for m in models),source_files=len(manifest['files']),native_tests_separate=True)
 (R/'reports/hero-expansion/assets.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS hero assets:',json.dumps(report))
if __name__=='__main__':verify()
