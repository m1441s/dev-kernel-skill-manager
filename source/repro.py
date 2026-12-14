import sys,os,json,subprocess,tempfile,hashlib
from pathlib import Path
engine=next(Path(sys.argv[1]).glob('*.app'))/'Contents/MacOS/LibraryEngine'
home=Path(tempfile.mkdtemp(prefix="dk-import-",dir='/private/tmp'))
print('isolated home',home,flush=True)
req=dict(repo='obra/superpowers',commit='522986dabe61efd8bee711a6ffe30df679cf6195',path='skills/systematic-debugging/SKILL.md')
def run(op,**args):
    r=subprocess.run([engine],input=json.dumps(dict(op=op,**args)).encode(),capture_output=True,env={'HOME':str(home),'PATH':'/usr/bin:/bin'},check=True)
    return json.loads(r.stdout)
preview=run('preview',**req)
assert 'preview' in preview,preview.get('error')
print(preview['preview']['files'],flush=True)
r=run('import',**req)
print(r,flush=True)
root=home/'Library/Application Support/DEV KERNEL Skill Manager/Imports'
if 'backup' in sys.argv[1]:
    assert 'Unrecognized package entry: condition-based-waiting-example.ts' in r['error']
    assert not list(root.iterdir())
    print('PASS reproduced v0.2 failure and empty staging')
else:
    assert 'message' in r
    dest,=root.iterdir()
    folder=dest/'systematic-debugging'
    meta=json.loads((dest/'source.json').read_text())
    assert meta['commit']==req['commit'] and meta['license']=='MIT'
    files=sorted(str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file())
    assert len(files)==7 and files==preview['preview']['files']==meta['files']
    assert all(not (folder/p).stat().st_mode & 0o111 for p in files)
    items=[s for s in run('scan')['skills'] if s['agent']=='GitHub']
    assert len(items)==1 and not items[0]['installed'] and not items[0]['issue']
    assert {p.name for p in home.iterdir()}=={'Library'}
    print('PASS complete inactive import',meta['digest'],items[0]['risks'])
