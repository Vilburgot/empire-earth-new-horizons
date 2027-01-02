"""Register stock-scale armour and modern producer art for the expanded type table."""
from pathlib import Path
import json
import shutil
import struct
import sys

import bsdiff4

from stage_nh277_core import W,R,G,GAMES,DB,STAGE as BASE,Table,dat_read,digest,apply,original
from hero_tables import Record, events_read, events_write
from inspect_mining import read_graphics
from prepare_hero_release_tables import patch_language
from stage_nh277_models import RANGES

STAGE=Path.cwd()/'work/setup-build-2.7.7-armory'
STOCK=BASE/'stock-style-art'
PAYLOAD=STAGE/'payload'
ROSTER=json.loads((W/'work/nh277-armor-roster.json').read_bytes())
ART=json.loads((STOCK/'model-report.json').read_bytes())
BY_MODEL={row['model']:row for row in ART}
BUILDINGS={'archery':54,'stable':64,'siege':63,'tank':68,'barracks':34}
HORSES=[
    ('Mounted Scout',136,0.86,0.74,60,48),
    ('Mounted Spearman',137,1.10,1.12,76,68),
    ('Cavalry Guard',138,1.17,0.88,92,75),
    ('Shock Cavalry',139,1.21,1.22,100,95),
    ('Mounted Bowmen',11,0.92,0.91,82,62),
    ('Mounted Skirmisher',11,0.84,0.75,70,48),
]


def asset_graphics(donor,id,seq,asset):
    name=asset.get('title') or (asset['building'].title()+' '+asset['phase'].title())
    strings=donor['strings'][:]
    strings[0]=(name+'\0').encode('latin1')
    strings[1]=('models'+chr(92)+asset['model']+'\0').encode('ascii')
    strings[2]=('textures'+chr(92)+asset['texture']+'\0').encode('ascii')
    fixed=bytearray(donor['fixed'])
    fixed[:100]=name.encode('latin1').ljust(100,b'\0')
    struct.pack_into('<ii',fixed,100,seq,id)
    # Like the stock tanks and producers, the main CEM has one frame.
    for offset in (120,160,200,240,280):
        active,first,last,speed=struct.unpack_from('<4i',fixed,offset)
        if active:
            struct.pack_into('<4i',fixed,offset,active,0,0,max(70,speed))
    return b''.join(struct.pack('<I',len(s))+s for s in strings)+fixed


def load_rows(info,key,games):
    names=('dbobjects','dbbuttons','dbtechtree','dbgraphics','dbeffects','dbevents')
    src={}
    vanilla={}
    rows={row['target']:row for row in info['patches']}
    for rel in ('Language.dll',*(DB+name+'.dat' for name in names)):
        row=rows[rel]
        baseline=(W/'work/release-baseline'/key/rel).read_bytes() if row['source']=='file' else None
        vanilla[rel]=original(row,games[key]/rel,games[key],games,baseline)
        src[rel]=apply(vanilla[rel],(BASE/'payload'/row['patch']).read_bytes(),row['target_size'])
        assert digest(src[rel])==row['target_sha256']
    return src,vanilla,rows


