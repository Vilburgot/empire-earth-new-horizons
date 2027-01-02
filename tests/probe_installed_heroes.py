"""Recruit from the databases and models installed by the frozen EXE."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import time


def run(workspace, fixture):
    repo = Path(__file__).resolve().parents[1]
    source = workspace / 'work/ageofai-update-afa962e8'
    sys.path.insert(0, str(source / 'scripts/test'))
    import eectl

    script = (repo / 'archive/scripts/validate_circle_ui.py').read_text(encoding='utf8')
    scope = dict(W=workspace, F=fixture, eectl=eectl, os=os, re=re,
                 subprocess=subprocess, time=time, json=json)
    exec(script[script.index('def rows('):script.index('reports=[]')], scope)
    for base, key in [(True, 'ee'), (False, 'aoc')]:
        plan = json.loads((repo / f'reports/hero-expansion/barracks-fix/plan-{key}.json').read_text())['units']
        hero = next(row for row in plan if row['id'] >= 871) if not base else plan[0]
        session = scope['Session'](base)
        try:
            def units():
                return scope['rows'](session.send('newh list 1'))

            home = units()[0]
            for _ in range(hero['epoch']):
                assert '->' in session.send('epochup 1')
            producer = hero['producer']
            session.send(f"spawn 1 {producer} {home['x']+6} {home['y']+4} 1")
            session.send('resume')
            session.wait(lambda: any(u['type'] == producer for u in units()), 20)
            session.send('pause')
            building = next(u for u in units() if u['type'] == producer)
            session.send('newh give 1 10000')
            reply = session.send(f"newh queue {building['unit']} {hero['id']}")
            assert 'available=1 queueable=1' in reply, reply
            session.send('resume')
            session.wait(lambda: any(u['type'] == hero['id'] for u in units()), 65)
            session.send('pause')
            recruit = next(u for u in units() if u['type'] == hero['id'])
            assert 'model=1' in session.send(f"newh info {recruit['unit']}")
            session.send('epochup 1')
            assert 'available=0' in session.send(f"newh queue {building['unit']} {hero['id']}")
            assert any(u['unit'] == recruit['unit'] for u in units())
            yield dict(game=key, hero=hero['name'], id=hero['id'], produced=True,
                       model_loaded=True, recruitment_expires=True, recruit_survives=True)
        finally:
            session.close()
