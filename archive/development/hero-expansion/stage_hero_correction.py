"""Prepare the hero recruitment and voice corrections against a supplied game root."""

import argparse
import hashlib
import re
from collections import defaultdict

from hero_tables import G, Record, W, Table, dat_read, pefile, string_block
from hero_tables import ctypes, json, struct
from build_citizen_voice_expansion import sound_path, sound_records

R = W / 'outputs/empire-earth-gold-customizations'
GAMES = {'ee': ('Empire Earth', 'Empire Earth.exe', 'work/ageofai-source/local/games/ee/dats'),
         'aoc': ('Empire Earth - The Art of Conquest', 'EE-AOC.exe', 'work/dats-aoc')}
EPOCHS = (
    'Prehistoric', 'Stone Age', 'Copper Age', 'Bronze Age', 'Dark Age', 'Middle Ages', 'Renaissance',
    'Imperial Age', 'Industrial Age', 'Atomic Age – World War I', 'Atomic Age – World War II',
    'Atomic Age – Modern', 'Digital Age', 'Nano Age', 'Space Age',
)
MOVE = {
    'Takkar': 1, 'Conan': 3, 'Red Sonja': 3, 'Link': 4, 'Revali': 4, 'Atreus': 4,
    'Legolas': 5, 'Ashitaka': 6, 'San': 6, 'Inuyasha': 6, 'Kikyo': 6,
    'Jinx': 8, 'Himura Kenshin': 8, 'Captain Nemo': 8, 'Tanjiro': 9, 'Indiana Jones': 10,
    'Green Arrow': 11, 'Hawkeye': 11, 'Katniss': 12, 'Lara Croft': 12, 'Jill Valentine': 12,
    'Solid Snake': 12, 'Agent 47': 12, 'Aloy': 13, 'Korg': 14, 'Spike Spiegel': 14,
}
THROUGH_STONE = {'Spear', 'Ayla', 'Ka-Zar', 'Shanna', 'Tarzan', 'Dar'}
BARRACKS, RANGE = 34, 54
DB = 'Data/db/'


def epoch_range(hero, key):
    first = min(MOVE.get(hero['name'], hero['epoch']), 13 if key == 'ee' else 14)
    return first, 1 if hero['name'] in THROUGH_STONE else first


def load_plan(key):
    return json.loads((R / f'reports/hero-expansion/plan-{key}.json').read_text(encoding='utf-8'))


