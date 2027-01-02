"""Bind the original prototype models to a staging copy of the two game editions."""
import json
from pathlib import Path
import struct

import bsdiff4

from stage_nh277_core import W,R,DB,STAGE,PREVIOUS,PAYLOAD,apply,digest,original,GAMES,G,Table,dat_read
from hero_tables import events_read, events_write
from inspect_mining import read_graphics
from prepare_hero_release_tables import patch_language

ARMORY = STAGE/'model-prototypes'
TANK_NAME = 'Engesa EE-T1 Osorio'
TANK_MODEL = 'nh_engesa_osorio'
RANGES = [('imperial',7),('modern',9),('digital',12)]
TYPES = ('dbobjects','dbbuttons','dbtechtree','dbgraphics','dbeffects','dbevents')


def original_data(row, key, info, games):
    rel=row['target']
    base=(W/'work/release-baseline'/key/rel).read_bytes() if row['source']=='file' else None
    return original(row,games[key]/rel,games[key],games,base)


def graphics_record(donor, name, model, nextseq, graphic_id, building):
    strings=donor['strings'][:]
    strings[0]=(name+'\0').encode('ascii')
    strings[1]=(f'models\\{model}\0').encode('ascii')
    strings[2]=b'textures\\nh_armory_palette\0'
    for n in range(3,32):
        strings[n]=b'\0'
    fixed=bytearray(donor['fixed'])
    fixed[:100]=name.encode('ascii').ljust(100,b'\0')
    struct.pack_into('<ii',fixed,100,nextseq,graphic_id)
    ranges=((120,0,1,500),(160,0,1,500),(200,0,1,500),(240,0,1,500),(280,0,1,500)) if building else (
        (120,0,1,500),(160,2,13,70),(200,0,1,500),(240,0,1,500),(280,14,17,180))
    for offset,first,last,rate in ranges:
        struct.pack_into('<4i',fixed,offset,1,first,last,rate)
    return b''.join(struct.pack('<I',len(s))+s for s in strings)+fixed


