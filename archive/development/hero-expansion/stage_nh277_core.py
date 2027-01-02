"""Stage louder hero voices, concise help and Wolverine balance from the published payload."""
import json
import math
from collections import Counter
from pathlib import Path
import shutil
import sys
import wave

import bsdiff4

W = Path.cwd()
R = W / 'outputs/empire-earth-gold-customizations'
STAGE = W / 'work/setup-build-2.7.7'
PREVIOUS = W / 'work/setup-build-2.7.6/payload'
PAYLOAD = STAGE / 'payload'
sys.path[:0] = [str(W / 'work'), str(R / 'setup'), str(R / 'installer')]
from engine import apply, digest, original
from stage_hero_correction import GAMES, G, DB, Table, dat_read, pefile, string_block, ctypes, struct

WOLVERINE_COST = {'Food cost': 1400, 'Gold cost': 1800, 'Iron cost': 1100, 'Wood cost': 0}


def adjusted_voice(source, destination):
    with wave.open(str(source), 'rb') as clip:
        params = clip.getparams()
        assert params[:3] == (1, 1, 22050)
        pcm = clip.readframes(params.nframes)
    values = [sample - 128 for sample in pcm]
    rms = math.sqrt(sum(sample**2 for sample in values) / len(values))
    peak = max(abs(sample) for sample in values)
    assert rms > 7 and peak > 30
    # Keep the requested average level without flattening transient peaks.
    counts = Counter(pcm)
    def response(sample, gain):
        value = (sample - 128) * gain
        extra = max(0.0, abs(value) - 70.0)
        peak_limited = min(abs(value), 70.0) + extra / (1.0 + extra / 53.0)
        return round(math.copysign(peak_limited, value))
    low, high = 1.0, 4.0
    for _ in range(14):
        gain = (low + high) / 2.0
        energy = sum(count * response(sample,gain)**2 for sample,count in counts.items()) / len(pcm)
        if energy < 17.5**2:
            low = gain
        else:
            high = gain
    lookup = bytes(128 + response(sample,(low+high)/2) for sample in range(256))
    adjusted = pcm.translate(lookup)
    assert 5 <= min(adjusted) <= max(adjusted) <= 251
    with wave.open(str(destination), 'wb') as clip:
        clip.setparams(params)
        clip.writeframes(adjusted)
    output = destination.read_bytes()
    return output, rms, math.sqrt(sum((sample - 128)**2 for sample in adjusted) / len(adjusted))


