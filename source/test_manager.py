import unittest,tempfile
from unittest.mock import patch
import skill_manager as s
from pathlib import Path

class Manager(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.r=Path(t.name).resolve()
        self.src=self.r/'source';self.dest=self.r/'skills'
        self.dest.mkdir()
        self.a='Claude Code'
        for mock in [patch.dict(s.AGENTS,{self.a:self.dest}),patch.object(s,'installed',return_value=True),patch.object(s,'VAULT',self.r/'vault')]:
            mock.start();self.addCleanup(mock.stop)
        self.make(self.src)
    def make(self,p,data='ok'):
        (p/'scripts').mkdir(parents=True)
        (p/'scripts/test.sh').write_text(data)
        (p/'SKILL.md').write_text('---\nname: demo\ndescription: Sample\n---\nBody')
    def item(self):
        return s.library({'Custom':self.src})[0]
    def test_versions(self):
        self.make(self.r/'other');self.make(self.r/'changed','changed')
        rows=s.library({'Custom':self.r})
        self.assertEqual(len(rows),3)
        states=list(s.labels(rows).values())
        self.assertEqual(sum('Exact' in x for x in states),2)
        self.assertTrue(all('Conflict' in x for x in states))
    def test_install_and_undo(self):
        tx=s.apply_one(self.a,self.item(),'')
        self.assertEqual(s.bundle(self.src),s.bundle(self.dest/'demo'))
        s.rollback(tx)
        self.assertFalse((self.dest/'demo').exists())
        self.assertTrue(self.src.exists())
    def test_replace_backup_restore(self):
        d=self.dest/'demo';self.make(d,'old')
        old=s.bundle(d)
        tx=s.apply_one(self.a,self.item(),old)
        self.assertEqual(s.bundle(tx/'before'),old)
        s.rollback(tx)
        self.assertEqual(s.bundle(d),old)
    def test_drift(self):
        tx=s.apply_one(self.a,self.item(),'')
        (self.dest/'demo/SKILL.md').write_text('edited')
        with self.assertRaises(ValueError):s.rollback(tx)
    def test_invalid(self):
        for n in ['../demo','/tmp','synced','-demo','.']:
            with self.assertRaises(ValueError):s.slug(n)
        with self.assertRaises(ValueError):s.target('Chatbox')
        (self.dest/'demo').symlink_to(self.src)
        with self.assertRaises(ValueError):s.plan([self.item()],self.a)
    def test_changed_source(self):
        i=self.item()
        (self.src/'scripts/test.sh').write_text('new')
        with self.assertRaises(ValueError):s.apply_one(self.a,i,'')
        self.assertFalse((self.dest/'demo').exists())
    def test_export(self):
        out=s.export_items([self.item()],self.r)
        self.assertEqual(s.bundle(out/'demo'),s.bundle(self.src))
    def test_private(self):
        (self.src/'.env').touch()
        self.assertTrue(self.item().issue)
        with self.assertRaises(ValueError):s.apply_one(self.a,self.item(),'')
