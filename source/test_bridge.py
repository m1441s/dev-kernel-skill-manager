import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import skill_manager as c
import bridge

class Bridge(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        self.agent=self.root/'skills';self.agent.mkdir()
        for p in (patch.object(c,'HOME',self.root),patch.object(c,'VAULT',self.root/'vault'),patch.object(c,'AGENTS',{'Claude Code':self.agent}),patch.object(c,'installed',side_effect=lambda a:a=='Claude Code')):
            p.start();self.addCleanup(p.stop)
        self.state=bridge.handle({'op':'scan'})
        i=next(x for x in self.state['skills'] if x['name']=='api-contract')
        self.req={'agent':'Claude Code','chosen':{i['id']:i['digest']}}
    def test_install_rollback(self):
        review=bridge.handle(dict(self.req,op='review'))
        self.assertFalse(list(self.agent.iterdir()))
        bridge.handle(dict(self.req,op='apply',changes=review['changes']))
        self.assertTrue((self.agent/'api-contract/SKILL.md').is_file())
        token=bridge.handle({'op':'undo'})['token']
        bridge.handle(dict(op='restore',token=token))
        self.assertFalse(list(self.agent.iterdir()))
    def test_stale(self):
        plan=bridge.handle(dict(self.req,op='review'))
        dest=self.agent/'api-contract';dest.mkdir();(dest/'SKILL.md').write_text('edited')
        with self.assertRaises(ValueError):bridge.handle(dict(self.req,op='apply',changes=plan['changes']))
        self.assertEqual((dest/'SKILL.md').read_text(),'edited')
    def test_export(self):
        bridge.handle(dict(self.req,op='export',parent=str(self.root)))
        self.assertEqual(len(list(self.root.glob('DEV-KERNEL-export-*/api-contract/SKILL.md'))),1)
    def test_preset_and_category(self):
        ids=list(self.req['chosen'])
        result=bridge.handle(dict(op='preset',name='DEV KERNEL Pro',ids=ids))
        self.assertEqual(result['presets']['DEV KERNEL Pro'],ids)
        result=bridge.handle(dict(op='category',id=ids[0],category='Productivity'))
        self.assertEqual(next(i['category'] for i in result['skills'] if i['id']==ids[0]),'Productivity')
    def test_fresh_home_install(self):
        with patch.object(c,'VAULT',self.root/'Library/Application Support/DEV KERNEL Skill Manager'):
            self.assertFalse(c.VAULT.parent.exists())
            self.test_install_rollback()
            self.assertTrue(c.VAULT.is_dir())