def stage_voices(manifest):
    old_catalog = R / 'audio/hero-voice-manifest.json'
    rows = json.loads(old_catalog.read_bytes())
    males = {row['file']: row for row in rows if row['voice_gender'] == 'male'}
    assert len(males) == 980
    report = []
    for item in manifest['audio']:
        name = item['file']
        if name not in males:
            continue
        path = Path('audio/generated') / name
        assert digest((PREVIOUS / path).read_bytes()) == item['sha256'] == males[name]['sha256']
        data,before,after = adjusted_voice(PREVIOUS / path, PAYLOAD / path)
        item.update(bytes=len(data), sha256=digest(data))
        males[name].update(sha256=item['sha256'], rms_before=round(before, 2), rms_after=round(after, 2))
        report.append(dict(file=name,before=round(before,2),after=round(after,2)))
    assert len(report) == 980
    (STAGE / 'hero-voice-manifest.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
    return report


def patch_latest_descriptions(path, updates, names):
    pe = pefile.PE(str(path))
    blocks = {}
    for ident, description in updates.items():
        block, slot = ident // 16 + 1, ident % 16
        if block not in blocks:
            blocks[block] = string_block(pe, block)
        assert blocks[block][slot].split('. Inspired by ')[0] == names[ident], ident
        blocks[block][slot] = description
    pe.close()
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.BeginUpdateResourceW.argtypes = [ctypes.c_wchar_p, ctypes.c_bool]
    kernel.BeginUpdateResourceW.restype = ctypes.c_void_p
    kernel.UpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ushort,
                                       ctypes.c_void_p, ctypes.c_uint]
    kernel.UpdateResourceW.restype = ctypes.c_bool
    kernel.EndUpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_bool]
    kernel.EndUpdateResourceW.restype = ctypes.c_bool
    handle = kernel.BeginUpdateResourceW(str(path), False)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        for block, strings in blocks.items():
            encoded = [value.encode('utf-16le') for value in strings]
            data = b''.join(struct.pack('<H', len(value) // 2) + value for value in encoded)
            if not kernel.UpdateResourceW(handle, 6, block, 1033, ctypes.create_string_buffer(data), len(data)):
                raise ctypes.WinError(ctypes.get_last_error())
    except BaseException:
        kernel.EndUpdateResourceW(handle, True)
        raise
    if not kernel.EndUpdateResourceW(handle, False):
        raise ctypes.WinError(ctypes.get_last_error())




def stage_db(key, games, info):
    game = games[key]
    dat_read.DATS = str(W / GAMES[key][2])
    targets = {}
    for row in info['patches']:
        rel = row['target']
        if rel not in ('Language.dll', DB+'dbobjects.dat', DB+'dbtechtree.dat'):
            continue
        baseline = (W / 'work/release-baseline' / key / rel).read_bytes() if row['source']=='file' else None
        old = original(row, game / rel, game, games, baseline)
        patch = (PREVIOUS / row['patch']).read_bytes()
        assert digest(patch) == row['patch_sha256']
        previous = apply(old,patch,row['target_size'])
        assert digest(previous) == row['target_sha256']
        targets[rel] = (row,old,previous)
    objects=Table('dbobjects',targets[DB+'dbobjects.dat'][2])
    techs=Table('dbtechtree',targets[DB+'dbtechtree.dat'][2],True)
    plan=json.loads((R / f'reports/hero-expansion/barracks-fix/plan-{key}.json').read_bytes())['units']
    updates={}
    for hero in plan:
        unit=objects.by(hero['id'])
        if hero['name']=='Wolverine':
            unit.set(Health=100000, Attack=100, **{'Health regeneration': 250})
            for tech in techs.rows:
                if tech['Object ID']==hero['id'] and tech['Is object?']==1:
                    tech.set(**WOLVERINE_COST)
        hp, attack=unit['Health'], unit['Attack']
        updates[hero['description_string']]=f'{hp:,} HP. {attack:g} attack.'+(' Regenerates health.' if hero['name']=='Wolverine' else '')
    output=STAGE / 'staged' / info['folder']
    dll=output / 'Language.dll'
    dll.parent.mkdir(parents=True,exist_ok=True)
    dll.write_bytes(targets['Language.dll'][2])
    patch_latest_descriptions(dll,updates,{row['description_string']:row['name'] for row in plan})
    for rel,data in {'Language.dll': dll.read_bytes(), DB+'dbobjects.dat':objects.bytes(), DB+'dbtechtree.dat':techs.bytes()}.items():
        row,old,_=targets[rel]
        out=output / rel
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(data)
        patch=bsdiff4.diff(old,data)
        assert apply(old,patch,len(data))==data
        (PAYLOAD / row['patch']).write_bytes(patch)
        row.update(target_sha256=digest(data), target_size=len(data), patch_sha256=digest(patch))
    return {'help_strings':len(updates),'wolverine_id':next(x['id'] for x in plan if x['name']=='Wolverine')}


def main():
    shutil.copytree(PREVIOUS,PAYLOAD,dirs_exist_ok=True)
    previous=(PREVIOUS/'manifest.json').read_bytes()
    manifest=json.loads(previous)
    assert manifest['version']=='2.7.6'
    (PAYLOAD/'compatibility/2.7.6.json').write_bytes(previous)
    folders={key:G / info['folder'] for key,info in manifest['games'].items()}
    report={key:stage_db(key,folders,info) for key,info in manifest['games'].items()}
    report['male_voices']=stage_voices(manifest)
    (STAGE/'staging-report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    manifest['version']='2.7.7'
    (PAYLOAD/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    print({key:report[key] for key in folders},len(report['male_voices']),'voice clips')

if __name__=='__main__':
    main()
