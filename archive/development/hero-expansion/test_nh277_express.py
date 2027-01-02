"""Install the exact preview EXE on an isolated vanilla Gold fixture and verify it."""
import hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path

w=Path.cwd()
g=Path('C:/Games/GOG/Empire Earth Gold')
stage=w/'work'/('setup-build-2.7.7-armory' if '--armory' in sys.argv else 'setup-build-2.7.7')
m=json.loads((stage/'payload/manifest.json').read_bytes())
receipt=json.loads((stage/'preview-build.json').read_bytes())
exe=w/'outputs/windows-setup'/receipt['installer']
assert hashlib.sha256(exe.read_bytes()).hexdigest()==receipt['sha256']
root=Path(tempfile.mkdtemp(prefix='nh277-express-'))
starts=json.loads((w/'work/start-units-manifest.json').read_bytes())
for key,info in m['games'].items():
    source=g/info['folder']
    dst=root/info['folder']
    (dst/'Data').mkdir(parents=True)
    os.link(source/'Data/data.ssa',dst/'Data/data.ssa')
    for name in (info['exe'],'Language.dll'):
        (dst/name).write_bytes((w/'work/release-baseline'/key/name).read_bytes())
    for row in starts:
        target=Path(row['path'])
        if target.suffix.lower()=='.rmv' and target.is_relative_to(source):
            to=dst/target.relative_to(source)
            to.parent.mkdir(parents=True,exist_ok=True)
            to.write_bytes(Path(row['backup']).read_bytes())

def snap():
    return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file() and p.suffix!='.ssa' and '.ee-gold-customizations' not in p.parts}

initial=snap()
env=dict(os.environ)
env['PATH']=str(Path(env.get('SystemRoot','C:/Windows'))/'System32')
for key in ('PYTHONPATH','VIRTUAL_ENV','PYTHONHOME'):
    env.pop(key,None)
def run(action):
    report=stage/f'express-{action}.json'
    result=subprocess.run([str(exe),'--action',action,'--root',str(root),'--report-json',str(report)],
                          env=env,timeout=300)
    data=json.loads(report.read_bytes())
    assert result.returncode==0 and data['passed'],data
    print(action,data.get('log','').strip(),flush=True)
for action in ('install','verify','uninstall'):
    run(action)
assert initial==snap()
compat=stage/'payload/compatibility/2.7.6.json'
assert compat.read_bytes()==(w/'work/setup-build-2.7.6/payload/manifest.json').read_bytes()
out=dict(passed=True,vanilla_installed_verified_and_restored=True,same_offline_exe=True,
         exact_preview_sha256=receipt['sha256'],compatibility_276_matches_published_manifest=True,
         installed_on_real_game=False,previous_installers_run=False)
(stage/'express-result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print(json.dumps(out))