def build_edition(info,key,games):
    dat_read.DATS=str(W/GAMES[key][2])
    raw,vanilla,rows=load_rows(info,key,games)
    obj=Table('dbobjects',raw[DB+'dbobjects.dat'])
    buttons=Table('dbbuttons',raw[DB+'dbbuttons.dat'])
    techs=Table('dbtechtree',raw[DB+'dbtechtree.dat'],True)
    graphics=read_graphics(raw[DB+'dbgraphics.dat'])
    graphic_by_id={g['numbers'][1]:g for g in graphics}
    seq=max(g['numbers'][0] for g in graphics)
    gid=max(graphic_by_id)
    button_id=max(row['ID'] for row in buttons.rows)
    last=14 if key=='aoc' else 13
    original_osorio=obj.by(895 if key=='aoc' else 712)
    slots=[k for k in obj.fields if k.startswith('dbtechtree.dat:0 #')]
    building_ids={BUILDINGS[name] for name in BUILDINGS}
    menus={id:[obj.by(id)[k] for k in slots if obj.by(id)[k]>=0] for id in building_ids}
    positions={}
    technology={row['ID']:row for row in techs.rows}
    buttons_by_id={row['ID']:row for row in buttons.rows}
    for prod in building_ids:
        for era in range(last+1):
            positions[prod,era]={
                buttons_by_id[technology[id]['dbbuttons.dat:0']]['Position']
                for id in menus[prod] if id in technology and technology[id]['dbbuttons.dat:0']>=0 and
                technology[id]['Starting epoch']<=era<=technology[id]['Ending epoch']
            }
    edited_graphics={}
    ext_graphics=[]
    language={}
    assets_by_producer={}
    types_next=900
    stride=88 if key=='aoc' else 68
    effects=list(struct.iter_unpack(f'<{stride//4}i',raw[DB+'dbeffects.dat']))
    events=events_read(raw[DB+'dbevents.dat'])
    used={i for _,_,refs in events for i in refs}
    number=max(r[0] for r in effects)
    free=iter(i for i in range(1898,950,-1) if i not in used and effects[i][:5]==(0,0,0,0,0)
              and effects[i][5:15]==(-1,)*10)
    graph_fx=next(r for r in effects if r[5]==32 and r[8]==6)
    attribute_fx=next(r for r in effects if r[0] and len(r)>11 and r[8]==2 and r[11]==27)

    def unique_graphics(donor,asset,existing=None):
        nonlocal seq,gid
        if existing is None:
            gid+=1
            seq+=1
            ext_graphics.append(asset_graphics(donor,gid,seq,asset))
            return gid
        edited_graphics[existing]=asset_graphics(donor,existing,graphic_by_id[existing]['numbers'][0],asset)
        return existing

    def effect(era,template,changes):
        nonlocal number
        id=next(free)
        number+=1
        entry=list(template)
        entry[0]=number
        entry[1]=id
        for k,v in changes.items():
            entry[k]=v
        effects[id]=tuple(entry)
        events[techs.groups[era][0]['Event ID']][2].append(id)

    def append_unit(name,donor,producer,start,end,model_id,hp,atk,food,wood,gold,iron,text_id=None,asset=None):
        nonlocal types_next,button_id
        unit_id=types_next
        types_next+=1
        button_id+=1
        tid=(start+1)*1000+len(techs.groups[start])-1
        position=next(pos for pos in (*range(4,16),*range(25,32)) if
                      all(pos not in positions[producer,n] for n in range(start,end+1)))
        for n in range(start,end+1):
            positions[producer,n].add(position)
        texture=(f'textures\\but_{asset}' if asset else buttons_by_id[donor['dbbuttons.dat:0']]['Texture'])
        buttons.add(donor['dbbuttons.dat:0'],button_id,Name=name,Texture=texture,Position=position)
        text_id=text_id or 63500+unit_id-900
        template=donor['dbtechtree.dat:0']
        node=techs.add(template,tid,start,Name=name,**{
            'Starting epoch':start,'Ending epoch':end,'Object ID':unit_id,'Language ID':text_id,
            'dbbuttons.dat:0':button_id,'Event ID':-1,'Only in scenario':0,'Unlocked by tech':0,
            'Unlocked by power':0,'Food cost':food,'Wood cost':wood,'Gold cost':gold,'Iron cost':iron,
            'Stone cost':0,'Build time':29000+(start*1300),'Last build object':producer,
            'Num of tech builders':1,'Hotkey ID':-1})
        node.extra=struct.pack('<i',producer)
        attributes={'Language ID':text_id,'dbgraphics.dat:0':model_id,'dbbuttons.dat:0':button_id,
                    'dbtechtree.dat:0':tid,'Num techs it can build':0}
        if asset:
            attributes['Graphic size']=.68 if start>=11 else .60
        new=obj.add(donor['ID'],unit_id,Name=name,Health=hp,Attack=atk,**attributes)
        for s in slots:
            new.set(**{s:-1})
        menus[producer].append(tid)
        language[text_id]=name
        assets_by_producer[unit_id]={'producer':producer,'epochs':[start,end],'tech':tid,'graphic':model_id,
                                     'button':button_id,'name':name,'attack':atk,'health':hp,'asset':asset}
        return unit_id

    for row in ROSTER:
        title,kind,asset=row['title'],row['producer'],row['model']
        era=row['first_epoch']
        end=last if era==13 else row['last_epoch']
        if asset=='nh_engesa_osorio':
            donor=obj.by(392)
            old_id=original_osorio['dbgraphics.dat:0']
            unique_graphics(graphic_by_id[donor['dbgraphics.dat:0']],BY_MODEL[asset],old_id)
            tid=original_osorio['dbtechtree.dat:0']
            technology[tid].set(**{'Ending epoch':11})
            pos=buttons_by_id[original_osorio['dbbuttons.dat:0']]['Position']
            for e in range(12,last+1):
                if not any(j!=tid and j in technology and technology[j]['Starting epoch']<=e<=technology[j]['Ending epoch'] and
                           technology[j]['dbbuttons.dat:0']>=0 and
                           buttons_by_id[technology[j]['dbbuttons.dat:0']]['Position']==pos for j in menus[68]):
                    positions[68,e].discard(pos)
            assets_by_producer[original_osorio['ID']]=dict(producer=68,epochs=[11,11],tech=tid,graphic=old_id,
                button=original_osorio['dbbuttons.dat:0'],name=title,attack=75,health=1370,asset=asset)
            continue
        if kind=='tank':
            producer=68
            donor=obj.by({9:153,10:154,11:392,12:155,13:155}[era])
            hp=450+(era-9)*235
            atk=45+(era-9)*12
        else:
            producer=63
            donor=obj.by({9:388,10:154,11:602,12:603,13:603}[era])
            hp=300+(era-9)*155
            atk=32+(era-9)*12
        if row['profile'][4] in ('car4','car6','car8'):
            hp=round(hp*.81)
        graphic=unique_graphics(graphic_by_id[donor['dbgraphics.dat:0']],BY_MODEL[asset])
        append_unit(title,donor,producer,era,end,graphic,hp,atk,0,20+(era-9)*12,
                    120+(era-9)*28,170+(era-9)*42,asset=asset)

    for title,id,health,attack,food,gold in HORSES:
        appearance=obj.by(id if id not in (138,139) else 137)
        donor=obj.by(id)
        new=append_unit(title,donor,64,2,last,appearance['dbgraphics.dat:0'],round(160*health),
                        round(18*attack),food,0,gold,0)
        stable=obj.by(64)
        technology[stable['dbtechtree.dat:0']].set(**{'Ending epoch':last})
        for era in (5,8,11,13):
            for attr,pct in ((6,.12),(12,.10)):
                float_word=struct.unpack('<i',struct.pack('<f',pct))[0]
                effect(era,attribute_fx,{4:float_word,5:new,11:attr})
    for prod,ids in menus.items():
        assert len(ids)<=len(slots)
        home=obj.by(prod)
        home.set(**{'Num techs it can build':len(ids)})
        for n,keyslot in enumerate(slots):
            home.set(**{keyslot:ids[n] if n<len(ids) else -1})

    modern_buildings={}
    seed_ranges=json.loads((BASE/'models-plan.json').read_bytes())[key]['archery']
    for name,unit_id in BUILDINGS.items():
        building=obj.by(unit_id)
        donor=graphic_by_id[building['dbgraphics.dat:0']]
        plan={}
        for phase,era in (('masonry',7),('atomic',9),('digital',12)):
            if name=='tank' and era==7:
                continue
            style=BY_MODEL[f'nh_{name}_{phase}']
            if name=='archery':
                gfx=unique_graphics(donor,style,seed_ranges[str(era)])
            else:
                gfx=unique_graphics(donor,style)
                effect(era,graph_fx,{5:unit_id,9:gfx})
            plan[era]=gfx
        modern_buildings[name]=plan

    records=obj.groups[0]
    existing={row['ID']:row for row in records if row['ID']>=0}
    blanks=[row for row in records if row['ID']<0 and row['Name']=='']
    blank=blanks[0] if blanks else Record(obj,bytearray(obj.size)).set(ID=-1)
    assert types_next<=1024
    end=max(existing)+1
    # This keeps the native second pass aligned with the unit type index.
    records[:]=[existing.get(id,blank) for id in range(end)]
    assert all(row['ID'] in (-1,n) for n,row in enumerate(records))
    for n in range(last+1):
        counted={}
        for unit in assets_by_producer.values():
            if unit['epochs'][0]<=n<=unit['epochs'][1]:
                p=unit['producer']
                counted[p]=counted.get(p,0)+1
        if n>=9:
            assert counted=={63:6,68:5,64:6},(key,n,counted)
        if 2<=n<9:
            assert counted=={64:6},(key,n,counted)
    folder=STAGE/'staged'/info['folder']
    folder.mkdir(parents=True,exist_ok=True)
    dll=folder/'Language.dll'
    dll.write_bytes(raw['Language.dll'])
    patch_language(dll,language)
    archive_graphics=struct.pack('<I',len(graphics)+len(ext_graphics))+b''.join(
        edited_graphics.get(g['numbers'][1],raw[DB+'dbgraphics.dat'][g['start']:g['end']]) for g in graphics)+b''.join(ext_graphics)
    results={'Language.dll':dll.read_bytes(),DB+'dbobjects.dat':obj.bytes(),DB+'dbbuttons.dat':buttons.bytes(),
             DB+'dbtechtree.dat':techs.bytes(),DB+'dbgraphics.dat':archive_graphics,
             DB+'dbeffects.dat':b''.join(struct.pack(f'<{stride//4}i',*row) for row in effects),
             DB+'dbevents.dat':events_write(events)}
    for rel,data in results.items():
        assert b'nh_gta_local_palette' not in data
        dst=folder/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(data)
        patch=bsdiff4.diff(vanilla[rel],data)
        assert apply(vanilla[rel],patch,len(data))==data
        row=rows[rel]
        (PAYLOAD/row['patch']).write_bytes(patch)
        row.update(target_sha256=digest(data),target_size=len(data),patch_sha256=digest(patch))
    return dict(registered_types=end,recruits=assets_by_producer,buildings=modern_buildings)


