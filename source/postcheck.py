from pathlib import Path
import json,subprocess,tempfile
app=next(Path('../work/output-unpacked').glob('*.app'))
engine=app/'Contents/MacOS/LibraryEngine'
with tempfile.TemporaryDirectory() as t:
    home=Path(t).resolve()
    def call(op,**args):
        data=json.dumps(dict(op=op,**args)).encode()
        p=subprocess.run([engine],input=data,capture_output=True,timeout=30,env={'HOME':str(home),'PATH':'/usr/bin:/bin'})
        assert p.returncode==0,p.stderr
        result=json.loads(p.stdout)
        assert not result.get('error'),result.get('error')
        return result
    db=call('scan')
    assert len(db['skills'])==100 and len(db['presets'])==9
    skill=db['skills'][0]
    chosen={skill['id']:skill['digest']}
    call('export',parent=str(home),chosen=chosen)
    assert len(list(home.glob('DEV-KERNEL-export-*/*/SKILL.md')))==1
    (home/'.local/bin').mkdir(parents=True)
    (home/'.local/bin/claude').touch()
    (home/'.claude/skills').mkdir(parents=True)
    request=dict(chosen=chosen,agent='Claude Code')
    plan=call('review',**request)
    call('apply',changes=plan['changes'],**request)
    assert any(i['installed'].startswith('Managed') for i in call('scan')['skills'])
    call('restore',token=call('undo')['token'])
    assert len(call('scan')['skills'])==100
    print('PASS extracted ZIP · clean home · 100 built-ins · 9 presets · export · review · fixture install · managed state · rollback')
