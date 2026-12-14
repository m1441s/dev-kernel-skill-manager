import os,subprocess,sys,unittest,tempfile,shutil
from unittest.mock import patch
from pathlib import Path
from collections import Counter
import skill_manager as s

class Share(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=s.library({'Built-in':s.BUILTIN})
    def test_counts(self):
        c=Counter(i.category for i in self.rows)
        self.assertEqual([c[x] for x in s.CATEGORIES],[20,12,10,8,10,8,8,8,8,8,0])
        self.assertEqual(len(set(i.digest for i in self.rows)),100)
        self.assertEqual(len(set(i.name for i in self.rows)),100)
    def test_metadata(self):
        for i in self.rows:
            self.assertTrue(i.desc and i.digest and s.slug(i.name)==i.path.parent.name,i.path)
            data=i.path.read_text()
            for field in ('license: MIT','dependencies:','author:','version:','compatibility:','category:'):
                self.assertIn(field,data)
            self.assertNotRegex(data,r'(?i)(/Users/|/home/|[a-z]:\\Users\\)')
            self.assertTrue((i.path.parent/'LICENSE').is_file())
    def test_presets(self):
        ids={s.identity(i) for i in self.rows}
        self.assertEqual(len(s.PRESETS),9)
        for p in s.PRESETS:
            keys=s.preset_keys(p,{'presets':{}})
            self.assertTrue(keys and keys<=ids)
        self.assertEqual(len(s.PRESETS['DEV KERNEL Pro'].split()),12)
    def test_clean_user(self):
        with tempfile.TemporaryDirectory() as d:
            result=subprocess.check_output([sys.executable,'-B','-c',"""import skill_manager as s,os
assert all(p.is_relative_to(s.Path(os.environ['HOME'])) for p in [s.VAULT,*s.AGENTS.values()])
assert not any(p.exists() for p in s.AGENTS.values())
assert len(s.library({'Built-in':s.BUILTIN,**s.AGENTS}))==100
"""],env={'HOME':d})
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d).resolve()
            shutil.copytree(self.rows[0].path.parent,p/'copy')
            items=s.library({'Built-in':s.BUILTIN,'Claude Code':p})
            self.assertEqual(sum('Exact' in v for v in s.labels(items).values()),2)
    def test_override(self):
        with tempfile.TemporaryDirectory() as d,patch.object(s,'VAULT',Path(d).resolve()/'prefs'):
            prefs=s.settings()
            prefs['presets']['Student & Researcher']=['builtin:api-contract']
            prefs['categories']['builtin:api-contract']='Productivity'
            s.save_settings(prefs)
            self.assertEqual(prefs,s.settings())
    def test_unknown(self):
        self.assertEqual(s.classify('','xyz',''), 'Uncategorized')
        self.assertEqual(s.classify('','docker',''), 'System Administration')
    def test_builtin_apply(self):
        with tempfile.TemporaryDirectory() as d,patch.object(s,'installed',return_value=True):
            r=Path(d).resolve()
            root=r/'skills';root.mkdir()
            with patch.dict(s.AGENTS,{'OpenCode':root}),patch.object(s,'VAULT',r/'prefs'):
                i=self.rows[0]
                tx=s.apply_one('OpenCode',i,'')
                self.assertTrue((root/i.name/'LICENSE').exists())
                s.rollback(tx)
                self.assertFalse((root/i.name).exists())