def main():
    shutil.copytree(BASE/'payload',PAYLOAD,dirs_exist_ok=True)
    p=PAYLOAD/'manifest.json'
    manifest=json.loads(p.read_bytes())
    games={key:G/info['folder'] for key,info in manifest['games'].items()}
    editions={key:build_edition(info,key,games) for key,info in manifest['games'].items()}
    obsolete=('nh_range_', 'nh_armory_palette', 'nh_engesa_osorio')
    remain=[]
    for row in manifest['runtime']:
        if any(piece in Path(row['target']).name for piece in obsolete):
            old=(PAYLOAD/row['file']).resolve()
            old.relative_to(PAYLOAD.resolve())
            old.unlink(missing_ok=True)
        else:
            remain.append(row)
    manifest['runtime']=remain
    for src in sorted(STOCK.iterdir()):
        if src.suffix not in ('.cem','.sst'):
            continue
        target='Data/'+('Models' if src.suffix=='.cem' else 'Textures')+'/'+src.name
        file='runtime/'+target
        dest=PAYLOAD/file
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dest)
        manifest['runtime'].append(dict(file=file,target=target,bytes=dest.stat().st_size,sha256=digest(dest.read_bytes())))
    p.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    (STAGE/'armory-plan.json').write_text(json.dumps(editions,indent=2)+'\n',encoding='utf8')
    print({k:dict(types=v['registered_types'],recruits=len(v['recruits']),buildings=len(v['buildings'])) for k,v in editions.items()})

if __name__=='__main__':
    main()
