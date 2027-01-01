from pathlib import Path
import json,sys,re,time,ctypes,struct
W=Path.cwd();src=(W/'work/test_heroes_native.py').read_text().split('def test(')[0];exec(compile(src,__file__,'exec'))
base='--aoc' not in sys.argv;key='ee' if base else 'aoc';plan=json.loads((D/key/'plan.json').read_text());s=scope['Session'](base)
def units(p=1):return scope['rows'](s.send(f'newh list {p}'))
def spawn(t,x,y,p=1):
 old={u['unit'] for u in units(p)};s.send(f'spawn {p} {t} {x} {y} 1');s.send('resume');s.wait(lambda:any(u['unit'] not in old and u['type']==t for u in units(p)),15);s.send('pause');return next(u for u in units(p) if u['unit'] not in old and u['type']==t)
def advance(ms):
 now=int(re.search(r'time_ms=(\d+)',s.send('status'))[1]);s.send('resume');s.wait(lambda:int(re.search(r'time_ms=(\d+)',s.send('status'))[1])>=now+ms,20);s.send('pause')
def info(u):return scope['rows'](s.send(f"newh info {u['unit']}"))[0]
kernel=ctypes.WinDLL('kernel32',use_last_error=True);kernel.OpenProcess.argtypes=[ctypes.c_uint,ctypes.c_bool,ctypes.c_uint];kernel.OpenProcess.restype=ctypes.c_void_p;kernel.ReadProcessMemory.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p];kernel.ReadProcessMemory.restype=ctypes.c_bool;kernel.CloseHandle.argtypes=[ctypes.c_void_p]
handle=kernel.OpenProcess(0x10,False,s.proc.pid)
def read(addr,n):
 out=ctypes.create_string_buffer(n);assert kernel.ReadProcessMemory(handle,addr,out,n,None);return out.raw
results=[]
try:
 home=s.units()[0];x,y=home['x'],home['y']
 for index in [0,15,106]:
  row=plan['units'][index];u=spawn(row['id'],x+4,y);ob=info(u);gfx=int(ob['gfx'],16);off=0x350 if base else 0x360
  first=struct.unpack('<14i',read(gfx+off,56));last=struct.unpack('<14i',read(gfx+off+56,56));strike=struct.unpack('<14i',read(gfx+off+168,56));print('ANIMS',key,row['name'],list(enumerate(zip(first,last,strike))),flush=True)
  frames=[];reply=s.send(f"move 1 {u['x']} {u['y']} 0 {u['x']+9} {u['y']}")
  for _ in range(6):advance(250);frames.append(info(u))
  assert any(float(a['speed'])>.01 for a in frames),frames
  s.send(f"newh stop {u['unit']}");advance(500);moved=next(a for a in units() if a['unit']==u['unit']);target=spawn(34,moved['x']+2,moved['y'],2)
  s.send(f'wave 1 2 1 {x} {y}');reply=s.send(f"goldmine attack {u['unit']} {target['unit']}");assert 'attack=1' in reply,reply;before=target['hp'];attacks=[]
  for _ in range(12):advance(300);attacks.append(info(u))
  after=next(a['hp'] for a in units(2) if a['unit']==target['unit']);assert after<before,(row,attacks,before,after)
  assert all(0<=a['frame']<28 for a in frames+attacks),(row,frames,attacks)
  results.append(dict(name=row['name'],id=row['id'],movement_frames=frames,attack_frames=attacks,target_hp=[before,after],first=first,last=last,strike=strike))
 result=dict(passed=True,game=key,cases=results);(D/f'behaviors-{key}.json').write_text(json.dumps(result,indent=2)+'\n');print('BEHAVIORS PASSED',key,flush=True)
finally:kernel.CloseHandle(handle);s.close()
