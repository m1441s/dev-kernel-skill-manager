from pathlib import Path
from zipfile import ZipFile
import io,sys
with ZipFile(sys.argv[1]) as archive:
    assert archive.testzip() is None
    names=archive.namelist()
    assert sum(n.endswith('/SKILL.md') for n in names)==100
    for n in names:
        assert not any(bad in n for bad in ['.DS_Store','__MACOSX','preferences.json','/backups/','/logs/','.pyc','__pycache__','/record.json','/stage/']),n
        data=archive.read(n)
        assert str(Path.home()).encode() not in data,n
        if n.endswith('python312.zip'):
            with ZipFile(io.BytesIO(data)) as lib:
                assert all(str(Path.home()).encode() not in lib.read(path) for path in lib.namelist())
print('ZIP valid, 100 skills, package exclusions passed')
