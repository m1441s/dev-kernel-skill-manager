import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import test_online,skill_manager as c,github as g,bridge

class Compatibility(unittest.TestCase):
    def setUp(self):
        self.fixture=test_online.GitHub()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root=self.fixture.r
        self.args=self.fixture.args
        self.files=self.fixture.files
        self.files.pop('test/scripts/demo.py')
        self.marker=self.root/'executed'
        self.files.update({
            'test/condition-based-waiting-example.ts':b'export const sample = 1;',
            'test/find-polluter.sh':f'#!/bin/sh\ntouch "{self.marker}"'.encode(),
            'test/condition-based-waiting.md':b'Example',
            'test/defense-in-depth.md':b'Example two',
            'test/root-cause-tracing.md':b'Example three'})
    def test_complete_inactive(self):
        info=g.import_skill(*self.args)
        folder=self.root/'Imports'/info['digest']/'demo'
        self.assertEqual(len(info['files']),7)
        for name,data in self.files.items():
            p=folder/(name[5:] if name.startswith('test/') else 'references/upstream/LICENSE')
            self.assertEqual(p.read_bytes(),data)
            self.assertFalse(p.stat().st_mode & 0o111)
        self.assertFalse(self.marker.exists())
    def test_reject_and_clean(self):
        for filename,data in [('test/scripts/evil.bin',b'\x00abc'),('test/extra.md',b'SPDX-License-Identifier: GPL-3.0'),('test/scripts/a.key',b'private')]:
            with self.subTest(filename=filename):
                self.files[filename]=data
                with self.assertRaises(ValueError) as err:g.import_skill(*self.args)
                self.assertIn(Path(filename).name,str(err.exception))
                self.assertFalse(list((self.root/'Imports').glob('*')))
                del self.files[filename]
    def test_paths_and_links(self):
        for name in ['../outside','test/../../escape','test//data.ts','test/../data.sh','test/./dir/a.ts','test/dir\\a.sh']:
            with self.assertRaises(ValueError):g.validate_path(name)
        tree=self.fixture.tree()
        tree[-1]['mode']='120000'
        with self.assertRaisesRegex(ValueError,'root-cause-tracing.md'):g.manifest(*self.args,tree)
    def test_package_limit(self):
        tree=self.fixture.tree()
        for entry in tree:entry['size']=900000
        with self.assertRaisesRegex(ValueError,'5 MB'):g.manifest(*self.args,tree)
    def test_unsupported_license(self):
        self.fixture.repo['license']={'spdx_id':'GPL-3.0'}
        with self.assertRaisesRegex(ValueError,'unsupported'):g.import_skill(*self.args)
        self.assertFalse((self.root/'Imports').exists())
    def test_review_bound_to_package(self):
        info=g.import_skill(*self.args)
        agent=self.root/'agent';agent.mkdir()
        with patch.object(c,'AGENTS',{'Claude Code':agent}),patch.object(c,'installed',return_value=True):
            item=c.library({'GitHub':self.root/'Imports'})[0]
            req=dict(agent='Claude Code',chosen={c.identity(item):info['digest']})
            review=bridge.handle(dict(req,op='review'))
            self.assertIn('find-polluter.sh',str(review['risks']))
            self.assertIn('example.ts',str(review['risks']))
            apply=dict(req,op='apply',changes=review['changes'])
            for consent in [None,{},['stale']]:
                with self.assertRaisesRegex(ValueError,'review'):bridge.handle(dict(apply,approvedRisks=consent))
                self.assertFalse(list(agent.iterdir()))
            bridge.handle(dict(apply,approvedRisks=review['risks']))
            self.assertEqual(c.bundle(agent/'demo'),info['digest'])
            self.assertFalse(self.marker.exists())
    def test_disguised_script(self):
        self.files['test/scripts/check']=b'#!/bin/sh\nexit 0'
        info=g.import_skill(*self.args)
        self.assertIn('scripts/check',info['risks'])
    def test_interrupted_download(self):
        def interrupt(url,limit):
            if url.endswith('find-polluter.sh'):raise TimeoutError('interrupted')
            return self.fixture.response(url,limit)
        with patch.object(g,'fetch',side_effect=interrupt):
            with self.assertRaises(TimeoutError):g.import_skill(*self.args)
        self.assertEqual(list((self.root/'Imports').iterdir()),[])
    def test_tamper(self):
        info=g.import_skill(*self.args)
        folder=self.root/'Imports'/info['digest']/'demo'
        (folder/'find-polluter.sh').write_text('changed')
        row=bridge.info(c.library({'GitHub':self.root/'Imports'}))[0]
        self.assertIn('Import changed',row['issue'])
