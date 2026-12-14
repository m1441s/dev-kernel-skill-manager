import unittest,tempfile,json,hashlib
from unittest.mock import patch
from pathlib import Path
import github as g,skill_manager as c,bridge
from types import SimpleNamespace
class GitHub(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.r=Path(tmp.name).resolve()
        self.files={'LICENSE':(g.LICENSES/'MIT.txt').read_bytes(),'test/SKILL.md':b'---\nname: demo\ndescription: Example\nlicense: MIT\n---\nInstruction','test/scripts/demo.py':b'raise RuntimeError()'}
        self.args=('sample/repo','a'*40,'test/SKILL.md')
        self.repo={'full_name':'sample/repo','license':{'spdx_id':'MIT'},'updated_at':'2026-09-09','stargazers_count':5}
        for p in [patch.object(c,'VAULT',self.r),patch.object(g,'api',return_value=self.repo),
                  patch.object(g,'tree',side_effect=self.tree),patch.object(g,'fetch',side_effect=self.response)]:
            p.start();self.addCleanup(p.stop)
    def tree(self,*_):
        return [dict(path=p,type='blob',mode='100644',size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()) for p,b in self.files.items()]
    def response(self,url,limit):
        return self.files[url.split('/'+'a'*40+'/')[1]]
    def test_import(self):
        info=g.import_skill(*self.args)
        out=self.r/'Imports'/info['digest']
        self.assertEqual(json.loads((out/'source.json').read_text())['commit'],'a'*40)
        self.assertEqual((out/'demo/references/upstream/LICENSE').read_bytes(),self.files['LICENSE'])
        self.assertFalse((out/'demo/scripts/demo.py').stat().st_mode & 0o111)
        self.assertEqual(bridge.info(c.library({'GitHub':out}))[0]['installed'],'')
        with self.assertRaisesRegex(ValueError,'exact copy'):g.import_skill(*self.args)
    def test_traversal(self):
        for bad in ('../x','a/../../b','/tmp/file','x\\file','x/.ssh/file','a%2fb','name:stream','a\x00b'):
            with self.assertRaises(ValueError):g.validate_path(bad)
    def test_urls(self):
        for bad in ('https://evil.com/user/repo','https://github.com/user/..','../repo','foo/@bar','user/repo?x=1'):
            with self.assertRaises(ValueError):g.repo_name(bad)
    def test_link(self):
        for mode in ['120000','160000']:
            entries=self.tree();entries[-1]['mode']=mode
            with self.assertRaises(ValueError):g.manifest(*self.args,entries)
    def test_download_cap(self):
        entries=self.tree();entries[-1]['size']=g.MAX_FILE+1
        with self.assertRaises(ValueError):g.manifest(*self.args,entries)
        for k in range(61):self.files['test/scripts/s'+str(k)]=b''
        with self.assertRaises(ValueError):g.inspect(*self.args)
    def test_unlicensed(self):
        self.repo['license']=None
        with self.assertRaises(ValueError):g.inspect(*self.args)
    def test_disagreement(self):
        self.files['test/LICENSE']=(g.LICENSES/'Apache-2.0.txt').read_bytes()
        with self.assertRaises(ValueError):g.inspect(*self.args)
    def test_conflicting_header(self):
        self.files['test/SKILL.md']+=b'\nlicense: Proprietary'
        with self.assertRaises(ValueError):g.inspect(*self.args)
    def test_changed_terms(self):
        self.files['LICENSE']+=b'\nNo distribution'
        with self.assertRaises(ValueError):g.inspect(*self.args)
    def test_mismatch(self):
        with patch.object(g,'fetch',return_value=b'bad'):
            with self.assertRaises(ValueError):g.inspect(*self.args)
    def test_package_restriction(self):
        self.files['test/scripts/demo.py']=b'# SPDX-License-Identifier: GPL-3.0'
        with self.assertRaises(ValueError):g.import_skill(*self.args)
        self.assertFalse(list((self.r/'Imports').iterdir()))
    def test_reference_text(self):
        for kind in g.ALLOWED:self.assertEqual(g.legal_id((g.LICENSES/(kind+'.txt')).read_bytes()),kind)
    def test_limit(self):
        with patch.object(g.subprocess,'run',return_value=SimpleNamespace(stdout=b'{}\n429::30',returncode=0)):
            with self.assertRaisesRegex(ValueError,'30 seconds'):REAL_FETCH(g.API+'/test',100)
REAL_FETCH=g.fetch