def revise_roster(key, files, test_mode):
    plan = load_plan(key)
    heroes = plan['units']
    objects = Table('dbobjects', files[DB+'dbobjects.dat'])
    tech = Table('dbtechtree', files[DB+'dbtechtree.dat'], True)
    buttons = Table('dbbuttons', files[DB+'dbbuttons.dat'])
    slots = [field for field in objects.fields if field.startswith('dbtechtree.dat:0 #')]
    object_techs = {hero['tech'] for hero in heroes}
    techs = {row['ID']: row for row in tech.rows}
    button_rows = {row['ID']: row for row in buttons.rows}
    occupied = defaultdict(set)
    refs = {}
    for producer in (BARRACKS, RANGE):
        unit = objects.by(producer)
        refs[producer] = [unit[slot] for slot in slots if unit[slot] >= 0 and unit[slot] not in object_techs]
        for ref in refs[producer]:
            node = techs[ref]
            if node['dbbuttons.dat:0'] not in button_rows:
                continue
            pos = button_rows[node['dbbuttons.dat:0']]['Position']
            for epoch in range(node['Starting epoch'], node['Ending epoch'] + 1):
                occupied[epoch, producer].add(pos)

    all_ids = set(techs)
    descriptions = {}
    for hero in heroes:
        first, last = epoch_range(hero, key)
        node = techs[hero['tech']]
        unit = objects.by(hero['id'])
        assert unit['Name'] == node['Name'] == hero['name']
        producers = [BARRACKS] + ([RANGE] if hero.get('original_producer', hero['producer']) == RANGE else [])
        used = set().union(*(occupied[epoch, producer] for producer in producers
                             for epoch in range(first, last + 1)))
        position = next(pos for pos in range(1, 48) if pos not in used)
        for epoch in range(first, last + 1):
            for producer in producers:
                occupied[epoch, producer].add(position)
        if hero['tech'] // 1000 - 1 != first:
            # The engine finds a technology from its ID alone: id // 1000 - 1 is the epoch and id % 1000 the
            # row inside it. A moved hero gets the next ID of the new epoch and leaves an empty row behind.
            previous = tech.groups[hero['tech'] // 1000 - 1]
            empty = next(row for row in previous[1:] if row['ID'] == 0 and not row.extra)
            previous[previous.index(node)] = Record(tech, empty.raw[:])
            tech.groups[first].append(node)
            block = range((first + 1) * 1000, (first + 2) * 1000)
            hero.update(original_tech=hero['tech'], tech=max(i for i in all_ids if i in block) + 1)
            assert hero['tech'] in block and hero['tech'] not in all_ids
            all_ids.add(hero['tech'])
            node.set(ID=hero['tech'])
            assert unit['dbtechtree.dat:0'] == hero['original_tech']
            unit.set(**{'dbtechtree.dat:0': hero['tech']})
        # Game units use 0 for "needs no research". With -1 the heroes disappear once a saved game is loaded.
        node.set(**{'Unlocked by tech': 0, 'Starting epoch': first, 'Ending epoch': last, 'Last build object': BARRACKS,
                    'Num of tech builders': len(producers)})
        node.extra = struct.pack(f'<{len(producers)}i', *producers)
        button_rows[hero['button']].set(Position=position)
        if test_mode != 'no-refs':
            for producer in producers:
                refs[producer].append(hero['tech'])
        ranged = hero['weapon'] in ('bow', 'crossbow', 'slingshot', 'staff', 'fan')
        hp = int((155 + first * 48) * (1.12 if {'armor', 'muscle'}.intersection(hero['features']) else .94 if ranged else 1))
        damage = int((11 + first * 4) * (1.2 if hero['weapon'] in ('greatsword', 'hammer', 'axe') else .8 if ranged else 1))
        food, gold, iron = 110 + first * 12, 100 + first * 20, 0 if first < 2 else 50 + first * 15
        build_time = 45000 + first * 1500
        unit.set(Health=hp, Attack=damage)
        node.set(**{'Food cost': food, 'Gold cost': gold, 'Iron cost': iron, 'Build time': build_time})
        period = EPOCHS[first] if first == last else f'{EPOCHS[first]} through {EPOCHS[last]}'
        buildings = 'Barracks or Archery Range' if RANGE in producers else 'Barracks'
        descriptions[hero['description_string']] = f"{hero['name']}. Inspired by {hero['source']}. Recruit during {period} at {buildings}. {hp} HP, {damage} attack, 2 population. Costs {food} food, {gold} gold, {iron} iron" + (f", {hero['wood']} wood." if hero['wood'] else ".")
        hero.update(original_producer=hero.get('original_producer', hero['producer']), producer=BARRACKS,
                    producers=producers, epoch=first, end_epoch=last, epoch_name=period, position=position,
                    food=food, gold=gold, iron=iron, hp=hp, attack=damage, build_time_ms=build_time)

    for epoch, group in enumerate(tech.groups):
        assert all(node['ID'] in (0, (epoch + 1) * 1000 + index) for index, node in enumerate(group[1:])), (key, epoch)
    for producer, values in refs.items():
        unit = objects.by(producer)
        unit.set(**{'Num techs it can build': min(len(values), len(slots))})
        for index, slot in enumerate(slots):
            unit.set(**{slot: values[index] if index < len(values) else -1})
    plan['producer_counts'] = {str(p): len(refs[p]) for p in refs}
    return objects, tech, buttons, plan, descriptions, refs[BARRACKS]


def patch_descriptions(path, updates):
    pe = pefile.PE(str(path))
    blocks = {}
    for ident, description in updates.items():
        block, slot = ident // 16 + 1, ident % 16
        if block not in blocks:
            blocks[block] = string_block(pe, block)
        assert blocks[block][slot].split('. Inspired by ')[0] == description.split('. Inspired by ')[0]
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


def install_voice_mapping(key, executable, raw_sounds, objects, heroes):
    paths = {}
    sounds = sound_records(raw_sounds)
    for index, record in enumerate(sounds):
        match = re.fullmatch(r'sounds\\eevox\\(hero-\d{3}-\d{2}\.wav)', sound_path(record), re.I)
        if match:
            paths[match[1].lower()] = index
    expected = {f"hero-{hero['index']:03d}-{line:02d}.wav" for hero in heroes for line in range(1, 11)}
    groups = []
    sequence = max(struct.unpack_from('<i', row, len(row) - 32)[0] for row in sounds)
    assert not paths or set(paths) == expected, (key, len(paths))
    for hero in heroes:
        unit = objects.by(hero['id'])
        for first, field in ((1, 'Selection sound'), (6, 'Action sound')):
            filenames = [f"hero-{hero['index']:03d}-{index:02d}.wav" for index in range(first, first + 5)]
            if paths:
                assert all(unit[f'{field} {i}'] == paths[filenames[0]] for i in (1, 2))
                continue
            donor = unit[f'{field} 1']
            values = list(struct.unpack('<8i', sounds[donor][-32:]))
            choices = []
            for filename in filenames:
                choices.append(len(sounds))
                sequence += 1
                values[:2] = [sequence, len(sounds)]
                path = ('sounds\\eevox\\' + filename).encode('ascii')
                label = ('NH ' + filename).encode('ascii').ljust(100, b'\0')
                sounds.append(struct.pack('<I', len(path)) + path + label + struct.pack('<8i', *values))
            groups.append(choices)
            unit.set(**{f'{field} 1': choices[0], f'{field} 2': choices[0]})
    if groups:
        from stage_hero_voice_update import expand_selector
        executable = expand_selector(executable, groups)
    raw = struct.pack('<I', len(sounds)) + b''.join(sounds)
    return executable, raw


def prepare(key, source, output, test_mode):
    folder, exe, schema = GAMES[key]
    dat_read.DATS = str(W / schema)
    paths = [DB + name + '.dat' for name in ('dbobjects', 'dbtechtree', 'dbbuttons', 'dbsounds')]
    files = {relative: (source / folder / relative).read_bytes() for relative in paths + [exe, 'Language.dll']}
    objects, tech, buttons, plan, descriptions, barracks = revise_roster(key, files, test_mode)
    files[exe], files[DB+'dbsounds.dat'] = install_voice_mapping(
        key, files[exe], files[DB+'dbsounds.dat'], objects, plan['units'])
    if len(barracks) > 200:
        from extend_hero_barracks import add_barracks_roster
        files[exe] = add_barracks_roster(files[exe], key, barracks)
    for name, table in (('dbobjects', objects), ('dbtechtree', tech), ('dbbuttons', buttons)):
        files[DB + name + '.dat'] = table.bytes()
    destination = output / folder
    for relative, raw in files.items():
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    patch_descriptions(destination / 'Language.dll', descriptions)
    (output / f'plan-{key}.json').write_text(json.dumps(plan, indent=2) + '\n', encoding='utf-8')
    signatures = {relative: hashlib.sha256((source / folder / relative).read_bytes()).hexdigest() for relative in files}
    (output / f'baseline-{key}.json').write_text(json.dumps(signatures, indent=2) + '\n', encoding='utf-8')
    print(key, plan['producer_counts'], len(plan['units']), flush=True)


if __name__ == '__main__':
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--mode', choices=('limited', 'no-refs'), default='limited')
    parser.add_argument('--game', choices=GAMES)
    args = parser.parse_args()
    for game in ([args.game] if args.game else GAMES):
        prepare(game, args.source, args.output, args.mode)
