import unittest,tempfile
from pathlib import Path
from skill_manager import scan,export
class Core(unittest.TestCase):
 def test_scan_export(self):
  with tempfile.TemporaryDirectory() as t:
   r=Path(t)
   for n in ['a','b','node_modules']:
    (r/n).mkdir(); (r/n/'SKILL.md').write_text('test')
   g=scan([r]); self.assertEqual(len(g),1); self.assertEqual(len(next(iter(g.values()))),2)
   d=export(g,list(g),r/'out'); self.assertEqual(next(d.glob('*/SKILL.md')).read_text(),'test')
   with self.assertRaises(FileExistsError):export(g,list(g),d)
 def test_changed(self):
  with tempfile.TemporaryDirectory() as t:
   r=Path(t); p=r/'SKILL.md';p.write_text('a');g=scan([r]);p.write_text('b')
   with self.assertRaises(ValueError):export(g,list(g),r/'out')
if __name__=='__main__':unittest.main()
