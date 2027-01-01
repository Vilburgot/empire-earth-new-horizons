"""Build new databases/resources in a staging directory; never writes the installed games."""
from pathlib import Path
import sys,struct,json,copy,ctypes,hashlib
W=Path.cwd();sys.path[:0]=[str(W/'work'),str(W/'work/python-libs'),str(W/'work/ageofai-source/scripts/re'),str(W/'outputs/empire-earth-gold-customizations/installer')]
import dat_read,ssa,pefile
from inspect_mining import read_graphics
G=Path('C:/Games/GOG/Empire Earth Gold');OUT=W/'outputs/new-horizons-2.5';UNIT=630
def fieldmap(name):
    out={};seen={};offset=0
    for label,size,kind in dat_read.layout(name):
        seen[label]=seen.get(label,0)+1;key=label if seen[label]==1 else f'{label} #{seen[label]}'
        out[key]=(offset,size,kind);offset+=size
    return out,offset
class Record:
    def __init__(self,table,raw,extra=b''):self.table=table;self.raw=bytearray(raw);self.extra=extra
    def __getitem__(self,key):
        off,size,kind=self.table.fields[key]
        if kind=='STRING':return bytes(self.raw[off:off+size]).split(b'\0')[0].decode('latin1')
        return struct.unpack_from('<f' if kind=='FLOAT' else '<b' if size==1 else '<i',self.raw,off)[0]
    def set(self,**values):
        for key,value in values.items():
            off,size,kind=self.table.fields[key]
            if kind=='STRING':
                data=value.encode('latin1');assert len(data)<size;self.raw[off:off+size]=data+b'\0'*(size-len(data))
            else:struct.pack_into('<f' if kind=='FLOAT' else '<b' if size==1 else '<i',self.raw,off,value)
        return self
    def clone(self,**values):return Record(self.table,self.raw[:],self.extra).set(**values)
    def bytes(self):return bytes(self.raw)+self.extra
class Table:
    def __init__(self,name,data,tech=False):
        self.name=name;self.fields,self.size=fieldmap(name);self.rows=[];self.groups=[];self.tech=tech;pos=0
        while pos<len(data):
            count=struct.unpack_from('<I',data,pos)[0]+int(tech);pos+=4;group=[]
            for _ in range(count):
                raw=data[pos:pos+self.size];pos+=self.size;record=Record(self,raw)
                if tech:
                    n=record['Num of tech builders'];record.extra=data[pos:pos+n*4];pos+=n*4
                self.rows.append(record);group.append(record)
            self.groups.append(group)
            if not tech:break
        assert pos==len(data),(name,pos,len(data))
    def by(self,id):return next(r for r in self.rows if r['ID']==id)
    def add(self,source,id,group=None,**kw):
        assert not any(r['ID']==id for r in self.rows),(self.name,id)
        r=self.by(source).clone(**{'ID':id,'Sequence number':max(v['Sequence number'] for v in self.rows)+1,**kw});self.rows.append(r)
        self.groups[0 if group is None else group].append(r);return r
    def bytes(self):return b''.join(struct.pack('<I',len(group)-int(self.tech))+b''.join(r.bytes() for r in group) for group in self.groups)
def events_read(data):
    rows=[];pos=0
    while pos<len(data):
        name=data[pos:pos+100];seq,count=struct.unpack_from('<ii',data,pos+100);pos+=108
        refs=list(struct.unpack_from('<%di'%count,data,pos));pos+=4*count;rows.append([name,seq,refs])
    assert pos==len(data);return rows
def events_write(rows):return b''.join(name+struct.pack('<ii',seq,len(refs))+struct.pack('<%di'%len(refs),*refs) for name,seq,refs in rows)
def string_block(pe,block,language=1033):
    if not hasattr(pe,'DIRECTORY_ENTRY_RESOURCE'):return ['']*16
    for root in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        if root.id!=6:continue
        for item in root.directory.entries:
            if item.id!=block:continue
            lang=next((v for v in item.directory.entries if v.id==language),None)
            if not lang:continue
            data=pe.get_data(lang.data.struct.OffsetToData,lang.data.struct.Size);out=[];pos=0
            for _ in range(16):
                n=struct.unpack_from('<H',data,pos)[0];pos+=2;out.append(data[pos:pos+n*2].decode('utf-16le'));pos+=n*2
            return out
    return ['']*16
