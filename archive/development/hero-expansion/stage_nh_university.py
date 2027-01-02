"""Stage native University technologies using the game's existing research and effects systems."""
import hashlib
import json
import struct
import sys
from collections import Counter
from pathlib import Path

from hero_tables import G, W, Table, dat_read, events_read, events_write, ssa
from prepare_hero_release_tables import patch_language

R = W / 'outputs/empire-earth-gold-customizations'
LIBRARY = 60
EDITIONS = (
    ('ee', 'Empire Earth', 'work/ageofai-source/local/games/ee/dats', 68, 13),
    ('aoc', 'Empire Earth - The Art of Conquest', 'work/dats-aoc', 88, 14),
)
TARGETS = {
    'wood': (26, (32, 480), 'woodcutting'), 'stone': (27, (32, 480), 'stone mining'),
    'gold': (28, (32, 480), 'gold mining'), 'iron': (29, (32, 480), 'iron mining'),
    'hunt': (31, (32, 480), 'hunting'), 'forage': (32, (32, 480), 'foraging'),
    'farm': (33, (32, 480), 'farming'), 'citizen': (6, (32, 480), 'citizen hit points'),
    'center': (6, (35, 41), 'Town Center and Capitol hit points'),
    'granary': (6, (52, 698), 'Granary hit points'), 'dock': (6, (36,), 'Dock hit points'),
    'settlement': (6, (43,), 'Settlement hit points'), 'house': (6, (37,), 'House hit points'),
    'hospital': (6, (62,), 'Hospital hit points'), 'university': (6, (60,), 'University hit points'),
    'spacedock': (6, (728,), 'Space Dock hit points'),
}


def read_db(folder, name):
    path = folder / f'Data/db/{name}.dat'
    return path.read_bytes() if path.exists() else ssa.resource(folder / 'Data/data.ssa', f'db/{name}.dat')