def patch_edition(key, info, games):
    dat_read.DATS=str(W/GAMES[key][2])
    rows={row['target']:row for row in info['patches']}
    destination=STAGE/'staged'/info['folder']
    vanilla={}
    data={}
    for rel in (DB+name+'.dat' for name in TYPES):
        row=rows[rel]
        vanilla[rel]=original_data(row,key,info,games)
        data[rel]=apply(vanilla[rel],(PAYLOAD/row['patch']).read_bytes(),row['target_size'])
        assert digest(data[rel])==row['target_sha256']
    obj=Table('dbobjects',data[DB+'dbobjects.dat'])
    tech=Table('dbtechtree',data[DB+'dbtechtree.dat'],True)
    buttons=Table('dbbuttons',data[DB+'dbbuttons.dat'])
    graphics=read_graphics(data[DB+'dbgraphics.dat'])
    slots=[k for k in obj.fields if k.startswith('dbtechtree.dat:0 #')]
    factory=obj.by(68)
    archery=obj.by(54)
    used_types={row['ID'] for row in obj.rows}
    tank_id=next(i for i in range((896 if key=='aoc' else 768)-1,0,-1) if i not in used_types)
    epoch=11
    last=14 if key=='aoc' else 13
    donor=obj.by(392)
    model=next(g for g in graphics if g['numbers'][1]==donor['dbgraphics.dat:0'])
    arch_model=next(g for g in graphics if g['numbers'][1]==archery['dbgraphics.dat:0'])
    nextseq=max(g['numbers'][0] for g in graphics)+1
    nextgraphic=max(g['numbers'][1] for g in graphics)+1
    newgraphics=[graphics_record(model,TANK_NAME,TANK_MODEL,nextseq,nextgraphic,False)]
    rangemodels={}
    for i,(label,era) in enumerate(RANGES,1):
        rangemodels[era]=nextgraphic+i
        newgraphics.append(graphics_record(arch_model,f'Archery Range ({label.title()})',
                                           f'nh_range_{label}',nextseq+i,nextgraphic+i,True))
    local_ids=[factory[k] for k in slots if factory[k]>=0]
    occupied={buttons.by(row['dbbuttons.dat:0'])['Position'] for row in tech.rows if row['ID'] in local_ids
              and row['Starting epoch']<=last and row['Ending epoch']>=epoch and row['dbbuttons.dat:0']>=0}
    position=next(i for i in range(1,16) if i not in occupied)
    bid=max(row['ID'] for row in buttons.rows)+1
    buttons.add(donor['dbbuttons.dat:0'],bid,Name=TANK_NAME,Texture=f'textures\\but_{TANK_MODEL}',Position=position)
    tid=(epoch+1)*1000+len(tech.groups[epoch])-1
    text_id=63201
    node=tech.add(donor['dbtechtree.dat:0'],tid,epoch,Name=TANK_NAME, **{
        'Starting epoch':epoch,'Ending epoch':last,'Object ID':tank_id,'Language ID':text_id,
        'dbbuttons.dat:0':bid,'Event ID':-1,'Only in scenario':0,'Unlocked by tech':0,'Unlocked by power':0,
        'Gold cost':300,'Iron cost':420,'Food cost':0,'Wood cost':0,'Stone cost':0,'Build time':48000,
        'Last build object':68,'Num of tech builders':1,'Hotkey ID':-1})
    node.extra=struct.pack('<i',68)
    tank=obj.add(donor['ID'],tank_id,Name=TANK_NAME,Health=1370,Attack=75, **{
        'Language ID':text_id,'dbgraphics.dat:0':nextgraphic,'dbbuttons.dat:0':bid,'dbtechtree.dat:0':tid,
        'Graphic size':.8})
    if key == 'ee':
        # The base engine's post-load walk uses the row count as the extent
        # of its 768-pointer table. Fill an in-table gap in place.
        records = obj.groups[0]
        assert len(records) == 769 and records[tank_id]['ID'] == -1 and records[-1] is tank
        records[tank_id] = records.pop()
        assert len(records) == 768

    local_ids.append(tid)
    assert len(local_ids)<=len(slots)
    factory.set(**{'Num techs it can build':len(local_ids)})
    for i,slot in enumerate(slots):
        factory.set(**{slot:local_ids[i] if i<len(local_ids) else -1})
    stride=68 if key=='ee' else 88
    effects=list(struct.iter_unpack(f'<{stride//4}i',data[DB+'dbeffects.dat']))
    events=events_read(data[DB+'dbevents.dat'])
    used={x for _,_,refs in events for x in refs}
    spare=iter(i for i in range(1898,950,-1) if i not in used and effects[i][:5]==(0,0,0,0,0) and
               effects[i][5:15]==(-1,)*10)
    template=next(r for r in effects if r[5]==32 and r[8]==6)
    number=max(r[0] for r in effects)
    for era,gfx in rangemodels.items():
        id=next(spare)
        clone=list(template)
        number+=1
        clone[0],clone[1],clone[5],clone[9]=number,id,54,gfx
        effects[id]=clone
        event=tech.groups[era][0]['Event ID']
        assert event>0
        events[event][2].append(id)
    dll=destination/'Language.dll'
    patch_language(dll,{text_id:'Engesa EE-T1 Osorio. Brazilian prototype.'})
    vanilla['Language.dll']=original_data(rows['Language.dll'],key,info,games)
    modified={
        'Language.dll':dll.read_bytes(),DB+'dbobjects.dat':obj.bytes(),DB+'dbbuttons.dat':buttons.bytes(),
        DB+'dbtechtree.dat':tech.bytes(),DB+'dbgraphics.dat':struct.pack('<I',len(graphics)+len(newgraphics))
        +data[DB+'dbgraphics.dat'][4:]+b''.join(newgraphics),
        DB+'dbeffects.dat':b''.join(struct.pack(f'<{stride//4}i',*row) for row in effects),
        DB+'dbevents.dat':events_write(events),
    }
    for rel,data in modified.items():
        assert b'nh_gta_local_palette' not in data, rel
        path=destination/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        if rel!='Language.dll':
            path.write_bytes(data)
        delta=bsdiff4.diff(vanilla[rel],data)
        assert apply(vanilla[rel],delta,len(data))==data
        row=rows[rel]
        (PAYLOAD/row['patch']).write_bytes(delta)
        row.update(target_sha256=digest(data),target_size=len(data),patch_sha256=digest(delta))
    return dict(osorio=tank_id,tech=tid,button=bid,archery=rangemodels)


def main():
    p=PAYLOAD/'manifest.json'
    m=json.loads(p.read_bytes())
    games={key:G/info['folder'] for key,info in m['games'].items()}
    result={key:patch_edition(key,info,games) for key,info in m['games'].items()}
    for src in sorted(ARMORY.iterdir()):
        if src.suffix not in ('.cem','.sst'):
            continue
        target='Data/'+('Models' if src.suffix=='.cem' else 'Textures')+'/'+src.name
        rel='runtime/'+target
        dst=PAYLOAD/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(src.read_bytes())
        m['runtime'].append(dict(file=rel,target=target,bytes=dst.stat().st_size,sha256=digest(dst.read_bytes())))
    p.write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
    (STAGE/'models-plan.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(result)

if __name__=='__main__':
    main()
