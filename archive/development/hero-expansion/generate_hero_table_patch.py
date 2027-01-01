from pathlib import Path
import re,struct,json
W=Path.cwd();S=W/'work/ageofai-update-afa962e8';out=[]
for line in (W/'work/aoc-type-references.txt').read_text().splitlines():
 m=re.match(r'([0-9a-f]+) ([0-9a-f]+)\s+(.*?) \[',line)
 if not m:continue
 addr=int(m[1],16);raw=bytes.fromhex(m[2]);asm=m[3];v=int(re.findall(r"'0x([0-9a-f]+)'",line)[0],16)
 kind=None
 if 0x9636ac<=v<0x964448:kind='table'
 elif v in [0x964448,0x964444] and asm.startswith('cmp '):kind='end'
 elif v==871:kind='count'
 if kind:
  operand=raw.index(struct.pack('<I',v));out.append(dict(address=addr+operand,expected=v,kind=kind,instruction=asm))
for a,v,kind in [(0x5cb840,871,'count'),(0x4028f0,870,'count'),(0x52bb10,870,'count'),(0x597565,870,'count'),(0x659c70,870,'count'),(0x565a11,3484,'bytes'),(0x567c50,3484,'bytes')]:
 out.append(dict(address=a,expected=v,kind=kind,instruction='Additional decoded native type bound'))
assert len(out)>100
header='// AoC 2017 executable: decoded operands only; every original value is checked before any write.\n'
header+='internal const struct nh_type_operand { uintptr_t at; uint32_t before; int count; } k_nh_type_operands[] = {\n'
for r in out:header+=f"    {{0x{r['address']:08X},0x{r['expected']:08X},{2 if r['kind']=='bytes' else int(r['kind']=='count')}}}, // {r['instruction']}\n"
header+='};\n'
(S/'dll/game/api/hero_type_operands.h').write_text(header)
(W/'work/hero-expansion/aoc-operands.json').write_text(json.dumps(out,indent=2)+'\n');print('operands',len(out))