def prepare(source, output, edition, folder, schema, effect_size, latest):
    dat_read.DATS = str(W / schema)
    origin = source / folder
    destination = output / folder
    destination.mkdir(parents=True, exist_ok=True)
    names = ['dbobjects', 'dbtechtree', 'dbbuttons', 'dbeffects', 'dbevents']
    raw = {name: read_db(origin, name) for name in names}
    objects = Table('dbobjects', raw['dbobjects'])
    techs = Table('dbtechtree', raw['dbtechtree'], True)
    buttons = Table('dbbuttons', raw['dbbuttons'])
    effect = struct.Struct(f'<ii3f{effect_size // 4 - 5}i')
    effects = list(effect.iter_unpack(raw['dbeffects']))
    events = events_read(raw['dbevents'])
    held_effects = {i for _, _, ids in events for i in ids}
    available_effects = iter(i for i in range(1898, 1000, -1) if i not in held_effects and
                             effects[i][:5] == (0, 0, 0., 0., 0.) and effects[i][5:15] == (-1,) * 10)
    held_events = {n['Event ID'] for n in techs.rows}
    available_events = iter(i for i in range(1498, 700, -1) if i not in held_events and
                            not events[i][0].split(b'\x00', 1)[0].strip() and events[i][1:] == [0, []])
    tech_map = {row['ID']: row for row in techs.rows if row['ID'] > 0}
    slots = [key for key in objects.fields if key.startswith('dbtechtree.dat:0 #')]
    building = objects.by(LIBRARY)
    initial = tech_map[building['dbtechtree.dat:0']]['Starting epoch']
    assert initial == 2
    refs = [building[key] for key in slots if building[key] >= 0]
    occupied = {
        epoch: {buttons.by(tech_map[ref]['dbbuttons.dat:0'])['Position'] for ref in refs
                if tech_map[ref]['Starting epoch'] <= epoch <= tech_map[ref]['Ending epoch']
                and tech_map[ref]['dbbuttons.dat:0'] >= 0}
        for epoch in range(initial, latest + 1)
    }
    # Native economy icons are references into the installed game assets.
    icon_options = {
        'farm': 'Irrigation', 'wood': 'Forestry Tech', 'iron': 'Oxygen Furnace Tech',
        'gold': 'Amalgamation Tech', 'stone': 'Windlass Tech', 'hunt': 'Falconry Tech',
        'forage': 'Land Conservation Tech', 'citizen': 'Human Anatomy', 'granary': 'Wheeled Drawn Plow',
        'house': 'Concrete', 'center': 'Commercial Law', 'settlement': 'Building Codes',
        'dock': 'Coffer Dam', 'spacedock': 'Dry Dock', 'university': 'Scientific Method', 'hospital': 'Philosophy',
    }
    by_name = {row['Name']: row for row in techs.rows if row['dbbuttons.dat:0'] >= 0}
    known_effect = effects[828]  # Hafts, a normal attribute multiplier.
    assert known_effect[8] == 2 and known_effect[11] == 27
    number = max(row[0] for row in effects)
    button_id = max(row['ID'] for row in buttons.rows)
    language = {}
    plan = []
    lines = (R / 'catalogs/university-research.tsv').read_text(encoding='utf-8').splitlines()
    for line in lines:
        if not line or line.startswith('#'):
            continue
        era, title, key, percentage, explanation = line.split('\t')
        era, percentage = int(era), int(percentage)
        if era > latest:
            continue
        attr, targets, attribute = TARGETS[key]
        pct = max(1, percentage - 2) if attr >= 26 else percentage
        factor = (-1 if attr >= 26 else 1) * pct / 100
        ids = []
        for unit_id in targets:
            assert objects.by(unit_id)['ID'] == unit_id
            i = next(available_effects)
            record = list(known_effect)
            number += 1
            record[:12] = [number, i, 0., 0., factor, unit_id, -1, 0, 2, -1, -1, attr]
            effects[i] = record
            ids.append(i)
        event_id = next(available_events)
        events[event_id] = (title.encode('ascii').ljust(100, b'\x00'), event_id, ids)
        pos = next(pos for pos in range(16, 48) if pos not in occupied[era])
        occupied[era].add(pos)
        button_id += 1
        template_button = by_name[icon_options[key]]['dbbuttons.dat:0']
        buttons.add(template_button, button_id, Name=title, Position=pos)
        native_id = (era + 1) * 1000 + len(techs.groups[era]) - 1
        assert native_id // 1000 - 1 == era
        text_id = 63000 + len(plan)
        wood = 50 + (era - 2) * 10
        gold = 70 + (era - 2) * 15
        food = (60 + (era - 2) * 10) if key in {'farm', 'granary', 'hunt', 'forage', 'citizen'} else 0
        stone = 35 + (era - 2) * 5 if attr == 6 and not food else 0
        time = 38000 + (era - 2) * 1000
        node = techs.add(4006, native_id, era, Name=title, **{
            'Starting epoch': era, 'Ending epoch': era, 'Event ID': event_id, 'Wood cost': wood,
            'Gold cost': gold, 'Food cost': food, 'Stone cost': stone, 'Iron cost': 0, 'Build time': time,
            'Object ID': -1, 'Unlocked by tech': 0, 'Unlocked by power': 0, 'dbbuttons.dat:0': button_id,
            'Language ID': text_id, 'Hotkey ID': -1,
        })
        assert node['Is object?'] == 0 and node.extra == struct.pack('<i', LIBRARY)
        refs.append(native_id)
        benefit = f'{pct}% shorter base {attribute} interval' if attr >= 26 else f'+{pct}% base {attribute}'
        language[text_id] = f'{title}. {benefit}. {explanation}'
        plan.append(dict(tech=native_id, event=event_id, effects=ids, button=button_id, position=pos,
                         era=era, title=title, benefit=benefit, description=explanation, targets=targets,
                         attribute=attr, factor=factor, cost=dict(wood=wood,gold=gold,food=food,stone=stone),
                         time_ms=time))

    assert Counter(row['era'] for row in plan) == {era: 10 for era in range(initial, latest + 1)}
    assert len(refs) <= len(slots)
    building.set(**{'Num techs it can build': len(refs)})
    for idx, slot in enumerate(slots):
        building.set(**{slot: refs[idx] if idx < len(refs) else -1})
    new = dict(dbobjects=objects.bytes(), dbtechtree=techs.bytes(), dbbuttons=buttons.bytes(),
               dbeffects=b''.join(effect.pack(*row) for row in effects), dbevents=events_write(events))
    checks = {}
    for name, data in new.items():
        rel = f'Data/db/{name}.dat'
        target = destination / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        checks[rel] = hashlib.sha256(raw[name]).hexdigest() if (origin / rel).exists() else None
    dll = (origin / 'Language.dll').read_bytes()
    (destination / 'Language.dll').write_bytes(dll)
    patch_language(destination / 'Language.dll', language)
    checks['Language.dll'] = hashlib.sha256(dll).hexdigest()
    (output / f'plan-{edition}.json').write_text(json.dumps(dict(techs=plan, baseline=checks), indent=2) + '\n', encoding='utf-8')
    print(edition, len(plan), 'technologies')


if __name__ == '__main__':
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else G
    stage = Path(sys.argv[2]) if len(sys.argv) > 2 else W / 'work/university-stage'
    for entry in EDITIONS:
        prepare(root, stage, *entry)
