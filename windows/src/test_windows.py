from pathlib import Path,PureWindowsPath
from unittest.mock import patch
import unittest,skill_manager as c,github as gh,io

class Windows(unittest.TestCase):
    def test_reserved(self):
        for name in ['NUL.txt','CON','LPT1.log','x:stream','AUX','COM4','file.','conin$']:
            self.assertTrue(c.reserved(name))
            with self.assertRaises(ValueError):gh.validate_path('assets/'+name)
        self.assertFalse(c.reserved('component.ts'))
    def test_unc(self):
        with patch.object(c,'WINDOWS',True):
            with self.assertRaises(ValueError):c.check_local(PureWindowsPath(r'\\server\share\folder'))
    def test_reparse(self):
        with patch.object(c,'WINDOWS',True),patch.object(Path,'lstat') as f:
            f.return_value.st_file_attributes=1024
            self.assertTrue(c.linked(Path('link')))
    def test_http_limit(self):
        class Reply(io.BytesIO):status=200
        with patch('urllib.request.build_opener') as client:
            client.return_value.open.return_value=Reply(b'large answer')
            with self.assertRaisesRegex(ValueError,'exceeds'):gh.windows_fetch(gh.API+'/test',6)
    def test_redirect(self):
        from urllib.error import HTTPError
        with patch('urllib.request.build_opener') as client:
            client.return_value.open.side_effect=HTTPError(gh.API,302,'Moved',{},None)
            with self.assertRaisesRegex(ValueError,'302'):gh.windows_fetch(gh.API,12)
