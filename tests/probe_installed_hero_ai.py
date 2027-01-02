"""Let an AI own every installed hero and research improvements for them.

Checks each hero type's improvement table in the running engine: an index outside
dbupgrade.dat leaves a stray pointer that crashes only on some memory layouts.
"""
from pathlib import Path
import argparse
import ctypes
import json
import os
import re
import struct
import subprocess
import sys
import time


def probe(workspace, fixture, key):
    repo = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(workspace / 'work/ageofai-update-afa962e8/scripts/test'))
    import eectl

    script = (repo / 'archive/scripts/validate_circle_ui.py').read_text(encoding='utf8')
    scope = dict(W=workspace, F=fixture, eectl=eectl, os=os, re=re, struct=struct,
                 subprocess=subprocess, time=time, json=json)
    exec(script[script.index('def rows('):script.index('reports=[]')], scope)
    base = key == 'ee'
    plan = json.loads((repo / f'reports/hero-expansion/barracks-fix/plan-{key}.json').read_text())['units']
    session = scope['Session'](base)
    kernel = ctypes.WinDLL('kernel32')
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel.ReadProcessMemory.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
    handle = kernel.OpenProcess(0x10, False, session.proc.pid)

    def u32(address, count=1):
        data = ctypes.create_string_buffer(4 * count)
        assert kernel.ReadProcessMemory(handle, address, data, 4 * count, None), hex(address)
        return struct.unpack(f'<{count}I', data.raw)

    try:
        # Art of Conquest: the DLL moves the type table; the game's own operand holds its address.
        types = 0x9418A0 if base else u32(0x4017C1)[0]
        upgrades, type_id, vector = (0x410, 0x4B8, 0x8D202C) if base else (0x114, 0x1BC, 0x8E872C)
        begin, end = u32(vector, 2)
        tables = set(u32(begin, (end - begin) // 4))
        invalid = []
        for hero in plan:
            address = u32(types + 4 * hero['id'])[0]
            assert u32(address + type_id)[0] == hero['id'], hero['name']
            if u32(address + upgrades)[0] not in tables:
                invalid.append(hero['name'])
        assert not invalid, ('Heroes without a valid improvement table', len(invalid), invalid[:5])

        def units():
            return scope['rows'](session.send('newh list 2'))

        def clock():
            return int(re.search(r'time_ms=(\d+)', session.send('status'))[1])

        home = units()[0]
        session.send('newh give 2 600000')
        for i, hero in enumerate(plan):
            session.send(f"spawn 2 {hero['id']} {home['x']-14+i%15*2} {home['y']-10+i//15*2} 1")
        # Groups large enough for the AI to find an improvement worth its price.
        for i, hero in enumerate([h for h in plan if h['epoch'] == 0][-5:]):
            for _ in range(3):
                session.send(f"spawn 2 {hero['id']} {home['x']-10+i*4} {home['y']+14} 10")
        start = clock()
        session.send('resume')
        session.wait(lambda: clock() >= start + 75000, 60)
        session.send('pause')
        alive = {u['type'] for u in units()} & {h['id'] for h in plan}
        log = (session.out / 'ageofai_log.csv').read_text(errors='replace')
        assert 'exception c0' not in log
        bought = {(int(n) - 16384) // 16 for line in log.splitlines()
                  if '# research: P2' in line and 'handed to its buildings' in line
                  for n in re.findall(r' (\d{5})\(rank', line)} & {h['id'] for h in plan}
        assert bought, 'The AI bought no improvement for a hero'
        return dict(game=key, heroes=len(plan), invalid_improvement_tables=0, alive_types=len(alive),
                    hero_types_improved_by_ai=len(bought), game_ms=75000, passed=True)
    finally:
        kernel.CloseHandle(handle)
        session.close()


def run(workspace, fixture):
    """Both games at once, each in its own process and control pipe."""
    command = [sys.executable, '-X', 'utf8', __file__, '--workspace', str(workspace), '--fixture', str(fixture), '--game']
    children = [subprocess.Popen(command + [key], stdout=subprocess.PIPE, text=True) for key in ['ee', 'aoc']]
    outputs = [child.communicate(timeout=300)[0] for child in children]
    assert not any(child.returncode for child in children), outputs
    return [json.loads(output.splitlines()[-1]) for output in outputs]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--fixture', type=Path, required=True)
    parser.add_argument('--game', choices=['ee', 'aoc'], required=True)
    options = parser.parse_args()
    print(json.dumps(probe(options.workspace.resolve(), options.fixture.resolve(), options.game)))
